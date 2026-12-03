---
name: fast-test-runs-and-undo-pass
description: "tools/ci.sh takes about 7 min (measured 2026-11-29; 10 min was measured 2026-11-22); run named test files from a scratch runner copy, and undo rules in copies of game/"
metadata:
  node_type: memory
  type: reference
  originSessionId: d0191b31-4cea-4501-b2be-125df3fcf63b
  modified: 2026-11-22T11:53:16.852Z
---

Measured 2026-11-22 during story 1.6's code review on Sonlm's server:

- `tools/ci.sh` (and so the pre-commit hook on any commit touching `game/`) takes about 10 minutes. `test_bot_nights.gd` alone is about 8 of them; all the other watch test files together run in about 15 s.
- A foreground command is cut off at 10 minutes, so run CI and commits that touch `game/` in the background, one at a time. Never start a second godot run on the real tree while one is going (a second `ci.sh` re-imports under the first).
- To run only some test files: copy `game/tests/run_tests.gd` to the scratchpad, filter its `paths` by `OS.get_cmdline_user_args()`, and run `godot --headless --path game -s <scratch copy> -- test_warden test_hands`. Nothing in the project changes.
- The "each rule undone on its own" pass ([[end-of-story-chores-automatic]]): `game/` is about 8 MB with its `.godot` folder, so copy it to the scratchpad once per undone rule, change the copy, and run the named test files there, several copies in parallel. The project tree is never touched, and 25 undone rules took about 3 minutes.
- Measured again 2026-11-28/29 (story 2.1): `tools/ci.sh` took 4 min 53 s before the story and about 7 min after it (the loudness check plays 13 clips, about 100 s). Still run it and `game/` commits in the background.
- The scratch runner should take its test names from an environment variable (`OS.get_environment("TESTS")`), not from user arguments: a test that opens the real `watch/main.tscn` reads the user arguments as launch switches.
- Give each undo copy its own `XDG_DATA_HOME` (copies share `user://` with the real tree otherwise), and run the pass from a script that lists each change as (file, old text, new text, test files); story 2.1's did 230 changes, 5 at a time, in about 6 minutes. Run the pass again on whatever a late task changes: story 2.1's re-cut made a credits check blind, and only the re-run saw it.
- Story 2.2's pass (2026-12-02): 330 changes in about 9 minutes, 5 copies at a time, in three rounds. Two things the first rounds missed, both raised by the advisor before the commit: (1) **count a catch only when a check failed**, not when the copy's test file did not load (a change that does not compile proves nothing: rewrite it); (2) **undo every guard too** (`if x != null`, `if bus < 0`, an early `return`). A guard whose state cannot happen is deleted; one that stays gets the test that reaches its state. An early return can survive because the engine tolerates what follows it (a player with no stream plays nothing): then test what the return protects, not only the outcome. The scratch runner also takes `ONLY` (test function names) beside `TESTS`, so one slow file's few new tests run in seconds.
- Story 2.3 (2026-12-03), 45 min of agent time before the commit: the baseline CI's 10 minutes were not idle. While it ran on the real tree, the failing tests were written and run in a scratch copy of `game/` (copied once the CI's import step was past), then copied over when the baseline ended; renders for the measured checks also ran from scratch copies beside a test run on the real tree. The undo script gives each change a group (`both`, `fast`, `bot`), so a change to a show-me setup does not wait for the bot tests: 107 changes in 9 min 52 s. After the final CI, touch nothing under `game/` until the commit (whose hook runs CI again) has landed; corrections found meanwhile go into a follow-up commit, never an amend.
- A wait loop of `while pgrep -f name` never ends when `name` is in the loop's own command line; wait on the background task's notification instead.
- `pgrep -f "a\|b"` matches nothing (pgrep takes `a|b`); check running engines with `pgrep -fa "ci.sh|run_tests|godot"`.

Related: [[tests-must-isolate-the-real-cue]].
