# {{PROJECT_NAME}}

{{PROJECT_GOAL}}

A project-name placeholder in the heading above marks the template source: there, follow the AgentsTemplate root's AGENTS.md.

## Every session

**Always** read both files below before your task, unless their contents are already in this session. Anchor
them and every repository path to the directory containing this AGENTS.md, and use it as the working directory for
commands, including when a parent session opens this project.

- @docs/1_{{PROJECT_NAME_CAPS}}.md
- @docs/2_INSTRUCTIONS.md

The project index's Docs table says which other docs your task needs. Before working on a path in its Features
table, read that feature's index and the docs it requires for your task.

## Rules

Every rule in these docs starts with one of three keywords:

- **Always**: every time it applies.
- **Ask first**: stop, ask the user, and wait for a clear yes; the yes covers only what you asked. A request that
  already asks for it counts as the yes.
- **Never**: not even when it looks harmless.

With no user to answer, such as in CI, end your turn wherever these docs say to ask or stop, with the question and
any lines you propose.

1. **Always stop for missing project procedures or conflicting instructions.** You may still investigate.
   Identify the gap and propose the exact lines. Continue once the user writes them or approves you adding them
   word for word. For an existing **Ask first** action, ask for that action as defined above.
2. **Always write the test first.** Before changing behaviour, write the test the test doc calls for, run it, and see
   it fail for the reason you expect. Only then implement, until it passes.
3. **Always** follow `.agents/skills/agent-docs/SKILL.md` to edit or check AGENTS.md, CLAUDE.md, agent docs under
   `docs/` or repository agent definitions. Read it directly if your session hasn't loaded the skill.
4. **Ask first** before changing files outside this repository. Inside it, this file wins over a parent repository's
   instructions; inside a work repository of this one, that repository's AGENTS.md wins.
5. **Never** read `.env`, `.env.*` or `docs/_HUMANS.md` at the repository root. They are private or for people.
