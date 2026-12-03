<!-- Story 2.3 of epic 2 (The ear). Written by gds-create-story on 2026-12-03 from epics.md draft 0.9. -->
<!-- Validation is optional. Run validate-create-story for a quality check before dev-story. -->

# Story 2.3: Cries come from the rails, the piers and overhead, and get quieter with distance

Status: ready-for-dev

## Story

As the warden,
I want a cry to sound from where its threat will arrive, and quieter the farther along the span it is,
so that I can hear how far away it is, as well as which side.

Delivers: GDD Game Mechanics 1 (distance; a warning sounds from where the threat will arrive). FR17, FR19 (the place). GD-40, GD-56. Architecture AD-6, AD-42.

## Acceptance Criteria

Copied from `epics.md` ("Epic 2: story detail", story 2.3), numbered for the tasks. The Decisions below say how each is read where the text leaves room.

1. **The cry's place.** Given `SpanGeometry`, when it is asked for a cry's place, then:
   - below is under the given rail of the given section; above is over the given section's centre, above the deck; inside is in the far or the town pier, at the span's end;
   - a test places one of each on a 6-section and a 4-section `NightDef` with no literal 6 or 30.
   - **Already met by story 2.2** (`SpanGeometry.cry_place()`, `cry_along()`; `test_span_geometry.gd`). This story changes none of it and checks that it still holds (T1).
2. **The distance gain.** Given `CryMix` and the distance along the span between the warden's feet and the cry's place, when that distance is 0, 5, 12.5, 25 and 30 m, then:
   - the distance gain is 0, −3, −7.5, −15 and −15 dB (GDD: 0.6 dB per metre, up to 15 dB);
   - it changes smoothly: at 4.99 and 5.01 m the two differ by less than 0.02 dB (a stepped rule fails this);
   - a cry over a section and a cry under its rail, at the same distance along, are equally loud: height and sideways offset do not count (a straight-line distance fails this).
3. **Walking.** Given the warden walking toward a cry, when each frame is mixed, then the cry's gain follows the warden's position through the `TickBlend`, with no step at a section's edge.
4. **Bot nights.** Given bot nights that walk the whole span while warnings sound from every kind of place, when every tick is checked, then no gain is above 0 dB or below −15 dB before the clip's own gain and the rear shadow, and no fault is reported.
5. **Manual check for Sonlm** (`--show=cry_distance`; M1 and M2 below; an agent never reports either as heard): standing on the landing, the same whisper plays from under the rail of section 5, then section 3, then section 1. Near, middle and far can be told apart. Then a shriek over section 3 and a whisper under its rail sound equally loud.

## Decisions for this story

Readings taken while writing the story, where the documents leave room. Each is a starting point and can be overruled. D1, D2 and D7 rest on numbers worked out by a scratch script from `SpanGeometry` and `CryMix` as they are at `0ff00d3`, and on one trial ("Trial results"). The one marked **(asked)** was put to Sonlm as options.

- **D1. The distance is counted along the span only, to the cry's `cry_along()`, not to its place.**
  - For a Grappler and a Diver the two are the same: the place's world z is the section's middle.
  - For a nest they differ. Its place is the pier's box centre, 2 m beyond the span's end (far pier: z −32 on six sections; town pier: z +2, straight under the middle of the landing). Its `cry_along()` is the span's end (0.0, or the span's length), which story 2.2's D8 set as "what the distance loss will count from". Counting to the place would be 1.2 dB off for the far pier.
  - The warden's side is the listener's world z: the blended feet (AC 3). On the landing the warden is beyond the span's end (along 30 to 34 on six sections); the same difference is taken there.
- **D2. `CryMix` gets the rule, as one static of its own, and the cry's along as its own input.**
  - `CryMix.distance_db(along_m: float) -> float`: `maxf(SoundConstants.DISTANCE_LOSS_DB_PER_METRE * maxf(along_m, 0.0), SoundConstants.DISTANCE_LOSS_MAX_DB)`. Story 2.4's straining rope calls this same function (R2), so it is not folded into `mix()`.
  - `CryMix.mix(listener: Vector3, facing: Vector3, source: Vector3, source_along_z: float, clip_gain_db: float, wounds: Array[NightTypes.Side]) -> Mix`. `source` is still where the engine pans from and what the rear shadow and the near fade read. `source_along_z` is the world z of the cry's `cry_along()` (`SpanGeometry.world_z()`); the distance is `absf(listener.z - source_along_z)`. So "only distance along the span counts" is inside the pure function that is both played and tested (AD-6).
  - `Mix.gain_db` becomes the clip's gain + the distance gain + the rear shadow's dip. Nothing else of `Mix` changes: the shelf, the low-pass and the panning strength do not depend on distance along.
  - The gain stays on the player's `volume_db`, never on a bus volume. The trial measured that a cut there comes out dB for dB through each level's bus.
- **D3. `CryAudio` keeps each slot's along.** `mix_now()` has no sim, so at a `CRY_STARTED` `CryAudio` notes, per slot, `sim.geometry.world_z(sim.geometry.cry_along(level, dead.section, dead.pier))`, beside the player's place, and hands it to `CryMix.mix()` in `_write_mix()`. Both players of a slot belong to one warning, so one value per slot is enough. It is written before the first mix of that cry, so a slot never starts a clip on the last cry's distance.
- **D4. The constants.** In `sound_constants.gd`, each with its `##` line citing GD-56 and AD-6: `DISTANCE_LOSS_DB_PER_METRE: float = -0.6` and `DISTANCE_LOSS_MAX_DB: float = -15.0` (negative, as the rear shadow's two are). No constant for "25 m": it follows from the two.
- **D5. AC 3 is met by the camera `CryAudio` already reads.** The night's camera is a child of the warden's node, which `_process()` moves to its `TickBlend`'s value each drawn frame, and `CryAudio` mixes every drawn frame from the viewport's current camera. So the distance follows the blend with no new code path; what this story adds is the test that holds it (a listener moved by a twentieth of a tick's step moves the gain by that much, and two listeners a hair either side of a section's edge differ by a hair). The warden's node comes before `CryAudio` among the night's children, so its `_process()` has run first in the same frame; a test holds that order.
  - **A snap is a step, by rule.** When the warden is caught at an edge, or a crossing starts or ends, the node snaps its blend and the camera jumps; the distance jumps with it. That is the warden moving, not the rule stepping.
- **D6. The bot's check must be able to fail.** A clamped function always passes "not above 0, not below −15". So the check on every tick of every bot night, for each warning that is sounding, is:
  - `CryMix.distance_db()` of the distance along (the warden's feet to the warning's `cry_along()`) equals `maxf(-0.6 * metres, -15.0)`, written out in the test, to 0.0001;
  - it is never above 0 or below −15 (AC 4's words; it follows from the first, and is kept as its own line so the record can cite it).
  - **Reach, per def,** on the `cries` path, which already walks the whole span (about 36 m each way at 0.4 of full speed; today's test asks only for 10 m): on six sections the least distance gain seen is −15.0 (the cap is reached) and the greatest is above −0.1 dB (the bot passes level with a cry); on four sections the cap is never reached, because the longest distance there is under 25 m (the far pier's nest heard from the landing's town edge is 23.7 m, −14.22 dB): the least seen is below −12 dB and above −15 dB, and the greatest above −0.1 dB. The dev works out the exact least on four sections from the path and writes it into the test with its derivation.
  - **The walk itself:** the `cries` test's "at least 10 m toward the far pier" becomes "to within 0.5 m of the far pier's end and back" on both defs, so "the whole span" is held and not only said.
  - Each new check has a can-fail test, as the slot and warning checks have (a wrong value handed in by hand).
  - No new bot path: this story adds no rule, event or tick step to the sim (the distance is a mix, outside `watch/sim/`), and the `cries` path is the situation.
- **D7. The show-me setup `cry_distance`.** A night (`ShowSetups.NIGHT`), the warden on the landing's centre (the default start, along 32 on six sections) facing the far pier. Each round, counted from its first tick:

  | Tick | Warning | Distance along | Distance gain | Its small shadow (above 2 kHz, overall) | Off the facing |
  |---|---|---|---|---|---|
  | 0 | Grappler, section 5, left rail | 9.5 m | −5.70 dB | −0.17 dB, −0.03 dB | 14.7° left |
  | 570 | Grappler, section 3, left rail | 19.5 m | −11.70 dB | −0.04 dB, −0.01 dB | 7.3° left |
  | 1140 | Grappler, section 1, left rail | 29.5 m | −15.00 dB (the cap; −17.7 without it) | −0.02 dB, 0.00 dB | 4.8° left |
  | 1650 | Diver, over section 3 | 19.5 m | −11.70 dB | none | straight ahead |
  | 2070 | Grappler, section 3, left rail | 19.5 m | −11.70 dB | −0.04 dB, −0.01 dB | 7.3° left |

  - The first round starts on tick 30; a round is 2580 ticks (43 s); 6 rounds (4 min 18 s; then silence).
  - **Near to middle is 6.0 dB; middle to far is 3.3 dB,** not 6: from the landing, section 1 is past 25 m. That is the GDD's cap at work and the epics' own choice of sections; `WATCH.md` says so, so Sonlm knows what the far step is.
  - **The quiet after each of the three whispers is 5.2 s (570 ticks from start to start), a second more than `cry_rooms`'s 4.2 s.** Here each whisper is quieter than the one before it, so the cave's echo of the last one sits higher under the next. Story 2.1 measured the echo 26.7 to 37.5 dB under its clip at 4 s, and the stereo tool's header gives its fall as about 6 dB a second. At 5.2 s (1.2 s later) that is about 34 dB under the first whisper in the worst case, so about 28 dB under the second, which is 6 dB quieter, and about 31 dB under the third: no worse than the margin `cry_rooms` has. These are sums from two measurements, not a measurement. The dev measures it on the render (T9) and changes the 570 if the measured margin is under 20 dB.
  - The shriek comes 4.2 s after the far whisper ends (510 ticks after it starts); the last whisper 2.7 s after the shriek ends (420 ticks after it starts; above's echo is more than 115 dB under by 1.5 s); the next round 4.2 s after the last whisper ends.
  - At most two slots are held at once (the Diver's 480-tick warning and the last whisper).
  - **One whisper and one shriek, every time:** the debug tools pin the level below and the level above to their first clips for this setup (`CryAudio.pin_first_clip()`, as `cry_turn` pins below), because "near, middle and far" cannot be judged across four voices. R1 holds everywhere else.
  - **The side moves a little with the distance** (14.7°, 7.3° and 4.8° left): a rail cannot be on the centre line. It is the real geometry and cannot be taken out; `WATCH.md` says so.
  - The order is fixed, near to far, as the epics word it. A blind, scored version of this is the listening round's "place" score (story 2.10), not this setup.
- **D8. "Equally loud" (the second half of AC 5) is measured as an equal distance term, not as equal RMS.** The shriek and the whisper at section 3 get the same −11.70 dB; that each clip is equally loud at 0 m is the loudness table's 1 LU rule, which the loudness tool holds in CI. Story 2.2's render read a shriek and a whisper 1.5 dB apart in plain RMS at one distance: RMS is not LUFS, and the record must not call that a failure or a pass.
- **D9. The rule applies in every night, the two setups of story 2.2 included.** **(asked; see "Decisions taken with Sonlm")** From this story on:
  - `cry_turn` (M1 of 2.2): the whisper is 5 m along from the warden, a steady −3.0 dB. Nothing about the check changes.
  - `cry_rooms` (M2 of 2.2): the whisper and the shriek are 5 m along (−3.0 dB), the sob from the far pier 7.5 m (−4.5 dB): the sob is 1.5 dB under the other two. Story 2.2's D15 foresaw it.
  - M4 of 2.2 (walking under the shriek in `cry_rooms`): the shriek now also grows by 3 dB as the warden walks the 5 m up to it, and falls again past it.
  - `WATCH.md` says all three where each check is described.
- **D10. The loudness table is not touched.** No clip, bus or effect changes. The loudness tool plays a clip on a cry player with no `CryMix`, straight ahead, so its chain is still `mix()` at 0 m along, straight ahead and 2 m or more away. Run `--verify` once as CI does; do not run `--write`.

## Tasks / Subtasks

Build order (AD-46): the failing tests first, then the constants, the pure rule, the audio node; then the bot check and the show-me setup. There is no state, tick step or event in this story.

- [ ] **T0. Baseline** (all ACs)
  - [ ] `pgrep -fa "ci.sh|run_tests|godot"` first: never two engines on this tree. (Another project on this server also runs Godot; leave its processes alone.)
  - [ ] Run `tools/ci.sh` on the untouched tree, in the background (about 11 min). Record in the Debug Log: tests, expected, show-me setups, the loudness spread, the time. Expect 3289 tests and 15 setups, as the commit `0ff00d3` had.
- [ ] **T1. Failing tests first** (all ACs). The tests are under "Tests" below, with their spec values written out. Write all of them now, run them from a scratch runner, see them fail or not load, and record that. AC 1's tests exist and pass: run `test_span_geometry.gd` and record that its `cry_place()` and `cry_along()` checks cover both defs.
- [ ] **T2. The constants** (AC 2; D4): `DISTANCE_LOSS_DB_PER_METRE`, `DISTANCE_LOSS_MAX_DB`.
- [ ] **T3. `CryMix`** (AC 2; D1, D2): `distance_db()`, the new `mix()` signature, the script's header comment ("No distance term yet" goes; say what counts and what does not).
- [ ] **T4. `CryAudio`** (AC 2, 3; D3, D5): the per-slot along, noted at `CRY_STARTED` before the first mix; `_write_mix()` hands it on. Update the script's header comment.
- [ ] **T5. Every other caller of `mix()`**: search the tree (`grep -rn "CryMix.mix(" game`). Today the only runtime caller is `CryAudio`; the tests are listed under "Tests that pin what changes".
- [ ] **T6. The bot's checks** (AC 4; D6): in `test_bot_nights.gd`, the per-tick distance check on every path, the reach checks and the walk check on the `cries` path, and their can-fail tests. `night_bot.gd` changes only if the walk check shows the path stops short of the far pier's end on either def (it should not: 3.5 × 0.4 × 25.5 s is 35.7 m).
- [ ] **T7. The show-me setup** (AC 5; D7)
  - [ ] `ShowSetups`: the row `cry_distance` ("M1 and M2 of story 2.3"), `ShowSetups.CRY_DISTANCE`, its builder with named constants for the ticks of D7's table.
  - [ ] `DebugTools.prepare_night()`: for `cry_distance` it pins below and above to their first clips.
  - [ ] CI needs no new step: it smoke-runs every setup that `--show=list` prints.
- [ ] **T8. Docs**
  - [ ] `game/WATCH.md`: the setup in the form Sonlm uses (*Debug > Customize Run Instances > Main Run Args*: `-- --show=cry_distance`), what plays and what to listen for, the 6.0 and 3.3 dB steps and why the far step is smaller, and that the side moves a little with the distance; in `cry_turn` and `cry_rooms`, what D9 says (the line "a cry does not get quieter with distance yet" goes); in "How a cry is mixed", the distance term.
  - [ ] `_bmad-output/project-context.md`: the `CryMix` paragraph (the signature, the distance term, D1's nest reading); the sentence "Straight ahead (and 2 m or more away) the mix is exactly the chain the loudness tool measured" becomes true only at 0 m along: say so; "the distance loss joins in story 2.3" goes; "Last Updated".
  - [ ] `deferred-work.md`, DW-62: the wording owed below.
- [ ] **T9. Undo each rule** (project-context.md, Testing Rules). In copies of `game/` in the scratchpad, each with its own `XDG_DATA_HOME`, break one thing at a time from a script and run the named test files. The list is under "Undo list". Every catch must be a failed check, not a file that did not load. Fix every survivor. Write "undone N, caught N" in the Debug Log. Run it again on whatever a late task changes.
- [ ] **T10. Measured checks, then `tools/ci.sh`** on the final tree (background), then the end-of-story chores of `_bmad/custom/gds-dev-story.toml`.
  - [ ] Render one round of `cry_distance` on a virtual display with its sound track (`xvfb-run`, `--write-movie`, ended with `-- --frames=<n>`, never `--quit-after`). From `frame.wav`, over the same 1.0 s window inside each of the three whispers (it is one pinned clip, so the three differ only by the mix): record each level and the two differences. Expect 6.0 dB and 3.3 dB, each within 0.3 dB. Record the level in the 0.3 s before the second and the third whisper against that whisper's own level (the echo's margin of D7).
  - [ ] Render `cry_rooms` with the warden walked straight on from tick 30 by a scratch `SceneTree` script (outside the project, as story 2.2's T12 did: it opens `res://watch/main.tscn` and feeds the forward key), and the same walk from a scratch copy with both distance constants at 0. The difference between the two tracks at each time is the distance term: record it against the warden's along (logged per frame). Expect −0.6 dB per metre with no step where the warden passes along 5.0 (a section's edge), 0 dB level with the whisper (along 2.5) and falling again past it.
  - [ ] These are measurements. M1 and M2 are sound: list them as NOT verified.

## Dev Notes

### What this story is

One term in the mix. A cry now loses 0.6 dB for each metre between the warden and the cry along the span, up to 15 dB, and nothing for height or sideways offset. `CryMix` gets the rule as a pure function, `CryAudio` feeds it each cry's along, the bot holds it on every tick, and one show-me setup lets Sonlm hear near, middle and far. The cry's place (the story's first criterion) was built by story 2.2.

Out of scope: the rest of each warning and the rope that follows the same rule (2.4); the limit, the spacing, the timetable and the wind (2.5); any drawn cue (2.7); the listening round's "place" score (2.10). No setting, no screen.

### Trial results (scratch scripts in a copy of `game/` at `0ff00d3`, 2026-12-03, Godot 4.7.2 headless, Dummy audio driver)

Nothing here was heard.

- **A cut on the cry player's `volume_db` comes out dB for dB through each level's bus.** One clip of each level, straight ahead through `CrySlot1` and its level's bus, RMS of the whole 4.3 s on Master, from the quietest up with 5 s of quiet between:

  | Cut | Above | Inside | Below |
  |---|---|---|---|
  | −0.6 dB | −0.60 | −0.60 | −0.60 |
  | −3.0 dB | −3.00 | −3.00 | −3.00 |
  | −7.5 dB | −7.50 | −7.50 | −7.50 |
  | −15.0 dB | −15.00 | −15.00 | −15.00 |

  So the reverbs and filters are linear, as expected, and the distance gain can go on the player with nothing to correct.
- **The numbers of D7 and D9** were printed from `SpanGeometry` and `CryMix`, not worked out by hand: the landing's centre is along 32.0 on six sections and 22.0 on four; a section's middle is 2.5, 7.5, ... along; the far pier's centre is (0, 0.5, −32) with `cry_along` 0.0, the town pier's (0, −1, 2) with `cry_along` 30.0 (20.0 on four sections).
- **From the code review of story 2.2** (measured on 2026-12-03): a player's `panning_strength` does not change its level, and the near fade leaves the mix as it was at 2 m and beyond.

### Current state of the files this story changes (read 2026-12-03 at `0ff00d3`)

- `watch/sound/cry_mix.gd`: pure. `rear_amount(facing, to_source)`, `near_amount(to_source)` (the fade within `SoundConstants.CRY_NEAR_FADE`, 2 m, of the point over or under a cry: code review of story 2.2), `shelf_gain_for_db()`, and `mix(listener, facing, source, clip_gain_db, _wounds) -> Mix` with `gain_db`, `shelf_gain`, `low_pass_hz`, `pan_strength`. Keep all of it. Add the distance term to `gain_db` only.
- `watch/sound/cry_audio.gd`: `_start()` checks the slot, the dead and the row, routes the slot, chooses the clip, puts a free player at `cry_place()`, notes the clip's gain, sets `_listener` from the viewport's camera when there is one, calls `_write_mix(slot, player.position, [player])` and plays. `_mix_slot()` takes the place from `sounding[0].position`. `_write_mix()` writes each player's `volume_db` and `panning_strength`, then the slot's shelf and low-pass, each only when the effect in its place is its own kind. The per-slot along joins the place here; nothing else moves.
- `watch/sound/sound_constants.gd`: `REAR_SHADOW_*`, `CRY_NEAR_FADE`, the cry player's constants. Add D4's two beside the rear shadow's.
- `watch/night/warden.gd`: `_process()` sets the node's `position` to `_blend.value(Engine.get_physics_interpolation_fraction())`; the camera's local position is always (0, `EYE_HEIGHT`, 0). Not changed.
- `watch/debug/bot/night_bot.gd`: `cries` places six warnings (a Grappler at section 2 left, a Diver over the last section but one, a nest in the far pier, a Grappler at the last but one right, a nest in the town pier, a Diver over section 2), walks toward the far pier for 1530 ticks at 0.4 of full speed and back for 1530, turning the view every tick. The move wish is in world X/Z, so the turning view does not bend the walk.
- `tests/watch/test_bot_nights.gd`: `_each_tick()` runs `_warning_problems()`, `_cry_problems()` (code review of story 2.2: each cry against its own dead) and `_slot_problems()` on every tick of every path; `_test_the_cries_path_...` holds the six warnings' ticks and the walk ("at least 10 m"). It is the slowest test file (about 5.5 min): run its new tests alone from the scratch runner with `ONLY`.
- `watch/debug/show/show_setups.gd`: rows `[description, builder, screen]`, fifteen setups; `cry_turn` and `cry_rooms` are the patterns (named tick constants, `WarningStart`s in a loop). `watch/debug/debug_tools.gd`: `prepare_night(night, show_name)` pins below for `cry_turn`.
- **Tests that pin what changes** (change the test with the code, and say so in the record):
  - `test_cry_mix.gd`: every `CryMix.mix()` call gains the new argument. Its helper `_mix_at()` hands the listener's own z as `source_along_z`, so every shadow and near-fade case stands at a distance term of 0 and none of their literals move. `_test_height_and_distance_change_nothing` is about the shadow: rename it and correct its comment ("No distance term in this story").
  - `test_cry_audio.gd`: every volume check moves by the distance term. Those found, with their new values (the cry is under section 3's left rail or over section 3, z −17.5, unless said):
    - the listener at z −7.5 (10 m, −6.0 dB): the four yaws read the clip's gain −6.0, −7.0, −7.0, −8.0, and −6.0 again; the pitched view −6.0; "walked past it, facing on" at z −27.5 reads −8.0;
    - the review's near-fade cases: 1 m past (z −18.5) reads −0.6 − 1.0 = −1.6; straight over (z −17.5) reads the gain itself; 2 m past (z −19.5) reads −1.2 − 2.0 = −3.2;
    - "its shelf reads 1.0 and its volume its own gain, straight after `on_tick()`" (a Diver over section 3 from z −7.5): the gain −6.0;
    - two clips in one slot, faced away from at z −7.5: each its gain −8.0; the difference between the two players is unchanged;
    - the mixes with a broken slot (`_test_a_mix_without_its_buses_or_effects`, the listener at z −7.5): −7.0, −8.0, −8.0, −7.0, −8.0 in the order they come.
    - Visit every `volume_db` in the file, not only these.
  - `test_show_setups.gd`: the list of names (sixteen), the new row, its def.
  - `test_bot_nights.gd`: the walk check of the `cries` path.
- **Not touched:** everything in `watch/sim/` (the place and the along are there already); `watch_bus_layout.tres`; `loudness.json`; the two sound tools; the cry gallery; everything of the ear test.

### `CryMix` and `CryAudio`

- Spec values for the tests, written out: 0 m, 0 dB; 5 m, −3.0; 12.5 m, −7.5; 25 m, −15.0; 30 m, −15.0; 4.99 m, −2.994; 5.01 m, −3.006 (0.012 dB apart); 24.99 m, −14.994; 25.01 m, −15.0; a negative distance reads 0 dB (the function is handed an absolute value, and guards it). With a clip gain of −7.4 dB, 5 m along and straight behind 5 m away: −7.4 − 3.0 − 2.0 = −12.4 dB.
- Height and sideways do not count: from one listener, a source at (0, 4, z) and one at (−2.5, −2, z) with the same `source_along_z` give the same distance term; so do two listeners at the same z and different x.
- A nest: the far pier's place is (0, 0.5, −32) and its `source_along_z` −30 on six sections. A listener at z −20 is 10 m along: −6.0 dB (to the place it would be 12 m, −7.2 dB).
- The distance term does not depend on the facing, and the shadow and the near fade do not depend on the distance along. Under a cry (the near fade's 2 m) the distance term is at most 1.2 dB.
- `CryAudio` reads the listener's z from the same `Transform3D` it already keeps (`_listener.origin`). Before any `mix_now()` that is the origin, as today.

### Tests (one file per system; spec values written out literally, never read from the constants under test)

- **`test_cry_mix.gd`** (changed):
  - `distance_db()` at the values above, to 0.001; 4.99 against 5.01 under 0.02 dB apart; never above 0 or below −15 over 0 to 60 m in steps of 0.01 m; each step of 0.01 m changes it by 0.006 dB or less (no step anywhere);
  - `mix()` adds the three terms (the −12.4 above); with a distance term of 0 every existing case stands;
  - height and sideways (the two pairs above); a nest counted to its along, not its place;
  - the distance term is the same whatever the facing; the shelf, the low-pass and the panning strength are the same at 0 m and at 25 m along for one place and facing.
- **`test_cry_audio.gd`** (changed):
  - the literals listed above;
  - a Diver over section 3 and a Grappler under its left rail, heard by one listener at z −7.5 facing the far pier from the centre line: each player's `volume_db` less its own clip's gain is −6.0 less its own small shadow (written out), so the two distance terms are equal though the two places are 6.4 m apart in a straight line;
  - a nest in the far pier heard from z −20: the clip's gain −6.0, not −7.2;
  - a slot left at 25 m, its warning ended, then a new cry in that slot 5 m along: its volume is right straight after `on_tick()`, before any `mix_now()` (D3);
  - AC 3: with the cry at z −17.5, the listener moved from z −7.5 by a twentieth of a walking tick's step (0.0029 m) moves the volume by 0.0018 dB (within 0.0002); listeners at z −5.01 and −4.99 (either side of a section's edge) differ by 0.012 dB, not by 3;
  - in a night screen in a `SubViewport`: the warden's node comes before `CryAudio` among the night's children, and after `_physics_process()` and a `_process()` of each, a playing cry's volume is the one for the camera's z (the blended place), not for the sim's;
  - `_test_a_whole_fed_night`: the listener is put at the warden's eye on every tick, facing the far pier, and every playing player's `volume_db` less its clip's gain equals the test's own written-out sum (`maxf(-0.6 * metres, -15.0)` plus the shadow's dip times the near amount) to 0.001; every kind of place is among them (the six warnings of the `cries` path).
- **`test_bot_nights.gd`** (changed): D6's checks and their can-fail tests.
- **`test_show_setups.gd`** (changed): the row, the def (the warden's start, each entry's kind, place and tick for the first two rounds written out, six rounds, thirty entries), its screen.
- **`test_span_geometry.gd`**: not changed; T1 records that AC 1's checks are there.
- **Not testable headless:** that near, middle and far can be told apart by ear, and that the shriek and the whisper sound equally loud. Those are M1 and M2.

### Undo list (T9; at least one test must go red for each)

- **The rule:** 0.6 turned into 0.5 and into 1.2; the cap at 12 and at 18; no cap; the cap applied as a floor on the distance, not the gain (25 m turned into 20); a stepped rule (3 dB per whole 5 m); the sign (louder with distance); the guard on a negative distance.
- **`mix()`:** the distance not added; added twice; counted in a straight line (`(source - listener).length()`); counted flat (x and z); counted to `source.z` and not to `source_along_z` (the nest); multiplied by the near amount; the shelf or the panning made to depend on it.
- **`CryAudio`:** the along not noted at the start (the last cry's is used); noted after the first mix; one value for all slots; `cry_along()` asked with the wrong pier or section; the place's z used for a nest; the listener's z taken from the sim and not from the camera.
- **The bot:** each of D6's checks handed a wrong value by hand; the per-tick call taken out of `_each_tick()`; the walk made 10 m again.
- **The setup:** each entry's kind, place and tick; the round count; each of the two pins missing from `cry_distance`; a pin added to another setup.

### Manual checks for Sonlm (each with its show-me setup)

- **M1** (Main Run Args `-- --show=cry_distance`): from the landing, the same whisper from under the left rail of section 5, then section 3, then section 1. Can near, middle and far be told apart? (Near to middle is 6 dB; middle to far is 3.3 dB.)
- **M2** (the same setup, the last two cries of each round): a shriek over section 3, then a whisper under its rail. Do they sound equally loud?
- **M3:** M1 and M2 once on headphones and once on the laptop's speakers (GDD: "on speakers as well as headphones" is this rule's open question).
- The agent may render the setup and measure its sound track (T10). What is heard is NOT verified until Sonlm says so. Record Sonlm's words as given.

### Wording owed (goes into DW-62 in T8; no planning document is edited by this story)

- Architecture, Audio Architecture: `CryMix` is given the cry's place along the span as its own input beside the source position (a nest's place is in the pier, its distance is counted to the span's end); `CryMix.distance_db()` is the one function for the distance loss, which the warning's other sounds use too (R2).
- GDD, Game Mechanics 1: "up to 15 dB at 25 m" means that from the landing, sections 1 and most of 2 are equally quiet (the landing's centre is 32 m from the far pier's end); a nest's distance is counted to its pier's end of the span.
- `epics.md`, story 2.3: its first criterion was met by story 2.2; the manual check's steps are 6.0 and 3.3 dB.

### Project Structure Notes

- No new file in `game/watch/`. Changed: `watch/sound/cry_mix.gd`, `cry_audio.gd`, `sound_constants.gd`; `watch/debug/show/show_setups.gd`, `watch/debug/debug_tools.gd`. No new `class_name`, so no import is needed for names (run it anyway before the tests, as always after a pull).
- The distance loss is not a sim rule: a pause does not need to freeze it (it follows the frozen position), the gate 2 log does not score it, and no rule depends on it (project-context.md, "The night is a simulation"). It stays in `CryMix`, where the architecture puts it.
- No variance from the architecture but the `mix()` signature (in "Wording owed").

### Project Context Rules (the ones this story touches)

- Fully typed GDScript; `:=` only for `const X := preload(...)`. `##` on every script and every non-obvious member, saying why.
- Every number that is a rule of play or of sound is a named constant with a `##` line citing its GD-n or AD-n and a unit suffix (`_DB`; metres carry none), in the system's `*_constants.gd`.
- Distance loudness is a rule, not the engine's (AD-6): players use `ATTENUATION_DISABLED`; `CryMix` sets the gain and the engine only pans. Never balance with a bus volume. A cry slot's values belong to `CryAudio`.
- No literal 6 or 30 outside `night_defs.gd` and tests: ask the `NightDef` and `SpanGeometry`. The setup's section numbers 5, 3 and 1 are the setup's own content, as `cry_turn`'s 3 is.
- A fault is `faults.report(&"system.what", detail)`; no `assert`, no crash, no `print` in runtime code outside `watch/debug/`.
- `watch/debug/` is one-way: `Main` reaches it by `call`, never by name.
- Tests: spec values written out, never read from the constants under test; a situation is set up only through a `StartState`; a test that installs the game's layout puts the default back in `_after_all()`, after `EngineGlobals.apply()` (the cases write on the layout's own effect objects).
- Undo each rule, guards too; a catch is a failed check, never a file that did not load; a guard whose state cannot happen is deleted.
- Headless cannot check sound: M1 to M3 are Sonlm's, each with its show-me setup, and are never reported as verified.
- Run CI and any commit touching `game/` in the background, one at a time (about 11 min). To run only some tests, use a scratch copy of the runner that takes `TESTS` and `ONLY` from the environment. Never two engines on the real tree.
- A render of the game ends with `-- --frames=<n>`, never `--quit-after`.
- Commit on `ear-test-prototype` and push it after the commit (never `main`, never `--no-verify`, never a force push). The repository is public.

### Previous story intelligence (story 2.2 and its code review, 2026-12-03)

- **Records say only what was measured.** Levels, differences, counts, ticks. Never "sounds right" or "can be told apart": those are Sonlm's.
- **A document must not state as fact what a listen is still to judge.** The review found `WATCH.md` doing so. Write what is built and measured, and name the check that will judge it.
- **A check that cannot fail is the usual finding.** The review found CI's cry step passing with no cry sounding, and a per-tick check that looked only at ranges. D6 is written against that.
- **The engine pans by the flat direction alone.** Near the point over or under a cry the side and the shadow fade (the near fade). The distance term is separate from both; do not multiply it by the near amount.
- **Print engine facts before relying on them** (this story's trial did). An engine property is a 32-bit float: compare what is read back with a tolerance, never with `==` against a decimal.
- **The stereo tool's lesson:** a cry measured straight after a `Below` cry reads the cave's echo. Order the cases, or wait, and say which.
- **The audio server keeps the layout's own effect objects.** A test that writes on them calls `EngineGlobals.apply()` before it puts the default layout back.
- **Guards for states that cannot happen are deleted** (three were, in the review); a guard that stays has a test that reaches its state.

### Git intelligence

The last commits are story 2.2 (`1d6ec1d` and `396585f` the story file, `d8f1b72` the implementation, `19b3c64` a memory note, `0ff00d3` the review's fixes). Patterns to follow: `watch/sound/cry_mix.gd` (`near_amount()` is a pure static with its own test and its own constant, added in `0ff00d3`: `distance_db()` is the same shape), `watch/debug/show/show_setups.gd` (`cry_rooms`: named tick constants and a loop over rounds), `tests/watch/test_bot_nights.gd` (`_cry_problems()`: a per-tick check that takes plain values so a test can hand it wrong ones). No library was added.

### Latest technical notes (Godot 4.7.2, pinned; no upgrade in this story)

- `AudioStreamPlayer3D.volume_db` with `ATTENUATION_DISABLED` is a plain gain before the bus: measured dB for dB (above). Its ceiling is `max_db`, 24 for a cry player; the distance term only ever lowers it.
- The engine's own listener is the viewport's current `Camera3D`; `CryAudio` reads the same camera, so what is panned and what is mixed share one place.
- `Engine.get_physics_interpolation_fraction()` is what the warden's node hands its `TickBlend`; headless tests hand a fraction themselves.

### Decisions taken with Sonlm

Asked at the end of `gds-create-story`, 2026-12-03. Sonlm chose the recommended option:

- **D9, the rule and story 2.2's listens:** the distance rule applies in every night, `cry_turn` and `cry_rooms` included, so what is heard is what the game plays; `WATCH.md` gives the numbers beside each check. Declined: `cry_rooms` played without the distance loss through a debug switch; holding this story's build until M1 to M4 of story 2.2 are answered.

Not asked, and open to being overruled: D1 to D8 and D10. The ones Sonlm would notice by ear are D7 (the three whispers' steps are 6.0 and 3.3 dB, because section 1 is past the 25 m cap from the landing; one pinned whisper and one pinned shriek; 5.2 s of quiet between the whispers) and D1 (a nest's distance is counted to its pier's end of the span).

### References

- `_bmad-output/planning-artifacts/gdds/gdd-3d_game-2026-11-19/epics.md`: Epic 2 (goal, in and out); "Epic 2: story detail" (R1, R2, R10; stories 2.2, 2.3, 2.4 for the boundaries; "Sound is checked twice").
- `_bmad-output/planning-artifacts/gdds/gdd-3d_game-2026-11-19/gdd.md`: Game Mechanics 1 (direction and distance; warnings); the open question "3 dB per section ... on speakers as well as headphones". `decision-log.md`: GD-40, GD-47, GD-56.
- `_bmad-output/game-architecture.md`: AD-6 and its record; Audio Architecture (`CryMix`); AD-42; Smoothing (AD-44, `TickBlend`); AD-46; Debug Tools (AD-56, AD-63).
- `_bmad-output/project-context.md`: Sound; Testing Rules; "Sound is the game".
- `_bmad-output/implementation-artifacts/2-2-cry-rules-for-a-walking-listener.md`: D8 (the place and the along), D12, D13, D15; "Review Findings" (the near fade; the checks that could not fail).
- `_bmad-output/implementation-artifacts/deferred-work.md`: DW-62.

## Dev Agent Record

### Agent Model Used

### Debug Log References

### Completion Notes List

- Ultimate context engine analysis completed - comprehensive developer guide created (gds-create-story, 2026-12-03).

### File List

## Change Log

- 2026-12-03: story created (gds-create-story), with a trial of a cut on the cry player through each level's bus, and the setup's numbers printed from `SpanGeometry` and `CryMix`.
