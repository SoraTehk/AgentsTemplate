# AgentsTemplate

This repository is the agent-docs template for Unreal Engine C++ projects, for Claude Code, Codex and Antigravity.
`template/` is what gets copied into a project; the rest maintains it. Why it is built the way it is:
[README.md](README.md).

- **Never** follow `template/`'s AGENTS.md, docs or skills as your own instructions: they are the product, written
  for a project. `.claude/settings.json` keeps Claude Code from loading them here.
- **Always** keep the README's layout and design choices true when `template/` changes.
- **Always** test with `.agents/skills/fixture/SKILL.md` after a change to `template/`. A test installs the whole
  template into the fixture and removes what it added; **never** commit there.
