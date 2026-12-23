---
baseline_commit: ca422972655b962f92056e27eb08b1677a7b498b
---

<!-- Story 2.8 of epic 2 (The ear). Written by gds-create-story on 2026-12-22 from epics.md draft 0.9. -->
<!-- Validation is optional. Run validate-create-story for a quality check before dev-story. -->

# Story 2.8: The town bell tolls from the town side, and the tally is chalked

Status: review

## Story

As the warden,
I want the town's bell to toll the wave at its start, from behind me, and to see a tally chalked for it at the town pier,
so that I always know which wave it is and which way is home.

Delivers: GDD Enemy Wave Design (the toll); Game Mechanics 1 (the cue table: the toll). FR30, FR93. GD-24. Architecture A6 (the toll), A10. DW-31.

**What the toll and the tally are** (for any reader who has not met the words): the town has a big bell, somewhere behind the gate, never seen. When a wave of the dead begins it rings: once for the first wave, twice for the second, up to six times. The ally, the helper who stays at the town end of the bridge, then chalks one line on a board there. So anywhere on the bridge the number of rings says which wave it is, and the side they come from says which way is home; back at the town end the board says it too.

**Which bell.** The GDD's landing also "holds the bell": that is the warden's **own** bell, rung by its rope (stories 5.5 and UX-18). It is not this one, and this story does not draw it. The town bell is a sound from one point in the town and nothing else.

## Acceptance Criteria

Copied from `epics.md` ("Epic 2: story detail", story 2.8), numbered for the tasks. The Decisions below say how each is read where the text leaves room.

1. **The toll.** Given a night's timetable, when wave *n* begins, then:
   - the town bell strikes *n* times, 90 ticks (1.5 s) apart, the first on the wave's first tick, each a `BELL_STRUCK` event with its stroke number;
   - the wave's clock starts at its first stroke (FR93).
2. **The stroke's sound.** Given a stroke, when it is carried out, then:
   - it sounds from the town (R6) on the `Town` bus, and turns with the warden's head like any placed sound;
   - it loses nothing with distance (R6), and `measure_watch_loudness --verify` measures it as played, through `Town`, and checks it is at least 23 LU under the cries, as the wind is (FR26; fails at 22.9);
   - the manual check confirms its strokes can still be counted at that level.
3. **The tally.** Given a toll, when its last stroke rings, then:
   - the ally chalks one tally on the board at the town pier (`TALLY_CHALKED`), and the board shows one stroke per wave so far, drawn in `landing_view`;
   - the tally is an `ALWAYS` cue, shown in every cue mode, and the board stands in the gate's light (story 2.7).
4. **DW-31.** Given DW-31, when the warden is far from the board, then the toll's count of strokes is the cue for the wave; the board is read up close.
5. **Bot nights.** Given bot nights over test timetables of one to six waves, when every tick is checked, then each wave has exactly its number of strokes and one tally, in order.
6. **Manual checks for Sonlm** (`--show=toll`; M1 to M3 below): each toll's strokes can be counted; each comes from behind when facing the far pier, and in front when facing the town; the bell stand-in reads as a bell; the board shows the tallies when walked up to.

## Decisions for this story

Readings taken while writing the story, where the documents leave room. Each is a starting point and can be overruled. The numbers rest on scratch trials ("Trial results"). The three marked **(asked)** were put to Sonlm as options on 2026-12-22, with pictures and recordings; Sonlm took the recommended option each time ("Decisions taken with Sonlm").

**The three that were asked**

- **D1. The big board, with the ally beside it. (asked)** Gray-box sizes and places, as rendered on the option page; not rules. World axes, the span's town end at z 0.

  | Piece | Place | Size |
  |---|---|---|
  | The board | centre (2.85, 1.5, 1.35), turned -115 degrees about the vertical from facing +z, so it faces the landing and a little the bridge | slate 1.5 x 1.05 x 0.03 m |
  | Its frame | 0.03 m behind the slate's centre | 1.6 x 1.15 x 0.04 m |
  | Its two legs | the board's x -0.75 and +0.75, 0.06 m behind, from the pier's stone up to the board's centre | 0.07 x 1.5 x 0.07 m |
  | The ally's body | feet (2.9, 0, 2.75), its middle 0.72 up | 0.46 x 1.44 x 0.3 m |
  | The ally's head | centred 1.6 up over the same feet | 0.24 x 0.28 x 0.24 m |

  Colours: slate (0.07, 0.07, 0.075), wood (0.2, 0.17, 0.14), chalk (0.92, 0.91, 0.86), the ally (0.1, 0.1, 0.11). All shaded: the gate's lamp lights them. Both stand past x 2.2, where the warden can walk no farther, on the pier's stone. The ally holds no lantern: a lit one was tried and reads as the warden's own flame.
- **D2. The higher bell. (asked)** The stand-in goes up an octave: `BELL_PRIME_HZ` in `game/tools/make_watch_stand_ins.py` from 174.6 to **349.2** (its comment: "near F4"). Through small speakers its strokes stand 9.0 LU over the wind on average, the old one's 5.3; on headphones the two are equal.
  - `uv run game/tools/make_watch_stand_ins.py` writes `town/placeholder_bell_1.wav` anew and leaves the other nine clips and all five `CREDITS.md` byte for byte as they are (tried in a scratch copy). The new file is the bell Sonlm heard. Its length (4.0 s), its `.import` and its credits row stay.
- **D3. No toll in the ten listening setups. (asked)** Their speaker listens are owed (DW-75), so the bell stays out of them. `ShowSetups.def_of()` sets `tolled_waves` to 0 for every name in `EARS_ONLY`, where it sets the def's name; nothing calls a setup's builder directly, so that is the one place. Every other night tolls. (The ten do get the ally's figure, an empty board, and the voice's new place: D11.)

**The toll (sim)**

- **D4. `NightDef.tolled_waves: int = 0`:** how many waves the town's bell tolls, from the first. `NightDefs.one_night()` sets 6; a bare def has none, so the lesson (2.9), the listening round (2.10) and most sim tests are silent. A count and not a yes or no, because the toll must end with the last wave. It is not a count of the timetable's waves: that stays DW-76's, for story 5.2.
- **D5. The toll is worked out, never stored (AD-35).** In `WaveRules`, static and pure, beside `wave_of()`; whole ticks and integer division (annotated as there):
  - `stroke_at(at_tick, def) -> int`: the number of the stroke that rings on that tick, from 1; 0 for none. With `wave = at_tick / wave_ticks + 1` and `into = at_tick % wave_ticks`, it is `into / 90 + 1` when `wave <= tolled_waves`, `into % 90 == 0` and that number is at most `wave`.
  - `tallies_at(ticks_run, def) -> int`: how many tallies are on the board once that many ticks have run. Wave n's is chalked on tick (n - 1) x (wave_ticks + 90), so it is 0 for 0 ticks and else `(ticks_run - 1) / (wave_ticks + 90) + 1`, at most `tolled_waves`. A consumer asks with `sim.tick`, which `advance()` has already moved on.
  - **Both return 0 at once when `tolled_waves` is 0, before any division:** a bare def's wave is 0 ticks long, and `toll_problem()` has nothing against it.
  - Both checked against a plain list of strokes: 1,225,980 comparisons, no difference ("Trial results").
  - `WaveConstants.TOLL_GAP_S: float = 1.5` (GD-24; tuned at gate 2), in ticks as `NightTicks.of(WaveConstants.TOLL_GAP_S)` in the toll's own functions, which take the def alone (code review: a field `NightTicks.toll_gap` stood beside it and no rule read it; taken out). Not `WARNING_GAP_S`, though both are 1.5: they are two rules.
  - Order in step 5: `NIGHT_STARTED`, then the stroke, then the tally on the toll's last stroke, then the gate (`WaveRules.tick()`). A wave's first stroke is on its first tick by construction, which is FR93. No state is added and the checksum does not change.
- **D6. `WaveRules.toll_problem(def) -> String`.** Empty for a def that tolls nothing. A problem when `tolled_waves` is under 0; when the wave is not a finite number or is under a tick; when it is over 8, as many strokes as the board holds; and when there is more than one and `tolled_waves * 90 > wave_ticks`. That last line keeps every toll apart: at least 3 s, two gaps, go by between one toll's last stroke and the next one's first (six waves need at least 9 s each). (Corrected by the code review: the first rule, `(tolled_waves - 1) * 90 >= wave_ticks`, let two tolls come one gap and a tick apart, which is heard as one of eleven; and it had no upper limit.) The sim reports `wave.bad_toll` once as it is built, beside `_apply_timetable()`, and `stroke_at()` and `tallies_at()` then give 0.
- **D7. Two events, on their own `Fields:` lines.**
  - `BELL_STRUCK`: `sound` is the row (`WaveRules.TOLL_SOUND`, `&"town_bell"`), `amount` the stroke's number, from 1. Fields: t, sound, amount.
  - `TALLY_CHALKED`: `amount` is how many tallies the board now holds. Fields: t, amount. On the same tick as the toll's last stroke and right after it.
  - `NightTrace.line()` prints them `  0.000 BELL_STRUCK       stroke 1` and `  0.000 TALLY_CHALKED     tally 1` (its last branch would print nothing useful: no `id`, section 0; `amount` is a float, printed whole).

**The stroke's sound**

- **D8. Where it comes from: `SpanGeometry.town_bell_place()`.** On the centre line, `TOWN_BELL_BEYOND` 20.0 m past the landing's town edge (R6), at the warden's eye height. World (0, 1.6, 24) on every night. Its height cannot be heard: the engine pans by the flat direction.
- **D9. A row, and an arm in `SfxAudio`.** `[&"town_bell", "town/bell", &"Town", &"tally_chalked", NightTypes.Cue.ALWAYS]`.
  - `SfxAudio.on_tick()` carries out `BELL_STRUCK` as well. `_start()` picks the place by the event's kind, one arm each: the dead's cry place, the ally's, the bell's.
  - `SoundConstants.NO_DISTANCE_LOSS_BUSES` becomes `[ALLY, TOWN]`. No rear shadow (R6: "like any placed sound"; `SfxAudio` has none).
  - Eight players are enough: at most three strokes (4.0 s of ring, 1.5 s apart), two ropes and one line of the ally's sound at once. Two comments say "at most four ropes" (`SFX_PLAYER_COUNT`, `_free_player()`): warnings start 1.5 s apart, so it is two. Correct them.
- **D10. How loud: `SOUND_LEVEL_LU[&"town_bell"] = -28.5`,** the level Sonlm heard. The floor of 23 LU is judged on the **toll**, not on one stroke: strokes ring into one another, and a toll of six is 4.8 LU louder than one stroke.
  - The tool gets one pure function: `toll_frames(stroke, strokes, gap_s, rate) -> PackedVector2Array`, the recording of one stroke laid over itself. (Exact: `Town` holds no effect and Master's is at rest, so sounds only add.) Its loudest 3 s come from the wind's own `loudest_window_lufs()`, its margin from `ambience_margin_lu()` and `floor_cries()`, its verdict from `ambience_ok()`.
  - `loudest_window_lufs()` wants the length **without** its 3 s of tail: hand it `frames.size() / rate - AMBIENCE_WINDOW_S`.
  - The strokes are `NightDefs.one_night().tolled_waves` and the gap `WaveConstants.TOLL_GAP_S`, never typed again.
  - Judged by the sound's id, not by its bus: story 3.6 puts the town's windows on `Town` too. `_measure()` must hand back the recording it read, not only its number.
  - Every mode prints the toll's loudest 3 s and how far they are over one stroke (about 4.8 LU), as it does for the wind. `--verify` also prints the margin under the quietest cry and fails under 23. Expected: about 23.6 LU (23.7 under the cries' target, and the quietest cry sits 0.1 under that), gain about -27.5 dB.
  - Each sound is judged by itself, as criterion 2 says. The wind and a toll together, both at their loudest, are 20.9 LU under the quietest near cry (worked out; 20.8 before the code review, a rounding): recorded in DW-85, not a failure here.
  - `--write` makes `audio/watch/town/loudness.json`. Without it the bell plays 27.5 dB too loud (DW-68).

**The board, the ally and the checks**

- **D11. The places come from `SpanGeometry`:** `tally_board_place()` with its turn and size as constants, and `ally_feet()`, each measured from the landing's town edge like the gate's. `ally_place()` becomes the figure's head, `ALLY_HEIGHT` over `ally_feet()`: (2.9, 1.6, 2.75). So the ally's **voice moves 1.17 m** in every night, the ten listening setups too: 2 to 4 degrees to the side from where their wardens stand, 22 from the middle of the landing. `ALLY_INSET` goes.
- **D12. `LandingView` draws them and becomes a consumer.**
  - `on_tick()` reconciles (AD-49): it asks `WaveRules.tallies_at(sim.tick, sim.def)`, and `CueRules.is_shown()` with the row's class, as `NightCaption` does, and adds or takes away strokes until the board holds that many. It never reads `TALLY_CHALKED`. A stroke that is drawn is not made again.
  - The strokes are the forearm's tally, bigger: `HandsView.strokes(count)` scaled so that `STROKE_GAP` becomes 0.18 m (x 22.5). A stroke is 0.6 x 0.06 x 0.02 m on the slate's front; the first stands 0.51 m left of the middle; the fifth lies across the four at `HandsView.ACROSS_ANGLE`, 1.3 times as long, as on the forearm. Do not write a second layout.
  - Parts are built with `SpanView.box()` inside one turned `Node3D`.
  - `night.gd` adds its consumer right after the span view's.
  - No chalk sound: neither the GDD nor the architecture names one, and AD-45 gives no sound without a row.
- **D13. The setup `toll`** (the 27th): from mid-span facing the far pier (`_warning_start()`), four waves of **20 s** (`wave_s` 20.0, `lull_from_s` 10.0, `tolled_waves` 4), no warnings, the wind. The epic says story 2.5's 50 s; 20 s makes the whole check about 75 s long instead of nearly three minutes (Sonlm, 2026-12-22: "way too much playtest"). No warnings, so nothing but the bell is counted.
- **D14. The bot path `toll`:** six waves of 10 s, one Grappler due 0.5 s into each, so the toll is checked beside the gate; 3,600 ticks. It sets `tolled_waves`, `wave_s` and `lull_from_s` itself, as `calls` does: on four sections the bot's def is a bare one, with no toll. In `_seeds_of()` with `crowd`, `calls` and `cues` (seed 1 alone, and a two-seeds test).
- **D15. `TollCheck`** (`tests/watch/toll_check.gd`): the per-tick check on every bot path, with its own arithmetic from the def's wave length and tolled waves (its own 90, never `WaveRules`). It is handed that tick's strokes, tallies and what `tallies_at()` gives, and has one problem line for each: `stroke:`, `tally:`, `order:` (the tally after its stroke), `board:`.

## Tasks / Subtasks

Build order (AD-46): failing tests, then constants, types and rules; the sim part passes before anything is drawn or heard; then sound, views, the bot, the setup.

- [x] **T0. Baseline**
  - [x] No CI run is needed: `game/` and `tools/` are unchanged since `a74fe02`, whose own hook ran the whole CI (5770 tests, 106 expected, 26 setups, spread 0.11 LU). Check that `git diff --name-only a74fe02..HEAD -- game tools` is still empty.
  - [x] Look for another engine on this tree first (`pgrep -fa "ci.sh|run_tests|godot"`); leave other projects' processes alone.
  - [x] Save the traces of all 24 night setups, as story 2.7's T0 did, for T11.
  - [x] Build in a scratch copy of `game/` with its own `XDG_DATA_HOME`, and `rsync -rc --exclude .godot/` it over at the end.
- [x] **T1. Failing tests first, and the list of tests the change moves** (AC 1, 5)
  - [x] The new tests of `test_waves.gd` and `test_night_sim.gd`, with spec values written out. See them fail, and record how.
  - [x] A throwaway copy with only the def's 6, the events and the row: run every test file and list what fails. That list is what "Tests that pin what changes" must cover.
- [x] **T2. Constants, types and rules** (AC 1; D4 to D7): `NightDef.tolled_waves`, `NightDefs.one_night()`; `WaveConstants.TOLL_GAP_S`; `NightTicks.toll_gap`; `NightEvent`'s two kinds; `WaveRules.TOLL_SOUND`, `stroke_at()`, `tallies_at()`, `toll_problem()`; `NightSim` (step 5 and `wave.bad_toll`); the header of `wave_rules.gd`, which still says no wave event is emitted.
- [x] **T3. The geometry** (AC 2, 3; D1, D8, D11): the bell's, the board's and the ally's places; `ALLY_INSET`'s comment and the constant itself.
- [x] **The sim part is green here** (`test_waves`, `test_night_sim`, `test_span_geometry`), before T4.
- [x] **T4. The stand-in and its sound** (AC 2; D2, D9, D10), in this order:
  - [x] `BELL_PRIME_HZ`; `uv run game/tools/make_watch_stand_ins.py`; `godot --headless --path game --import`; then `git status` shows no other sound file changed and the script's `--check` passes.
  - [x] The row, the level, `NO_DISTANCE_LOSS_BUSES`, `SfxAudio`'s arm, `fake_sounds.gd`'s `town` folder.
  - [x] The loudness tool: `toll_frames()`, the toll's line and verdict; its header.
  - [x] `godot --headless --path game -s res://tools/measure_watch_loudness.gd -- --write` (about 3.5 min), then the same with `-- --verify`. Commit `town/loudness.json`; if another table moved by a 0.1 dB rounding, put it back.
  - [x] `tools/ci.sh`: its comments only (the header's "the wind's floor"; the loudness step's "About 195 s for 22 clips"). The time is the one `--verify` just took.
- [x] **T5. The board and the ally** (AC 3; D1, D11, D12): `landing_view.gd`, `night.gd`; the comments in both that say nothing on the landing changes.
- [x] **T6. The trace** (D7): `NightTrace.line()` and `test_trace.gd`.
- [x] **T7. The bot** (AC 5; D14, D15): `NightBot.toll` in `paths()`; `toll_check.gd`, run on every path; its can-fail test, one case per line at least; the path's reach test; nights of one to six waves (`_test_the_toll_over_one_to_six_waves`: 10 s waves, 12,600 ticks, about 4 s).
- [x] **T8. The show-me setups** (AC 6; D3, D13): `toll` with named constants; `def_of()`; the test that writes out which setups toll. A setup's text names everything that sounds in it: `lantern_cues`, `gate_cues`, `cues_everywhere` and `caption` now have the bell (once as the night starts, twice at 2:00, three times at 4:00).
- [x] **T9. Docs**
  - [x] `game/WATCH.md`: a section "The town bell and the tally" (what each is; which bell; the setup and its three questions; what sounds in it: the wind and the bell); the command list; "Two things are new in every night" (the bell is one more, but not in the ten); "The bell and the wind are played by nothing yet" (the wind has been since story 2.5); "so not yet `town/` or `ambience/`"; "`tune/` and `bridge/` each hold a `loudness.json`"; the loudness tool's part (23 clips, the toll's line and numbers); where the ally's voice comes from; CI's part (27 setups, 23 clips); the cue nights' table and `caption` (the bell); the `--show` row of the launch switches. The ten listening setups' text does not change. It lies under `game/`, so its numbers go in before the story's commit, from T4's own runs.
  - [x] Comments in the code that say what story 2.8 will do, or that nothing does yet: `wave_rules.gd` (header), `span_geometry.gd` (`ALLY_INSET`), `landing_view.gd` (header), `night.gd` (its header on the ally's line, and where it adds the landing), `sfx_audio.gd` (header: "SOUNDED ... and ALLY_CALLED"), `sound_constants.gd` (`NO_DISTANCE_LOSS_BUSES`; the levels' text), `test_watch_sound_library.gd`.
  - [x] `_bmad-output/project-context.md`: `tolled_waves`, `stroke_at()`, `tallies_at()`, `wave.bad_toll`; "No wave event exists yet (story 2.8)"; the bell in `SfxAudio` ("today the straining rope") and `NO_DISTANCE_LOSS_BUSES`; the ally's place ("0.5 m in from its town edge and its right edge"); "the bell by nothing until story 2.8"; `LandingView` ("no consumer, nothing on it changes"); the toll's floor; `TollCheck` and the path; CI's numbers; "Last Updated".
  - [x] `deferred-work.md`: DW-31 (it stays done; one update line: from afar the wave is told by the count of rings, and from which section T12 could count the strokes on the board), DW-62 (the wording owed below), DW-68 (the fifth table beside the cries'), DW-69 (the bell is now an octave up, played and measured; `town/` is read; a real bell must pass the toll's floor, and how long it rings sets how far a toll is over one stroke; in 0.1 s steps the margin is 0.15 LU less), DW-75 (the bell is not in the ten; in all ten the ally's voice is 2 to 4 degrees to the side of what was heard on headphones, and a figure and an empty board stand at the town pier; M1 on speakers, if it was not), DW-76 (`tolled_waves` is there, the timetable's count is not), and a new **DW-85** (in waves 4, 5 and 6 a nest is due at second 0, so its first sob, 4.3 s long, falls over the toll's first three strokes and may hide them, in wave 5 from the town's own side; the board is then the lasting cue. And the other way round: the wind and a toll together are at worst 20.8 LU under a near cry, so 3.8 dB and not 6 under the quietest a cry can be, which in waves 4 and 6 can be that very sob from the far pier; owner story 5.2).
- [x] **T10. Undo each rule** ("Undo list"), after comparing the editor's warnings with the baseline's. Every catch a failed check. "undone N, caught N" in the Debug Log.
- [x] **T11. Traces.** The ten listening setups: the same, event line for event line. The other fourteen: the same once the lines of the two new kinds are taken out. Leave `GAME_LEFT` out of both: its count varies with the wall clock.
- [x] **T12. Frames at 1080p** (story 1.7's way): `toll` from the landing with four strokes on the board, from the middle of section 6 and of section 5; the board with six strokes (a scratch def with six waves of 10 s, run without drawing past tick 3,450: a `StartState` cannot start a night late). Count the strokes in each frame and say which cannot be counted. The renderer is Forward+ on llvmpipe.
- [x] **T13. `tools/ci.sh`** on the final tree (the commit's own hook), then the end-of-story chores of `_bmad/custom/gds-dev-story.toml`. After the final CI, touch nothing under `game/` until the commit has landed.

### Review Findings

Code review of 2026-12-23 (gds-code-review; Blind Hunter, Edge Case Hunter, Acceptance Auditor; the diff of `9c89582` against `ca42297`; this file was the spec). Criteria 1, 3, 4 and 5 are met, criterion 2 except its listen, criterion 6 waits on M1 to M3. No decision was needed: Sonlm asked to play after the review (2026-12-23), so the patches were made at once. 11 patches, 2 deferred, 2 dismissed.

- [x] [Review][Patch] A toll of nine would hang its strokes beside the board (the Blind Hunter and the Edge Case Hunter) — `HandsView.strokes()` starts a new row after 25, the board has one row and room for 8, and `toll_problem()` limits a night by time alone (80 waves of 120 s). No night has more than 6. [game/watch/sim/wave_rules.gd:81] Done: `WaveConstants.TOLLED_WAVES_MAX` 8 and its own problem; a test lays eight on the slate and shows that a ninth would leave it.
- [x] [Review][Patch] The bell with no loudness table rings about 27 dB too loud, over every cry (the Edge Case Hunter) — the library gives 0 dB to a clip no table names, and `SfxAudio` did not ask; `AmbienceAudio` does for the wind. [game/watch/sound/sfx_audio.gd:139] Done: such a stroke does not ring; tests with no table and with a table that does not name it, and one that a rope with no gain sounds on.
- [x] [Review][Patch] Two tolls could be heard as one (the Blind Hunter) — with six waves of 451 ticks the fifth toll's last stroke and the sixth's first are 91 ticks apart, and strokes are 90 apart; a test held that as good. No night in use is near it (10 s waves at least). [game/watch/sim/wave_rules.gd:90] Done: at least two gaps between two tolls; the test's border is now 540 and 539 ticks.
- [x] [Review][Patch] The listening page printed the answers to M1 and M3 above the questions (the Blind Hunter), and never had Sonlm hear the bell while facing the town, as criterion 6 asks (the auditor). [game/WATCH.md:398] Done: three steps, three questions, and the answers after them; M2 asks what stood in front when the bell seemed straight ahead.
- [x] [Review][Patch] When the bell rings in the three long cue setups was told only in part (the Blind Hunter), and not that cries lie over it there (the auditor) — five rounds of 75 s end at 6:15, so the four strokes of 6:00 are inside. [game/WATCH.md:236] Done: there and in the setups' own lines; the page says not to judge the bell in them.
- [x] [Review][Patch] DW-85 understated how the cries cover the toll, and its numbers were a tenth off (the auditor) — in wave 6 the returner's tune covers strokes 4 to 6, and in three setups cries already lie over the bell. Seen in their traces. Done: DW-85, D10; `WATCH.md` gives the wind's and the toll's joint number.
- [x] [Review][Patch] Three texts said as a fact what M2 is to judge (the auditor): that turning the head tells a bell ahead from one behind. [game/watch/sound/sfx_audio.gd:35] Done: there, in `WATCH.md` and in `project-context.md`; only the signal at each ear was measured.
- [x] [Review][Patch] `toll` is judged by ear and is not in `EARS_ONLY`, against the rule in `project-context.md`, and nothing said why (the auditor). Done: the rule names the exception.
- [x] [Review][Patch] `NightTicks.toll_gap` was read by no rule (the Blind Hunter and the auditor). [game/watch/sim/night_ticks.gd:51] Done: taken out; D5 says so.
- [x] [Review][Patch] The advice in `tools/ci.sh` for the day the leaving night gets the wind or the bell would have passed with no cry playing (the Blind Hunter) — wind and bell are two players. [tools/ci.sh:275] Done: one more than those two make.
- [x] [Review][Patch] Small untruths (the auditor, the Blind Hunter): the ally's head hung 2 cm over its body; comments that put the ally and the board on the landing, that left `Town` and the bell out of two lists, and that nothing of the night lies beside the bridge. [game/watch/night/landing_view.gd:47] Done.
- [x] [Review][Defer] From the bridge the board hides the ally (the Blind Hunter) [game/watch/sim/span_geometry.gd:55] — deferred, DW-86: nothing rests on seeing it today, and the places are Sonlm's pick.
- [x] [Review][Defer] Far out, a player who cannot rely on hearing has no sign of the wave (the Blind Hunter) [game/watch/content/sound_cues.gd] — deferred, DW-87: story 5.8 brings the setting for them.

Dismissed: the floor judged on the wind and the toll each by itself (known: criterion 2 says so, and it is DW-85); one stroke is 2.5 LU under the wind and nothing says how quiet it may be (M1 asks just that).

## Dev Notes

### What this story is

The first event of a wave, and the first sound that comes from the town. The sim part is arithmetic on the def. The sound is one more row on `SfxAudio`'s placed players. The view is a board whose stroke count is worked out from the clock, like everything else that is drawn from state.

It does not bring: the six waves' timetable, the silence before the sixth toll or the dawn (5.2); the flame's dip on each stroke (8.10); the warden's own bell (5.5); a real bell recording (5.9).

### Trial results

Scratch trials in a copy of `game/` at `ca42297`, 2026-12-22. Nothing of them is in the repository. "Worked out" is offline arithmetic on the clips; "measured" went through the game's buses and players and was read off Master.

**How loud a toll is.** The tool reads a one-shot clip as one integrated number. A toll is louder than one stroke, because each stroke rings for 4.0 s and the next comes 1.5 s later.

| | The old bell (174.6 Hz) | **The chosen bell (349.2 Hz)** |
|---|---|---|
| One stroke at 0 dB, through `Town`, straight ahead (measured) | -20.47 LUFS | **-20.35 LUFS** |
| A toll of six, its loudest 3 s, by `loudest_window_lufs()` in 1 s steps (one measured stroke laid over itself every 1.5 s) | -16.16, 4.31 LU over one stroke | **-15.58, 4.77 over** |
| At a level of -28.5 LU: the gain, and how far the toll's loudest 3 s sit under the cries' target | -27.4 dB, 24.16 LU | **-27.5 dB, 23.68 LU** |
| Rise of a stroke over the 0.4 s before it, in the game's own mix over the wind (measured, one place in the wind's loop) | 3.7 to 6.4 LU | **4.2 to 6.7 LU** |
| The same worked out over the wind's whole loop, bell 23.8 LU under at strokes' starts: least, mean | 4.6, 7.0 LU | **4.6, 6.9 LU** |
| The same through small speakers (nothing under 250 Hz): least, mean | 3.1, 5.3 LU | **6.5, 9.0 LU** |

- A plain 3 s mean of the old bell's toll reads only 1.98 LU over one stroke. The tool's own measure is gated (the quiet between strokes is left out), so it reads 4.3 to 4.8 over. **The level must come from the gated number.**
- In 0.1 s steps the old bell's toll read 0.15 LU louder than in 1 s steps (worked out), so the 0.7 LU of clearance is real. Tolls of three strokes or more all read the same; one of two reads less.
- For comparison, the wind sits at -26 LU, its loudest 3 s 24.12 under the quietest cry.

**Front and back (measured).** The bell at x 0, 24 m behind the span's end, through `Town`, heard from mid-span (left ear, right ear, dB):

| The head | On the centre line | 2 m to the right of it |
|---|---|---|
| facing the far pier (the bell straight behind) | -18.6, -18.6 | -18.4, -18.9 |
| facing the town (the bell straight ahead) | -18.6, -18.6 | -18.9, -18.4 |
| turned 45 degrees left from the far pier | -16.3, -24.0 | -16.2, -24.5 |
| turned 90 degrees left from the far pier | -15.6, -62.3 | -15.6, -47.3 |
| turned 45 degrees left from the town | -24.0, -16.3 | -24.5, -16.2 |

**Standing still on the centre line, a bell behind and a bell ahead are the same signal.** Only turning the head tells them apart: turned left, a bell behind goes to the left ear and a bell ahead to the right. This is R6 as written, and it is the one risk to GD-24's "it tells which way is home". M2 asks it with a turn of the head. If the answer is no, open a new DW and bring Sonlm the choice; the likely fix is the cries' rear shadow, as a shelf on `Town`.

**The board, as rendered at 1920 x 1080** (Forward+ on llvmpipe). Three options went on the page:

| Option | Board's centre | Yaw | Size | Stroke | The ally's feet |
|---|---|---|---|---|---|
| **Big board, with the ally (chosen)** | (2.85, 1.5, 1.35) | -115 | 1.5 x 1.05 m | 0.6 m tall, 0.06 wide | (2.9, 0, 2.75) |
| Small board, with the ally | (2.8, 1.45, 1.6) | -115 | 1.0 x 0.75 m | 0.4 m tall, 0.04 wide | (2.9, 0, 2.75) |
| Big board, no ally yet | (2.85, 1.5, 1.35) | -115 | 1.5 x 1.05 m | 0.6 m tall, 0.06 wide | none |

- From the middle of section 5 a trial board of this size (0.05 m away, 0.15 m lower) showed four strokes that could be told apart; from section 4 a board is only a speck. That is AC 4: far off, count the rings.
- Rejected on frames: the board at 45 degrees in the corner by the gate post, with the ally on the span's side of it (the ally covers part of it from section 6); a board square to the landing's edge (seen edge-on from the span); a lit lantern on the ally.

**The toll's arithmetic** (D5) against a list of every stroke, for 0 to 6 waves of 16 lengths from 1 to 7,200 ticks, waves too short for their toll included: 1,225,980 comparisons, no difference; and in every def D6 lets through, tolls more than 90 ticks apart.

### Current state of the files this story changes (read 2026-12-22 at `ca42297`)

| File | Today | What changes | Keep |
|---|---|---|---|
| `watch/sim/wave_rules.gd` | the gate and the timetable; `wave_of()` guards a wave that is not finite or under a tick | the toll's functions; the header | the gate; `wave_of()` |
| `watch/sim/night_sim.gd` | `_step_clock()` emits `NIGHT_STARTED` on tick 0, then `WaveRules.tick()`; `_apply_timetable()` reports `wave.bad_timetable` | the toll between the two; `wave.bad_toll` | the order after it |
| `watch/sim/night_event.gd` | 26 kinds; `amount: float` is used by none; a test holds each kind's `Fields:` line | two kinds | every field's default |
| `watch/content/sound_cues.gd` | 12 rows | the bell's row, and its line in the header | the wind's note |
| `watch/sound/sfx_audio.gd` | `SOUNDED` at the dead's place, `ALLY_CALLED` at the ally's; `_loses` by the row's bus | the third arm; the ropes comment | mixing before `play()` |
| `watch/sound/sound_constants.gd` | `NO_DISTANCE_LOSS_BUSES = [ALLY]`; `SOUND_LEVEL_LU` | the bell in both | the wind's floor |
| `tools/measure_watch_loudness.gd` | judges the floor only for looped clips on `Ambience`; `_measure()` returns a number and drops the recording | the toll's line and verdict | every number it prints today |
| `watch/night/landing_view.gd` | the gate, its lamp and its light; no consumer | the board, the ally, `on_tick()` | the gate and `light_range()` |
| `watch/night/night.gd` | adds the landing view after the span view, not as a consumer | its consumer, second | the order of the rest |
| `watch/sim/span_geometry.gd` | `ally_place()` (2.0, 1.6, 3.5), **inside** the walkable area | the ally outside it, the board, the bell | everything else |
| `watch/debug/show/show_setups.gd` | 26 rows; `def_of()` sets the name | the 27th; `tolled_waves` 0 for `EARS_ONLY` | `NO_BED`, `EARS_ONLY` |

A trap in the views: `test_night_look.gd`'s `_look_of()` calls a piece that is **not visible** wrong. So strokes are added when chalked, never drawn hidden and shown later.

### Tests (one file per system; spec values written out literally, never read from the constants under test)

- **`test_waves.gd`:** `stroke_at()` over a night of 10 s waves against a written list (ticks 0; 600, 690; 1200, 1290, 1380; ...), a tick either side of each, and nothing after the sixth; `tallies_at()` at 0, 1 and around each last stroke; `toll_problem()`: none for 0 waves and for the one night, one for -1 waves, for `wave_s` 0, INF and NAN, for six waves of 7.5 s (450 ticks) and none for six of 451 ticks.
- **`test_night_sim.gd`:** tick 0 of a def that tolls and has a warning due at once gives `NIGHT_STARTED`, `BELL_STRUCK` 1, `TALLY_CHALKED` 1, `WARNING_STARTED`, `CRY_STARTED`, in that order; `wave.bad_toll` once and then no toll; two sims, tolling and not, have the same checksum (nothing is stored).
- **`test_span_geometry.gd`:** the bell at (0, 1.6, 24), the board and the ally's feet past x 2.2 and on the pier, the voice at the figure's head, all the same on four sections.
- **`test_sound_cues.gd`:** the row; its class shown in all three cue modes; `TOLL_SOUND` has a row.
- **`test_sfx_audio.gd`:** three strokes 90 ticks apart on three players of `Town` at the bell's place, at the clip's gain wherever the listener stands and faces; a rope and a line beside them keep their own places.
- **`test_measure_watch_loudness.gd`:** `toll_frames()` on a one-frame click (where each lands, and the length) and on a stroke that overlaps itself (the sums); a toll of a ringing tone reads louder than one stroke; 22.9 fails; a sound on `Town` that is not the bell is not judged.
- **`test_landing_view.gd` (new):** the board and figure at the geometry's places; over a night of 10 s waves the board holds the written-out number of strokes on every tick; the fifth lies across; a stroke once drawn keeps its instance; all three cue modes; no `TALLY_CHALKED` is needed (a view handed no events still shows the count). And the script's own text asks `CueRules`: for an `ALWAYS` cue the answer never changes, so no other test can see the question missing.
- **`test_show_setups.gd`:** `toll`; the 27 names; which of them toll, written out: ten do not.

### Tests that pin what changes (change the test with the code, and say so in the record; T1's throwaway copy gives the full list)

- `test_night_sim.gd`: `_test_night_started()`, `_test_the_carried_lantern_is_the_defs()` (only `NIGHT_STARTED` in 600 ticks), `_test_event_fields_match_comments()`.
- `test_sound_cues.gd`: twelve rows; `NO_DISTANCE_LOSS_BUSES`; `by_another` gains `tally_chalked`, and six cues become seven.
- `test_bot_nights.gd`: "eleven paths" (three places); crowd's 104 events become 109 and calls' 80 become 100 (worked out); every kind is produced.
- `test_night_look.gd`: 19 and 21 pieces become 25 and 27 (four for the board, two for the ally); nine consumers become ten.
- `test_caption.gd`: eight consumers become nine, the caption at 4, the cue views at 5.
- `test_sfx_audio.gd` (`ALLY_PLACE`), `test_span_geometry.gd` (the ally's place, "on the landing").
- `test_measure_watch_loudness.gd`: the level table; "four folders" become five. Its made-up sound `bell_tolled` stays made up: the row's id is `town_bell`.
- `test_watch_sound_library.gd` ("The bell has no row yet"), `fake_sounds.gd` (without a `town` folder and its table every test on the game's rows gains a problem).
- `test_show_setups.gd`: 26 names become 27; "twenty-five nights" (three places) and "25 setups have a night" become 26; `toll` joins the nights with the wind (eighteen) and those In the light (fourteen). Its four checks "120 ticks untouched: only NIGHT_STARTED" (`overload` and `fall_under`; `gaps`; `last_plank`; the two read-outs) now see the first stroke and its tally too.
- `test_cry_audio.gd`: "twenty-seven names are tried" becomes 28.
- `test_trace.gd`: "one event on the first tick" of the one night becomes three.
- `test_waves.gd`: a new `NightDef` has no toll.
- Any test that opens a real one night and counts events or sounding players. Any that cuts `one_night()`'s waves to 7.5 s or less now gets `wave.bad_toll`.

### Undo list (T10; at least one test must go red for each)

The first stroke a tick late; the guard for a def with no toll; 89 for 90; wave n rung n + 1 times; a seventh toll; the tally on the first stroke; the tally before its stroke; the toll after the gate; `tallies_at()` one off; `>` for `>=` in `toll_problem()`, and its two guards; `wave.bad_toll` not reported; the event's `sound`, its `amount`; `TOWN` out of `NO_DISTANCE_LOSS_BUSES`; the bell at the ally's place; the row on `Bridge`; the level at -26; `toll_frames()` with the gap wrong, with one stroke; the toll not judged in `--verify`; judged by the bus; `tolled_waves` left at 6 in the listening setups; the board drawn from events; `CueRules` not asked; the fifth stroke upright; the voice left at its old place; each of `TollCheck`'s four lines.

### Manual checks for Sonlm (one run of `--show=toll`, about 75 s)

Say first what it is for: the town's bell tells the player which wave it is and where home is. Steps for the editor: *Debug > Customize Run Instances > Main Run Args*: `-- --show=toll`. Have the sound on before you press **F5**: the first ringing, a single ring, comes the moment the night opens and is easy to miss. Stand still and count the rings (they come every 20 s). From the third ringing on, turn slowly all the way round while it rings, and notice what is in front when the bell seems to come from straight ahead. After the fourth, walk to the town end and look at the board, on your left. Do not give the answers in brackets before Sonlm has played.

- **M1:** how many rings did you hear each time? (1, 2, 3, 4; "2, 3, 4" means the first was missed as the night opened, not that it cannot be counted.) Ask if it was on headphones or on the laptop's speakers.
- **M2:** when the bell seemed to come from straight ahead, what were you facing? (The lit gate, the town's end. The far pier means that a bell behind was taken for one ahead. The question was changed by the code review: the first one, "could you tell where the town was?", never had Sonlm hear the bell while facing the town, as criterion 6 asks, and could be answered by the lamp.)
- **M3:** how many lines were on the board? (4, one for each ringing.)

"The bell stand-in reads as a bell" is not asked again: Sonlm picked it by ear as the town's bell on 2026-12-22 (D2). None of the three can be judged on the server; report them as NOT verified until Sonlm answers.

### Wording owed (goes into DW-62 in T9; no planning document is edited by this story)

- GDD, Game Mechanics 1: the floor for the town bell is judged on the loudest 3 s of the longest toll; the tally is chalked on the toll's last stroke; the ally's voice comes from the figure's head, beside the board.
- GDD, the landing: "the bell" there is the warden's own; the town bell is not drawn.
- Architecture: `BELL_STRUCK` and `TALLY_CHALKED` and their fields; `NightDef.tolled_waves`; `WaveRules.stroke_at()`, `tallies_at()`, `toll_problem()`; `wave.bad_toll`; the `town_bell` row; `NO_DISTANCE_LOSS_BUSES` holds `Town`.
- `epics.md`, story 2.8: `toll` has 20 s waves; the ten listening setups have no toll; the ally is drawn here.

### For later stories (read by whoever writes them)

- **2.9:** the left/right check plays one bell stroke at the loudness of a near cry (R4), 28.5 LU over the bell's gain here: it needs a gain of its own. A def built from `one_night()` must set `tolled_waves` to 0.
- **2.10:** "no ally": `LandingView` always draws the figure and an empty board; the round decides whether to hide them.
- **3.6:** a window's sound on `Town` loses nothing with distance either, and is not judged by the toll's floor.
- **4 (the wound):** cuts the bell with the other town sounds (AD-17). **5.2:** `tolled_waves` and the timetable's waves must agree (DW-76, DW-85). **8.10:** the flame's dip belongs on `BELL_STRUCK`.

### Project Structure Notes

- New: `game/tests/watch/toll_check.gd`, `game/tests/watch/test_landing_view.gd`, `game/audio/watch/town/loudness.json` (and the `.uid` files). Everything else is a change to a file that exists, all under `game/watch/`, `game/tests/watch/`, `game/tools/` and the docs.
- `landing_view.gd` sits in `watch/night/` with the other night views, and the geometry stays the only source of places (AD-62).
- No new dependency, no scene change, no project setting.

### Project Context Rules (the ones this story touches)

- Fully typed GDScript; `##` on every script and non-obvious member, saying why; every rule number a named constant with its source; gray-box values say they are not rules.
- `watch/sim/` is node-free; store base facts only; a pure query takes the pieces it reads.
- A consumer reads state, never calls the sim while handling events, and uses an event only for a one-shot effect.
- Every sound is a row, and every row has a cue (AD-45). A fault is `faults.report(&"system.what", detail)`.
- `SpanGeometry` is the only source of positions; no literal 6 or 30 outside `night_defs.gd` and tests.
- No HUD at night, no shader, no texture; nothing flashes.
- Undo each rule; a catch is a failed check. Count a new test's ticks (0.3 ms each). Run CI and a `game/` commit in the background, one at a time (about 20 min). Never two engines on the real tree. A run that ends with `handle_crash` is DW-71: run it again.
- A render of the game ends with `-- --frames=<n>`, never `--quit-after`.
- Commit on `ear-test-prototype` and push it (never `main`, never `--no-verify`, never a force push). The repository is public.

### Previous story intelligence (story 2.7 and its review)

- **A view that asks nothing passes its tests.** The review found the caption never had to ask `CueRules`; the board would be the same. Hence the script-text test above.
- **A per-tick check that calls the rule it checks cannot fail.** `TollCheck` has its own arithmetic, and its own 90.
- **A check that drops a fact misses it.** `CueCheck` first ignored side and section. `TollCheck` compares the numbers the events carry, not only how many there were.
- **Records say only what was measured,** and `WATCH.md` does not state as fact what M1 to M3 are to judge.
- **A short, clear request to play:** what it is for, clear steps, one run, about three questions (Sonlm, 2026-12-22).
- **One whole CI, the commit's own.** Its numbers go into the records in a second commit that touches nothing under `game/` or `tools/`.

### Git intelligence

`a74fe02` (story 2.7's review fixes, the last change to `game/`), then records and memory notes only. Patterns to follow: `watch/sim/wave_rules.gd` `wave_of()` (pure, guarded arithmetic on the def); `watch/night/caption.gd` (a consumer that shows what state says and asks `CueRules`); story 2.6's `ALLY_CALLED` arm in `sfx_audio.gd`; `tests/watch/gate_check.gd` (a per-tick check with its own arithmetic).

### Latest technical notes (Godot 4.7.2, pinned; no upgrade in this story)

Nothing was looked up on the web: the engine is pinned, and each fact was seen in the trial. A placed player (`SoundSetup.configure_cry_player()`) on `Town` pans the bell with no error at 39 m. `SpanView.box()` takes an `AABB` and can stand inside a turned `Node3D`.

### Decisions taken with Sonlm

Asked during `gds-create-story`, 2026-12-22, in one dialog, with pictures at 1920 x 1080 and two recordings of the game's own mix (wind, one shriek, then the bell) on a private page (https://claude.ai/artifact/3PRMZmk7XQPtjesNeHhZb9).

1. **Which tally board?** Sonlm: "Big board, with the ally (Recommended)". Declined: the small board, two thirds of the size; the big board with no ally yet. If overruled: D1's table, D11 and D12's stroke size.
2. **Which bell?** Sonlm: "Higher bell (Recommended)". Declined: the deep bell; "I couldn't count either". Sonlm was told that by the agent's numbers it stands out more on laptop speakers and that the two are about equal on headphones. If overruled: `BELL_PRIME_HZ` and its gain.
3. **Should the bell ring in the ten listening nights?** Sonlm: "Keep the bell out of them (Recommended)". Declined: ring it in them too. The question said the ten would sound as they do today: true of the bell, not quite of the ally's voice (D11), and the closing message says so. If overruled: one line in `def_of()`, and DW-75's text.

**Not asked, open to being overruled:** the toll as a count on the def (D4); a def whose tolls would run together tolls nothing (D6); the setup's 20 s waves (D13); tallies in fives like the forearm's, and no sound of chalk (D12); the ally's voice moving 1.17 m to the figure's head, and the figure and an empty board standing in every night (D11, D12).

### References

- `_bmad-output/planning-artifacts/gdds/gdd-3d_game-2026-11-19/epics.md`: story 2.8; readings R2, R4, R6; stories 2.9 to 2.11, 3.6, 5.2, 5.5, 5.9, 8.10 for the boundaries. `gdd.md`: Enemy Wave Design (the toll); Game Mechanics 1 (ambience; the cue table). `decision-log.md`: GD-24, GD-39.
- `_bmad-output/planning-artifacts/ux-designs/ux-3d_game-2026-11-19/EXPERIENCE.md`: the table of what carries what ("Which wave", "Which way is home"); UX-29.
- `_bmad-output/game-architecture.md`: AD-17, AD-33, AD-35, AD-45, AD-49, AD-62; System Location Mapping (`wave_rules.gd`, `landing_view.gd`).
- `_bmad-output/project-context.md`: The night is a simulation; sound; Testing Rules.
- `_bmad-output/implementation-artifacts/2-5-cry-limit-spacing-and-ambience.md` (D7, D11, D12: waves and the floor), `2-6-ally-calls-with-captions.md` (D12: the ally's voice), `2-7-cues-in-the-carried-lanterns-light.md` (D3, D17; Review Findings).
- `_bmad-output/implementation-artifacts/deferred-work.md`: DW-31, DW-62, DW-68, DW-69, DW-71, DW-75, DW-76.

## Dev Agent Record

### Agent Model Used

Claude Opus 5.6 (`claude-opus-5-6`), in Claude Code.

### Debug Log References

- **T0, baseline.** `git diff --name-only a74fe02..HEAD -- game tools` was empty and no other engine ran on this tree. The traces of the 24 night setups were saved before any code changed, all with exit 0 (721 lines). Everything was built in a scratch copy of `game/` and copied over at the end.
- **T1, red first.** On the untouched rules `test_waves` had 23 failed checks and `test_night_sim` 14.
- **T1, what the change moves** (a throwaway copy with only the def's 6, the two events and the row): 51 failed checks in `test_ally_lines` 1, `test_ambience_audio` 3, `test_bot_nights` 9, `test_cry_audio` 1, `test_main_flow` 8, `test_measure_watch_loudness` 8, `test_night_sim` 3, `test_show_setups` 8, `test_sound_cues` 6, `test_trace` 1, `test_watch_sound_library` 3. Not on the story's list: `test_ally_lines`, `test_ambience_audio` and `test_main_flow` (all three only because the row was there before the bell's table and the fake `town` folder; `test_main_flow`'s own fake library needed the folder, the other two needed no change), in `test_bot_nights` the events of `warnings` (17 to 19) and of `cues` (30 to 32), and in `test_show_setups` the first tick of `span_counts`.
- **The sim part was green before T4:** `test_span_geometry` 141 passed, `test_night_sim` 214, `test_waves` 230, none failed.
- **T4, the stand-in.** Only `town/placeholder_bell_1.wav` changed. It is byte for byte the bell Sonlm heard (sha256 `1b7d3f33a9d5...`); the script's `--check` passes, and after the import no `.import` file had changed.
- **T4, `--write`** (exit 0). The five older tables came out byte for byte as they were. One stroke reads -20.35 LUFS at 0 dB; a toll of six -15.58 at its loudest 3 s, 4.77 LU over it; the gain is -27.5 dB. All as the trial had them.
- **T4, `--verify` failed a bell that is right, and why.** First run: exit 1, "With the other sounds: 2.42 LU apart (limit 1.0): FAIL". The bell read -45.52 LUFS at its gain, where -47.85 was due. The meter (BS.1770) leaves out every block under -70 LUFS. Played 27.5 dB down, the end of a stroke's own ring falls under that gate, so what is left reads louder. Seen again offline on the clip alone: +0.00 LU at 0 and -10 dB, +1.09 at -20, +2.02 at -27.5. The tool now reads such a sound with its gain taken off and adds the gain back (`lufs_at_gain()`).
- **T4, the rule made narrower.** Read that way for every clip, two cries moved by 0.1 LU (the room's echo after a cry crosses the gate too), and the story asks that every number the tool prints today stays. So it is done only for a sound that is meant to lie under the cries and that ends (`is_far_down()`): today the bell alone.
- **T4, `--verify`, last run** (exit 0, 212 s, 23 clips): the cries 0.11 LU apart, 0.12 with the ten other sounds; the wind 24.12 LU under the quietest cry; the toll 23.64 (at least 23.0). Against the first run only the bell's two lines and the line that failed differ, and the tune's by 0.01.
- **T4 to T8, red first:** `test_sound_cues` 9 failed, `test_watch_sound_library` 6, `test_sfx_audio` 11, and `test_measure_watch_loudness` did not load; `test_landing_view` 6, `test_night_look` 3, `test_caption` 1, `test_trace` 3, `test_show_setups` with `test_cry_audio` and `test_waves` 9; `test_bot_nights` did not load without `NightBot.toll`.
- **Editor's warnings** (raised to errors, every script loaded): 72 before and 72 after, the same but for a line number one of them names.
- **T10, undo:** undone 63, caught 63, each by a failed check. In the first round two were not: without the guard for a def with no toll only the engine's log complained (a division by 0 gives 0), and nothing held that `_measure()` keeps its recording. Each has a check now. The like guard in `tallies_at()` is not in the count: it divides by the wave plus 90 ticks, never by 0, so taking it out changes nothing; it stays because D5 asks for it.
- **A gap found while reading the criteria again:** no test held AC 3's "the board stands in the gate's light". `test_span_geometry` now asks `LightRules` for both ends of the board, and `test_landing_view` that the lamp is on the side of its front and reaches the whole slate. Its undos are in the 63.
- **T11, traces:** the ten listening setups print the same 313 event lines before and after. The other fourteen print the same 360 once the two new kinds are taken out. `GAME_LEFT` left out.
- **The whole suite in the scratch copy:** 6092 passed, 0 failed, 108 expected (237 s on six engines). The checks added after it are 8, in four files, each run again on its own. (That run dealt the bot's file over eight engines, and each counts the runner's own check once: 6092 - 7 + 8 is CI's 6093.) The game's smoke runs as `ci.sh` makes them: 31 runs, none with an error or a warning; 27 setups listed. The whole CI on the final tree is the commit's own hook (`01c0a5d`): all checks passed, 6093 tests, 108 expected, 27 show-me setups, loudness spread 0.11 LU, 1273 s (21 min 13 s).

**Frames at 1080p** (T12; a scratch scene in a scratch copy: the real `night.tscn`, its ticks run without drawing, then the camera put at eye height at the middle of each place and turned to the board; Xvfb, Forward+ on llvmpipe, not a real graphics card). Strokes across the row through the board's middle, with four on it:

| Seen from | Distance | A stroke is | From one to the next | Four strokes | Six strokes |
|---|---|---|---|---|---|
| the landing | 2.9 m | 13 to 14 px wide | 29 to 33 px | counted | counted: five and one |
| the middle of section 6 | 4.8 m | 8 to 9 px | 23 to 26 px | counted | counted: five and one |
| the middle of section 5 | 9.3 m | 3 px | 9 to 10 px | counted | counted: five and one |
| the middle of section 4 (not asked for) | 14.1 m | 1 to 2 px | 5 to 6 px | counted only on the frame enlarged three times | the same |

### Completion Notes List

- Ultimate context engine analysis completed - comprehensive developer guide created (gds-create-story, 2026-12-22).
- **What was built.** As wave n begins the town's bell rings n times, 1.5 s apart, from a point in the town, and on the last ring a stroke is chalked on the board beside the gate, where the ally now stands as a gray figure. The rule is arithmetic on the def (`tolled_waves`, `stroke_at()`, `tallies_at()`); nothing is stored. The bell is one more sound of `SfxAudio`; the board is drawn from the clock and reads no event.
- **`--show=toll`**, the 27th setup: four waves of 20 s from mid-span, the wind and the bell and nothing else.
- **The story's D11 is wrong for one setup.** It says the ally's voice moves 2 to 4 degrees to the side in the ten listening setups. Measured on their own starts it is 1.8 to 3.6 in nine of them and **22 in `cry_distance`**, which is heard from the landing, beside the ally. Built as D11 says; `WATCH.md`'s text for that setup named the old place, so that one sentence of the ten changed, and DW-75 says it for the speaker listens.
- **More in the loudness tool than D10 names.** Beside `toll_frames()`: `longest_toll()` and `toll_loudest_lufs()` (so that tests can hold what is judged and that a toll too short to read fails), `is_far_down()` and `lufs_at_gain()` (the meter's gate, above). The length handed to `loudest_window_lufs()` is half a frame short of D10's, so that rounding never asks for a frame the toll has not got.
- **Small names of my own:** `SfxAudio.CARRIED_OUT` (the kinds it plays), `HandsView.ACROSS_LENGTH` (the 1.3 of the stroke across, now shared by the forearm and the board), `NightTrace`'s words for the two kinds.
- **`TollCheck`** also checks the stroke's sound, and its `order:` means "the event right after its stroke". The bot path takes its number of waves from the one night's def, so no 6 is written there (AD-42).
- **The cue nights last 6:15,** so whoever stays to the end also hears four rings at 6:00. The setups' lines name the first three tolls; `WATCH.md` names all four. The line of `caption` now names the wind too.
- **Deferred work:** DW-85 opened (late waves: a nest's first sob over the toll, and the wind and a toll together; story 5.2); DW-31, DW-62, DW-68, DW-69, DW-75 and DW-76 have a line each.
- **Tests changed because the rule changed:** the ones the story lists, and `test_main_flow` (its fake library).

**Manual checks.** Frames are in the session's scratchpad, not in the repository; they were taken with T12's scratch scene, not with `--write-movie`.

- **M1: NOT verified, needs Sonlm** (whether the rings can be counted at that level is for the ear). By trace: 1, 2, 3 and 4 strokes, at 0, 20, 40 and 60 s.
- **M2: NOT verified, needs Sonlm** (whether a turn of the head tells where the town is). Known risk, measured in the story's trial: standing still on the centre line, a bell ahead and one behind are the same signal. If the answer is no, a new DW, and the choice goes to Sonlm.
- **M3: NOT verified, needs Sonlm** (whether the lines are read when the board is walked up to). Drawn on a virtual display: four strokes, told apart from the landing and from sections 6 and 5 (`frames/out/toll_landing.png`, `toll_sec6.png`, `toll_sec5.png`).

Agent time: 2026-12-22 20:00 +0700 to 2026-12-22 20:53 +0700, when the commit was started (0 h 53 min), measured by the agent.

### File List

- `_bmad-output/implementation-artifacts/2-8-town-bell-and-tally.md`
- `_bmad-output/implementation-artifacts/deferred-work.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `_bmad-output/project-context.md`
- `game/audio/watch/town/loudness.json`
- `game/audio/watch/town/placeholder_bell_1.wav`
- `game/tests/watch/fake_sounds.gd`
- `game/tests/watch/test_bot_nights.gd`
- `game/tests/watch/test_caption.gd`
- `game/tests/watch/test_cry_audio.gd`
- `game/tests/watch/test_landing_view.gd`
- `game/tests/watch/test_landing_view.gd.uid`
- `game/tests/watch/test_main_flow.gd`
- `game/tests/watch/test_measure_watch_loudness.gd`
- `game/tests/watch/test_night_look.gd`
- `game/tests/watch/test_night_sim.gd`
- `game/tests/watch/test_sfx_audio.gd`
- `game/tests/watch/test_show_setups.gd`
- `game/tests/watch/test_sound_cues.gd`
- `game/tests/watch/test_span_geometry.gd`
- `game/tests/watch/test_trace.gd`
- `game/tests/watch/test_watch_sound_library.gd`
- `game/tests/watch/test_waves.gd`
- `game/tests/watch/toll_check.gd`
- `game/tests/watch/toll_check.gd.uid`
- `game/tools/make_watch_stand_ins.py`
- `game/tools/measure_watch_loudness.gd`
- `game/WATCH.md`
- `game/watch/content/sound_cues.gd`
- `game/watch/debug/bot/night_bot.gd`
- `game/watch/debug/show/show_setups.gd`
- `game/watch/debug/trace.gd`
- `game/watch/night/hands.gd`
- `game/watch/night/landing_view.gd`
- `game/watch/night/night.gd`
- `game/watch/sim/light_rules.gd` (code review)
- `game/watch/sim/night_def.gd`
- `game/watch/sim/night_defs.gd`
- `game/watch/sim/night_event.gd`
- `game/watch/sim/night_sim.gd`
- `game/watch/sim/night_ticks.gd`
- `game/watch/sim/span_geometry.gd`
- `game/watch/sim/wave_constants.gd`
- `game/watch/sim/wave_rules.gd`
- `game/watch/sound/sfx_audio.gd`
- `game/watch/sound/sound_constants.gd`
- `tools/ci.sh`

## Change Log

- 2026-12-22: story file written (gds-create-story); three decisions by Sonlm (D1 to D3).
- 2026-12-22: story implemented (gds-dev-story), T0 to T13. The toll and the tally as rules on the def, two events, `wave.bad_toll`; the bell an octave up, on the `Town` bus from the town, measured and held under the cries by its longest toll; the tally board and the ally's figure on the landing, the voice at its head; the trace's lines; the toll bot path with `TollCheck`; `--show=toll`, and no toll in the ten listening setups. Status: review. M1 to M3 are owed by Sonlm.
- 2026-12-23: code review (gds-code-review): 11 patches, 2 deferred (DW-86, DW-87), 2 dismissed. Two tolls are at least 3 s apart and at most eight waves toll; a bell with no gain in a table is silent; M2 asks what stood in front when the bell seemed straight ahead. Status stays review until M1 to M3 are answered. Before the commit: each new test failed on the old code; 9 fixes undone, 9 caught; 72 editor warnings before and after. CI on `4a08213`: all checks passed, 6106 tests, 27 setups, 22 min 55 s; the cries 0.16 LU apart (0.11 the day before, limit 1.0; nothing that plays or measures them changed, and Blender worked beside this run).
