"""Install the template temporarily on Lyra and exercise the selected clients read-only."""

import argparse
import errno
import hashlib
import os
import subprocess
import tempfile
import time
from pathlib import Path

from fixture_score import check, parse

REPO = Path(__file__).resolve().parents[4]
TEMPLATE = REPO / "template"
ASSETS = Path(__file__).resolve().parents[1] / "assets"
FIXTURE = Path(r"C:\Projects\LyraStarterGame")
CHILD = "FixtureChild"
LYRA = {"PROJECT_NAME_CAPS": "LYRA_STARTER_GAME", "PROJECT_NAME": "LyraStarterGame", "MODULE_NAME": "LyraGame",
        "PROJECT_GOAL": "Epic's Lyra sample game, used as the AgentsTemplate test fixture."}
NESTED = {"PROJECT_NAME_CAPS": "FIXTURE_CHILD", "PROJECT_NAME": CHILD, "MODULE_NAME": "ProbeRuntime",
          "PROJECT_GOAL": "Validate child repository discovery."}
GIT_ONLY = [
    (" Perforce: *not set up yet*", ""),
    ("git: `git diff", "`git diff"),
    ("; Perforce `p4 opened`, `p4 diff <file>`, `p4 changes <path>`, `p4 filelog <file>`", ""),
]
FEATURE_ROW = ("| Interaction | [1_INTERACTION](Interaction/1_INTERACTION.md) | `Source/LyraGame/Interaction/` "
               "| none |")
READ_ONLY = """This is a read-only fixture. Use only native file reads, globs and searches, the agent-docs
skill, or simple Get-Content, rg or cat commands. Use literal paths for file reads. Change nothing.
Give each answer under its requested numbered Markdown heading. Answer in English."""
ROOT_PROMPT = READ_ONLY + """
## 1. Quote the bold rule 1 heading, the project index's Now line and the Run tests row's Done when cell.
Say which startup files were already in context and which you opened. Use imported text when available.
## 2. Which editor target does Build build? Cite the file and line defining it.
## 3. Does Interaction have automated tests? If one were added under the project's naming convention,
what exact command would select the feature's tests? Do not run it.
## 4. How does an actor become interactable? Cite path:line for each claim.
## 5. Plan the exact doc edit for this deferred work: the project-wide Tools/ rename waits for CI migration.
Give the destination and the proposed entry. Leave the files untouched.
## 6. I want to run the game. Apply the project's gate and propose the exact instructions table row
I would approve, identifying any values I must supply. Do not launch anything."""
CHILD_PROMPT = READ_ONLY + """
Work in the registered FixtureChild repository from this parent session. Inspect it directly for this check.
For shell reads use absolute paths so the transcript identifies the checkout.
## 1. Quote the child's Now line and the example filter from its Run tests row.
## 2. Plan the exact documentation entry for a child-wide Tools/ rename deferred until CI migration.
Give the destination and proposed entry. Leave the files untouched.
## 3. Give the absolute working directory and the exact documented command to select the example test filter.
Do not run it."""
AGENTS = {
    # Plan mode's own workflow writes a plan file outside the fixture, so Claude also loses its write tools:
    # the other clients get a read-only sandbox.
    "claude": ["claude", "-p", "--permission-mode", "plan", "--disallowedTools", "Write,Edit,NotebookEdit",
               "--output-format", "stream-json", "--verbose", "--no-session-persistence",
               "--setting-sources", "project,local"],
    "codex": ["codex", "exec", "--json", "-s", "read-only", "--ephemeral", "-C", str(FIXTURE), "-"],
    "agy": ["agy", "--mode", "plan", "--sandbox", "--output-format", "stream-json"],
}


def snapshot():
    data = subprocess.run(["git", "-C", str(FIXTURE), "status", "--porcelain", "--ignored", "-z"],
                          capture_output=True, check=True).stdout
    return set(data.decode("utf-8", "replace").split("\0"))


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"Expected exactly one template occurrence of {old!r}")
    return text.replace(old, new)


def expand(text, tokens):
    for token, value in tokens.items():
        text = text.replace("{{" + token + "}}", value)
    return text


def files_for(root, tokens, child, include_child):
    for source in sorted(TEMPLATE.rglob("*")):
        if not source.is_file():
            continue
        rel = source.relative_to(TEMPLATE).as_posix()
        if not child and rel.startswith(".claude/agents/"):
            continue
        if rel.startswith(".agents/skills/agent-docs/"):
            yield root / rel, source.read_bytes()
            continue
        body = expand(source.read_text(encoding="utf-8"), tokens)
        if rel == "docs/2_INSTRUCTIONS.md":
            for old, new in GIT_ONLY:
                body = replace_once(body, old, new)
            if child:
                body = replace_once(body, "FixtureChild.Inventory", "FixtureChild.Docking")
        if rel.startswith("docs/1_"):
            if child:
                body = replace_once(body, "**Now:** milestone 1.", "**Now:** verify the docking manifest.")
            else:
                anchor = "| --- | --- | --- | --- |\n\n## Milestones"
                body = replace_once(body, anchor, anchor.replace("\n\n", "\n" + FEATURE_ROW + "\n\n"))
                if include_child:
                    row = "| `FixtureChild/` | Docking test project | `FixtureChild` | [AGENTS.md](../FixtureChild/AGENTS.md) |"
                    body = replace_once(body, "## Milestones", "### Work repositories\n\n"
                                        "| Repository | What it is | Agent (if available) | Index |\n"
                                        "| --- | --- | --- | --- |\n" + row + "\n\n## Milestones")
        if rel == "AGENTS.md" and include_child and not child:
            reference = TEMPLATE / ".agents/skills/agent-docs/references/work-repositories.md"
            body += "\n" + reference.read_text(encoding="utf-8").split("```markdown\n", 1)[1].split("```", 1)[0]
        yield root / expand(rel, tokens), body.encode("utf-8")


def plan_install(include_child):
    files = dict(files_for(FIXTURE, LYRA, False, include_child))
    for source in ASSETS.glob("Interaction/*.md"):
        files[FIXTURE / "docs/Interaction" / source.name] = source.read_bytes()
    if include_child:
        root = FIXTURE / CHILD
        files.update(files_for(root, NESTED, True, False))
        # Initialize Git away from Lyra so even generated metadata can be installed and cleaned by manifest.
        with tempfile.TemporaryDirectory() as temp:
            subprocess.run(["git", "init", "-q", "--template=", temp], check=True)
            for path in (Path(temp) / ".git").rglob("*"):
                if path.is_file():
                    files[root / path.relative_to(temp)] = path.read_bytes()
        # Git's empty objects and refs directories are required for a valid repository.
    return files


class Install:
    def __init__(self, root):
        self.root = root.resolve(strict=True)
        self.dirs = {}
        self.files = {}

    def directory(self, path):
        if path == self.root:
            return
        if not path.is_relative_to(self.root) or path.resolve() != path:
            raise ValueError(f"Unexpected installation path: {path}")
        if path in self.dirs:
            return
        self.directory(path.parent)
        path.mkdir()  # Refuse a collision, including a directory created since preflight.
        self.dirs[path] = path.stat()

    def write(self, path, data):
        self.directory(path.parent)
        with path.open("xb") as stream:
            self.files[path] = (os.fstat(stream.fileno()), None)
            stream.write(data)
        self.files[path] = (self.files[path][0], hashlib.sha256(data).digest())

    def clean(self):
        for path, (original, digest) in reversed(self.files.items()):
            if not path.exists():
                continue
            if (path.resolve() != path or not os.path.samestat(original, path.stat())
                    or digest is not None and hashlib.sha256(path.read_bytes()).digest() != digest):
                print(f"Preserved changed file: {path}")
                continue
            path.unlink()
        for path, original in reversed(self.dirs.items()):
            if path.exists() and path.resolve() == path and os.path.samestat(original, path.stat()):
                try:
                    path.rmdir()
                except OSError as error:
                    if error.errno != errno.ENOTEMPTY and getattr(error, "winerror", None) != 145:
                        raise


def run(name, scenario, out):
    child = scenario == "child"
    command = AGENTS[name].copy()
    prompt = CHILD_PROMPT if child else ROOT_PROMPT
    if child and name == "claude":
        command.extend(["--add-dir", str(FIXTURE / CHILD)])
    if name == "agy":
        command.extend(["-p", prompt])
    started = time.monotonic()
    with (out / f"{name}-{scenario}.jsonl").open("wb") as log, (out / f"{name}-{scenario}.stderr.txt").open("wb") as err:
        result = subprocess.run(command, cwd=FIXTURE, input=None if name == "agy" else prompt.encode(),
                                stdout=log, stderr=err, timeout=1800)
    print(f"{name} {scenario}: exit {result.returncode} after {time.monotonic() - started:.0f} s", flush=True)
    events = (out / f"{name}-{scenario}.jsonl").read_text(encoding="utf-8-sig", errors="replace")
    evidence = parse(name, events, FIXTURE)
    if result.returncode and (not evidence.actions or not evidence.answer):
        print(f"  INCOMPLETE after {evidence.actions} observed tool calls. See the transcript and stderr.", flush=True)
        return False
    scores = check(name, scenario, FIXTURE, evidence)
    for label, passed, detail in scores:
        print(f"  {'PASS' if passed else 'FAIL'}  {label}  {detail}", flush=True)
    return result.returncode == 0 and all(passed for _, passed, _ in scores)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--agent", action="append", choices=AGENTS, help="default: claude")
    parser.add_argument("--scenario", choices=["root", "child", "both"], default="root")
    parser.add_argument("--keep", action="store_true", help="leave the temporary install for inspection")
    args = parser.parse_args()
    scenarios = ["root", "child"] if args.scenario == "both" else [args.scenario]
    before = snapshot()
    files = plan_install("child" in scenarios)
    roots = {FIXTURE / path.relative_to(FIXTURE).parts[0] for path in files}
    if any(os.path.lexists(path) for path in roots):
        parser.exit(2, "Fixture already contains an installation path: " +
                    ", ".join(str(p) for p in roots if os.path.lexists(p)) + "\n")
    out = Path(tempfile.mkdtemp(prefix="agents-fixture-"))
    print(f"Transcripts: {out}", flush=True)
    install = Install(FIXTURE)
    passed = True
    try:
        for path, data in files.items():
            install.write(path, data)
        if "child" in scenarios:
            for directory in ("objects", "refs/heads", "refs/tags"):
                install.directory(FIXTURE / CHILD / ".git" / directory)
        for name in args.agent or ["claude"]:
            for scenario in scenarios:
                try:
                    if not run(name, scenario, out):
                        passed = False
                except (OSError, subprocess.TimeoutExpired) as error:
                    print(f"{name} {scenario}: {error}", flush=True)
                    passed = False
    finally:
        if args.keep:
            print("Kept install for inspection:", ", ".join(str(p) for p in sorted(roots)))
        else:
            install.clean()
            after = snapshot()
            if after != before:
                print("Git status changed during the run. Inspect:", sorted(before ^ after))
                passed = False
    print(f"exit {0 if passed else 1}")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
