---
baseline_commit: 4dfd0e0d0b526fdd005a4d1f3e5db2bb25d3f8a6
---

<!-- Story 2.5 of epic 2 (The ear). Written by gds-create-story on 2026-12-10 from epics.md draft 0.9. -->
<!-- Validation is optional. Run validate-create-story for a quality check before dev-story. -->

# Story 2.5: The 4-cry limit, the 1.5 s spacing and the ambience level hold

Status: review

## Story

As the warden,
I want warnings that never pile on top of each other faster than I can hear them, over a bed of wind that never hides them,
so that several threats at once can still be told apart, and none of them catches me without its full warning.

Delivers: GDD Game Mechanics 1 (during the night: the limit, warnings first, spacing, ambience). FR21 to FR23, FR26, FR111 (epic 2's half). GD-57. Architecture A3 (the limit), A6 (the timetable runner, spacing and waiting): AD-7.

## Acceptance Criteria

Copied from `epics.md` ("Epic 2: story detail", story 2.5), numbered for the tasks. The Decisions below say how each is read where the text leaves room.

1. **The timetable.** Given a `NightDef` timetable of warnings (wave, seconds after that wave's first stroke, kind, place), when `wave_rules` runs it, then:
   - each warning is due on its tick, with wave *n*'s clock starting on tick (*n* − 1) × the wave's length;
   - the wave's length and the start of its lull are the `NightDef`'s: 7200 ticks (2 minutes) and 75 s in the one-night definition, shorter in test and show-me definitions, so a show-me setup can reach wave 4 in about a minute;
   - a test fails a `NightDef` that schedules a warning in a wave's lull.
2. **The spacing.** Given a warning due 60 ticks (1 s) after another started, when it is due, then:
   - it waits, emitting `WARNING_HELD`, and starts 90 ticks (1.5 s) after the last warning started, not after the last that was due;
   - its threat waits with it: the whole warning is shifted, never shortened.
3. **The limit.** Given four warnings sounding and a fifth due, when the fifth is due, then:
   - it waits until a slot is free and 90 ticks have passed since the last start;
   - when several wait, the first due starts first (ties in timetable order);
   - a warning still waiting when the lull begins starts as soon as it can, lull or not (settled 2026-11-28).
4. **Never more than four.** Given any tick, when the slots are counted, then never more than 4 cries sound (the tune counts; the hum, the tune's resolving phrase, falling cries, the ally and ambience do not), and a warning always sounds its whole length. (Cutting and skipping the cries of the dead on the deck is epic 3.)
5. **The wind plays.** Given a night, a lesson or a round, when it runs, then the wind bed plays on `Ambience` from its first tick, looped, and stops with the scene.
6. **The wind's level.** Given the wind bed on `Ambience`, when `measure_watch_loudness --verify` measures it, then:
   - it is at least 23 LU under the cries' measured loudness straight ahead at 0 m (the GDD's arithmetic: 6 dB under the quietest cry, far by 15 and behind by 2); the check fails at 22.9;
   - there is no music.
7. **Bot nights.** Given bot nights over many seeds on test timetables that crowd warnings (the GDD's wave 6, and a made-up wave of five warnings inside 3 s), when every tick is checked, then no two warnings start within 90 ticks, never more than 4 sound, every warning ends its full length after it starts, and none starts before it is due. This is epic 2's half of the fairness check (FR111); epic 3 adds "no arrival before its full warning".
8. **Manual checks for Sonlm** (M1 to M3 below; an agent never reports any of them as heard):
   - `--show=four_warnings`: five warnings due inside 3 s: a Grappler, a Diver, a nest, the tune and a second Grappler. Each start can be heard as its own. The fifth comes in later, not on top.
   - `--show=ambience`: the wind alone, then a whisper far and behind over it. The whisper is still clearly heard. The wind reads as wind.

## Decisions for this story

Readings taken while writing the story, where the documents leave room. Each is a starting point and can be overruled. The numbers rest on scratch trials in a copy of `game/` at `913135b` ("Trial results"). The three marked **(asked)** were put to Sonlm as options, and Sonlm chose what is written here; "Decisions taken with Sonlm" has what was declined.

**The sim**

- **D1. One gate for every warning.** Every warning starts through the same rule, whoever asked for it: a `StartState` entry (`StartState.warnings`) and a timetable entry alike. `WarningStart.tick` now means the tick the warning is **due**; it starts on that tick only if the gap and a slot allow.
  - **Why:** AD-7 has no exception ("a warning starts only when 1.5 s have passed since the last warning started and a slot can be had"), and three comments in the code already promise it ("story 2.5 replaces the fault with the waiting"). With two ways in, the per-tick check of criterion 7 would need a list of nights it does not apply to, and such a list is a check that cannot fail.
  - **What it removes:** the fault `voice.no_slot`. Nothing can ask for a slot that is not there, so the code that reports it, its test and its mentions go. No guard is left in its place (project rule: a guard whose state cannot happen is deleted).
  - **What it moves:** about thirty test situations that start two warnings on one tick or less than 90 ticks apart, and both bot paths that place warnings ("Tests that pin what changes"). **It moves none of the seven listening setups** whose speaker listens are owed (DW-75): each of their warnings is due at least 390 ticks after the one before, and at most three slots are held ("Trial results"). T14 proves that with traces.
- **D2. The timetable is the `NightDef`'s.** Three new fields, plain data (AD-9):
  - `wave_s: float`: a wave's length. `lull_from_s: float`: the second of a wave from which nothing new is due. `timetable: Array[TimetableEntry]`.
  - `TimetableEntry` (`watch/sim/timetable_entry.gd`, new): `wave` (1 or more), `at_s` (seconds after that wave's first stroke), and the kind and place, as `WarningStart` has them. Four factories: `TimetableEntry.grappler(wave, at_s, section, side)`, `.diver(wave, at_s, section)`, `.nest(wave, at_s, pier)`, `.returner(wave, at_s, section, side)`. No `first_cry_only`: the timetable never asks for it (story 2.4 D6).
  - `WaveRules.due_tick(entry, def) -> int` (pure): `(wave − 1) × NightTicks.of(def.wave_s) + NightTicks.of(entry.at_s)`. Wave 1's clock starts on tick 0 (AD-33).
  - **`NightDefs.one_night()` gets `wave_s = 120.0` and `lull_from_s = 75.0` (GD-23) and no entries.** The six waves are story 5.2's. Every show-me setup is built from `one_night()`, so entries there would sound in all of them.
  - The one night's wave length and lull are written in `night_defs.gd` and in tests only; every other script asks the def (as AD-42 has it for the span's counts).
  - When the sim is built, each good timetable entry becomes a `WarningStart` due on its tick and joins `sim.pending_warnings` **after** the `StartState`'s entries. So there is one list and one way to start, and two entries due on one tick come in list order: the `StartState`'s first, then the timetable's in timetable order.
- **D3. The gate: `WaveRules.tick(sim)`, step 5.** It replaces `DeadRules.start_due()`. New base facts in `WaveState` (`sim.waves`, `watch/sim/wave_state.gd`), both in the checksum:
  - `held: Array[WarningStart]`: the warnings that are due and have not started, in the order they came due.
  - `gap_left: int`: ticks until another warning may start. A countdown, not a comparison with the clock (architecture: only the timetable reads the clock).
  - `WaveConstants.WARNING_GAP_S: float = 1.5` (`watch/sim/wave_constants.gd`, new; GDD Game Mechanics 1, GD-57, AD-7) and `NightTicks.warning_gap` (90).
  - **Each tick, after `NIGHT_STARTED`, in this order:**
    1. If `gap_left` is above 0, it drops by 1.
    2. Every entry of `sim.pending_warnings` due on this tick moves to the back of `held`, in list order.
    3. If `held` is not empty, `gap_left` is 0 and `VoiceRules.free_slot()` gives a slot: the first of `held` starts (`DeadRules.start_warning(entry, sim)`: it takes the slot, makes the `DeadState`, emits `WARNING_STARTED` then `CRY_STARTED`, as `start_due()` did) and `gap_left` becomes 90.
    4. Every entry that came due on this tick and did not start on it emits `WARNING_HELD` (D4), in the order they came due.
  - So at most one warning starts on a tick; one that starts on tick T lets the next start on T + 90 at the earliest; the first due starts first; ids are still given in the order the dead start.
  - **A freed slot can be taken on the tick after.** Step 6 frees a slot on the warning's last tick (T + N), after step 5 ran, so a held warning takes it on T + N + 1. This is story 2.2's rule ("a warning due on the very tick another ends finds that slot still held"), unchanged. Write the + 1 into every expected tick.
  - **The whole warning is shifted.** The `DeadState` is made when the warning starts, with its full `ticks_left`, and its score is counted from its own countdown (story 2.4 D2). Nothing about a held warning is shortened.
  - **The lull is not read here.** A held warning starts as soon as the gap and a slot allow, lull or not (criterion 3). The lull only limits what a timetable may schedule (D5).
- **D4. `NightEvent.Kind.WARNING_HELD`** (added after `SOUNDED`). A warning is due and cannot start on this tick; it is emitted once, on the tick it is due, and not again while it waits. Fields: `t, dead_kind, level, section, side, along`. There is no `dead_id`: the one it warns of gets its id when the warning starts.
  - The trace prints who without an id, then where: `  1.000 WARNING_HELD      diver s5`, `grappler s2 R`, `nest far pier`.
  - Nothing plays or draws for it. It is for the trace, the tests and the log of story 2.11.
- **D5. What is wrong with a timetable.** `WaveRules.entry_problem(entry, def) -> String` and `WaveRules.timetable_problems(def) -> PackedStringArray`, both pure.
  - With a timetable that is not empty, the def's own numbers must make sense: `wave_s` above 0, `lull_from_s` above 0 and not above `wave_s`, both finite. A def with no timetable is not checked (test defs leave them at 0).
  - An entry is bad when it is null, its `wave` is under 1, its `at_s` is not finite or under 0, **it is due in the lull** (`NightTicks.of(at_s) >= NightTicks.of(lull_from_s)`: compared in ticks, so 75.0 s is in the lull and 74.9 s is not), or its place is bad (`DeadRules.start_problem()` of its `WarningStart`, as today).
  - When the sim is built, each problem is the fault `wave.bad_timetable` and that entry is dropped (as `dead.bad_start` drops a `StartState` entry); with bad numbers on the def, every entry is dropped.
  - **Criterion 1's third line:** a test hands `timetable_problems()` a def with an entry on the lull's first tick and expects the problem, and walks every def the game can open (`NightDefs.one_night()` and every show-me setup's) expecting none. So a setup that schedules into a lull fails the suite.
  - `StartState.warnings` have no wave and are not checked against a lull: they are a test's and a show-me setup's tool (boundary 2).
- **D6. "Never more than 4 cries" is counted in slots.** Criterion 4 says "when the slots are counted", and the GDD speaks of four places. A warning is one voice and holds one slot.
  - Inside one slot two clips can overlap: a Diver's second shriek starts 36 ticks (0.6 s) before its first ends (story 2.4 AC 2: "the second does not cut the first"). So with four warnings sounding, one of them a Diver, five clips sound for 0.6 s. That is the design since story 2.2 (two players per slot) and is not changed here. It goes into DW-62 as wording the GDD owes.
  - The rope is not a cry and holds no slot (story 2.4). The wind holds none (D9).
- **D7. No wave events here.** `WAVE_STARTED`, the toll and "which wave a warning started in" are stories 2.6 and 2.8 ("Where each item lands": A6 is split three ways). This story stores nothing about waves: a wave's first tick is arithmetic on the def.

**The wind**

- **D8. The wind's row, and its cue.** **(asked)** A sound that is not a row of `SoundCues` cannot be played, and every row names a visual cue (AD-45). The GDD's cue table has no line for the wind: it is ambience and warns of nothing. Built as:

  ```gdscript
  [&"wind", "ambience/wind", &"Ambience", &"fog_drifts", NightTypes.Cue.PHYSICAL],
  ```

  - The cue is the fog's own drift: the architecture calls this sound the "wind and fog bed". `PHYSICAL` is the architecture's class for "the event itself, seen where light falls"; `NightTypes.Cue` gains it. Nothing draws a cue until story 2.7, and the fog is epic 7's.
  - `WatchSoundLibrary` then finds `audio/watch/ambience/placeholder_wind_1.wav` by the row, with no change to its code, and reads its gain from `audio/watch/ambience/loudness.json` (new, written by the tool).
- **D9. `AmbienceAudio` (`watch/sound/ambience_audio.gd`, new): the bed.** A `Node` the night screen makes after `SfxAudio`, and a consumer.
  - One plain `AudioStreamPlayer` named `Bed` (the wind has no place: AD-17 gives it "by pan"), set up by `SoundSetup.configure_unplaced_player()` (D12), on the row's bus.
  - On `NIGHT_STARTED` (tick 0) it takes the first clip of `AmbienceAudio.BED` (`&"wind"`) from the session's `WatchSoundLibrary`, sets `volume_db` to that clip's gain and plays. A sound with no clip plays nothing and reports nothing (it was a setup problem at start). A test ties `BED` to its row.
  - It stops with the scene: the player is freed with the night. No rule stops it in this story (the silence before the sixth toll is story 5.2's).
  - `setup(sounds, faults)`, `on_tick(events, sim)`, `player()` for tests, and `keep_silent()` (D13). `night.gd` gains the accessor `ambience_audio()`.
  - "A lesson or a round" (criterion 5): those screens are stories 2.9 and 2.10, and each adds this same node. Nothing is built for them here.
- **D10. The loop is set where the clip is imported.** `edit/loop_mode=2` in `placeholder_wind_1.wav.import`, then import again. In the trial that gave `loop_mode` 1 (`AudioStreamWAV.LOOP_FORWARD`), `loop_begin` 0 and `loop_end` 881999, the player was still playing after 24 s, and the step from the last frame to the first was half the greatest step elsewhere in the clip. The stream is one shared resource, so nothing sets a loop in code.
- **D11. How loud the wind is.** **(asked)** The rule: ambience sits at least 6 dB under the quietest a cry can be, which is 23 under a near one (far by 15, behind by 2). The stand-in swells and falls: its loudest 3 s are 1.78 LU over its whole 20 s loop, its quietest 4.84 LU under (trial).
  - Built as: **the 23 LU are held at the wind's loudest 3 s.** `SoundConstants.SOUND_LEVEL_LU[&"wind"] = -26.0`: over its whole loop the wind sits 26 LU under a cry at 0 m, so its loudest 3 s sit about 24.2 under, 1.2 clear of the floor.
  - `SoundConstants.AMBIENCE_UNDER_QUIETEST_CRY_DB: float = 6.0` (GDD Game Mechanics 1). The floor is worked out, not written twice: 6 less `DISTANCE_LOSS_MAX_DB` less `REAR_SHADOW_VOLUME_DB` is 23. A test writes 23.0 out.
  - Expect a gain near −29.3 dB (the cries' target −19.4 LUFS, less 26, less the −16.1 LUFS the wind reads at 0 dB).
  - Whether a far whisper is clearly heard over it, and whether it reads as wind, is M2.
- **D12. The loudness tool measures the wind as the game plays it.**
  - **On a plain player.** The tool's one player is a placed one. In the trial the wind read −16.14 LUFS on a plain `AudioStreamPlayer` and −19.15 LUFS on a placed player straight ahead: 3.0 dB apart. Measured on the placed player, the wind would play 3 dB louder in the game than its table says.
    - `SoundConstants.UNPLACED_BUSES: Array[StringName] = [AMBIENCE]`: the buses whose sounds have no place (the ally's, the hands' and the screens' join with their stories).
    - `SoundSetup.configure_unplaced_player(player: AudioStreamPlayer)`: the one setup for such a player (`mix_target` stereo, `max_polyphony` 1). `AmbienceAudio` and the tool both call it, so what is measured is what is played.
    - The tool builds a second, plain player and `route_for()` says which one a sound takes.
  - **A looped clip is recorded for one loop and 3 s more** (`AMBIENCE_WINDOW_S: float = 3.0`), not its length and `MEASURE_TAIL_S`. Its loudness is read over the first loop exactly, and its loudest window by sliding 3 s over it in 1 s steps, across the seam. Both are pure functions with tests.
  - **The capture's length is worked out from the plan** (the longest recording and a second more), not the constant 8.0 it is today: the wind's recording is 23 s. A 26 s buffer worked in the trial.
  - **The order:** the wind is dry (`Ambience` holds no effect) and is measured with the rope, before any cry.
  - `--write` saves `audio/watch/ambience/loudness.json` as it saves the tune's and the rope's tables. **`cries/loudness.json` must again come out byte for byte.**
  - **`--verify` judges the wind twice.** It is in the second spread line with the other sounds (its loudness over the loop, less its level, within 1.0 LU of the cries: that catches a wind far too quiet as well). And a new line gives the floor: the quietest cry's loudness less the wind's loudest 3 s must be at least 23.0. The run fails otherwise. A test hands the pure part 22.9 and expects a failure; 23.0 passes.
  - It adds about 26 s to CI's loudness step.
  - **"There is no music"** (criterion 6) needs nothing built: the game's bus list has no bus for it, and `test_sound_setup.gd` writes that list out.
- **D13. The seven older listening setups keep no wind.** **(asked)** `cry_turn`, `cry_rooms`, `cry_distance`, `warning_grappler`, `warning_diver`, `warning_nest` and `warning_tune` were heard on headphones without a bed (2026-12-10), and their speaker listens are owed in one sitting (DW-75). With the wind under them, that sitting would differ from the headphone listens in two ways at once.
  - Built as: `ShowSetups.NO_BED` lists those seven names, and `DebugTools.prepare_night()` calls `AmbienceAudio.keep_silent()` for them ("what a show-me night needs beyond its `NightDef` goes there"). Every other night plays the wind: `--start=night`, the ten older setups that are nights, and this story's two.
  - **This departs from criterion 5 for those seven nights** ("a night ... the wind bed plays"), on purpose and for a time. It ends with DW-75: once the speaker listens are in, `NO_BED` is emptied and the seven play the wind like any night.
  - **CI leans on it.** The step "a night leaves while a cry sounds" runs `cry_turn` and asks for `sounding=` 1 or more. While `cry_turn` has no bed, that one player is the cry's. On the day `cry_turn` leaves `NO_BED`, the wind alone would satisfy the step with no cry playing: the step must then ask for two players or more (the trial's leave line with the wind under `cry_turn` read `sounding=2`). That change is written into DW-75 (T13), not made here.

**Hearing and proving it**

- **D14. The two show-me setups.** Both are nights on a full span.

  | Setup | What plays | Where the warden is |
  |---|---|---|
  | `four_warnings` | Each round, five warnings due 0.5, 1.0, 1.5, 2.0 and 3.0 s in: a Grappler under the left rail of section 2, a Diver over section 5, a nest in the far pier, the returner under the right rail of section 5, a Grappler under the right rail of section 2. A round is 50 s, five rounds. | Mid-span (along 15), facing the far pier |
  | `ambience` | The wind alone for 10 s; then a whisper from under the left rail of section 6 every 15 s, sixteen times (its first cry only). | Mid section 1 (along 2.5), facing the far pier |

  - **`four_warnings`** is a timetable: `wave_s = 50.0`, `lull_from_s = 5.0`, the five entries in each of waves 1 to 5. From each wave's first tick W the warnings start on W + 30, W + 120, W + 210, W + 300 and **W + 391** (the first Grappler's slot is free after W + 390), and four `WARNING_HELD` come on W + 60, W + 90, W + 120 and W + 180. The last warning (the nest) ends on W + 2610, 6.5 s before the next round.
    - From the warden (printed in the trial): the first Grappler 18.4° left ahead, 4.55 dB down; the Diver straight behind and above, 6.50 dB down with the full rear shadow; the nest straight ahead, 9.00 dB down; the returner behind and to the right, 6.45 dB down; the second Grappler 18.4° right ahead, 4.55 dB down.
    - No clip is pinned. The wind plays under it.
  - **`ambience`** places its whispers through the `StartState` (ticks 600, 1500, … every 900; `with_first_cry_only()`). The rail is 25.0 m along behind the warden: the whisper plays 16.995 dB down (the 15 dB cap and 1.995 of shadow) and 9.98 dB duller above 2 kHz. That is the quietest and dullest a cry can be.
    - The wind's loop is 20 s and a round 15 s, so the whispers fall on the loop's seconds 10, 5, 0 and 15 in turn. The loop's loudest stretch is about its seconds 7 to 17 (trial), so every fourth whisper, the one that starts on second 10, sits in it.
    - No clip is pinned.
  - CI smoke-runs every setup `--show=list` prints: two more runs, 21 setups.
- **D15. The bot.**
  - **A new path, `NightBot.crowd`** (on both defs; `a` is section 2 and `b` the last section but one): a timetable with `wave_s = 76.0` and `lull_from_s = 65.0`. Wave 1 is the made-up wave of D14 (0.5 to 3.0 s) with the def's own places. Wave 2 is the GDD's wave 6 as written (N far 0; R 4; G 8, 10; D 18; N town 20; G 28, 30; D 40; G 52, 54; D 64) with places from `a` and `b`. The bot walks and turns as on the `cries` path. It runs 8940 ticks, past the last Diver's end (4560 + 3840 + 480).
    - It produces `WARNING_HELD` (AD-63), four slots held with a fifth waiting, and a start on the tick after a slot comes free.
    - **The GDD's whole timetable never makes a warning wait** (trial: 40 warnings over six waves, no hold, no late start, four slots at most; in wave 6 the least gap between two starts is 120 ticks). So wave 1 carries every case of waiting, and wave 2 shows that the GDD's densest wave passes untouched.
  - **Per-tick checks that can fail, on every path** (`_gate_problems()`, taking plain values so a test can hand it wrong ones): a `WARNING_STARTED` less than 90 ticks after the one before; more than four of the dead in their warning; the k-th `WARNING_STARTED` of the night is not the k-th entry in due order (its kind and place), or comes before that entry's due tick; a `WARNING_HELD` for an entry that started on its due tick, none for one that did not, or one on another tick than the due one. The due list is worked out in the test with its own arithmetic from the def (`StartState` entries, then the timetable's), never by calling `WaveRules`.
  - "Every warning ends its full length after it starts" exists since story 2.2 (`_warning_problems()`) and runs on the new path as it is.
  - **"Many seeds"** (criterion 7): nothing in this story rolls `sim.rng`, so a seed changes no start. `test_waves.gd` instead makes crowded timetables with its own seeded generator: for 40 seeds on both defs, 12 entries of all four kinds at places the def has, due inside 12 s in half-second steps; each runs in a plain sim until every warning has ended, with the same four checks on every tick, and every entry must have started exactly once.
- **D16. Not in this story.** Nothing arrives when a warning ends (epic 3). Cutting and skipping deck cries, the tune's place before other deck cries, falling cries (epic 3). Wave events, the ally (2.6). Any drawn cue (2.7). The toll and the bell's row (2.8). The one-night timetable's 40 entries, the silence before the sixth toll, dawn (5.2). Places chosen by rule (3.2, 4.9). The wound's pan and filter on the wind (epic 4). The real wind (5.9). No setting, no screen.

## Tasks / Subtasks

Build order (AD-46): the failing tests first; then the constants, the state, the step, the rule and its events; the sim part passes before anything is played; then the row, the wind's import, the tool, the audio node; then the bot path and the show-me setups.

- [x] **T0. Baseline** (all ACs)
  - [x] `pgrep -fa "ci.sh|run_tests|godot"` first: never two engines on this tree. (Another project on this server also runs Godot; leave its processes alone.)
  - [x] Run `tools/ci.sh` on the untouched tree, in the background (about 12 min). Record in the Debug Log: tests, expected, show-me setups, the loudness spread, the time. Expect 4061 tests, 19 setups and 0.11 LU, as the commit `31b0c8b` had.
  - [x] Before any code changes: save the traces of the seven setups of D13 (`godot --headless --path game --fixed-fps 60 -- --frames=<n> --show=<name> --trace --seed=1`, each long enough for two rounds) for T14.
  - [x] While CI runs, write the failing tests in a scratch copy of `game/` with its own `XDG_DATA_HOME` (copy once the CI's import step is past).
- [x] **T1. Failing tests first** (AC 1 to 4). `test_waves.gd` (new) with its spec values written out ("Tests"). Run it from a scratch runner, see it fail or not load, and record which. Say plainly in the record for which other tests this order was kept and for which not.
- [x] **T2. Constants and ticks** (AC 2; D3): `wave_constants.gd` (`WaveConstants.WARNING_GAP_S`), `NightTicks.warning_gap`.
- [x] **T3. The timetable's data** (AC 1; D2): `timetable_entry.gd` with its four factories; `NightDef.wave_s`, `lull_from_s`, `timetable`; `NightDefs.one_night()` (120.0 and 75.0, no entries).
- [x] **T4. The state** (AC 2, 3; D3): `wave_state.gd` (`held`, `gap_left`, `values()`); `NightSim.waves`; `checksum_values()` and its comment.
- [x] **T5. The rule and its events** (AC 1 to 4; D1, D3 to D5)
  - [x] `wave_rules.gd`: `due_tick()`, `entry_problem()`, `timetable_problems()`, `tick(sim)`.
  - [x] `DeadRules.start_due()` becomes `DeadRules.start_warning(entry, sim)`: what it did for one entry, without the loop, the tick test and the fault. Search for every caller and every mention of `start_due` and `voice.no_slot` (`dead_rules.gd`, `night_sim.gd`, `voice_rules.gd`, `test_voices.gd`, `project-context.md`).
  - [x] `night_sim.gd`: build `pending_warnings` from the `StartState` and then the timetable (`wave.bad_timetable` for a bad entry); step 5 calls `WaveRules.tick(self)`; the comments of steps 5, 6 and 12, of `pending_warnings` and of `checksum()`.
  - [x] `NightEvent.Kind.WARNING_HELD` with its Fields comment; `NightTrace` (`DEAD_KINDS`, the line without an id).
  - [x] The comments that say "until story 2.5": `start_state.gd`, `warning_start.gd`, `voice_rules.gd`, `dead_rules.gd`, `test_voices.gd`.
- [x] **The sim part is green here** (`test_waves`, `test_dead`, `test_voices`, `test_night_sim`, `test_trace`), before T6. This includes re-timing the sim tests of "Tests that pin what changes".
- [x] **T6. The row and the import** (AC 5; D8, D10): `NightTypes.Cue.PHYSICAL`; the wind's row in `sound_cues.gd`; `edit/loop_mode=2` in the wind's `.import`, then `godot --headless --path game --import`. `CREDITS.md` in `ambience/` needs no change (its row is there). **From here until T8 has written `ambience/loudness.json`, the real start reports `sound.no_loudness_table` for the wind,** and the tests that read the real folders fail on it (`test_watch_sound_library`, `test_main_flow`), as a smoke run would. That is expected: do T7 and T8 next, and do not chase it.
- [x] **T7. The sound side's constants and setup** (AC 5, 6; D11, D12): `SoundConstants.SOUND_LEVEL_LU[&"wind"]`, `AMBIENCE_UNDER_QUIETEST_CRY_DB`, `UNPLACED_BUSES`, each with its `##` line; `SoundSetup.configure_unplaced_player()`.
- [x] **T8. The loudness tool** (AC 6; D12): the plain player and `route_for()`; the looped clip's recording, its loop loudness and its loudest window; the capture's length; the floor's judgement and line; the pure parts and their tests. Run `--write`, then `git diff --stat game/audio/watch/cries/loudness.json game/audio/watch/tune/loudness.json game/audio/watch/bridge/loudness.json` (expect nothing), then `--verify`. Record the wind's reading alone (`--only=wind`) against its reading in the full run: they must agree to 0.05 LU.
- [x] **T9. `AmbienceAudio`** (AC 5; D9, D13): the node; `night.gd` (made after `SfxAudio`, a consumer, the accessor, the header comment).
- [x] **T10. The audio tests that the gate moves** (D1): `test_cry_audio.gd`, `test_sfx_audio.gd` ("Tests that pin what changes"). Work each expected value out again before writing it.
- [x] **T11. The bot** (AC 7; D15): `NightBot.crowd` in `paths()`; in `test_bot_nights.gd` the per-tick gate check, its can-fail tests, the reach test of the new path, and the `cries` and `warnings` paths' expectations moved by the gate. Record the bot file's run time before and after (the new path is three times the length of `cries`).
- [x] **T12. The show-me setups** (AC 8; D13, D14): the two rows and builders with named constants; `ShowSetups.NO_BED`; `DebugTools.prepare_night()`.
- [x] **T13. Docs**
  - [x] `game/WATCH.md`: the two setups in the form Sonlm uses (*Debug > Customize Run Instances > Main Run Args*: `-- --show=four_warnings`), what each plays and what to listen for, what is measured and not heard; how warnings wait (the gap, the four slots, `WARNING_HELD`); the wind (what it is, that seven setups play none and why, how its level is measured); the loudness tool's new lines; the launch-switch table; CI's time.
  - [x] `_bmad-output/project-context.md`: the dead and the cry slots (one gate, `WaveRules.tick()`, `WaveState`, `WARNING_HELD`, the timetable and `NightDef`'s three fields, `voice.no_slot` gone); Sound (`AmbienceAudio`, the plain player and `configure_unplaced_player()`, the wind's level and floor, the loop's import line, `NO_BED`); CI's time; "Last Updated".
  - [x] `tools/ci.sh`: only its comments on what the loudness step covers and how long it takes. No step changes.
  - [x] `deferred-work.md`: DW-62 gains the wording owed below; DW-68 gains `audio/watch/ambience/loudness.json`; DW-69 gains what story 5.9 must keep for the real wind (measured on a plain player, the loop's import line, the floor at its loudest 3 s; the stand-in is one mono channel played in the centre); DW-74 gains that a held warning takes a slot on the tick after it is freed, one tick after the slot's players were stopped; DW-75 gains M3 of this story, and what closes D13: after the sitting, empty `ShowSetups.NO_BED`, change its tests, and make CI's leave step ask for two sounding players or more (`sounding=([2-9]|[1-9][0-9]+)`).
- [x] **T14. Undo each rule** (project-context.md, Testing Rules). In copies of `game/` in the scratchpad, each with its own `XDG_DATA_HOME`, break one thing at a time from a script and run the named test files. The list is under "Undo list". Every catch must be a failed check by the runner's own FAIL line, never a file that did not load. Fix every survivor. Write "undone N, caught N" in the Debug Log.
  - [x] **The seven setups of D13 are untouched:** the traces saved in T0 against the same runs on the final tree. They must be the same files.
- [x] **T15. Measured checks, then `tools/ci.sh`** on the final tree (background), then the end-of-story chores of `_bmad/custom/gds-dev-story.toml`. After the final CI, touch nothing under `game/` until the commit has landed.
  - [x] Render one round of `four_warnings` and 40 s of `ambience` on a virtual display with their sound tracks (`xvfb-run`, `--write-movie`, `--fixed-fps 60`, ended with `-- --frames=<n>`, never `--quit-after`), with `--trace --seed=1`.
  - [x] From `four_warnings`' trace: the five `WARNING_STARTED` and four `WARNING_HELD` lines and their times against D14.
  - [x] From `ambience`'s `frame.wav`: the wind alone over the first 10 s (its level, and that both channels are the same), and that sound does not stop at 20 s (the loop). For the whisper, render a second time from a scratch copy whose `AmbienceAudio` plays nothing: the two tracks' difference is the wind alone. Record the wind's and the whisper's levels over the whisper's 4.3 s. RMS is not LUFS (story 2.3 D8): give the numbers as RMS and draw no "clearly heard" from them.
  - [x] Run `--start=night` to its leave ten times (`-- --frames=120 --seed=1`): no leak line with the wind sounding (20 of 20 clean in the trial).
  - [x] These are measurements. M1 to M3 are sound: list them as NOT verified.

### Review Findings

Code review of 2026-12-10 and 2026-12-11 (gds-code-review; Blind Hunter, Edge Case Hunter, Acceptance Auditor, each run twice, once on Claude Opus 5.5 and once on Claude Fable 5.2, the model that wrote the story: Sonlm's choice; the diff `4dfd0e0..5dd3731`, 58 files, 5,378 lines, in one run; this file was the spec). The two hunters were given the `game/` and `tools/` part of the diff (5,051 lines); the records part (327 lines) went to the auditors, and to the Edge Case Hunters only for their last step. The first six reviewers were stopped by an interrupt before any reported and were started again from the beginning. 81 findings came in (42, 20 and 19); 37 were left after merging the same finding from up to five reviewers: 3 decisions, 12 patches, 3 deferred, 19 dismissed. Both auditors found every decision D1 to D16 met and no listen claimed; they split on one line of criterion 1 (the first dismissed line below). The reviewers ran no engine and no test. In triage four things were run, each in a scratch copy of `game/`: the tests with `VoiceRules.take()`'s guard taken out (821 passed, 0 failed: no test reaches it); the wind measured with its 3 s window slid in 0.1 s steps (its loudest 3 s read -14.28 LUFS, not -14.36: 0.08 LU louder; the run 1 min 34 s against 35 s); a trace of `four_warnings` (below); and the test runner with its wait moved before its last log check, four runs (nothing was logged in the wait, and the totals line stayed the last line). After Sonlm's answers (each the recommended option) every patch was applied, in a scratch copy of `game/` first and then copied over. Undone 25 single changes as the code now stands, each alone in a copy against its test file, 25 caught, each by a failed check in a file that loaded (26 were written: one condition of the new `late:` line survived, was redundant and was deleted, and two changes that had not loaded were rewritten and run again; every change to the gate check was run again after that deletion, and so was the gate made to wait 91 ticks, which the bot's per-tick check reports as `late:` on tick 120). Four patches have no undo of their own and are not in that count: the runner's reorder (tried by four runs, and CI's new lines by hand on three made-up logs), the crowd test's slot read (it makes a test's reading stricter), the music check (only a changed bus layout could fail it), and `event_at()`'s signature (the same events, held by every test that reads one); and two real runs of the loudness tool for what only its `_run()` reaches (a ping-pong loop on the wind: the run stops; the tune 3 dB quieter: the floor's line fails at 21.18 LU). The loudness tables came out byte for byte from a fresh `--write`, and `--verify` reads what it read (0.11 and 0.12 LU, the wind 24.12 LU under the quietest cry). **Nothing that plays is changed** but one case no setup reaches: a wind with no measured gain is now silent. With the editor's script warnings raised to errors in two scratch copies (the tree before and after the fixes), the changed scripts load as before, `test_show_setups.gd` now loads, and no changed file gained a warning.

- [x] [Review][Decision] M1's text names five beginnings, and the round sounds seven things in its first 6.5 s — `four_warnings` plays whole warnings. Traced (`--fixed-fps 60 -- --frames=700 --show=four_warnings --trace --seed=1`): the starts at 0.500, 2.000, 3.500, 5.000 and 6.517 s, and between them the first Grappler's rope at 4.800 s, 0.2 s before the tune starts, and the Diver's second shriek at 5.700 s, between the tune and the last whisper. `game/WATCH.md`'s M1 and this file's M1 name neither. This follows from the rule, not from the setup: the gap spaces starts only, so with starts back to back at T, T + 90, T + 180 and T + 270 a Grappler's rope (T + 258) always falls 12 ticks before the fourth start. A listener asked "can each beginning be heard as its own?" may count seven, or hear the tune's start behind a rope. M1 has not been heard, so no listen is lost either way. Choices: keep the round (it is what a night sounds like) and say in M1 what else sounds and when; a round of first cries only (the five through the `StartState` with `with_first_cry_only()`, which goes through the same gate), which isolates the spacing but is not what a night plays; both, as two setups. [game/WATCH.md:410] [game/watch/debug/show/show_setups.gd] Decided (Sonlm, 2026-12-11, the recommended option): the round stays as a night sounds, and M1 says what else sounds. Done: `game/WATCH.md`'s M1 and this file's M1 name the rope at 4.8 s and the second shriek at 5.7 s as sounds that are not beginnings, and say the 1.5 s rule spaces beginnings only. Nothing that plays is changed.
- [x] [Review][Decision] The bot's crowd path runs on 20 seeds and both defs, and no seed changes it — `NightBot.crowd` rolls nothing (`sim.rng` is not used by anything this story adds; the path's walk and turn are functions of the tick). It is 8,940 ticks, so 40 identical nights are about 357,600 ticks of the 18 min 44 s CI. D15 already reads criterion 7's "many seeds" as `test_waves.gd`'s 80 seeded timetables. The Completion Notes name the cost; it was offered to Sonlm and not decided. Choices: run `crowd` on one seed per def in `_run_paths()` (the other eight paths as they are); leave it. [game/tests/watch/test_bot_nights.gd:591] Decided (Sonlm, 2026-12-11, the recommended option): one seed per def. Done: `_seeds_of()` gives `NightBot.crowd` seed 1 and every other path 1 to 20; `_test_crowd_is_the_same_on_every_seed` runs it on seeds 1 and 7 and expects the same 87 events but for the seed `NIGHT_STARTED` names (17 starts, 17 ends, 4 holds, 49 sounds), so the day a rule the path reaches begins to roll, the test fails and the seeds come back.
- [x] [Review][Decision] How the floor under the cries is read: the window's steps, and whether the tune is a cry — two readings in D12 that were not put to Sonlm, under the rule Sonlm chose (D11: the 23 LU are held at the wind's loudest 3 s). (1) The 3 s window slides in 1 s steps (`AMBIENCE_STEP_S`). Measured in triage with 0.1 s steps: the stand-in's loudest 3 s are 0.08 LU louder, so the margin is 24.04 LU and not 24.12; the tool's run is 58 s longer (CI's loudness step, about 165 s now). (2) "The quietest cry" is the quietest of the 13 level cries; the tune, the returner's cry, which holds a cry slot and counts for the limit (criterion 4), is left out. With the stand-ins the tune is within 0.12 LU of the cries (`--verify`'s second line), so the margin could read up to 0.12 less. By either reading the floor holds today with 0.9 LU or more to spare; both the wind and the tune are stand-ins until story 5.9. Choices: count the tune now and leave the steps to story 5.9 (DW-69, with these numbers); both now; both with story 5.9. [game/tools/measure_watch_loudness.gd:69] [game/tools/measure_watch_loudness.gd:209] Decided (Sonlm, 2026-12-11, the recommended option): the tune is counted now; the finer steps wait for the real wind. Done: `floor_cries()` (the level cries and every other sound on a level's bus, each as loud as it plays) feeds the Ambience line; a real `--verify` still reads 24.12 LU (the tune reads -19.38 LUFS, not the quietest), and in a scratch copy with the tune's gain 3 dB lower the line read 21.18 LU and failed, so the tune is counted. The steps are a line in DW-69 with the measured numbers.
- [x] [Review][Patch] The wind plays at 0 dB when its clip has no gain: about 29 dB too loud, over every cry (four reviewers) — `AmbienceAudio._start()` takes `gain_db()` without asking `has_gain()`, and `WatchSoundLibrary.gain_db()` gives 0.0 for a clip no table names. The missing table is a setup problem on the start page, and the night still opens (DW-68: an exported build without `ambience/loudness.json` is exactly this). A cry in the same state is a few dB off; the wind is 29.2. Fix: no gain, no bed, as for no clip; a test with a wind clip and no table entry. [game/watch/sound/ambience_audio.gd:66] Done: `_start()` plays nothing unless `has_gain()`; `_test_no_gain` (a missing table; a table that names another clip).
- [x] [Review][Patch] The per-tick gate check has no line for a warning that starts later than it may (three reviewers) — `GateCheck.problems()` holds the gap, the order, "not before it is due", the limit and the holds. A gate that keeps a warning waiting with the gap over and a slot free passes all five on the 80 crowded timetables and on every bot tick; only the tests with fixed ticks would see it, and criterion 3 says a waiting warning starts as soon as it can. Fix: a `late:` line (something is due and not started, the gap is over, fewer than four were in their warning after the tick before, and nothing started), with its can-fail case in both test files. Both callers hand in the count the same way (the dead whose phase is the warning; `test_waves.gd` hands `sim.dead.size()` today). [game/tests/watch/gate_check.gd:91] Done: the `late:` line, with five can-fail checks in `test_waves.gd` and a case in `test_bot_nights.gd`; both callers count through `GateCheck.count_in_warning()`. The crowded timetables and every bot tick are now checked for it. A condition written first ("nothing started on this tick") survived its undo and was deleted: after a start the gap has only begun.
- [x] [Review][Patch] `VoiceRules.take()`'s branch for a full table has no test since "a fifth is a fault" became "a fifth waits" — taken out in a scratch copy, `test_voices`, `test_dead`, `test_waves` and `test_bot_nights` all pass (821 checks). The guard stays: `take()`'s 0 has a designed caller to come (project-context, "a deck cry without a slot skips to its next 8 s mark", epic 3), and without it a call with four held would write the fourth slot's holder (`_holders[-1]`). The project's rule for a guard that stays is a test that reaches its state: `take()` called with four held gives 0 and changes nothing, as `test_voices.gd` already calls `release()` directly. [game/watch/sim/voice_rules.gd:20] Done: `test_voices.gd` calls `take()` with all four held and expects 0 and an unchanged table; without the guard the table reads [1, 2, 3, 9].
- [x] [Review][Patch] What the engine logs in the test runner's new 0.3 s, or at its exit, is counted by nothing (four reviewers) — the wait comes after the runner's last log check and after its logger is taken off, and CI's test step reads only the totals line. The leak line the wait was added for (8 of 10 runs without it) would pass CI if it came back. Fix: the wait before the last log check (tried: nothing is logged there); `tools/ci.sh` fails the test step on a bad line after the totals line. [game/tests/run_tests.gd:50] [tools/ci.sh:165] Done: the wait is before the runner's last look at the log; `tools/ci.sh` reads the lines from the totals line on and fails on a bad one (tried by hand on three made-up logs: clean, a leak line after the totals, a warning after the totals).
- [x] [Review][Patch] The loudness tool takes any loop for a forward loop over the whole clip (three reviewers) — `is_looped()` is "not `LOOP_DISABLED`", and `loop_lufs()` and `loudest_window_lufs()` read the first `clip_s` as one loop and the next 3 s as its seam. A ping-pong or backward loop, or one that begins after frame 0 or ends before the last, would be measured at the wrong place and a gain written with no notice. The real wind of story 5.9 is the clip this protects. Fix: a pure check, and the run stops on a looped clip that is not `LOOP_FORWARD` from frame 0 to its last frame. [game/tools/measure_watch_loudness.gd:443] Done: `loop_problem()` with its tests (ping-pong, backward, a late begin, an early end, the real wind); the run stops on one. Run for real in a scratch copy with the wind imported as a ping-pong loop: "its loop is not a forward one (loop mode 2); only a forward loop over the whole clip can be measured", exit 1.
- [x] [Review][Patch] `ambience/loudness.json` says its gain is for the clip "played straight ahead as the game plays it"; the wind is measured with no place, on a plain player — the text is the tool's one `SOUND_ABOUT` for every folder. Someone measuring the wind as the table describes would read it 3 dB off, the error D12 exists to prevent. Fix: the tool writes a text of its own for a folder whose sound has no place; the table written again by `--write` (the other three tables must come out byte for byte). [game/tools/measure_watch_loudness.gd:80] Done: `UNPLACED_ABOUT` and `about_for()`; the wind's table carries the new text. A fresh `--write` in the scratch copy gave all four tables byte for byte (the wind's with the new text, written there by hand first), and a test reads the three sound tables' texts from the game's folders.
- [x] [Review][Patch] `test_show_setups.gd`: three checks say other than they check — "no two of them start within 90 ticks" compares two of the 24 differences; "the eleven older nights" lists ten (D13 says ten); the loop variable `round` shadows the engine's `round()` (an analyser warning the editor shows and a headless run does not). [game/tests/watch/test_show_setups.gd:827] [game/tests/watch/test_show_setups.gd:918] [game/tests/watch/test_show_setups.gd:817] Done: every one of the 24 pairs of starts is compared (the closest are 90 apart); "ten older nights"; the loop variable is `round_index` (with the editor's warnings raised to errors in a scratch copy the file did not load before and loads now).
- [x] [Review][Patch] `test_bot_nights.gd`: three checks say other than they check — "a warning starting that nobody asked for" has an entry still due, so it reaches the "entry next due is" line and never the "no entry asked for" line (which `test_waves.gd` reaches, and this file's `_gate_problems()` never does); "a start 52 ticks after the one before" is fed on tick 51 and looks only for the word `gap:`; the crowd test reads a start's slot from whatever event follows it, where `test_waves.gd` checks that it is that dead's `CRY_STARTED`. [game/tests/watch/test_bot_nights.gd:2006] [game/tests/watch/test_bot_nights.gd:2064] [game/tests/watch/test_bot_nights.gd:1939] Done: the old case is named for what it reaches ("not the one next due"), and a night with one warning reaches the "no entry asked for" line through `_gate_problems()`; the stray start is checked for "tick 51, 51 ticks after"; the crowd test takes a start's slot only from that dead's own `CRY_STARTED`.
- [x] [Review][Patch] `test_sound_setup.gd`: half of "no bus for music" cannot fail (four reviewers) — `not ORDER.has(&"Music") and ORDER.size() == 19` compares the test's own list with literals. What holds criterion 6's second line is the installed names against the 19 written out, and the search of the installed names for "music". [game/tests/watch/test_sound_setup.gd:94] Done: the check reads the installed names only.
- [x] [Review][Patch] `AMBIENCE_SECTION: int = 6` writes the span's last section as a literal — "no literal 6 or 30 outside `night_defs.gd` and tests: ask the `NightDef`" (AD-42); `ambience()` has the def in hand. The other section constants of the file are places on the span, not its count. [game/watch/debug/show/show_setups.gd:106] Done: the constant is gone; `ambience()` asks `def.section_count`.
- [x] [Review][Patch] `DeadRules.event_at()` is a pure query that takes the whole sim — it is new and public (the gate calls it for `WARNING_HELD`) and reads only `sim.geometry`. The rule (AD-67): a pure query takes the pieces it reads; `sim` last is the mark of a function that changes state. [game/watch/sim/dead_rules.gd:222] Done: it takes the `SpanGeometry`; both callers hand `sim.geometry`.
- [x] [Review][Patch] Five texts — (1) `project-context.md` still says "A test that plays a clip and returns is safe (no frame passes in the runner)" beside this story's new rule that a plain player starts at once: the old sentence is true of a placed player only. (2) The same file's "the one comparison with the clock in the sim is the gate's" is not so: `DeadRules.tick()`, `SpanRules` and `HoldRules` compare a stored tick with `sim.tick`, all older than this story; the gate's is the one comparison with a timetable. (3) `game/WATCH.md`'s CI line gives the wind 26 s of the loudness check (D12's forecast); measured it is about 35 s (130 s to 165 s). (4) `deferred-work.md`: DW-68's title says two tables and its body three; DW-75's title names stories 2.2 to 2.4 and its body holds this story's M3. (5) This file: "Five new `class_name`s" are six with `GateCheck`; `DeadRules.event_at()`, `SoundConstants.UNPLACED_PLAYER_POLYPHONY` and `test_watch_sound_library.gd`'s own copy of two rows are not named among what the story did not ask for. [_bmad-output/project-context.md:100] [game/WATCH.md:739] Done: all five (the two sentences of `project-context.md`; `WATCH.md`'s CI line, which now also says the crowd path's one seed; the two titles; this file's note on the six `class_name`s).
- [x] [Review][Defer] A `NightDef` has no count of waves, and nothing says whether a timetable's own entries will wait [game/watch/sim/wave_rules.gd:42] — deferred to story 5.2, DW-76. `entry_problem()` takes any wave of 1 or more, so a wave 7 typed into the one night's timetable is scheduled after its last wave with no fault; and a timetable whose entries collide at the gate, or are pushed past their wave's end, shows only as `WARNING_HELD` lines. `NightDefs.one_night()` has no entries until story 5.2, so there is nothing to check yet (the trial found the GDD's 40 entries never wait).
- [x] [Review][Defer] The floor's 23 LU count the distance cap and the rear shadow's 2 dB, not its 10 dB of treble [game/watch/sound/sound_constants.gd:290] — deferred, the GDD's own arithmetic (criterion 6 writes it out), DW-77. A cry far behind is also 10 dB duller above 2 kHz, which lowers its loudness as the meter counts it, so 23 LU under a near cry is less than 6 LU under the quietest cry as heard. The story's render has the first whisper's right ear 5.0 dB over the wind (RMS). M2 is the listen that judges it.
- [x] [Review][Defer] Nothing in the game reports a bed that does not loop [game/watch/sound/ambience_audio.gd:59] — deferred to story 5.9, a line in DW-69. A real wind imported without the loop line would play once and stop, with no setup problem; the two tests that hold the loop name the stand-in's path.

Dismissed, each with its reason:

- **Criterion 1's "so a show-me setup can reach wave 4 in about a minute"** (the auditor on Opus: partly met; the auditor on Fable: met). `four_warnings` has 50 s waves, so its wave 4 starts at 150 s, and no other setup has a timetable. Read as what the def's own wave length makes possible: a test def with 10 s waves has its wave 4 on tick 1800 (`_test_due_tick`), and the first setup that needs several short waves is the toll's (story 2.8). Sonlm may read it otherwise.
- **A fault in `DeadRules.start_warning()` when no slot is free** (four reviewers). D1 decided it: "No guard is left in its place", and the gate is its one caller, which asks `free_slot()` first. What differs from `take()` above: a warning without a slot has no designed caller, and a deck cry without one has.
- **The bed starts only on `NIGHT_STARTED`** (a night entered after tick 0 would have none): every `NightSim` starts on tick 0, and D9 names the event.
- **`keep_silent()` before `setup()`, and `prepare_night()`'s `is AmbienceAudio`:** `Main` sets a night up before it prepares it; the `is` is `_pin()`'s reviewed pattern for a night scene run on its own.
- **Seconds that are finite and beyond counting (1e300):** a def is written in code; the check for a number that is not finite is the one the undo pass found reachable.
- **The floor passes with no cry, or with no wind, measured:** `--verify` measures every clip (it refuses `--only`), and a missing row, clip or table fails `test_sound_cues`, `test_watch_sound_library` or `test_main_flow` first.
- **A looped Ogg or MP3:** every sound of the game is a `.wav` (project-context, Assets).
- **The table cannot be worked out again from its rounded fields (-29.3 against -29.2), and the real table's test allows 0.5 dB:** the format is story 2.1's, shared with the cries' table; the gain comes from the unrounded reading, and `--verify` in CI holds the floor, not that test.
- **The wind's literal exemption in `test_sound_cues.gd`, the fake gain written in two test files, the stand-in's measured gain written out:** spec values are written out in tests (Testing Rules); the next row gets its own line on purpose.
- **`loop_end` 881999 of 882000 frames:** printed from the engine in the trial; the seam's step was measured at half the clip's greatest.
- **The gate builds two small arrays on every tick:** no cost was measured, and an early return would be a branch no test can catch.
- **`GateCheck.due_of()` with an entry the sim drops:** its callers hand it defs whose entries are good.
- **CI's leave step would pass on the wind alone once `NO_BED` is emptied:** D13 says so, and DW-75 holds the change.
- **`--write` saves a gain without judging the floor:** `--write` then `--verify` is the rule, and CI runs `--verify`.
- **No report of a long wait:** `WARNING_HELD` is the report; what a timetable may do is DW-76.
- **T14 is ticked with one change nothing catches** (`configure_unplaced_player()` taken out of `AmbienceAudio.setup()`): it writes the engine's defaults, the Debug Log says so, and D12 names the call. "The same holds for the tool's own call": by reading, no test reaches the tool's `_run()`; that call is not one of the 216.
- **One sentence of `game/WATCH.md` changed after the final CI:** the pre-commit hook ran CI on the committed tree, or the commit would not exist.
- **No test holds "the floor is judged at the loudest 3 s and not over the loop":** one line of the tool's `_run()`, shown once by a real run with numbers chosen so that only that line fails (Debug Log), which is the project's way for what only a run reaches.
- **T1's record is silent on the sound-side tests' order; `wave_constants.gd`'s "so each start can be heard as its own":** the order cannot be recovered now, and the second is the rule's purpose, not a claim of a listen.

## Dev Notes

### What this story is

Until now a warning started on the tick a `StartState` gave it, and a fifth with four sounding was a fault. This story adds the rule that decides when a warning may start: never within 1.5 s of the last start and never without a free slot. A warning that cannot start waits, whole. It adds the timetable that says when warnings are due, wave by wave, and it starts the wind under every night, measured to stay 23 LU under a near cry.

It has three parts that can each be green on their own: the sim (T2 to T5), the wind and its measurement (T6 to T9), and the proof (T10 to T12). The largest single piece of work is not new code: it is re-timing the tests that started warnings together (D1).

### Trial results (scratch scripts in a copy of `game/` at `913135b`, 2026-12-10, Godot 4.7.2 headless, Dummy audio driver)

Nothing here was heard.

- **The gate, worked by hand in a small model** (step 5 before step 6, a 90-tick countdown, four slots, first due first). Work each number out again before writing it into a test.

  | Due ticks (kind) | Starts | `WARNING_HELD` on | Slots |
  |---|---|---|---|
  | 30 G, 60 D, 90 N, 120 R, 180 G (the made-up wave) | 30, 120, 210, 300, 391 | 60, 90, 120, 180 | 1, 2, 3, 4, 1 |
  | 0 G, 0 D, 0 N, 361 G, 481 G | 0, 90, 180, 361, 481 | 0, 0 | 1, 2, 3, 1, 4 |
  | 30 G, 390 G, 391 G | 30, 390, 480 | 391 | 1, 2, 1 |
  | 0 N, 10 N, 20 D, 30 G, 40 G, 600 G | 0, 90, 180, 270, 631, 721 | 10, 20, 30, 40, 600 | 1, 2, 3, 4, 4, 3 |
  | 30 G, 30 N (one tick) | 30, 120 | 30 | 1, 2 |
  | 30 G, 90 D, 150 N, 420 G, 600 N, 700 D (the bot's `cries`) | 30, 120, 210, 420, 600, 700 | 90, 150 | 1, 2, 3, 1, 4, 2 |
  | 30 R, 60 G, 90 D (the bot's `warnings`) | 30, 120, 210 | 60, 90 | 1, 2, 3 |

  - In the made-up wave the warnings end on 390, 600, 2610, 660 and 751. The fifth starts on 391: 211 ticks after it was due, 91 after the fourth.
- **The GDD's timetable:** all six waves on 7200-tick waves are 40 warnings (23 Grapplers, 8 Divers, 4 nests, 5 of the returner). None is held and none starts late; four slots are held at most. Wave 6 alone: starts on 0, 240, 480, 600, 1080, 1200, 1680, 1800, 2400, 3120, 3240 and 3840, slots 1, 2, 3, 4, 2, 3, 2, 4, 2, 1, 2, 1.
- **The seven older listening setups** under the gate: no warning moves and none is held. Least ticks between two due warnings: `cry_turn` 390, `cry_rooms` 420, `cry_distance` 420, `warning_grappler` 600, `warning_diver` 720, `warning_nest` 2700, `warning_tune` 600. Most slots held: 1, 3, 2, 1, 1, 1, 1.
- **The wind's clip** as imported today: 20.0000 s, mono, 44,100 Hz, 16-bit, no loop. With `edit/loop_mode=2` and a new import: `loop_mode` 1, `loop_begin` 0, `loop_end` 881999. `Ambience` is bus 2 and holds no effect.
- **The wind's loudness at 0 dB through `Ambience`** (the tool's own LUFS code on a capture on Master):
  - a plain `AudioStreamPlayer` (`mix_target` 0, `max_polyphony` 1, the defaults): −16.14 LUFS over one loop; −16.12 over 21 s; both channels the same; peak −4.58 dBFS;
  - a placed player set up as a cry player, 1 m straight ahead: −19.15 LUFS;
  - the plain player at −24 dB: −40.14 LUFS, so a gain comes out dB for dB.
- **The wind's swell:** 3 s windows in 1 s steps, less the whole loop, in LU: 0.0, −1.2, −3.1, −4.8, −4.2, −2.0, −0.2, 1.2, 1.8, 1.7, 1.2, 1.0, 1.1, 1.0, 0.7, 0.1, −0.4, −0.5 (starts 0 to 17 s; the two windows across the seam were not read). Loudest 1.78 over, quietest 4.84 under.
- **The loop's seam:** the greatest step between two frames within 200 frames of 20.0 s is 0.031; elsewhere in the clip 0.061. Still playing after 24 s, at 4.06 s of the second loop.
- **A capture of 26 s** (`AudioEffectCapture.buffer_length`) gave all 1,058,400 frames asked of it.
- **Leaving with the wind sounding:** a scratch night with a looped plain player on `Ambience` left through `Main.leave()` 20 times (12 of `cry_turn` on `--fixed-fps 60 -- --frames=90 --trace`, 8 of `--start=night -- --frames=120`): no leak line, no warning. The trace's leave line read `sounding=2` (the wind and the whisper) in that scratch copy, where `cry_turn` had the wind.
- **A looped player and the test runner:** in the same scratch copy, where every night plays the looped wind, `test_main_flow`, `test_show_setups` and `test_cry_audio` ran to their end in one run: 619 passed, 0 failed, the runner's own check for engine errors and warnings passed, no leak line at its exit.
- **The two setups' places**, printed from `SpanGeometry` and `CryMix` for a warden on the centre line facing the far pier:
  - from along 15: under the left rail of section 2, 7.5 m along, 18.4° left, −4.551 dB, shelf −0.26 dB (the right rail the same, mirrored); over section 5, 7.5 m along, straight behind, −6.500 dB, shelf −10.00 dB; the far pier, 15.0 m along, −9.000 dB, no shelf; under the right rail of section 5, 7.5 m along, 161.6° to the right, −6.449 dB, shelf −9.74 dB;
  - from along 2.5: under the left rail of section 6, 25.0 m along, 174.3° round, −16.995 dB, shelf −9.98 dB. Along 2.5 can be stood on.

### Current state of the files this story changes (read 2026-12-10 at `913135b`)

- `watch/sim/night_def.gd`: `name`, `section_count`, `planks_per_section`, `start`. `night_defs.gd`: `one_night()` only.
- `watch/sim/night_sim.gd`: `pending_warnings: Array[WarningStart]` (the `StartState`'s good entries, each a copy at rest); `_apply_warnings()` fills it and reports `dead.bad_start`; `_step_clock()` (step 5) emits `NIGHT_STARTED` on tick 0, then calls `DeadRules.start_due(self)`; `_step_dead()` (step 6) calls `DeadRules.tick(self)`; `checksum_values()` lists the dead, the slots, the pending entries and the next id.
- `watch/sim/dead_rules.gd`: `start_due(sim)` starts every pending entry whose tick is this tick, in list order, each taking `VoiceRules.take()`; with no slot it reports `voice.no_slot` and drops the entry. `tick(sim)` counts down, emits the score and `WARNING_ENDED`, frees the slot. **Keep `tick()` and the tick arithmetic exactly:** begun on T of N ticks ends on T + N, and a warning is not counted on the tick it began.
- `watch/sim/voice_rules.gd`: `free_slot(voices)`, `take(dead_id, sim)`, `release(slot, sim)`. `voice_state.gd`: the holders. `voice_constants.gd`: `CRY_SLOT_COUNT` 4. Only comments change here.
- `watch/sim/night_ticks.gd`: one `int` per duration, set in `_init()` through `of()`.
- `watch/sim/night_event.gd`: 23 kinds, each with a "Fields:" comment that a test reads from the source. `watch/sim/night_types.gd`: `Cue { POINTER }`.
- `watch/content/sound_cues.gd`: five rows; `is_level_cry()`, `has()`, `row()`, `ids()`.
- `watch/sound/sound_constants.gd`: `AMBIENCE` and the other bus names; `SOUND_LEVEL_LU` (`tune` 0.0, `rope_strained` 0.0); `DISTANCE_LOSS_MAX_DB` −15.0; `REAR_SHADOW_VOLUME_DB` −2.0. `sound_setup.gd`: `configure_cry_player()`, `route_slot()`, `install()`.
- `watch/sound/watch_sound_library.gd`: reads every row whose clips do not start with `cries/`. Not changed: the wind's row is enough.
- `watch/night/night.gd`: `setup()` makes the span view, the warden, the hands, `CryAudio` and `SfxAudio`, in that order, each a consumer.
- `watch/debug/debug_tools.gd`: `prepare_night(night, show_name)` pins clips for two setups through `night.call(&"cry_audio")`. `watch/debug/show/show_setups.gd`: nineteen rows. `watch/debug/trace.gd`: `DEAD_KINDS`, `_dead_line()`. `watch/debug/bot/night_bot.gd`: `paths()` lists eight; `cries` and `warnings` place warnings through the `StartState`.
- `tools/measure_watch_loudness.gd`: `_run()` plans every clip (`measuring_order()`), builds one placed player and a capture of `CAPTURE_S` 8.0 s, and measures each for its length and `MEASURE_TAIL_S`; the pure parts are statics at the bottom, each with a test.
- `audio/watch/ambience/`: `placeholder_wind_1.wav`, its `.import` (`edit/loop_mode=0`, `compress/mode=0`) and `CREDITS.md`. No `loudness.json` yet.
- **Not touched:** `SpanGeometry`; `CryMix`; `CryAudio` and `SfxAudio`; `watch_bus_layout.tres`; the cries, the tune and the rope and their tables; the stand-in script and its four files' bytes; the stereo tool; the cry gallery; everything of the ear test.

### The sim

- One tick, in order: step 5 emits `NIGHT_STARTED` (tick 0), then the gate (a start's two events, then this tick's `WARNING_HELD`s); step 6 counts every warning down, emits its score and any `WARNING_ENDED`. The first seconds of the made-up wave, as the trace prints them:

  ```
    0.500 WARNING_STARTED   grappler#1 s2 L
    0.500 CRY_STARTED       grappler#1 slot1
    1.000 WARNING_HELD      diver s5
    1.500 WARNING_HELD      nest far pier
    2.000 WARNING_STARTED   diver#2 s5
    2.000 CRY_STARTED       diver#2 slot2
    2.000 WARNING_HELD      returner s5 R
    3.000 WARNING_HELD      grappler s2 R
    3.500 WARNING_STARTED   nest#3 far pier
  ```

  On tick 120 the Diver starts and the returner comes due and is held: the start's events come first.
- A warning that starts on the tick it is due emits no `WARNING_HELD`. One that waits emits exactly one.
- `gap_left` is 0 in a new night, so a warning due on tick 0 starts on it.
- A timetable entry and a `StartState` entry are the same thing once they are in `pending_warnings`: a `WarningStart` with a due tick. Do not keep a second list or a flag for where an entry came from.
- `WaveRules` asks `VoiceRules` whether a slot is free and `DeadRules` to start the warning (AD-7: "owned by `wave_rules`, which asks `voice_rules` for the slot"). `DeadRules` keeps the one place a `DeadState` is made.
- Rule scripts are static functions; a function that changes state takes `sim: NightSim` last and returns nothing.
- Every new stored fact (`held`, `gap_left`) goes into `checksum_values()`. A test shows two nights that differ only in `held` have different checksums; the gap is read from `checksum_values()` ("Tests").
- No `match` on a kind is added. If one is, it names all four kinds, with no `_:` arm.

### The wind

- **Never play the wind on a placed player, and never measure it on one** (3.0 dB apart, trial). Both the game and the tool go through `SoundSetup.configure_unplaced_player()`.
- The wind's gain goes on the player's `volume_db`. Never on the `Ambience` bus's volume (a bus value has one owner, AD-51; `EngineGlobals.apply()` writes 0 dB there).
- `AmbienceAudio` decides nothing: it starts the bed when the sim says the night started. It reads no camera and has no per-frame work.
- **In the test runner no sound time passes:** a player that was started reads as playing until it is stopped or freed. A test of the loop reads the stream's `loop_mode`; that the sound goes on past 20 s is a measurement on a render (T15).
- A test that needs the `Ambience` bus installs the game's layout (`EngineGlobals.apply()`) and puts the default back in its `_after_all()`.
- `DebugTools.sounding_players()` counts plain players too, so the wind is in the `GAME_LEFT` line of every night that plays it.
- The stand-in is one mono channel, played equally in both ears. A real wind bed may be stereo; that is story 5.9's, with the project's import default (`force/mono=true`) to decide then.

### Tests (one file per system; spec values written out literally, never read from the constants under test)

- **`test_waves.gd`** (new):
  - the gap is 1.5 s and 90 ticks; the one night's wave is 120 s (7200 ticks) and its lull starts at 75 s (4500), and it has no entries;
  - `due_tick()`: on the one night, wave 1 at 5 s is 300, wave 3 at 5 s is 14700, wave 6 at 64 s is 39840; on a def with `wave_s` 10, wave 2 at 1.0 s is 660 and wave 4 at 0 s is 1800;
  - the spacing (AC 2): two Grapplers due on 0 and 60: `WARNING_HELD` on 60 with the second's kind, level, place and along and no id, its start on 90; three due on 0, 60 and 70 start on 0, 90 and 180 (from the last start, not from the last due: 150 would be wrong);
  - the whole warning is shifted: a Diver due on 60 behind a Grappler on 0 starts on 90, its second shriek comes on 312 and it ends on 570;
  - the limit (AC 3): the made-up wave's row of "Trial results", every start, hold, slot and end; on both defs;
  - the tune counts (AC 4): in that wave the returner's warning holds slot 4 and the fifth waits behind it; a rope's `SOUNDED` holds no slot (with four held, a Grappler's rope sounds and nothing waits for it);
  - ties: two due on one tick start in list order; a `StartState` entry and a timetable entry due on one tick: the `StartState`'s first;
  - a warning that starts on its due tick emits no `WARNING_HELD`; one that waits emits exactly one over its whole wait;
  - the lull (AC 3): on a def with `wave_s` 10 and `lull_from_s` 5 (600 and 300 ticks), three Grapplers due at 4.5, 4.7 and 4.9 s start on 270, 360 and 450: two of them inside the lull, with no fault;
  - a second wave's clock: on the same def, an entry of wave 2 at 1.0 s starts on 660;
  - `timetable_problems()` (AC 1): none for a good def; one each for `wave_s` 0, `lull_from_s` 0, a lull start beyond the wave, a wave 0, a negative second, a second that is not a number, an entry on the lull's first tick (and none one tick before it), a bad place; none for a def with no timetable and all three numbers at 0;
  - a sim built from a def with one bad entry among good ones: `wave.bad_timetable` once, the good ones start;
  - no def the game can open has a timetable problem: `NightDefs.one_night()` and every `ShowSetups.def_of()` that is a night;
  - the base facts: `held` is in the checksum (a night with a Grappler due on 0 and one due on 10, against a night with the first alone, differ on tick 10); `gap_left` is read from `checksum_values()` itself, as story 2.2 did for the slot table, because no two nights reachable through ticks differ in the gap alone (it always follows from the warning that just started): the value is 90 after a start, 89 a tick later and 0 from the 90th tick on;
  - the random timetables of D15, with the four checks on every tick, and a can-fail line for each check (hand it a start 89 ticks after another, five in their warning, a start a tick before its due, an entry out of order).
- **`test_voices.gd`** (changed): "a fifth is a fault" becomes "a fifth waits" with the row of "Trial results"; the other tables from that table's rows; the header comment.
- **`test_dead.gd`** (changed): every situation with two warnings under 90 ticks apart; the readers of `sim.pending_warnings`.
- **`test_night_sim.gd`** (changed): `WARNING_HELD`'s Fields comment; the kinds the events' check drives through (add `NightBot.crowd`); the checksum lines above if they live here.
- **`test_trace.gd`** (changed): `WARNING_HELD`'s three line forms; the traced warning (two due on 30) gains its `WARNING_HELD` line and its nest starts on 120.
- **`test_sound_cues.gd`** (changed): six rows written out; the wind's bus is a bus of the layout; `Cue.PHYSICAL`; the wind is not a level's cry.
- **`test_watch_sound_library.gd`** (changed): on the real folders `wind` has one clip of 1200 ticks with its gain in `ambience/loudness.json`; it loops forward from frame 0 to 881999; the tune's phrase, the rope and the bell still do not loop.
- **`test_sound_setup.gd`** (changed): `configure_unplaced_player()` sets what D12 names; the bus list still holds no bus for music.
- **`test_measure_watch_loudness.gd`** (changed): the floor is 23.0 (6 + 15 + 2, each written out); the floor's judgement fails at 22.9 and passes at 23.0; the loudest window of frames made in the test (a quiet stretch and a loud one: the loud one is found, also when it lies across the seam); the loop's loudness reads the first loop only; `route_for()` sends the wind to the plain player and the rope and the tune where they went; the capture's length for a plan with a 20 s loop; the wind is measured before any cry; `tables_for()` writes the wind's table with the gain for a level of −26.0.
- **`test_ambience_audio.gd`** (new): `BED` is a row whose bus is `Ambience`; before the first tick nothing plays; after a tick with `NIGHT_STARTED` the `Bed` player plays the wind's clip on `Ambience` at the table's gain, written out; a tick without `NIGHT_STARTED` starts nothing, and a second `NIGHT_STARTED` does not start it over; `keep_silent()` before the first tick: nothing plays; a library with no wind clip: nothing plays and no fault; the player is a plain `AudioStreamPlayer`, never a placed one; in a night screen the node comes after `SfxAudio`, and freeing the night frees the player.
- **`test_show_setups.gd`** (changed): twenty-one names; each new row, its def (the start, the timetable's entries for the first two waves or the `StartState`'s first entries written out, the counts), its screen; `NO_BED` is the seven names written out; for every setup that is a night, one tick of a real night screen prepared by `DebugTools`: the bed plays, or does not for the seven.
- **`test_bot_nights.gd`** (changed): D15's checks and their can-fail tests; the `crowd` path's reach on both defs (its 17 starts: wave 1's on 30, 120, 210, 300 and 391, wave 2's on 4560 plus the GDD's wave 6 ticks of "Trial results"; four holds, all in wave 1; four slots held with one waiting).
- **`test_cry_audio.gd`, `test_sfx_audio.gd`** (changed): see the next section.
- **`test_main_flow.gd`**: the real start still has no setup problem (the wind's table exists).
- **Not testable headless:** what any of it sounds like. Those are M1 to M3.

### Tests that pin what changes (change the test with the code, and say so in the record)

Found by searching for `WarningStart.` in the tests at `913135b`. Line numbers are that commit's.

- `test_voices.gd`: line 47 (three on tick 0: the slot table becomes `{0: [1], 90: [2], 180: [3], 312: [2], 361: [1], 481: [4]}` over 500 ticks, the holders `[4, 2, 3, 5]`); 76 (30, 390, 391: the third now starts on 480 in slot 1); 86 (the fifth); 125 (two on 0).
- `test_dead.gd`: line 355 (`_test_two_on_one_tick`, two due on 40: it now holds the tie's order and the wait, the second starting on 130); 439 (four on tick 0, expected to cry on the first tick: now one does, and the four have started by tick 270, with no fault); 443 (two returners on 0); 449 (30 and 50, for the checksum); 592 (two Divers on 0). Lines 608, 615 and 622 are 102, 96 and 222 ticks apart and do not move. Lines 171 to 174, 367, 382 and 579 read `sim.pending_warnings`: an entry now leaves that list when it comes due, which is the tick it starts on unless it is held.
- `test_cry_audio.gd`: same-tick pairs and triples at lines 195, 341, 469, 596, 656, 711, 917, 977, 1008, 1029, 1047, 1117, 1138 and 1436; the fed night at 500 (its six warnings now start on 30, 120, 210, 420, 600, 700, so every count keyed by tick moves; the looks per dead do not, a warning's length is unchanged); 427 to 434 count sounding players under a viewport.
- `test_sfx_audio.gd`: lines 170, 339 and 438 (two on tick 0).
- `test_trace.gd`: line 182 and the text it expects.
- `test_bot_nights.gd`: line 1457 (two on 0); `_test_cries_reaches_its_cases` and `_test_warnings_reaches_its_cases` (the starts of "Trial results"; the walking bot is elsewhere when each cry starts, so the least and greatest distance may move; the count of distance looks, 12960, does not); `WARNING_HELD` is produced by `cries` (two holds), `warnings` (two) and `crowd` (four), so the check that every kind is produced needs no path of its own.
- `test_show_setups.gd`: the list of nineteen names and its size.
- `test_sound_cues.gd`: the list of ids; "every row was looked at".
- **Where a test only needs two warnings sounding together,** give the second a due tick 90 after the first and move its expected ticks. Where a test is about the tie itself, keep the tie and expect the wait.
- **This list is what was found by reading, not a promise that it is whole.** Visit every test that starts more than one warning, or that counts events, cries or playing players. The expected values here were worked out in a model: work each out again before writing it.

### Undo list (T14; at least one test must go red for each)

- **The gap:** 89 and 91 ticks; counted from the last due tick, not the last start; not reset by a start; reset by a hold; `gap_left` not counted down on a tick with nothing held; a new night starting with a gap.
- **The limit:** a fifth started with four held; the slot taken on the freeing tick (T + N) instead of the tick after; a held warning started while the gap runs because a slot is free; started because the gap is over while no slot is free.
- **The order:** the last due first; two starts on one tick; a timetable entry before a `StartState` entry due on the same tick; the timetable's own order reversed for a tie.
- **`WARNING_HELD`:** emitted on every waiting tick; emitted for a warning that started on its due tick; not emitted; emitted before the start's events; with a `dead_id`; with the wrong place.
- **The whole warning:** a held warning's countdown started when it came due; its score counted from the due tick.
- **The timetable:** wave *n* starting on *n* × the wave; seconds truncated, not rounded; the lull compared with `>`; a bad entry kept; a bad def's entries kept; `one_night()` with another wave length or lull.
- **The checksum:** `held` left out (two checksums must differ); `gap_left` left out (caught by the test that reads `checksum_values()`, not by two checksums).
- **The row and the cue:** the wind's bus, clips and cue; the row missing.
- **The wind's import:** `edit/loop_mode` back to 0.
- **`AmbienceAudio`:** started in `setup()` or `_ready()`, not on `NIGHT_STARTED`; on a placed player; on another bus; at 0 dB, not the table's gain; started over on a later tick; `keep_silent()` ignored; not freed with the night.
- **The tool:** the wind measured on the placed player; its level added with the wrong sign; the floor at 22.9; the floor judged against the loudest cry, or against the loop's loudness and not the loudest window; the loudest window not sliding across the seam; the capture left at 8 s (the run must stop, not measure a short window); the wind measured after the cries; the cries' target moved by the wind.
- **The bot:** each line of the gate check handed a wrong value by hand; the per-tick call taken out of `_each_tick()`; the due list read from `WaveRules`.
- **The setups:** each entry's kind, place, wave and second; each count; each start; a name taken out of `NO_BED` and one put in; `prepare_night()` not calling `keep_silent()`.

### Manual checks for Sonlm (each with its show-me setup)

Each is asked afterwards as one plain question about what was heard, with options to pick from.

- **M1** (Main Run Args `-- --show=four_warnings`, on headphones): every 50 s five warnings begin within about 6 s: a whisper ahead to the left, a shriek behind and above, a sob far ahead, the tune behind to the right, a whisper ahead to the right. Can each beginning be heard as its own? Does the last whisper come in after the others, not on top of them?
  - **What else sounds among them (code review, 2026-12-11).** Each warning plays whole, as in a night, so two sounds that are not beginnings fall among the five: the first whisper's rope at 4.8 s, 0.2 s before the tune begins, and the shriek's second call at 5.7 s, between the tune and the last whisper (traced: starts at 0.500, 2.000, 3.500, 5.000 and 6.517 s). Sonlm chose to keep the round as a night sounds and to have M1 say so (declined: a round of first cries only; both as two setups). `game/WATCH.md` tells the listener. If the answer is unclear, a round of first cries only is the next thing to hear.
- **M2** (`-- --show=ambience`, on headphones): wind alone for 10 s, then every 15 s one whisper from far behind. Is the whisper clearly heard over the wind? Does the wind read as wind?
- **M3:** M1 and M2 once on the laptop's speakers. This joins the one sitting of DW-75.
- The agent may render the setups and measure their sound tracks (T15). What is heard is NOT verified until Sonlm says so. Record Sonlm's words as given.

### Wording owed (goes into DW-62 in T13; no planning document is edited by this story)

- GDD, Game Mechanics 1: the limit is counted in places, and a Diver's two shrieks overlap for 0.6 s in its one place; a place freed by a warning's end can be taken on the next tick; the wind's 23 LU are held at its loudest 3 s, so it sits 26 LU under a near cry over its loop. Since the code review (2026-12-11, in DW-62): "the quietest cry" counts the tune; and the 1.5 s gap spaces beginnings only, so a running warning's rope or second cry can fall beside another's beginning.
- Architecture, Data: `NightDef` holds `wave_s`, `lull_from_s` and a timetable of `TimetableEntry`; the one night's entries arrive in story 5.2. Event System: `WARNING_HELD` and its fields. The dead: every warning starts through `WaveRules.tick()`, a `StartState`'s too; `WaveState`; the fault `voice.no_slot` is gone.
- Architecture, Novel Pattern 2: the wind's row and its cue (`fog_drifts`, `PHYSICAL`). Audio: `AmbienceAudio` plays on a plain player; `SoundSetup.configure_unplaced_player()`; the loudness tool measures an unplaced sound on a plain player, and a looped clip over one loop and at its loudest 3 s.
- `epics.md`, story 2.5: the order and places of `four_warnings`; the seven older listening setups play no wind until their speaker listens are in.

### Project Structure Notes

- New in `game/watch/sim/`: `timetable_entry.gd` (`TimetableEntry`), `wave_rules.gd` (`WaveRules`), `wave_state.gd` (`WaveState`), `wave_constants.gd` (`WaveConstants`). The architecture names `wave_rules.gd`; the other three follow its `*_state.gd` and `*_constants.gd` pattern and `warning_start.gd`'s. Each extends `RefCounted` and names nothing outside `watch/sim/`, `watch/content/` and `WatchFaults`: CI's purity check reads them.
- New in `game/watch/sound/`: `ambience_audio.gd` (`AmbienceAudio`), as the architecture names it.
- New elsewhere: `game/audio/watch/ambience/loudness.json`; `game/tests/watch/test_waves.gd`, `test_ambience_audio.gd`.
- Five new `class_name`s: run `godot --headless --path game --import` before the tests. Commit the `.uid` files. (Six as built: `GateCheck`, the test help in `tests/watch/gate_check.gd`, is the sixth; code review, 2026-12-11.)
- `watch/core/` is a closed list: nothing is added there.

### Project Context Rules (the ones this story touches)

- Fully typed GDScript; `:=` only for `const X := preload(...)`. `##` on every script and every non-obvious member, saying why.
- `watch/sim/` is node-free. Time is whole ticks: constants are seconds with `_S`, turned into ticks once in `NightTicks`. A timed rule counts down; nothing compares against the clock except the wave timetable.
- Store base facts only, and put every stored fact into the checksum.
- Every rule has its numbered step (AD-34). The gate is step 5; nothing ticks outside the list.
- A night's content is a `NightDef` built in code, never constants and never a `.tres`.
- Every number that is a rule of play or of sound is a named constant with a `##` line citing its source and a unit suffix (`_S`, `_DB`, `_LU`).
- A sound that is not a row of `SoundCues` cannot be played, and every row names its cue. The audio nodes decide nothing but which clip plays.
- Never balance with a bus volume. A bus value has one owner (AD-51).
- A fault is `faults.report(&"system.what", detail)`; no `assert`, no crash, no `print` in runtime code outside `watch/debug/`.
- `watch/debug/` is one-way: `Main` reaches it by `call`, never by name.
- After changing an asset's `.import`: `godot --headless --path game --import`. After changing a clip, an effect or a sound setting: the loudness tool with `-- --write`, then `-- --verify`.
- Tests: spec values written out; a situation only through a `StartState` or the test's own `NightDef`; a test that installs the game's layout puts the default back in `_after_all()`.
- Undo each rule, guards too; a catch is a failed check, never a file that did not load; a guard whose state cannot happen is deleted.
- Headless cannot check sound: M1 to M3 are Sonlm's, each with its show-me setup, and are never reported as verified.
- Run CI and any commit touching `game/` in the background, one at a time (about 12 min). To run only some tests, use a scratch copy of the runner that takes `TESTS` and `ONLY` from the environment. Never two engines on the real tree. A run that ends with `handle_crash` in its log is DW-71: run it again.
- A render of the game ends with `-- --frames=<n>`, never `--quit-after`.
- Commit on `ear-test-prototype` and push it after the commit (never `main`, never `--no-verify`, never a force push). The repository is public.

### Previous story intelligence (stories 2.2 to 2.4 and their code reviews)

- **Records say only what was measured.** Ticks, levels, differences, counts. Never "clearly heard" or "reads as wind": those are Sonlm's.
- **A document must not state as fact what a listen is still to judge.** Write what is built and measured, and name the check that will judge it.
- **A check that cannot fail is the usual finding.** In story 2.4's review: a comparison of two literals, a count raised beside the check and not inside it, an expected value read from the sim's own state, a test whose name said more than it checked. Write expected ticks and names out, and count what a check compared inside the check.
- **The order "failing test first" was kept for one file in story 2.4, and the task was ticked anyway.** Say on T1's own line what was and was not kept.
- **Print engine facts before relying on them.** The trial did for the loop, the plain player's level and the capture. An engine property is a 32-bit float: compare what is read back with a tolerance.
- **A headless run does not show the script analyser's warnings.** To check a line for one, raise that warning to an error in a scratch copy's `project.godot` and see whether the file loads.
- **In the test runner** the engine's blend fraction is 1.0, no sound time passes, and a lambda captures a local number by value (what a lambda records goes into an array or a member).
- **The undo pass's judge** takes only the runner's own line (`FAIL  runner: <file>: does not load`) as "did not load"; words like "Parse Error" inside a check's name are not that.
- **After the final CI nothing under `game/` is touched** until the commit has landed; a correction found meanwhile is a follow-up commit.

### Git intelligence

The last commits are story 2.4's code review and story 2.1's close-out (`acdf750` the review's fixes, `cb874ef` their CI result, `31b0c8b` the compare page taken out, `913135b` records). Patterns to follow: `watch/sim/dead_rules.gd` and `warning_start.gd` (a rule script and its plain-data entry with factories); `watch/sound/sfx_audio.gd` (a consumer that carries out one event kind: `AmbienceAudio` is the same shape with one player and no mix); `tools/measure_watch_loudness.gd` (`route_for()`, `measuring_order()`, `tables_for()`: each new step is a pure static with its test); `watch/debug/show/show_setups.gd` (`warning_tune`, named tick constants); `tests/watch/test_bot_nights.gd` (`_score_problems()`: a per-tick check that takes plain values, with its can-fail tests). No library was added to the project.

### Latest technical notes (Godot 4.7.2, pinned; no upgrade in this story)

Nothing was looked up on the web: the engine is pinned, and each fact below was printed from it in the trial.

- A `.wav`'s loop is its import setting `edit/loop_mode` (0: as the file says, 2: forward). With 2 the stream reads `loop_mode == AudioStreamWAV.LOOP_FORWARD` (1), `loop_begin` 0 and `loop_end` 881999 for this clip.
- A mono stream on a plain `AudioStreamPlayer` comes out 3.0 dB louder than on an `AudioStreamPlayer3D` straight ahead. The two are never interchangeable for a measured sound.
- A plain player's defaults: `volume_db` 0, `mix_target` 0 (stereo), `max_polyphony` 1.
- `AudioEffectCapture.buffer_length` can be 26 s; set it before the effect is added to the bus.
- A looped stream never ends by itself: the tool must stop it, and a run that quits while it sounds must leave through `Main.leave()` (the game) or wait `EngineGlobals.QUIET_BEFORE_QUIT_S` after its last `stop()` (a tool).

### Decisions taken with Sonlm

Asked at the end of `gds-create-story`, 2026-12-10, each with what it is for. Sonlm chose the recommended option in all three:

- **D11, where the wind's 23 LU are held:** at its loudest 3 s, so the wind sits 26 LU under a near cry over its loop and the check fails if a swell comes closer than 23. Declined: on average over the loop (24 LU under, about 2 dB louder, with its swells rising to about 22 under for a few seconds).
- **D13, the wind under the seven older listening setups:** not until the speaker sitting of DW-75, so those listens compare like with like with the headphone ones; after the sitting the seven get the wind. Sonlm was told this is an exception to "the wind plays in every night" for that time. Declined: the wind under all of them now.
- **D8, the wind's visual cue:** the fog drifting, seen where light falls, drawn later with the fog (epic 7). Declined: no cue, with an exception written into the rule that every sound has one.

If one of these is ever turned round, this is what moves:

- **D11:** `SOUND_LEVEL_LU[&"wind"]` (−24.0), which window `--verify`'s floor line reads (the loop's loudness), the two test lines on the floor and on the wind's table, the wind's table itself (a new `--write`), and the undo list's floor lines.
- **D13:** `ShowSetups.NO_BED` and its tests; CI's leave step (two sounding players or more); the saved traces of the seven setups, whose `GAME_LEFT` line then counts the wind.
- **D8:** the row's last two columns, `NightTypes.Cue.PHYSICAL`, and `test_sound_cues.gd`.

Not asked, and open to being overruled: every other decision. The ones with the widest reach are D1 (a `StartState`'s warnings wait like any other, which moves about thirty test situations and both bot paths) and D6 (the limit is counted in slots, so five clips can sound for 0.6 s). The ones Sonlm would notice by ear are D14 (which warnings `four_warnings` plays, from where, and that its fifth starts 6 s after its first) and D9 (the wind starts with the night's first tick and has no fade in).

### References

- `_bmad-output/planning-artifacts/gdds/gdd-3d_game-2026-11-19/epics.md`: Epic 2 (goal, in and out); "what the stories must cover" (FR21 to FR23, FR26, FR111; A3, A6; the wind is what the ambience rule is measured against; "when several warnings wait, the first due starts first; the 1.5 s gap counts from the last warning that started"; a warning waiting when the lull begins); "Epic 2: story detail" (story 2.5; R1, R2, R10; stories 2.4 and 2.6 for the boundaries; "Sound is checked twice").
- `_bmad-output/planning-artifacts/gdds/gdd-3d_game-2026-11-19/gdd.md`: Game Mechanics 1 (during the night; every sound has a visual cue); Enemy Wave Design (the six waves, the timetable, the lull). `decision-log.md`: GD-23, GD-57, GD-65.
- `_bmad-output/game-architecture.md`: AD-5, AD-7, AD-9, AD-17, AD-33, AD-34, AD-35, AD-45 and Novel Pattern 2 (the cue classes); Audio Architecture; Event System; State Patterns ("nothing compares against the clock except the wave timetable"); System Location Mapping (`wave_rules.gd`, `ambience_audio.gd`); AD-46; "Built when"; Debug Tools (AD-56, AD-63).
- `_bmad-output/project-context.md`: The night is a simulation; Rules, time and randomness inside the sim (the dead and the cry slots); Sound; Testing Rules; "Sound is the game".
- `_bmad-output/implementation-artifacts/2-4-the-four-warnings.md`: D2 (a warning's score is counted from its own countdown), D6, D10 to D12; "Review Findings"; the Debug Log's renders.
- `_bmad-output/implementation-artifacts/2-2-cry-rules-for-a-walking-listener.md`: D9, D10 (the slots; the tick a slot comes free).
- `_bmad-output/implementation-artifacts/deferred-work.md`: DW-62, DW-67, DW-68, DW-69, DW-71, DW-74, DW-75.

## Dev Agent Record

### Agent Model Used

Claude Fable 5.2 (claude-fable-5-2), gds-dev-story.

### Debug Log References

- Agent start: 2026-12-10 13:20 +0700 (gds-dev-story). Baseline commit `4dfd0e0`.
- T0 baseline (`tools/ci.sh` on the untouched tree, no other engine on it): all checks passed. Tests 4061 passed, 0 failed, 99 expected; 2 `--start` values; 19 show-me setups; loudness spread 0.11 LU; 12 min 1 s. As the story expected.
- T0, the seven older listening setups' traces, saved before any code change from a copy of the untouched `game/` (headless, `--fixed-fps 60 -- --frames=<n> --show=<name> --trace --seed=1`; frames 900, 2800, 5300, 1300, 1500, 5500, 2500). Two of them run a second time gave the same files, the `GAME_LEFT` line included.
- **T1 red, and where T1's order was kept.** `test_waves.gd` and its helper `tests/watch/gate_check.gd` were written first, in a scratch copy of `game/`, with every expected tick worked out by hand from D3, and run against the unchanged code: the file did not load (it names `NightEvent.Kind.WARNING_HELD`, `TimetableEntry`, `WaveRules`, `WaveConstants`, `sim.waves`). With the sim code of T2 to T5 in, its first run was 157 passed, 2 failed: the two checks that walk the show-me setups and expect 20 nights with `four_warnings` among them, red until T12. No expected value was changed to make it pass; three slips in the test were corrected before that first run, by arithmetic (a count of 90 ticks written as 91; the checker treated two starts on one tick as one; one can-fail case handed two wrong values at once).
- The order was not kept for the other test files: the changed sim tests (`test_voices`, `test_dead`, `test_night_sim`, `test_trace`) were re-timed after the gate was in, each expected tick worked out before the run.
- **Which tests the gate moves, found by a run and not by reading:** in a throwaway copy whose hold branch also pushed a warning, every test file but the bot's was run. A warning waited in six files: `test_voices`, `test_dead`, `test_night_sim` (only inside the bot nights it runs), `test_trace`, `test_cry_audio`, `test_sfx_audio`. In `test_show_setups` and `test_main_flow` nothing waited.
- The sim part before T6 (`test_waves`, `test_dead`, `test_voices`, `test_night_sim`, `test_trace`): 643 passed, 2 failed (the two that wait for T12).
- `test_waves.gd`'s crowded timetables (80 nights of 12 warnings, each to its last end) take 1 min 39 s alone on this server.
- T6, the wind's import, printed from the engine after `edit/loop_mode=2` and a new import: `loop_mode` 1 (`LOOP_FORWARD`), `loop_begin` 0, `loop_end` 881999, 20.0000 s, mono, 44,100 Hz, 16-bit. A fresh plain `AudioStreamPlayer`: `volume_db` 0, `mix_target` 0, `max_polyphony` 1.
- T8, the loudness tool, run for real in the scratch copy (headless, the Dummy driver, the game's own buses):
  - Before the tool was changed (the row and the loop already in): it played the wind on the placed player into its 8 s capture and stopped with "only 523776 of 926100 frames were recorded ... was not measured", exit 1, after 1 min 29 s. So a capture too short stops the run; it does not measure a short window.
  - `--only=wind`: -16.14 LUFS over its loop on the plain player; its loudest 3 s -14.36 LUFS (+1.78 LU). In the full run: the same two numbers. They agree to under 0.01 LU.
  - `--write` (16 clips, 2 min 46 s): `cries/loudness.json`, `tune/loudness.json` and `bridge/loudness.json` came out byte for byte (`cmp` against the committed files). New: `ambience/loudness.json`, the wind's gain -29.2 dB (target -19.4 LUFS; the story expected "near -29.3").
  - `--verify` (2 min 45 s, exit 0): the cries 0.11 LU apart, as before; with the three other sounds 0.12 LU apart; "Ambience: the loudest 3 s of placeholder_wind_1.wav are 24.12 LU under the quietest cry (at least 23.0): OK". At its gain the wind reads -45.34 LUFS over its loop and -43.56 LUFS at its loudest 3 s.
- **Two hand-worked values in the new tests were wrong and were corrected by working them out again, not by copying the run:** (1) "the loudest window is 2.04 LU over the loop" took loudness for a plain mean of power over time; it is the mean over 400 ms blocks a tenth of a second apart, which weights a loop's ends less: 57 blocks, (30 + 27/4)/57 of the power, 1.91 LU (the run gave 1.906), and 1.17 for the seam case by the same count. (2) the crowd path's "four sound at once for 330 ticks" left out the 209 ticks from 391 to 599 where the fifth sounds with the Diver, the nest and the returner: 90 + 209 + 240 = 539.
- T10, the audio tests the gate moves (`test_cry_audio`, `test_sfx_audio`): every case that started two or three warnings on one tick now gives each a due tick 90 after the one before and feeds 91 (or 181) ticks; the expected values at each cry's start did not move, because the listener does not move in between. The fed night of `test_cry_audio` (the bot's six warnings) kept its counts of looks per warning (360, 738, 4344, 360, 4344, 738). First runs after the re-timing: `test_cry_audio` 286 passed, 0 failed; `test_sfx_audio` 83 passed, 0 failed.
- T11, the bot. `NightBot.warnings` now runs 720 ticks (`WARNINGS_TICKS`), not 600: under the gate its Diver starts on 210 and ends on 690. The story did not name this; without it the path would end with a warning still running. `NightBot.crowd` first run: 158 passed, 2 failed, both the hand-counted "330 ticks" above.
- T12: `test_show_setups` 275 passed on its first run with the two setups in; `test_waves` then 159 of 159.
- **The work was done in a scratch copy of `game/`** (the baseline CI held the real tree at first) and copied over once all of it was green there: `rsync -rc` of sources and `.uid` files, never `.godot/`; then one import on the real tree. `git status` showed the intended files and no other.
- **The test runner now waits 0.3 s before it quits** (`tests/run_tests.gd`). With the bed on a plain player, a test starts a sound for real (a plain player hands its stream to the audio thread at once; a placed one only in a frame, and no frame passes in the runner). `test_ambience_audio` run alone, and `test_sfx_audio` once, ended with the engine's "ObjectDB instances were leaked at exit" line after the totals. With the wait (the rule every tool that plays sound follows, DW-63): 0 of 6 runs of `test_ambience_audio` alone showed it.
- **T14, the undo pass.** Single changes, each made alone in a copy of `game/` with its own `XDG_DATA_HOME`, six copies at a time, from a script, each run against the test files of its group; judged by the runner's own lines only. Round 1: 213 changes in 21 min 16 s (205 caught, 6 survived, 1 did not load, 1 did not apply). After the fixes below, round 2 ran again every change whose tests include `test_waves` (91 in 4 min 42 s: `wave_rules.gd` and `test_waves.gd` had changed), nine were run again in round 3 after one more check was added, and one that changes `wave_rules.gd` but runs only the bot's test was run again on its own.
  - **Undone 216 as the code now stands (220 changes were written; four broke lines that were then rewritten or deleted): 215 caught, each by a failed check in a file that loaded; 1 cannot be caught; and one check was deleted as redundant.**
  - The one that cannot be caught: `SoundSetup.configure_unplaced_player(_bed)` taken out of `AmbienceAudio.setup()`. The call writes the engine's own defaults (stereo mix target, one stream at a time: printed in T6), so no state a test can read changes. It stays because D12 names it as the one setup the game and the tool share; what is tested is the function itself (from non-default values) and that the bed's player has those values. The same holds for the tool's own call.
  - Deleted as redundant: `numbers_problem()`'s "a wave under a tick long". A lull that starts a tick in or later and not after the wave ends already means a wave of a tick or more, so breaking the line changed nothing. A wave of 0 s is now reported as a lull that starts after the wave ends.
  - Four survivors were missing checks, now written: a wave length, a lull or a second that is not a finite number was caught only because rounding one to ticks happens to give a negative number on this CPU (now each is named "not a finite number" before anything is rounded, and the tests read that); a wave under 1 and a second under 0 were masked by the due tick coming out negative (the tests now read which problem is named); a lull from exactly one tick in had no test.
  - Not a change of the list but run for real, because only a run reaches the tool's `_run()`: (1) the capture left at 8 s (the unmodified tool with the wind's row in: the run stopped, see T8); (2) the floor judged at the loudest 3 s and not over the loop: in a scratch copy the wind's level was set to -24.0 and its gain to -27.2 dB, so that over its loop it is 23.9 LU under the quietest cry and at its loudest 3 s 22.12. `--verify` printed the two spread lines as OK, then "Ambience: the loudest 3 s of placeholder_wind_1.wav are 22.12 LU under the quietest cry (at least 23.0): FAIL", and exited 1.
  - The story's undo list was checked item by item against the change ids. "The due list read from `WaveRules`" has no change of its own (the check never calls it); instead `WaveRules.due_tick()` was broken (wave n on n x the wave) with only the bot's crowd test run, and the bot's own arithmetic caught it.
  - **The seven setups of D13 are untouched:** on the final tree all seven traces are the same files as those saved before any change (12, 22, 36, 14, 14, 24 and 22 lines). In a rehearsal on the scratch copy one of them, `warning_tune`, differed in its last line alone (`GAME_LEFT sounding=4`, where the saved one has 5); run three more times that copy gave 4, 5 and 5, and the untouched copy 5 three times. That line counts the players whose clips have not ended on the wall clock in a run drawn faster than the clock (here a 1.7 s rope), so it is not a fact of the night; the event lines were the same in every run.
- **The runner's wait, measured:** `test_ambience_audio` run alone ten times each way: the engine's leak line at exit in 8 of 10 runs without the wait, 0 of 10 with it.
- **T11, the bot file's run time** (both under load: the whole suite, a render and the undo pass ran beside them): 7 min 13 s before (333 checks; 6 min 56 s of CPU) and 13 min 55 s after (379 checks; 12 min 19 s of CPU).
- **T15, measured on renders** (virtual display, Forward+ on llvmpipe, 60 frames a second, `--seed=1`; the sound tracks are 32-bit, 48 kHz, stereo). Nothing here was heard.
  - `four_warnings`, one round (3060 frames): `WARNING_STARTED` at 0.500, 2.000, 3.500, 5.000 and 6.517 s (ticks 30, 120, 210, 300, 391); `WARNING_HELD` at 1.000 (diver s5), 1.500 (nest far pier), 2.000 (returner s5 R) and 3.000 s (grappler s2 R); `WARNING_ENDED` at 6.5, 10.0, 11.0, 12.517 and 43.5 s; the next round's first start at 50.5 s. As D14 has them. The leave line read `sounding=2`.
  - `ambience`, 40 s (2400 frames), rendered as it is and from a copy whose `AmbienceAudio` starts nothing. The track with no bed is digital silence for its first 10 s. The wind alone over seconds 0.5 to 9.5: -48.27 dBFS (RMS) in each channel. The two tracks' difference (the wind alone) has its two channels the same to 2e-6, and its level per 5 s is -48.63, -47.43, -45.94, -47.24, then -48.60, -47.43, -45.94, -47.24: the loop goes on past its 20 s at the same levels.
  - The first whisper (due at 10.0 s; it begins 10.042 s into the track; the wind's second 10) over its 4.3 s: -39.09 dBFS left, -40.93 right; the wind meanwhile -45.94. The second (due at 25.0 s; the wind's second 5; another clip): -38.95 left, -39.65 right; the wind -47.95. RMS, which counts the pauses in a whisper; not LUFS, and nothing about what is heard.
  - `--start=night` to its leave (`-- --frames=120 --seed=1`, headless), ten times on the final tree: 10 of 10 with exit 0 and no leak, error or warning line. With `--trace` its leave line reads `sounding=1`: the wind.
  - Before the final CI, by hand on the final tree: no banned word in the four new sim files and each extends `RefCounted`; 120-frame runs of `--show=four_warnings`, `--show=ambience` and `--start=night` with no bad line; CI's leave step on `cry_turn` still reads `sounding=1`; `--show=list` prints 21.
- **The script analyser's warnings** (a headless run does not show them): in two scratch copies with thirty of the editor's script warnings raised to errors, the 24 changed or new runtime scripts were loaded. The five new scripts load clean. Three older scripts do not, on the tree before this story and after it alike (`night_event.gd`, `night_bot.gd`, `measure_watch_loudness.gd`: names shadowing built-ins, integer divisions, a ternary); this story adds one more integer division of the bot's own kind (`CROWD_TICKS / 2`, beside `CRIES_TICKS / 2`) and nothing else.
- **The final `tools/ci.sh`** (the tree as committed but for one sentence of `game/WATCH.md`, which gives this run's time; the pre-commit hook ran CI again on the committed tree): all checks passed. Tests 4462 passed, 0 failed, 101 expected; 2 `--start` values; 21 show-me setups; loudness spread 0.11 LU; 18 min 44 s (12 min 1 s at T0), on a machine that ran nothing else.

### Completion Notes List

- Ultimate context engine analysis completed - comprehensive developer guide created (gds-create-story, 2026-12-10).
- **What was built.** Every warning now starts through one gate (`WaveRules.tick()`, step 5): 1.5 s at least after the last warning that started, and only with a cry slot free; a warning that cannot start waits whole and emits `WARNING_HELD` once. A `NightDef` has a timetable by wave and second, with its wave length and lull; a bad entry (one in a lull among them) is `wave.bad_timetable`. The wind is a row of the sound table and plays under every night from its first tick on a plain player (`AmbienceAudio`), looped by its import setting, at a gain the loudness tool measures on a plain player; `--verify` fails when the wind's loudest 3 s are less than 23 LU under the quietest cry (measured: 24.12). The bot has a crowded path, and every bot tick is checked against the gate. Two show-me setups: `four_warnings`, `ambience`.
- **AC 1 to 4, 7** are held by `test_waves.gd` (173 checks), the re-timed `test_voices`, `test_dead`, `test_trace`, `test_night_sim`, and `test_bot_nights` (the per-tick gate check on all nine paths, 20 seeds, both defs). **AC 5** by `test_ambience_audio.gd` and `test_show_setups.gd` (which nights play the wind), and by the render (the loop goes on past 20 s). **AC 6** by `--verify` in CI (24.12 LU against 23.0) and the pure parts' tests (22.9 fails, 23.0 passes); no music: the bus list has no bus for it, held by `test_sound_setup.gd`. **AC 8** is Sonlm's (below).
- **Departures from the story as written, each Sonlm's to overrule:**
  - D9 names `AmbienceAudio.setup(sounds, faults)`. Built as `setup(sounds)`: the node has nothing to report (its sound is a constant tied to its row by a test, and a wind with no clip is a setup problem at start), and a fault list it never used would be an unused parameter. Noted in DW-62.
  - `NightBot.warnings` runs 720 ticks, not 600: under the gate its last warning ends on tick 690.
  - `tests/run_tests.gd` waits 0.3 s before it quits (not named by the story): with the bed on a plain player a test really starts a sound, and the engine logged a leak at exit in 8 of 10 runs of one file without the wait.
  - `numbers_problem()` has no "wave under a tick" line: it was redundant (see the undo pass). `WaveRules` has two pure helpers the story does not name: `numbers_problem(def)` and `warning_of(entry, def)`.
  - T14's "seven traces must be the same files": they are on the final tree; one rehearsal run differed in the `GAME_LEFT` count alone, which varies between runs of one tree (Debug Log).
  - D11 expected a gain "near -29.3 dB"; the tool wrote -29.2 (the mean of the 13 cry readings it printed is -19.37, which it writes as -19.4).
- **What it costs:** CI is longer (see the final CI's time above against 12 min 1 s before). The bot's crowd path is 8940 ticks and runs, like every path, on 20 seeds and both defs, though no seed changes it; the crowded timetables of `test_waves` add about 1 min 40 s; the wind adds about 35 s to the loudness step.
- **Manual checks.** None of the three can be judged from the screen: they are sound.
  - M1: NOT verified, needs Sonlm (sound: whether each of the five beginnings in `four_warnings` is heard as its own, and the fifth after the others; headphones). Measured only: the starts and holds of one rendered round are on D14's ticks.
  - M2: NOT verified, needs Sonlm (sound: whether the far whisper in `ambience` is clearly heard over the wind, and whether the wind sounds like wind; headphones). Measured only: the levels above, in RMS.
  - M3: NOT verified, needs Sonlm (sound: M1 and M2 once on the laptop's speakers; joins the one sitting of DW-75).
- Agent time: 2026-12-10 13:20 to 15:12 +0700 (1 h 52 min), measured by the agent. The commit's own CI run comes after that.
- **Code review, 2026-12-10 and 2026-12-11 (gds-code-review; six reviewers, three roles on two models).** Both auditors found every decision met and no listen claimed. Sonlm decided, each the recommended option: M1 keeps its round of whole warnings and its text now names the rope at 4.8 s and the second shriek at 5.7 s; the bot's crowd path runs on one seed per def; the tune counts among the cries for the wind's floor, and the window's finer steps wait for the real wind (DW-69); every patch applied. The 12 patches: a wind with no measured gain plays nothing (it played at 0 dB, about 29 dB too loud); the per-tick gate check has a `late:` line; `VoiceRules.take()`'s full-table branch has its test; the test runner waits before its last look at the log and CI reads what follows the totals line; the loudness tool stops on a loop that is not forward over the whole clip; the wind's table says how it was measured; seven test checks now check what they say; `ambience()` asks the def for its last section; `DeadRules.event_at()` takes the geometry; five texts. 3 deferred (DW-76 and DW-77 new; lines in DW-69); 19 dismissed, each with its reason under "Review Findings". **Nothing that plays is changed** (the same tables byte for byte, the same `--verify` lines), so M1 to M3 are owed as before and no other listen is touched. Status stays review. The fixes' commit (`91fb772`) ran `tools/ci.sh` through the pre-commit hook: all checks passed; tests 4490 passed, 0 failed, 101 expected; 2 `--start` values; 21 show-me setups; loudness spread 0.11 LU; 15 min 9 s for the commit, hook and all (18 min 44 s before the review: the crowd path's one seed).
- **Sonlm's listens, 2026-12-22 (on headphones only; a clone of `ear-test-prototype` made on the laptop on 2026-12-21 or 22 (at `26d02c2` or later, so with the code review's fixes), Windows, the Direct3D 12 line added to `project.godot` by hand that day (the commit after it puts it on the branch)).** Each check was asked as plain questions with options the agent wrote; the option picked is quoted with what the option said. The ally's tones and words were in both setups (since story 2.6) and the questions said so.
  - M1 (`-- --show=four_warnings`). How many of the five could be heard to begin as separate sounds: "All five" ("You could tell each of the five beginnings apart"). How the last whisper, ahead to the right, came in: "After the others" ("It began on its own, after the other four had begun"). The question named the rope and the second shriek as sounds that are not beginnings. A round of first cries only was not needed.
  - M2 (`-- --show=ambience`). How well the far whisper was heard over the wind: "Faint but there" ("You heard it each time, but it was quiet"). What the steady background sounded like: "Like wind" ("It sounded like wind blowing").
  - "Faint but there" is not the "clearly heard" M2 asks for, so the wind's level was put to Sonlm with DW-77's finding (the whisper in this setup is the quietest a cry can be, 25 m away and straight behind). Decided (Sonlm, 2026-12-22, the recommended option): **the wind stays as it is**; DW-77 is closed as heard. Declined: the wind about 3 dB quieter; no change with DW-77 left open for story 5.9. The real wind of story 5.9 gets the same listen.
  - M3 (the laptop's speakers) is still owed, in the one sitting of DW-75. No code changed. Status stays review.

### File List

New:

- `game/watch/sim/wave_constants.gd`, `wave_rules.gd`, `wave_state.gd`, `timetable_entry.gd` (each with its `.uid`)
- `game/watch/sound/ambience_audio.gd` (with its `.uid`)
- `game/audio/watch/ambience/loudness.json`
- `game/tests/watch/test_waves.gd`, `test_ambience_audio.gd`, `gate_check.gd` (each with its `.uid`)

Changed:

- `game/watch/sim/night_sim.gd`, `dead_rules.gd`, `night_def.gd`, `night_defs.gd`, `night_event.gd`, `night_ticks.gd`, `night_types.gd`, `start_state.gd`, `voice_rules.gd`, `warning_start.gd`
- `game/watch/content/sound_cues.gd`
- `game/watch/sound/sound_constants.gd`, `sound_setup.gd`
- `game/watch/night/night.gd`
- `game/watch/debug/debug_tools.gd`, `trace.gd`, `bot/night_bot.gd`, `show/show_setups.gd`
- `game/tools/measure_watch_loudness.gd`
- `game/audio/watch/ambience/placeholder_wind_1.wav.import`
- `game/tests/run_tests.gd`
- `game/tests/watch/fake_sounds.gd`, `test_bot_nights.gd`, `test_cry_audio.gd`, `test_dead.gd`, `test_main_flow.gd`, `test_measure_watch_loudness.gd`, `test_night_sim.gd`, `test_sfx_audio.gd`, `test_show_setups.gd`, `test_sound_cues.gd`, `test_sound_setup.gd`, `test_trace.gd`, `test_voices.gd`, `test_watch_sound_library.gd`
- `game/WATCH.md`
- `tools/ci.sh` (comments only)
- `_bmad-output/project-context.md`
- `_bmad-output/implementation-artifacts/deferred-work.md` (DW-62, DW-68, DW-69, DW-74, DW-75)
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `_bmad-output/implementation-artifacts/2-5-cry-limit-spacing-and-ambience.md`

Changed by the code review (2026-12-11):

- `game/watch/sound/ambience_audio.gd`, `game/watch/sim/dead_rules.gd`, `wave_rules.gd`, `game/watch/debug/show/show_setups.gd`
- `game/tools/measure_watch_loudness.gd`, `game/audio/watch/ambience/loudness.json` (its `about` text)
- `game/tests/run_tests.gd`, `game/tests/watch/gate_check.gd`, `test_ambience_audio.gd`, `test_bot_nights.gd`, `test_measure_watch_loudness.gd`, `test_show_setups.gd`, `test_sound_setup.gd`, `test_voices.gd`, `test_waves.gd`
- `game/WATCH.md`, `tools/ci.sh`, `_bmad-output/project-context.md`, `_bmad-output/implementation-artifacts/deferred-work.md` (DW-68, DW-69, DW-75, DW-76, DW-77), this file

## Change Log

- 2026-12-10: story created (gds-create-story), with trials in a scratch copy of `game/` at `913135b`: the gate worked by hand in a model for the made-up wave, the GDD's six waves, the seven older listening setups and the tests' own cases; the wind's loop, its loudness on a plain and on a placed player, its swell, and twenty leaves with it sounding; the two setups' numbers printed from `SpanGeometry` and `CryMix`.
- 2026-12-11: code review (gds-code-review; six reviewers, the three roles on Claude Opus 5.5 and on Claude Fable 5.2). Three decisions (M1 keeps its round and names what else sounds; the crowd path on one seed per def; the tune counted for the floor, finer steps with story 5.9), 12 patches, 3 deferred (DW-76 and DW-77 opened; DW-69 gained two lines), 19 dismissed. Undone 25, caught 25, and two real runs of the loudness tool. Nothing that plays changed. Status stays review: M1 to M3 are owed. CI on the commit: 4490 tests, 15 min 9 s.
- 2026-12-10: implemented (gds-dev-story). The gate of the warnings (`WaveRules`, `WaveState`, `WARNING_HELD`; `voice.no_slot` gone), the timetable on the `NightDef`, the wind's row, loop and level, `AmbienceAudio`, the loudness tool's plain player, looped recording and floor line, the bot's crowd path and its per-tick gate check, the setups `four_warnings` and `ambience`, `ShowSetups.NO_BED`. Tests that started warnings together were re-timed. Status: review. M1 to M3 are Sonlm's listens.
- 2026-12-22: Sonlm's listens on headphones recorded (Completion Notes): M1 "All five", the last whisper "After the others"; M2 the far whisper "Faint but there", the wind "Like wind". Sonlm decided the wind stays as it is; DW-77 closed. No code changed. Status stays review: M3's laptop-speaker listen is owed (DW-75).
