# Each doc's own rules

They add to the shared rules in SKILL.md. A feature's doc follows the root doc's rules below, plus its own line.

## AGENTS.md and CLAUDE.md

- **Always** list the project index and the instructions in AGENTS.md as bare `- @docs/<file>.md` lines, outside
  any code span: Claude Code imports them, and every other agent reads them as paths. Keep AGENTS.md to rules every
  turn needs. Budget: ~45 lines.
- **Always** keep CLAUDE.md to `@AGENTS.md`, plus any Claude-only behaviour below it. **Never** repeat AGENTS.md
  content there: Claude Code loads CLAUDE.md instead of AGENTS.md whenever one exists.

## Claude Code subagents in .claude/agents/

- This repository's agent, used when a parent repository opens it with `--add-dir`. **Always** keep its `name`
  unique across every repository in the workspace, without ":", and its frontmatter valid YAML: Claude Code silently
  skips a file that breaks either.
- This repository's permissions and hooks don't apply inside a parent session. **Always** add `permissionMode`,
  `disallowedTools` or `hooks` frontmatter for any that must hold there too.

## The project index, 1_\<PROJECT>.md, and a feature's 1_\<FEATURE>.md

- **Always** prefix primary documents with their number and an underscore. For a subdivision, append an uppercase
  letter before the underscore, such as `1A_OVERVIEW.md`.
- **Always** name an index after its project or feature in ALL_CAPS, words split by underscores:
  `BuildingSystem` → `1_BUILDING_SYSTEM.md`. Its folder and heading keep the name as it is
  (`docs/BuildingSystem/`, `# 1_BuildingSystem`).
- **Always** change only the Docs table when a doc is added, removed or renamed; no other doc names it. The project
  index's rows for the docs created on demand:
  `| [5_DECISIONS](5_DECISIONS.md) | Why things are the way they are | Before reversing a choice or changing architecture |`
  `| [6_TODOS](6_TODOS.md) | Work deferred across sessions (not your in-session task list) | Before refactoring, or when you defer something |`
- What and why: grow it into two to four sentences: the problem, who has it, and what this project does about it.
- Features table, one row per `docs/<Feature>/` folder, listing every folder the feature owns (a feature in a plugin
  lives in `Plugins/<Plugin>/Source/<Module>/`), or "none" for tests it doesn't have yet:

  ```markdown
  | Feature | Index | Code | Tests |
  | --- | --- | --- | --- |
  | Inventory | [1_INVENTORY](Inventory/1_INVENTORY.md) | `Source/<Module>/Inventory/` | `Source/<Module>/Tests/Inventory/` |
  ```

- Milestones: status is one of done, in progress, next, parked. Delete done rows once nobody needs them. **Now**
  says what the current one has been checked by, and what not yet.
- Prerequisites: the exact version, and in "Why", what needs it and the error you see without it.
- Variables: name, meaning and an example only; each machine's values are its own.
- SESSION_FILES base: what the files are compared against, such as "commit 1a2b3c4, where branch feature/Inventory
  started". Update it when the next piece of work starts, and after any rebase or history rewrite.
- Layout: only folders whose purpose isn't obvious from the name.
- Budget: ~150 lines.

**A feature's index** also has:

- A Docs table, replacing "None yet", one row per numbered doc in its folder, in number order, worded like the
  project index's row for that number but about this feature only ("Its own tasks", "Before changing its behaviour").
- Status: planned, in progress, done or parked.
- Contract: what other code and other features may rely on: public types, interfaces, delegates, gameplay tags, data
  formats. Another feature relies on nothing else.
- How it works: what runs where (server, owning client), in what order. Name the class a reader should open first.
- Layout: its content folders, and what each of its code folders holds.

## 2_INSTRUCTIONS

- **Always** write one row per thing an agent does. A "how" that doesn't fit its cell goes in a section below the
  table, linked from its row.
- **Always** write a command as one PowerShell line, in a code span in its row's "How" cell, that runs as written
  from the repository's root, with `<name>` for one argument that changes. **Never** write a machine path into it.
- **Always** run an engine program or a script of ours through `Tools/python.cmd`, with forward slashes: a new engine
  command becomes a `Tools/ue.py` subcommand, anything else a `Tools/<script>.py`. **Never** start a command with a
  program named by a variable (`& "$env:UE_ENGINE_DIR\..."`): Claude Code can't save an approval for one.
  Extra Unreal Build Tool flags go after `build` or `clang-db`, written out in the row.
- **Always** make "Done when" say what success prints; our scripts end with `exit <code>`.
- Known noise: each entry names the decision that says why, and the command that prints it filters it out.
- Budget: ~200 lines. A feature's: ~100, holding what that feature alone needs; a task or command two features share
  goes in the root's.

## 3_CONVENTIONS

- **Always** keep rules repository-wide: a rule about one feature goes in that feature's conventions.
- **Never** restate the coding standard, or what a formatter, linter or compiler warning enforces: name the tool.
- **Always** list every term of the project's own in the Vocabulary:

  ```markdown
  | Term | In the code | Meaning |
  | --- | --- | --- |
  | Item | an actor with a `UInventoryItemComponent` | Something the player can pick up and carry |
  ```

- Scope, in a codebase older than these rules: "**Scope:** SESSION_FILES, plus \<folders already written to these
  rules>. Any other file adopts them when it is next changed. **Exception:** \<legacy files a change barely touches>
  keep their own style, and the change matches them."
- Architecture, once there are modules of our own: list them with arrows meaning "may depend on", such as
  `<Project> → InventoryPlugin → Engine`.
- Contracts, one row per seam with a parent, child or sibling repository. The owner is the side whose change forces
  the other to follow:

  ```markdown
  | Contract | Producer → consumer | Owner | Spec |
  | --- | --- | --- | --- |
  | Inventory plugin API | `InventoryRepo` → `<Project>` | `InventoryRepo` | That repository's feature doc |
  ```

- Budget: ~200 lines. A feature's: ~100, only rules about that feature.

## 4_TEST

- **Always** keep it to what an agent needs to write a test here; how to run tests is in the instructions.
- A row for tests that need a ticking world:
  `| Needs a world | Functional test: an AFunctionalTest in a test map | Content/Tests/<Feature>/ | FTEST_<Subject> |`
- No automated tests yet, on purpose: record it as a decision (how every change is still tested meanwhile, and when
  to revisit), and say so here.
- Budget: ~60 lines. A feature's: ~40, only framework rows that differ from the root's.

## 5_DECISIONS

- **Always** say what holds now: edit a decision in place when it changes, merge entries that decide the same thing,
  and delete one that no longer holds. **Never** add an entry that supersedes another, and **never** reuse a number.
- **Never** record a choice that had no real alternative, or one this template already makes: its README explains
  those. **Always** say what was rejected and why. Under ~10 lines each.
- Format: `## D-00N: <the decision, as a statement>`, then Context, Decision, Rejected, Revisit when.
- A feature's are numbered on their own and cited as "\<Feature> D-00N". Budget: ~100 lines.

## 6_TODOS

- **Never** list work an agent needn't know about while editing: this is not a backlog, and features and bugs belong
  in the issue tracker. An item is here so nobody "fixes" it halfway by accident.
- **Always** say why an item waits. Delete it when it's done; if finishing it settled a question, record a decision.
- Format: ``- **Area**: what. Why it waits. `where/` (YYYY-MM-DD)``, under its section: Rename, Restructure,
  Debt or Docs. The date is when it started waiting.
- Budget: ~80 lines, a feature's too.
