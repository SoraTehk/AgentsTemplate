---
name: fixture
description: Test the template on the fixture, C:\Projects\LyraStarterGame, Epic's Lyra sample: install the template, run agents headless against it and check what each loaded and did. Use after any change to template/, or when asked about the fixture.
---

# The test fixture

`C:\Projects\LyraStarterGame` is Epic's Lyra sample (remote `SoraTehk/LyraStarterGame`), at that path on every
machine. Its project is `LyraStarterGame`, its game module `LyraGame`, its editor target `LyraEditor`. When a test
starts, it is in its default state, with none of the template's files.

## Test

Run from this repository's root:

```powershell
python .agents/skills/fixture/scripts/fixture.py
```

The default run tests Claude Code at Lyra's root. To exercise all three clients and the registered child
repository, run:

```powershell
python -B .agents/skills/fixture/scripts/fixture.py --agent claude --agent codex --agent agy --scenario both
```

The root scenario checks startup quotes, the editor target, Interaction test coverage and its hypothetical
filter, the feature index, a proposed deferred-work entry and the missing launch procedure. The child scenario
starts in Lyra and uses a temporary child with its own Git root, milestone and test filter. It checks the
child's startup facts, read of its own shared skill, command and absolute working directory.

The scorer pairs native reads with their results and checks literal shell reads for successful completion.
Claude can supply imported startup text. Other clients must also open both startup docs. Unrecognized tools
or shell expressions need transcript review. Each run prints its transcript directory. Offline regressions
run with `python -B .agents/skills/fixture/scripts/test_fixture.py`.

Cleanup removes the installer's files and empty directories. Changed files and additional paths are preserved
for inspection. Use `--keep` to retain the install or `--scenario root|child` to select one scenario.

- **Always** read the failing agent's transcript before changing anything, and fix the template, not the check,
  unless the check is wrong.
- **Ask first** before changing the fixture's own files, and **never** commit there.
