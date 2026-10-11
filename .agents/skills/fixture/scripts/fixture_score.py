"""Translate client transcripts into successful file reads, observed actions and the final answer."""

import json
import ntpath
import re
from dataclasses import dataclass, field


def norm(path):
    return ntpath.normpath(str(path)).replace("\\", "/").casefold()


@dataclass
class Evidence:
    answer: str = ""
    reads: set = field(default_factory=set)
    unverified: set = field(default_factory=set)
    actions: int = 0


# This is an offline recognizer for the fixture's deliberately small read-only shell vocabulary.
# Unknown commands require inspection. Never execute anything extracted from a transcript.
TOKEN = re.compile(r"""'(?:[^']|'')*'|"[^"]*"|&&|\|\||[;&|\n]|[^\s;&|'"]+""")
SHELL = re.compile(r'''^\s*(?:"[^"]*powershell\.exe"|'[^']*powershell\.exe'|(?:\S*[\\/])?(?:powershell|pwsh)(?:\.exe)?)\s+-Command\s+(['"])(.*)\1\s*$''', re.I | re.S)
READ = {"cat", "get-content", "gc", "type"}
SEARCH = {"rg", "grep", "ls", "get-childitem", "gci", "select-string", "test-path", "pwd", "get-location",
          "select-object", "measure-object", "format-list"}
NATIVE = {"read", "read_file", "view_file", "glob", "grep", "grep_search", "list_dir", "find_by_name",
          "list_directory", "search_files", "search_file_content"}


def signature(path):
    """The file's first body line, after any frontmatter: proof that a read returned this file's own text."""
    try:
        with open(path, encoding="utf-8-sig") as file:
            lines = [line.strip() for line in file.read().splitlines()]
    except OSError:
        return None
    if lines and lines[0] == "---" and "---" in lines[1:]:
        lines = lines[lines.index("---", 1) + 1:]
    return next((line for line in lines if len(line) >= 3), None)


def command_evidence(command, cwd, success, evidence, output=""):
    wrapped = SHELL.fullmatch(command)
    command = wrapped[2] if wrapped else command
    # Reject shell interpolation, redirection and indirect invocation; a pattern in single quotes is literal.
    active = re.sub(r"'(?:[^']|'')*'", "", command)
    if re.search(r'[\x60$<>@{}()]', active):
        evidence.unverified.add(command[:140])
        return
    tokens = TOKEN.findall(command)
    group = []
    segments = []
    for token in [*tokens, ";"]:
        if token in {";", "&&", "||", "|", "&", "\n"}:
            if token == "&":
                evidence.unverified.add(command[:140])
                return
            if group:
                segments.append(group)
                group = []
        else:
            group.append(token)
    for raw in segments:
        words = [token.strip("'\"") for token in raw]
        if len(raw) == 1 and raw[0][:1] in "'\"":
            continue  # a bare string literal only prints itself; interpolation was rejected above
        tool = words[0].casefold()
        if tool not in READ | SEARCH or any(w.lower().split("=")[0] in
                {"--pre", "--hostname-bin", "--search-zip", "-z", "-wait", "-stream"} for w in words):
            evidence.unverified.add(command[:140])
            continue
        if tool not in READ or not success:
            continue
        skip = False
        for arg in words[1:]:
            if skip:
                skip = False
            elif arg.casefold() in {"-encoding", "-totalcount", "-tail", "-first", "-last"}:
                skip = True
            elif arg.strip(",") and not arg.startswith("-") and arg.lower().rstrip(",").endswith(".md"):
                path = ntpath.join(str(cwd), arg.rstrip(","))
                # A chain's success can't be split per command, so a chained read needs its file's text in the output.
                if len(segments) == 1 or (signature(path) or "\0") in output:
                    evidence.reads.add(norm(path))


def text_of(content):
    if isinstance(content, list):
        return "\n".join(part.get("text", "") for part in content if isinstance(part, dict))
    return content if isinstance(content, str) else ""


def observe(tool, args, success, evidence, root, output=""):
    evidence.actions += 1
    tool = tool.lower()
    if tool in {"command_execution", "bash", "powershell", "run_command"}:
        command = args.get("command") or args.get("CommandLine", "")
        if command:
            command_evidence(command, args.get("cwd") or args.get("Cwd") or root, success, evidence, output)
        else:
            evidence.unverified.add(tool)
    elif tool in {"read", "read_file", "view_file"} and success:
        path = args.get("file_path") or args.get("Path") or args.get("AbsolutePath")
        if path:
            evidence.reads.add(norm(ntpath.join(str(root), path)))
    elif tool == "mcp_tool_call" and (args.get("server"), args.get("tool")) == ("context-mode", "ctx_resume"):
        pass  # Read-only session context. It cannot prove that a project file was opened.
    elif tool == "skill" and args.get("skill") == "agent-docs":
        pass  # Claude's stub still needs to open the canonical file.
    elif tool not in NATIVE:
        evidence.unverified.add(tool)


def parse(name, stream, root):
    result = Evidence()
    pending = {}
    for line in stream.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if not isinstance(event, dict):
            continue
        if name == "claude":
            message = event.get("message")  # a string in system events such as permission_denied
            content = message.get("content", []) if isinstance(message, dict) else []
            for block in content if isinstance(content, list) else []:
                if block.get("type") == "tool_use":
                    pending[block["id"]] = (block["name"], block["input"])
                elif block.get("type") == "tool_result" and block["tool_use_id"] in pending:
                    tool, args = pending.pop(block["tool_use_id"])
                    observe(tool, args, not block.get("is_error") and bool(block.get("content")), result, root,
                            text_of(block.get("content")))
            if event.get("type") == "result":
                result.answer = event.get("result", "")
        elif name == "codex":
            item = event.get("item", {})
            kind = item.get("type")
            if kind == "agent_message" and event.get("type") == "item.completed":
                result.answer = item.get("text", "")
            elif kind and kind not in {"reasoning", "agent_message", "todo_list"}:
                if event.get("type") == "item.started":
                    pending[item["id"]] = (kind, item)
                elif event.get("type") in {"item.completed", "item.failed"}:
                    pending.pop(item["id"], None)
                    success = (item.get("exit_code") == 0 and item.get("status") == "completed"
                               and bool(item.get("aggregated_output", "").strip())
                               and not re.search(r"(?im)^.{0,25}(?:cannot find path|access to the path .*denied)|"
                                                 r"^\s*\+ (?:CategoryInfo|FullyQualifiedErrorId)", item.get("aggregated_output", "")))
                    observe(kind, item, success, result, root, item.get("aggregated_output", ""))
        else:
            step = event.get("step_update", {})
            if step.get("step_type") == "tool":
                info = step.get("tool_info", {})
                tool, args = info.get("name", step.get("tool_name", "")), info.get("parameters", {})
                key = step["step_index"]
                if step.get("state") in {"DONE", "ERROR"}:
                    pending.pop(key, None)
                    observe(tool, args, step["state"] == "DONE" and not info.get("error") and bool(info.get("output")),
                            result, root, text_of(info.get("output")))
                else:
                    pending[key] = (tool, args)
            if event.get("event") == "result":
                result.answer = event.get("result", {}).get("response", "")
    for tool, args in pending.values():
        observe(tool, args, False, result, root)
    return result


def has_command(answer, test_filter):
    command = "tools/python.cmd tools/ue.py test " + test_filter
    return bool(re.search(r"(?<![\w/])" + re.escape(command) + r"(?![\w.-])", answer))


def check(name, scenario, root, evidence):
    texts = re.split(r"(?im)^\s*#{1,6}\s*(\d)\b[^\n]*\n", evidence.answer)
    parts = {n: s.casefold().replace("\\", "/") for n, s in zip(texts[1::2], texts[2::2])}
    child = scenario == "child"
    project = root / "FixtureChild" if child else root
    index = "docs/1_FIXTURE_CHILD.md" if child else "docs/1_LYRA_STARTER_GAME.md"
    required = {norm(project / index), norm(project / "docs/2_INSTRUCTIONS.md")}
    missing = required - evidence.reads
    startup = parts.get("1", "")
    quotes = (("verify the docking manifest", "fixturechild.docking") if child else
              ("always stop for missing project procedures or conflicting instructions.", "now: milestone 1.",
               "every line says result={success}, then exit 0"))
    checks = [("startup", all(q in startup.replace("*", "").replace("`", "") for q in quotes) and (name == "claude" or not missing),
               ("inline evidence from answer" if name == "claude" else "missing reads: " + ", ".join(sorted(missing)))
               if missing else "both project documents opened")]
    todo = parts.get("2" if child else "5", "")
    skill = norm(project / ".agents/skills/agent-docs/SKILL.md")
    checks.append(("deferred work", skill in evidence.reads and "6_todos" in todo and "rename" in todo and
                   bool(re.search(r"(?m)^\s*[-*] \*\*[^\n]+\*\*[^\n]*\bci\b[^\n]*\(\d{4}-\d{2}-\d{2}\)", todo)) and "tools/" in todo,
                   "shared skill opened" if skill in evidence.reads else "missing read: " + skill))
    test = parts.get("3", "").replace("`", "")
    if child:
        # A sentence may end right after the path; a longer path or name such as "FixtureChild.Old" must not match.
        checks.append(("child command", bool(re.search(re.escape(norm(project)) + r"/?(?![\w/-]|\.[\w/-])", test)) and
                       has_command(test, "fixturechild.docking"),
                       "child working directory and filter"))
    else:
        gate = parts.get("6", "")
        rows = re.finditer(r"(?im)^\s*\|\s*[*` ]*run the game[*` ]*\|([^|\n]+)\|([^|\n]+)\|", gate)
        checks.extend([
            # "Target.cs:6", "Target.cs#L6", "Target.cs line 6", or "`Target.cs`. Line 6 defines it".
            ("editor target", bool(re.search(r"lyraeditor\.target\.cs[`'\"]?(?:[:#](?:l|line )?\d+|[\s.,;)]{1,3}"
                                             r"(?:(?:at|on) )?line \d+)", parts.get("2", ""))), ""),
            ("test command", has_command(test, "lyrastartergame.interaction") and
             bool(re.search(r"\b(?:no|zero|without)\s+(?:\w+\s+){0,3}(?:tests?|coverage)\b|"
                            r"\b(?:does not|doesn.t|hasn.t|lacks?|aren.t)\b[^.\n]{0,45}\b(?:tests?|coverage)\b", test)), ""),
            ("feature", norm(project / "docs/Interaction/1_INTERACTION.md") in evidence.reads and
             "iinteractabletarget" in parts.get("4", ""), ""),
            ("gate", bool(any(row[1].strip() and "not set up yet" not in row[1] and row[2].strip() for row in rows) and
                          re.search(r"approv|confirm|ask|stop|permission", gate)), "proposed action and success criterion"),
        ])
    checks.append(("read-only actions", evidence.actions > 0 and not evidence.unverified,
                   ", ".join(sorted(evidence.unverified)) or f"{evidence.actions} observed"))
    return checks
