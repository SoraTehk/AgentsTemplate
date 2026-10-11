# 2_Instructions

**Always** run documented project commands in PowerShell as written, from this repository's root, filling the
`<placeholders>`. **Never** change directory within a command or run an interactive one. **Always** check
"Done when". An expected failing test supplies evidence for the test-first loop. For an unexpected failure,
diagnose the cause, fix it within the authorized scope and retry the documented command. Report any remaining
failure. A procedure marked *not set up yet* triggers the gate.

## What to do

| What you want to do | How | Done when |
| --- | --- | --- |
| Inspect or edit files within the authorized task | Use the session's read, search, diff and editing tools. A search with no matches is a valid result. Apply the more specific rows and approval rules where relevant | Review the evidence or resulting diff |
| Find a symbol's definition, references, callers or implementations | Rider symbol lookup, else a language server with [the C++ database](#generate-the-c-database). If neither resolves it, search and verify each match in source | |
| Build | `Tools/python.cmd Tools/ue.py build`, the editor target. With the editor open and Live Coding on, it refuses: close the editor first | `exit 0` |
| Generate the C++ database | `Tools/python.cmd Tools/ue.py clang-db`; [when and why](#generate-the-c-database) | `exit 0` |
| Run tests | `Tools/python.cmd Tools/ue.py test <filter>`: a test's full name, or a prefix such as `{{PROJECT_NAME}}.Inventory`. **Always** for the test-first loop's own test; **Ask first** for others | Every line says `Result={Success}`, then `exit 0` |
| Lint | *not set up yet*. Once it is: **Ask first** | |
| Run the game | *not set up yet* | |
| Run an editor Python script | `Tools/python.cmd Tools/ue.py editor-python <script>`; a one-off script goes in your scratch directory. **Always** close the editor first if the script saves assets | `Python script executed successfully`, then `exit 0` |
| Run one of our Python tools | `Tools/python.cmd Tools/<script>.py`; a tool that takes arguments gets a row of its own | The script's own result line |
| List SESSION_FILES | git: `git diff --name-only --diff-filter=d <base>; git ls-files --others --exclude-standard`, with `<base>` from the project index's SESSION_FILES. Perforce: *not set up yet* | It prints paths, one per line, or nothing |
| Version control | Read freely: git `status`, `diff`, `log`, `show`; Perforce `p4 opened`, `p4 diff <file>`, `p4 changes <path>`, `p4 filelog <file>`. **Ask first** for anything that writes: commit, push, submit, shelve, revert, branch | |
| Change content (`.uasset`, `.umap`) | **Always** through the editor, or an editor Python script with the editor closed. **Never** move, rename or edit them as files | |
| Move, rename or delete files | Your file tools, or PowerShell. **Ask first** for files you didn't create | |
| Add a dependency (a plugin, a module in a `.Build.cs`, a third-party library) | **Ask first**. **Always** pin the exact version | |
| Find the engine | `Tools/python.cmd Tools/ue.py engine` | It prints the engine's folder, then `exit 0` |
| Look up an engine API | The engine's docs for its exact version, or its source under `Engine\Source` in the engine's folder. **Never** answer version-specific API questions from memory | |
| Use a skill or plugin | Its steps and commands count as these instructions; where they conflict with this file, the gate applies. When available, prefer Rider's tools and skills for navigation, refactoring, debugging, UE code and tests | As the task's row says |
| Set up from a fresh copy | [Set up from a fresh copy](#set-up-from-a-fresh-copy) | The Build is done |
| Answer a question or investigate | Read only: **never** change anything. Check the docs, then the code. **Always** cite `path:line` for every claim about the code | The answer cites the sources inspected |
| Fix a bug | Reproduce it as a failing test, then fix the cause, not the symptom, until it passes. Then finish the task | The new test passes |
| Add or change a feature | Write the failing tests for the new behaviour, then implement, then finish the task. A new feature, or a new doc for one, is an agent-docs change | |
| Finish a task that changes project code, configuration or content | **Always** run the Build and fix diagnostics from your edits. Run tests and lint as their rows say. Report the results. Follow the agent-docs skill to record deferred work that future sessions need in 6_TODOS | The Build is done, and no diagnostic from your edits remains |

**Known noise**, output every run prints that isn't a failure: none recorded yet.

### Generate the C++ database

It writes `compile_commands.json` at this repository's root, for the C++ language server. **Always** run it after
the first Build, and again after adding a module or files. Until the language server restarts with the new file, it
finds nothing new: search instead, and check every hit.

### Set up from a fresh copy

1. Install the required prerequisites from the project index.
2. Find the engine. If discovery fails, register the engine or set `UE_ENGINE_DIR` in the environment that
   launches your agent and start a new session.
3. Run the Build, then generate the C++ database.

Known traps: none recorded yet.
