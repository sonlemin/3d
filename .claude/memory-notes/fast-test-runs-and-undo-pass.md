---
name: fast-test-runs-and-undo-pass
description: "tools/ci.sh takes about 12 min since story 2.4 (2026-12-08); run named test files from a scratch runner copy, undo rules in copies of game/ from a script; the judge and wait-loop traps; an engine crash (DW-71) can end a run"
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
- Story 2.4 (2026-12-08): `tools/ci.sh` took 11 min 40 s (4134 tests, 20 show-me setups; the loudness check about 130 s for 15 clips); the test suite alone 8 min 38 s. The undo pass was 243 changes in three rounds. What went wrong, so it does not again:
  - **The judge must read only the runner's own line** (`FAIL  runner: <file>: does not load`) to call a copy "not loaded". Matching the words "Parse Error" or "does not load" anywhere mislabelled 13 caught changes, because two checks' own names contain "does not load". Keep the full output of every run that is not a plain catch (rounds 1 and 2 kept 200 characters, and a crash could not be read).
  - **I waited with `until ... ! pgrep -f "undo.py changes2"` and it never ended** (the loop's own command line matches), although the note below already said so; a day was lost. Wait on a result file (`until [ -s result.txt ]`) or on the background task's notification, never on `pgrep -f`.
  - A change list that is `exec`'d has no `__file__`: hand it in the scope.
  - `cd dir && ( A ) & ( B ) &` runs the second group in the wrong folder: give each background group absolute paths.
  - The engine's `--write-movie` sound track is a 32-bit WAV at 48 kHz, stereo (a 16-bit reader fails).
  - A change that "survives" may be the change's own fault (a fact stated twice in a file, only one taken out): rewrite the change before writing a test.
  - **An engine crash can end a run with no result** (DW-71: signal 11 on a thread of the engine's own, in `test_cry_audio.gd`, about 1 run in 200 with 5 engines at once, also on the tree before story 2.4). Run the change again; to measure it, run a no-op change (a text replaced by itself) a few hundred times through the same script, and the same on a `git archive` copy of the older tree.
  - Before the final CI the advisor asked for three things worth doing every time: re-run the changes of any file edited after its round; check the story's undo list item by item, not only the change ids; and remember the final CI is the first whole `ci.sh` on the new tree.

Related: [[tests-must-isolate-the-real-cue]].
