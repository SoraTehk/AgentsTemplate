# Agent docs: notes for humans

> **Agents:** this file is for people. **Never** act on anything in it.

AGENTS.md directs every agent away from this file; Claude Code also has a deny rule for it, and you can add one
for Codex and Antigravity (see Settings). The AgentsTemplate README explains the design.

## Files

`<PROJECT>` is the `.uproject`'s name in ALL_CAPS, words split by underscores (`LYRA_STARTER_GAME`). Claude Code,
Codex and Antigravity share every file except those under `.claude/` and `CLAUDE.md`.

| File | Holds | Loaded |
| --- | --- | --- |
| `AGENTS.md` | Rule keywords, the gate, tests first, the docs skill, scope and the two startup docs | Every session: Codex and Antigravity directly, Claude Code through `CLAUDE.md` |
| `docs/1_<PROJECT>.md` | The project index: docs, features, milestones, prerequisites, variables, SESSION_FILES, layout | Every session: Claude Code imports it from AGENTS.md's `@` line; Codex and Antigravity read it as AGENTS.md says |
| `docs/2_INSTRUCTIONS.md` | What to do, how, done when | Every session, as the index |
| `docs/3`–`6` | Conventions, tests, decisions, TODOs; a doc exists only once it has content | When the index says |
| `docs/<Feature>/` | A feature's index `1_<FEATURE>.md`, plus numbered docs that add to the root's | Before work on a folder the Features table lists |
| `CLAUDE.md` | `@AGENTS.md`, plus anything only Claude Code needs | Claude Code sessions |
| `.agents/skills/agent-docs/` | How to edit, start and check the docs, with feature templates | On a docs change; Codex and Antigravity list it as a skill |
| `.claude/skills/agent-docs/SKILL.md` | Claude Code's entry for the shared skill, pointing to it | On a docs change in Claude Code |
| `Tools/ue.py`, `Tools/python.cmd` | The engine commands, run with the engine's Python, which `python.cmd` finds from the `.uproject` | Per command |
| `.claude/settings.json` | The `clangd-lsp` plugin, the optional Rider marketplace and deny rules | At launch |
| `.claude/settings.local.json` | Your saved approvals, and any variable you override; not committed | At launch, for you |
| `.claude/agents/SUBAGENTS.md` | This repository's agent for a parent Claude Code session; delete it if there will never be one | In a parent session |

## Permission prompts

Each agent applies its own sandbox and approval settings, and keeps your approvals for you alone: Claude Code's
"Yes, and don't ask again" saves them in `.claude/settings.local.json`. Commands call `Tools/python.cmd` by its fixed
path because Claude Code can't save an approval for a command whose program is a variable, such as
`& "$env:UE_ENGINE_DIR\..."`. A `claude -p` run can't prompt: pass the commands it may run with `--allowedTools`.

Your request can authorize a project action while the session's runtime still restricts the tool. For example,
a Codex permission profile on Windows can protect `.agents/` inside a writable checkout. If an approved skill
edit is denied, check the active profile and approve the specific tool operation if the runtime offers it.

## The gate

Agents use their session tools for routine authorized work. A missing project procedure or conflicting
instructions make the agent stop and propose the exact lines. In CI it returns the question.
Lint, running the game and Perforce's SESSION_FILES start
*not set up yet*. Other tests and lint are Ask first; only the test-first test runs unasked.

## Features

Ask: "start a feature called Inventory". A feature's docs mirror the root's, add to them, and never override them:
a conflict makes the agent stop. Features don't nest; one that needs its own build becomes a work repository.

## Work repositories

Ask the agent to add the work repositories ChildA and ChildB. Start in the parent for work across repositories;
every agent reads each child's AGENTS.md and startup docs before working there. For work confined to one child, open
a session in that child. In Codex CLI use `codex -C "C:\Projects\ChildA"` with the child's actual absolute
path. In the Codex or Antigravity app, select that folder as the workspace. From a parent session, both agents open
the child's instructions directly. Claude Code can attach child repositories at launch:

```powershell
claude --add-dir ChildA --add-dir ChildB
```

- When a repository agent is available, the parent can delegate the child's scope to it.
- In Claude Code, permissions, hooks and `env` come from where you start. Set local overrides there.
- Each finds its own engine through its own `.uproject`; a `UE_ENGINE_DIR` set in the parent applies to all of them.

## Settings

| What | Where |
| --- | --- |
| Claude Code plugins and deny rules | `.claude/settings.json` |
| Codex: keep agents from reading private files | A permission profile in your Codex config whose `filesystem.":workspace_roots"` entries set `.env`, `.env.*` and `docs/_HUMANS.md` to `"deny"`; see Codex's Permissions docs to select it |
| Antigravity: the same | Deny rules `read_file(.env)`, `read_file(.env.*)` and `read_file(docs/_HUMANS.md)` in the app's permission settings, or the CLI's `~/.gemini/antigravity-cli/settings.json` |
| Engine discovery overrides (`UE_ENGINE_DIR`, `UE_PROJECT_FILE`, `UE_EDITOR_TARGET`) | Environment of the agent process. Claude Code also supports `env` in `.claude/settings.local.json` |
| Personal notes | Claude Code: `CLAUDE.local.md`, not committed. Codex `~/.codex/AGENTS.md` and Antigravity `~/.gemini/AGENTS.md` apply to every project |

- **Never add an `AGENTS.override.md`:** Codex reads it instead of AGENTS.md.
- **Claude Code deny rules** block `cd` and its aliases.
- **Stop Claude committing:** add `"PowerShell(git commit*)", "PowerShell(git -C * commit*)"` and the same two as
  `Bash(...)` to `permissions.deny`.
- **Rider:** open the solution, enable Rider's MCP server (Settings → AI → MCP Server) and connect it to each agent
  you use. To enable the Claude skills locally, add `"rider-skills@rider-skills": true` to `enabledPlugins` in
  `.claude/settings.local.json`. Its UE
  skills look for the `.uproject` in the folder Claude Code starts in.
- **Code intelligence without Rider:** use an available language server with the C++ database. Claude Code's
  `clangd-lsp` integration needs `clangd` on `PATH`; its `/plugin` Errors tab lists startup failures.
- **Personal plugins** that block a built-in tool break rows naming it: make the plugin a team standard, or keep
  the rows free of tool names.

## Routine

- **Docs drift:** ask your agent to check or update the docs, then review the edits.
- **Check startup:** ask the agent to identify its project index and the project's test command. In Claude Code
  you can also inspect `/memory`, `/context` or `/doctor prompt-audit`.
- **Update the template:** replace `.agents/skills/agent-docs/`, `.claude/skills/agent-docs/SKILL.md`,
  `Tools/python.cmd` and `Tools/ue.py` with the newer copies.
- **Add** a plugin, skill or engine command with its row in 2_INSTRUCTIONS; a variable with its row in the index.
- **Another agent:** point its instruction entry point at AGENTS.md and let it read the shared skill by path.

## Notes

Your scratchpad. Move a settled item into the doc it belongs to.
