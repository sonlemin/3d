---
baseline_commit: 396585fccf0d5d0b5e5eced96fe41bf8dcf132d4
---

<!-- Story 2.2 of epic 2 (The ear). Written by gds-create-story on 2026-12-02 from epics.md draft 0.9. -->
<!-- Validation is optional. Run validate-create-story for a quality check before dev-story. -->

# Story 2.2: The ear test's cry rules work for a walking, turning listener

Status: review

## Story

As the warden,
I want a cry to come from its place, turning with my head, duller behind me, in its level's room,
so that I can tell its side and its level by ear while I walk and look around.

Delivers: GDD Game Mechanics 1 (level, side, behind, room sounds). FR13, FR15, FR16, FR18; NFR14. GD-7, IN-19. Architecture A3 (one slot per warning), A4, A5 (a warning's first cry), A8 (the table), A16: AD-5, AD-7, AD-17, AD-18, AD-32, AD-45. Deferred work: DW-63 (settled here, before the show-me setups).

## Acceptance Criteria

Copied from `epics.md` ("Epic 2: story detail", story 2.2), numbered for the tasks. The Decisions below say how each one is read where the text leaves room.

1. **A warning starts.** Given a `StartState` that places one of the dead in its warning phase at a place, with a start tick (R10), when the sim reaches that tick, then:
   - it emits `WARNING_STARTED` (who, kind, level, section, side, along) and `CRY_STARTED` with its slot and its sound id;
   - the warning holds that slot until its `WARNING_ENDED`;
   - `DeadState` has the warning phase only; nothing arrives when the warning ends (epic 3).
2. **One kind per level.** Given the three levels, when a warning starts, then:
   - its cry is of its level's one kind: whispers below at a rail, shrieks above over a deck, sobs inside in a pier (FR13);
   - a test fails if any kind can be started at another level.
3. **`CryMix`.** Given `CryMix` (pure, `watch/sound/cry_mix.gd`), when it is asked for a cry straight ahead, at the side and straight behind, then:
   - it gives a high shelf above 2 kHz of 0, −5 and −10 dB and a gain of 0, −1 and −2 dB, each the full cut times (1 − cos θ) / 2 of the flat angle θ to the source, the ear test's curve (GDD: up to 10 dB and 2 dB behind, half at the side);
   - it adds the clip's measured gain from `loudness.json`;
   - it takes the wounds as an input that stays empty until epic 4 (AD-17).
4. **`CryAudio`.** Given the cry's slot, when `CRY_STARTED` is carried out by `CryAudio`, then:
   - that slot's send is switched to the cry's level bus, its shelf and gain are set from `CryMix` each frame as the warden turns and walks, and the player uses `ATTENUATION_DISABLED`, so the engine only pans (AD-6);
   - a slot can play two clips at once, so a second cry of the same warning (the Diver's second shriek, story 2.4) does not cut the first;
   - which clip of the level plays is `CryAudio`'s choice (R1), never the same clip twice running on a level, which a test checks over many cries;
   - `CryAudio` decides nothing else: a test feeds it events and checks the slots it set.
5. **The sound-and-cue table.** Given the sound-and-cue table `watch/content/sound_cues.gd` (AD-45), when the suite runs, then:
   - it fails if a row has an empty cue id, or if the sim can emit a sound id that has no row;
   - every cry, and from later stories every other sound, is a row.
6. **Mono and swap, measured.** Given one `AudioEffectStereoEnhance` on Master (AD-18), when a measurement tool, `game/tools/measure_watch_stereo.gd` (a script that renders and waits, like the loudness tool, so not a test; `tools/ci.sh` runs it), renders a hard-left source through the game's layout with `pan_pullout` −1, and then with 0, then:
   - with −1 the right channel carries at least 20 dB more than the left, and the reverse for a hard-right source (swap);
   - with 0 the two channels are within 0.5 dB (mono);
   - with the default, 1, the left channel carries at least 20 dB more (nothing changed);
   - if the swap fails, the architecture's fallback is built instead: one shared function mirrors every placed sound across the listener's own forward line (left of the head becomes right, whatever way the warden faces) while the swap is on, used by `CryMix` and by `SfxAudio` alike, so the rope, the toll and the check's stroke (placed left or right of the head) swap too; the same tool passes against it, with a source on the span's centre line and the warden facing a rail among its cases.
7. **Bot nights.** Given bot nights on `NightDef`s whose `StartState` places warnings, walking and turning through them, when every tick is checked, then no slot is ever held by two warnings, and every `CRY_STARTED` names a slot the audio node has.
8. **A warning ends.** Given `CryAudio`, when a warning ends (`WARNING_ENDED`), then that slot's players stop, and a test feeding it events finds no player sounding in a slot the sim says is free. (A cut, with its 0.1 s fade, is story 2.10's.)
9. **Manual checks for Sonlm** (M1 to M3 below; an agent never reports any of them as heard):
   - `--show=cry_turn`: a whisper repeats from the left rail a section ahead. Turn slowly through a full circle. It stays where it is as the head turns, and it is duller behind.
   - `--show=cry_rooms`: one cry of each level in turn, each from its own kind of place at the same distance along the span (a rail, over a deck, the far pier). Above sounds thin and open, inside muffled and close, below far off with a long echo.
   - Both on headphones and on the laptop's speakers.

## Decisions for this story

These are readings taken while writing the story, where the documents leave room. Each is a starting point and can be overruled. The three marked **(asked)** were put to Sonlm as options (see "Decisions taken with Sonlm"). D1, D4, D6 and D12 rest on trials run on 2026-12-02 ("Trial results").

- **D1. `Main` owns leaving, and a run never quits while a sound is playing (DW-63, way (a)).** **(asked)**
  - `Main.leave(code: int = 0)` frees every child of `Main` (the screen on show, and every sounding player with it), waits `EngineGlobals.QUIET_BEFORE_QUIT_S` (0.3 s) of real time, then calls `get_tree().quit(code)`. A second call while leaving does nothing.
  - The wait is counted in real time (`Time.get_ticks_msec()`), never in frames: the audio thread lets go of a stopped stream on its own clock. Measured: 10 frames after stopping still leaked once in 10 runs; 100 ms and more leaked 0 times in 20 runs on a loaded machine. 0.3 s is three times that.
  - A new launch switch `--frames=N` (a whole number of 1 or more, a new `LaunchOptions.Kind.COUNT`, because `Kind.INT` takes 0 and negatives): `Main` counts drawn frames and calls `leave()` after N. It replaces the engine's `--quit-after` for the game's smoke runs, because the engine's switch ends the main loop with no warning to any script.
  - Closing the window goes the same way: `Main` sets `get_tree().auto_accept_quit = false` in `_ready()`, puts it back to `true` in `_exit_tree()` (tests open `Main` on the runner's own tree), and calls `leave()` on `NOTIFICATION_WM_CLOSE_REQUEST`. Otherwise every listen Sonlm closes mid-cry would end with two red lines in the editor's output.
  - `tools/ci.sh`: the game's smoke runs end with `--frames=120`, under `timeout 120` so a broken way out fails the step by hanging, never passes it. The ear test's smoke run and `--show=list` keep the engine's `--quit-after 120` (the ear test has no `Main`; the list quits before any screen).
  - The cry gallery's opening 1.5 s of quiet stays as it is (its tests pin it, and M1 and M2 of story 2.1 are judged on that page). It no longer has to hide a clip from the quit; only its comment that says so is corrected.
- **D2. One story, not 2.2a and 2.2.** **(asked)** The trial shows the swap works, so the fallback is not built and the stereo part is small. Task groups T2 (the way out) and T3 (the stereo effect and its tool) come first and stand alone: each can be built, tested and passed through `tools/ci.sh` before the sim work starts.
- **D3. Until story 2.4, a warning has its full length and only its first cry.** **(asked)** A Grappler's warning lasts 6 s (360 ticks), a Diver's 8 s (480) and a nest's 40 s (2400), the GDD's lengths. Its one cry starts on its first tick. The straining rope, the second shriek and sobs two to seven are story 2.4's, and 2.4 adds them inside these same lengths. So the slot is held for the whole warning from now on, and nothing here is thrown away.
- **D4. The fallback of AC 6 is not built.** The trial measured the swap as exact (a cry hard left comes out only on the right; the two modes mirror each other to 0.01 dB) on a plain bus and through each level's room. `measure_watch_stereo.gd` is the standing proof and runs in CI. If it ever fails on the dev's run, stop and put the fallback to Sonlm as a decision; do not build it unasked.
- **D5. One way to set the stereo mode.** `SoundConstants.Stereo { NORMAL, MONO, SWAPPED }` and `SoundConstants.STEREO_PAN_PULLOUT` (1.0, 0.0, −1.0). `SoundSetup.set_stereo(mode)` writes the Master effect's `pan_pullout`. `EngineGlobals.apply()` always leaves `NORMAL`; the tool calls `set_stereo()`; story 2.9's `apply_settings()` will call the same function. So what is measured is what the setting will play. No setting, no `WatchSettings` and no screen for it in this story.
- **D6. What the stereo tool measures.** Two kinds of source, each hard left and hard right, in each of the three modes:
  - a left-only (or right-only) 1 kHz tone made in code, on a plain `AudioStreamPlayer` on `Screens`;
  - a real cry clip on a cry player (`SoundSetup.configure_cry_player()`) 5 m square to the left (or right) of a `Camera3D` listener, through `CrySlot1` routed to a level's bus: that level's own first clip, at its gain (left: each of the three levels in turn; right: `Above` only). A clip never plays through another level's bus.
  - The capture sits on Master after the stereo effect. Pass marks, as pure static functions: `NORMAL` near side minus far side ≥ 20.0 dB; `SWAPPED` far minus near ≥ 20.0 dB; `MONO` the two within 0.5 dB. The run also fails if the side that should carry the sound is under −60 dB (nothing played would otherwise pass `MONO`).
- **D7. Kinds, levels and places.**
  - `NightTypes.DeadKind { GRAPPLER, DIVER, NEST }` (the one who keeps coming back is story 2.4's) and `NightTypes.dead_kind_id()` (`&"grappler"`, `&"diver"`, `&"nest"`).
  - The level is never stored or given: `DeadRules.level_of(kind)` is `BELOW` for a Grappler, `ABOVE` for a Diver, `INSIDE` for a nest. The cry's sound id is `DeadRules.cry_sound(level)`. So no entry can ask for a kind at another level.
  - `NightTypes.Pier { FAR, TOWN }`. A Grappler's place is a section and a side (its rail). A Diver's is a section (over its deck). A nest's is a pier.
  - A `StartState` entry is a `WarningStart` (`sim/warning_start.gd`): `kind`, `section`, `side`, `pier`, `tick`, made by `WarningStart.grappler(section, side, tick)`, `.diver(section, tick)` and `.nest(pier, tick)`. `StartState.warnings: Array[WarningStart]`.
  - A bad entry is `dead.bad_start` and is dropped when the sim is built: a null entry, a kind that is not a `DeadKind`, a section outside 1 to n for a Grappler or a Diver, a side that is not a `Side` for a Grappler, a pier that is not a `Pier` for a nest, a tick below 0.
  - A field its kind does not use is ignored, whatever it holds, and never a fault. The `DeadState` stores it at rest: section 0 for a nest, side `LEFT` for a Diver and a nest, pier `FAR` for a Grappler and a Diver. So the events' "section 0" and "side at its default" (D11) hold for an entry built by hand too. Any section 1 to n is allowed here, the last one too: "every section but the last" is a rule for the lesson, the round and the night's dead (stories 2.9, 2.10, epic 3), not for a test's setup.
- **D8. The cry's place arrives here, because panning needs it.** `SpanGeometry.cry_place(level, section, side, pier) -> Vector3` and `SpanGeometry.cry_along(level, section, pier) -> float`:
  - below: under the middle of that rail, `CRY_BELOW_DROP` (2.0 m) under the deck's top;
  - above: over the middle of that deck, `CRY_ABOVE_RISE` (4.0 m) above it;
  - inside: the centre of that pier's box (`far_pier_box()`, `town_pier_box()`);
  - `cry_along` is the section's middle, or 0.0 for the far pier and `length()` for the town pier.
  - The two heights are starting values and cannot be heard: the trial measured the same left and right levels with the source 3 m up, level and 3 m down. They matter from story 2.7, where the cues are drawn there.
  - The town pier's centre is straight under the middle of the landing, where a night starts: heard from exactly there, a town-pier nest has no flat direction (no shadow, centred). Neither setup of this story uses it.
  - This meets story 2.3's first criterion early (its test on a 6-section and a 4-section def is written here). Story 2.3 then adds only the distance loss. `CryMix` has no distance term in this story.
- **D9. Slots.** `VoiceRules.take(dead_id, sim) -> int` gives the lowest free slot, 1 to 4, or 0 when all are held. `VoiceRules.release(slot, sim)` frees it. The table is `sim.voices` (`VoiceState`: which dead holds each slot, 0 for free), a base fact in the checksum. The sim's count is `VoiceConstants.CRY_SLOT_COUNT` (4, GD-57); the sim cannot name `SoundConstants`, so a test ties it to `SoundConstants.CRY_SLOTS.size()`. **No free slot:** until story 2.5 brings the waiting, a warning due with all four slots held is a fault, `voice.no_slot`, and that warning is dropped (it never sounds late or without a slot). Story 2.5 replaces the fault with `WARNING_HELD`.
- **D10. Where it ticks.**
  - Step 5 (`_step_clock`), after `NIGHT_STARTED`: `DeadRules.start_due(sim)` starts each pending entry whose tick is this tick, in list order. For each: take a slot, make the `DeadState` with the next id (from 1, never reused), emit `WARNING_STARTED`, then `CRY_STARTED`, in that order on that tick.
  - Step 6 (`_step_dead`), after the lifts: `DeadRules.tick(sim)` counts each warning down. A warning begun on tick T of N ticks ends on tick T + N exactly (AD-33): it is not counted on the tick it began, as a hold is not. On T + N it emits `WARNING_ENDED`, frees its slot and is removed from `sim.dead`.
  - A warning due on the very tick another ends (T + N) finds that slot still held, because step 5 runs before step 6; one due on T + N + 1 gets it. That is as intended.
  - Step 12 stays empty: the voices of the dead on the deck are epic 3.
- **D11. Events.** Three new kinds, with these fields (each kind's `Fields:` comment says so, and the fields test holds it):
  - `WARNING_STARTED`: t, dead_id, dead_kind, level, section, side, along.
  - `CRY_STARTED`: t, dead_id, dead_kind, level, section, side, along, slot, sound.
  - `WARNING_ENDED`: t, dead_id, dead_kind, level, section, side, along, slot.
  - For a pier `section` is 0 and `along` is 0.0 or the span's length. `side` is set for a Grappler and left at its default otherwise.
  - `NightEvent.level` and `dead_kind` stay plain `int` with −1 for none (an event with no level must not read as `BELOW`); they are set from the enums, and their comments now say so.
  - Trace lines: `WARNING_STARTED grappler#1 s3 L`, `WARNING_STARTED diver#2 s4`, `WARNING_STARTED nest#3 far pier` (or `town pier`), `CRY_STARTED grappler#1 slot1`, `WARNING_ENDED grappler#1 s3 L`.
- **D12. `CryMix`'s shape.**
  - `CryMix.rear_amount(facing: Vector3, to_source: Vector3) -> float`: 0 straight ahead, 0.5 square to a side, 1 straight behind, from the flat angle's cosine; height is ignored. It is 0 when either flat vector is zero: a source straight over or under the warden has no shadow.
  - `CryMix.shelf_gain_for_db(treble_db) -> float` is `pow(10.0, treble_db / 40.0)`. Godot's shelf changes the treble by 40 × log10(gain) dB, which the ear test measured (gain 0.5 gives −12 dB). `db_to_linear()` would cut half as much as asked.
  - `CryMix.mix(listener: Vector3, facing: Vector3, source: Vector3, clip_gain_db: float, wounds: Array[NightTypes.Side]) -> CryMix.Mix`, where `Mix` holds `gain_db` (the clip's gain plus the shadow's dip), `shelf_gain` (the effect's value) and `low_pass_hz` (the slot's neutral 20500 Hz until epic 4). `wounds` is passed empty by every caller until epic 4 and changes nothing yet.
  - The gain goes on the player's `volume_db`, never on a bus volume. Straight ahead, `mix()` returns exactly the clip's gain, shelf 1.0 and 20500 Hz: the chain the loudness tool measured.
- **D13. `CryAudio`.** A `Node3D` in the night scene (`watch/sound/cry_audio.gd`), a consumer.
  - Two `AudioStreamPlayer3D` per slot, eight in all, each set up by `SoundSetup.configure_cry_player()` and playing on its slot's bus. Two players, not `max_polyphony`: each clip has its own measured gain, and a player has one `volume_db`.
  - On `CRY_STARTED`: check the event's `sound` has a row in `SoundCues` (a sound that is not a row cannot be played, AD-45), route the slot (`SoundSetup.route_slot()`), choose the clip, put a free player of that slot at `sim.geometry.cry_place(...)` of that dead, mix that slot once, play.
  - The clip is chosen with `CryAudio`'s own generator, seeded from the night's seed: never the same clip twice running on a level (a level with one clip repeats it; a level with none plays nothing, which was a setup problem at start).
  - Each drawn frame: `mix_now(listener: Transform3D)` with the viewport's current camera (the engine's own listener). It sets each sounding slot's shelf gain and low-pass, and each playing player's `volume_db`, and keeps `listener` as the last one known.
  - The mix at a `CRY_STARTED` uses the viewport's current camera when there is one, else the last listener `mix_now()` was given (before any: at the origin, facing −Z). So a slot never starts a clip on the last cry's shelf, and a headless test with no camera can still check it.
  - On `WARNING_ENDED`: both players of that slot stop.
  - Faults, each skipped with nothing played: `sound.unknown_slot` (a slot outside 1 to 4), `sound.unknown_dead` (a `CRY_STARTED` whose dead is not in `sim.dead`), `sound.no_row` (its `sound` is not in the table), `sound.bad_slot` (the routing refused).
- **D14. The table's first rows.** `watch/content/sound_cues.gd` (`class_name SoundCues`), rows `[sound id, clips, bus, cue id, cue class]`:
  - `&"cry_below"`, `"cries/below"`, `&"Below"`, `&"ropes_shake"`, `POINTER`;
  - `&"cry_above"`, `"cries/above"`, `&"Above"`, `&"fog_swirls"`, `POINTER`;
  - `&"cry_inside"`, `"cries/inside"`, `&"Inside"`, `&"dust_falls"`, `POINTER`.
  - `NightTypes.Cue { POINTER }` arrives for the class column, with the one value these rows use: `night_types.gd` adds no value before a rule needs it, and the other four classes of the architecture come with their first rows. Nothing draws a cue until story 2.7; `CueRules` is 2.7's.
  - `SoundCues.has(id)`, `SoundCues.row(id)`, `SoundCues.ids()`. Bus names are written as literals there (`content/` names nothing in `sound/`); a test checks each is in `SoundConstants.BUS_ORDER`.
- **D15. The two show-me setups.** Both are nights (`ShowSetups.NIGHT`) built from `WarningStart`s with start ticks (R10).
  - `cry_turn`: the warden mid section 4 (along 17.5) facing the far pier. A Grappler's warning under the left rail of section 3 (5 m ahead, 2.5 m to the left), first on tick 30, then every 390 ticks (6.5 s), 40 times (about 4 min 20 s; then silence). **The same whisper clip every time:** the debug tools pin the level below to its first clip for this setup (`CryAudio.pin_first_clip(level)`), because "duller behind" cannot be judged across four different voices. R1 still holds everywhere else.
  - `cry_rooms`: the warden mid section 2 (along 7.5) facing the far pier, all three places ahead, so the rear shadow does not colour the rooms. In turn, the first on tick 30: a whisper under the left rail of section 1, 510 ticks later a shriek over section 1, 420 ticks later a sob from the far pier, 420 ticks later the whisper again; 12 rounds of 1350 ticks (about 4.5 min). The quiet after a whisper is 4.2 s (story 2.1 measured the cave's echo 26.7 to 37.5 dB under the clip at 4 s). At most three slots are held at once.
  - **A variance from the epics' wording:** the pier is 7.5 m along from the warden and the other two 5 m, not "the same distance". All three ahead matters more for judging the rooms, and distance changes nothing until story 2.3. From 2.3 on the sob is 1.5 dB quieter here; 2.3's own setup judges distance.
- **D16. CI plays a cry in a smoke run.** A step runs `--show=cry_turn --trace --frames=240` and fails unless the output has a `CRY_STARTED` line and no bad line. It proves on every commit that a night can leave while a cry sounds. The first whisper is on tick 30 (0.5 s) and a headless frame took 6.9 ms when story 2.1 measured it, so 240 frames are about 1.6 s; say so in the step's comment. On a machine fast enough to finish 240 frames in under 0.5 s the step fails in plain sight, never passes wrongly.
- **D17. The loudness table is checked, not expected to change.** The trial measured all 13 clips with a stereo effect on Master at 1: each within 0.05 LU of the committed table, the same target (−19.4 LUFS) and spread. Run `--write`, then `--verify` three times (the rule after any sound-setting change). If `--write` changes no number, nothing is committed for it. The compare page's copied "before" table (DW-65) therefore stays right, and the page's code is not touched here.

## Tasks / Subtasks

Build order (AD-46): the failing tests first, then constants, state, shapes (the cry's place, which the events' `along` needs), the tick-order step, the rules and their events, the table; only then the audio node; then the bot path and the show-me setups. T2 and T3 stand alone and come first (D2).

- [x] **T0. Baseline** (all ACs)
  - [x] `pgrep -fa "ci.sh|run_tests|godot"` first: never two engines on this tree. (Another project on this server also runs Godot; leave its processes alone.)
  - [x] Run `tools/ci.sh` on the untouched tree, in the background (about 7.5 min). Record in the Debug Log: tests, expected, `--start` values, show-me setups, the loudness spread, the time.
- [x] **T1. Failing tests first** (all ACs). The tests are listed under "Tests" below, with their spec values written out. Write all of them now, those of T2 and T3 included. Run them from a scratch runner, see them fail or not load, and record that.
- [x] **T2. The way out** (D1; DW-63)
  - [x] `EngineGlobals.QUIET_BEFORE_QUIT_S` 0.3, with a `##` comment citing DW-63 and the trial.
  - [x] `LaunchOptions`: `Kind.COUNT` (a whole number of 1 or more, read like `INT` and refused under 1) and the row `--frames` (field `frames`, 0 when not given, no given flag); a bad value is `launch.frames`. `misplaced()` covers it by itself (it reads the table).
  - [x] `Main`: `leave(code)`, `is_leaving()`, the frame count in `_process()`, `auto_accept_quit` and the close request (D1). Two pure statics carry the judgement so tests reach it without waiting or quitting: `quit_due(left_at_ms: int, now_ms: int) -> bool` and `frames_up(drawn: int, wanted: int) -> bool` (never when `wanted` is 0). The one line that calls `get_tree().quit()` is reached only by real runs, as `_ready()`'s side effects are today. Keep `choose()`, `start_sound()` and `_open()` as they are. `--show=list` still quits straight from `_ready()`.
  - [x] `tools/ci.sh`: a `smoke_game()` beside `smoke()`, as D1 says; the game's main-scene run, each `--start` run, each show-me run and the traced night go through it. The ear test's run, the list and the bad-switch run keep `--quit-after 120`. Update the file's header comment.
  - [x] Prove it once for real, before any cry code exists: in a scratch copy of `game/`, give the cry gallery no opening quiet, run it 20 times with `--show=cry_gallery --frames=60`, and count the runs with a leak line (expect 0 of 20; with `--quit-after 60` in place of `--frames`, expect most of 20). Record both counts.
  - [x] The window's close, for real: in the same scratch copy, add a few lines that, on frame 60 while the clip sounds, send the root `NOTIFICATION_WM_CLOSE_REQUEST` (`get_tree().root.propagate_notification()`) and emit the root window's `close_requested` signal, which is what a real close does. Run it 20 times with no `--frames`: every run ends by itself with exit 0 and no leak line (the trial's stand-in for `Main` did so 10 times of 10). Then a control of 10 runs with `auto_accept_quit` left `true`: most leak (9 of 10 in the trial), which shows the setting is what the path rests on. A headless run has no real close button; Sonlm's closing of the window after M1 is the last proof.
- [x] **T3. The stereo effect and its tool** (AC 6; D4, D5, D6)
  - [x] `sound_constants.gd`: `Stereo`, `STEREO_PAN_PULLOUT`, `MASTER_TIME_PULLOUT_MS` 0.0, `MASTER_SURROUND` 0.0, `MASTER_EFFECTS` (one `AudioEffectStereoEnhance`, every property written), and `effects_of(MASTER)` returning it. Each constant with its `##` line citing AD-18.
  - [x] `watch_bus_layout.tres`: one `AudioEffectStereoEnhance` sub-resource of its own on bus 0, written by hand (no `uid` invented; `load_steps` is not needed in format 3 resources as this file has them).
  - [x] `SoundSetup.set_stereo(mode) -> String`: writes `pan_pullout` on Master's effect 0; a `sound.effect_missing` line when Master has no such effect. `install()` ends in `NORMAL` (the constants do that already).
  - [x] `game/tools/measure_watch_stereo.gd` (`extends SceneTree`), modelled on `measure_watch_loudness.gd`: `EngineGlobals.apply()` and fail on any problem; the capture added to Master after the stereo effect; waits counted in frames of the mix (the loudness tool's `_frames_arrive()` pattern, copied, not shared); each case of D6 measured over 1.0 s inside the clip; one line printed per case (`L`, `R`, the difference, pass or FAIL) and a last line `stereo: ok` or the failures; exit 0 or 1. It takes no switch; a switch typed before `--` or any unknown one is exit 1, as in the loudness tool. It leaves through a 0.3 s wait after its last `stop()`.
  - [x] Pure, static, tested without playback: `channel_db(frames: PackedVector2Array) -> Vector2`, `passes(mode, near_db, far_db) -> bool`, `heard(db) -> bool`.
  - [x] `tools/ci.sh`: a step `stereo check (swap and mono)` after the loudness check: non-zero exit or a bad line fails; print `ok`. Record how long it takes (aim: under 45 s).
  - [x] Run the loudness tool: `--write`, then `--verify` three times (D17). Record every number that moved, or that none did.
- [x] **T4. The sim: kinds, places, events** (AC 1, 2; D7 to D11)
  - [x] `NightTypes`: `DeadKind`, `Pier`, `Cue`, `dead_kind_id()`. Update the top comment.
  - [x] `SpanGeometry`: `CRY_BELOW_DROP`, `CRY_ABOVE_RISE`, `cry_place()`, `cry_along()` (D8). No literal 6 or 30. Before `DeadRules`: the events' `along` comes from `cry_along()`.
  - [x] `NightEvent`: the three kinds with their `Fields:` comments; the comments of `level` and `dead_kind`.
  - [x] `sim/dead_constants.gd` (`DeadConstants`): `GRAPPLER_WARNING_S` 6.0, `DIVER_WARNING_S` 8.0, `NEST_WARNING_S` 40.0, each citing GDD Game Mechanics 1 (warnings). `NightTicks`: `grappler_warning`, `diver_warning`, `nest_warning`.
  - [x] `sim/voice_constants.gd`, `sim/voice_state.gd`, `sim/voice_rules.gd` (D9).
  - [x] `sim/warning_start.gd`; `StartState.warnings`; `sim/dead_state.gd` (`DeadState`: `id`, `kind`, `phase` with `enum Phase { WARNING }`, `ticks_left`, `began`, `section`, `side`, `pier`, `slot`, and `values()` for the checksum).
  - [x] `NightSim`: `dead: Array[DeadState]`, `voices`, the pending entries, `next_dead_id`, `dead_by_id(id) -> DeadState` (null when gone); `_apply_start()` checks and keeps the entries (D7); steps 5 and 6 (D10); the checksum takes the dead, the slots, the pending entries and the next id. Update the comments of steps 5, 6 and 12.
  - [x] `sim/dead_rules.gd` (`DeadRules`): `level_of()`, `cry_sound()`, `warning_ticks(kind, ticks)`, `start_due(sim)`, `tick(sim)`. One file for all three kinds: until story 2.4 a warning is one countdown, and the per-kind rule scripts of the architecture arrive with the sequences that differ.
  - [x] `watch/debug/trace.gd`: the lines of D11 (who is `<kind id>#<dead id>`).
- [x] **T5. The table** (AC 5; D14): `watch/content/sound_cues.gd`.
- [x] **T6. `CryMix`** (AC 3; D12): `SoundConstants.REAR_SHADOW_TREBLE_DB` −10.0 and `REAR_SHADOW_VOLUME_DB` −2.0 (GDD Game Mechanics 1; IN-19), then `watch/sound/cry_mix.gd`. Copy the two formulas; name nothing in `scripts/`.
- [x] **T7. `CryAudio` and the night** (AC 4, 8; D13)
  - [x] `watch/sound/cry_audio.gd` (`class_name CryAudio`, `extends Node3D`): `setup(cries: WatchCryLibrary, night_seed: int, faults: WatchFaults)`, `on_tick(events, sim)`, `mix_now(listener)`, `pin_first_clip(level)` (D15), and for tests `players_of(slot) -> Array[AudioStreamPlayer3D]` and `clip_of(player) -> String`.
  - [x] `night.gd`: make it in `setup()` after the hands (`name = "CryAudio"`), hand it `_session.cries`, `setup()`'s own `night_seed` and `_faults`, register its `on_tick`, and add `cry_audio() -> CryAudio`. The scene file does not change (AD-62).
  - [x] Steps 1 to 7 of the build order pass before this task starts.
- [x] **T8. The bot path** (AC 7): `NightBot.cries`, added to `paths()`. Its `StartState` is built from the def's own section count (it runs on 6 and on 4 sections), with `a` = section 2 and `b` = the last section but one. Six warnings, in this list order:

  | Kind | Place | Starts on tick | Ends on tick |
  |---|---|---|---|
  | Grappler | `a`, left rail | 30 | 390 |
  | Diver | over `b` | 90 | 570 |
  | Nest | far pier | 150 | 2550 |
  | Grappler | `b`, right rail | 420 | 780 |
  | Nest | town pier | 600 | 3000 |
  | Diver | over `a` | 700 | 1180 |

  - [x] Four are held at once from tick 700 to 780 (both nests, the second Grappler, the second Diver) and never five, so no `voice.no_slot`: any fault fails a bot night. The path runs 3060 ticks, so every warning ends. Meanwhile the bot walks toward the far pier and back and turns its view every tick.
  - [x] `test_bot_nights.gd` checks on every tick: no two of `sim.dead` have the same `slot`, each one's slot names its id in `sim.voices`, and no slot of `sim.voices` names a dead that is gone; each `CRY_STARTED` slot is 1 to `SoundConstants.CRY_SLOTS.size()`; each event's `sound`, when set, has a row; each `WARNING_ENDED` comes exactly its length after its `WARNING_STARTED`. The three new kinds join the coverage test by being produced.
  - [x] The harness runs every path on seeds 1 to 20, on 6 and on 4 sections, and again for the coverage and same-seed tests: about 62 runs of this path. Time `test_bot_nights.gd` before and after from the scratch runner and record what the path added.
- [x] **T9. The show-me setups** (AC 9; D15, D16)
  - [x] `ShowSetups`: `cry_turn` and `cry_rooms`, each row naming its check ("M1 of story 2.2", "M2 of story 2.2").
  - [x] `DebugTools.prepare_night(night: Node, show_name: StringName)`: for `cry_turn` it calls `pin_first_clip(NightTypes.Level.BELOW)` on `night.cry_audio()` (the debug tools need no library for it); for any other name it does nothing. `Main.add_debug_parts()` calls it by name (`debug.call(&"prepare_night", night, options.show)`), never by type.
  - [x] `tools/ci.sh`: the step of D16.
- [x] **T10. Docs**
  - [x] `game/WATCH.md`: the two setups in the form Sonlm uses (*Debug > Customize Run Instances > Main Run Args*: `-- --show=cry_turn`, `-- --show=cry_rooms`), what to listen for, and that closing the window takes a third of a second now; `--frames` in the launch-switch table; the stereo tool and the new CI steps; in "Sound: the cries", how a cry is mixed.
  - [x] `_bmad-output/project-context.md`: the DW-63 rule rewritten (leave through `Main.leave()`; `--frames`, never `--quit-after`, for a run of the game that may play sound); Sound (`CryMix`, `CryAudio`, two players per slot, the shelf's 40 × log10, the stereo effect and `set_stereo()`); the sim (the dead, slots, `WarningStart`, where they tick); "Last Updated".
  - [x] The two standing instructions for a render: `_bmad/custom/gds-dev-story.toml` (`on_complete`, step 1) gives `--quit-after <frames>`, and the memory note `end-of-story-chores-automatic` (with its copy in `.claude/memory-notes/`) gives its scripted render no end at all. In each: a render of the game ends with `--frames=<n>` among the switches after `--`; `--quit-after` stays for the ear test. Until they are changed, this story overrides them for T12.
  - [x] `_bmad-output/implementation-artifacts/deferred-work.md`: DW-63 `status: done` with the date, the commit and the measured counts; DW-62 gains the wording owed (see "Wording owed").
- [x] **T11. Undo each rule** (project-context.md, Testing Rules). In copies of `game/` in the scratchpad, each with its own `XDG_DATA_HOME`, break one thing at a time from a script and run the named test files. The list is under "Undo list". Fix every survivor. Write "undone N, caught N" in the Debug Log. Run it again on whatever a late task changes.
- [x] **T12. Measured checks, then `tools/ci.sh`** on the final tree (background), then the end-of-story chores of `_bmad/custom/gds-dev-story.toml`.
  - [x] Render `cry_turn` on a virtual display with its sound track, the view turned through a full circle by a scratch `SceneTree` script (run with `-s`, outside the project) that opens `res://watch/main.tscn` itself with `change_scene_to_file()` and feeds `InputEventMouseMotion` through `Input.parse_input_event()`, with both `relative` and `screen_relative` set: the warden reads `screen_relative`, and only while the mouse is captured, which `Main` asks for as it opens the night (2513 pixels at 0.0025 rad a pixel is one turn; spread over 20 s). End the run with `-- --frames=<n>`, not `--quit-after`. From `frame.wav`, record: left minus right in dB against the yaw (expect the left louder facing the far pier, the right louder facing the town, equal twice); the level above 2 kHz and the overall level, facing the cry against facing away, on the one pinned clip.
  - [x] Render the same turn from a scratch copy with `REAR_SHADOW_TREBLE_DB` and `REAR_SHADOW_VOLUME_DB` at 0, and record the difference between the two tracks at each yaw: that difference is the shadow. Do not expect a clean 10 dB and 2 dB in either track alone: the whisper also passes `Below`'s 2500 Hz low-pass and its long echo after the shelf, and the view never stops turning. The exact cuts are held by `test_cry_mix.gd` and `test_cry_audio.gd`; this render shows that they reach the mix and follow the head.
  - [x] Render `cry_rooms` for one round and record each cry's start time and level from the track.
  - [x] These are measurements. M1, M2 and M3 are sound: list them as NOT verified.

## Dev Notes

### What this story is

The first cry in a night. The sim gets the dead in their warning phase, the slot table and three events. Outside it, a pure mixer and one audio node turn a `CRY_STARTED` into a clip that sits at its place while the warden turns. Master gets the one effect that will give mono and the left/right swap, with a tool that measures it. And `Main` learns to leave without cutting a sound short, which every later sound story relies on.

Out of scope: the distance loss (2.3); the rest of each warning and the tune (2.4); the limit, the spacing, the waiting, the timetable and the wind (2.5); the ally (2.6); the lantern and any drawn cue (2.7); any setting or screen (2.9). Nothing arrives when a warning ends (epic 3).

### Trial results (scratch scripts in a copy of `game/`, 2026-12-02, Godot 4.7.2 headless, Dummy audio driver, 44100 Hz)

Nothing here was heard. Each number is from an `AudioEffectCapture` on Master, after an `AudioEffectStereoEnhance` added before it.

- **The swap and mono work exactly (AD-18).** Left and right levels in dB:

  | Source | `pan_pullout` 1 | −1 | 0 |
  |---|---|---|---|
  | Left-only tone, plain player on `Screens` | −15.05 / −120.00 | −120.00 / −15.05 | −21.07 / −21.07 |
  | Cry player 90° left, plain bus | −18.94 / −120.00 | −120.00 / −18.94 | −24.96 / −24.96 |
  | The same through `CrySlot1` and `Above` | −22.60 / −120.00 | −120.00 / −22.60 | −28.49 / −28.49 |
  | Through `Inside` | −19.67 / −120.00 | −120.00 / −19.67 | −25.69 / −25.69 |
  | Through `Below` (the long echo) | −18.51 / −120.00 | −120.00 / −18.51 | −24.53 / −24.53 |
  | Cry player 45° left, plain bus | −19.63 / −27.28 | −27.28 / −19.63 | −22.64 / −22.64 |
  | Cry player straight ahead | −21.95 / −21.95 | the same | the same |

  −120 dB is the floor of the measurement (silence). The reverbs do not leak from one channel to the other.
- **A cry square to one side is on one channel only.** So AC 6's 20 dB is met by a real cry player, with about 100 dB to spare.
- **Height does not pan.** 90° left measured the same 3 m up, level and 3 m down. 135° (behind left) measured the same as 45° (ahead left): panning gives no front or back, which is what the rear shadow is for.
- **In mono a cry at the side is 3 dB quieter than the same cry ahead** (−24.96 against −21.95 on each channel): the fold halves a one-sided signal. In stereo the two have the same power. This is DW-66, for story 8.12 (the Mono setting); nothing changes here.
- **Engine facts printed:** `AudioEffectStereoEnhance` has `pan_pullout` (default 1.0), `time_pullout_ms` (0.0) and `surround` (0.0). The editor's range for `pan_pullout` is 0 to 4, but the setter takes −1. `AudioStreamPlayer3D.max_polyphony` defaults to 1.
- **The stereo effect at 1 does not change the loudness table.** The loudness tool, with the effect added on Master, measured every clip within 0.05 LU of the committed `measured_lufs`; target −19.4 LUFS and spread 17.53 LU, as committed.
- **Quitting while a cry sounds (DW-63).** Runs that logged the two leak lines:

  | How the run ended | Leaked |
  |---|---|
  | The engine's `--quit-after 60` | 10 of 10 |
  | `get_tree().quit()` while playing | 10 of 10 |
  | Free the screen, then 0, 1, 2, 3, 5 frames, quit | 10, 8, 9, 6, 1 of 10 |
  | Free the screen, 10 frames, quit | 0 of 10 |
  | Stop the player only, 10 frames, quit | 1 of 10 |
  | Free the screen, 50 ms, quit (8 busy loops running) | 9 of 20 |
  | Free the screen, 100, 200, 300, 500 ms, quit (loaded) | 0 of 20 each |
  | Stop only, 200 or 500 ms, quit (loaded) | 0 of 20 each |
  | Free, block 100 or 300 ms in the same frame, quit (loaded) | 0 of 10 each |
  | A close request with `auto_accept_quit` true (the engine quits at once) | 9 of 10 |
  | A close request with `auto_accept_quit` false: free the screen, 300 ms, quit | 0 of 10 |

  So it is real time that matters, not frames, and a wait of 100 ms held 20 times out of 20 under a load average of 12 on 8 cores.
- **A test that plays a clip and exits is safe.** A `SceneTree` script that started a clip and quit in the same call (the runner's shape: no frame passes) logged nothing in 10 of 10 runs, with the player freed, stopped or left playing. The test runner needs no change.

### Current state of the files this story changes (read 2026-12-02 at `8e980d1`)

- `watch/sim/night_sim.gd`: 13 steps as `Callable`s. `_step_clock()` emits `NIGHT_STARTED` on tick 0 and nothing else. `_step_dead()` calls `SpanRules.take_lifts(self)` only. `_step_voices_and_ally()` is empty. `_apply_start()` handles planks, rails, fallen sections, weights and lifts, each bad entry a `span.bad_start` fault. `checksum()` hashes the tick, the generator's state, the view, the Holds option, the warden, the part counts, the hands and the span's load facts. Keep all of it; add to it.
- `watch/sim/night_types.gd`: `Level`, `Side`, `Part`, `HandInput`, `Reason`, `HandAction`, `Option`, `Holds`, `level_id()`. Its top comment says `DeadKind` and `Cue` arrive with the stories that use them: this one.
- `watch/sim/night_event.gd`: 19 kinds, each with a `## ... Fields: a, b.` comment that `test_night_sim.gd`'s `_test_event_fields_match_comments` reads from the source. `level` and `dead_kind` are `int`, −1 for none; `slot` 0 for none; `sound` empty.
- `watch/sim/start_state.gd`: `planks`, `stripped_rails`, `warden_along`, `weights`, `lifts`, `fallen`. Add `warnings`.
- `watch/sim/night_ticks.gd`: one `int` field per duration, set in `_init()` with `of(seconds)`.
- `watch/sim/span_geometry.gd`: `section_start(n)`, `section_end(n)`, `length()`, `world_z(along)`, `deck_box(section)`, `rail_box(section, side)`, `far_pier_box()`, `town_pier_box()`, `landing_box()`. The cry's place is built from these, never from numbers typed again.
- `watch/night/night.gd`: `setup(session, def, night_seed)` builds the sim, the span view, the warden and the hands, each registered with `add_consumer()`. It keeps `_session` (so `_session.cries`) and `_faults`; the seed is `setup()`'s argument (also `_sim.night_seed`), not a field. `_physics_process()` ticks and feeds the consumers.
- `watch/night/warden.gd`: the node turns by yaw, its `Camera3D` child by pitch; the camera is the scene's current one, so it is the engine's audio listener. `_process()` moves the node to the blended position. Not changed here: `CryAudio` reads the viewport's camera.
- `watch/sound/sound_constants.gd`: Master, `Cries` and the six plain buses have `NO_EFFECTS`; its comment says Master's stereo effect is this story's. `SLOT_EFFECTS` is the shelf (effect 0) then the low-pass (effect 1) on every cry slot. `REAR_SHADOW_CUTOFF_HZ` 2000, `SLOT_SHELF_NEUTRAL_GAIN` 1.0, `SLOT_LOW_PASS_NEUTRAL_HZ` 20500 are there already.
- `watch/sound/sound_setup.gd`: `install()`, `sends_leftward()`, `configure_cry_player()`, `route_slot()`. `install()` reports an effect on Master as `sound.effect_extra` today.
- `watch/sound/watch_cry_library.gd`: `clips_for(level)`, `stream_for(path)`, `gain_db(path)`, `has_gain(path)`, `level_of(path)`. It picks nothing; the choice is `CryAudio`'s.
- `watch/main.gd`: `_ready()`, `choose()` (static, tested), `start_sound()`, `_open()`, the four `_show_*()`, `add_debug_parts()` (static: the trace and the aim aid). No screen is ever freed today and nothing calls `quit()` except the `--show=list` path. `test_main_flow.gd` opens the real `main.tscn` on the runner's tree and calls `_open()` five times on one `Main`, so five screens are its children at once: `leave()` frees all of them.
- `watch/core/launch_options.gd`: `SWITCHES` is the one table (`--seed`, `--start`, `--trace`, `--show`); `Kind.INT` reads a whole number. `test_launch_options.gd`'s `_test_every_row_is_a_switch` walks the table.
- `watch/debug/show/show_setups.gd`: rows `[description, builder, screen]`; thirteen setups today. `watch/debug/debug_tools.gd`: `show_names`, `show_def`, `show_screen`, `print_show_list`, `make_trace`, `make_aim_aid`, `make_gallery`.
- `watch/debug/trace.gd`: `line()` is pure; who is `warden` for the warden's kinds, the event's `id` otherwise; `test_trace.gd` pins the format and checks the longest kind name fits the 17-wide column (`WARNING_STARTED` is 15).
- `watch/debug/bot/night_bot.gd`: `paths()` lists six paths, each `(def, seed, faults, each_tick) -> NightSim`, run by `test_bot_nights.gd` on 6 and on 4 sections. `test_bot_nights.gd` is the slowest test file by far, and its harness chooses the seeds (1 to 20), not the path: time it before and after from the scratch runner and say what the new path added (T8).
- `tools/ci.sh`: import, purity, print, tests, the loudness check, then `smoke()` (120 frames with `--quit-after`, failing on any `ERROR`, `SCRIPT ERROR`, `SHADER ERROR` or `WARNING` line) for the game, the ear test, each `--start` value, each listed show-me setup and a traced night.
- **Tests that pin what changes:** `test_sound_setup.gd` ("Master has no effect yet", lines 119 to 126: its loop over the buses with no effect must drop Master; "an effect on Master is extra too", line 367, needs no change: the effect it adds lands after the stereo effect and is still the one extra); `test_engine_globals.gd` and `test_main_flow.gd` (the layout installs with no problem); `test_show_setups.gd` (the list of names); `test_launch_options.gd` (the switches known). Change the test with the code, and say so in the record.
- **Comments that go stale, to correct (comment lines only):** `watch/debug/show/cry_gallery.gd` lines 21 to 24 (the opening quiet is there for `--quit-after`); `tools/measure_watch_loudness.gd` lines 138 to 139 ("the layout itself holds no effect on Master").
- **Not touched:** everything in `game/scripts/`, `game/scenes/`, `game/audio/cries/`, `default_bus_layout.tres`, `game/tools/measure_loudness.gd`; the cry clips and their `.import` files; the code of `watch/debug/show/cry_gallery.gd` and its "before" table; `export_presets.cfg`; `night.tscn`.

### The sim's part

- **Purity.** `watch/sim/` names nothing outside `watch/sim/`, `watch/content/` and `WatchFaults`. CI's grep does not know `SoundConstants` or `SoundCues`, so it cannot catch a slip: the sim's slot count is its own constant, and the sound ids are plain `StringName`s returned by `DeadRules.cry_sound()`. Tests tie both to the sound side.
- **State and events (AD-49).** `sim.dead` says which warnings exist; the three events say what just happened. `CryAudio` handles its events first and looks the dead up in state for the place.
- **Derived, never stored (AD-35):** a warning's level, its sound id, its place in the world, its place along the span. Stored: the kind, the place's three facts, the phase, the ticks left, the tick it began, the slot.
- **The countdown.** `tick()` skips a warning on the tick it began and counts it down on every later tick; at 0 it ends. Test the tick, not the mechanism: a Grappler's warning begun on tick 30 ends on tick 390, not 389 or 391.
- **Order within a tick:** two entries due on one tick start in list order and take slots 1 and 2 in that order.
- **Faults:** `dead.bad_start` (D7), `voice.no_slot` (D9), `voice.bad_slot` (a release of a slot outside 1 to 4 or one that is free: nothing changes).
- **DW-26 stays open.** No rule rolls `sim.rng` here (the clip is `CryAudio`'s own generator), so "a roll changes the events" is still story 2.10's.

### `CryMix` and `CryAudio`

- The flat angle is between the listener's flat facing and the flat line to the source. Left and right give the same amount: the shadow tells front from back, the engine's panning tells the side.
- Spec values for the tests, written out: straight ahead, gain 0 dB and treble 0 dB (shelf 1.0); square to a side, −1 dB and −5 dB (shelf 0.7499); straight behind, −2 dB and −10 dB (shelf 0.5623); 45° off, −0.2929 dB and −1.4645 dB; 135° off, −1.7071 dB and −8.5355 dB. With a clip gain of −7.4 dB, straight behind is −9.4 dB.
- `CryAudio`'s facing comes from the camera's `-global_basis.z`, flattened. With the view pitched 80° up or down the flat part is short but not zero; `rear_amount()` normalises it.
- `mix_now()` is called from `_process()` with `get_viewport().get_camera_3d().global_transform`. With no camera (a headless test) `_process()` mixes nothing and the test calls `mix_now()` itself. The one mix at a `CRY_STARTED` is D13's: the camera, else the last listener known.
- The table is read for one thing here: a `CRY_STARTED` whose `sound` has no row is not played. The clip's folder and the bus still come from the level (the library and `route_slot()`); a test holds that each cry row agrees with them.
- The players are children of `CryAudio`, which sits at the night scene's origin unturned, so a player's `position` is a world place.
- `SoundSetup.route_slot()` returns a line, not a fault: `CryAudio` reports it through the night's `WatchFaults`.
- When the night screen is freed the players go with it. `EngineGlobals.apply()` at the next night build puts every slot's send and filters back to rest (AD-51); `CryAudio` puts nothing back itself.
- A slot's two players: take the one that is not playing; if both are, take the one that started first and stop it (it cannot happen with 4.3 s clips 3.7 s apart, so no fault code for it).

### The way out (`Main.leave()`)

- `leave()` frees `Main`'s children with `queue_free()` (screen changes happen at the end of the frame, AD-51) and notes the time; `_process()` quits once `quit_due()` says `QUIET_BEFORE_QUIT_S` has passed.
- `--frames=N` counts from `Main`'s first `_process()`. It is not a debug-only switch: CI uses it on runs from source, and a playtest build may be smoke-run the same way.
- The tests reach the timing through the two statics and `is_leaving()`, so nothing waits for real and nothing quits the test runner. They do not prove the leak is gone: T2's 20 real runs and CI's cry step do.
- `--write-movie` renders (the end-of-story chores) of a setup that plays a cry: end them with `-- --frames=<n>` too. With `--quit-after` the two leak lines print at the end; they do not spoil the frames, but they are noise in the record.

### The stereo tool

- Its tone is made in code as an `AudioStreamWAV` (16-bit, stereo, 44100 Hz, one channel silent). No file is added, so DW-64 (how other sounds are imported) is not met in this story.
- Because the effect is the same sum on every sample, an echo still ringing from the last case is swapped or folded like the rest: no long wait between cases is needed. A short one (0.3 s of the mix) keeps the lines readable.
- The capture must be the last effect on Master, added in code by the tool, as the loudness tool adds its own.

### Tests (new files are one per system: `game/tests/watch/test_<system>.gd`)

Spec values are written out literally, with the GDD's value in a comment. They are never read from the constants under test. A test that installs the game's layout puts the default back in its `_after_all()`.

- **`test_dead.gd`** (extends `WatchTest`):
  - a Grappler placed at section 3, right, tick 30 (right, because left is the field's default and would pass unset): nothing before tick 30; on tick 30 `WARNING_STARTED` then `CRY_STARTED`, with dead id 1, kind, level below, section 3, side right, along 12.5 (on a 4-section def too), slot 1, sound `cry_below`; `WARNING_ENDED` on tick 390 (GDD: 6 s) and not on 389;
  - a Diver: level above, sound `cry_above`, ends 480 ticks after it starts (GDD: 8 s); a nest in each pier: level inside, sound `cry_inside`, section 0, along 0.0 for the far pier and 30.0 for the town pier (20.0 on four sections; the town pier is the one that catches an `along` left unset), ends 2400 ticks after (GDD: 40 s);
  - for every kind, the level and the sound are the kind's own, whatever the entry's other fields hold (a Diver built by hand with a pier and a side still shrieks above over its section, its events carry side left; a nest built by hand with section 99 is no fault and its events carry section 0);
  - after `WARNING_ENDED` the dead is gone from `sim.dead`, its slot is free, and 600 more ticks emit nothing (nothing arrives);
  - two entries on one tick: ids 1 and 2, slots 1 and 2, in list order;
  - each bad entry of D7, alone: one `dead.bad_start`, no event, the good entries beside it still start;
  - the same seed and inputs twice give the same events; the checksum differs between a night with a warning and one without, before, during and after it.
- **`test_voices.gd`** (extends `WatchTest`): the lowest free slot is given; a slot of a warning begun on T of N ticks reads held after tick T + N − 1 and free after tick T + N; a warning due on T + N does not get it and one due on T + N + 1 does; four overlapping warnings hold 1 to 4; a fifth is `voice.no_slot`, emits nothing and never starts later; a freed slot is given again; `VoiceConstants.CRY_SLOT_COUNT` is 4 and equals `SoundConstants.CRY_SLOTS.size()`; `release()` of slot 0, 5 or a free slot is `voice.bad_slot`.
- **`test_cry_mix.gd`** (extends `TestCase`): the values above, to 0.001; left and right the same; a source straight over and straight under gives no shadow; height changes nothing (a source 4 m up at 45° equals one level at 45°); a zero facing gives no shadow; the clip's gain is added; straight ahead is exactly the measured chain (the gain, 1.0, 20500 Hz); `shelf_gain_for_db(-12.0)` is 0.5012 (40 × log10); an empty `wounds` is taken.
- **`test_cry_audio.gd`** (extends `WatchTest`; the fake library of `tests/watch/fake_cries.gd`; the node added to `root` and freed):
  - eight players, two on each slot's bus, each set up as a cry player (no attenuation, filter 0 dB, no doppler, 24 dB, panning 1);
  - a `CRY_STARTED` on slot 2 at level inside: `CrySlot2` sends to `Inside`, one of its players plays a clip of `inside`, at `SpanGeometry.cry_place()` of that dead, and no other slot's send or player changed;
  - `mix_now()` with the listener facing the cry, side on and facing away: the slot's shelf gain is 1.0, 0.7499 and 0.5623 and the player's `volume_db` is the clip's gain plus 0, −1 and −2; the slot's low-pass stays 20500;
  - a slot left with its shelf at 0.5623 (a cry faced away from), its warning ended, then a new `CRY_STARTED` in that slot with the last listener facing the new cry: the shelf reads 1.0 straight after `on_tick()`, before any `mix_now()`;
  - a second `CRY_STARTED` on the same slot: both players play, the first was not cut;
  - `WARNING_ENDED`: both players of that slot are stopped, and after a whole fed night no player is playing in a slot `sim.voices` says is free;
  - 200 cries on one level: never the same clip twice running, every clip used, the same seed gives the same order and another seed another; a level with one clip repeats it; a level with none plays nothing and reports nothing;
  - `pin_first_clip()`: that level plays its first clip (in file-name order) every time; the other levels are not changed;
  - `sound.unknown_slot` (slot 0 and 5), `sound.unknown_dead`, `sound.no_row` (a made-up sound id), `sound.bad_slot` (the game's layout not installed): each reported once, skipped, nothing plays;
  - `CryAudio` writes no bus volume: every bus is at 0 dB after a fed night.
- **`test_sound_cues.gd`** (extends `TestCase`): no row has an empty sound id, cue id or bus; no sound id twice; every bus is in `SoundConstants.BUS_ORDER`; every class is a `NightTypes.Cue`; `DeadRules.cry_sound()` of every `NightTypes.Level` has a row, and its row's clips folder and bus are that level's (`cries/<level id>`, `SoundConstants.LEVEL_BUSES`); a made-up id has none.
- **`test_measure_watch_stereo.gd`** (extends `TestCase`; preloads the tool for its static functions): `passes(NORMAL, …)` at 20.0 and not at 19.9; `passes(SWAPPED, …)` at 20.0 the other way and not at 19.9; `passes(MONO, …)` at 0.5 and not at 0.6; `heard()` at −60.0 and not at −60.1; `channel_db()` of a known buffer.
- **Changed test files:**
  - `test_sound_setup.gd`: Master holds one `AudioEffectStereoEnhance` with `pan_pullout` 1.0, `time_pullout_ms` 0.0, `surround` 0.0; the constant wins over the file for it; `set_stereo()` writes 1.0, 0.0 and −1.0 and `install()` puts 1.0 back; a layout with no effect on Master gives `sound.effect_missing`; the loop over the buses with no effect no longer names Master.
  - `test_span_geometry.gd`: `cry_place()` and `cry_along()` for each level on a 6-section and a 4-section def (below section 3 left on six sections: x on the left rail's line, y −2.0, along 12.5; above: x 0, y 4.0; inside: each pier's box centre, along 0.0 and 30.0, and 20.0 on four sections).
  - `test_night_sim.gd`: the fields test covers the three kinds; the checksum covers the dead, the slots and the pending entries.
  - `test_trace.gd`: the five lines of D11.
  - `test_launch_options.gd`: `--frames=120` gives 120 and no switch gives 0; `--frames=0`, `--frames=-3`, `--frames=x` and `--frames` alone are `launch.frames`; misplaced.
  - `test_main_flow.gd`: `quit_due()` is false at 299 ms and true at 300 (D1: 0.3 s); `frames_up()` is false at 119 of 120, true at 120, and never true for 0 wanted; on the real `Main`, `leave()` queues every screen it opened for freeing and `is_leaving()` turns true, and a second `leave()` changes nothing; `NOTIFICATION_WM_CLOSE_REQUEST` sent to it starts leaving; the tree's `auto_accept_quit` is false while `Main` is in the tree and true again once it is out.
  - `test_show_setups.gd`: the two rows, their defs (the warden's place, the entries' kinds, places and ticks written out), their screen.
  - `test_bot_nights.gd`: T8's checks.
- **Not testable headless:** that a cry is heard at its place, that it is duller behind, that the rooms sound as described, on headphones and on speakers. Those are M1 to M3.

### Undo list (T11; at least one test must go red for each)

- **The way out:** the wait's length; `leave()` without freeing the screens; the second-call guard; `frames_up()` with 0 wanted; `Kind.COUNT` taking 0; the close request not handled; `auto_accept_quit` not put back.
- **The stereo effect:** each of its three constants; `set_stereo()`'s three values (swap two of them); `install()` not ending in `NORMAL`; each pass mark and the −60 dB guard, and `≥` turned into `>`.
- **The sim:** each warning length; the level of each kind; the sound id of each level; the order `WARNING_STARTED` then `CRY_STARTED`; counting on the tick it began (ends one tick early); the slot not held, not freed, freed a tick early; lowest free turned into any free; `voice.no_slot` turned into a silent start; each `dead.bad_start` check; each event field of D11 left unset; the dead left in `sim.dead` after its end; each addition to the checksum; `dead_by_id()` for a dead that is gone.
- **Shapes and the table:** each height; the rail's side; the pier chosen; `cry_along` for each level; each row's five columns.
- **`CryMix`:** each of the two cuts; `(1 − cos θ) / 2` turned into `θ / π`; the 40 turned into 20; the clip's gain not added; height counted; the over-or-under case.
- **`CryAudio`:** the routing; the bus of a player; one player per slot; the clip rule (allow a repeat; always the first clip; the seed not used); the place; the mix not run at the start; the shelf, the volume and the low-pass each not written; the stop at `WARNING_ENDED`; each fault; `pin_first_clip()`.
- **The setups and the bot:** each entry's kind, place and tick; the pin missing from `cry_turn`; each of T8's checks (give the bot's check a wrong event or state by hand).

### Manual checks for Sonlm (each with its show-me setup)

- **M1** (Main Run Args `-- --show=cry_turn`): a whisper repeats from under the left rail, a section ahead. Turn slowly through a full circle, more than once. Does it stay where it is as the head turns? Is it duller when it is behind?
- **M2** (`-- --show=cry_rooms`): a whisper, a shriek and a sob in turn, all from ahead. Does above sound thin and open, inside muffled and close, below far off with a long echo?
- **M3:** M1 and M2 once on headphones and once on the laptop's speakers.
- The agent may render both setups and measure their sound tracks (T12). What is heard is NOT verified until Sonlm says so. Record Sonlm's words as given.

### Wording owed (goes into DW-62 in T10; no planning document is edited by this story)

- Architecture: AD-18 is proven by measurement and its fallback is not built; the Decision Summary's "the sound itself is unverified" and "AD-18 is unproven" no longer hold. `Main` owns quitting (`leave()`), a row for AD-51's table. `--frames` joins AD-31's launch switches, and unlike the others it is in every build. `DeadRules` emits `CRY_STARTED` for a warning's cry, with the slot `VoiceRules` gave, where the Audio Architecture names the voice allocator as the emitter. The System Location Mapping gains `voice_state`, `voice_constants`, `warning_start`; the Event System's `level` and `dead_kind` stay `int`. The per-kind rule scripts arrive in story 2.4, not here. `NightTypes.Pier` joins the shared enums.
- `epics.md`: story 2.3's first criterion (the cry's place) is met by story 2.2; `cry_rooms` has its three places ahead and not at one distance (D15).

### Project Structure Notes

- New in `game/watch/sim/`: `dead_constants.gd`, `dead_state.gd`, `dead_rules.gd`, `warning_start.gd`, `voice_constants.gd`, `voice_state.gd`, `voice_rules.gd`. New folder file `game/watch/content/sound_cues.gd` (the folder exists, with `ui_text.gd`). New in `game/watch/sound/`: `cry_mix.gd`, `cry_audio.gd`. New in `game/tools/`: `measure_watch_stereo.gd`.
- `class_name`s: `DeadConstants`, `DeadState`, `DeadRules`, `WarningStart`, `VoiceConstants`, `VoiceState`, `VoiceRules`, `SoundCues`, `CryMix`, `CryAudio`. None is an engine class or a bare word (AD-41). Run the import after adding them, and commit the `.uid` files.
- `watch/core/` stays the closed list of seven: the wait's constant goes into the existing `engine_globals.gd`, the switch into `launch_options.gd`.
- Variances from the architecture: the per-kind rule scripts wait for story 2.4 (one `dead_rules.gd` now); three sim files it does not name; `Main.leave()`. Each is in "Wording owed".

### Project Context Rules (the ones this story touches)

- Fully typed GDScript; `:=` only for `const X := preload(...)`. `##` on every script and every non-obvious member, saying why.
- Rule scripts are static: a pure query takes what it reads; a function that changes state takes `sim: NightSim` last, returns nothing and reports with `sim.emit()`. Only the sim changes night state. No `await`, timer or tween for anything a rule times.
- Time is whole ticks: constants in seconds with `_S`, turned into `sim.ticks` once. Begun on T and lasting N means done on T + N.
- A phase change emits exactly one event, from the function that makes it. Kinds are past tense, upper snake.
- Every number that is a rule of play or of sound is a named constant with a `##` line citing its GD-n, AD-n, IN-n or story decision, with a unit suffix. No literal 6 or 30 outside `night_defs.gd` and tests.
- A fault is `faults.report(&"system.what", detail)`; a setup problem is a returned line; no `assert`, no crash, no `print` in runtime code outside `watch/debug/`. Tools and tests may print.
- Set a situation up only through a `StartState`; never write a sim field from a test. Test seeded logic over many seeds.
- Bus values have one owner each: constants through `EngineGlobals.apply()`; a cry slot's send and filters through `CryAudio`; never a bus volume for loudness. A test changes a deep copy of a layout, never the loaded `.tres`.
- One kind of cry per level. Every clip plays at its measured gain. Players use `ATTENUATION_DISABLED`. No HRTF, no addon.
- `watch/debug/` is one-way: `Main` reaches it by `call`, never by name. The ear test is closed and the game uses nothing of it (the compare page's one exception stands until DW-65).
- Run CI and any commit touching `game/` in the background, one at a time (about 8 min). To run only some test files, use a scratch copy of the runner that takes its names from an environment variable. Never two engines on the real tree.
- Commit on `ear-test-prototype` and push it after the commit (never `main`, never `--no-verify`, never a force push). The repository is public.

### Previous story intelligence (story 2.1 and its code review)

- **Records say only what was measured.** Write levels, differences, counts and ticks. Never "sounds right", "pans correctly" or "is duller": those are Sonlm's.
- **Print engine facts before relying on them** (story 2.1 did, and so did this story's trials). Do not recall how an effect or a player behaves.
- **The undo pass finds tests that cannot fail** in every story so far. Story 2.1 ran 230 undone things from a script, five copies at a time, in about 6 minutes, and again after its last task.
- **The audio server keeps the layout's own effect objects.** `CryAudio` therefore changes the preloaded layout's shelf objects in place during a night; `apply()` writes the constants back. A test that compares against the loaded `.tres` after a night must install first.
- **The gallery's test shows how to test a playing node headless:** a `SubViewport` added to `root`, the node under it, `tick()` driven by hand, the whole port freed at the end. `player.playing` is true under the Dummy driver.
- **A wait loop of `while pgrep -f name` never ends** when the name is in the loop's own command line. Wait on the background task's notification.

### Git intelligence

The last five commits are story 2.1 (`39d5ff8` the pipeline, `6a54bd3` the re-cut, `7d4a1f3` records, `490f0d4` the review's fixes, `8e980d1` the compare page). Patterns to follow: `watch/sound/sound_setup.gd` (static, returns problem lines), `tools/measure_watch_loudness.gd` (a tool that waits on frames of the mix, with pure static judges tested apart), `watch/debug/show/show_setups.gd` (one row per setup), `watch/sim/hold_rules.gd` (a countdown that starts in an earlier step of its first tick). No library was added.

### Latest technical notes (Godot 4.7.2, pinned; no upgrade in this story)

- `AudioEffectStereoEnhance`: `pan_pullout`, `time_pullout_ms`, `surround`. With `pan_pullout` p each channel becomes the middle plus p times its distance from the middle, so 1 changes nothing, 0 gives the middle on both, −1 swaps them (measured, above).
- A 3D player's stereo pan depends only on the flat direction from the current `Camera3D`; a source square to one side is on that channel alone, and one 45° off is 7.7 dB apart.
- `AudioEffectHighShelfFilter.gain` is not a linear gain: the treble changes by 40 × log10(gain) dB.
- With `get_tree().auto_accept_quit` left `true`, a close request quits the tree at once (9 of 10 trial runs leaked while a cry sounded); set to `false`, the tree does not quit and the nodes still get `NOTIFICATION_WM_CLOSE_REQUEST`, on which the game leaves in its own time (0 of 10 leaked). Trialled headless by sending the notification and emitting the root window's `close_requested`; no real window was closed.
- The engine's `--quit-after N` gives a script no step it can use: it leaked in 10 runs of 10 here, and story 2.1 measured that stopping the player in `_exit_tree()` does not help.

### Decisions taken with Sonlm

Asked at the end of `gds-create-story`, 2026-12-02. Sonlm chose the recommended option each time:

- **D1, the way out (DW-63):** the game leaves cleanly itself: `Main` stops the sound, waits 0.3 s and quits; closing the window goes the same way; CI ends its runs through it with `--frames` and plays a real cry on every commit. Declined: every setup silent for its first 2 s (way (b)); CI ignoring the two leak lines (way (c)).
- **D2, the cut:** one story 2.2, with the way out and the stereo check as its first two task groups. Declined: 2.2a (the way out, the stereo effect and its tool) before 2.2.
- **D3, a warning until story 2.4:** its full length (6, 8 or 40 s) with only its first cry. Declined: a warning one clip long (4.3 s) for now.

Not asked, and open to being overruled: D4 to D17. The ones Sonlm would notice by ear or in a session are D15 (the same whisper clip every time in `cry_turn`; `cry_rooms` with all three places ahead and not at one distance) and D9 (a fifth warning at once is a fault until story 2.5).

### References

- `_bmad-output/planning-artifacts/gdds/gdd-3d_game-2026-11-19/epics.md`: Epic 2 (goal, in and out); "what the stories must cover" (A3, A4, A5, A8, A16; the elicitation note on 2.2's fallback; the party-mode note that warnings start through the `StartState` until 2.5); "Epic 2: story detail" (R1, R10; stories 2.2, 2.3, 2.4, 2.5 for the boundaries).
- `_bmad-output/planning-artifacts/gdds/gdd-3d_game-2026-11-19/gdd.md`: Game Mechanics 1 (level; direction and distance; warnings; room sound); Audio and Music (the three room sounds). `decision-log.md`: IN-6, IN-19, GD-7, GD-56, GD-57, GD-62, GD-66.
- `_bmad-output/game-architecture.md`: Audio Architecture; AD-5, AD-6, AD-7, AD-17, AD-18 and its record; Rule or consumer (AD-32); Time (AD-33); Order inside a tick (AD-34); Base facts (AD-35); Error Handling; Event System; the sound-and-cue table (AD-45); Communication and Entity Patterns (AD-49; variety without the sim's dice); State Patterns; Global engine state (AD-51); A feature's footprint (AD-46); Architectural Boundaries 1, 2, 4, 5; Debug Tools (AD-56, AD-61, AD-63).
- `_bmad-output/project-context.md`: Sound; the night is a simulation; Rules, time and randomness; Testing Rules; Platform (assets, the import).
- `_bmad-output/implementation-artifacts/deferred-work.md`: DW-63, DW-62, DW-64, DW-65, DW-26, DW-66. `2-1-cries-recut-and-remeasured.md`: D2, D6, D7; the Debug Log's engine facts; the review findings.
- Ear test sources read for the copies (never named by the game): `game/scripts/trial_plan.gd` (`rear_amount()`, `shelf_gain_for_db()`, the −10 and −2 dB), `game/scripts/ear_test.gd` (`update_rear_shadow()`).

## Dev Agent Record

### Agent Model Used

Claude Fable 5.2 (claude-fable-5-2), gds-dev-story.

### Debug Log References

- Agent start: 2026-12-02 22:17 +0700 (gds-dev-story). Baseline commit 396585f.
- T0 baseline (`tools/ci.sh` on the untouched tree, 2026-12-02 22:18 to 22:26): all checks passed. Tests 2535 passed, 0 failed, 70 expected; 2 `--start` values; 13 show-me setups; loudness spread 0.11 LU; 7 min 20 s. No other engine was on this tree (`pgrep` showed only another project's wait loop).
- T1 red (scratch runner, before any implementation): six new test files (`test_dead`, `test_voices`, `test_cry_mix`, `test_cry_audio`, `test_sound_cues`, `test_measure_watch_stereo`) and six changed ones (`test_sound_setup`, `test_span_geometry`, `test_night_sim`, `test_trace`, `test_main_flow`, `test_show_setups`) did not load (the classes, enums and functions they name did not exist); `test_launch_options` loaded and failed 2 checks (`--frames`); `test_bot_nights` did not load either (`NightBot.cries`). `test_bot_nights.gd` before the new path: 79 passed, 4 min 3 s.
- T2, the way out. `test_launch_options` 65 passed and `test_main_flow` 88 passed after it. Four real headless runs with `--frames=120` (the title, `--start=night`, `--show=cry_gallery`, `--start=planning`) each ended by themselves with exit 0 and no line in 1.7 to 1.9 s. The two proofs, in scratch copies of `game/` whose gallery has no opening quiet (so a clip sounds when each run ends), each copy with its own `XDG_DATA_HOME`: `--show=cry_gallery --frames=60`, 0 of 20 runs logged a leak line; `--quit-after 60 -- --show=cry_gallery`, 19 of 20; a close request on frame 60 with no `--frames` (the root sent `NOTIFICATION_WM_CLOSE_REQUEST` and its `close_requested` emitted, from `Main._process()`), 0 of 20, every run ending by itself with exit 0; the control with `auto_accept_quit` left `true`, 9 of 10 leaked. No real window was closed.
- T3, the stereo effect. Engine fact checked on the way: a constant dictionary can be typed by the enum (`Dictionary[Stereo, float]`), and `bus/0/effect/0/effect` in the layout file puts an effect on Master. The tool's first run FAILED one case of 18 and it was the tool's own order, not the effect: the hard-right cry through `Above` was measured straight after the hard-left cry through `Below`, and read L -29.32 dB, R -21.08 dB in the normal mode (8.25 dB between the channels): the cave's echo of the last case, still on the left. Moved before the hard-left cries (nothing is now measured after the cave), the same case read L -120.00, R -21.08 (98.92 dB), as hard left does. The Dev Notes' "no long wait between cases is needed" holds only while the next source is on the same side; the tool's header says so. Two full runs after the change: `stereo: ok`, 32.7 and 32.8 s each (aim: under 45 s). Tone: normal -15.05 / -120.00, swapped -120.00 / -15.05, mono -21.07 / -21.07 (and mirrored for the right). Cries hard left, normal: `Above` -21.07 / -120.00 (-100.55 and -97.95 on the right in the two runs: the last case's echo from the other side, 76 dB or more under), `Inside` -21.69 / -120.00, `Below` -22.12 / -120.00; swapped, the same numbers on the other channel within 1.3 dB (the clip's content differs between the two measured seconds); mono, the two channels equal to 0.00 dB in every case. D4 holds: the swap is exact and the fallback is not built. `test_sound_setup` 241 passed, `test_measure_watch_stereo` 33 passed.
- T3, the loudness table (D17): `--write` changed no number (the file is byte for byte the committed one: target -19.4 LUFS, spread before gains 17.53 LU), so nothing is committed for it; `--verify` three times: spread 0.11 LU each, exit 0 each.
- T4 to T9, green: the 13 new and changed test files of T1 pass from the scratch runner (1,197 checks in 38 s), with `test_engine_globals`, `test_cry_gallery`, `test_project_setup` and `test_measure_watch_loudness` beside them (1,489 in all). Three mistakes were in the new tests themselves and were corrected there, none in the rules: a hand-fed `CRY_STARTED` for the level above named a Grappler as its dead (so the pinned level below answered); the input actions were not registered before a night screen ticked; one test counted 8 events where the night it built has 9.
- T8, the bot path: `test_bot_nights.gd` 149 passed in 5 min 31 s, against 79 in 4 min 3 s before: the cries path (about 62 runs of 3,060 ticks), its reach test (6 runs) and the two per-tick checks on every path added 1 min 28 s. After that run the two per-tick checks were made cheaper (the warnings' lengths a constant; the slot check returns at once when nobody is among the dead and no slot is held), and `DeadRules.start_due()` and `tick()` return at once with nothing to start or count.
- T11, the undo pass (a script, 5 copies of `game/` at a time, each with its own `XDG_DATA_HOME`). First pass: undone 302, caught 297, in 7 min 35 s. The five survivors: one was aimed at the wrong test file (the bot path taken out of `paths()` is caught by the coverage test, not by `test_night_sim`); four were gaps in the new tests, closed there: the mono mark (a difference of 0.6 dB written as -24.4 and -25.0 is a hair over 0.6 as a float, so a mark of 0.6 still failed it: now also 0.6 and 0.0); `VoiceState.holder()` of a slot outside 1 to 4 was only asked with every slot free (now also with all four held); a Diver's side that is no `Side` at all was never tried (now a Diver, a nest and a Grappler each with such a value in a field they do not use: no fault, stored at rest); nothing looked at `sim.pending_warnings` after a start (now: one entry before, none after, the later one still waiting). Second pass, with 16 more things undone (the slot bounds, the makers of `WarningStart`, the first id, the `--frames` line's wording, slot 0 in `CryAudio`): undone 318, caught 318, in 10 min 19 s. Then the guards, which the first two passes had not undone. Two guarded a state that cannot happen and were taken out (`CryAudio._start()` asking `is_inside_tree()`: a consumer is only fed in the tree; `SoundSetup.set_stereo()` asking whether Master's index is 0 or more: Master is always bus 0). The others stay and a test now reaches each: a cry mixed while its slot's shelf or low-pass is not a filter, while the slot has one effect, and with the game's buses gone (the volume is still written, nothing is logged); the debug tools preparing a night that was never set up; and a level with no clip, which one more survivor showed was only half checked (taking the early return out still played nothing, because the engine ignores a player with no stream: the test now also holds that the slot is not mixed and no player is given a stream or a place). Third pass, on the final tree: **undone 330, caught 330**, in 8 min 59 s. Every catch is a failed check; none is a file that did not load. Five are caught by the suite's own check for engine and script errors, each a guard taken out in a test that reaches what it guards. Not in the pass, because only a real run reaches them: `Main._process()`'s line that quits, `_frames_wanted = options.frames`, and the stereo tool's playing and recording. CI's smoke runs (under `timeout 120`), its cry step and its stereo step hold those.
- T12, the renders (scratch copies of the final tree, each with its own `XDG_DATA_HOME`; `xvfb-run`, Forward+ on llvmpipe, `--write-movie` at 30 frames a second, 48,000 Hz sound track; ended with `-- --frames=<n>`; no ERROR, WARNING or leak line in any of the three logs). Nothing here was heard.
  - `cry_turn`, 59 s (`--frames=1770`, rendered in 5 min 10 s), the view turned by a scratch `SceneTree` script feeding `InputEventMouseMotion`: still for 0.5 s; two full circles to the right in 40 s (the story asks for one circle in 20 s: the same pace, twice, so each direction is passed in two different parts of the clip); then a cut to face the cry, held through the whisper of 46.0 s, and a cut to face straight away, held through the whisper of 52.5 s. The warden's yaw was logged on every frame; the trace shows a whisper every 6.5 s from 0.5 s.
  - Left minus right against the yaw (0.5 s windows inside the clips; yaw 0 faces the far pier, positive is turned left; the cry is 26.6° left of the far pier): facing the far pier, the left is 3.6 to 4.2 dB louder; turned right so the cry is square to the left (yaw -67°), the left is 15 to 19 dB louder; with the cry behind (yaw -153°, held), the two are within 1 dB (-0.67 to +0.96); turned so the cry is square to the right (yaw +113°), the right is 21 to 26 dB louder; facing the cry (yaw +26.6°, held), within 1.1 dB (-0.63 to +1.04). So in a full circle the two channels are within about 1 dB of each other twice: facing the cry and facing straight away from it.
  - The same turn rendered with `REAR_SHADOW_TREBLE_DB` and `REAR_SHADOW_VOLUME_DB` at 0 (the yaw logs of the two renders are the same on every frame). The shadow is the difference between the two tracks. In 0.5 s windows it follows (1 - cos θ) / 2 of the angle to the cry: 0.00 dB above 2 kHz and 0.00 dB overall facing the cry; -0.5 to -0.6 dB and -0.1 dB at 27° off; -3.6 to -4.9 dB and -0.8 to -1.0 dB at 76° to 84° off; -9.5 to -11.1 dB and -1.7 to -2.6 dB with the cry straight behind (the nine windows of the held whisper). On the one pinned clip over its whole 4.3 s: facing away against facing the cry, -9.60 dB above 2 kHz and -2.36 dB overall; with both cuts at 0 the two whispers measure the same to 0.01 dB (overall -18.92 dB, above 2 kHz -40.86 dB each). A reading, not measured apart: the overall dip is more than the volume's 2 dB because the shelf also takes level out of the whole.
  - `cry_rooms`, one round (24 s, `--frames=720`, rendered in 2 min 25 s): `CRY_STARTED` at 0.500 s (the whisper, slot 1), 9.000 s (the shriek, slot 1) and 16.000 s (the sob, slot 2), and the next whisper at 23.000 s; in the track, sound begins at 0.54 s, and after silence again at 16.09 s and 23.04 s (10 ms windows). Over each clip's 4.3 s: the whisper -19.20 dB overall (left 5.11 dB over right: its rail is to the left), the shriek -20.66 dB (left and right within 0.07 dB), the sob -19.69 dB (within 0.25 dB). The 0.3 s before the shriek read -52.12 dB: the cave's echo, 33 dB under the whisper, 3.9 to 4.2 s after it ended. These are plain RMS levels of the track, not LUFS; the 1 LU rule is held by the loudness tool.
- Final `tools/ci.sh` on the finished tree (2026-12-02, after the last test changes): all checks passed. Tests 3154 passed, 0 failed, 90 expected (baseline 2535 and 70); loudness spread 0.11 LU; the stereo check ok; 2 `--start` values; 15 show-me setups (13 before); the night that leaves while a cry sounds ok, with its `CRY_STARTED` line. 10 min 55 s, with the third undo pass running beside it for most of that (baseline 7 min 20 s on a quiet machine): the new steps are the stereo check (about 33 s), the cries path in the bot nights (about 1.5 min), two more show-me smoke runs and the cry step. An earlier full run, before the last test changes, also passed (3131 tests, 10 min 56 s, also under load).

### Completion Notes List

- Ultimate context engine analysis completed - comprehensive developer guide created (gds-create-story, 2026-12-02).
- **What was built (2026-12-02, gds-dev-story).** The first cry in a night. A `StartState` entry (`WarningStart`) starts one of the dead in its warning phase on its tick: `WARNING_STARTED`, then `CRY_STARTED` with the cry slot it took; the warning holds the slot for its full length (6, 8 or 40 s) and ends with `WARNING_ENDED` on tick T + N; nothing arrives. The level is the kind's own and the sound the level's own, so no kind can start at another level (AC 1, 2). `CryMix` is the pure mixer with the ear test's rear shadow (AC 3). `CryAudio` plays each cry in its slot, at its place, two players a slot, never the same clip twice running on a level, mixed every frame from the camera, stopped at `WARNING_ENDED` (AC 4, 8). `SoundCues` is the sound-and-cue table with its first three rows (AC 5). Master holds the one stereo effect; `tools/measure_watch_stereo.gd` measures the swap and mono through the game's buses and CI runs it (AC 6). The `cries` bot path and two per-tick checks on every bot night hold the slots (AC 7). `Main.leave()`, `--frames=N` and the close request settle DW-63 (D1). Two show-me setups, `cry_turn` and `cry_rooms` (AC 9).
- **AC 6's fallback is not built (D4).** The swap measured exact on every run: a hard-left source comes out on the right alone, mono gives two equal channels. One case failed on the tool's first run and the cause was the tool's own order (the cave's echo of the case before it, on the other side); the Debug Log has the numbers. Nothing was put to Sonlm because nothing about the effect failed. The Dev Notes' line "no long wait between cases is needed" is true only while the next source is on the same side.
- **Readings taken while building, each open to being overruled:**
  - `NightSim.checksum_values()` is new: `checksum()` hashes it. The slot table follows from the dead in this story (each of the dead stores its slot), so no test could show the table in the checksum through ticks; one now reads the values hashed.
  - `SoundConstants.MASTER_PAN_PULLOUT` (1.0) is the effect's value at rest, beside `STEREO_PAN_PULLOUT`'s three.
  - Helpers the story did not name: `DeadRules.start_problem()` and `at_rest()` (D7's checks, pure), `VoiceRules.free_slot()` (pure), `VoiceState.has_slot()`, and in the stereo tool `carried()` (D6's "the side that should carry the sound"), `switch_problems()` and `tone()`.
  - `VoiceRules.take()` returns the slot (D9), where a rule function that changes state usually returns nothing.
  - The test that opens `cry_turn` through the real `Main` and hears two whispers of one clip is in `test_cry_audio.gd` (it needs that file's helpers), and the checksum tests are in `test_night_sim.gd`, as the story lists.
  - CI's cry step asks for the exact line `  0.500 CRY_STARTED       grappler#1 slot1`.
  - `DeadRules.start_due()` and `tick()` return at once when there is nothing to start or count.
- **Tests:** six new files (`test_dead`, `test_voices`, `test_cry_mix`, `test_cry_audio`, `test_sound_cues`, `test_measure_watch_stereo`) and eight changed (`test_sound_setup`, `test_span_geometry`, `test_night_sim`, `test_trace`, `test_launch_options`, `test_main_flow`, `test_show_setups`, `test_bot_nights`). Undo pass: undone 330, caught 330 (the Debug Log has its three rounds and what each found).
- **Not proven by anything here:** what a cry sounds like (M1 to M3); a real window's close button (the close request was sent by script, headless); what mono and the swap sound like (story 2.9's setting; the tool measures levels only).
- **M1: NOT verified, needs Sonlm (sound).** `-- --show=cry_turn`: does the whisper stay where it is as the head turns, and is it duller behind? Measured only (Debug Log, T12, on a virtual display, llvmpipe): left minus right follows the direction to the cry through two circles, and the shadow is 0 dB facing the cry and -9.60 dB above 2 kHz, -2.36 dB overall facing away, on the one pinned clip.
- **M2: NOT verified, needs Sonlm (sound).** `-- --show=cry_rooms`: above thin and open, inside muffled and close, below far off with a long echo? Measured only: the three cries start on their ticks (0.5 s, 9.0 s, 16.0 s), at -19.20, -20.66 and -19.69 dB over their 4.3 s. That each plays through its own level's bus is held by `test_cry_audio`; the track was not read for it.
- **M3: NOT verified, needs Sonlm (sound, on headphones and on the laptop's speakers).** The server has neither.
- Agent time: 2026-12-02 22:17 +0700 to 2026-12-02 23:48 +0700 (1 h 31 min), measured by the agent. It leaves out the commit's own CI run, which follows.
- **Also for Sonlm when listening:** close the window in the middle of a whisper once. It should take about a third of a second and print no red line in the editor's output; that is the last proof of D1.

### File List

New:
- `game/watch/sim/dead_constants.gd`, `dead_rules.gd`, `dead_state.gd`, `warning_start.gd`, `voice_constants.gd`, `voice_rules.gd`, `voice_state.gd` (each with its `.uid`)
- `game/watch/content/sound_cues.gd` (+ `.uid`)
- `game/watch/sound/cry_mix.gd`, `cry_audio.gd` (+ `.uid`)
- `game/tools/measure_watch_stereo.gd` (+ `.uid`)
- `game/tests/watch/test_dead.gd`, `test_voices.gd`, `test_cry_mix.gd`, `test_cry_audio.gd`, `test_sound_cues.gd`, `test_measure_watch_stereo.gd` (each with its `.uid`)

Changed:
- `game/watch/main.gd`, `game/watch/core/engine_globals.gd`, `game/watch/core/launch_options.gd`
- `game/watch/sim/night_types.gd`, `night_event.gd`, `night_sim.gd`, `night_ticks.gd`, `start_state.gd`, `span_geometry.gd`
- `game/watch/sound/sound_constants.gd`, `sound_setup.gd`, `watch_bus_layout.tres`
- `game/watch/night/night.gd`
- `game/watch/debug/debug_tools.gd`, `game/watch/debug/trace.gd`, `game/watch/debug/bot/night_bot.gd`, `game/watch/debug/show/show_setups.gd`, `game/watch/debug/show/cry_gallery.gd` (a comment only)
- `game/tools/measure_watch_loudness.gd` (a comment only)
- `game/tests/watch/test_sound_setup.gd`, `test_span_geometry.gd`, `test_night_sim.gd`, `test_trace.gd`, `test_launch_options.gd`, `test_main_flow.gd`, `test_show_setups.gd`, `test_bot_nights.gd`
- `game/WATCH.md`
- `tools/ci.sh`
- `_bmad-output/project-context.md`, `_bmad-output/implementation-artifacts/deferred-work.md`
- `_bmad/custom/gds-dev-story.toml`
- `.claude/memory-notes/MEMORY.md`, `.claude/memory-notes/end-of-story-chores-automatic.md`, `.claude/memory-notes/epics-one-night-game.md`

Not changed: `game/audio/watch/cries/loudness.json` (`--write` moved no number); everything of the ear test.

## Change Log

- 2026-12-02: story created (gds-create-story), with trials of the stereo swap, the loudness table under the Master effect, and the exit leak.
- 2026-12-02: implemented (gds-dev-story). The dead in their warning phase, the cry slots, `WARNING_STARTED`, `CRY_STARTED`, `WARNING_ENDED`; `SoundCues`, `CryMix`, `CryAudio`; Master's stereo effect, `SoundSetup.set_stereo()` and `tools/measure_watch_stereo.gd`; `Main.leave()`, `--frames=N` and the close request (DW-63 done); the `cries` bot path; `--show=cry_turn` and `--show=cry_rooms`; CI's stereo step and its night that leaves while a cry sounds. Status: review.
