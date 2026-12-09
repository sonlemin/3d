---
baseline_commit: ecb544cab151046d254f3d748c7bebb2dc054f5d
---

<!-- Story 2.4 of epic 2 (The ear). Written by gds-create-story on 2026-12-03 from epics.md draft 0.9. -->
<!-- Validation is optional. Run validate-create-story for a quality check before dev-story. -->

# Story 2.4: The four warnings play as specified, and the nest's sobs quicken

Status: review

## Story

As the warden,
I want each kind of threat to announce itself with its own whole warning,
so that I know what is coming and have the full warning to act on.

Delivers: GDD Game Mechanics 1 (warnings; the one named exception); Asset Requirements (the tune, as a stand-in). FR14, FR19. Architecture A5 (all four warnings): AD-45 (a warning is a sequence the sim emits). Decided 2026-11-28: stand-ins made by script.

## Acceptance Criteria

Copied from `epics.md` ("Epic 2: story detail", story 2.4), numbered for the tasks. The Decisions below say how each is read where the text leaves room.

1. **A Grappler's warning.** Given a Grappler's warning starting on tick T, when it runs, then:
   - its whisper starts on T, the straining rope (`&"rope_strained"`, a `SOUNDED` event from the same rail, on the `Bridge` bus) on T + 258 (4.3 s), and `WARNING_ENDED` comes on T + 360 (6 s);
   - the rope follows story 2.3's distance rule, so it is never louder or quieter for its distance than the whisper before it (R2).
2. **A Diver's warning.** Given a Diver's warning starting on tick T, when it runs, then its two shrieks start on T and T + 222 (3.7 s), both in the warning's one slot (the second does not cut the first), and it ends on T + 480 (8 s).
3. **A nest's warning.** Given a nest's warning starting on tick T, when it runs, then:
   - its seven sobs start on T, T + 456, T + 872, T + 1249, T + 1586, T + 1884 and T + 2142, which leaves gaps of 198, 158, 119, 79, 40 and 0 ticks (GDD: closing from about 3.3 s to none), and it ends on T + 2400 (40 s);
   - every sob plays at the same gain: the sobs quicken, they do not get louder.
4. **The warning of the one who keeps coming back.** Given its warning starting on tick T, when it runs, then:
   - one phrase of the tune starts on T, from a rail, through the `Below` level bus, the straining rope on T + 258, and it ends on T + 360 (6 s);
   - it counts as a cry and holds a slot (FR21).
5. **The stand-ins.** Given the stand-in script `game/tools/make_watch_stand_ins.py` (run through `uv`, a fixed seed, no AI), when it is run, then:
   - it writes the tune's phrase to `audio/watch/tune/`, the straining rope to `audio/watch/bridge/`, the town bell to `audio/watch/town/` and the wind bed to `audio/watch/ambience/`, each named `placeholder_*.wav`, with a line in that folder's `CREDITS.md` saying it is a stand-in until story 5.9;
   - the tune's phrase has its entry in `audio/watch/tune/loudness.json`, which `measure_watch_loudness` writes and verifies with the cries' table, and it passes the 1 LU check against the cries;
   - no `placeholder_*.wav` sits in a folder with a real file;
   - the tune's phrase is 258 ticks and the rope 102 (1.7 s), give or take 1, checked by the same length test as the cries.
6. **A warning cut short.** Given any warning, when it is cut short in a test (a fault), then the bot invariant fails: every `WARNING_ENDED` comes exactly its full length after its `WARNING_STARTED`.
7. **Manual checks for Sonlm** (one show-me setup per warning, standing mid-span; M1 to M5 below; an agent never reports any of them as heard): `--show=warning_grappler`, `--show=warning_diver`, `--show=warning_nest` and `--show=warning_tune`. Each sounds as the GDD describes. The nest's sobs are heard to quicken without getting louder. The straining rope reads as a rope under strain, not as a second cry. The tune reads as a different voice from the whispers, and as below.

## Decisions for this story

Readings taken while writing the story, where the documents leave room. Each is a starting point and can be overruled. The numbers rest on scratch trials in a copy of `game/` at `6004374` ("Trial results"). The three marked **(asked)** were put to Sonlm as options, and Sonlm chose what is written here; "Decisions taken with Sonlm" has what was declined.

**The sim**

- **D1. The fourth kind is `NightTypes.DeadKind.RETURNER`.** The documents call it "the one who keeps coming back" and the timetable writes R. Its id is `&"returner"` (the trace prints `returner#4 s2 L`).
  - "It behaves as a Grappler but sings the tune" (GDD Game Mechanics 5). So: its place is a rail (a section and a side), its level is below, and its warning's length is the Grappler's own constant, not a second one (`DeadRules.warning_ticks(RETURNER)` is `ticks.grappler_warning`). Tuning the Grappler's 6 s moves both.
  - A `StartState` places it with `WarningStart.returner(section, side, tick)`. A bad entry is `dead.bad_start`, checked as a Grappler's is.
  - What it does after its warning (the hook, the name, coming back each wave) is epics 3 and 5.
- **D2. A warning's later sounds are data, emitted from its countdown.** `DeadRules.warning_sounds(kind, ticks) -> Array[Array]` is pure and gives what a kind's warning sounds after its first cry, in order, each `[ticks after the start, sound id]`:

  | Kind | After its first cry |
  |---|---|
  | Grappler | `[258, &"rope_strained"]` |
  | Diver | `[222, &"cry_above"]` |
  | Nest | `[456, …]`, `[872, …]`, `[1249, …]`, `[1586, …]`, `[1884, …]`, `[2142, …]`, each `&"cry_inside"` |
  | Returner | `[258, &"rope_strained"]` |

  - `DeadRules.tick()` (step 6) emits them. After it counts a warning down, the ticks run are `warning_ticks(kind) − ticks_left`; each entry whose offset equals that is emitted on this tick. So nothing is compared with the clock, a warning that story 2.5 makes wait keeps its whole sequence, and **no new base fact is stored** (AD-35).
  - An entry whose sound is the kind's own cry (`DeadRules.cry_sound(kind)`) is a `CRY_STARTED` in the warning's slot. Any other is a `SOUNDED` (D5).
  - The first cry stays where story 2.2 put it: `start_due()`, step 5, on the warning's first tick.
  - **One `dead_rules.gd` still.** Story 2.2 expected the per-kind rule scripts here. The sequences turned out to be one table, not three pieces of rule code, and the architecture's "Built when" row puts "the rules per kind" in epic 3, with the phases after the warning. The variance is recorded in DW-62 (T13).
  - Every `match` on a kind names all four kinds. No kind falls into a `_:` arm (the code review of story 2.2 found that a fourth kind would have been a nest without a failing test).
- **D3. The constants, and the nest's arithmetic.** In `dead_constants.gd`, each with its `##` line citing GDD Game Mechanics 1 (warnings):
  - `CRY_CLIP_S: float = 4.3`: a cry clip's length, the sim's own copy. The sim cannot name `SoundConstants` (boundary 1), so a test ties it to `SoundConstants.CRY_CLIP_S`, as the slot count is tied. The rope starts when the whisper's clip ends: 258 ticks.
  - `DIVER_SECOND_SHRIEK_S: float = 3.7`: 222 ticks.
  - `NEST_SOB_COUNT: int = 7` and `NEST_FIRST_GAP_S: float = 3.3` (198 ticks).
  - The gap after sob *i* (1 to 6) is `roundi(first gap in ticks × (6 − i) / 5.0)`: 198, 158, 119, 79, 40, 0. A sob starts one clip and one gap after the sob before it: 0, 456, 872, 1249, 1586, 1884, 2142. The last sob ends on 2142 + 258 = 2400, the warning's end. In seconds it is exact: 7 × 4.3 + 3.3 × (5 + 4 + 3 + 2 + 1) / 5 = 40.0.
  - `NightTicks` gains `cry_clip`, `diver_second_shriek` and `nest_first_gap`.
  - No constant for the rope's 1.7 s: only its start is a rule (one clip after the first cry), and 1.7 s is what is left of the warning (360 − 258 = 102 ticks). The length test writes 101 to 103 ticks out for the rope's clip, and a test holds 258 + 102 = 360.
- **D4. `DeadRules.cry_sound()` takes a kind, not a level.** The level below now has two voices: `&"cry_below"` for a Grappler and `&"tune"` for the returner. Above and inside are as they were. `level_of(RETURNER)` is `BELOW`. FR13 still holds and its test now walks all four kinds: no entry can start a kind at another level, and no kind can sound another kind's cry.
- **D5. `NightEvent.Kind.SOUNDED`.** A sound of a warning that is not a cry. Fields: `t, dead_id, dead_kind, level, section, side, along, sound` (the dead's own facts, as `CRY_STARTED` carries them, without the slot). The rope comes from the warning's own place: `SpanGeometry.cry_place()` of that dead, the same point the whisper or the tune came from, and its distance is counted to the same `cry_along()`. So the rope can never contradict the cry's side or distance (R2).
  - The trace prints it as the architecture's example does: `  4.800 SOUNDED           rope_strained s3 L` (the sound, then where).
- **D6. `WarningStart.first_cry_only`.** **(asked)** A `StartState` entry can ask for a warning as stories 2.2 and 2.3 built it: its full length, its slot, and only its first cry. `DeadState` keeps it (a base fact, in the checksum). `DeadRules.tick()` emits no later sound for such a warning.
  - **Why:** the three older show-me setups were timed around single cries, and their listens are still owed. With whole warnings, `cry_distance`'s last whisper would start 420 ticks after the Diver, inside its second shriek (ticks 222 to 480), which breaks M2 of story 2.3. `cry_rooms`'s sob would start inside the same second shriek, and sobs two to seven of each nest would sound over the next rounds (a round is 1350 ticks, a nest's warning 2400). `cry_turn` would only gain a rope between whispers.
  - So `cry_turn`, `cry_rooms` and `cry_distance` set it on every entry and play exactly what they play today. The numbers measured for them in stories 2.2 and 2.3 stay true. The whole warnings are heard in this story's four setups.
  - It is a `StartState` facility for tests and show-me setups, like the test weights. The timetable of story 2.5 never sets it.

**The sounds and where they live**

- **D7. The table's rows, and what a row's clips column means.** Two rows join `content/sound_cues.gd`:

  ```gdscript
  [&"tune", "tune/phrase", &"Below", &"ropes_sway", NightTypes.Cue.POINTER],
  [&"rope_strained", "bridge/strain", &"Bridge", &"ropes_shake", NightTypes.Cue.POINTER],
  ```

  - The rope's row is the architecture's own example (Novel Pattern 2). The tune's cue is "its rail's ropes sway in time with it" (GDD; a pointer cue in `EXPERIENCE.md`). Nothing draws a cue until story 2.7.
  - For a level's cry the clips column is a folder (`"cries/below"`), as today. **For every other sound it is `"<folder>/<what>"`**: the clips are `audio/watch/<folder>/<what>_<n>.wav`, or `placeholder_<what>_<n>.wav` while they are stand-ins. This reads the architecture's examples (`"bridge/hook"`, `"town/window"`) together with its rule "every other sound: `<what>_<n>.wav` in its folder under `game/audio/watch/`".
  - So the files are `audio/watch/tune/placeholder_phrase_1.wav`, `audio/watch/bridge/placeholder_strain_1.wav`, `audio/watch/town/placeholder_bell_1.wav` and `audio/watch/ambience/placeholder_wind_1.wav`.
  - The bell and the wind get no row in this story. A sound that is not a row cannot be played, and nothing plays them until stories 2.8 and 2.5. Their files and credits exist because criterion 5 asks for them here.
- **D8. `WatchSoundLibrary` (`watch/sound/watch_sound_library.gd`), new.** The game's sounds that are not a level's cry. `WatchCryLibrary` is not widened: its 13 real clips, its one table and its "no stand-in here" rule stay exactly as tested.
  - For every row of `SoundCues` whose clips do not start with `cries/`, `discover()` lists `res://audio/watch/<folder>/`, takes the `.wav` files named `<what>_<n>.wav` or `placeholder_<what>_<n>.wav`, loads each once, and reads one gain per clip from `<folder>/loudness.json` (the same shape as the cries' table).
  - `clips_of(sound: StringName) -> PackedStringArray` (in file-name order), `stream_for(path)`, `gain_db(path)`, `has_gain(path)`, `problems`.
  - Its problems, each a line starting with its code, never pushed (Main reports them once): `sound.no_clips` (a row with no clip that loads), `sound.unloadable`, `sound.no_loudness_table`, `sound.no_loudness`, `sound.stale_loudness`, and `sound.placeholder_mixed` (a `placeholder_*.wav` and a real `.wav` in one folder).
  - **A stand-in alone is not a problem.** CI fails on any WARNING line, and until story 5.9 these folders hold only stand-ins.
  - It swaps `Callable`s for its folder listing and loader, as `WatchCryLibrary` does, so its tests need no files. Do not copy the table reading: move it into one static that both libraries call. `WatchCryLibrary.wav_names()` is static already.
  - `Main` makes one at start beside the cry library (`start_sound(cries, sounds, layout)`), and `WatchSession.sounds` hands it on (never null: a session made without one has an empty library).
- **D9. `CryAudio` chooses a clip by the event's sound, not by the level.** Today `_choose(level)` asks the cry library for the level's clips, so a returner would sing a whisper.
  - From the row of `event.sound`: clips starting with `cries/` come from the cry library, by the dead's level, as today; any other row's clips come from `WatchSoundLibrary.clips_of(event.sound)`, with their gain from that library.
  - "Never the same clip twice running" is kept per sound id (it was per level; for the three cries that is the same thing). `pin_first_clip(level)` keeps its meaning: the level's own cry.
  - Everything else is as it is: the slot is routed to the dead's level bus (`Below` for the returner), the place and the along come from `SpanGeometry`, and `CryMix.mix()` mixes the tune as it mixes any cry (the distance loss, the rear shadow, the near fade). AD-17 names the tune beside the cries for this.
  - `setup()` gains the sound library: `setup(cries, sounds, night_seed, faults)`.
- **D10. `SfxAudio` (`watch/sound/sfx_audio.gd`), new: the placed sounds that are not cries.** A `Node3D` at the night's origin and a consumer, as `CryAudio` is. In this story it carries out `SOUNDED`.
  - `SoundConstants.SFX_PLAYER_COUNT = 8` players. **Each is set up by `SoundSetup.configure_cry_player()`.** A fresh `AudioStreamPlayer3D` has the engine's own distance loss on (inverse distance, unit size 10, a 5 kHz distance filter of −24 dB, a ceiling of 3 dB: printed in the trial), which would stack on the game's rule. With that setup the engine only pans (AD-6).
  - On `SOUNDED`: the sound must be a row (`sound.no_row`), and its dead must be in the night (`sound.unknown_dead`). The player's bus is the row's bus (`Bridge`). It is put at that dead's `cry_place()`, its along is noted (`world_z(event.along)`), it is mixed once and then played. A sound with no clip plays nothing and reports nothing (it was a setup problem at start).
  - **The mix, each drawn frame, for each playing player:** `volume_db` is the clip's gain plus `CryMix.distance_db()` of the metres between the listener's z and the sound's along. `panning_strength` is `SoundConstants.CRY_PLAYER_PANNING_STRENGTH × CryMix.near_amount()`, so a rope right under the warden does not jump from ear to ear. Never write the distance rule a second time.
  - **No rear shadow on the rope.** The GDD's "behind is duller" is a rule of cries, the `Bridge` bus has no shelf, and AD-17 gives `SfxAudio` only the wound's cut (epic 4). So a rope straight behind is up to 2 dB louder against its whisper than a rope ahead. R2 asks for the same distance rule, and that is what is built.
  - It holds no slot: the rope is not a cry (FR21). `WARNING_ENDED` does not stop it; a 1.7 s rope that starts 258 ticks in ends with its warning.
  - It plays the sound's first clip in file-name order. Variety among several clips of one sound arrives with the real recordings (story 5.9).
  - When every player is sounding, the one that started first is stopped and reused, as `CryAudio._free_player()` does. Four slots mean at most four ropes at once, so only a test that feeds events by hand reaches it.
  - The night adds it after `CryAudio`. It reads the same camera, so the warden's node must come before it among the night's children and at no later process priority (DW-67; a test holds both, as for `CryAudio`).
- **D11. How loud the rope is.** **(asked)** The documents give the rope's distance rule and no level. It is part of a warning, and a warning sounds for its whole length, so it cannot sit down at the ambience level (23 LU under a near cry: a rope far away would not be heard at all).
  - Built as: **as loud as a cry at the same distance.** `SoundConstants.SOUND_LEVEL_LU: Dictionary[StringName, float] = {&"tune": 0.0, &"rope_strained": 0.0}` says how far from a cry's loudness each of these sounds sits; the loudness tool brings each clip to the cries' target plus that (D12).
  - Whether the rope then "reads as a rope under strain, not as a second cry" is M1, Sonlm's.
- **D12. The loudness tool measures these sounds too, and the cries' table does not move.** `tools/measure_watch_loudness.gd`:
  - It measures the 13 cries as today. The target is their mean, as today. **`cries/loudness.json` must come out byte for byte as it is** (the trial: a fresh `--write` gave the same file). If it does not, stop and find out why before going on.
  - Then each clip of `WatchSoundLibrary`, played as the game plays it, straight ahead at 0 m: a sound whose row's bus is a level's bus goes through `CrySlot1` into that bus, as a cry does (the tune, through `Below`); any other through its row's bus on a player set up the same way (the rope, through `Bridge`).
  - **The order matters.** The capture is on Master, and a clip measured after a `Below` clip has the cave's echo in its window. The cries end with the below clips, and under `--write` they play at 0 dB gain, where one reads −8.7 LUFS; the rope is short, dry and would follow them. So the sounds that are not on a level's bus (the rope) are measured first, before any cry. The tune goes through `Below` and is measured last, after the below cries, as they follow one another (story 2.1 measured that this moves no number for them).
  - Record, for the rope and for the tune, the reading alone (`--only=`) against the reading in the full run. They must agree to 0.05 LU; if they do not, lengthen the quiet before that clip and say so.
  - `--write` also saves each folder's `loudness.json`: `gains_db` is the cries' target plus the sound's `SOUND_LEVEL_LU`, less what was measured, rounded to 0.1 dB.
  - `--verify` plays everything at its gain. The cries' own `spread:` line stays as it is (CI reads it, and the records quote it). One more line gives the spread of the cries together with the other sounds, each sound's loudness taken less its `SOUND_LEVEL_LU`; the run fails when that is over 1.0 LU. A test hands the pure part a tune 1.1 LU from the quietest cry and expects a failure; exactly 1.0 passes.
  - It adds about 16 s to CI (two more clips).
- **D13. The stand-in script.** `game/tools/make_watch_stand_ins.py`, with the PEP 723 header that brings numpy, run as `uv run game/tools/make_watch_stand_ins.py`. Plain synthesis from one fixed seed; no AI, no recording.
  - It writes the four files of D7: mono, 16-bit, 44,100 Hz, each normalised to −18 dBFS RMS with peaks under −1 dBFS (as the cutting tool does), edges faded.
  - Lengths, in samples: the tune's phrase 189,630 (4.3 s, a cry clip's length exactly); the rope 74,970 (1.7 s); the bell 176,400 (4.0 s, one stroke with its ring; strokes are 1.5 s apart, so they overlap); the wind 882,000 (20 s, its end meeting its start so that it can loop). The bell's and the wind's lengths are starting values: stories 2.8 and 2.5 own them and may change the script.
  - What each is made of, so that it can be told apart by ear from what it is not:
    - **The tune's phrase:** a low, wordless hummed melody. Four or five notes of a minor mode with fundamentals between about 110 and 165 Hz, each a harmonic series rolled off above 1 kHz (a hum, mouth closed), soft note starts, a slow vibrato, a little breath noise. Pitched and sung, where a whisper is noise with no pitch.
    - **The rope:** a rope under load. Stick-slip creaks: short bursts of noise through a few resonances between about 300 and 1200 Hz that are not multiples of one another, coming faster and rising a little as the strain builds. No steady pitch and no voice-like formants, so it does not read as a second cry.
    - **The bell:** one stroke of a large bell: partials that are not harmonic (hum, prime, tierce, quint, nominal), each dying away at its own rate.
    - **The wind:** slow, low-passed noise that swells and falls.
  - It refuses to write into a folder that holds a `.wav` not named `placeholder_*` (criterion 5). It never touches `audio/watch/cries/`. A file written again keeps its `.import`. `--check` makes the four in memory and says whether the files on disk are the same bytes.
  - Each folder gets a `CREDITS.md` with one table row per file (`| \`placeholder_phrase_1.wav\` | … |`) saying: synthesised by this script, made for this project, no AI, no recording, **a stand-in until story 5.9**.
- **D14. The four stand-ins are imported uncompressed.** **(asked; DW-64)** These are the first sounds of the game that are not cries, and DW-64 says each kind of sound chooses its import mode when it first arrives. Godot's default for a new `.wav` is Quite OK Audio, which is lossy. Built as: `compress/mode=0` in each of the four `.wav.import` files, as the cries have. Together they are about 2.6 MB (the wind is 1.76 MB of it).
  - A new clip's `.import` is written with the default. Set it to 0, import again, and only then measure. A test holds `FORMAT_16_BITS`, mono and 44,100 Hz for all four, and no loop for the three that are not the wind (story 2.5 sets the wind's loop).
- **D15. "Every sob plays at the same gain" (criterion 3) is read as the same mix, not the same `volume_db`.** Each clip has its own measured gain, so the seven sobs' `volume_db` differ by design. The testable reading: for a listener who does not move, `volume_db` less the clip's own gain is the same for all seven sobs, to 0.001 dB. Nothing in the sim or the mix knows which sob it is.

**Hearing and proving it**

- **D16. The four show-me setups.** Each is a night (`ShowSetups.NIGHT`) on a full span, the warden mid-span (`warden_along` 15.0) facing the far pier, the first warning on tick 30. No clip is pinned: they play what the game plays (R1).

  | Setup | Each round | A round | Rounds | From the warden |
  |---|---|---|---|---|
  | `warning_grappler` | a Grappler under the left rail of section 2 | 600 ticks (10 s) | 25 | 7.5 m along, 18.4° left; the whisper 4.55 dB down, the rope 4.50 |
  | `warning_diver` | a Diver over section 2 | 720 ticks (12 s) | 20 | 7.5 m along, straight ahead; 4.50 dB down |
  | `warning_nest` | a nest in the far pier | 2700 ticks (45 s) | 6 | 15 m along, straight ahead; 9.00 dB down |
  | `warning_tune` | a Grappler under the left rail of section 2, and 600 ticks later the returner under the same rail | 1200 ticks (20 s) | 12 | as `warning_grappler`, both |

  - `warning_tune` plays a whisper's warning and then the tune's from one place, so "a different voice from the whispers" is judged side by side with everything else equal.
  - At most one slot is held at any time in each. Each runs about 4 minutes, then silence.
  - The whisper's cave echo is still sounding when the rope starts (the rope is dry, on `Bridge`). That is how every below warning will sound, not an accident of the setup.
  - CI needs no new step: it smoke-runs every setup that `--show=list` prints (four more runs).
- **D17. The bot.** A new path, `NightBot.warnings` (600 ticks, on both defs, `a` = section 2 and `b` = the last section but one): the returner under `a`'s right rail (tick 30, to 390), a Grappler under `b`'s left rail (60, to 420), a Diver over `a` (90, to 570), while the bot walks and turns as on the `cries` path. It produces `SOUNDED`, the fourth kind and a second shriek. The nests' seven sobs are reached by the `cries` path, whose script does not change.
  - **A per-tick check that can fail**, on every path, with each kind's sequence written out in the test: every `CRY_STARTED` and `SOUNDED` of a warning comes on one of its kind's ticks after its `WARNING_STARTED`, with that tick's sound, and once; at its `WARNING_ENDED` all of them have come. A warning with `first_cry_only` has its first cry and nothing else. A `SOUNDED` or a later cry for a warning that is not running is a problem.
  - Criterion 6's check exists since story 2.2 (`_warning_problems()`); it gains the returner's 360 ticks, and its can-fail test gains the cases 359, 361 and 360 for the returner.
- **D18. Not in this story.** Nothing arrives when a warning ends (epic 3). The limit, the 1.5 s spacing, the waiting and the wind's level (2.5). The bell's toll (2.8). Any drawn cue (2.7). The lesson's single playings (2.9). The tune's three variations, its resolving phrase and the hum (5.9). No setting, no screen.

## Tasks / Subtasks

Build order (AD-46): the failing tests first; then the constants, the state, the rule and its events, the table's rows; the sim part passes before anything is played; then the stand-ins, the library, the tool, the two audio nodes; then the bot path and the show-me setups.

- [x] **T0. Baseline** (all ACs)
  - [x] `pgrep -fa "ci.sh|run_tests|godot"` first: never two engines on this tree. (Another project on this server also runs Godot; leave its processes alone.)
  - [x] Run `tools/ci.sh` on the untouched tree, in the background (about 10 min). Record in the Debug Log: tests, expected, show-me setups, the loudness spread, the time. Expect 3500 tests, 90 expected, 16 setups and 0.11 LU, as the commit `6004374` had.
  - [x] While it runs, write the failing tests in a scratch copy of `game/` with its own `XDG_DATA_HOME` (copy once the CI's import step is past).
- [x] **T1. Failing tests first** (all ACs). The tests are under "Tests" below, with their spec values written out. Write them, run them from a scratch runner, see them fail or not load, and record that. **Kept for `test_dead.gd` only** (code review, 2026-12-10): every other test was written with or after its task's code; the Debug Log has each first run, and the undo pass is what shows those tests can fail.
- [x] **T2. Constants and ticks** (AC 1 to 4; D3): `DeadConstants`, `NightTicks`.
- [x] **T3. The kind and the start** (AC 4; D1, D6): `NightTypes.DeadKind.RETURNER` and `dead_kind_id()`; `WarningStart.returner()`, `first_cry_only` with a small helper that sets it and returns the entry, `values()`; `DeadState.first_cry_only`, `values()`; `DeadRules.start_problem()` and `at_rest()` (it must keep `first_cry_only`); the comment on `StartState.warnings`.
- [x] **T4. The rule and its events** (AC 1 to 4; D2, D4, D5): `DeadRules.level_of()`, `cry_sound(kind)`, `warning_ticks()`, `warning_sounds()`, `tick()`; `NightEvent.Kind.SOUNDED` with its Fields comment, and `CRY_STARTED`'s comment (step 5 or step 6); the step comments in `night_sim.gd` (5, 6 and 12); `NightTrace` (`SOUNDED`'s line; a returner's rail, as a Grappler's). Search for every caller of `cry_sound(`.
- [x] **T5. The table's rows** (AC 1, 4; D7): `sound_cues.gd`, with its header comment on what the clips column means.
- [x] **The sim part is green here** (`test_dead`, `test_voices`, `test_night_sim`, `test_sound_cues`, `test_trace`), before T6.
- [x] **T6. The stand-ins** (AC 5; D13, D14): the script; the four files; the four `CREDITS.md`; import, set `compress/mode=0` in the four `.import` files, import again. Run the script twice and `--check`: the same bytes.
- [x] **T7. `WatchSoundLibrary`** (AC 4, 5; D8): the class; `WatchSession.sounds`; `Main.start_sound()`; `SoundConstants` (the sounds' root folder, `SOUND_LEVEL_LU`, `SFX_PLAYER_COUNT`), each with its `##` line.
- [x] **T8. The loudness tool** (AC 5; D11, D12): measure, `--write`, `--verify`, the pure parts and their tests. Run `--write`, then `git diff --stat game/audio/watch/cries/loudness.json` (expect nothing), then `--verify`.
- [x] **T9. `CryAudio`** (AC 2, 3, 4; D9, D15): the clip by the event's sound; `setup()`; `night.gd`; its header comment.
- [x] **T10. `SfxAudio`** (AC 1, 4; D10): the node; `night.gd` (made after `CryAudio`, a consumer, with an accessor `sfx_audio()` for tests; its header comment).
- [x] **T11. The bot** (AC 6; D17): `NightBot.warnings` in `paths()`; in `test_bot_nights.gd` the per-tick sequence check with its written-out table, the returner in `WARNING_TICKS` and `CRY_OF_KIND`, the reach test of the new path, and the can-fail tests.
- [x] **T12. The show-me setups** (AC 7; D6, D16): the four rows and builders with named tick constants; `first_cry_only` on every entry of `cry_turn`, `cry_rooms` and `cry_distance`.
- [x] **T13. Docs**
  - [x] `game/WATCH.md`: the four setups in the form Sonlm uses (*Debug > Customize Run Instances > Main Run Args*: `-- --show=warning_grappler`), what each plays and what to listen for, what is measured and not heard; that the three older cry setups still play only each warning's first cry, and why; the stand-ins (what they are, where, how to make them again); the loudness tool's new lines; "How a cry is mixed" (the tune, the rope); the line "the rope, the second shriek and the later sobs are story 2.4's" goes.
  - [x] `_bmad-output/project-context.md`: the dead (four kinds, `warning_sounds()`, `first_cry_only`, `SOUNDED`), Sound (`WatchSoundLibrary`, `SfxAudio`, the clips column, the two new tables, a stand-in alone is no problem), CI's time, "Last Updated".
  - [x] `deferred-work.md`: DW-62 gains the wording owed below; DW-64 gains what was chosen for these four sounds; DW-67 gains `SfxAudio`; one new item for story 2.11 (the playtest presets' include filter needs `audio/watch/tune/loudness.json` and `audio/watch/bridge/loudness.json` beside the cries' table) and one for story 5.9 (replace and re-measure the four stand-ins; variety among several clips of one sound in `SfxAudio`).
- [x] **T14. Undo each rule** (project-context.md, Testing Rules). In copies of `game/` in the scratchpad, each with its own `XDG_DATA_HOME`, break one thing at a time from a script and run the named test files (group the changes so one that touches only a setup does not wait for the bot file). The list is under "Undo list". Every catch must be a failed check, not a file that did not load. Fix every survivor. Write "undone N, caught N" in the Debug Log. Run it again on whatever a late task changes.
- [x] **T15. Measured checks, then `tools/ci.sh`** on the final tree (background), then the end-of-story chores of `_bmad/custom/gds-dev-story.toml`. After the final CI, touch nothing under `game/` until the commit has landed.
  - [x] Render one round of each of the four setups on a virtual display with its sound track (`xvfb-run`, `--write-movie`, `--fixed-fps 60` so that a frame is a tick, ended with `-- --frames=<n>`, never `--quit-after`), with `--trace --seed=1`.
  - [x] From each trace: the event lines and their times against criteria 1 to 4.
  - [x] From each `frame.wav`: where sound begins and ends against those times. For the rope, render `warning_grappler` a second time from a scratch copy whose `SfxAudio` plays nothing: the two tracks' difference is the rope alone. Record when it starts and ends (expect 4.3 s and 6.0 s after the whisper's start, each within 0.05 s) and its level against the whisper's.
  - [x] For the nest: the seven starts, each within 0.05 s of its tick. Do not report the sobs' levels as equal or unequal from RMS: they are different clips (story 2.3 D8: RMS is not LUFS).
  - [x] DW-67: the code review of story 2.3 ran a night in a real frame loop (a scratch `SceneTree` script outside the project that adds `Main` and prints on every drawn frame, `--fixed-fps 144`). Run it once on `warning_grappler`, **holding W only from the rope's `SOUNDED` (tick 288)**: held from the start, the warden would reach the far pier's stop in about 4.2 s and stand still for the whole rope (story 2.3's T10 met the same trap). From tick 288 the warden walks about 6 m while the rope sounds, across the section's edge at along 10. On every frame the rope plays, its player's `volume_db` less its clip's gain is 0.6 dB per metre for the camera's z, also on frames where the camera's z differs from the sim's. Record the count of frames and the greatest change from one frame to the next, and add the result to DW-67.
  - [x] These are measurements. M1 to M5 are sound: list them as NOT verified.

### Review Findings

Code review of 2026-12-10 (gds-code-review; Blind Hunter, Edge Case Hunter, Acceptance Auditor, each run twice, once on Claude Opus 5.5 and once on Claude Fable 5.2, the model that wrote the story: Sonlm's choice; the diff `ecb544c..2d92ad3`, 62 files, 6,234 lines, in one run; this file was the spec). The two hunters were given the `game/` part of the diff (5,870 lines); the records part (364 lines) went to the auditors, and to the Edge Case Hunters only for their last step. 67 findings came in (27, 24 and 16); 31 were left after merging the same finding from up to six reviewers, and one of them was split in two: 1 decision, 13 patches, 4 deferred, 14 dismissed. DW-72 came to this review as a second decision (Sonlm, 2026-12-10). Both auditors found every acceptance criterion and every decision D1 to D18 met, each with a test that names the story's numbers. The reviewers ran no engine and no test; one auditor measured the four stand-in files (lengths, RMS, peaks: as the record says, the bell 0.13 dB under its target). In triage, two things were run: the stand-in script's `--check` (the four files are what the script makes, with numpy 2.5.5), and a scratch copy of `game/` in which `level_of()` returns a value that is no level (it compiles, and `test_dead.gd` passes there; a headless run does not show the script analyser's warnings, see the first patch). After Sonlm's answers, every patch was applied (below), and three things show that what plays did not change: the stand-in script's `--check` (the four files are the same bytes), no change under `game/audio/` or `game/watch/sound/`, and the traces of one round of each of the four `warning_*` setups (`--fixed-fps 60 --trace --seed=1`, headless), which are the same files before and after. The traces hold the events and their times, not which clip was picked. Undo pass on the fixes: 14 single changes, each in its own copy of `game/`, 14 caught, none by a file that did not load. 11 were caught by the check this review wrote or changed for them. The two changes to `start_problem()` (a rail kind left out) were caught by tests that were there before: that patch changes no behaviour and has no check of its own. The change for the literal term (the Grappler's warning made 361 ticks) fails the older half of the same check too, so the new term is not shown on its own. The fixes' own `tools/ci.sh` (the commit `acdf750`'s hook, the one whole run on the fixed tree): all checks passed; 4146 tests, 0 failed, 99 expected (12 more tests than the 4134 of story 2.4's final run); 20 show-me setups; loudness spread 0.11 LU, as before; the stereo check ok. Nothing was heard.

- [x] [Review][Decision] DW-72: on headphones the rope reads nearer than the whisper before it — Sonlm's listen M1 of 2026-12-10 (`--show=warning_grappler`): the rope is a thing and not a voice, from the same direction, "Nearer than the whisper". The rope and the whisper are at one place and get the same distance loss (tests; 4.50 and 4.55 dB down in the setup). Why it reads nearer is not measured; the guess in DW-72 (a dry sound after an echoing one) is untested, and the rope is a stand-in until story 5.9. Choices: wait for the real rope and hear it again; a trial now (the same round rendered with the rope through the cave's room, and 3 dB quieter, to hear side by side); play it quieter (turns round the choice of 2026-12-03); accept it. Decided (Sonlm, 2026-12-10, the recommended option): wait for the real rope. Nothing is changed; DW-72 stays open for story 5.9 with the decision written in.
- [x] [Review][Decision] The rope has no rear shadow, so behind the warden it is up to 2 dB louder, and brighter, than its own whisper — AC 1 says the rope "is never louder or quieter for its distance than the whisper before it (R2)". D10 reads that as "the same distance rule" and gives the rope no rear shadow; D10 was the story writer's reading and was never put to Sonlm ("Not asked, and open to being overruled"). A whisper straight behind is 2 dB quieter and 10 dB duller above 2 kHz; its rope is neither. The test of AC 1's second half (`_test_a_rope_is_never_louder_or_quieter_than_its_whisper_for_its_distance`) has one listener facing the rail, where the shadow is 0.03 dB, so its name says more than it checks. This is not what Sonlm heard in M1 (the shadow there is 0.05 dB), and no setup plays it. Choices: keep D10 and pin it (the turned-away case with its 2 dB written out in a test, the name corrected, and DW-72 gains "hear it turned away too"); give the rope the shadow's 2 dB dip (the `Bridge` bus has no shelf, so the dulling would need a filter of its own: an architecture change). [game/watch/sound/sfx_audio.gd:139] [game/tests/watch/test_sfx_audio.gd:250] Decided (Sonlm, 2026-12-10, the recommended option): D10 is kept and pinned. Done: the test is now `_test_a_rope_and_its_whisper_share_the_distance_rule_and_not_the_rear_shadow` and holds the turned-away case, worked out by hand before the run and right on the first run: the same listener turned right round reads the whisper at its gain less 6.0 dB less 1.9701 dB of shadow, and the rope at its gain less 6.0 dB as before. DW-72 says that story 5.9 hears the real rope turned away too. Nothing that plays is changed.
- [x] [Review][Patch] `level_of()` falls through to `Level.BELOW`, a level two kinds have, where the file's header, `project-context.md` and DW-62's wording say every such return is "a value no kind has" (all six reviewers). So an arm taken out of `level_of()` for a kind that is below cannot be seen, and a fifth kind is seen only through the test's own table size. Tried in a scratch copy: `return -1 as NightTypes.Level` compiles and `test_dead.gd` passes [game/watch/sim/dead_rules.gd:37] Done: the return after the match is `-1 as NightTypes.Level`, which is no level; `test_dead.gd` walks every `DeadKind` and fails on a level that is not one of the three; the header, `project-context.md` and DW-62's wording now say what the code does. The engine's analyser warns about such a cast ("no enum member has matching value"), which a headless run does not show and the editor does: found by raising that warning to an error in a scratch copy, where the file then did not load. The line carries `@warning_ignore("int_as_enum_without_match")` with a comment, and with it the file loads in that copy.
- [x] [Review][Patch] `start_problem()` decides which kinds have a rail by `!= DIVER`: a default in all but name, where D2 names the kinds. Name the Grappler and the returner [game/watch/sim/dead_rules.gd:116] Done: `at_a_rail` names the Grappler and the returner. No behaviour changes for the four kinds.
- [x] [Review][Patch] The stand-in script seeds each clip by its place in the list, and its own comment says "its name". DW-69 tells story 5.9 to take each stand-in out of the list: that would give every later stand-in other bytes, with the rope's measured gain left for a clip that is gone. Give each row a number of its own (today's place), so the four files stay byte for byte [game/tools/make_watch_stand_ins.py:67] [game/tools/make_watch_stand_ins.py:376] Done: each row of `STAND_INS` keeps a number of its own (0 to 3, today's places), the generator is made from the seed and that number, and two rows with one number stop the script. `--check`: all four files the same bytes. Tried in a scratch copy with the tune's row out: the other three stay the same bytes, where the script as committed gave three different files.
- [x] [Review][Patch] "The same bytes each time" is written in six places and rests on an unpinned numpy. Pin the version the committed files were checked with (2.5.5) in the script's header [game/tools/make_watch_stand_ins.py:4] Done: the header pins `numpy==2.5.5`, and `--check` passes with it. The six sentences are left as they are; `WATCH.md`, `project-context.md` and DW-69 say that the version is pinned.
- [x] [Review][Patch] A check that cannot fail: `258 + 102 == 360` compares two literals inside "258 ticks of whisper and 102 of rope are the Grappler's 360" [game/tests/watch/test_dead.gd:496] Done: the term is `ticks.grappler_warning == 360`, with a failure detail.
- [x] [Review][Patch] Nine checks of `_test_the_score_is_written_out_for_every_kind` compare the test file's own tables with each other; only the size line reads game code. Tie each table to `DeadRules` [game/tests/watch/test_bot_nights.gd:1583] Done: for every `DeadKind`, the test's `CRY_OF_KIND`, `WARNING_TICKS` and `SCORE` are held against `DeadRules.level_of()`, `cry_sound()`, `warning_ticks()` and `warning_sounds()` (twelve checks in place of eight).
- [x] [Review][Patch] "nest: slots 2 to 4 never sounded" reads slot 2's first player only [game/tests/watch/test_cry_audio.gd:1100] Done: both players of slots 2, 3 and 4 are read: none playing, none with a clip.
- [x] [Review][Patch] `_score_checked`, "how many sounds the score check has looked at", is raised by a loop of its own beside the call, so it counts the sim's events and not what the check compared [game/tests/watch/test_bot_nights.gd:205] Done: it is raised inside `_score_problems()`, on the line before a sound is compared with its score's entry.
- [x] [Review][Patch] On the bot's paths the score check reads `first_cry_only` from the sim's own `DeadState`, so a sim that set the flag on the wrong dead would be agreed with. No bot path asks for a first cry only: say so as a per-tick problem [game/tests/watch/test_bot_nights.gd:276] Done: `_first_cry_only_problems()` runs on every tick of every bot path; its can-fail cases hand it one of the dead with the flag, and run a real night whose warning asks for its first cry only (noted on each tick).
- [x] [Review][Patch] Four comments still name the Grappler alone, or three lengths, where the returner now shares them [game/watch/sim/night_event.gd:28] [game/watch/sim/warning_start.gd:14] [game/watch/sim/warning_start.gd:17] [game/tests/watch/test_bot_nights.gd:223] Done, all four.
- [x] [Review][Patch] Three sentences state what only a listen can judge: "so that all are equally loud" of the sobs (M3's second half is not answered), and of the rope "nothing voice-like" and "no chord and no voice". "Quicken" stays where it names the timing rule, as AC 3 does [game/WATCH.md:373] [game/tools/make_watch_stand_ins.py:42] [game/tools/make_watch_stand_ins.py:197] Done: `WATCH.md` says the gains bring the sobs within 1 LU by the tool's measure and that whether they are heard to stay as loud is M3; the script's two comments say what the rope is made of ("no formants", "no harmonic series") and leave what it reads as to M1. Comments only: the script's output is the same bytes.
- [x] [Review][Patch] T1 is ticked, and the record says its order was kept for `test_dead.gd` only. Say so on the task's own line [_bmad-output/implementation-artifacts/2-4-the-four-warnings.md:168] Done: T1's line says so.
- [x] [Review][Patch] DW-69 and `WATCH.md` say the library shows a stand-in beside a real clip at the start. It looks only into the folders a row of the table names (`tune/`, `bridge/`), and only at imported files; `town/` and `ambience/` are never listed. What holds all four folders today is `test_project_setup.gd` (each folder's `.wav` files written out, read from the disk) and the script's refusal. Correct both texts [game/WATCH.md:519] [_bmad-output/implementation-artifacts/deferred-work.md:701] Done: both say `tune/` or `bridge/`, imported files only, and name what holds all four folders.
- [x] [Review][Defer] `WatchSoundLibrary` has no `sound.not_imported`, reports no `.wav` that no row claims, matches the stand-in prefix by case in one place and not in two others, and never lists `town/` or `ambience/` [game/watch/sound/watch_sound_library.gd:112] — deferred to story 5.9 (into DW-69): it matters when real recordings arrive, and until then CI fails on any `.wav` in the four folders that the test does not name. From this story, not older.
- [x] [Review][Defer] The loudness tool measures every sound on a level's bus after the below cries; right for the tune, but a later sound on `Above` or `Inside` would have the cave's echo in its window [game/tools/measure_watch_loudness.gd:375] — deferred to story 5.9 (into DW-69): no such row exists. From this story, not older.
- [x] [Review][Defer] A warning's end stops its slot on the tick its last clip is due to end (a Diver's second shriek, a nest's seventh sob): 5 ms of margin on one render, and the length test allows a clip one tick longer [game/watch/sound/cry_audio.gd:185] — deferred as DW-74: the rule is story 2.2's, this story's notes foresaw it, and no listen has found a cut tail.
- [x] [Review][Defer] Two things of the undo list have no test that can go red: "the mix made after `play()`" in both audio nodes (no sound time passes in the runner), and the loudness tool's `_run()` beyond its pure parts (`--write`'s choice of table, the failing exit) [game/watch/sound/sfx_audio.gd:119] [game/tools/measure_watch_loudness.gd:82] — deferred into DW-67 (the frame-loop run the epic 2 retrospective decides on); the first is older than this story (`CryAudio`, story 2.2).

Dismissed, each with its reason, so that the next review does not find it again:
- `at_rest()` leaves `kept` null for a kind with no arm (three reviewers): `start_problem()` drops any kind that is not a `DeadKind` first, and a guard for a state that cannot happen is against the project's rule.
- A `SOUNDED` that names a level's cry plays nothing with no fault; `CryAudio` does not check that a cry's sound is its dead's own; `_emit_sound()` works the event's kind out from the sound (five findings): the sim is the only emitter, and D2 defines exactly this. Guards for states that cannot happen.
- `NEST_SOB_COUNT` 2 divides by zero (three reviewers): the count is the GDD's seven and a test holds it; a retune fails that test first.
- A score entry on or past the warning's end after a retune: `test_dead.gd` holds every entry strictly inside its warning, for every kind.
- `SfxAudio` takes the place from the dead and the along from the event: D10 says so, and the sim fills the event's along from the same `cry_along()`.
- The trace's `SOUNDED` line has no dead id: D5 and the architecture's example give the line as built.
- The stand-in script rewrites `CREDITS.md` from its list, does not write through a temporary file, and can be run from a moved copy: an offline tool whose output is made again by running it; a stand-in left without its row fails the credits test.
- The loudness tool's `--write` can leave one table written and another not: the cries' table does not depend on the others, and all are in git.
- Three points of test style (`score[0]` on a kind with no score, a 23 dB marker written on players, an index into an empty list): each fails the run today when its case is met.
- D10's `stop()` before a player is reused is not built: recorded, and `max_polyphony == 1` is held by a test.

## Dev Notes

### What this story is

Until now a warning was a countdown with one cry at its start. This story gives each of the four warnings its whole score. The sim emits every part on its tick, `CryAudio` plays the cries (the tune among them), and a new node, `SfxAudio`, plays the rope. The tune and three other sounds are stand-ins that a script makes; the tune and the rope are measured like cries.

It is the largest story since 2.2. It has three parts that can each be green on their own: the sim (T2 to T5), the sounds and their measurement (T6 to T8), and the playing (T9 to T12).

### Trial results (scratch scripts in a copy of `game/` at `6004374`, 2026-12-03, Godot 4.7.2 headless, Dummy audio driver)

Nothing here was heard.

- **A fresh `AudioStreamPlayer3D`** has `attenuation_model` 0 (inverse distance), `unit_size` 10, `max_db` 3, `attenuation_filter_cutoff_hz` 5000, `attenuation_filter_db` −24, `panning_strength` 1. After `SoundSetup.configure_cry_player()`: `attenuation_model` 3 (disabled), `attenuation_filter_db` 0, `max_db` 24. So every player of `SfxAudio` must go through that setup (D10).
- **The ticks:** 4.3 s is 258, 3.7 s is 222, 1.7 s is 102, 3.3 s is 198 (`NightTicks.of()`). The nest's sobs by D3's rule start on 0, 456, 872, 1249, 1586, 1884 and 2142 with gaps 198, 158, 119, 79, 40 and 0; the last ends on 2400. Summing in seconds first and rounding each start gives the same seven ticks.
- **From mid-span on six sections** (the feet at along 15.0, z −15, facing the far pier), printed from `SpanGeometry` and `CryMix`: under the left rail of section 2, the place is (−2.5, −2, −22.5), 7.5 m along, 7.91 m away flat, 18.4° left; `mix()` gives −4.551 dB (−4.50 of distance, the rest the small shadow) and a shelf of −0.26 dB. Over section 2: (0, 4, −22.5), 7.5 m, straight ahead, −4.500 dB. The far pier: (0, 0.5, −32), 15.0 m along, −9.000 dB. Under the left rail of section 3 it would be 45° left with a shelf of −1.46 dB, which is why the setups use section 2.
- **A fresh `--write` of the loudness tool reproduces `audio/watch/cries/loudness.json` byte for byte** (`cmp`), with the target at −19.4 LUFS and gains from −10.7 to +6.8 dB. So the tool can be run with `--write` for the new tables without moving any cry.
- **The buses:** `Bridge` (index 4), `Town` and `Ambience` send to Master and hold no effect; `Below` holds its low-pass and its reverb.

### Current state of the files this story changes (read 2026-12-03 at `6004374`)

- `watch/sim/dead_rules.gd`: `level_of(kind)`, `cry_sound(level)`, `warning_ticks(kind, ticks)`, `start_problem()`, `at_rest()`, `start_due(sim)` (step 5: takes the lowest free slot, emits `WARNING_STARTED` then `CRY_STARTED`), `tick(sim)` (step 6: counts down, not on the tick it began; on 0 emits `WARNING_ENDED`, frees the slot, drops the dead), `_event()`. Three of its `match`es end in a `_:` arm that means "a nest". Keep the tick arithmetic exactly: begun on T of N ticks ends on T + N.
- `watch/sim/dead_state.gd`: `id, kind, phase, ticks_left, began, section, side, pier, slot`; `values()` for the checksum. `Phase` has one member, `WARNING`. No phase is added here.
- `watch/sim/warning_start.gd`: `kind, section, side, pier, tick`; factories `grappler()`, `diver()`, `nest()`; `values()`.
- `watch/sim/night_event.gd`: 22 kinds, each with a "Fields:" comment that a test reads from the source. `level` and `dead_kind` are plain `int` with −1 for none.
- `watch/sim/night_types.gd`: `DeadKind { GRAPPLER, DIVER, NEST }`; `dead_kind_id()` ends in a `_:` arm.
- `watch/content/sound_cues.gd`: three rows; `has()`, `row()`, `ids()`; the column constants `SOUND`, `CLIPS`, `BUS`, `CUE`, `CUE_CLASS`.
- `watch/sound/cry_audio.gd`: `setup(cries, night_seed, faults)`; `_start()` checks slot, dead and row, routes the slot, calls `_choose(level)`, places a free player, notes the along and the gain, mixes once and plays; `_end()` stops both players of a slot; `_choose(level)` with `_last_clip` and `_pinned` keyed by level; `_free_player()`; `_mix_slot()`, `_write_mix()`. Keep the order inside `_start()`: the along and the gain are written before the first mix.
- `watch/sound/sound_setup.gd`: `configure_cry_player()`, `route_slot()`. Not changed; `SfxAudio` calls the first.
- `watch/sound/watch_cry_library.gd`: discovers the three level folders and one table. Not changed, but for the table reading moved into a static both libraries call (D8).
- `watch/night/night.gd`: `setup()` makes the span view, the warden, the hands and `CryAudio`, in that order, each a consumer.
- `watch/core/watch_session.gd`: `options`, `setup_problems`, `cries`. `watch/main.gd`: `start_sound(cries, layout)` is static and tested (`test_main_flow.gd`).
- `tools/measure_watch_loudness.gd`: `_run()` measures `_library.all_clips()` through `options["slot"]` and each clip's level; the pure parts are statics at the bottom, each with a test.
- `watch/debug/show/show_setups.gd`: sixteen rows; `cry_turn`, `cry_rooms` and `cry_distance` are the patterns (named tick constants, a loop over rounds). `watch/debug/debug_tools.gd`: `prepare_night()` pins clips for two setups; nothing is pinned here.
- `watch/debug/bot/night_bot.gd`: `paths()` lists every path; `cries` (3060 ticks, six warnings) is the pattern for the new one.
- `watch/debug/trace.gd`: `DEAD_KINDS` and `_dead_line()` (a rail is printed for a Grappler only).
- **Not touched:** `SpanGeometry` (the places are there); `CryMix` (the rope calls `distance_db()` and `near_amount()`); `watch_bus_layout.tres`; the 13 cry clips and `cries/loudness.json`; the stereo tool; the cry gallery; `tools/ci.sh`; everything of the ear test.

### The sim

- The ticks of a tick: step 5 starts what is due (`WARNING_STARTED`, then the first cry); step 6 counts every warning down and emits what its score has on this tick, then any `WARNING_ENDED`. A warning is not counted on the tick it began, so its first later sound cannot come on that tick.
- Events of one tick are in the order of `sim.dead` (the order the dead started). For one of the dead, a later sound and its `WARNING_ENDED` never share a tick: the last entry of every score is before the end.
- `CRY_STARTED` for a later cry carries the same facts as the first: the dead's id, kind, level, section, side, along, its slot, and the sound.
- The checksum already covers `ticks_left`; `first_cry_only` joins it through `DeadState.values()` and `WarningStart.values()`.
- A bare `match` arm for a kind that is not one of the four is a state that cannot happen once `start_problem()` has dropped bad entries: do not add a guard for it (project rule), name the four.

### The players

- **A Diver's second shriek** starts 36 ticks (0.6 s) before the first ends. `CryAudio` has two players per slot for this (story 2.2); R1 makes the second another clip than the first.
- **A nest's sobs:** sob seven starts on the tick sob six ends. In real time sob six's player may still be sounding for a few milliseconds, so sob seven takes the slot's other player, which has been free since sob five ended. That is the design, not a fault.
- **`WARNING_ENDED` stops a slot's players on the tick their last clip is due to end** (a Diver's second shriek, a nest's seventh sob). On a machine that drops frames the sim's ticks and the sound's own clock can be a few milliseconds apart, and the stop can fall inside the clip's faded tail. Story 2.2's rule is kept; if a listen finds a clipped tail, that is a finding for the deferred list, not something to work round here.
- **In the test runner no sound time passes,** so a player never ends by itself: once a second cry has started in a slot, both of its players read as playing until `WARNING_ENDED`. Tests that count playing players must expect that (see "Tests that pin what changes").
- `DebugTools.sounding_players()` counts every `AudioStreamPlayer3D` under `Main`, so `SfxAudio`'s players are in the `GAME_LEFT` line with no change.

### Tests (one file per system; spec values written out literally, never read from the constants under test)

- **`test_dead.gd`** (changed):
  - the four kinds and their ids; `level_of()`, `cry_sound(kind)` and `warning_ticks()` for each (360, 480, 2400, 360); the FR13 walk over all four kinds (a returner's events carry level below and the sound `tune`, whatever else its entry holds);
  - `warning_sounds()` for each kind, as D2's table, and that every entry is inside its warning's length and in rising order;
  - a Grappler due on 30: `SOUNDED` on 288 with `rope_strained`, its dead's facts, no slot; ended on 390; nothing else;
  - a Diver due on 10: cries on 10 and 232, both slot 1 and `cry_above`; ended on 490;
  - a nest due on 20: cries on 20, 476, 892, 1269, 1606, 1904 and 2162 (seven, all slot 1, `cry_inside`); ended on 2420; in each pier and on both defs;
  - a returner due on 30 at a right rail: `WARNING_STARTED` (kind returner, level below, its section and side) and `CRY_STARTED` with `tune` in slot 1; `SOUNDED` on 288; ended on 390;
  - an entry with `first_cry_only`, for each kind: its first cry, its full length, nothing else; `at_rest()` keeps it;
  - bad returner entries (`dead.bad_start`): a section outside 1 to n, a side that is not a side, a tick below 0;
  - the tie: `DeadConstants.CRY_CLIP_S` equals `SoundConstants.CRY_CLIP_S`; 258 + 102 = 360.
- **`test_night_sim.gd`** (changed): `SOUNDED`'s Fields comment; the kinds the events' check drives through (add `NightBot.warnings`); two nights that differ only in one entry's `first_cry_only` have different checksums on the tick after it starts.
- **`test_sound_cues.gd`** (changed): the five rows written out; every kind's cry has a row; every sound `warning_sounds()` can name has a row; the tune's bus is the level bus of the returner's level; a level's cry row agrees with the cry library's folder, as today.
- **`test_trace.gd`** (changed): a returner's lines (`returner#4 s2 L`); `SOUNDED`'s line; the traced warning gains its rope line.
- **`test_watch_sound_library.gd`** (new): with fakes: a row's clips are found by `<what>_<n>.wav` and by `placeholder_<what>_<n>.wav`, and not by another sound's name in the same folder; each problem code, and that nothing is pushed; a stand-in alone is no problem; a stand-in beside a real clip is `sound.placeholder_mixed`. On the real folders: no problem; `tune` has one clip, 257 to 259 ticks long; `rope_strained` one, 101 to 103; all four stand-ins are `FORMAT_16_BITS`, mono and 44,100 Hz (the bell and the wind are read from their paths, since they have no row); the tune's phrase, the rope and the bell do not loop (the wind's loop is story 2.5's to set, so nothing is held about it here); the tune's and the rope's gains are in their folders' tables.
- **`test_project_setup.gd`** (changed): every `.wav` under `audio/watch/` outside `cries/` has a row of its own in its folder's `CREDITS.md`; each `placeholder_*` row says it is a stand-in until story 5.9 and names no AI; no folder holds a stand-in beside a real clip. Each check has its can-fail line, as the cry credits have.
- **`test_measure_watch_loudness.gd`** (changed): a sound's gain against a given target and level; the verify judgement over the cries and the other sounds (1.1 LU fails, 1.0 passes, a level other than 0 is taken off first); what stops a run now that there are two libraries.
- **`test_cry_audio.gd`** (changed):
  - a returner's `CRY_STARTED`: the slot sends to `Below`, the player is at the rail's place, the clip is the tune's and its gain the tune's; over many cries a Grappler never plays the tune's clip and a returner never a whisper;
  - "never the same clip twice running" still holds per sound;
  - a Diver from the sim: after tick 222 two players sound in its slot with two different clips; after `WARNING_ENDED` none;
  - a nest from the sim, the listener still: seven clips start on the seven ticks; `volume_db` less the clip's gain is the same for all seven (D15), and no two running are the same clip;
  - a sound with no clip in the library plays nothing and reports nothing.
- **`test_sfx_audio.gd`** (new): eight players, each set up as a cry player (`ATTENUATION_DISABLED`, the distance filter 0 dB, `max_db` 24); a `SOUNDED` rope: its bus is `Bridge`, its place the rail's, its stream the rope's; its `volume_db` is the clip's gain less 0.6 dB per metre along (0, 5, 12.5, 25 and 30 m: 0, −3.0, −7.5, −15.0, −15.0), the same whatever the facing (no shadow), and it follows the listener with no step; AC 1's second half: for one listener on the centre line, 10 m along from the rail's place and facing the far pier, a Grappler's whisper through a real `CryAudio` reads its clip's gain less 6.0 dB less its small shadow (the rail is 2.5 m to the side; the shadow written out), and its rope through a real `SfxAudio` reads its own clip's gain less 6.0 dB exactly; its panning strength is 1 at 2 m flat and beyond, 0.5 at 1 m, 0 over the point; right after `on_tick()`, before any `mix_now()`, the volume is already right; `WARNING_ENDED` does not stop it; the faults `sound.no_row` and `sound.unknown_dead`; a ninth sound while eight play takes the player that started first; in a night screen, the warden's node comes before `SfxAudio` and at no later process priority, and `SfxAudio` after `CryAudio`.
- **`test_show_setups.gd`** (changed): twenty names; each new row, its def (the start at along 15, each entry's kind, place and tick for the first two rounds written out, the round count), its screen; each of the three older setups has `first_cry_only` on every entry and still plays 40, 36 and 30 cries; the four new ones have it on none.
- **`test_bot_nights.gd`** (changed): D17's checks and their can-fail tests.
- **`test_main_flow.gd`** (changed where it calls `start_sound()`): the sound library's problems reach the start page; the real start has none.
- **Not testable headless:** what any of it sounds like. Those are M1 to M5.

### Tests that pin what changes (change the test with the code, and say so in the record)

- `test_dead.gd`: the enum's keys; "nothing from tick 31 to 389" for a Grappler (a `SOUNDED` on 288 now); "events on ticks 0, 10 and 490 only" for a Diver (and 232); "0, 20 and 2420 only" for a nest (and the six later sobs); every call of `cry_sound(level)`.
- `test_voices.gd` (`_slots_by_tick()` collects the slot of every `CRY_STARTED`, so later cries join its tables): `_test_the_lowest_free_slot` becomes `{0: [1, 2, 3], 222: [2], 361: [1], 456: [3], 481: [2]}` (the Diver's second shriek, the nest's second sob); in `_test_a_fifth_is_a_fault` the `later` table becomes `{242: [3], 456: [1], 466: [2], 600: [3]}`. Its Grappler-only tests do not move (a rope is not a cry).
- `test_sound_cues.gd`: the list of ids; "every row was looked at" counts three; `cry_sound(level)`.
- `test_trace.gd`: `_test_traced_warning` (a Grappler and a nest due on 30, 391 ticks) gains `  4.800 SOUNDED           rope_strained s3 R` before the Grappler's end.
- `test_cry_audio.gd`:
  - `_open()` and every `setup()` call (the sound library);
  - `_clip_order()` and others that call `DeadRules.cry_sound(level)`;
  - `_test_a_warning_ends`: its Diver's slot holds two players from tick 222, so "slot 2's player plays on" reads 2, not 1;
  - `_test_a_whole_fed_night`: "a held slot sounds exactly one player" becomes one before a warning's second cry and two after it; the count of looks per dead becomes `{1: 360, 2: 738, 3: 4344, 4: 360, 5: 4344, 6: 738}` (a Diver: 480 + 258; a nest: 2400 + 1944); the distance reach does not move. Work the counts out again before writing them;
  - `_test_two_clips_in_one_slot` feeds its second cry by hand because the sim had none: let the sim's own second shriek do it.
- `test_bot_nights.gd`: `WARNING_TICKS` and `CRY_OF_KIND` (the returner); the `cries` path's counts of `WARNING_STARTED` and of distance looks (12960) do not move, because its six warnings do not.
- `test_show_setups.gd`: the list of sixteen names and `size() == 16`.
- `test_main_flow.gd`, `test_watch_cry_library.gd`: only where a signature moved.
- **This list is what was found by reading, not a promise that it is whole.** Visit every test that advances a real warning past its first tick, or that counts events, cries or playing players, not only these. The expected values here were worked out by hand from the ticks: work each out again before writing it.

### Undo list (T14; at least one test must go red for each)

- **The score:** each offset a tick early and a tick late (258, 222, each of the six sob starts); a sob missing; an eighth sob; the gaps equal (99 each) and reversed; the rope as a cry (`CRY_STARTED`) and a later sob as `SOUNDED`; the Diver's second shriek with another sound; the returner with no rope; the score read from `sim.tick − began` made wrong by one; a later sound emitted on the start tick; a later sound after `WARNING_ENDED`.
- **The kind:** the returner at another level; with the Grappler's sound; with its own warning length of 300; missing from `start_problem()` (a bad section accepted); `at_rest()` dropping its side; `dead_kind_id()` giving it another kind's id.
- **`first_cry_only`:** ignored (the score plays); it shortens the warning; `at_rest()` drops it; left out of either `values()`.
- **`SOUNDED`:** a slot set on it; the wrong along, section or side; no `dead_id`.
- **The table:** each new row's bus, clips and cue; a row missing.
- **`WatchSoundLibrary`:** a sound finding another sound's clip in its folder; a stand-in raising a problem; a mixed folder raising none; a missing table entry raising none.
- **The tool:** the cries' target moved by the other sounds; the level added with the wrong sign; verify passing at 1.1 LU; the tune measured through `Bridge`; the rope through `Below`.
- **`CryAudio`:** the clip chosen by level (a returner whispers); the tune's gain taken from the cry library (0 dB); the same-clip rule keyed so that a tune resets a whisper's.
- **`SfxAudio`:** a player not set up (the engine's attenuation on); the distance not added, added twice, counted to the place's z; a rear dip added; the panning not narrowed; the mix made after `play()`; stopped on `WARNING_ENDED`; the bus not the row's; `SfxAudio` put before the warden's node.
- **The bot:** each line of the sequence check handed a wrong value by hand; the per-tick call taken out of `_each_tick()`; the returner's 360 made 359.
- **The setups:** each entry's kind, place and tick; each round count; the start; `first_cry_only` missing from one entry of each older setup, and set on one of a new one.

### Manual checks for Sonlm (each with its show-me setup)

- **M1** (Main Run Args `-- --show=warning_grappler`): a whisper from ahead and a little to the left, then a straining rope from the same place, 6 s in all, every 10 s. Does the rope read as a rope under strain, and not as a second cry? Does it seem to come from where the whisper came from, neither nearer nor farther?
- **M2** (`-- --show=warning_diver`): two shrieks from ahead, the second starting before the first has ended, 8 s in all, every 12 s. Does it read as one threat overhead?
- **M3** (`-- --show=warning_nest`): seven sobs from the far pier over 40 s, every 45 s. Are they heard to quicken? Do they stay as loud as they began?
- **M4** (`-- --show=warning_tune`): a whisper and its rope; 10 s later the tune and its rope, from the same rail. Does the tune read as a different voice from the whispers? Does it read as coming from below?
- **M5:** M1 to M4 once on headphones and once on the laptop's speakers.
- The agent may render the setups and measure their sound tracks (T15). What is heard is NOT verified until Sonlm says so. Record Sonlm's words as given.
- The bell and the wind are not played by anything yet; their listens are stories 2.8's and 2.5's.

### Wording owed (goes into DW-62 in T13; no planning document is edited by this story)

- Architecture, the dead: the fourth kind is `DeadKind.RETURNER`; a warning's later sounds are one table in `DeadRules` (`warning_sounds()`), emitted in step 6; the per-kind rule scripts arrive in epic 3 with the phases after the warning, not in story 2.4 as story 2.2's record said.
- Architecture, Event System: `SOUNDED` and its fields. Novel Pattern 2: for a sound that is not a level's cry, the clips column is `<folder>/<what>`; `WatchSoundLibrary` loads those clips and their gains; a `StartState` entry can ask for a warning's first cry only.
- Architecture, Audio: `SfxAudio` sets its players up as cry players and applies the distance loss and the near fade, and no rear shadow; every played folder under `audio/watch/` has its own `loudness.json`, measured against the cries' target.
- GDD, Game Mechanics 1: the straining rope is as loud as a cry at the same distance (Sonlm, 2026-12-03) and has no rear shadow; the nest's gaps are 3.3 s falling by a fifth each time (198, 158, 119, 79, 40 and 0 ticks).
- `epics.md`, story 2.4: the rope's clip is `bridge/placeholder_strain_1.wav` and the tune's `tune/placeholder_phrase_1.wav`; the three older cry setups keep single cries.

### Project Structure Notes

- New in `game/watch/`: `sound/watch_sound_library.gd` (`WatchSoundLibrary`), `sound/sfx_audio.gd` (`SfxAudio`). The architecture names `sfx_audio.gd`; the library is this story's (in "Wording owed"). Two new `class_name`s: run the import before the tests.
- New elsewhere: `game/tools/make_watch_stand_ins.py`; `game/audio/watch/tune/`, `bridge/`, `town/`, `ambience/`, each with its `.wav`, its `.wav.import` and `CREDITS.md`, and `loudness.json` in the first two; `game/tests/watch/test_watch_sound_library.gd`, `test_sfx_audio.gd`.
- No new file in `watch/sim/`: the purity check stays as it is.
- `tests/` and `tools/` are not runtime: the stand-in script is never run by the game or by CI.

### Project Context Rules (the ones this story touches)

- Fully typed GDScript; `:=` only for `const X := preload(...)`. `##` on every script and every non-obvious member, saying why.
- `watch/sim/` is node-free and names nothing outside `watch/sim/`, `watch/content/` and `WatchFaults`. Its sound ids are plain `StringName`s, and a test ties each to its row.
- Time is whole ticks. Constants are seconds with `_S`, turned into ticks once in `NightTicks`. A timed rule counts down; nothing compares against the clock.
- Store base facts only. Every stored fact is in the checksum.
- Every number that is a rule of play or of sound is a named constant with a `##` line citing its source and a unit suffix (`_S`, `_DB`, `_LU`; metres carry none).
- The audio nodes decide nothing but which clip plays: the sim emits each part of a warning as a timed event. A sound that is not a row of `SoundCues` cannot be played.
- Distance loudness is a rule, not the engine's (AD-6): every placed player uses `ATTENUATION_DISABLED`. Never balance with a bus volume. A bus value has one owner (AD-51).
- No `load()` during play: both libraries are discovered at start. A setup problem is collected and shown on the start page; nothing in a library pushes.
- A fault is `faults.report(&"system.what", detail)`; no `assert`, no crash, no `print` in runtime code outside `watch/debug/`.
- `watch/debug/` is one-way: `Main` reaches it by `call`, never by name.
- Offline tools are Python with numpy, in `game/tools/`, run through `uv`, each with its PEP 723 header.
- No AI voices, no AI-made cries; every asset allows commercial use and is credited; a stand-in is named `placeholder_*` and never sits beside a real file.
- After adding an asset: `godot --headless --path game --import`. A new `.wav` is imported with the lossy default until its `.import` says otherwise.
- Tests: spec values written out; a situation only through a `StartState`; a test that installs the game's layout puts the default back in `_after_all()`, after `EngineGlobals.apply()`.
- Undo each rule, guards too; a catch is a failed check, never a file that did not load; a guard whose state cannot happen is deleted.
- Headless cannot check sound: M1 to M5 are Sonlm's, each with its show-me setup, and are never reported as verified.
- Run CI and any commit touching `game/` in the background, one at a time (about 10 min). To run only some tests, use a scratch copy of the runner that takes `TESTS` and `ONLY` from the environment. Never two engines on the real tree.
- A render of the game ends with `-- --frames=<n>`, never `--quit-after`. A tool that plays sound waits 0.3 s of real time after its last `stop()` before it quits.
- Commit on `ear-test-prototype` and push it after the commit (never `main`, never `--no-verify`, never a force push). The repository is public.

### Previous story intelligence (stories 2.2 and 2.3 and their code reviews)

- **Records say only what was measured.** Ticks, levels, differences, counts. Never "sounds right", "quickens" or "reads as a rope": those are Sonlm's.
- **A document must not state as fact what a listen is still to judge.** Write what is built and measured, and name the check that will judge it.
- **A check that cannot fail is the usual finding.** A per-tick check that only looks at ranges, a count read from the code under test, an expected clip read from the library under test. D17 is written against that; write expected file names and ticks out.
- **Print engine facts before relying on them.** The trial did for the player's defaults. An engine property is a 32-bit float: compare what is read back with a tolerance.
- **In the test runner** the engine's blend fraction is 1.0, no sound time passes, and a lambda captures a local number by value (what a lambda records goes into an array or a member).
- **A cry measured straight after a `Below` cry reads the cave's echo.** The tune goes through `Below`: in the tool it is measured after the tool's own quiet, as the below cries are, and in renders the rope is read from the difference of two tracks, not from one.
- **The audio server keeps the layout's own effect objects.** A test that writes on them calls `EngineGlobals.apply()` before it puts the default layout back.
- **A new clip's `.import`** gets the lossy default; `test_watch_cry_library.gd` caught that for the cries, and this story's library test must for the stand-ins.
- **Timing of the work** (story 2.3, 45 min): the baseline CI's 10 minutes are for writing the failing tests in a scratch copy; the undo script gives each change a group so a setup change does not wait for the bot file; after the final CI nothing under `game/` is touched until the commit has landed, and a correction found meanwhile is a follow-up commit.

### Git intelligence

The last commits are story 2.3 (`628b17c` the story file, `cc8d874` the implementation, `5ea205f` three wordings, `b926ea7` a memory note, `6004374` the review's fixes). Patterns to follow: `watch/sound/cry_audio.gd` (a consumer that checks, places, notes, mixes once and plays: `SfxAudio` is the same shape without slots or filters); `watch/sound/watch_cry_library.gd` and `tests/watch/fake_cries.gd` (a library with swapped `Callable`s and its fakes); `tools/cut_cries.py` (the PEP 723 header, the WAV writing, the normalising, keeping a clip's `.import`); `watch/debug/show/show_setups.gd` (`cry_distance`); `tests/watch/test_bot_nights.gd` (`_cry_problems()`: a per-tick check that takes plain values so a test can hand it wrong ones). No library was added to the project.

### Latest technical notes (Godot 4.7.2, pinned; no upgrade in this story)

- `AudioStreamPlayer3D`'s defaults are listed under "Trial results": never play a placed sound of the game on a player that has not been through `SoundSetup.configure_cry_player()`.
- A player's `bus` is a `StringName` set per player; `SfxAudio` sets it from the row before each play. `Bridge` holds no effect, so nothing of a slot's filters applies.
- `AudioStreamWAV.get_length()` gives the clip's seconds; the length tests round `× 60` to ticks, as the cries' test does.
- The import setting is `compress/mode` in the clip's `.wav.import` (0: uncompressed PCM; 2: Quite OK Audio, the default for a new file).
- `uv run <script>` reads the script's own PEP 723 header; nothing is installed into the system.

### Decisions taken with Sonlm

Asked at the end of `gds-create-story`, 2026-12-03, each with what it is for. Sonlm chose the recommended option in all three:

- **D6, the three older listening setups:** `cry_turn`, `cry_rooms` and `cry_distance` keep playing only each warning's first cry, through `first_cry_only` on their entries, so their timing and the numbers measured for them in stories 2.2 and 2.3 stay true. Whole warnings are heard in this story's four setups. Declined: whole warnings in those three, re-timed and measured again; holding this story's build until the listens of 2.2 and 2.3 are answered.
- **D11, the rope's level:** as loud as a cry at the same distance, measured by the loudness tool under the same 1 LU rule. Declined: 3 dB under a cry; 6 dB under a cry.
- **D14, how the four stand-ins are imported (DW-64):** uncompressed, as the cries are. Declined: uncompressed but for the wind; Godot's default for all four.

Not asked, and open to being overruled: every other decision. The ones Sonlm would notice by ear are D10 (the rope has no rear shadow: behind the warden it is as bright as ahead, and up to 2 dB louder against its whisper), D13 (what each stand-in is made of), D16 (where each setup's warning comes from; the nest's 9 dB down from mid-span; no clip pinned, so a nest's seven sobs are several voices) and D1 (the returner's warning is as long as a Grappler's by one shared number).

### References

- `_bmad-output/planning-artifacts/gdds/gdd-3d_game-2026-11-19/epics.md`: Epic 2 (goal, in and out); "what the stories must cover" (FR14, FR19, A5; the stand-ins made by script; each stand-in measured like the sound it stands for and with a listening check of its own; warnings start through the `StartState` until 2.5); "Epic 2: story detail" (R1, R2, R8, R10; stories 2.2 to 2.5 for the boundaries; "Sound is checked twice").
- `_bmad-output/planning-artifacts/gdds/gdd-3d_game-2026-11-19/gdd.md`: Game Mechanics 1 (the named exception; warnings; during the night; every sound has a visual cue); Game Mechanics 5 (the one who keeps coming back); Asset Requirements. `decision-log.md`: GD-57, GD-65, GD-71, IN-19.
- `_bmad-output/game-architecture.md`: AD-5, AD-6, AD-7, AD-14, AD-17, AD-45 and Novel Pattern 2; Audio Architecture; Event System; Order inside a tick (AD-34); State Patterns; Game Assets; AD-46; "Built when"; Debug Tools (AD-56, AD-63).
- `_bmad-output/planning-artifacts/ux-designs/ux-3d_game-2026-11-19/EXPERIENCE.md`: the pointer cues (swaying ropes for the tune).
- `_bmad-output/project-context.md`: The night is a simulation; Sound; Testing Rules; Platform & Build Rules (imports); "Sound is the game".
- `_bmad-output/implementation-artifacts/2-2-cry-rules-for-a-walking-listener.md`: D3 (a warning until story 2.4), D7, D9, D13, D14; "Review Findings" (the `_:` arms; the checks that could not fail).
- `_bmad-output/implementation-artifacts/2-3-cries-from-places-and-distance.md`: D1, D2, D7, D8, D9; the Debug Log's renders.
- `_bmad-output/implementation-artifacts/deferred-work.md`: DW-62, DW-64, DW-67.

## Dev Agent Record

### Agent Model Used

Claude Fable 5.2 (claude-fable-5-2), gds-dev-story.

### Debug Log References

- Agent start: 2026-12-03 20:55 +0700 (gds-dev-story). Baseline commit `ecb544c`. The work stopped three times and was taken up again on Sonlm's "continue": it ran 2026-12-03 20:55 to 21:09 and 22:05 to 22:06, 2026-12-07 17:35 to 18:38, and 2026-12-08 from 22:08.
- T0 baseline (`tools/ci.sh` on the untouched tree): all checks passed. Tests 3500 passed, 0 failed, 90 expected; 2 `--start` values; 16 show-me setups; loudness spread 0.11 LU; 10 min 22 s. As the story expected. No other engine was on this tree.
- **T1 red, and where T1's order was not kept.** `test_dead.gd`'s new tests were written first, in a scratch copy of `game/`, and run against the unchanged code: the file did not load (it names `DeadKind.RETURNER`, `WarningStart.returner()` and `NightEvent.Kind.SOUNDED`, which did not exist). Every other test was written with or just after the code of its own task, not before T2 as T1 asks. Their first runs:
  - `test_dead.gd` with the sim code in: 186 passed, 39 failed, on a parse error in the code (below); then 234 passed. The five sim files together (`test_dead`, `test_voices`, `test_night_sim`, `test_sound_cues`, `test_trace`): 546 passed, 0 failed, before T6.
  - `test_watch_sound_library.gd`: 96 passed, 5 failed. Three because the two new tables were not written yet (T8 writes them); two because the test expected the engine to stay silent on a gain of `1e999` (it warns "Exponent too high", now an expected warning). Then 101 passed.
  - `test_cry_audio.gd`: did not load (the test handed `cry_sound()` a level); then 275 passed, 2 failed, both on `cry_distance`, whose entries had no `first_cry_only` yet (T12): the second shriek moved the numbers D6 protects, as D6 said it would. After T12, 288 passed and 1 failed (a count of setup names in the test, 17, now 21); then 289.
  - `test_sfx_audio.gd`: 75 passed on its first run. It was never seen red before the undo pass.
  - `test_bot_nights.gd`, the new tests: 222 passed, 1 failed (the test looked for a text with apostrophes in the bot's record, which is printed escaped: the trap story 2.3 met; now three `contains` checks).
  - So for everything but `test_dead.gd`, what shows that a test can fail is the undo pass (T14), not a red run before the code.
- **A parser fact, printed before it was relied on:** a function whose body is a `match` over the four kinds with no `_:` arm does not compile without a `return` after it ("Not all code paths return a value"). Each such trailing return gives a value no kind has (`&""`, 0, an empty table), and a test walks every `DeadKind` and fails on that value.
- T6, the stand-ins. Two runs of the script wrote the same bytes (sha256 of each of the four files), and `--check` exits 0 (run again on 2026-12-08 before the final CI: "the files on disk are what this script makes"). Samples: 189,630, 74,970, 176,400 and 882,000. The four `.import` files have `compress/mode=0`; with two of them put back to the default in a scratch copy, the library's test fails on those two clips' format.
- T8, the loudness tool, run for real (headless, the Dummy driver, the game's own buses):
  - A fresh `--write` left `audio/watch/cries/loudness.json` byte for byte (`git diff --stat` empty) and wrote the two new tables.
  - The rope reads -18.52 LUFS alone (`--only=`) and in the full run; the tune -7.58 LUFS alone and in the full run. Gains: -0.8 dB (rope) and -11.8 dB (tune), for the cries' target of -19.4 LUFS.
  - `--verify`: the cries 0.11 LU apart, as before; with the two other sounds 0.12 LU apart; 2 min 10 s for 15 clips.
  - In a scratch copy with the tune's gain 1.5 dB off, `--verify` printed "1.56 LU apart (limit 1.0): FAIL" and exited 1. That run is the only thing that exercises the tool's own `_run()`; the tests reach its pure parts.
- The whole suite once the tasks were in (scratch runner on the project tree, before the last small additions): 4103 passed, 0 failed, 98 expected; 8 min 38 s.
- **Which clip each older setup plays, before and after** (a scratch script on a copy of the tree at `ecb544c` and on the final tree; `cry_rooms`, `cry_turn` and `cry_distance`, seeds 1 to 3): the same clips in the same slots on the same ticks. So D6 holds for the clips too, not only for the times.
- **T14, the undo pass.** 243 single changes, each made alone in a copy of `game/` with its own `XDG_DATA_HOME`, 5 copies at a time, from a script, in three rounds (166 in 8 min 48 s, 68 in 16 min 26 s, then 9 more with the re-runs in 21 s). Each ran the test files of its group.
  - **Undone 243: 242 caught, each by a failed check in a file that loaded; 1 changed nothing and its line was deleted.**
  - Four survived the first round. Three were missing checks, now written, and their changes caught on the re-run: a second `discover()` kept the first one's gains; the night's `SfxAudio` was handed another fault list than the night's own; `mix_now()` wrote on a stopped player. The fourth was `oldest.stop()` in `SfxAudio._free_player()`: taking it out changed nothing a test could read, because `play()` on a player with `max_polyphony` 1 starts it over. The line is deleted and `max_polyphony == 1` is now a check.
  - One change of the third round survived as written (the script's name taken out of one row of a `CREDITS.md`, while the page's first paragraph still named it). Rewritten to take both out, it was caught.
  - **The judge was wrong twice, and both times it erred toward "not caught".** It first called 13 caught changes "did not load" because their output held the words "Parse Error" or "does not load" (the second is part of two checks' own names). It now takes only the runner's own line (`FAIL  runner: <file>: does not load`). All 13 were run again and caught; no copy failed to load.
  - **Two runs ended in an engine crash and gave no result** (`row.rope_bus` in round 1, `setup.start_tune` in round 2: the last 200 characters of output were the end of a C++ backtrace; the rest was not kept). Both changes were caught when run again, alone. **The crash is not the changes' doing and not this story's** (measured 2026-12-08). On unchanged code, with the same five test files in a run and 5 engines at a time, 5 of 150 runs crashed the same way; one of 20 repeats of the two changes did, and the other 19 were caught. The hunt was then stopped early: of 100 planned runs with the thirteen fast test files in one run, only 6 finished, and 1 of those crashed; 50 planned runs with two files never ran. Every crash was inside `test_cry_audio.gd`, on a thread other than the main one, with the same five return addresses. With `test_cry_audio.gd` alone, the tree at `ecb544c` (before this story) crashed in 1 of 200 runs and the final tree in 1 of 200, same addresses. The cause is not found. It is DW-71, new.
  - **One item of the story's undo list was not undone as written:** "the mix made after `play()`". Swapping the two lines in `SfxAudio._start()` leaves the same values on the player by the time anything in the runner can read them, so no test here can go red for it. What was undone is the mix left out at the start (caught: the player starts at its last volume). The same holds for `CryAudio` since story 2.2.
  - After the survivors' fixes, the 44 changes to the two audio nodes, the night's wiring and the session were run again on the final tree: 43 caught, and the deleted line's change no longer finds its text.
- **T15, measured on renders** (one round of each setup from a copy of the final tree: `xvfb-run`, Forward+ on llvmpipe, `--write-movie` with `--fixed-fps 60`, ended with `-- --frames=<n>`, `--trace --seed=1`). Nothing here was heard. The sound track is about 0.04 s behind the tick's own time in every render, so times are counted from where the first sound begins in the track.
  - **`warning_grappler`.** The trace: `CRY_STARTED` at 0.500 s, `SOUNDED rope_strained s2 L` at 4.800 s, `WARNING_ENDED` at 6.500 s. The rope alone is the difference of two tracks (the second render from a copy whose `SfxAudio` plays nothing): it starts 4.303 s after the whisper's start and ends 5.999 s after it (4.3 s and 6.0 s by the rule; both inside the 0.05 s asked). Over its 1.7 s the rope is -26.41 dBFS RMS; the whisper over its 4.3 s is -26.70 dBFS RMS (RMS is not LUFS: the tool's numbers above are what makes them equally loud). The whisper's echo under the rope is -34.93 dBFS, 8.5 dB under the rope.
  - **`warning_diver`.** The shrieks begin 3.701 s apart (3.7 by the rule), from two different clips; the second clip ends by itself 5 ms before the warning's end stops the slot.
  - **`warning_nest`.** The seven sobs begin 0, 7.605, 14.539, 20.821, 26.443, 31.403 and 35.701 s after the first (by the rule 7.600, 14.533, 20.817, 26.433, 31.400, 35.700: each within 0.01 s). No two that sound together are the same clip. Their levels are not compared (different clips; story 2.3 D8).
  - **`warning_tune`.** The tune begins on its tick to 0.05 s, and its rope 4.30 s after it. **Over the rope's 1.7 s, what is left of the tune in the cave is -25.43 dBFS: 1.0 dB louder than the rope itself (2.6 dB louder in the left channel),** where the whisper's echo is 8.5 dB under its rope. Recorded as DW-70 with the choices; whether the rope after the tune still reads as a rope is part of M4.
  - **DW-67, a night in a real frame loop** (a scratch `SceneTree` script outside the project, `--fixed-fps 144`, `warning_grappler`, W held from tick 289): on all 408 frames the rope played, its player's `volume_db` less the clip's gain was the rule's value for the camera's z, to 0.000001 dB. On 406 of them the camera's z differed from the sim's (by up to 0.083 m), on 374 the blend fraction was strictly between 0 and 1, and 199 were past the section's edge at along 10. The greatest change from one frame to the next was 0.0146 dB. Added to DW-67.
- Final `tools/ci.sh` on the final tree: all checks passed. Tests 4134 passed, 0 failed, 99 expected (634 more than the baseline); 2 `--start` values; 20 show-me setups (the four `warning_*` among the smoke runs); loudness spread 0.11 LU, as before (CI reads the cries' own line); the stereo check ok; 11 min 40 s. It was the first whole `tools/ci.sh` on the implemented tree, and it ran alone on the machine.

### Completion Notes List

- Ultimate context engine analysis completed - comprehensive developer guide created (gds-create-story, 2026-12-03).
- **What was built (gds-dev-story, 2026-12-03 to 2026-12-08).** Every kind of threat now plays its whole warning, and the sim decides every part of it.
  - **The sim.** A fourth kind, `DeadKind.RETURNER` (level below, sound `tune`, a Grappler's warning length). `DeadRules.warning_sounds()` is the one table of a warning's later sounds: the rope 258 ticks in (Grappler and returner), the second shriek 222 ticks in, the sobs 456, 872, 1249, 1586, 1884 and 2142 ticks in. Step 6 emits each on its tick: a kind's own cry as another `CRY_STARTED` in the warning's slot, anything else as the new `SOUNDED` (no slot). `WarningStart.first_cry_only` (set by `with_first_cry_only()`) keeps a warning to its first cry at full length; it is in both `values()` and so in the checksum.
  - **The table.** Two rows: `tune` (`tune/phrase`, `Below`, `ropes_sway`) and `rope_strained` (`bridge/strain`, `Bridge`, `ropes_shake`).
  - **The sounds.** `WatchSoundLibrary` finds each row's clips by `<folder>/<what>` and reads each folder's own `loudness.json`. `CryAudio` picks its clip by the event's sound, so the returner hums through the below slot and is mixed as any cry. `SfxAudio` (new) plays each `SOUNDED` on one of 8 players set up as cry players: the row's bus, the dead's own place, the clip's gain plus `CryMix.distance_db()`, the panning narrowed near the point over it, no rear shadow, not stopped by `WARNING_ENDED`.
  - **The stand-ins.** `tools/make_watch_stand_ins.py` writes the tune's phrase, the rope, the bell and the wind with a `CREDITS.md` each; all four are imported uncompressed. The loudness tool measures the tune and the rope against the cries' target; the cries' table did not move.
  - **Debug.** Four show-me setups (`warning_grappler`, `warning_diver`, `warning_nest`, `warning_tune`); the three older cry setups keep single cries; the bot path `NightBot.warnings` and a per-tick check of each warning's sounds against a table written out in the test file.
- **Acceptance criteria.** 1 to 4 are held by the sim's tests, by the two audio nodes' tests and by the times measured on renders. 5 by the script's `--check`, the library's and the credits' tests and the tool's two runs. 6 by the bot's per-tick check on both defs. 7 by the setups' tests and CI's smoke runs. What each criterion says about how a warning *sounds* is M1 to M5, below, and is not verified.
- **Readings and departures, each open to being overruled:**
  - **T1's order was not kept** but for `test_dead.gd` (Debug Log). The tests exist and each rule was undone against them; they were not all seen red first.
  - **Trailing returns.** The project's rule is no `_:` arm over the kinds; the parser then wants a `return` after the `match`. Each gives a value no kind has, and a test fails on it for every kind.
  - **One line of D10 is not in the code:** "the one that started first is stopped and reused". It is reused without a `stop()`, because `play()` starts a `max_polyphony` 1 player over, and the `stop()` could not be told from its absence by any test.
  - **"The mix made after `play()`"** of the undo list has no red test (Debug Log).
  - **`WatchCryLibrary` gained one static function,** `read_gains()`: its own table reading, lifted out so that `WatchSoundLibrary` reads its tables with the same code. Its rules and its 208 checks are as they were. D8 says the cry library "is not widened"; I read that as its rules, not its file.
  - **The tool's `_run()`** (which clip plays when, what is printed, the exit code) is reached by no test: only by the real runs in the Debug Log, one of them a failing verify.
  - **The stand-in script** was written by a helper agent to D13 and read by me. Where it leaves D13: the wind has no faded edges (it is built to repeat exactly, and a fade would put a dip in the loop); the bell's start is faded over 2 ms only (its stroke is there); the rope's sharpest peaks are rounded off so that it reaches -18 dBFS RMS with peaks under -1 dBFS; the bell ends 0.14 dB under that RMS target by the helper's report, because its peak limit comes first (I did not measure it again); the bell has three partials above the nominal as well as D13's five. The header does not pin numpy's version: "the same bytes" was measured on this server only.
  - **`SfxAudio` and the bot's check have names the story did not give:** `SfxAudio.mix_now()`, `players()`, `clip_of()`; `DeadRules.ROPE_SOUND`; `SoundCues.CRY_CLIPS_PREFIX` and `is_level_cry()`; `SoundConstants.SOUND_ROOT` and `SOUND_TABLE_FILE`; the tool's pure parts `bus_level()`, `route_for()`, `measuring_order()`, `unlevelled()`, `sound_gain()`, `tables_for()`, `levelled()`; the setups' `WARNING_ALONG`, `WARNING_FIRST_TICK`, `WARNING_SECTION`, the round constants of each and `TUNE_AFTER_TICKS`; the tests' `FakeSounds`. The library's problem codes are `sound.no_clips`, `sound.unloadable`, `sound.no_loudness_table`, `sound.no_loudness`, `sound.stale_loudness` and `sound.placeholder_mixed`.
  - `Main.start_sound()` now takes the two libraries; `WatchSession.sounds` is never null.
- **A finding for Sonlm (DW-70, medium): after the tune, the tune's own echo in the cave is as loud as the rope that follows it** (1.0 dB louder over the rope's 1.7 s, 2.6 dB in the left channel; a whisper's echo is 8.5 dB under its rope). Measured, not heard. The stand-in holds its last low note almost to the clip's end, and the below bus has the long echo. Nothing was changed for it: M4 judges whether the rope still reads. DW-70 lists what could be done if it does not (let the stand-in's last note die away over its last second; ask the same of the real tune in story 5.9; start the returner's rope later or louder, which is a rule change; or accept it), each a decision for Sonlm.
- **A second finding (DW-71, medium): the engine sometimes crashes during the cry audio tests, and did before this story.** Two runs of the undo pass ended that way. Measured afterwards on unchanged code: 1 of 200 runs of `test_cry_audio.gd` on the tree before this story and 1 of 200 on the final tree, 5 engines at a time, with the same backtrace; 5 of 150 with five test files in a run. It is on a thread of the engine's own; the cause is not found. No CI run has failed this way so far; one that does is run again. Whether the game can crash this way in play is not known.
- **Tests:** three new files (`test_watch_sound_library.gd`, `test_sfx_audio.gd`, `fake_sounds.gd`) and twelve changed. The slot tables of `test_voices.gd` and the fed night's counts in `test_cry_audio.gd` were worked out again from the ticks for whole warnings and are written out in the tests; `WARNING_TICKS`, `CRY_OF_KIND` and the path list of `test_bot_nights.gd` gained the returner. Undo pass: undone 243, 242 caught, 1 line deleted (Debug Log).
- **Not proven by anything here:** that the rope reads as a rope and not as a second cry; that two shrieks read as one threat; that the sobs are heard to quicken or stay as loud; that the tune reads as another voice or as coming from below; anything on speakers. No render was listened to.
- **M1: NOT verified, needs Sonlm (sound).** `-- --show=warning_grappler`: does the rope read as a rope under strain and not as a second cry, and does it seem to come from where the whisper came from? Measured only: the rope starts 4.303 s and ends 5.999 s after the whisper's start, from the same place.
- **M2: NOT verified, needs Sonlm (sound).** `-- --show=warning_diver`: do the two shrieks read as one threat overhead? Measured only: 3.701 s apart, two different clips.
- **M3: NOT verified, needs Sonlm (sound).** `-- --show=warning_nest`: are the seven sobs heard to quicken, and do they stay as loud as they began? Measured only: their seven starts, each within 0.01 s of the rule; nothing about their levels.
- **M4: NOT verified, needs Sonlm (sound).** `-- --show=warning_tune`: does the tune read as a different voice from the whispers, and as coming from below? And, from the finding above: does the rope after the tune still read as a rope?
- **M5: NOT verified, needs Sonlm (sound, on headphones and on the laptop's speakers).** The server has neither.
- **Sonlm's listens, 2026-12-10 (on headphones only; the branch was at `846bbdb`, before this story's code review: if the review changes what plays, they are heard again).** Each check's first answer was typed; where it did not answer the question, the question was put again as options the agent wrote, and the option picked is quoted with what the option said.
  - **M1** (`warning_grappler`). Typed: "There is a scratching sound". When it comes, picked: "After the whisper, a thing" (about 4 s in, under 2 s long, like an object and not like a voice). Where it comes from, picked: "Nearer than the whisper" (the same direction, but closer, or inside the head). So the rope did not read as a second cry, and it did not seem to come from where the whisper came from: DW-72. Sonlm's word for the stand-in is "scratching"; whether that is a rope under strain was not asked.
  - **M2** (`warning_diver`). Typed: "What do you mean. It overlap or something". Put again, picked: "One creature, calling twice" (one threat above that cries out twice; the overlap sounds natural).
  - **M3** (`warning_nest`). Typed: "What". Put again (over one full round, do the sobs come closer together?), picked: "Barely" (only noticeable when listening for it; it would not catch the attention in play): DW-73. Whether they stay as loud as they began was not put again and is not answered.
  - **M4** (`warning_tune`). Typed: "Yes", to the check as the table in the agent's message gave it (is the tune a different voice from the whispers, and from below; does the rope after it still read as a rope?). The rope after the tune put alone, picked: "As clear as after the whisper". Written into DW-70, which stays open.
  - **M5.** The headphones half is the four above; nothing was heard on the laptop's speakers, and that half stays NOT verified.
  - The NOT verified lines for M1 to M4 above are from before these answers.
  - **For the code review:** DW-72 (the rope reads nearer than its whisper) goes to it as a decision to put to Sonlm, with the choices written there (Sonlm, 2026-12-10).
- The bell and the wind are played by nothing yet: their listens are stories 2.8's and 2.5's.
- **Code review, 2026-12-10 (gds-code-review; six reviewers, three roles on two models).** Both auditors found every criterion and decision met. Sonlm decided, each the recommended option: DW-72 waits for the real rope of story 5.9; the rope keeps no rear shadow (D10), now held by a test with the turned-away case; every patch applied. 13 patches and the test from the second decision: `level_of()`'s return after its match is no level; `start_problem()` names the kinds that have a rail; the stand-in script numbers its rows and pins numpy; five test checks now check what they say; five texts corrected. 4 deferred (DW-74 new; lines in DW-67 and DW-69); 14 dismissed, each with its reason under "Review Findings". **Nothing that plays is changed** (the same stand-in bytes, the same tables, the same traces), so the listens of 2026-12-10 stand and none is owed again. Still owed: M5's laptop-speaker half, and whether the nest's sobs stay as loud. Status stays review.
- Agent time: 2026-12-03 20:55 +0700 to 2026-12-08 22:53 +0700 (2 h 3 min), measured by the agent. That is the sum of the four spans it worked in (14 min and 1 min on 2026-12-03, 63 min on 2026-12-07, 45 min on 2026-12-08), from the session's own time stamps; the days between are not counted. It leaves out the commit's own CI run, which follows.

### File List

New:
- `game/watch/sound/watch_sound_library.gd`, `watch_sound_library.gd.uid`, `sfx_audio.gd`, `sfx_audio.gd.uid`
- `game/tools/make_watch_stand_ins.py`
- `game/audio/watch/tune/placeholder_phrase_1.wav`, `placeholder_phrase_1.wav.import`, `CREDITS.md`, `loudness.json`
- `game/audio/watch/bridge/placeholder_strain_1.wav`, `placeholder_strain_1.wav.import`, `CREDITS.md`, `loudness.json`
- `game/audio/watch/town/placeholder_bell_1.wav`, `placeholder_bell_1.wav.import`, `CREDITS.md`
- `game/audio/watch/ambience/placeholder_wind_1.wav`, `placeholder_wind_1.wav.import`, `CREDITS.md`
- `game/tests/watch/test_watch_sound_library.gd`, `test_watch_sound_library.gd.uid`, `test_sfx_audio.gd`, `test_sfx_audio.gd.uid`, `fake_sounds.gd`, `fake_sounds.gd.uid`

Changed:
- `game/watch/sim/dead_constants.gd`, `night_ticks.gd`, `night_types.gd`, `warning_start.gd`, `dead_state.gd`, `dead_rules.gd`, `night_event.gd`; `start_state.gd` and `night_sim.gd` (comments only)
- `game/watch/content/sound_cues.gd`
- `game/watch/sound/sound_constants.gd`, `watch_cry_library.gd`, `cry_audio.gd`
- `game/watch/night/night.gd`, `game/watch/core/watch_session.gd`, `game/watch/main.gd`
- `game/watch/debug/trace.gd`, `game/watch/debug/show/show_setups.gd`, `game/watch/debug/bot/night_bot.gd`
- `game/tools/measure_watch_loudness.gd`
- `game/tests/watch/test_dead.gd`, `test_voices.gd`, `test_night_sim.gd`, `test_sound_cues.gd`, `test_trace.gd`, `test_main_flow.gd`, `test_measure_watch_loudness.gd`, `test_cry_audio.gd`, `test_show_setups.gd`, `test_bot_nights.gd`, `test_project_setup.gd`, `test_watch_cry_library.gd` (one comment)
- `game/WATCH.md`
- `_bmad-output/project-context.md`, `_bmad-output/implementation-artifacts/deferred-work.md` (DW-62, DW-64, DW-67; DW-68 to DW-71 are new)
- `_bmad-output/implementation-artifacts/sprint-status.yaml`, this file

Changed at the code review (2026-12-10): `game/watch/sim/dead_rules.gd`; `night_event.gd` and `warning_start.gd` (comments); `game/tools/make_watch_stand_ins.py`; `game/tests/watch/test_dead.gd`, `test_cry_audio.gd`, `test_sfx_audio.gd`, `test_bot_nights.gd`; `game/WATCH.md`; `_bmad-output/project-context.md`; `deferred-work.md` (DW-62, DW-67, DW-69, DW-72; DW-74 is new); this file. Nothing under `game/audio/` or `game/watch/sound/`.

Not changed: `watch_bus_layout.tres`; `game/audio/watch/cries/` and its `loudness.json`; `cry_mix.gd` and `sound_setup.gd`; `tools/ci.sh`; the stereo tool; the cry gallery; everything of the ear test. The memory notes follow in a commit of their own.

## Change Log

- 2026-12-03: story created (gds-create-story), with trials of a placed player's defaults, the nest's ticks, the setups' numbers printed from `SpanGeometry` and `CryMix`, and a fresh `--write` of the cries' table compared byte for byte.
- 2026-12-08: implemented (gds-dev-story, begun 2026-12-03). The fourth kind and `warning_sounds()`; `SOUNDED`; `first_cry_only`; two rows; `WatchSoundLibrary` and `SfxAudio`; the four stand-ins and their script; the loudness tool measures the tune and the rope; four show-me setups; the bot path `warnings`. Undone 243: 242 caught, 1 line deleted. DW-68 to DW-71 opened (DW-70: the tune's echo is as loud as the rope after it; DW-71: an engine crash in the cry audio tests that is older than this story). Status review: M1 to M5 are owed.
- 2026-12-08: after the story's commit (`2d92ad3`), the record of the crash hunt gained what was left out: it was stopped early, 6 of 100 planned thirteen-file runs finished (1 crashed) and 50 two-file runs never ran. In DW-71 too. No code changed.
- 2026-12-10: Sonlm's listens on headphones recorded (Completion Notes), heard before the code review: the rope reads as a thing and not a voice, but nearer than its whisper (DW-72 opened); the two shrieks as one creature calling twice; the sobs' quickening "Barely" (DW-73 opened); the tune "Yes", and its rope as clear as after the whisper (into DW-70). No code changed. Status stays review: the code review and M5's laptop-speaker listen are owed, and whether the sobs stay as loud.
- 2026-12-10: Sonlm: DW-72 goes to this story's code review as a decision. No code changed.
- 2026-12-10: code review (gds-code-review; six reviewers, the three roles on Claude Opus 5.5 and on Claude Fable 5.2). Two decisions (DW-72 waits for the real rope; D10 stands, the rope has no rear shadow, now held by a test), 13 patches, 4 deferred (DW-74 opened; DW-67 and DW-69 gained a line each), 14 dismissed. Undone 14, caught 14 (11 by the checks this review wrote or changed; "Review Findings" has the other three). Nothing that plays changed. Status stays review: M5's laptop-speaker half and "do the sobs stay as loud" are owed.
