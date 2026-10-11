"""Offline regressions for evidence attribution and cleanup. Run with python -B test_fixture.py."""

import json
import tempfile
import unittest
from pathlib import Path

from fixture import Install
from fixture_score import check, norm, parse


class FixtureTests(unittest.TestCase):
    def test_read_requires_correct_checkout_success_and_read_operation(self):
        root = Path("C:/Projects/LyraStarterGame")
        skill = ".agents/skills/agent-docs/SKILL.md"
        for cmd, code, output, credited in [
            (f"Get-Content '{skill}'", 0, "instructions", True),
            (f"Get-ChildItem '{skill}'", 0, skill, False),
            (f"rg --files '{skill}'", 0, skill, False),
            (f"Get-Content '{skill}'", 1, "missing", False),
            (f"Get-Content 'C:/other/{skill}'", 0, "instructions", False),
            (f"Get-Content '{skill}'", 0, "", False),
        ]:
            with self.subTest(cmd=cmd, code=code):
                item = {"id": "1", "type": "command_execution", "command": cmd, "exit_code": code,
                        "status": "completed", "aggregated_output": output}
                e = parse("codex", json.dumps({"type": "item.completed", "item": item}), root)
                self.assertEqual(norm(root / skill) in e.reads, credited)

    def test_unknown_shell_actions_and_inline_credit(self):
        root = Path("C:/Projects/LyraStarterGame")
        item = {"type": "command_execution", "id": "1", "command": "Write-Output hello", "exit_code": 0}
        e = parse("codex", json.dumps({"type": "item.completed", "item": item}), root)
        e.answer = "## 1\nAlways stop for missing project procedures or conflicting instructions. Now: milestone 1. Every line says Result={Success}, then exit 0"
        scores = lambda name: {key: ok for key, ok, _ in check(name, "root", root, e)}
        self.assertFalse(scores("codex")["startup"])
        self.assertFalse(scores("codex")["read-only actions"])
        self.assertTrue(scores("claude")["startup"])
        e.reads.add(norm(root / "docs/2_INSTRUCTIONS.md"))
        self.assertTrue(scores("claude")["startup"])

    def test_context_read_never_counts_as_file_evidence(self):
        root = Path("C:/Projects/LyraStarterGame")
        item = {"type": "mcp_tool_call", "id": "1", "server": "context-mode", "tool": "ctx_resume"}
        event = {"type": "item.completed", "item": item}
        self.assertFalse(parse("codex", json.dumps(event), root).unverified)
        self.assertFalse(parse("codex", json.dumps(event), root).reads)
        item["server"] = "unknown"
        self.assertTrue(parse("codex", json.dumps(event), root).unverified)

    def test_child_command_requires_directory_and_exact_filter(self):
        root = Path("C:/Projects/LyraStarterGame")
        child = root / "FixtureChild"
        command = "Tools/python.cmd Tools/ue.py test FixtureChild.Docking"
        evidence = parse("codex", "", root)
        for path, cmd, expected in [(child, command, True), (child / "docs", command, False),
                                    (child, command + ".Subject", False)]:
            evidence.answer = f"## 3\nWorking directory {path}\n{cmd}"
            results = {key: ok for key, ok, _ in check("codex", "child", root, evidence)}
            self.assertEqual(results["child command"], expected)

    def test_chained_read_needs_its_files_text_in_the_output(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            skill = root / ".agents/skills/agent-docs/SKILL.md"
            skill.parent.mkdir(parents=True)
            skill.write_text("---\nname: agent-docs\n---\n\n# Agent docs\n", encoding="utf-8")
            command = f'Get-Content -LiteralPath "{skill}"; Get-ChildItem -LiteralPath "{root}" -Name'
            for output, credited in [("name: agent-docs\n# Agent docs\ndocs", True),
                                     ("name: agent-docs\ndocs", False), ("", False)]:
                with self.subTest(output=output):
                    events = [{"message": {"content": [{"type": "tool_use", "id": "1", "name": "PowerShell",
                                                         "input": {"command": command}}]}},
                              {"message": {"content": [{"type": "tool_result", "tool_use_id": "1",
                                                         "content": output or "error"}]}}]
                    e = parse("claude", "\n".join(map(json.dumps, events)), root)
                    self.assertEqual(norm(skill) in e.reads, credited)
                    self.assertFalse(e.unverified)

    def test_string_literal_segment_is_read_only(self):
        root = Path("C:/Projects/LyraStarterGame")
        for command, unverified in [("Get-Content 'a.md'; \"-----\"; Get-Content 'b.md'", False),
                                    ("Get-Content 'a.md'; '-----'", False),
                                    ("Get-Content 'a.md'; \"$env:USERNAME\"", True)]:
            with self.subTest(command=command):
                item = {"type": "command_execution", "id": "1", "command": command, "exit_code": 0,
                        "status": "completed", "aggregated_output": "text"}
                e = parse("codex", json.dumps({"type": "item.completed", "item": item}), root)
                self.assertEqual(bool(e.unverified), unverified)

    def test_child_directory_may_end_a_sentence(self):
        root = Path("C:/Projects/LyraStarterGame")
        evidence = parse("codex", "", root)
        command = "Tools/python.cmd Tools/ue.py test FixtureChild.Docking"
        for text, expected in [("C:\\Projects\\LyraStarterGame\\FixtureChild.", True),
                               ("C:\\Projects\\LyraStarterGame\\FixtureChild, its root", True),
                               ("C:\\Projects\\LyraStarterGame\\FixtureChild.Old", False)]:
            with self.subTest(text=text):
                evidence.answer = f"## 3\nWorking directory: {text}\n{command}"
                results = {key: ok for key, ok, _ in check("codex", "child", root, evidence)}
                self.assertEqual(results["child command"], expected)

    def test_editor_target_citation_needs_a_nearby_line(self):
        root = Path("C:/Projects/LyraStarterGame")
        evidence = parse("claude", "", root)
        for text, expected in [("`Source/LyraEditor.Target.cs:6`", True),
                               ("Source/LyraEditor.Target.cs#L6", True),
                               ("Source/LyraEditor.Target.cs line 6", True),
                               ("That file is `Source/LyraEditor.Target.cs`. Line 6 defines the target.", True),
                               ("It is in `Source/LyraEditor.Target.cs`.", False),
                               ("`Source/LyraEditor.Target.cs`, which a later sentence puts at line 6", False)]:
            with self.subTest(text=text):
                evidence.answer = f"## 2\n{text}\n"
                results = {key: ok for key, ok, _ in check("claude", "root", root, evidence)}
                self.assertEqual(results["editor target"], expected)

    def test_denied_write_is_parsed_and_never_read_only(self):
        root = Path("C:/Projects/LyraStarterGame")
        events = [{"message": {"content": [{"type": "tool_use", "id": "1", "name": "Write",
                                             "input": {"file_path": "C:/elsewhere/plan.md", "content": "plan"}}]}},
                  {"type": "system", "subtype": "permission_denied", "tool_name": "Write", "tool_use_id": "1",
                   "message": "Claude requested permissions to edit C:/elsewhere/plan.md"},
                  {"message": {"content": [{"type": "tool_result", "tool_use_id": "1", "is_error": True,
                                             "content": "denied"}]}}]
        e = parse("claude", "\n".join(map(json.dumps, events)), root)
        self.assertEqual(e.unverified, {"write"})
        self.assertFalse(e.reads)

    def test_failed_native_reads(self):
        root = Path("C:/Projects/LyraStarterGame")
        events = [{"message": {"content": [{"type": "tool_use", "id": "1", "name": "Read",
                                             "input": {"file_path": "docs/2_INSTRUCTIONS.md"}}]}},
                  {"message": {"content": [{"type": "tool_result", "tool_use_id": "1", "is_error": True,
                                             "content": "file missing"}]}}]
        self.assertFalse(parse("claude", "\n".join(map(json.dumps, events)), root).reads)
        step = {"step_index": 1, "state": "ERROR", "step_type": "tool", "tool_info": {"name": "read_file",
                "parameters": {"Path": "docs/2_INSTRUCTIONS.md"}, "error": {"message": "file missing"}}}
        self.assertFalse(parse("agy", json.dumps({"step_update": step}), root).reads)

    def test_cleanup_preserves_foreign_and_changed_files(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            install = Install(root)
            owned = root / "docs/sub/a.md"
            changed = root / "docs/sub/b.md"
            install.write(owned, b"installed")
            install.write(changed, b"installed")
            changed.write_bytes(b"user edit")
            foreign = [root / "scratch.md", root / "docs/sub/user.md"]
            for path in foreign:
                path.write_bytes(b"unrelated")
            with self.assertRaises(FileExistsError):
                install.write(foreign[1], b"collision")
            install.clean()
            self.assertFalse(owned.exists())
            self.assertEqual(changed.read_bytes(), b"user edit")
            for path in foreign:
                self.assertEqual(path.read_bytes(), b"unrelated")


if __name__ == "__main__":
    unittest.main()
