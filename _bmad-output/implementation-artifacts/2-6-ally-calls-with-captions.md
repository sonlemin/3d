---
baseline_commit: 3d1fac1fac34222146358e6120a7be41da8e3a83
---

<!-- Story 2.6 of epic 2 (The ear). Written by gds-create-story on 2026-12-16 from epics.md draft 0.9. -->
<!-- Validation is optional. Run validate-create-story for a quality check before dev-story. -->

# Story 2.6: The ally calls the level, with a caption

Status: review

## Story

As the warden,
I want the ally to call out the level of a warning, and to see their words at the bottom of the view,
so that early on I learn which cry is which level, and later the ally catches the warnings I missed.

Delivers: GDD Game Mechanics 8. FR72 to FR74; NFR18. GD-7, GD-26, GD-39, GD-74; UX-1, UX-26, UX-42, UX-43, UX-66. Architecture A6 (which wave a warning starts in), A9: AD-32. `DESIGN.md` caption-line. `EXPERIENCE.md`, "Over the caption band". Decided 2026-11-28: Sonlm records the stand-in lines.

**Who the ally is** (for any reader who has not met the word): the one other living person in the game, a survivor who stands at the town end of the bridge. About 2 s after one of the dead starts its warning cry, the ally shouts which level it comes from ("Below!", "Above!" or "In the walls!"), and those words are shown at the bottom of the view. From wave 4 the ally only shouts for a warning the warden has not turned toward.

## Acceptance Criteria

Copied from `epics.md` ("Epic 2: story detail", story 2.6), numbered for the tasks. The Decisions below say how each is read where the text leaves room.

1. **Waves 1 to 3.** Given a warning starting in waves 1 to 3, on tick T, when T + 120 (2 s) comes, then:
   - the call for its level is due: "Below!" (the tune's warning too), "Above!" or "In the walls!";
   - the sim emits `ALLY_CALLED` with the line's id when the call starts.
2. **Waves 4 to 6.** Given a warning starting in waves 4 to 6, on tick T, when T + 240 (4 s) comes, then a call is due only if the warden is not facing the warning's place at that tick, by the facing rule settled on 2026-11-28 (GD-74).
3. **One call at a time.** Given a call that is due while another line is being spoken or its caption is still shown, when it cannot start, then:
   - it starts when the caption has been gone for 18 ticks (0.3 s, `EXPERIENCE.md` caption-line);
   - if it cannot start within 240 ticks (4 s) of when it was due, it is dropped (`ALLY_CALL_DROPPED`): one call at a time.
4. **Cues everywhere.** Given the cue mode, when it is Everywhere (the setting comes in story 5.8), then `ally_rules` already calls every warning 2 s in, all night, and a test covers it through `NightCommand.set_option()`.
5. **The caption.** Given a spoken line, when it plays on the `Ally` bus, then:
   - its caption shows at the bottom centre: one line in `caption` (48 px at 1080p, 32 on the canvas), in `caption` colour, with a solid `abyss` outline of 2 canvas px (the plain halo settled 2026-11-28; no soft spread until DW-21), its baseline `spacing.5` above the bottom safe margin, no wider than 60% of the view;
   - `WatchTheme` gains the `caption` style and the colours it uses, checked against `DESIGN.md` by its test; its `label` size and `spacing.2` stay as they are for story 5.1 (DW-58);
   - it stays for as long as the line plays and at least 120 ticks (2 s), and says only what the voice says;
   - the `Ally` bus is never cut by a wound (AD-17's input, empty until epic 4).
6. **The six lines.** Given the six lines (`ally_below`, `ally_above`, `ally_inside`, `lesson_open`, `lesson_yes`, `lesson_again`), when Sonlm's recordings are not yet in, then:
   - each is a `placeholder_<line id>.wav`, a short soft tone of the line's length, with its caption;
   - a one-page sheet `game/audio/watch/ally/RECORDING.md` lists the six lines to record, with how to name and hand them over;
   - when the recordings arrive, a small trim-and-level script in `game/tools/` (the cutting tool cuts fixed 4.3 s stretches, so it does not fit spoken lines) trims each one's silence, evens their loudness with each other, and they replace the tones as `<line id>.wav`; the `placeholder_` name is for the tones only.
7. **Lengths are data.** Given the sim, which reads no files, when it times a line (its caption, the lesson's next step), then:
   - each line's length in ticks is data in `watch/content/ally_lines.gd`, beside its caption text;
   - a test fails if any length differs from its clip's by more than 1 tick, so a new recording that is longer or shorter is caught.
8. **The forearm and the caption band.** Given the forearm raised while a caption shows, when the forearm's bounds are projected through the warden's camera onto a 1280×720 canvas, then:
   - they do not reach into the caption's band (a headless geometry test; `EXPERIENCE.md`, over the caption band);
   - a 1080p frame captured on a virtual display (Xvfb), as epic 1's screen checks were, shows the same; that frame is a screen check for the story record, not a CI test, since CI renders nothing.
9. **Bot nights.** Given bot nights on a test timetable of at least four waves, where the bot sometimes turns toward a warning and sometimes not, when every tick is checked, then waves 1 to 3 call every warning that is not dropped, waves 4 to 6 call only the ones not faced, and two calls never overlap.
10. **Manual checks for Sonlm** (M1 to M10 below; an agent never reports a sound as heard or a caption as easy to read):
    - `--show=ally_calls`: a four-wave night with short waves (story 2.5's wave length). In waves 1 to 3 every warning is called about 2 s in. In wave 4, turning toward a warning stops its call.
    - `--show=caption`: the caption at a 1080p window on the laptop. With only its solid outline, it is easy to read over the lit deck and over the dark, and it is clear of the raised forearm. If it does not read, rendered options follow (DW-21).

## Decisions for this story

Readings taken while writing the story, where the documents leave room. Each is a starting point and can be overruled. The numbers rest on scratch trials in a copy of `game/` at `9d51dff` and on a model of the gate and the ally's rule ("Trial results"). The four marked **(asked)** were put to Sonlm as options on 2026-12-16; "Decisions taken with Sonlm" has what was offered and what was declined. Two of the four answers were not the recommended option, so read D1 and D12 with care: they are Sonlm's, not the facilitator's.

**The sim**

- **D1. The ally is in every night, the nine older listening setups too. (asked)** Sonlm chose "Put the ally in all of them". So `cry_turn`, `cry_rooms`, `cry_distance`, the four `warning_*` setups, `four_warnings` and `ambience` get the ally's call and caption like any night (what each then sounds is under "What the older setups sound now").
  - Whether the ally calls is a fact of a night: `NightDef.ally_calls: bool`, default `false`, set to `true` by `NightDefs.one_night()`. Every show-me setup is built from `one_night()`, so every scene Sonlm can open has the ally. A bare `NightDef` (a test's `_def_with()`) has none unless the test sets it, so the sim tests that exist are not moved by this story. Stories 2.9 and 2.10 need the same switch (R11: no level call in the lesson by default; "the ally is silent" in the round).
  - A test walks every def the game can open (`NightDefs.one_night()` and every setup of `ShowSetups` that is a night) and fails if one has `ally_calls` false.
  - `ShowSetups.NO_BED` is left as it is. Its reason was that the speaker sitting should differ from the headphone listens in one way only; with the ally in those seven setups it will differ in two anyway. Whether the seven then also get the wind is Sonlm's to say at that sitting (DW-75); add this to DW-75.
  - No node mutes the ally. A setup with no ally would be a def with `ally_calls` false, never a silenced player: the call is a rule, and the caption and the log's `called` mark (story 2.11) follow the sim.
- **D2. The lines are content: `watch/content/ally_lines.gd` (`AllyLines`).** One row per line: `[line id, caption, ticks]`, with `has(id)`, `caption(id)`, `ticks(id)` and `ids()`, shaped like `SoundCues`. The six rows, in this order:

  | Line id | Caption (exactly what the voice says) | Ticks (the stand-in tone's length) |
  |---|---|---|
  | `ally_below` | `Below!` | 36 (0.6 s) |
  | `ally_above` | `Above!` | 36 (0.6 s) |
  | `ally_inside` | `In the walls!` | 60 (1.0 s) |
  | `lesson_open` | `Listen. When one calls, turn to it.` | 180 (3.0 s) |
  | `lesson_yes` | `Yes.` | 30 (0.5 s) |
  | `lesson_again` | `Listen again.` | 60 (1.0 s) |

  - The first three captions are the GDD's (Game Mechanics 1, the level table). The lesson's two are GD-76's. `Listen again.` is the GDD's "listen again" written as a sentence, like the others; its final wording is story 5.10's.
  - The ticks are starting values, a guess at how long each line takes to say. They become each recording's own length when the recordings arrive (D15), and criterion 7's test holds the two together.
  - A caption never carries anything the voice does not say (UX-26): no speaker name, no arrow, no level word added.
  - Which line calls a level is the sim's: `AllyRules.call_line(level) -> StringName` (`BELOW` gives `&"ally_below"`, `ABOVE` `&"ally_above"`, `INSIDE` `&"ally_inside"`), a `match` naming all three levels with no `_:` arm and `&""` after it; a test walks every `NightTypes.Level` and fails on the empty id. The tune's warning is level below, so it is called "Below!" with no code of its own.
- **D3. Constants and ticks.** New `watch/sim/ally_constants.gd` (`AllyConstants`), each with its `##` line:
  - `CALL_AFTER_S: float = 2.0` (GD-39: the call 2 s into a warning);
  - `LATE_CALL_AFTER_S: float = 4.0` (GD-39: from wave 4, judged 4 s into the warning);
  - `DROP_AFTER_S: float = 4.0` (GDD Game Mechanics 8: a call that cannot start within 4 s of when it was due is dropped);
  - `EVERY_WARNING_UNTIL_WAVE: int = 3` (GD-39: waves 1 to 3 call every warning);
  - `CAPTION_MIN_S: float = 2.0` (UX-26: a caption stays at least 2 s);
  - `CAPTION_GAP_S: float = 0.3` (`EXPERIENCE.md`, caption-line: at least 0.3 s between two captions).
  - `NightTicks` gains `ally_call` (120), `ally_late_call` (240), `ally_drop` (240), `caption_min` (120), `caption_gap` (18).
  - The facing rule's two numbers go to `warden_constants.gd`: `FACING_WITHIN_DEG: float = 45.0` (GD-74) and `FACING_NEAR: float = 1.5` (GD-74, metres).
- **D4. Facing has one home: `LookRules.faces(feet: Vector3, yaw: float, point: Vector3) -> bool`, pure.** GD-74: measured flat, by turning only.
  - Flat means x and z only: the height of the feet, of the eye and of the point are not read, and neither is the pitch.
  - The flat distance from `feet` to `point` under `FACING_NEAR` (1.5 m) is facing, whatever the yaw.
  - Otherwise: the angle between the flat forward of `yaw` (`(-sin yaw, -cos yaw)` in x and z, as `LookRules.view_direction()` has it) and the flat direction to `point` is 45° or less. Exactly 45° counts ("within 45°"). Compare cosines; do not build an angle with `atan2` and wrap it.
  - **The point of a warning is the flat place of its cry:** `sim.geometry.cry_place(level, section, side, pier)`, x and z. For a rail that is the rail's edge at the section's middle, for a Diver the deck's middle, for a nest its pier's box centre (2 m beyond the span's end). So a warden within 1.5 m of the landing's centre, where a night starts, counts as facing a town-pier nest: it is straight under them and has no flat direction (the same reason `CryMix.near_amount()` exists). Story 2.10's place mark uses another point for a pier (the span's end): that is the arrival point, a different question.
  - Stories 2.9, 2.10 and 2.11 call this same function. Never write the rule a second time.
- **D5. Which wave a warning starts in: `WaveRules.wave_of(tick: int, def: NightDef) -> int`, pure.** `tick / NightTicks.of(def.wave_s) + 1`, in whole numbers; 1 for a def whose wave is under a tick long (a test def with no wave length: every warning counts as wave 1). It is asked with the tick the warning **started** on (`DeadState.began`), not the tick it was due on, as criterion 1 reads ("a warning starting in waves 1 to 3, on tick T"). A `StartState`'s warning has its wave by the same clock. Waves past 6 follow the rule of wave 4. Nothing about waves is stored and no wave event is emitted (the toll is story 2.8's; a wave count on the def is story 5.2's, DW-76).
- **D6. When a call is asked: two marks on the warning's own countdown.** In step 12, for each of the dead in its warning, the ticks its warning has run are its length less `ticks_left` (as `DeadRules._sound_due()` counts them; step 6 has already counted this tick). No new comparison with the clock.
  - **The 2 s mark** (run equals `ticks.ally_call`, 120): if the cue mode is Everywhere, or the warning's wave is 3 or less, a call is asked.
  - **The 4 s mark** (run equals `ticks.ally_late_call`, 240): if no call was asked for this warning yet, and `LookRules.faces(sim.warden.position, sim.yaw, <the cry's place>)` is false on this tick, a call is asked.
  - These two lines are the whole rule, in every cue mode and every wave. In Everywhere, or in waves 1 to 3, the first mark always asks, so the second never does. From wave 4 in the other two modes only the second can.
  - **"Asked" is a stored fact,** `AllyState.asked: Array[int]` (the ids of the dead whose call was asked while their warning runs; an id leaves it when its warning has ended). Without it a cue mode changed between the two marks could call one warning twice. It is in the checksum.
  - Every warning is 6 s or longer, so both marks fall inside it and the dead is still in `sim.dead` when they are judged. A call asked at the 4 s mark of a 6 s warning can start after that warning has ended (D7): that is as the GDD has it, and story 2.11 counts on a call as late as 8 s after the warning starts.
  - A def with `ally_calls` false asks nothing at either mark.
  - Ears only is In the light for the ally (GDD cue-mode table: "By wave").
- **D7. One line at a time: the queue.** New base facts in `AllyState` (`sim.ally`, `watch/sim/ally_state.gd`), all in the checksum:
  - `line: StringName` and `line_ticks: int`: the line that is being spoken or whose caption or gap still runs, and the ticks since it began (0 on the tick it began); `&""` and 0 when the ally is free.
  - `queue: Array[AllyCall]`: the lines that are due and have not started, in the order they came due. `AllyCall` (`watch/sim/ally_call.gd`) is plain data: `line`, `left` (ticks it may still wait), and the warning it is for (`dead_id`, `dead_kind`, `section`, `side`, `pier`; 0, −1 and at rest for a line with no warning). It carries the warning's facts itself, because the dead may be gone when the call starts.
  - `asked` (D6) and `lines_due: Array[AllyLineStart]` (D9).
  - **Derived, never stored** (pure, in `AllyRules`): `caption_ticks(line)` is `max(AllyLines.ticks(line), ticks.caption_min)`; `busy_ticks(line)` is that plus `ticks.caption_gap`; `caption(ally, ticks) -> StringName` is `ally.line` while `line_ticks < caption_ticks(line)`, else `&""`; `speaking(ally) -> bool` is `line_ticks < AllyLines.ticks(line)`; `free(ally) -> bool` is `ally.line == &""`.
  - **Step 12, `AllyRules.tick(sim)`, in this order:**
    1. If a line runs: `line_ticks += 1`; when it reaches `busy_ticks(line)` the ally is free (`line` cleared, `line_ticks` 0).
    2. Every queued call's `left` goes down by one.
    3. The marks (D6), over `sim.dead` in order: each call asked joins the back of the queue with `left = ticks.ally_drop`. Then the `StartState`'s lines due on this tick (D9), in list order, the same way.
    4. If the ally is free and the queue is not empty, the first queued line starts: `AllyRules.say(call, sim)`, the one place a line starts (it sets `line`, emits `ALLY_CALLED`). Only one line starts on a tick.
    5. Every call still queued whose `left` is 0 is dropped: `ALLY_CALL_DROPPED`.
  - **What that gives, in ticks** (the failing values are the boundaries):
    - A line begun on tick S with caption length C (120 for the five short lines, 180 for `lesson_open`): its caption shows on ticks S to S + C − 1, and the next line can start on S + C + 18 at the earliest: 138 ticks after a short line began, 198 after `lesson_open`. A test fails a start on S + C + 17.
    - A call due on tick D starts on the first tick from D to D + 240 on which the ally is free. Not started on D + 240, it is dropped on D + 240. A test has one that waits exactly 240 ticks and starts, and one that would wait 241 and is dropped (model cases E1 and E2).
    - First due, first said; calls due on one tick go in the order of the dead (their ids), then the `StartState`'s lines.
  - `AllyRules.say()` is what story 2.9's lesson lines will call too. Nothing in this story speaks a lesson line except a `StartState` (D9).
- **D8. The two events.** Added after `WARNING_HELD`:
  - `ALLY_CALLED`: step 12; the ally began to speak a line. `id` is the line, and `sound` the same id, its row in `SoundCues` (an audible event carries its sound id, AD-45). For the call of a warning it also carries that warning's `dead_id`, `dead_kind`, `level`, `section`, `side` and `along` (built with `DeadRules.event_at()`, then the id set); for a line with no warning those stay at their defaults (`dead_id` 0, `level` −1). Fields: t, id, sound, dead_id, dead_kind, level, section, side, along.
  - `ALLY_CALL_DROPPED`: step 12; a line that was due could not start within 4 s and will not be said. Fields: t, id, dead_id, dead_kind, level, section, side, along. No `sound`: nothing sounds.
  - The trace (`NightTrace`): `ALLY_CALLED ally_below grappler#1 s2 L` (the line, then who and where as a warning's lines print them; a nest as `nest#3 far pier`); a line with no warning prints the line alone (`ALLY_CALLED lesson_open`). `ALLY_CALL_DROPPED` the same way.
- **D9. A `StartState` can have the ally say a line on a tick.** `StartState.lines: Array[AllyLineStart]`; `AllyLineStart.at(line: StringName, on_tick: int)` (`watch/sim/ally_line_start.gd`, shaped like `WarningStart`, with `values()`). When the sim is built, a bad entry (null, a line `AllyLines` does not have, a tick under 0) is the fault `ally.bad_start` and is dropped; the good ones are kept in `sim.ally.lines_due` in list order. On its tick a line joins the queue like a call, with no warning, and follows the same rule (it waits its turn, and is dropped after 240 ticks).
  - It is a test's and a show-me setup's tool (R10's pattern). It is what lets the three lesson lines be spoken, shown and heard before story 2.9 exists, and what lets a test put a 180-tick line in front of a call.
  - It does not ask `def.ally_calls`: that switch is for the calls of warnings, and a `StartState` line is asked for by name.
- **D10. The cue mode enters the sim.** `NightTypes.CueMode { IN_THE_LIGHT, EVERYWHERE, EARS_ONLY }` (UX-25: one setting, three values) and `NightTypes.Option.CUE_MODE`. `sim.cue_mode` starts as `IN_THE_LIGHT` and is in the checksum. `NightCommand.set_option(NightTypes.Option.CUE_MODE, value)` changes it in step 1, in arrival order with the other commands; a value that is no `CueMode` is `sim.bad_input` and changes nothing.
  - Where it is taken: `HoldRules.take()` stays the one entry for a command. Its `_set_option()` keeps `HOLDS` and hands `CUE_MODE` to a new `AllyRules.set_cue_mode(value, sim)`; any other option is still `sim.bad_input`. (`CueRules`, story 2.7, reads `sim.cue_mode`; the setting and its copy into a new night are story 5.8's.)
  - A change takes effect for every mark reached from that tick on (D6). It cancels nothing queued.
  - Only the ally reads it in this story. `test_night_sim.gd`'s `_test_set_option` uses `5 as NightTypes.Option` for "no such option": that stays no option, but check the cast still has no match once the enum has two values.
- **D11. `NightTypes.Cue.ALWAYS`.** The class of the six lines' rows: shown in every cue mode (architecture, Novel Pattern 2: "captions, chalk, the wound's dark side").

**The sound**

- **D12. The voice comes from the town pier. (asked)** Sonlm chose "From the town pier": the voice has a place on the landing and turns with the warden's head, at the same loudness anywhere on the span. (Declined: no place, both ears alike, which was the recommended option; the town pier with distance loss.)
  - **Where:** `SpanGeometry.ally_place() -> Vector3`: on the landing, `ALLY_INSET` (0.5 m) in from its town-side edge and from its right-hand edge (the warden's right, facing the far pier: +X), `ALLY_HEIGHT` (1.6 m) up: `(2.0, 1.6, 3.5)` in world axes on the one-night span. A gray-box place and a starting value: story 2.8's `landing_view` draws the ally's silhouette there and may move it with the bell and the board.
  - **Who plays it:** `SfxAudio`, on its own placed players, on `ALLY_CALLED`: the event's `sound` is the row, the row's bus is `Ally`, the player is put at `sim.geometry.ally_place()`. The architecture gives `SfxAudio` the "event sounds from the sound-and-cue table", and its players are already set up so that the engine only pans. No new audio node.
  - **No distance loss:** `SoundConstants.NO_DISTANCE_LOSS_BUSES: Array[StringName] = [ALLY]`. A sound whose row's bus is in it plays at its clip's gain at any distance; `SfxAudio` notes that per player and `_write_mix()` leaves `CryMix.distance_db()` out for it. (Story 2.8's bell is the next: R6, "it loses nothing with distance".) Do not hand it a made-up `along` to get 0 dB.
  - **What it shares with the rope:** the near fade (`CryMix.near_amount()`: within 2 m flat of the ally the panning narrows, so the voice does not jump from ear to ear as the warden walks past), and no rear shadow (a rule of cries; `Ally` has no shelf). So the voice behind is as bright as the voice ahead: only the turn of the head tells which.
  - **What it does not need:** `sim.dead_by_id()`. The call may be for a warning that has ended, or for none. `sound.unknown_dead` is never raised for an `ALLY_CALLED`; `sound.no_row` is, for a `sound` that is not a row.
  - **Nothing stops it:** not `WARNING_ENDED`, not a later line (the rule keeps a line from starting while one sounds: the voice is never longer than its caption).
  - **The wound** (criterion 5's last line): AD-17 gives `SfxAudio` the wound's cut in epic 4, "applied to every sound that has a place", and says the `Ally` bus is never cut. So epic 4 must leave out a player whose bus is `Ally`. Nothing to build now; a test here holds that the voice's `volume_db` is its clip's gain and nothing else, wherever the warden stands and faces, so the day a wound input arrives that test names the exemption. This goes into DW-62 (the architecture's wording: the ally's voice has a place and is still never cut).
  - **Mono** (story 8.12): a placed sound at the side is 3 dB quieter in mono than one ahead (DW-66). That now holds for the ally's voice too; add it to DW-66.
  - What this choice risks, said once so it is on record and not re-argued: 2 s into a cry the warden is trying to place, a second sound comes from another direction. M4 and M5 ask Sonlm where the voice seems to come from; the early listen (story 2.12) has no ally in the round, so its marks are not touched.
- **D13. As loud as a near cry. (asked)** `SoundConstants.SOUND_LEVEL_LU` gains the six line ids at `0.0`: a line plays as loud as a cry straight ahead at 0 m, measured through the `Ally` bus (Sonlm, 2026-12-16; declined: 6 LU under, 6 LU over). With D12 it keeps that loudness anywhere, so a cry 25 m away and behind is up to 17 dB under it.
  - The loudness tool needs no new code for it: a sound whose bus is no level's bus and no unplaced bus is measured on the placed player straight ahead through its row's bus, as the rope is, before any cry. The trial measured four tones this way (below).
  - `--write` saves `audio/watch/ally/loudness.json`; `--verify`'s 1 LU check counts the six lines with the cries and the other sounds, each less its level. A fresh `--write` must leave the four tables that exist byte for byte.
  - A short clip reads quieter than a long one of the same level (the meter counts 400 ms blocks): 0.82 LU between a 0.5 s and a 3.0 s tone in the trial. The table's gain evens that out. Whether the six recorded lines then sound equally loud is a listen owed when they arrive, not a claim.
- **D14. The six stand-in tones.** `tools/make_watch_stand_ins.py` gains six rows, each with a generator number no row has had: `ally/placeholder_<line id>_1.wav`.
  - One soft tone for all six: 440 Hz with its octave at 0.3 of its level, 50 ms to rise and 150 ms to fall (a raised cosine each), mono, 16-bit, 44.1 kHz, −18 dBFS RMS over the clip, as the other stand-ins are levelled. The length is the line's ticks (D2) over 60, to the sample: 26,460, 26,460, 44,100, 132,300, 22,050 and 44,100 samples.
  - **The six differ only in length.** A tone that was higher for "Above!" and lower for "Below!" would be a new cue for level that no document has, and it would vanish with the recordings. The caption carries the words.
  - The tone uses no randomness, but each row keeps its number, as the script's rule is. `--check` must still find the four older clips the same bytes.
  - `ally/CREDITS.md` is written by the script, one row per clip, saying it is a stand-in until Sonlm's recordings replace it (not "until story 5.9": `test_project_setup.gd`'s rule for a stand-in's row is widened to that wording for this folder, with the code).
  - **File names: a departure from the criterion's text.** Criterion 6 and the architecture write `placeholder_<line id>.wav`. The library that reads every sound that is not a cry (`WatchSoundLibrary.is_clip_of()`) takes `<what>_<n>.wav` and `placeholder_<what>_<n>.wav`. So a row's clips column is `ally/<line id>` and the files are `placeholder_ally_below_1.wav` and, recorded, `ally_below_1.wav`. The architecture's example row (`"ally/below"`) would name the file `below_1.wav`; the line's whole id is kept instead, so a file says which line it is. Wording owed (DW-62).
  - **Imported uncompressed** (`compress/mode=0`), as the cries and the four stand-ins are (DW-64: Sonlm chose it on 2026-11-29 and 2026-12-03, both times for the same reason, that Godot's default is lossy). Not asked again; Sonlm may overrule. A new clip's `.import` is written with the default (2): set it to 0 and import again, and `test_watch_sound_library.gd` fails until each loads as `FORMAT_16_BITS`.
- **D15. The recordings: the sheet, the hand-over and the tool. (asked)** Sonlm chose "Public is fine, I push them": the six recordings may sit in the public repository, raw and trimmed, and Sonlm pushes the raw ones from the laptop.
  - **`game/audio/watch/ally/RECORDING.md`**, one page, written for Sonlm, in plain steps with no command line: the six lines with their ids and the words to say; say each as a call across a bridge, not a whisper; one file per line, WAV (any sample rate, mono or stereo), named `<line id>.wav` (`ally_below.wav`); leave about half a second of quiet before and after; record all six in one sitting, in the same room at the same distance from the microphone; put the six files into `source_audio/ally/` in the laptop's clone and commit and push them as usual; then tell Claude. It says plainly that the repository is public, so the recordings are public once pushed, and that they are stand-ins until epic 6 (DW-9).
    - **The three lesson lines are said calmly** (Sonlm, code review, 2026-12-17: "Calm, as the sheet says"). The sheet as built asks for the three level calls to be shouted across the bridge and for `lesson_open`, `lesson_yes` and `lesson_again` to be "said to someone standing beside you: firm and calm". That stands; "say each as a call across a bridge" above holds for the three calls only.
  - `source_audio/ally/README.md`, two lines, so the folder exists in the clone: what goes here and where the sheet is.
  - **All six at once.** A folder that holds a stand-in beside a real clip is the setup problem `sound.placeholder_mixed`, and CI fails on any warning; the stand-in script refuses to write beside a real `.wav`. So the hand-over is never partial: the tool stops unless all six sources are there.
  - **`game/tools/trim_ally_lines.py`** (through `uv`; a PEP 723 header pinning `numpy==2.5.5`, as the stand-in script's): for each of the six lines it reads `source_audio/ally/<line id>.wav` (`--source <dir>` for another folder), folds it to mono, resamples it to 44.1 kHz, trims the quiet before and after the line (keeping 20 ms each side, with a 5 ms fade), brings each to −18 dBFS RMS over what is left with peaks under −1 dBFS (so the six are even with each other before the game's own measurement), and writes `game/audio/watch/ally/<line id>_1.wav` (`--out <dir>` for another folder), 16-bit. It removes the six `placeholder_*` clips and their `.import` files from the folder it writes to, rewrites that folder's `CREDITS.md` (each clip "recorded by Sonlm", a stand-in voice until epic 6, DW-9), and prints each line's length in ticks. `--check` does all of it in memory and writes nothing. It stops, writing nothing, when a source is missing, is not a WAV it can read, or holds no sound.
    - Reuse, do not rewrite: `tools/cut_cries.py` has `read_wav()`, `resample()` and `frame_db()`. Import them from it if that needs no change there; if it does, copy the three with a line saying where from.
  - **What Claude does when the recordings arrive** (written into `game/WATCH.md` as a procedure, since it will be a later session): run the tool; take the six ally rows out of `make_watch_stand_ins.py`; import; set the six new `.import` files to `compress/mode=0` and import again; write the printed ticks into `ally_lines.gd`; `measure_watch_loudness.gd -- --write`, then `-- --verify`; change the tests that write the stand-ins out (`test_project_setup.gd`: the six `placeholder_` names and the stand-in rule for the folder's credits; `test_watch_sound_library.gd`: the real folder's names; `test_ally_lines.gd`: the six tick counts; `--check` of the stand-in script, which no longer makes the six) and run them all; ask Sonlm to hear the six lines in `--show=caption`.
  - The tool is tried in this story on made-up recordings (T12), since no real one exists yet.

**The caption**

- **D16. `NightCaption` (`watch/night/caption.gd`): the one thing drawn over the night view.** A `CanvasLayer` the night screen makes after the forearm, and a consumer.
  - It reconciles with state every tick (AD-49): it shows `AllyLines.caption(AllyRules.caption(sim.ally, sim.ticks))`, or nothing. It keeps no timer and counts no events, so a missed event cannot leave a caption up, and a pause freezes it with the sim.
  - One `Label` in the theme's caption style, under a full-rect `Control` that carries `WatchTheme.build()`. No font, size or colour override; no box, no bar.
  - **Its place, from the view's own size:** the baseline at `height − canvas_px(SAFE_MARGIN_PX) − canvas_px(SPACING_5_PX)`, the line centred, then `WatchTheme.sharp_px()` with `text_rise()` so the text starts on an even canvas pixel. On the 1280×720 canvas the baseline is row 634 and the label's top row 604: both even, so the text is sharp in a 1080p window (measured: ascent 30, descent 10 at 32 px). It is placed again when the text changes and when the view's size changes.
  - One line, never wrapped. "No wider than 60% of the view" is held by a test over the six lines (the widest is 521 of 768 canvas px), not by a rule at run time.
  - The Caption size setting, the caption backing (DW-13) and the soft spread of the halo (DW-21) are not built.
  - The class is `NightCaption`, not `Caption`: no bare generic word as a `class_name` (AD-41), as `trace.gd` is `NightTrace`.
- **D17. `WatchTheme` gains the caption style.** `CAPTION_PX: float = 48.0`, `CAPTION_SPACING_EM: float = 0.10`, `CAPTION: Color = Color("#e9e2d2")`, `HALO_OUTLINE_PX: float = 3.0` (`DESIGN.md`, Elevation: a solid 3 px outline at 1080p, 2 on the canvas; UX-66), `SPACING_5_PX: float = 81.0`, `CAPTION_STYLE: StringName = &"WatchCaption"`.
  - The style carries its font (`_font(false, CAPTION_PX * CAPTION_SPACING_EM)`: weight 600, lining figures, 3 canvas px between glyphs), its size (32), its colour, and the outline as theme items: the constant `outline_size` and the colour `font_outline_color` (`ABYSS`). A label reads both back in the trial.
  - **How wide Godot draws `outline_size` is not known here.** The target is a black edge 3 screen px wide on each side of a stroke in a 1080p frame. Measure it on T15's 1080p frame; if `outline_size` 2 draws less (the engine may count the whole stroke, half inside the glyph), raise the constant until the frame shows 3, and write what was found beside it.
  - `LABEL_PX` (40) and `SPACING_2_PX` (16) stay (DW-58: story 5.1). The file's header comment, which still says the theme holds "only what the overhead read-out uses", is corrected.
- **D18. The band, and the forearm moves up.** The raised forearm as built reaches 24 canvas px into the caption (trial: its skin covers rows 452.8 to 626.0 and columns 446.6 to 833.4 of the 1280×720 canvas; the caption's text and outline cover rows 602 to 646 around the centre column).
  - **The band is defined for the largest caption size,** so the forearm moves once: with `caption-large` (60 px, 40 on the canvas; the setting is story 5.8's) the text and its 2 px outline cover rows 595 to 648 (ascent 37, descent 12). Across: the middle 60% of the view, the widest a caption may be.
  - **`HandsView.PLACE.y` goes from −0.13 to −0.10** (3 cm up). The forearm then covers rows 414.7 to 583.0: 12 px above the band. The test asks for 6 px (`spacing.1`) of room: the forearm's lowest projected point on row 589 or higher up (a row number of 589 or less). It fails at −0.105 (590.1).
  - The same holds in a wider and in a taller view (measured at 1680×720 and 1280×960: the forearm ends 12 and 58 px above the band).
  - Measured at the night's one field of view, 75°. A narrower view draws the forearm larger, so story 5.8's Field of view setting must run this test over its whole range; add that to DW-62's list for 5.8.
  - **This changes a look Sonlm has accepted** (`--show=forearm`, M2 of story 1.4): the forearm sits 3 cm higher in the view. `HandsView`'s own comment says its sizes are gray-box sizes, not rules, and `EXPERIENCE.md` asks for the band to be clear, so it is moved without asking; M8 and M9 of this story put it to Sonlm, who may ask for another fix (a smaller forearm, a lower one beside the caption).

**Debug, the bot and the setups**

- **D19. `--show=ally_calls`.** A full span, the warden mid-span (`WARNING_ALONG`, 15 m) facing the far pier, and a timetable of six waves of 30 s (`CALLS_WAVE_S`), the lull from 20 s:
  - every wave: a Grappler under the left rail of section 2 at 1.0 s (ahead, 18° to the left) and a Diver over section 5 at 10.0 s (straight behind);
  - wave 2 also: a nest in the far pier at 19.0 s (straight ahead), so "In the walls!" is called once; its 40 s end one second before wave 4 begins.
  - Modelled, standing still and facing the far pier (ticks): calls on 180 and 720 (wave 1); 1980, 2520 and 3060 (wave 2); 3780 and 4320 (wave 3); then only the Divers behind, at their 4 s marks: 6240, 8040 and 9840 (waves 4 to 6). The whispers of waves 4 to 6 (5460, 7260, 9060) are faced and get no call.
  - **Wave 4 can be counted by ear:** each wave begins with one whisper, so the fourth whisper is wave 4 (1 min 30 s in). There is no bell yet (story 2.8).
  - 3 minutes, then quiet under the wind. Whole warnings, no clip pinned: it plays what a night plays.
  - **A departure from criterion 10's text,** which says "a four-wave night with short waves (story 2.5's wave length)". Read here as: short waves, set on the def as story 2.5 made possible. Six waves of 30 s, not four of `four_warnings`' 50 s: a wave of two warnings needs 18 s, and with one wave after the third Sonlm would have a single try at each of the two things wave 4 is for. Six give three tries in 3 minutes. Wording owed (DW-62).
- **D20. `--show=caption`.** A full span, the warden mid-span facing the far pier, no warning. The `StartState` has the ally say the six lines in table order, one every 5 s (`CAPTION_EVERY_TICKS` 300, the first on tick 60), 8 rounds (4 minutes). So each caption shows for 2 s (the long one 3 s) with a gap before the next.
  - **The forearm is up from the first tick with no key held:** `DebugTools.prepare_night()` queues two commands for this setup through a new `night.command(cmd)`: `set_option(HOLDS, PRESS_ONCE)`, then `press(FOREARM)`. In Press once Tab toggles the forearm, so Sonlm lowers and raises it with Tab. That is what lets a frame be captured with the forearm up (criterion 8). It makes this one setup a Press once night; nothing in it needs a hold.
  - The long line (`Listen. When one calls, turn to it.`) is said on tick 960 of each round's 1800, and its caption shows until tick 1139: with the engine's `--fixed-fps 60` a drawn frame is one tick, so frame 1000 has it.
- **D21. The bot path `NightBot.calls`, and `AllyCheck`.** Scripted, with no seed changing it, so it runs on one seed for each def (as `crowd` does: `_seeds_of()`, and the test that two seeds give the same events).
  - Its def: `ally_calls` true, waves of 20 s (1200 ticks), the lull from 10 s. Section numbers from the def: `a` is section 2, `b` the last but one. The warden starts halfway between the end of `a` and the start of `b` (15 m of 30; 10 m of 20), facing the far pier, and does not walk. In the waves that judge facing only Divers and a nest are used: they are straight ahead or straight behind on any def, where a rail of `a` is at exactly 45° on the 4-section def.
  - Wave 1: eight rail warnings all due at 0.5 s (a Grappler, then the returner, under each rail of `a` and of `b`). Modelled: they start on 30, 120, 210, 300, 391, 481, 571 and 661; the calls start on 150, 288, 426, 564, 702 and 840 (that one waited 239 ticks), **the seventh is dropped on 931**, the eighth is called on 978.
  - Wave 2: a Diver over `a` at 1.0 s (starts 1260, called 1380). Wave 3: a nest in the far pier at 1.0 s (starts 2460, called 2580).
  - Wave 4: a Diver over `a` at 1.0 s (starts 3660; faced at 3900: no call), a Diver over `b` at 4.0 s (starts 3840; not faced at 4080: called 4080).
  - Wave 5: a Diver over `b` at 1.0 s (starts 4860); the bot turns to face the town from tick 4900 (faced at 5100: no call). A Diver over `a` at 6.0 s (starts 5160); the bot still faces the town (not faced at 5400: called 5400), and turns back on 5450. The path runs 5700 ticks.
  - The ticks above are from the model, not from the engine: the reach test writes them out, and the first run settles any that differ (say which, and why, in the Debug Log).
  - **`AllyCheck`** (`tests/watch/ally_check.gd`, test help like `GateCheck`: it has no `_test_` function) follows one night with its own arithmetic and plain values, so a test can hand it wrong values and see each line fail. It holds, tick by tick:
    - an `ALLY_CALLED` or `ALLY_CALL_DROPPED` with a `dead_id` names a warning that has started, with that level's own line;
    - no warning gets a second one, called or dropped;
    - a warning that started on T in wave 3 or under (or in Everywhere) is called on a tick from T + 120 to T + 360, or dropped on T + 360 exactly; by the end of T + 360 it has one of the two;
    - a warning that started on T in wave 4 or later: the check itself works out, from the warden's place and view on T + 240 (written-out arithmetic: 45°, 1.5 m, the cry's place), whether it was faced. Faced: neither event, ever. Not faced: called from T + 240 to T + 480, or dropped on T + 480 exactly;
    - two `ALLY_CALLED` are never closer than the earlier line's caption ticks plus 18 (138 for the five short lines, 198 for `lesson_open`, written out);
    - a drop comes only on a tick the ally was busy.
  - It runs on every tick of every bot path (the older paths' warnings are called too, on `one_night()`), with a count of what it checked, as the gate check has.
- **D22. `night.gd`.** It makes `NightCaption` after the forearm and before `CryAudio` (the consumers: span view, warden, forearm, caption, cries, placed sounds, bed), with `caption()` for tests and the debug tools; and `command(cmd: NightCommand)`, which queues one command into the night's sim, for the debug tools (D20) and tests. The warden's node still comes before the two placed audio nodes.
- **D23. Not in this story.** The ally's silhouette, the bell and the tally board (2.8). Any drawn cue (2.7). The lesson's rules, which say the three lesson lines (2.9), and the round's silence (2.10: its def keeps `ally_calls` false). The `called` mark and the log (2.11). The Caption size setting, the cue mode setting and the copy of settings into a night (5.8). The other four or so of the ally's lines and all final wording (5.4, 5.6, 5.10). The wound (epic 4). The soft halo (DW-21) and the caption backing (DW-13). Pause.

## Tasks / Subtasks

Build order (AD-46): the failing tests first; then the constants, the state, the step, the rule and its events; the sim part passes before anything is drawn or played; then the rows, the clips, their table, the sound; then the theme, the caption and the forearm; then the bot path and the show-me setups.

- [x] **T0. Baseline** (all ACs)
  - [x] `pgrep -fa "ci.sh|run_tests|godot"` first: never two engines on this tree. (Another project on this server also runs Godot; leave its processes alone.)
  - [x] Run `tools/ci.sh` on the untouched tree, in the background (about 15 min). Record in the Debug Log: tests, expected, show-me setups, the loudness spread, the time. Expect 4490 tests and 21 setups, as `91fb772` had.
  - [x] Before any code changes, save the traces of the nine older listening setups for T13 (`godot --headless --path game --fixed-fps 60 -- --frames=<n> --show=<name> --trace --seed=1`, each long enough for two rounds). Compare event lines only: a trace's `GAME_LEFT sounding=N` line varies with the wall clock.
  - [x] While CI runs, build in a scratch copy of `game/` with its own `XDG_DATA_HOME` (copy once the CI's import step is past). Build the whole story there and `rsync -rc --exclude .godot/` it over at the end.
- [x] **T1. Failing tests first, and the list of tests the rule moves** (AC 1 to 4)
  - [x] `test_ally.gd` (new) with its spec values written out ("Tests"). Run it from a scratch runner, see it fail or not load, and record which. Say on this line for which other test files this order was kept and for which not. (It did not load on the untouched tree. The order was kept for this file only: every other new test was written after its code, and the undo pass is what shows they can fail. Completion Notes, departures; written here by the code review.)
  - [x] Make a throwaway copy in which `AllyRules.say()` also pushes a warning, and run every test file there: the runner's logger check fails exactly the files that reach a call. That list, written into the Debug Log, is what "Tests that pin what changes" must cover.
- [x] **T2. Content, constants and ticks** (AC 1 to 3, 7; D2, D3): `watch/content/ally_lines.gd`; `watch/sim/ally_constants.gd`; the five `NightTicks` fields; `WardenConstants.FACING_WITHIN_DEG` and `FACING_NEAR`.
- [x] **T3. Types and data** (D1, D7, D9 to D11): `NightTypes.CueMode`, `Option.CUE_MODE`, `Cue.ALWAYS`; `NightDef.ally_calls` and `NightDefs.one_night()`; `ally_call.gd`, `ally_line_start.gd`; `StartState.lines`.
- [x] **T4. The state** (D7, D10): `ally_state.gd` with `values()`; `NightSim.ally` and `cue_mode`; both in `checksum_values()` and in its comment; `_apply_start()` keeps the good `StartState` lines (`ally.bad_start` for a bad one).
- [x] **T5. The rules and the events** (AC 1 to 4; D4 to D10)
  - [x] `LookRules.faces()`; `WaveRules.wave_of()`.
  - [x] `ally_rules.gd`: `call_line()`, `caption_ticks()`, `busy_ticks()`, `caption()`, `speaking()`, `free()`, `say()`, `set_cue_mode()`, `tick()`.
  - [x] `night_sim.gd`: step 12 calls `AllyRules.tick(self)`; the comment of step 12. `hold_rules.gd`: `_set_option()` hands `CUE_MODE` on. `night_command.gd`: its comments.
  - [x] `NightEvent.Kind.ALLY_CALLED` and `ALLY_CALL_DROPPED` with their Fields comments; `NightTrace` (the two lines).
  - [x] The comments that say the ally is "story 2.6's" or that no wave is known (`night_sim.gd`, `wave_rules.gd`, `wave_state.gd`, `night_types.gd`).
- [x] **The sim part is green here** (`test_ally`, `test_look`, `test_waves`, `test_night_sim`, `test_trace`, `test_dead`), before T6.
- [x] **T6. The rows, the clips and the import** (AC 5, 6; D11, D14): the six rows in `sound_cues.gd`; the six rows in `make_watch_stand_ins.py` and a run of it (`--check` first: the four older clips the same bytes); `godot --headless --path game --import`; the six `.import` files to `compress/mode=0`; import again. **From here until T7 has written `ally/loudness.json`, the real start reports `sound.no_loudness_table` for the ally's folder,** and the tests that read the real folders fail on it (`test_watch_sound_library`, `test_main_flow`), as a smoke run would. That is expected: do T7 next, and do not chase it.
- [x] **T7. The level and the table** (AC 5; D13): the six entries of `SoundConstants.SOUND_LEVEL_LU`; `NO_DISTANCE_LOSS_BUSES`; `measure_watch_loudness.gd -- --write`, then `git diff --stat` on the four tables that exist (expect nothing), then `-- --verify`. Record each line's reading and gain, and the tool's run time before and after.
- [x] **T8. The voice** (AC 5; D12): `SpanGeometry.ally_place()` with its two constants; `SfxAudio` (`ALLY_CALLED`, the place, no distance loss, its header comment).
- [x] **T9. The theme, the caption and the forearm** (AC 5, 8; D16 to D18, D22): `WatchTheme` (the style, its constants, the header comment); `watch/night/caption.gd`; `night.gd` (the caption, `caption()`, `command()`, the header comment); `HandsView.PLACE`.
- [x] **T10. The bot** (AC 9; D21): `NightBot.calls` in `paths()`; `tests/watch/ally_check.gd`; in `test_bot_nights.gd` the per-tick check on every path, its can-fail tests, the reach test of the new path with its ticks written out, `_seeds_of()` and the two-seeds test. Record the bot file's run time before and after.
- [x] **T11. The show-me setups** (AC 10; D19, D20): the two rows and builders with named constants; `DebugTools.prepare_night()` for `caption`; the test that every night the game can open has the ally (D1).
- [x] **T12. The recording sheet and the trim tool** (AC 6; D15): `game/audio/watch/ally/RECORDING.md`; `source_audio/ally/README.md`; `game/tools/trim_ally_lines.py`. Try the tool on six made-up recordings in the scratchpad (`--source`, `--out`): tones of different lengths and levels with quiet before and after, one of them stereo at 48 kHz, one with a click of noise in the leading quiet. Record for each: its length before and after, its level after (all six within 0.5 dB), that it is mono, 16-bit, 44.1 kHz. Then the three refusals (a source missing; a file that is not a WAV; a file of silence), and that `--check` wrote nothing. Never run it against the real `game/audio/watch/ally/`.
- [x] **T13. Docs**
  - [x] `game/WATCH.md`: a section "The ally and the caption" (who the ally is, when a call comes, one call at a time, the caption, where the voice comes from and how loud, that all of it is measured and not heard); the two setups in the form Sonlm uses (*Debug > Customize Run Instances > Main Run Args*: `-- --show=ally_calls`), what each plays and the questions M1 to M9, one plain question each; what each of the nine older setups now also sounds; the forearm's new place; the stand-in tones and the procedure for the day the recordings arrive (D15); the loudness tool's new lines; the show list; CI's time (point to `project-context.md`, do not quote it twice).
  - [x] `_bmad-output/project-context.md`: the ally (the rule, its two marks, the queue, `AllyState`, the two events, `NightDef.ally_calls`, `StartState.lines`, `sim.cue_mode` and `set_option`); facing (`LookRules.faces()` and its point); `WaveRules.wave_of()`; Sound (the six rows, `ally/`, the voice's place, `NO_DISTANCE_LOSS_BUSES`, the level, the tones, uncompressed); the caption and the theme's new style; the forearm's place and the band; "No HUD at night" (the caption now exists); CI's time and counts; "Last Updated".
  - [x] `tools/ci.sh`: only its comments on what the loudness step covers and how long it takes. No step changes.
  - [x] `deferred-work.md`: DW-62 gains the wording owed below; DW-66 gains the ally's voice; DW-68 gains `audio/watch/ally/loudness.json`; DW-75 gains that the speaker listens will have the ally's tone and caption in them, which the headphone listens did not, and M10 of this story; DW-9 gains where the sheet and the tool are.
- [x] **T14. Undo each rule** (project-context.md, Testing Rules). In copies of `game/` in the scratchpad, each with its own `XDG_DATA_HOME`, break one thing at a time from a script and run the named test files. The list is under "Undo list". Every catch must be a failed check by the runner's own FAIL line, never a file that did not load. Fix every survivor. Write "undone N, caught N" in the Debug Log.
  - [x] **The nine older setups' cries are untouched:** the traces saved in T0 against the same runs on the final tree, with the `ALLY_` lines taken out of the new ones. The rest must be the same lines.
  - [x] Compare the editor's warnings before and after (raised to errors in two scratch copies' `project.godot`): a headless run does not show them.
- [x] **T15. Measured checks, then `tools/ci.sh`** on the final tree (background), then the end-of-story chores of `_bmad/custom/gds-dev-story.toml`. After the final CI, touch nothing under `game/` until the commit has landed.
  - [x] **The caption frame at 1080p (AC 8).** `--write-movie` writes 1280×720 frames whatever the window's size, and the server has no screen grabber, so use story 1.7's way ("Frames at 1080p" in its file): in a scratch copy of `game/` only, add a scene whose script instances `res://watch/main.tscn` as a child, waits 1000 drawn frames and `RenderingServer.frame_post_draw`, saves `get_viewport().get_texture().get_image()` as a PNG to a path taken from an environment variable (an unknown launch switch is a setup problem), and then calls the child's `leave()` (the wind is sounding: never `quit()`). Run it with `xvfb-run -a -s "-screen 0 1920x1080x24" godot --path <copy> res://<that scene> --resolution 1920x1080 --fixed-fps 60 -- --show=caption --seed=1`. Check the image is 1920×1080 before reading it. Frame 1000 is tick 1000: the long line's caption, the forearm up. Record: the caption's text rows and columns in screen px (expected: baseline row 951, the line centred on column 960), the outline's width in screen px on each side of a stroke (target 3; D17), the forearm's lowest row (expected about 875, and above the band's row 892), and that nothing else is drawn over the view but the debug aim aid. Say beside it that the renderer is Forward+ on llvmpipe. Whether it is easy to read is M6 and M7, not this.
  - [x] The same moment at 720p from the chores' usual `--write-movie` command (`--fixed-fps 30 -- --frames=<n> --show=caption`), for the record.
  - [x] From a headless run of `ally_calls` with `--fixed-fps 60 -- --frames=6300 --show=ally_calls --trace --seed=1` (no render: only the trace is read), long enough for wave 4's Diver: the `ALLY_CALLED` lines and their times against D19.
  - [x] From a render of its first 400 frames with the sound track (`xvfb-run`, `--write-movie`, `--fixed-fps 60`, ended with `-- --frames=400`; the first call is on tick 180): the first tone's level in each ear. The warden faces the far pier, and the ally is 18.5 m behind and 2 m to the right, about 6° off straight behind, so the two ears should be close. Then the same from a scratch copy whose setup starts the warden turned a quarter turn, the town on the right: the right ear should be the louder one. Record both pairs as RMS levels. They say which ear is louder, not what is heard: M4 and M5 are Sonlm's.
  - [x] These are measurements. M1 to M10 are sound and reading: list them as NOT verified.

### Review Findings

Code review of 2026-12-17 (gds-code-review; Blind Hunter, Edge Case Hunter, Acceptance Auditor, each run twice, once on Claude Opus 5.5 and once on Claude Fable 5.2, the model that wrote the story: Sonlm's choice again; the diff `3d1fac1..de2ba13`, 92 files, 6,226 lines, in one run; this file was the spec). The two hunters were given the `game/` and `tools/ci.sh` part of the diff (5,686 lines); the records part (540 lines) went to the auditors, and to the Edge Case Hunters only for their last step. All six read their whole part and returned their findings in their reports. 79 findings came in (44, 17 and 18); 42 were left after merging the same finding from up to five reviewers: 1 decision, 18 patches, 2 deferred, 21 dismissed. Neither auditor found a criterion or a decision unmet. Each marked some only partly met or not to be judged headless: AC 5 and D17 (the outline's drawn width is held by no test), AC 6 and D15 (the trim tool was tried on made-up recordings only; the two undeclared departures below), AC 8 (the 1080p frame is not in the repository), AC 9 (no bot night in wave 6) and AC 10 (the listens are Sonlm's). One manual check is recorded as verified, M8, on frames (the first dismissed line below). Both Edge Case Hunters found no unhandled path in the sim, the caption or the voice: their findings are in the trim tool, the test help and the texts. The reviewers ran no engine and no test. In triage the doubtful ones were read against the code (the placed players' count, the shared WAV reader, `Main`'s order, the loudness tables' rounding, GD-74's words), and one run was made, a trace of `cry_rooms`, which showed the printed trace in `WATCH.md` to be from before the story. One finding was moved on the advisor's word before Sonlm saw it: "exactly 1.5 m" had been sorted as a change of the rule to `<=`; D4 says "under", so the rule stays and a test now stands on the boundary. After Sonlm's two answers (each the recommended option) every patch was applied, in a scratch copy of `game/` first and then copied over. Undone 44 single changes as the code now stands, each alone in a copy against its test: 44 caught, each by a failed check in a file that loaded (one survived at first: the check found a line with no warning whatever its name, and a can-fail case was added for it); and 16 changes to the trim tool against its self-test, 16 caught. The twelve test files changed or touched ran whole in the scratch copy (1,771 checks, none failed; the bot nights 457 of them), the 27 smoke runs as CI makes them were clean, and with the editor's script warnings raised to errors in two scratch copies (the tree before and after the fixes) no file gained a warning. **Nothing that plays or shows is changed**: no rule, constant, clip, table, style or place. Under `game/watch/` the fixes are three comments (`watch_theme.gd`, `ally_state.gd`, `ShowSetups.NO_BED`) and one `--show=list` row.

- [x] [Review][Decision] How the three lesson lines are to be said is not what D15 says, and nobody chose it — D15: the sheet tells Sonlm to "say each as a call across a bridge, not a whisper". `RECORDING.md` says that of the three level calls only, and of `lesson_open`, `lesson_yes` and `lesson_again`: "said to someone standing beside you: firm and calm". It is not among the declared departures (both auditors). It decides what Sonlm records. [game/audio/watch/ally/RECORDING.md:27] Done: Sonlm chose "Calm, as the sheet says" (the recommended option; declined: all six called across the bridge, as D15 first said). The sheet stays as built; D15 and "Decisions taken with Sonlm" now say so, and DW-62 has the wording for story 5.10 and epic 6.

- [x] [Review][Patch] `AllyCheck` has no line for a call that starts later than it could, or out of turn, and none at all for a line with no warning (both Blind Hunters, four findings) — `problems()` holds the two marks, the level's line, "once", the gap between two lines, a drop only when busy, and "called or dropped by the 240th tick". An ally that keeps a due call waiting up to 239 ticks with nothing being said, or says the newest first, passes all forty seeded nights and every bot tick; only the tests with written-out ticks would see it. A `StartState`'s line (story 2.9's lesson lines go the same way) is checked for overlap only: one that is lost, said twice or said on a tick nobody asked for passes. Fix: the check keeps its own queue (each call from the tick it came due, in the sim's order: the dead by id, then the lines it is handed as [line, tick]); `late:` when the ally is free by the check's own arithmetic, something is queued and no line begins; `order:` when the line that begins is not the first queued; `unasked:` for a line with no warning that nobody handed in; a can-fail case for each. As `GateCheck`'s `late:` line in story 2.5's review. [game/tests/watch/ally_check.gd:128] Done: the check keeps its own queue and has `late:`, `order:` and `unasked:`, and for a line with no warning also `when:` and `missing:`. It takes the `StartState`'s lines (`expect_lines()`), which `_each_tick()` and the seeded nights hand in, and counts the lines said and dropped. Every tick of every bot path and all forty seeded nights pass it (of their 80 lines with no warning each was said or dropped, and some dropped). 27 can-fail cases where there were 17, beside the runs that must be clean. Not taken up: the check still does not hold an event's sound and place against its warning; the tests with written-out ticks do.
- [x] [Review][Patch] `AllyCheck`'s facing has another slack than the rule's (four reviewers) — the check counts up to 45.0005 degrees as faced; `LookRules.faces()` compares cosines with 0.00001 of slack, which is about 45.0008. A cry between the two at a 4 s mark is faced for the sim and not for the check: a false `missing:` on some later seed or path. Fix: the check compares cosines with the same 0.00001 written out. [game/tests/watch/ally_check.gd:103] Done: the check compares cosines with 0.00001 written out, and a test holds the rule and the check to the same answer on a fan of places a hair either side of 45 degrees and of 1.5 m.
- [x] [Review][Patch] No test stands on exactly 1.5 m (the Blind Hunter on Opus) — D4 reads GD-74's "within 1.5 m" as "under 1.5 m" and the code does that (`distance < FACING_NEAR`), while "within 45 degrees" counts the angle itself. The tests are at 1.4 and 1.6 m, so `<=` would pass them all. Fix: a test at exactly 1.5 m that holds D4's reading, in `test_look.gd` and in `AllyCheck`'s can-fail cases; the two readings of "within" go into DW-62. The rule is not changed. [game/watch/sim/look_rules.gd:62] Done: `test_look.gd` and the check's own facing test stand on exactly 1.5 m (not near), and on 45.0006 degrees (counts) and 45.001 (does not), which holds the slack's size too. DW-62 has the two readings of "within".
- [x] [Review][Patch] `test_ally.gd`: "the cue mode is among the values" cannot fail (the auditor on Opus, the Blind Hunter on Fable) — `checksum_values().has(NightTypes.CueMode.EVERYWHERE)` asks for the number 1, and `next_dead_id` is 1 at the same level of the list. The check before it (two nights that differ in the mode alone differ) holds the rule. [game/tests/watch/test_ally.gd:546] Done: the two nights' lists of values differ in one place alone, and there they hold the two modes.
- [x] [Review][Patch] `test_ally.gd`: "a queued call's warning: the same line for two different rails" builds the same night twice (the Blind Hunter on Fable) — only "twins agree" and one written-out `values()` follow. No pair of nights shows that a queued call's warning reaches the checksum. Fix: the second night with the other rail; the checksums differ while the queued line and its wait are the same. [game/tests/watch/test_ally.gd:579] Done: a Grappler of wave 4 behind the warden, under the left rail in one night and the right rail in the other, its call waiting behind the long line after its warning has ended. On tick 2200 the two checksums differ and everything but the ally's values is the same.
- [x] [Review][Patch] No test holds that every kind's warning is longer than the 4 s mark (the Blind Hunter on Fable) — the two marks fire only while the dead is listed (D6: "every warning is 6 s or longer, so both marks fall inside it"). A warning tuned to 4 s or under would never be called from wave 4 on, with no fault and no red test. Fix: a test over every `DeadKind`. [game/tests/watch/test_ally.gd] Done: one check for each of the four kinds, against 240 ticks written out.
- [x] [Review][Patch] The trim tool's write is not "all six at once, or nothing" (four reviewers) — one loop writes each clip and removes that line's stand-in. A write that fails at the third line leaves two real clips beside four tones: the setup problem the tool's own text says it prevents. Fix: all six are written under other names first, then put in place, and only then are the stand-ins removed. [game/tools/trim_ally_lines.py:222] Done: `write_all()` writes the six under `<name>.writing`, then puts them in place, and only then removes the tones; a write that fails takes the partly written ones away, says so, and leaves the folder as it was. The self-test tries it with a folder in the third clip's way.
- [x] [Review][Patch] The trim tool ends in a traceback on a recording under 50 ms that holds sound (three reviewers) — the levelling counts 50 ms frames; a clip shorter than one has none, and `db.max()` raises outside the one `try`. Fix: such a recording is refused by name with the others ("holds no line"). [game/tools/trim_ally_lines.py:131] Done: such a recording "holds no line (no sound, or under 50 ms of it)" and is named with the other refusals; one under 30 ms too.
- [x] [Review][Patch] The trim tool says nothing in four cases a laptop microphone makes likely (both Blind Hunters) — (1) the peak limit lowers a line, which then is under the -18 dBFS of the other five; (2) the recording is clipped (samples at full scale); (3) nothing was trimmed, because the room's noise is within 35 dB of the voice; (4) a click louder than the voice sets the level the trimming counts from, and soft ends of the line are cut. Fix: the trimming counts from the loudest 10 ms that is part of a 30 ms run; a notice beside the line's printed row for each of the first three (not a refusal: Sonlm's time is not spent on a re-take the listener may not need), and the procedure in `WATCH.md` says what to do on a notice. [game/tools/trim_ally_lines.py:97] Done: the trimming counts from the loudest level that three 10 ms frames in a row all reach, so a click louder than the voice no longer sets it. A `NOTICE` under the line's printed row for a clipped recording (8 samples at full scale or more), for a line that is 90% of its recording or more, and for a line the peak limit lowered; the clip is still written. `WATCH.md`'s procedure says what to do on each.
- [x] [Review][Patch] The trim tool has no trial that can be run again, and one undeclared departure (four reviewers) — it was tried once by hand on six made-up recordings (Debug Log), and the fixes above change it. D15 says to reuse `cut_cries.py`'s `frame_db()`; the tool has its own `frame_levels()` (that one's frame is fixed at 50 ms; trimming needs 10) with no line saying so. Fix: `--self-test` builds the made-up cases in memory and checks span, length, level and each refusal and notice; `WATCH.md`'s procedure runs it first. It is no CI step: CI runs no Python tool. The line on `frame_levels()`. [game/tools/trim_ally_lines.py:90] Done: `--self-test` (21 checks on made-up recordings, in memory and in a temporary folder: the span, the length, the level, the click, the three refusals by file and the two by length, the three notices, `--check`, a failed write, and the whole run with a stereo 48 kHz recording among the six); `WATCH.md`'s procedure runs it first. `frame_levels()` says where it comes from and why it is not `frame_db()`. Undone 16 single changes to the tool, each alone in a copy against the self-test: 16 caught by a failed check. Three were not at first: the self-test read the tool's own constants for -18 and -1 dBFS (now written out), and two refusals ended in an error where a failed check is wanted (now reported as one).
- [x] [Review][Patch] `RECORDING.md`: nothing on a quiet room or on stepping back for the shouted lines, and no test holds the sheet to the lines (the Blind Hunter on Fable) — the sheet's file names and words are a hand copy of `AllyLines`; a caption reworded later would leave Sonlm recording the old words. Fix: two lines in "How to record"; a test that each line's file name and caption are a row of the sheet. [game/audio/watch/ally/RECORDING.md:30] Done: two lines under "How to record"; `test_ally_lines.gd` holds each line's file name and caption to a row of the sheet's table, and the table to six rows.
- [x] [Review][Patch] Five test comments and labels say another number than the code beside them (five reviewers) — `test_trace.gd:261` "on tick 100" (200); `test_span_geometry.gd:306` "34.5 m" (the check holds 33.5); `test_bot_nights.gd:2457` "81 ticks after" (80); `test_look.gd:241` "one metre ahead and one to the side" (1.5 m); `test_show_setups.gd:1135` "five calls fall among the five beginnings" (two do, as `WATCH.md` has it). Done: the five texts say the code's numbers.
- [x] [Review][Patch] `ally_calls`' text says "round two also has sobbing", and M1 asks about "each cry" (the Edge Case Hunter on Fable) — recomputed: the nest starts on tick 2940 and sobs on 2940, 3396, 3812, 4189, 4526, 4824 and 5082; round three runs from 3600 to 5399, so five of the seven sobs are heard in round three, and the warning is called once (3060). Asked as written, M1's answer is "no" for a rule that works. Fix: the paragraph, the `--show=list` row and M1's wording (after each whisper, each shriek and the first sob). [game/WATCH.md:503] Done: the paragraph and M1 in `WATCH.md`, the `--show=list` row, and Run A and M1 under "Manual checks for Sonlm" above. M1 now asks about each whisper, each shriek and the first sob.
- [x] [Review][Patch] The eight older setups' own paragraphs do not say that a tone now comes 2 s into each warning (the auditor on Opus; the Blind Hunter on Fable for the comment) — D1: "tell the listener in `game/WATCH.md`". It is told in one bullet of story 2.6's section and in `four_warnings`' paragraph; `cry_turn`'s still says "only your turning changes it". `ShowSetups.NO_BED`'s comment still gives "would differ in two ways at once" as its reason, which D1 says no longer holds. Fix: one sentence in each of the eight paragraphs; the comment. [game/WATCH.md:217] Done: a sentence in `cry_turn`, `cry_rooms`, `cry_distance` and `ambience`, and one under the four `warning_*` setups; `NO_BED`'s comment. Found while doing it, by a run: the printed trace of `cry_rooms` in `WATCH.md` was from before the story and had no `ALLY_CALLED` line; it is printed again (calls at 2.5 and 11.0 s).
- [x] [Review][Patch] "The words are the one thing drawn over the night view (with the small aim dot)" leaves out what M6 will show (the Edge Case Hunter on Fable) — the aim aid also writes `deck` or `rail` under its dot when one is within reach, and draws a ring during a hold; M6 is "looking down at the deck". Fix: both sentences of `WATCH.md`, and M6's text says the small word under the dot is the debug aid. [game/WATCH.md:545] Done: both sentences, and M6's text here and in `WATCH.md`.
- [x] [Review][Patch] The outline's "a quarter of `outline_size` on each side" is written as an engine rule, and the builder's own readings are not a straight line (both auditors, both Edge Case Hunters' claim check) — sizes 2 to 12 drew 0.61, 1.39, 2.16, 2.97, 3.86 and 5.67 screen px: a quarter holds at 8, the size used, and 12 drew a quarter more than the rule gives. The three texts list sizes 2 to 10 only. Fix: `watch_theme.gd`'s comment, `project-context.md` and `WATCH.md` say what was measured, that it holds at 8, and that another width is measured on a frame, never worked out from the constant. [game/watch/screens/watch_theme.gd:49] Done: `watch_theme.gd`'s comment, `project-context.md`, `WATCH.md` and the theme test's comment give the six readings, say the quarter holds at 8 and is not a straight line, and that another width or text size is measured on a frame. DW-62 has it for `DESIGN.md`. The constant and the style are not changed.
- [x] [Review][Patch] Four texts of the record — (1) the Debug Log's bot-file line still has "(before: to measure on base)" beside 7 min 48 s, with 7 min 15 s further down; (2) T1's first line does not say for which test files the order was kept, as it asks; (3) the Completion Notes say `AllyCheck`'s "counts are asserted" on every bot path: they are for `calls` and `cries`, and the `warnings` and `crowd` paths hold their calls by their event lists; (4) `ally_state.gd` says an id leaves `asked` "when its warning has ended": it leaves when its dead is gone, which is the same tick today. Done: the four texts (the Debug Log's line, T1's line, the Completion Notes' sentence on the counts, `ally_state.gd`'s comment, which now names DW-79).
- [x] [Review][Patch] Three detail texts in `test_ally.gd` would raise on the very run they are for (the Edge Case Hunter on Fable) — a check's detail is worked out before the check: `_event_text(dropped)` with no event, and `.front()` on an empty list, end a failing run in a script error and skip the checks after it. [game/tests/watch/test_ally.gd:258] Done: `_span()` and `_event_or_none()` give "none" and "no event"; six detail texts use them.
- [x] [Review][Defer] `AllyRules.say()` does not ask whether the ally is free [game/watch/sim/ally_rules.gd:71] — deferred to story 2.9, DW-78. Its one caller asks first, and the undo pass deleted `line_ticks = 0` there as a line that writes what is already so. Story 2.9's lesson is its second caller: a line said while another runs would take over that line's ticks.
- [x] [Review][Defer] The marks count every one of the dead as in its warning, and `asked` is emptied by presence [game/watch/sim/ally_rules.gd:129] — deferred to story 3.1, DW-79. Right while the dead exist only in their warning (until epic 3). Once one outlives its warning, `ticks_left` counts something else and its id stays in `asked`.

Dismissed, each with its reason; Sonlm may overrule any of them:

- **M8 is recorded "verified on a virtual display"** (both auditors asked for Sonlm's ruling). T15's last line and `project-context.md` say never to report a manual check as verified; Sonlm's end-of-story chores (`_bmad/custom/gds-dev-story.toml`) tell the builder to judge on frames what a frame can show and to write exactly those words, as every story since epic 1 has. The builder said so in the Completion Notes, kept M8 in what is asked of Sonlm, and claimed nothing heard and nothing about reading. For story 2.7: its last task is worded as the chores are.
- **A `StartState` line is taken only on its exact tick** (a sim begun past it would keep it for ever): every `NightSim` starts on tick 0, and a tick under 0 is `ally.bad_start`.
- **`NightBot.calls()` writes into the def it is given, and its test reads that back:** as `crowd()` does since story 2.5; the same check asks `timetable_problems()`, and the starts, calls and drop are held tick by tick.
- **`night.command()` does nothing before `setup()`:** `Main` sets a night up (`main.gd:271`) before it prepares it (`:304`), and a test holds the silence.
- **The voice's player notes the warning's `along`, not the ally's:** it is never read for a sound that loses nothing with distance, and D12 says not to hand it a made-up one.
- **The ally's lines share the eight placed players with the ropes:** a rope is 102 ticks long and two start 90 apart at the least, so two overlap at most, with one line.
- **"Folds it to mono" with no fold in the tool:** `cut_cries.read_wav()` folds, and reads 24-bit and float files.
- **A gain of -0.1 where target less measured gives -0.2:** the table's three fields are each rounded to 0.1 (the rope's table since story 2.4: -0.8 beside -19.4 and -18.5).
- **`ally_calls`' 120-frame smoke run ends before its first call:** `caption`'s run says a line on tick 60, and the tests run both setups whole.
- **Text widths and rows written out "as measured":** the font is bundled, and the read-out's tests have stood on such numbers since story 1.7.
- **A queued call is still said when the warden has turned to the cry, or after its warning ended:** D6 and D7, as the GDD has the rule (facing is judged once, at 4 s); story 2.11 counts on a call as late as 8 s in.
- **No test measures the outline on drawn pixels:** CI renders nothing. M6 and M7 judge it on the laptop.
- **The seeded nights have no nest judged at 4 s and none under a mode change:** the written-out cases have (a nest in wave 4, faced and not, from three places); a nest is 2,400 ticks of every night it is in.
- **About 25 test nights run 2,400 ticks to reach wave 4, and `ally_calls` is run three times:** about 25 s of CI's 18 min, and every one of those tests writes its ticks out.
- **No bot night reaches wave 6:** criterion 9 asks for four waves; waves past 4 follow wave 4, held at wave 7.
- **`wave_of()`'s `is_finite()` survived its undo:** said in the code and in the Debug Log; rounding a number that is not finite is not defined, so the check stays.
- **`LookRules.FACING_SLACK` is a number outside a constants script:** declared; a float slack, not a rule number.
- **The declared departures** (file names with `_1`, six waves of 30 s, `outline_size` 8, T1's order): each is in the Completion Notes and DW-62.
- **The older setups' `--show=list` rows do not name the ally:** a row says what its setup is for; the ally is in every night, and each setup's paragraph says so after this review.
- **Numbers measured on the older setups' renders may be stale:** they are levels and steps of the cries themselves; the story traced the nine setups before and after (the same event lines, the calls added).
- **Record slips with no consequence:** the commit's minute, the File List without the memory notes of the next commit, "Last Updated".

## Dev Notes

### What this story is

Until now a warning was only its own sounds. This story adds the third cue for a cry's level: the ally's shout, 2 s in, with its words on screen. It adds the rule that the ally fades to a safety net from wave 4 (a call only for a warning the warden has not turned toward by 4 s), the rule that the ally says one thing at a time and drops what is too late, the first text ever drawn over the night view, and the six lines as stand-in tones until Sonlm records them.

It has four parts that can each be green on their own: the sim (T2 to T5), the sound (T6 to T8), the caption with the forearm (T9), and the proof (T10 to T12). Nothing here is hard engine work. The risk is in exact ticks (what "within 4 s" means at its boundary), in a call firing twice or never when the cue mode changes, and in the older tests and setups that now also have the ally.

### Trial results (scratch scripts in a copy of `game/` at `9d51dff`, 2026-12-16, Godot 4.7.2 headless, Dummy audio driver)

**The caption's type** (the theme's typeface, weight 600, lining figures, 0.10 em between glyphs):

| Size | Canvas px | Glyph spacing | Ascent | Descent | Rows on a 720 canvas, baseline 634, with a 2 px outline | Widest line (`lesson_open`) |
|---|---|---|---|---|---|---|
| `caption-small` (42) | 28 | 3 | 26 | 9 | 606 to 645 | 468 px, 36.6% |
| `caption` (48) | 32 | 3 | 30 | 10 | 602 to 646 | 521 px, 40.7% |
| `caption-large` (60) | 40 | 4 | 37 | 12 | 595 to 648 | 660 px, 51.6% |

- The six captions at 32 px: `Below!` 101, `Above!` 105, `In the walls!` 190, `Listen. When one calls, turn to it.` 521, `Yes.` 56, `Listen again.` 193 canvas px. 60% of 1280 is 768.
- Baseline: 720 − 32 (safe margin, 48 at 1080p) − 54 (`spacing.5`, 81 at 1080p) = 634. The label's top is 634 − 30 = 604. Both even.
- A `Label` whose theme type variation carries the constant `outline_size` 2 and the colour `font_outline_color` black reads both back, and its minimum size is the text's own (521 × 40): the outline is not counted in the label's size.

**The forearm on the canvas** (`HandsView` under a `Camera3D` with the engine's defaults, which are the night's: fov 75, keep height; the 8 corners of the skin through `unproject_position()`; the same at any pitch and yaw, since the forearm is the camera's child):

| `PLACE.y` | 1280×720: columns | rows | 1680×720: rows | 1280×960: rows (band from 835) |
|---|---|---|---|---|
| −0.130 (as built) | 446.6 to 833.4 | 452.8 to **626.0** | to 626.0 | to 834.6 |
| −0.110 | the same | 427.4 to 597.3 | to 597.3 | to 796.4 |
| −0.105 | the same | 421.0 to 590.1 | to 590.1 | to 786.9 |
| **−0.100** | the same | 414.7 to **583.0** | to 583.0 | to 777.3 |

- `unproject_position()` works headless in a `SubViewport` once the nodes are in the tree: from the first frame, not from a tool's `_initialize()` (that gives "Camera is not inside scene").

**The loudness tool on short tones** (four tones made as D14 says, rows added on `Ally`, imported uncompressed, `-- --only=/ally/`; 22 s for the four):

| Tone | Reading at 0 dB |
|---|---|
| 0.5 s | −19.51 LUFS |
| 0.6 s | −19.23 LUFS |
| 1.0 s | −18.88 LUFS |
| 3.0 s | −18.69 LUFS |

- All four have the same RMS (−18 dBFS); the reading falls by 0.82 LU from the longest to the shortest. The tool gave a number for each: a half-second clip is not too short for it. The cries' target is −19.4 LUFS, so the gains will be near 0 dB (about +0.1 to −0.7).
- A new `.wav`'s `.import` came out with `compress/mode=2`; set to 0 and imported again, the tool ran with no bad line.
- Not tried: the six real rows together in a full `--write` (T7 does it), and the stand-in script with its new rows (T6).

**The model** (a Python model of the gate of story 2.5 and of D6 and D7, with the tones' lengths; ticks):

| Case | What happens |
|---|---|
| A. One Grappler due on 30 | starts 30; `ALLY_CALLED` 150; the caption shows 150 to 269; the ally is free from 288 |
| B. Two Grapplers due on 30 and 120 | calls on 150 and 288 (the second waited 48) |
| C. Eight Grapplers due on 0 | they start on 0, 90, 180, 270, 361, 451, 541, 631; calls on 120, 258, 396, 534, 672, 810 (waited 0, 48, 96, 144, 191, 239); **the seventh, due on 661, is dropped on 901**; the eighth, due on 751, is called on 948 |
| D. `four_warnings`, wave 1 | starts on 30, 120, 210, 300, 391; calls on 150, 288, 426, 564, 702 (below, above, inside, below, below) |
| E1. Lines from a `StartState`: `ally_below` on 0, `ally_above` on 0, `ally_inside` on 36 | said on 0, 138 and 276: the third waited exactly 240 |
| E2. The third on 35 instead | said on 0 and 138; the third is dropped on 275 |
| F. `lesson_open` on 0, `lesson_yes` on 10 | said on 0 and 198 (the long line's caption is 180 ticks) |
| G. A Grappler that starts on 1830 with waves of 600 ticks (wave 4) | not faced on 2070: `ALLY_CALLED` 2070; faced: nothing |

The model is not the engine. Write these ticks out in the tests; where the first run differs, find out which is wrong before changing either.

### What the older setups sound now (D1: Sonlm's choice; tell the listener in `game/WATCH.md`)

Every warning in them is called 2 s in, with a tone from the town pier and a caption, for their first three waves; all nine are built from `one_night()`, whose waves are 2 minutes, except `four_warnings` (50 s).

- `cry_turn`, `cry_rooms`, `cry_distance`, `warning_grappler`, `warning_diver`, `warning_nest`, `warning_tune`, `ambience`: each runs under 6 minutes, so it stays in waves 1 to 3 and every warning is called. In `cry_turn` that is a tone 2 s into each 4.3 s whisper (ticks 150, 540, 930, ...). They still play no wind (`ShowSetups.NO_BED` is not touched).
- `four_warnings`: in waves 1 to 3 five tones fall among the five beginnings, at 2.5, 4.8, 7.1, 9.4 and 11.7 s of each wave. With the rope at 4.8 s and the second shriek at 5.7 s (code review of story 2.5) that is twelve sounds in the first 12 s. In waves 4 and 5, facing the far pier, only the two warnings behind are called, at 6.0 and 9.0 s.
- The listens still owed on these (DW-75's speaker sitting; M1 and M2 of story 2.5) will have the ally in them. The headphone listens of 2026-12-10 did not. When a listen is asked, say so in the question.
- CI's step "a night leaves while a cry sounds" runs `cry_turn` for 90 ticks: the first call is on tick 150, so the step is not moved.

### Current state of the files this story changes (read 2026-12-16 at `9d51dff`)

- **`watch/sim/night_sim.gd`** (422 lines). `_step_voices_and_ally()` (step 12) is `pass`; its comment says the ally is story 2.6's. `checksum_values()` lists every stored fact in a fixed order; the comment above `checksum()` names each. `_apply_start()` ends with `_apply_warnings()`; `_apply_timetable()` follows it in `_init()`. `sim.holds` is the one option today. Preserve: the order of the 13 steps, that nothing is emitted while building, and that a second sim of the same seed and inputs gives the same checksum.
- **`watch/sim/hold_rules.gd`**: `take()` matches the command's kind; `_set_option()` takes `HOLDS` and reports `sim.bad_input` for anything else. Preserve everything it does for `HOLDS` (a change cancels the running hold and lowers the forearm).
- **`watch/sim/wave_rules.gd`** (118 lines): `due_tick()`, `numbers_problem()`, `entry_problem()`, `timetable_problems()`, `warning_of()`, `tick()`. Its header says no wave event is emitted and nothing about waves is stored. That stays true; `wave_of()` is one more pure function.
- **`watch/sim/dead_rules.gd`** (232 lines): `event_at(kind, dead_kind, section, side, pier, geometry)` builds an event with a warning's kind, level, place and along and no id: use it for the two new events. `warning_ticks(kind, ticks)` gives a warning's length. Nothing in this file changes.
- **`watch/sim/look_rules.gd`** (48 lines): `target()` and `view_direction(yaw, pitch)` (`(-sin(yaw)·cos(pitch), sin(pitch), -cos(yaw)·cos(pitch))`). `faces()` joins them.
- **`watch/sim/night_types.gd`**: `Cue { POINTER, PHYSICAL }`, `Option { HOLDS }`. Its header says no value is added before a rule needs it: `CueMode` gets all three values because the setting is one three-way value and Ears only already has a rule here (it behaves as In the light).
- **`watch/sim/night_def.gd`, `night_defs.gd`, `start_state.gd`, `night_ticks.gd`, `night_event.gd`, `night_command.gd`**: plain additions (D1, D3, D8 to D10).
- **`watch/content/sound_cues.gd`** (71 lines): six rows today; the wind's is the only one whose class is not `POINTER`. Its header's story list and the comment above `ROWS` gain the lines.
- **`watch/sound/sfx_audio.gd`** (142 lines): "the placed sounds that are not cries". `on_tick()` handles `SOUNDED` only. `_start()` looks the dead up and reports `sound.unknown_dead` when there is none; `_write_mix()` always adds `CryMix.distance_db()`. Eight players, each set up by `SoundSetup.configure_cry_player()`; a ninth sound takes the player that started first. Preserve all of the rope's behaviour and its tests: the ally's branch is beside it, not instead of it.
- **`watch/sound/sound_constants.gd`** (314 lines): `SOUND_LEVEL_LU` has the tune, the rope and the wind; `UNPLACED_BUSES` is `[AMBIENCE]` (the ally is **not** added to it: its voice has a place). `ALLY` is a bus of the layout already, with no effect.
- **`watch/sound/watch_sound_library.gd`** (189 lines): reads every row that is not a cry by its clips column. No change: six more rows are six more sounds it reads, and their folder's table.
- **`tools/measure_watch_loudness.gd`** (785 lines): no code change expected (D13). It stops on a sound the library reads that has no `SOUND_LEVEL_LU`. If a test of its measuring order writes the sounds out, that test gains the six.
- **`tools/make_watch_stand_ins.py`** (484 lines): `STAND_INS` rows are `[folder, file name, maker, samples, credits heading, what it is, generator number]`; a maker takes only its generator. The tone's maker needs its length: bind it per row. Read the four rows' numbers before choosing six new ones. `credits_text(folder)` writes a folder's page; its "until story 5.9" wording needs the ally's variant.
- **`watch/screens/watch_theme.gd`** (143 lines): two styles (`WatchNumber`, `WatchLabel`), seven colours, `canvas_px()`, `even_px()`, `text_rise()`, `sharp_px()`, `build()`, `make_label()`, `_add_style()`, `_font()`. `_add_style()` sets font, size and colour only. Preserve the two styles exactly: the planning screen's tests have literal places.
- **`watch/night/night.gd`** (120 lines): `setup()` builds the span view, the warden, the forearm (a child of `$Warden/Camera3D`), then `CryAudio`, `SfxAudio`, `AmbienceAudio`, each added as a consumer in that order. `_unhandled_input()` sends presses and releases. There is no way in for a command from outside.
- **`watch/night/hands.gd`** (174 lines): `PLACE: Vector3 = Vector3(0.0, -0.13, -0.35)`, `TILT -0.35`, `SKIN_SIZE (0.27, 0.12)`. Its tests (`test_hands_view.gd`) write no place out, so the move breaks none of them; the new test is the first to project it.
- **`watch/debug/show/show_setups.gd`** (483 lines): 21 rows; `test_show_setups.gd` counts 21. Constants are named and commented per setup. `four_warnings` shows a timetable setup; `_warning_start()` gives a full span with the warden at `WARNING_ALONG`.
- **`watch/debug/debug_tools.gd`**: `prepare_night(night, show_name)` reaches the night by `call`, never by type, and checks what it gets with `is`.
- **`watch/debug/bot/night_bot.gd`** (679 lines): `paths()` lists every path; `crowd` is the pattern for a timetable path on the def it is handed (it sets the def's `wave_s`, `lull_from_s` and `timetable`). `_look(sim, yaw, pitch, each_tick)` and `_ticks()` are there.
- **`watch/debug/trace.gd`**: `DEAD_KINDS` lists the kinds whose line is about one of the dead; `_dead_line()` builds who and where.
- **`tests/watch/test_project_setup.gd`**: `_test_game_sound_credits` writes the four folders beside `cries/` and their one clip each; `ally` and its six join, and the rule for a stand-in's row.

### The sim

- **Step 12 is where the ally lives** (AD-34: "Voices, the ally, and the scoring marks for the log"). Step 5 has started this tick's warning, step 6 has counted every warning down and ended those whose time is up, step 1 has taken this tick's view and moved the warden. So in step 12 on tick T + 120 a warning that began on T has run exactly 120.
- A warning's run is `DeadRules.warning_ticks(dead.kind, sim.ticks) - dead.ticks_left`. A warning that began this tick has run 0.
- **Emit through `sim.emit()`**, in the order of D7's five steps: on one tick an `ALLY_CALLED` comes before an `ALLY_CALL_DROPPED`.
- **Pure queries take the pieces they read** (AD-67): `faces(feet, yaw, point)`, `wave_of(tick, def)`, `caption(ally, ticks)`. Only `tick()`, `say()` and `set_cue_mode()` take the sim, last.
- `AllyRules` may name `AllyLines` (`watch/content/` is allowed to the sim) and nothing in `watch/sound/` or `watch/night/`.
- **No `_:` arm on a level** in `call_line()`.
- `AllyCall.values()` and `AllyLineStart.values()` for the checksum, every fact in a fixed order, as `WarningStart.values()`.
- The facing test at the 4 s mark reads `sim.yaw` and `sim.warden.position` as this tick has them. A warden on a timed move (climbing, edging, crossing) is judged the same way: the view is still the player's.

### The sound

- A row first, then the clip, then its table, then the player (AD-45). The six rows: `[&"ally_below", "ally/ally_below", &"Ally", &"caption", NightTypes.Cue.ALWAYS]` and the same shape for the other five.
- `SfxAudio` keeps one fact more per player (whether its sound loses with distance) and takes the place from the geometry for an `ALLY_CALLED`. `_along_z` is not read for such a player.
- It plays a line's first clip (one clip per line; a second take would be `_2`).
- The gain goes on the player's `volume_db`, never on the `Ally` bus (a bus value has one owner).
- Nothing here plays through a plain `AudioStreamPlayer`, so the test runner's 0.3 s wait is not needed for it and a test that plays a line and returns is safe.

### The caption

- A `CanvasLayer` is allowed in a thin scene, but build it in code in `night.gd`, as the forearm is.
- Headless, `root`'s canvas is not 1280×720: a test of the caption's place opens it in a `SubViewport` of the size it is about.
- The text of a `Label` is set only when it changes; the place is worked out again then, and on the layer's size change.
- The debug aim aid also draws at the centre of the night view (DW-41). It is not this story's and stays; the caption sits far below it.

### Tests (one file per system; spec values written out literally, never read from the constants under test)

- **`test_ally.gd` (new, extends `WatchTest`).** Each test builds its own def with `ally_calls` true unless it says otherwise.
  - A Grappler due on 30 with no wave length: `ALLY_CALLED` on tick 150 exactly (GD-39: 2 s, 120 ticks), not on 149; its `id` and `sound` are `ally_below`, its `dead_id` the warning's, its level, section, side and along the warning's. A Diver gives `ally_above`, a nest `ally_inside`, the returner `ally_below`.
  - The caption: `AllyRules.caption()` is `ally_below` on ticks 150 to 269 and empty on 270 (UX-26: at least 2 s); for `lesson_open` (180 ticks) it shows 180 ticks.
  - The gap: model case B (the second call on 288, never 287); case F (198 after the long line).
  - The drop: cases E1 and E2 (240 waits and starts; 241 is dropped on its 240th tick); case C whole, with every tick written out.
  - Waves: with waves of 10 s, a warning that starts on 1799 (wave 3) is called at 2 s; one that starts on 1800 (wave 4) is not called at 2 s, and at 4 s is called only when not faced (case G both ways). A warning due in wave 3 that the gate makes start in wave 4 follows wave 4. Wave 7 follows wave 4.
  - Facing at the mark: the view turned toward the cry on tick T + 239 and away on T + 240 is called; away on T + 239 and toward on T + 240 is not.
  - Everywhere through `NightCommand.set_option(NightTypes.Option.CUE_MODE, NightTypes.CueMode.EVERYWHERE)` (AC 4): a faced warning of wave 4 is called at 2 s. Ears only behaves as In the light. A value that is no mode is `sim.bad_input` and changes nothing.
  - The mode changed between the marks, both ways: Everywhere at 2 s then In the light before 4 s, not faced: one call, not two. In the light at 2 s then Everywhere before 4 s, not faced: one call at 4 s.
  - A def with `ally_calls` false: no call, and a `StartState` line is still said.
  - A `StartState` line: said on its tick; a bad one (null, an unknown id, a tick of −1) is `ally.bad_start` and dropped, and the others are said.
  - The call for a warning that has ended: a Grappler of wave 4, not faced, with a `StartState` line keeping the ally busy until after tick T + 360: the call starts after `WARNING_ENDED` and carries the warning's facts.
  - The checksum covers the ally: two nights that differ only in a queued call, in `asked`, in `line_ticks`, in the cue mode.
  - Many seeds: on 40 seeds, a view that turns at random (the test's own generator) through warnings in waves 1 to 5, with `AllyCheck` on every tick.
- **`test_look.gd`**: `faces()`: straight at the point; 44° and 46° to each side (the test's own trigonometry); behind; a point 1.4 m away behind is faced and 1.6 m away is not; a point high above and far below the same flat spot gives the same answer; the pitch is not an input.
- **`test_waves.gd`**: `wave_of()`: tick 0 is wave 1; with waves of 2 minutes tick 7199 is wave 1 and 7200 is wave 2; a def with no wave length gives 1 for any tick.
- **`test_ally_lines.gd` (new)**: the six ids, captions and ticks written out; every line has a row in `SoundCues` on `Ally` with the class `ALWAYS` and the cue `caption`, and every row on `Ally` is a line; `call_line()` over every level; **each line's ticks against its real clip's length** (`roundi(stream.get_length() * 60)`, within 1; fails at 2), with a can-fail case; each caption's width in a 1280×720 `SubViewport` at the caption style, at most 768.
- **`test_night_sim.gd`**: the two new kinds against their Fields comments (the existing test walks every kind produced); `set_option` for the cue mode.
- **`test_trace.gd`**: the two lines, for a rail, a pier and a line with no warning.
- **`test_sound_cues.gd`**: the six rows written out; the test that every sound the sim can emit has a row gains the lines.
- **`test_sfx_audio.gd`**: an `ALLY_CALLED` plays the line's first clip on the `Ally` bus at `ally_place()`; its volume is the clip's gain with the listener 0, 15 and 34 m away along the span (fails at −9 dB for 15 m); the rope beside it still loses 0.6 dB a metre; the panning narrows within 2 m of the ally; an `ALLY_CALLED` with no dead in the night plays and reports nothing; one whose sound is no row is `sound.no_row`; a line with no clip plays nothing.
- **`test_span_geometry.gd`**: `ally_place()` is on the landing (inside `landing_box()` flat), 0.5 m from its town edge and its right edge, 1.6 m up; on a 4-section def the same distances.
- **`test_watch_theme.gd`**: the caption style against `DESIGN.md` written out (48 px, 600, 0.10 em, `#e9e2d2`, the outline `#000000` and 2 canvas px, `spacing.5` 81); the two older styles unchanged.
- **`test_caption.gd` (new)**: in a 1280×720 `SubViewport`: hidden with no line; after a tick whose state has `ally_below`, the label shows `Below!`, its baseline on row 634, its centre on column 640 within a pixel, its text's start on an even pixel; hidden again on the tick the sim's caption ends; events dropped on purpose and the caption still follows the state (AD-49); at 1680×720 the centre is column 840 and the baseline row 634; in a night screen it is a consumer and comes after the forearm.
- **`test_hands_view.gd`**: the forearm's projected bounds in a 1280×720 `SubViewport` under a camera of the night's own settings (read the fov from the night scene's camera, and write 75 beside it): its lowest projected point has a row number of 589 or less (rows count downward, so that is 6 px or more above the band), with the band written out (rows 595 to 648). Fails at `PLACE.y` −0.105 (590.1).
- **`test_show_setups.gd`**: 23 names; `ally_calls` (its timetable's entries and due ticks written out, no timetable problem, the warden's place) and `caption` (the six lines, their ticks, no warning; after `prepare_night()` and two ticks the forearm is raised with no input held and the Holds option is Press once; for any other setup `prepare_night()` queues no command); every night the game can open has `ally_calls` true.
- **`test_bot_nights.gd`** and **`ally_check.gd`**: D21, with a can-fail test for each line of the check.
- **`test_project_setup.gd`**, **`test_watch_sound_library.gd`**, **`test_main_flow.gd`**: the ally's folder, its six clips, their credits rows, 16-bit, no setup problem at start.

### Tests that pin what changes (change the test with the code, and say so in the record)

T1's throwaway copy gives the true list. Expected on it:

- `test_show_setups.gd`: the count of setups (21 to 23); any check that lists a setup's whole event stream.
- `test_bot_nights.gd`: the kinds produced; the older paths on `one_night()` now emit calls.
- `test_trace.gd`, `test_main_flow.gd`: a traced night that runs past a warning's 2 s mark.
- `test_project_setup.gd`: "beside cries/ the folders are ambience, bridge, town and tune"; a stand-in's row wording.
- `test_watch_sound_library.gd`: the real folders.
- `test_measure_watch_loudness.gd`: any written-out measuring order or list of tables.
- Not expected: the sim tests on `_def_with()` defs (`ally_calls` is false there). If one of them moves, find out why before touching it.

### Undo list (T14; at least one test must go red for each)

- The 2 s mark's tick (120 to 119 and 121); the 4 s mark's (240); the drop's (240 to 239 and 241); the caption's least length (120); the gap (18 to 17 and 0).
- "Wave 3 or less" (to 2 and to 4); `wave_of()`'s `+ 1`; its guard for a def with no wave length; the wave asked with the due tick instead of the start tick.
- The Everywhere clause taken out; Ears only made to call like Everywhere.
- "Not asked yet" taken out of the 4 s mark; `asked` never pruned; `asked` left out of the checksum.
- `faces()`: 45° to 44° and 46°; the 1.5 m clause taken out; the height or the pitch let in; the cry's place swapped for the span's end at a pier.
- The queue: the first due no longer first; two lines started on one tick; the drop made on the tick after; a dropped call left in the queue.
- `say()` not setting `sound`; the event built without the warning's facts; the facts read from `sim.dead` instead of the call (the ended-warning case).
- `ally_calls` not read; `StartState` lines made to ask it; the bad-entry guard of `_apply_start()`.
- `set_cue_mode()`'s guard for a value that is no mode; the cue mode left out of the checksum.
- Each line's caption, ticks and call line swapped with another's; `call_line()`'s return after the match made a real line.
- `SfxAudio`: the distance loss left on for the ally; the place swapped for the dead's; the dead looked up for an `ALLY_CALLED`; the row check taken out.
- `ally_place()`'s inset and height.
- The caption: its baseline's two terms, the centring, `sharp_px()` left out, shown from an event instead of the state, not hidden when the state has no line.
- The theme: each of the caption style's six facts.
- `HandsView.PLACE.y` back to −0.13 and to −0.105.
- Each of the two setups' constants; the bot path's waves and its two turns.
- Every guard, too. A guard whose state cannot happen is deleted; one that stays gets the test that reaches its state.

### Manual checks for Sonlm (each with its show-me setup)

Each M is asked afterwards as one plain question about what was heard or seen, with options to pick from, one question per thing to judge. Say what the ally is in the question: the word is the documents', and Sonlm asked what it meant on 2026-12-16.

- **Run A:** Main Run Args `-- --show=ally_calls`, on headphones. Each round is a whisper ahead, then a shriek behind. In round two a sobbing also begins from far ahead, 19 s in, and goes on through round three: seven sobs, one warning, called once, 2 s after its first sob (wording of the code review, 2026-12-17: five of the seven sobs are heard in round three with no call). Stand still facing the far pier for the first three rounds (a minute and a half). From the fourth whisper on, try both: turn to face a cry as soon as you hear it, and keep your back to one.
  - **M1:** in the first three rounds, did a short tone and its words come about 2 seconds after each whisper, each shriek and the first sob began? (The later sobs are the same warning and get none. Until the code review this read "after each cry began", which the sobs of round three would have answered "no".)
  - **M2:** from the fourth whisper on, when you turned to face a cry within about 4 seconds, did the tone stay away?
  - **M3:** from the fourth whisper on, when you kept your back to the shriek, did the tone still come?
  - **M4:** facing the far pier, where did the tone seem to come from?
  - **M5:** after turning to face the town, where did the tone seem to come from?
- **Run B:** `-- --show=caption`, the window filling the laptop's 1080p screen. Six lines of text come and go at the bottom of the view. The forearm is raised from the start; Tab lowers and raises it.
  - **M6:** looking down at the deck, is each line easy to read? (The small word `deck` under the aim dot is the debug aid's, not the ally's words: code review.)
  - **M7:** looking up into the dark, is each line easy to read?
  - **M8:** does the raised forearm stay clear of the words?
  - **M9:** the forearm now sits a little higher in the view than it did. Is that all right?
- **M10:** run A once on the laptop's speakers, with M1 to M5 asked again. This joins the one sitting of DW-75.
- **Owed later, not for this story's close:** when the recordings replace the tones, the six lines heard once in `--show=caption` (are the words the caption's, and are the six about equally loud?).
- The agent may render the setups, measure their sound tracks and read frames (T15). What is heard, and whether text is easy to read, is NOT verified until Sonlm says so. Record Sonlm's words as given.

### Wording owed (goes into DW-62 in T13; no planning document is edited by this story)

- GDD, Game Mechanics 8: the ally's voice comes from the town pier, as loud as a near cry at any distance (Sonlm, 2026-12-16); a call is dropped on the 240th tick after it was due if it has not started by then; a call can start after its warning has ended; which wave a warning belongs to is the wave running when it starts; when the cue mode changes during a warning, the marks still to come use the new mode and no warning is called twice; a second line starts no sooner than 0.3 s after the last caption went.
- GDD, GD-74: the point faced is the flat place of the cry (for a nest its pier's centre, not the span's end); exactly 45° counts.
- Architecture: `NightDef.ally_calls`; `StartState.lines`; `AllyState`; the two events and their fields; `sim.cue_mode` and `NightTypes.CueMode`; `LookRules.faces()`; `WaveRules.wave_of()`; `SfxAudio` plays the ally's line at `SpanGeometry.ally_place()` with no distance loss, and the wound must leave it out although it has a place (AD-17's wording); the clips column of an ally row is `ally/<line id>` and the files carry `_<n>` (Novel Pattern 2's example and "Game Assets" say otherwise); `caption.gd`'s class is `NightCaption`.
- `epics.md`, story 2.6: the file names; `ally_calls`' waves and what it plays; every older setup has the ally; the forearm moved.
- `DESIGN.md` / `EXPERIENCE.md`: the forearm's place was moved to clear the band, measured for `caption-large`; what `outline_size` had to be for a 3 px edge.

### Project Structure Notes

- New in `game/watch/sim/`: `ally_rules.gd` (`AllyRules`, named by the architecture), `ally_state.gd` (`AllyState`), `ally_constants.gd` (`AllyConstants`), `ally_call.gd` (`AllyCall`), `ally_line_start.gd` (`AllyLineStart`). Each extends `RefCounted` and names nothing outside `watch/sim/`, `watch/content/` and `WatchFaults`: CI's purity check reads them.
- New in `game/watch/content/`: `ally_lines.gd` (`AllyLines`), as the architecture names it.
- New in `game/watch/night/`: `caption.gd` (`NightCaption`), the architecture's file.
- New elsewhere: `game/audio/watch/ally/` (six clips with their `.import` files, `CREDITS.md`, `loudness.json`, `RECORDING.md`); `source_audio/ally/README.md`; `game/tools/trim_ally_lines.py`; `game/tests/watch/test_ally.gd`, `test_ally_lines.gd`, `test_caption.gd`, `ally_check.gd`.
- Eight new `class_name`s (with `AllyCheck`): run `godot --headless --path game --import` before the tests. Commit the `.uid` and `.import` files the import writes.
- `watch/core/` is a closed list: nothing is added there. No new audio node: the voice is `SfxAudio`'s.
- `RECORDING.md` sits in the game's audio folder because the criterion names that path. It is not a resource, is not imported and is not exported.

### Project Context Rules (the ones this story touches)

- Fully typed GDScript; `:=` only for `const X := preload(...)`. `##` on every script and every non-obvious member, saying why.
- `watch/sim/` is node-free. Time is whole ticks: constants are seconds with `_S`, turned into ticks once in `NightTicks`. A timed rule counts; nothing compares against the clock except the wave timetable.
- Store base facts only, and put every stored fact into the checksum. What can be worked out is worked out (the caption showing, the ally speaking, a warning's wave).
- Every rule has its numbered step (AD-34). The ally is step 12; nothing ticks outside the list.
- A phase change emits exactly one event, from the function that makes the change. Kinds are past tense, upper snake.
- A night's content is a `NightDef` built in code. A situation is set up only through a `StartState`, then commands and ticks.
- Every `match` on a level or a kind names every value, with no `_:` arm, and the return after it is a value none has.
- Every number that is a rule of play or of sound is a named constant with a `##` line citing its source and a unit suffix.
- A sound that is not a row of `SoundCues` cannot be played, and every row names its cue. The audio nodes decide nothing but which clip plays. Cues come from sim state, never from whether audio is playing: the caption follows the sim, not the player.
- Never balance with a bus volume. A bus value has one owner (AD-51).
- No HUD at night: the caption is the one thing drawn over the view (and the debug aim aid until epic 4). No font, size or colour override on a label; no script but `watch_theme.gd` writes a pixel size.
- A view reconciles with state every tick and uses events only for one-shot effects (AD-49).
- A fault is `faults.report(&"system.what", detail)`; no `assert`, no crash, no `print` in runtime code outside `watch/debug/`.
- `watch/debug/` is one-way: `Main` reaches it by `call`, never by name.
- Offline tools are Python through `uv`, with a PEP 723 header; never a runtime dependency.
- After adding or changing an asset or its `.import`: `godot --headless --path game --import`. After changing a clip or a sound level: the loudness tool with `-- --write`, then `-- --verify`.
- Tests: spec values written out; a test that installs the game's layout puts the default back in `_after_all()`; a layout test opens its screen in a `SubViewport`.
- Undo each rule, guards too; a catch is a failed check, never a file that did not load.
- Headless cannot check sound or what is easy to read: M1 to M10 are Sonlm's, each with its show-me setup, and are never reported as verified.
- Run CI and any commit touching `game/` in the background, one at a time (about 15 min). Never two engines on the real tree. Never wait on `pgrep -f`. A run that ends with `handle_crash` in its log is DW-71: run it again.
- A render of the game ends with `-- --frames=<n>`, never `--quit-after`.
- Commit on `ear-test-prototype` and push it after the commit (never `main`, never `--no-verify`, never a force push). The repository is public.

### Previous story intelligence (stories 2.2 to 2.5 and their code reviews)

- **Records say only what was measured.** Ticks, levels, rows, counts. Never "clearly heard", "reads well" or "comes from behind": those are Sonlm's.
- **A document must not state as fact what a listen is still to judge.** `game/WATCH.md` says what is built and measured, and names the check that will judge it.
- **A check that cannot fail is the usual review finding.** Seen in every story so far: a comparison of two literals, a count raised beside the check and not inside it, an expected value read from the sim's own state, a test whose name says more than it checks. Write expected ticks and names out.
- **A setup's text must name everything that sounds in it.** Story 2.5's review found a rope and a second shriek among "five beginnings" that the listening text did not mention. This story adds five tones to that same round: say so where the listener reads it.
- **Build in a scratch copy, test there, copy over once.** One whole CI, the commit's own. Its numbers go into the records in a second commit that touches nothing under `game/` or `tools/ci.sh`.
- **The crowd path taught what a long bot path costs:** 8,940 ticks on 20 seeds and two defs was 6 minutes of CI. A path no seed changes runs on one seed per def, with a test that two seeds give the same events.
- **A value that plays at 0 dB by default is a trap** (the wind without a table was 29 dB too loud). The ally's lines are near 0 dB by measurement, so a missing table costs little here, but the missing table is still a setup problem at start: do not hide it.
- **Print engine facts before relying on them**, and compare what is read back from an engine property with a tolerance (a 32-bit float).
- **A headless run does not show the script analyser's warnings.** Raise them to errors in a scratch copy's `project.godot` before Sonlm opens the editor: a new cast, a name that shadows an engine function or a parameter.
- **In the test runner** the engine's blend fraction is 1.0, no sound time passes for a placed player, and a lambda captures a local number by value.
- **The undo pass's judge** takes only the runner's own line (`FAIL  runner: <file>: does not load`) as "did not load". A change that comments out the first line of a statement continued on the next line does not load: put `false and` into the condition instead.
- **After the final CI nothing under `game/` is touched** until the commit has landed.
- **An interrupt stops background reviewers for good.** Not this story's, but the code review after it: tell Sonlm not to interrupt while they read.

### Git intelligence

The last commits are story 2.5 and its code review (`5dd3731` the story, `91fb772` the review's fixes, `8f20453` and `9d51dff` records). Patterns to follow: `watch/sim/wave_rules.gd` with `wave_state.gd` and `wave_constants.gd` (a rule script, its base facts with `values()`, its numbers); `warning_start.gd` (plain data with factories and `values()`: `AllyCall`, `AllyLineStart`); `content/sound_cues.gd` (a content table with `has()`, `row()`, `ids()`: `AllyLines`); `watch/sound/sfx_audio.gd` (the consumer this story widens); `watch/night/hands.gd` (a consumer that reconciles with state each tick); `tests/watch/gate_check.gd` (a per-tick check with its own arithmetic, handed plain values: `AllyCheck`); `watch/debug/show/show_setups.gd` (`four_warnings`: a timetable setup with named constants); `watch/debug/bot/night_bot.gd` (`crowd`: a timetable path on the def it is handed). No library was added to the project.

### Latest technical notes (Godot 4.7.2, pinned; no upgrade in this story)

Nothing was looked up on the web: the engine is pinned, and each fact below was printed from it in the trial.

- A `Label`'s outline is two theme items of the `Label` type: the constant `outline_size` and the colour `font_outline_color`. Set on a type variation, a label of that variation reads both back. The outline is not part of the label's minimum size.
- `Font.get_ascent(size)` and `get_descent(size)` on the theme's `FontVariation`: 30 and 10 at 32 px, 37 and 12 at 40 px, 26 and 9 at 28 px.
- `Camera3D.unproject_position()` works headless in a `SubViewport` once the camera is in the tree. A fresh `Camera3D` has fov 75 and keeps the height, as the night's has (`night.tscn` sets neither).
- A new `.wav` imports with `compress/mode=2` (lossy). `ResourceLoader.list_directory()` sees a clip only once it is imported.
- The loudness tool reads a 0.5 s clip; a shorter clip of the same level reads lower.
- `--write-movie` writes 1280×720 frames whatever the window's size (story 1.7): a 1080p frame is the window's own pixels, saved by a scratch scene.
- Not known, to be measured in T15: how wide `outline_size` draws (D17).

### Decisions taken with Sonlm

Asked during `gds-create-story`, 2026-12-16, each with what it is for. The first question had to be asked twice: it used the word "ally" without saying what it is, and Sonlm answered "What do you mean. What is ally." Asked again in plain words, with the ally described, Sonlm answered.

- **D1, the ally in the nine older listening setups:** "Put the ally in all of them". Declined: leaving the ally out of the nine (the recommended option: they would stay as heard, cries only); leaving it out only until the owed listens are in. Sonlm was told that the listens still owed would then differ from the headphone listens already done.
- **D12, where the voice comes from:** "From the town pier": it turns with the head, at the same loudness anywhere. Declined: no place, both ears alike (the recommended option); the town pier and quieter with distance.
- **D13, how loud a line is:** "As loud as a near cry" (the recommended option). Declined: 6 LU under a near cry; 6 LU over.
- **D15, the recordings:** "Public is fine, I push them" (the recommended option): the six files go into `source_audio/ally/` in the laptop's clone and are pushed by Sonlm; the clips are committed and credited "recorded by Sonlm". Declined: clips public and raw takes not; deciding when they exist.

What changes if one is overruled:

- **D1:** `NightDefs.one_night()` keeps `ally_calls` true, and the builders of the setups to be left out set it false; the test that every night the game can open has the ally names the exceptions; "What the older setups sound now", `game/WATCH.md` and DW-75's new line.
- **D12:** to no place: the six rows' bus joins `SoundConstants.UNPLACED_BUSES`, the voice plays on a plain player set up by `SoundSetup.configure_unplaced_player()` (in `SfxAudio` or beside the bed), `ally_place()` and `NO_DISTANCE_LOSS_BUSES` go, the table is measured again (a plain player reads 3 dB louder, so every gain moves), the runner's 0.3 s wait covers its tests, and M4 and M5 go.
- **D13:** the six numbers in `SOUND_LEVEL_LU`, then `--write` and `--verify`; the tests that write the level out.
- **D15:** `RECORDING.md`'s hand-over lines and `source_audio/ally/README.md`; nothing in the game.

Asked at the code review, 2026-12-17, with what the three lesson lines are said in the question:

- **D15, how the three lesson lines are said:** "Calm, as the sheet says" (the recommended option): firm and calm, to someone standing beside you, while the three level calls stay shouted. Declined: all six called across the bridge, as D15 first said.

Not asked, and open to being overruled: the clips are imported uncompressed, as Sonlm chose twice before for other sounds (D14, DW-64); the forearm is moved up 3 cm, because the caption's band must be clear (D18); `ally_calls` has six waves of 30 s where the epic's text says four (D19).

### References

- `_bmad-output/planning-artifacts/gdds/gdd-3d_game-2026-11-19/epics.md`: Epic 2 (goal, in and out; "Needs": the six recordings); "what the stories must cover" (FR72 to FR74, NFR18; A6, A9; UX-1, UX-26, UX-42, UX-43; the caption band; "the test night has at least four waves"; "Sonlm records the ally's six stand-in lines"; the facing rule; the plain halo; the two lesson lines); "Epic 2: story detail" (story 2.6; R1, R10, R11; stories 2.5, 2.7 to 2.11 for the boundaries; "Sound is checked twice").
- `_bmad-output/planning-artifacts/gdds/gdd-3d_game-2026-11-19/gdd.md`: Game Mechanics 1 (the level table; every sound has a visual cue; the cue modes) and 8 (the ally). `decision-log.md`: GD-7c, GD-26, GD-39, GD-74, GD-76.
- `_bmad-output/planning-artifacts/ux-designs/ux-3d_game-2026-11-19/DESIGN.md`: front matter (`caption`, `caption-large`, the colours, `spacing.5`, `safe-margin`); Layout (Caption); Elevation (Halo; Over the night view); caption-line. `EXPERIENCE.md`: caption-line; "The one overlay"; "Over the caption band"; the cue-mode table. `.decision-log.md`: UX-1, UX-26, UX-42, UX-43, UX-66.
- `_bmad-output/game-architecture.md`: AD-2, AD-17, AD-32, AD-34, AD-35, AD-45 and Novel Pattern 2 (the example row, the cue classes), AD-49, AD-67 (events, rules, pause); Audio Architecture; Data Patterns (options that are rules); System Location Mapping (`ally_rules.gd`, `caption.gd`, `ally_lines`, `sfx_audio.gd`); Naming (AD-41; "Game Assets"); AD-46; "Built when"; Debug Tools (AD-56, AD-63); AD-69.
- `_bmad-output/project-context.md`: The night is a simulation; Rules, time and randomness inside the sim; Where things are; Sound; Testing Rules; Typeface and theme; "The night screen".
- `_bmad-output/implementation-artifacts/2-5-cry-limit-spacing-and-ambience.md`: D1 to D4 (the gate, the timetable), D9, D12, D14, D15; "Review Findings"; the `four_warnings` trace.
- `_bmad-output/implementation-artifacts/2-4-the-four-warnings.md`: D7, D8, D10 to D13 (the clips column, `WatchSoundLibrary`, `SfxAudio`, the stand-in script).
- `_bmad-output/implementation-artifacts/1-4-the-warden-strips-re-lays-carries-and-reads-the-forearm.md`: D2 and M2 (the forearm).
- `_bmad-output/implementation-artifacts/deferred-work.md`: DW-9, DW-13, DW-21, DW-41, DW-58, DW-62, DW-64, DW-66, DW-68, DW-71, DW-75, DW-76.

## Dev Agent Record

### Agent Model Used

Claude Fable 5.2 (claude-fable-5-2)

### Debug Log References

Everything below was run on the build server (Godot 4.7.2, headless unless a virtual display is named). The story was built in a scratch copy of `game/` and copied over once; scratch scripts and renders are in the session's scratchpad, not in the repository. "Before" always means the tree at `3d1fac1`.

**In task order (running notes, as written during the work):**

- Agent start: 2026-12-16 21:07 +0700
- baseline_commit 3d1fac1 written to the story file; sprint-status in-progress.
- T0 baseline CI on the untouched tree: exit 0, 962 s (16 min 2 s), 4490 passed, 0 failed, 101 expected, 21 show-me setups, loudness spread 0.11 LU.
- T0 traces of the nine older setups saved from scratch copy `base` (scripts/traces.sh): out/traces_before/*.txt (frames 900/2800/5300/1300/1500/5500/2500/6100/2500).
- Scratch: base/ (pristine copy of game/), work/ (the build copy), scripts/runner.gd + t.sh (TESTS, ONLY), red/ (base + test_ally.gd).
- T1 red: test_ally.gd on the untouched code: does not load (0 passed, 1 failed: "Cannot find member ALLY_CALLED", "AllyConstants not declared", ...). It was written before the code. The other new tests (test_look faces, test_waves wave_of, test_trace, test_night_sim) were written AFTER their code: not seen red; the undo pass is what shows they can fail.
- Departure: AllyRules.free() is named is_free(): `free` is Object's own method (parse error "signature doesn't match the parent").
- Model vs engine: test "three lines due on tick 5" — my own expectation was wrong (third would wait 276 > 240): dropped on 245. Model cases A,B,C,E1,E2,F,G all matched the engine on first run.
- LookRules.FACING_SLACK 0.00001 on the cosine: exactly 45 degrees built as (1,0,-1) reads 1 ulp under cos(45°) without it.
- WaveRules.wave_of(): guard for non-finite / under-a-tick wave length -> 1; @warning_ignore("integer_division").
- test_dead.gd: "Cue has POINTER and PHYSICAL" changed with the code (ALWAYS added).
- T6: stand-in script: --check before writing: four older clips "same", six ally + CREDITS missing; after writing: all same. Six .import came out compress/mode=2; set to 0, imported again (settings equal the rope's .import apart from paths).
- T7: `--write` 3 min 17.5 s (16+6 clips): cries/tune/bridge/ambience loudness.json byte-identical to before. ally: readings at 0 dB -19.2 (below), -19.2 (above), -18.9 (inside), -18.7 (lesson_open), -19.5 (lesson_yes), -18.9 (lesson_again) LUFS; gains -0.1, -0.1, -0.5, -0.7, +0.1, -0.5 dB; target -19.4.
- T1 second subtask (run after the sim part was green, since say() must exist): throwaway copy where AllyRules.say() pushes a warning; every test file run. Files whose logger check saw it (= reach a call): test_ally, test_bot_nights, test_cry_audio, test_night_sim, test_show_setups, test_trace. Not reached: test_main_flow, test_waves, test_dead, test_sfx_audio (before its ally tests existed), every other file.
- T7: `--verify` on the new copy: exit 0 in 197 s (22 clips); on the untouched copy 168 s (16 clips): the loudness step is 29 s longer. Verify lines: cries 0.11 LU apart; "With the other sounds (9 clips...)": 0.12 LU apart (limit 1.0); wind's loudest 3 s 24.12 LU under the quietest cry.
- Tests changed with the code (T6-T8): test_sound_cues (rows 6->12, Cue keys, "warnings name five sounds"), test_watch_sound_library (rows read 3->9, real folders + six lines 16-bit), test_ambience_audio (two hand-built listings now start from good_listing()), test_main_flow (ally table in a hand-built tables dict), test_project_setup (folders, stand-in wording per folder), test_measure_watch_loudness (levels dict, folders with no table 3->4, hand listings), fake_sounds.gd (six lines in good_listing(), LINE_GAIN_DB -0.4).
- T8/T9 green in the scratch copy. Tests written after their code (not seen red): test_sfx_audio's ally tests, test_span_geometry, test_sound_cues, test_ally_lines, test_watch_theme caption, test_caption, test_hands_view band. Measured values matched the story's trial on first run: widths 101/105/190/521/56/193, ascent 30, label 40 high, forearm rows 414.7 to 583.0, columns 446.6 to 833.4, 1280x960 lowest 777.3.
- SfxAudio keeps `_loses` per player, written at every start (advisor's trap: the first idle player is reused; test _test_a_player_takes_the_rule_of_the_sound_it_plays covers both orders).
- T11 green: ally_calls and caption setups; every modelled tick matched the engine on first run: ally_calls 180, 720, 1980, 2520, 3060, 3780, 4320, 6240, 8040, 9840 (facing the far pier); facing the town: 5700, 7500, 9300 from wave 4; four_warnings wave 1: 150, 288, 426, 564, 702; cry_turn: 150, 540, 930. Tests changed with the code: test_show_setups (21->23 names, bed test 20->22 nights), test_cry_audio (22->24 names tried).
- Outline (D17), measured early on 1080p captures (Xvfb, Forward+ on llvmpipe; scratch copy `cap` with a scene that saves the window's own pixels): with outline_size 2 the edge beside a stroke was 0.61 screen px (median darkness-weighted width over 175 left edges of "Below!"), not 3. Sizes 4, 6, 8, 10, 12 drew 1.39, 2.16, 2.97, 3.86, 5.67 px. So Godot 4.7.2 draws a Label's outline_size as an edge a quarter as wide on each side (in canvas px; x1.5 at 1080p). For the 3 px edge (2 canvas px) the theme's constant is 8: WatchTheme.OUTLINE_SIZE_PER_EDGE_PX = 4. The first capture (frame 1000, outline 2): caption text rows 917 to 957, cols 574 to 1348 (centre 961), forearm rows 622 to 873, cols 673 to 1246.
- T10 green. NightBot.calls on both defs matched the model on first run: starts 30,120,210,300,391,481,571,661,1260,2460,3660,3840,4860,5160; calls 150,288,426,564,702,840,978,1380,2580,4080,5400; drop 931. AllyCheck: 11 called, 1 dropped, 4 judged at 4 s, 2 faced. Tests changed with the code in test_bot_nights: warnings path's events on the one night 14 -> 17 (calls on 150, 288, 426), paths 9 -> 10, crowd's events on two seeds 87 -> 104 (17 calls, none dropped), _seeds_of (calls on seed 1). test_night_sim: calls path added to the event-field test's nights.
- A sim tick costs about 0.3 ms on this server with or without the ally (measured: idle 292 us, with walk 339 us, with 14 warnings and the ally check 332 us). Trimmed for CI's sake: test_ally's two 22,200-tick runs taken out (wave_of() holds 21599/21600 in test_waves); the forty seeded nights have 12 warnings in waves of 5 s and a nest in one night of four: 89,708 ticks, 34 s (the first version was 3 min 16 s). Counted there: 381 called, 40 dropped, 222 judged at 4 s, 59 faced.
- test_bot_nights whole file after the story: 7 min 48 s in the scratch copy on its first whole run. (The pair measured for the record, each run alone, is under "The bot test file's time" below: 6 min 55 s before the story and 7 min 15 s after it.)
- My own scratch probe hung once: a lambda captured a local by value (project-context already says so), a script error before quit() never ends a -s script. Run probes under `timeout`.
- T12: trim_ally_lines.py tried on six made-up recordings (scratch `trim/`, made by trim/mk/make.py; --source/--out to the scratchpad; the real game/audio/watch/ally/ never touched). Before -> after: ally_below 1.62 s (44.1 kHz mono, line 0.62 s at -6 dBFS) -> 0.66 s, 40 ticks; ally_above 1.65 s (48 kHz stereo, -20 dBFS) -> 0.59 s, 35 ticks; ally_inside 2.15 s (a 4 ms click of noise at 0.15 s in the leading quiet, -12 dBFS) -> 1.14 s, 68 ticks (the click was not taken for the line); lesson_open 4.30 s (-3 dBFS) -> 3.34 s, 200 ticks; lesson_yes 1.55 s (22.05 kHz, -26 dBFS) -> 0.44 s, 26 ticks; lesson_again 1.95 s (-9 dBFS) -> 0.99 s, 59 ticks. Each is the line plus 20 ms each side. After: all six mono, 16-bit, 44,100 Hz; -18.0 dBFS RMS over the sounding part each; whole-clip RMS -18.05 to -18.38 dBFS (0.33 dB apart); peaks -15.0 to -15.6 dBFS; first and last sample 0. The six placeholder_*.wav and their .import files were removed from the out folder and CREDITS.md rewritten ("recorded by Sonlm"). `--check` printed the same lines and wrote nothing (13 files before and after, CREDITS.md the same bytes). Refusals, each exit 1 with nothing written (the out folder's six tones still there): a source missing; a file that is not a WAV ("not a RIFF WAVE file"); a file of silence ("holds no sound").
- Reading of D15 recorded: the tool levels -18 dBFS RMS over a clip's SOUNDING part (frames within 30 dB of the loudest, as cut_cries.py and the stand-in script do), not over every sample of what is left: a line with a pause in it would otherwise come out louder than one without.
- The tool reads the six ids and captions from game/watch/content/ally_lines.gd (one source), and imports read_wav/resample from cut_cries.py (no change there).
- T15 measurements, run on the scratch copy before the documents were written; Xvfb, Forward+ on llvmpipe (CPU Vulkan), Dummy audio driver for the mix. The code under game/watch changed after them (the renames `call`/`tick`, and two redundant lines deleted from caption.gd and ally_rules.gd). Run again on the final tree: the nine older setups' traces, the `ally_calls` trace (the same lines), the 1080p caption frame and the 720p frame 500 (each the same bytes as before). NOT run again: the four renders for the tone in each ear; `sfx_audio.gd`, `span_geometry.gd` and the sound tables did not change after them.
  - 1080p frame (scratch scene saves the window's own pixels; `--resolution 1920x1080 --fixed-fps 60 -- --show=caption --seed=1`, frame 1000 = tick 1000): image 1920x1080; the long line's caption: text rows 917 to 957, columns 574 to 1348 (centre 961.0; expected 960), its x-height band ends on row 950 (baseline expected 951); outline: median edge 3.04 screen px over 534 left edges (2 fully black px + a partial one on row 941); the outline's top row 914. Forearm (skin) rows 622 to 873, columns 673 to 1246: lowest row 873 (expected about 875), 19 rows above the band's top (892), 41 above the outline's top row. Nothing else over the view but the aim aid's dot at the centre. File: out/meas/caption_1080_final.png.
  - 720p frame for the record: `--write-movie ... --fixed-fps 30 -- --frames=510 --show=caption --seed=1`, frame 500 (tick 1000): the same line, forearm up. out/meas/cap720/frame00000500.png.
  - ally_calls trace, headless `--fixed-fps 60 -- --frames=6300 --show=ally_calls --trace --seed=1`: ALLY_CALLED at 3.000, 12.000, 33.000, 42.000, 51.000, 63.000, 72.000 and 104.000 s (ticks 180, 720, 1980, 2520, 3060, 3780, 4320, 6240): as D19. No ALLY_CALL_DROPPED. Wave 4's whisper (starts 91.0 s) got no call.
  - The first tone in each ear: two renders of 400 frames each way (`--write-movie`, `--fixed-fps 60`, `-- --frames=400 --show=ally_calls --trace --seed=1`), one as built and one from a copy whose ally_calls setup has `ally_calls` false; the difference of the two sound tracks (32-bit, 48 kHz) is the tone alone: the tracks are the same sample for sample before 2.95 s and after 3.7 s. Facing the far pier: left -21.61 dBFS RMS, right -20.67 over 3.0 to 3.6 s (right 0.94 dB louder). From copies whose warden starts turned a quarter turn (yaw -PI/2, the town on the right): left -43.48, right -18.12 (right 25.4 dB louder). Meanwhile the whisper and the wind without the tone: -27.25 / -30.51 (facing the far pier).
- T13 docs written: game/WATCH.md (in the scratch copy: "The ally and the caption (story 2.6)", "The ally (story 2.6, for an agent)", Where things live, the tools, "When the ally's recordings arrive", CI, the launch-switch table); _bmad-output/project-context.md; tools/ci.sh (comment only); deferred-work.md (DW-9, DW-62, DW-66, DW-68, DW-75); source_audio/ally/README.md.
- T14 traces: the nine older setups traced again on the new code (same command lines, scripts/traces.sh, from a scratch copy whose watch/ is the work copy's) against the traces saved in T0: with the ALLY_ lines taken out (and the GAME_LEFT line, which varies with the wall clock) every event line is the same. Added: cry_turn 2 ALLY_CALLED, cry_rooms 6, cry_distance 10, warning_grappler 2, warning_diver 2, warning_nest 2, warning_tune 4, four_warnings 10 (2.5, 4.8, 7.1, 9.4, 11.7 s of each wave), ambience 2; no ALLY_CALL_DROPPED in any.
- Full suite on the scratch copy before the undo pass: 45 files, all pass (458 s, six files at a time) after test_waves' two counts (20 -> 22 nights with a def, the setups with a timetable now four_warnings and ally_calls) were updated.
- Tests added because the undo list asked for them before any round ran: test_ally (the town pier's nest from the landing with the view turned to the town; the ally's facts all at rest once free), test_caption (a tick with the same line does not place the label again). AllyCheck's "called late" branch deleted as unreachable (the missing line fires first).
- T14 editor warnings: every GDScript warning the editor shows raised to an error in two scratch copies' project.godot (32 names; scripts/warn_check.sh) and every script loaded. Before the story: 72 lines. First pass after: 85: an integer division in test_ally.gd; a local named `call` (shadows Object.call) in ally_rules.gd, ally_state.gd, ally_call.gd and ally_check.gd; wave_of()'s parameter `tick` shadowing WaveRules.tick(); three locals declared twice in one test of test_caption.gd. All renamed or rewritten (`due`, `one`, `made`, `at_tick`). After: 72 lines, the same as before but for one line number (span_geometry.gd's old `length` parameter, 110 -> 117). So the editor shows no new warning. The first undo round, begun before this, was stopped after 6 changes and started again on the renamed code.
- The session was stopped by a usage limit at 22:54 and went on at 23:41; the scratch build had been copied into game/ (uncommitted) before the stop.
- Smoke runs of the new code as CI makes them (scratch copy, scripts/smoke.sh: headless, `-- --frames=120`): the game, `--start=night`, `--start=planning`, each of the 23 setups `--show=list` prints, and one traced night: 27 runs, none with an ERROR or WARNING line; the leave step (`--fixed-fps 60 -- --frames=90 --show=cry_turn --trace`) printed its CRY_STARTED line and `GAME_LEFT sounding=1`.
- After the renames the nine older setups and `ally_calls` were traced again: the same lines as before them.
- `four_warnings` traced for 12,700 frames, facing the far pier: ALLY_CALLED at 2.5, 4.8, 7.1, 9.4, 11.7 s of waves 1 to 3 (52.5 ..., 102.5 ...), and in waves 4 and 5 only diver#17 (156.0 s), returner#19 (159.0 s), diver#22 (206.0 s) and returner#24 (209.0 s): 6.0 and 9.0 s into the wave. In a round's first 12 s fifteen sounds start (5 beginnings, 5 tones, ropes at 4.8, 9.3 and 10.8 s, the second shriek at 5.7 s, the second sob at 11.1 s); the story's Dev Notes say twelve (the model left out two ropes and the second sob), and only the tones at 2.5 and 4.8 s fall among the five beginnings. game/WATCH.md and DW-75 carry the traced numbers.
- **T14, the undo pass: undone 232, caught 231 (229 by a failed check of their own, 2 by the runner's log check), 1 that this machine cannot tell apart.** Scratch copies of game/, six at a time, each with its own XDG_DATA_HOME, from scripts/undo.py (a catch is judged by the runner's own lines; "does not load" only by `FAIL  runner: <file>: does not load`; none did not load). Round 1 (the sim: marks, constants, ticks, waves, cue mode, asked, facing, the queue, say() and the events, the call's and the state's values, building the night, the lines table, the trace): 121 changes, 441 s. Round 2 (the voice, the rows and levels, ally_place(), the caption, the theme, the forearm, the night's wiring, the two setups and the debug tools, the bot path, and each line of AllyCheck itself): 111 changes, 116 s.
  - First run (120 + 112 changes): three survived. `_label.mouse_filter = IGNORE` in caption.gd wrote what a Label has by default, and `line_ticks = 0` in AllyRules.say() what is already so whenever the ally is free: both lines were deleted (and a change that sets it to 1 there is caught). The third is below. Both rounds were then run again whole on the changed code, with one change added for the undo list's "the facts read from sim.dead instead of the call" (an ALLY_CALLED given its warning's facts only while the dead still exists: caught by the ended-warning test).
  - Caught only by the runner's log check, because the guarded state is a script error without the guard and nothing else can be asserted about it: `night.command()` before setup() (a call on a null sim), and AllyCheck's guard for a night with no waves (a division by zero).
  - **Cannot be caught here, reported:** `WaveRules.wave_of()`'s `not is_finite(def.wave_s)`. Without it an infinite or NaN wave length is rounded to ticks, which is not defined; on this server the result is under 1 and the next check gives the same 1. Kept, with a comment saying so.
  - Not undone, with the reason: `faces()` has no pitch to let in (it is not a parameter); in caption.gd the `rise` handed to sharp_px() cannot be told from zero at this font size (ascent 30, even: the corner is even exactly when the baseline is); the tone's makers in the Python stand-in script (their bytes are held only by its own `--check`; the lengths are held by test_ally_lines.gd).
- Final tree: the scratch copy copied over with `rsync -rc --exclude .godot/ --exclude __pycache__/`, then `godot --headless --path game --import` (no error line); `git status` shows 75 paths, the File List's.
- Final-tree frames on a virtual display (the chores): the 1080p caption frame and the 720p frame 500 came out the same bytes as those captured before the last edits.

**The bot test file's time (T10), each run alone in a scratch copy through the scratch runner:** before the story 6 min 55 s (383 checks; two short renders on a virtual display ran beside it for about a minute), after it 7 min 15 s (440 checks). The new path runs 5,700 ticks on one seed for each span.

**CI on the final tree:** the commit's own pre-commit hook is the one whole `tools/ci.sh` run on this tree (the story was built and tested in a scratch copy). Its result (commit `3199997`, 2026-12-17): all checks passed in 18 min 4 s, hook and commit included: 5138 tests passed, 0 failed, 104 expected; the cries' loudness spread 0.11 LU; the stereo check; 23 show-me setups, each smoke-run; the traced night; the night that leaves while a cry sounds. The baseline on the tree before the story was 16 min 2 s with 4490 tests and 21 setups (T0). This line was written in the records commit that follows the story's commit, which touches nothing under `game/`.

### Completion Notes List

- **What was built.** The ally's rule in the sim (`AllyRules`, step 12): two marks on each warning's own countdown ask for its call (2 s in for waves 1 to 3 and in Everywhere; 4 s in from wave 4, only when the warden is not facing the cry's place), a queue that says one line at a time (the next 0.3 s after the last caption went, a line dropped on the 240th tick after it was due), `ALLY_CALLED` and `ALLY_CALL_DROPPED`, `NightDef.ally_calls` (true on the one night, so every night the game can open has the ally: D1), `StartState.lines`, `sim.cue_mode` with `set_option(CUE_MODE, ...)`, `LookRules.faces()`, `WaveRules.wave_of()`. The six lines as content (`AllyLines`) and as six rows on the `Ally` bus; six stand-in tones, imported uncompressed, with their loudness table; the voice in `SfxAudio` from `SpanGeometry.ally_place()` with no distance loss (D12, D13). The caption (`NightCaption`) and the theme's caption style; the forearm 3 cm higher (D18). Two show-me setups (`ally_calls`, `caption`), the bot path `NightBot.calls` and the per-tick check `AllyCheck`. The recording sheet for Sonlm and the trim tool.
- **AC 1 to 4 (the rule).** Held by `test_ally.gd` with every tick written out, and every tick of the story's model matched the engine on the first run (cases A to G, `ally_calls`, `four_warnings`, the bot path). One expectation of my own was wrong and corrected: three lines due on one tick give two said and the third dropped on its 240th tick, not three said.
- **AC 5 (the caption, the bus).** The caption follows the sim's state and no event; its baseline is on row 634 of a 720 px canvas, centred, its text's start on an even canvas pixel. The voice's volume is its clip's gain and nothing else wherever the listener stands and faces (the test that will name the wound's exemption in epic 4).
- **The outline (D17): what was found.** With `outline_size` 2 the edge beside a stroke was 0.6 screen px at 1080p, not 3. Godot 4.7.2 draws the outline a quarter of `outline_size` wide on each side (sizes 2, 4, 6, 8, 10, 12 drew 0.61, 1.39, 2.16, 2.97, 3.86, 5.67 px). The style's `outline_size` is 8 (`WatchTheme.OUTLINE_SIZE_PER_EDGE_PX` 4): the edge is 2 canvas px, as the criterion asks, and measures 3.0 px on the 1080p frame.
- **AC 6, 7 (the lines).** Six tones written by `make_watch_stand_ins.py` (the four older clips the same bytes); each line's ticks are held against its clip's length within a tick. `RECORDING.md` and `trim_ally_lines.py` are in place; the tool was tried on six made-up recordings only (Debug Log), never on a voice.
- **AC 8 (the forearm).** `HandsView.PLACE.y` is -0.10. Its lowest projected point is on row 583.0 of a 1280 x 720 canvas (the test asks for 589 or less; the band of the largest caption starts on row 595). On the 1080p frame it ends on row 873, the outline of the words begins on row 914.
- **AC 9 (bot nights).** `NightBot.calls` on both spans: 14 warnings, 11 calls, 1 drop (tick 931), 2 warnings faced at their 4 s mark with no call. `AllyCheck` runs on every tick of every bot path; its counts are asserted for the `calls` and `cries` paths (so it cannot pass there on a night with nothing to check), and the `warnings` and `crowd` paths hold their calls by their event lists (corrected by the code review: this sentence said the counts are asserted on every path); forty seeded nights in `test_ally.gd` (381 called, 40 dropped, 222 judged at 4 s, 59 of them faced).
- **AC 10 (the manual checks): nine of the ten are NOT verified and are Sonlm's.** M1 to M5 (`-- --show=ally_calls`, on headphones), M6, M7 and M9 (`-- --show=caption`, the window filling the laptop's 1080p screen), M10 (run A on the laptop's speakers, in DW-75's sitting). M8 (the raised forearm stays clear of the words) was judged on frames, under "Screen checks on a virtual display" below. The story's T15 says to list all ten as not verified; the end-of-story chores (`_bmad/custom/gds-dev-story.toml`) say to judge what can be judged from the screen, and whether one box overlaps a line of text can be. Sonlm's own look at M8 on the laptop still stands as asked. Nothing that is heard, and nothing about whether text is easy to read, is reported as verified.
- **Departures from the story's text, each open to being overruled:**
  - `AllyRules.free()` is named `is_free()`: `free` is Object's own method and the script does not load with it.
  - Local names: the story's `call` is `due`, `one` or `made` in the code, and `wave_of()`'s parameter is `at_tick`: `call` shadows `Object.call` and `tick` the class's own `tick()`, and the editor warns of both.
  - `LookRules.FACING_SLACK` (0.00001 of a cosine): a place built at exactly 45 degrees reads one float step under cos 45 without it, and GD-74 counts the angle itself.
  - `WaveRules.wave_of()` also gives 1 for a wave length that is not a finite number.
  - `WatchTheme.OUTLINE_SIZE_PER_EDGE_PX` is a constant the story does not name (the outline finding above); `HALO_OUTLINE_PX` stays `DESIGN.md`'s 3.
  - The trim tool levels each recording to -18 dBFS RMS over its **sounding part**, where D15 says "over what is left": a line with a pause in it would otherwise come out louder than one without.
  - `test_ally.gd` holds the one night's 2-minute wave boundary on `wave_of()` (in `test_waves.gd`), not by running a night for 22,000 ticks, and its forty seeded nights are short (12 warnings, waves of 5 s): a sim tick costs about 0.3 ms here, and the first version of that test took 3 min 16 s of every CI run. It now takes 34 s.
  - Two lines the first undo round could not catch were deleted, because they wrote what was already so: `_label.mouse_filter` in `caption.gd` (a Label ignores the mouse by default) and `line_ticks = 0` in `AllyRules.say()` (it is 0 whenever the ally is free).
  - T1's order: only `test_ally.gd` was seen failing before its code (it did not load on the untouched tree). Every other new test was written after its code; the undo pass is what shows they can fail. T1's second subtask was run once the sim part was green, since it needs `say()` to exist.
- **What the older setups sound now (D1).** Traced before and after: the nine older listening setups have the same event lines as before the story, with the ally's calls added and none dropped. In `four_warnings` fifteen sounds start in the first 12 s of each of the first three rounds (the story's Dev Notes say twelve: the model left out two ropes and the second sob); two of the five tones fall among the five beginnings, the one at 4.8 s on the same tick as the first rope. `game/WATCH.md` says so where the listener reads it, in the story 2.5 paragraph too.
- **Not done, on purpose (D23):** the ally's silhouette, the cue mode setting, the Caption size setting, the lesson's rules, the soft halo, the wound.
- **Code review, 2026-12-17 (gds-code-review; six reviewers, three roles on two models).** Neither auditor found a criterion or a decision unmet; no unhandled path was found in the sim, the caption or the voice. Sonlm decided, each the recommended option: the three lesson lines are said calmly, as the sheet has it; every patch applied. The 18 patches: the ally's per-tick check has its own queue (`late:`, `order:`, `unasked:`, and a `StartState`'s lines are checked like calls) and the rule's own facing slack; tests on exactly 1.5 m, on the cue mode's place in the checksum, on a queued call's warning in the checksum, and on every warning being longer than the 4 s mark; the trim tool writes all six or nothing, refuses a recording too short to level, gives a notice for a clipped, an untrimmed or a peak-limited line, counts the trimming from a level held for 30 ms, and has a `--self-test`; the sheet has two more lines and a test against the lines; `ally_calls`' text and M1 say that the nest's sobs run on through round three with one call; each older setup's paragraph says the ally is in it, and the printed trace of `cry_rooms` is a new one; what else is drawn over the view; the outline's readings as measured; five wrong numbers in test comments; four texts of the record; three detail texts. 2 deferred (DW-78 for story 2.9, DW-79 for story 3.1); 21 dismissed, each with its reason under "Review Findings". **Nothing that plays or shows is changed**, so M1 to M10 are owed as before; M1 is asked in its new wording. Status stays review. The fixes' commit (`1973c5f`) ran `tools/ci.sh` through the pre-commit hook: all checks passed; tests 5173 passed, 0 failed, 104 expected (35 more than before the review); 2 `--start` values; 23 show-me setups; loudness spread 0.11 LU; 19 min 7 s for the commit, hook and all (18 min 4 s before the review; another project's engine runs were going on the same machine during this one, so the minute is not the 35 tests').
- **Owed by Sonlm:** M1 to M10; the six recordings (`game/audio/watch/ally/RECORDING.md`); and the listens of DW-75, which now have the ally in them.

**Screen checks on a virtual display (the end-of-story chores).** Xvfb, Forward+ on llvmpipe (CPU Vulkan), not a real graphics card. Frames are in the session's scratchpad (`out/final/`), not in the repository.

- **M1: partly looked at on a virtual display, NOT verified, needs Sonlm (it is a sound check).** `-- --frames=110 --show=ally_calls --trace --seed=1` at `--fixed-fps 30`: frame 88 (tick 176) shows no words; frame 100 (tick 200) shows `Below!` at the bottom centre, 2 s after the whisper began on tick 60 (`M1_ally_calls/frame00000100.png`). The trace of 6,300 frames has the calls at 3, 12, 33, 42, 51, 63, 72 and 104 s. Whether a tone is heard, and when, is Sonlm's.
- **M2, M3: NOT verified, need Sonlm** (they need the head turned while listening). By tests: a faced warning of wave 4 gets no call and one not faced gets it 4 s in; the setup's own test runs it facing the far pier and facing the town.
- **M4, M5: NOT verified, need Sonlm** (where a sound seems to come from). Measured on renders: facing the far pier the tone is at -21.6 dBFS RMS in the left ear and -20.7 in the right; turned a quarter turn with the town on the right, -43.5 and -18.1. That says which ear is louder and nothing about what is heard.
- **M6, M7: NOT verified, need Sonlm** (whether text is easy to read, on the laptop's screen). What the 1080p frame shows (`M6_caption_1080_frame1000.png`, 1920 x 1080, frame 1000, looking level at the deck and the far pier): the lesson's long line at the bottom centre, text rows 917 to 957, columns 574 to 1348 (centre 961), a black edge 3.0 px wide beside its strokes. No frame was made looking up into the dark.
- **M8: verified on a virtual display** (`M6_caption_1080_frame1000.png`; and `M8_caption_720/frame00000500.png` at 1280 x 720): with the forearm raised, its lowest row is 873 and the words' outline begins on row 914: 41 rows clear. The widest of the six lines was the one on the frame. By a test the same holds at the largest caption size, which no frame shows.
- **M9: NOT verified, needs Sonlm** (whether the forearm's new height is all right is a judgement of look).
- **M10: NOT verified, needs Sonlm** (the laptop's speakers).
- **Sonlm's listens and looks, 2026-12-22 (headphones; the laptop's own screen for run B; a clone of `ear-test-prototype` made on the laptop on 2026-12-21 or 22 (at `26d02c2` or later, so with the code review's fixes), Windows, the Direct3D 12 line added to `project.godot` by hand that day (the commit after it puts it on the branch)).** Each check was asked as plain questions with options the agent wrote; the option picked is quoted with what the option said.
  - M1 (`-- --show=ally_calls`, the first three rounds, standing still; what came after each whisper, each shriek and the first sob): "Tone and words each time" ("About 2 seconds after each whisper, each shriek and the first sob, a tone played and words showed").
  - M2 (from the fourth whisper on, a cry faced within about 4 s): **not judged.** Asked first, Sonlm wrote "What is the point"; the purpose was then given (from wave 4 the ally is a safety net, so that the ear leads: a faced cry gets no call, one not faced gets it 4 s in) with a plan for a second run (back kept to the fourth round's shriek, the fifth round's shriek faced at once). Asked again: "I was too slow to tell" ("You are not sure you turned within about 4 seconds"). Still by tests only; Sonlm can try it again in any run.
  - M3 (the back kept to the shriek in the fourth round, waiting about 6 s): first run "I did not try this"; second run "Tone and words, a bit later" ("The tone and words came, later after the shriek than in the first rounds").
  - M4 (facing the far pier, where the tone seemed to come from): "Behind me". M5 (turned to face the town): "In front of me". The other options were in front or behind, from one side, and inside the head.
  - M6 (`-- --show=caption`, the window filling the 1080p screen; looking down at the deck): "Every line was easy" ("You could read each line at a glance"). M7 (looking up into the dark): "Every line was easy".
  - M8 (the forearm raised: did it cover or touch the words): "No, the words stayed clear" ("The forearm never reached the words"). So M8 is now Sonlm's own look as well as the frame's.
  - M9 (the forearm's new, higher place): "It looks fine" ("The forearm's place is all right as it is").
  - M10 (run A on the laptop's speakers) is still owed, in the one sitting of DW-75. No code changed. Status stays review.

Agent time: 2026-12-16 21:07 +0700 to 2026-12-17 00:10 +0700, when the commit was started (3 h 3 min on the clock; the session was stopped by a usage limit from 22:54 to 23:41, so 2 h 16 min of work), measured by the agent. The commit's CI ended at 00:26, and the records, the memory notes and the two pushes at 00:27: 3 h 20 min on the clock in all, 2 h 33 min without the stop.

### File List

New:

- `game/audio/watch/ally/CREDITS.md`
- `game/audio/watch/ally/RECORDING.md`
- `game/audio/watch/ally/loudness.json`
- `game/audio/watch/ally/placeholder_ally_above_1.wav`
- `game/audio/watch/ally/placeholder_ally_above_1.wav.import`
- `game/audio/watch/ally/placeholder_ally_below_1.wav`
- `game/audio/watch/ally/placeholder_ally_below_1.wav.import`
- `game/audio/watch/ally/placeholder_ally_inside_1.wav`
- `game/audio/watch/ally/placeholder_ally_inside_1.wav.import`
- `game/audio/watch/ally/placeholder_lesson_again_1.wav`
- `game/audio/watch/ally/placeholder_lesson_again_1.wav.import`
- `game/audio/watch/ally/placeholder_lesson_open_1.wav`
- `game/audio/watch/ally/placeholder_lesson_open_1.wav.import`
- `game/audio/watch/ally/placeholder_lesson_yes_1.wav`
- `game/audio/watch/ally/placeholder_lesson_yes_1.wav.import`
- `game/tests/watch/ally_check.gd`
- `game/tests/watch/ally_check.gd.uid`
- `game/tests/watch/test_ally.gd`
- `game/tests/watch/test_ally.gd.uid`
- `game/tests/watch/test_ally_lines.gd`
- `game/tests/watch/test_ally_lines.gd.uid`
- `game/tests/watch/test_caption.gd`
- `game/tests/watch/test_caption.gd.uid`
- `game/tools/trim_ally_lines.py`
- `game/watch/content/ally_lines.gd`
- `game/watch/content/ally_lines.gd.uid`
- `game/watch/night/caption.gd`
- `game/watch/night/caption.gd.uid`
- `game/watch/sim/ally_call.gd`
- `game/watch/sim/ally_call.gd.uid`
- `game/watch/sim/ally_constants.gd`
- `game/watch/sim/ally_constants.gd.uid`
- `game/watch/sim/ally_line_start.gd`
- `game/watch/sim/ally_line_start.gd.uid`
- `game/watch/sim/ally_rules.gd`
- `game/watch/sim/ally_rules.gd.uid`
- `game/watch/sim/ally_state.gd`
- `game/watch/sim/ally_state.gd.uid`
- `source_audio/ally/README.md`

Modified:

- `_bmad-output/implementation-artifacts/2-6-ally-calls-with-captions.md`
- `_bmad-output/implementation-artifacts/deferred-work.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `_bmad-output/project-context.md`
- `game/WATCH.md`
- `game/tests/watch/fake_sounds.gd`
- `game/tests/watch/test_ambience_audio.gd`
- `game/tests/watch/test_bot_nights.gd`
- `game/tests/watch/test_cry_audio.gd`
- `game/tests/watch/test_dead.gd`
- `game/tests/watch/test_hands_view.gd`
- `game/tests/watch/test_look.gd`
- `game/tests/watch/test_main_flow.gd`
- `game/tests/watch/test_measure_watch_loudness.gd`
- `game/tests/watch/test_night_sim.gd`
- `game/tests/watch/test_project_setup.gd`
- `game/tests/watch/test_sfx_audio.gd`
- `game/tests/watch/test_show_setups.gd`
- `game/tests/watch/test_sound_cues.gd`
- `game/tests/watch/test_span_geometry.gd`
- `game/tests/watch/test_trace.gd`
- `game/tests/watch/test_watch_sound_library.gd`
- `game/tests/watch/test_watch_theme.gd`
- `game/tests/watch/test_waves.gd`
- `game/tools/make_watch_stand_ins.py`
- `game/watch/content/sound_cues.gd`
- `game/watch/debug/bot/night_bot.gd`
- `game/watch/debug/debug_tools.gd`
- `game/watch/debug/show/show_setups.gd`
- `game/watch/debug/trace.gd`
- `game/watch/night/hands.gd`
- `game/watch/night/night.gd`
- `game/watch/screens/watch_theme.gd`
- `game/watch/sim/hold_rules.gd`
- `game/watch/sim/look_rules.gd`
- `game/watch/sim/night_command.gd`
- `game/watch/sim/night_def.gd`
- `game/watch/sim/night_defs.gd`
- `game/watch/sim/night_event.gd`
- `game/watch/sim/night_sim.gd`
- `game/watch/sim/night_ticks.gd`
- `game/watch/sim/night_types.gd`
- `game/watch/sim/span_geometry.gd`
- `game/watch/sim/start_state.gd`
- `game/watch/sim/warden_constants.gd`
- `game/watch/sim/wave_rules.gd`
- `game/watch/sim/wave_state.gd`
- `game/watch/sound/sfx_audio.gd`
- `game/watch/sound/sound_constants.gd`
- `tools/ci.sh`

Changed by the code review (2026-12-17):

- `game/WATCH.md`
- `game/audio/watch/ally/RECORDING.md`
- `game/tests/watch/ally_check.gd`
- `game/tests/watch/test_ally.gd`
- `game/tests/watch/test_ally_lines.gd`
- `game/tests/watch/test_bot_nights.gd`
- `game/tests/watch/test_look.gd`
- `game/tests/watch/test_show_setups.gd`
- `game/tests/watch/test_span_geometry.gd`
- `game/tests/watch/test_trace.gd`
- `game/tests/watch/test_watch_theme.gd`
- `game/tools/trim_ally_lines.py`
- `game/watch/debug/show/show_setups.gd`
- `game/watch/screens/watch_theme.gd`
- `game/watch/sim/ally_state.gd`
- `_bmad-output/project-context.md`
- `_bmad-output/implementation-artifacts/deferred-work.md` (DW-78 and DW-79 new; three wordings in DW-62)

## Change Log

- 2026-12-16: story written by `gds-create-story` (Claude Fable 5.2) from `epics.md` draft 0.9, with Sonlm's four decisions of the same day.
- 2026-12-16 to 2026-12-17: implemented by `gds-dev-story` (Claude Fable 5.2): the ally's rule and its two events, the six lines as tones, the voice from the landing, the caption and its style, the forearm 3 cm higher, `ally_calls` and `caption`, the calls bot path and its per-tick check, the recording sheet and the trim tool. Status: review. M1 to M10 are owed by Sonlm.
- 2026-12-17: the commit's CI result and the end time written into the record (no code changed).
- 2026-12-17: code review (gds-code-review; six reviewers, the three roles on Claude Opus 5.5 and on Claude Fable 5.2). One decision (the three lesson lines are said calmly, as the sheet has it), 18 patches, 2 deferred (DW-78 and DW-79 opened; DW-62 gained three wordings), 21 dismissed. Undone 44, caught 44, and 16 of 16 on the trim tool's self-test. Nothing that plays or shows changed. Status stays review: M1 to M10 are owed. CI on the commit (`1973c5f`): 5173 tests, 19 min 7 s.
- 2026-12-22: Sonlm's listens and looks recorded (Completion Notes): M1, M3 to M9 answered as built (the tone and words each time; called a bit later with the back turned; the tone behind when facing the far pier and in front when facing the town; every line easy to read over the deck and the dark; the forearm clear of the words and its place fine). M2 not judged ("I was too slow to tell"). No code changed. Status stays review: M2 and M10's laptop-speaker listen are open (DW-75).
