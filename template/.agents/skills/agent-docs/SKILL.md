---
name: agent-docs
description: Edit, create or audit this repository's agent docs (AGENTS.md, CLAUDE.md, docs/, .claude/agents/). Use for facts, rules, commands, recording a decision (5_DECISIONS), tracking deferred work (6_TODOS), starting a feature or its docs, and adding a work repository.
---

# Agent docs

The agent docs tell every coding agent how to work here. This skill is how to change them without making them worse.
It holds no facts about this project, so a newer template's copy can replace it whole.

## Pick the job

| Job | Do |
| --- | --- |
| Change a doc: a fact, rule, command, decision or TODO | The shared rules below, then that doc's own rules in [references/docs.md](references/docs.md). A root doc that doesn't exist yet, such as 5_DECISIONS or 6_TODOS: copy it from `assets/root/` and add its row to the project index's Docs table |
| Start a feature, or another numbered doc for one | [Start a feature](#start-a-feature) |
| Add a work repository to this one | [references/work-repositories.md](references/work-repositories.md) |
| Check the docs, or review after a large change | [references/check.md](references/check.md) |

## Shared rules

For every agent doc, a feature's included:

- **Always describe the present.** Edit what changed and delete what no longer holds, dates and "was" notes
  included; version control keeps the past.
- **Always give a fact one home** in the doc whose "Holds" column names it. Keep links between numbered docs in
  their indexes.
- **Always make the smallest true edit.** Write only facts you checked. **Never** write what the code, the compiler, a
  linter, the agent's built-in defaults or this template's own defaults already say.
- **Always start a rule with Always, Ask first or Never**, as AGENTS.md defines them, and give its why when it isn't
  obvious; a Never says what to do instead. **Never** phrase a rule another way ("must", "don't", "before doing",
  "only if", "unless the user asks"): something to do only on request is Ask first.
- **Always put a rule in the doc for its kind**: how to do something in the instructions, what code looks like in the
  conventions, how tests are written in the test doc. Only rules every turn needs go in AGENTS.md.
- **Always stay within the doc's budget.** Past it, cut, or move detail down into a feature's docs; **never** just grow
  the file. AGENTS.md, the project index and the instructions load every session: keep them well under theirs.
- **Never write an HTML comment in an agent doc** other than CLAUDE.md: an agent that opens the doc with a file tool
  sees it. Fill-in hints live in this skill.
- **Always write UTF-8 without a byte-order mark**: one hides a file's frontmatter from Claude Code.
- **Always follow the gate for the instructions**: add a line there only when the user wrote it, or approved it and
  you add it word for word.
- **Ask first** before deleting or moving content you didn't write in this task.
- **Never** keep an empty doc: create one when it first has content, and delete it, and its Docs table row, when it
  has none left.

## Start a feature

1. Copy `assets/feature/1_{{FEATURE_NAME_CAPS}}.md` to `docs/<Feature>/1_<FEATURE>.md`, replacing
   `{{FEATURE_NAME}}` with the feature's name, `{{FEATURE_NAME_CAPS}}` with that name in ALL_CAPS
   (`BuildingSystem` → `BUILDING_SYSTEM`), and `{{MODULE_NAME}}` with the module its code lives in.
2. Add its row to the project index's Features table, with every folder it owns: that table is where every agent
   finds a feature, and the only place its paths are listed.
3. Fill in what you know; leave the rest as the asset has it.

**Another numbered doc:** only once the feature has something of its own for it that the root doc with that number
doesn't hold. Copy it from `assets/feature/` the same way, and add its row to the feature's Docs table.

**Never** nest features. Split one that outgrows its folder into sibling features, or make it a work repository when
it needs its own build or release.
