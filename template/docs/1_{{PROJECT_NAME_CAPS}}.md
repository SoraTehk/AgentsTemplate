# 1_{{PROJECT_NAME}}

## What and why

{{PROJECT_GOAL}}

**Not in scope:** nothing ruled out yet.

## Docs

Read the other docs your task needs by "Read when".

| Doc | Holds | Read when |
| --- | --- | --- |
| [2_INSTRUCTIONS](2_INSTRUCTIONS.md) | What to do for each task or action, and how: commands, tools, procedures | Every session |
| [3_CONVENTIONS](3_CONVENTIONS.md) | What code looks like: coding standard, vocabulary, architecture, contracts | Before writing or reviewing code |
| [4_TEST](4_TEST.md) | How tests are written: framework, where they live, naming | Before changing behaviour |

### Features

A feature's docs live in `docs/<Feature>/`; its index, `1_<FEATURE>.md`, is built like this file, and its other
numbered docs add to the root doc with the same number. **Never** pick one side of a conflict between the two: it is
two instructions conflicting, so the gate applies.

| Feature | Index | Code | Tests |
| --- | --- | --- | --- |

## Milestones

| # | Milestone | Outcome that proves it | Status |
| --- | --- | --- | --- |
| 1 | Project set up | A fresh copy builds using only the instructions | in progress |

**Now:** milestone 1.

## Prerequisites

| Tool | Version | Why |
| --- | --- | --- |
| Unreal Engine | *not set up yet*: the one the `.uproject`'s `EngineAssociation` names, registered on this machine | Builds, runs and tests the project; its Python runs our scripts |
| MSVC toolset and Windows SDK | *not set up yet*: the ones that engine version asks for | Unreal Build Tool compiles with them; a wrong toolset fails the Build in seconds |
| Rider or clangd (optional) | Rider with its MCP server connected to your agent, or a clangd your agent supports | Symbol lookup and diagnostics |

## Variables

None is needed. Set an override in the environment that launches your agent.

| Variable | Holds | Example |
| --- | --- | --- |
| `UE_ENGINE_DIR` | The engine's root folder, when the registry doesn't name it | `C:\Program Files\Epic Games\UE_5.8` |
| `UE_PROJECT_FILE` | The `.uproject`, when neither the root nor one folder below it holds exactly one | `C:\Projects\{{PROJECT_NAME}}\{{PROJECT_NAME}}.uproject` |
| `UE_EDITOR_TARGET` | The editor target, when `Source/` has neither `<Project>Editor.Target.cs` nor exactly one `*Editor.Target.cs` | `{{PROJECT_NAME}}Editor` |

## SESSION_FILES

The files the current work has changed or added since its base. The conventions apply to them first, and lint
runs on them.

**Base:** *not set up yet*.

## Layout

```text
Source/{{MODULE_NAME}}/    the game module
Content/                   assets, changed only through the editor
Tools/                     our own scripts, in Python, run through Tools/python.cmd
docs/                      agent docs; start at AGENTS.md
.agents/skills/            skills every agent shares
```
