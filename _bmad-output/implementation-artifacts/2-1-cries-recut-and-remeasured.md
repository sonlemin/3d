---
baseline_commit: e4146e2e2c3785d8e935d9cb6cdc5b2009634d2c
---

<!-- Story 2.1 of epic 2 (The ear). Written by gds-create-story on 2026-11-28 from epics.md draft 0.9. -->
<!-- Validation is optional. Run validate-create-story for a quality check before dev-story. -->

# Story 2.1: The cries are re-cut at full quality and re-measured

Status: done

## Story

As Sonlm,
I want the game to have its own cry clips, buses and loudness table, measured through the game's own mix,
so that every cry the game plays is equally loud at equal distance, and loudness never gives away the level.

Delivers: GDD Audio and Music; Asset Requirements (cries); Technical Metrics (the 1 LU rule). NFR10, NFR21. IN-19. Architecture A1, A2: AD-5, AD-39, AD-51, AD-65. DW-11.

## Acceptance Criteria

Copied from `epics.md` ("Epic 2: story detail", story 2.1), numbered for the tasks. The Decisions below say how each one is read where the text leaves room.

1. **The clips in hand.** Given the 13 clips in hand (5 shrieks, 4 sobs, 4 whispers), when this story starts, then:
   - they are copied into `game/audio/watch/cries/<level>/` under the naming rule `<freesound id>_<author>_<n>.wav`, with that folder's `CREDITS.md`;
   - nothing under `game/audio/cries/` changes: a test compares every file there with a list of checksums written into the test now, so a later commit that changes one still fails it;
   - every cry clip is 4.3 s, 258 ticks give or take 1 (a test reads each clip's length), because the warnings' ticks in story 2.4 assume it.
2. **The library.** Given `WatchCryLibrary` (`watch/sound/watch_cry_library.gd`, the game's own copy, AD-65), when the game starts, then:
   - it finds every `.wav` under `audio/watch/cries/<level>/` and skips other files;
   - a level with no clip, a clip with no entry in `loudness.json`, or an entry with no clip is a setup problem listed on the start page; the game still starts.
3. **The bus layout.** Given the game's bus layout `watch/sound/watch_bus_layout.tres`, loaded at start by `SoundSetup` through `EngineGlobals`, when it is loaded, then:
   - it has `CrySlot1` to `CrySlot4`, `FallSlot1` to `FallSlot3` and `Hum`, each with a high shelf and a low-pass;
   - the level buses `Above`, `Inside` and `Below` carry the ear test's room effects (above mostly above 1000 Hz, inside mostly below 650 Hz, below mostly below 2500 Hz with the long cave echo) and send to `Cries`;
   - `Ambience`, `Ally`, `Bridge`, `Town`, `Hands` and `Screens` send to Master;
   - every slot bus sits to the right of the level buses (a test reads each send and fails if any bus sends to a bus on its right);
   - the four cry slots are identical, and so are the three falling-cry slots (a test compares their effects and values), so a measurement through one slot holds for all;
   - every effect value comes from a constant in `sound_constants.gd`, written by `EngineGlobals.apply()`, never from the `.tres` (a test changes the file's value and sees the constant win).
4. **The loudness tool.** Given `game/tools/measure_watch_loudness.gd`, when it is run with `-- --write`, then with `-- --verify`, then:
   - it measures each clip straight ahead at 0 m, before the rear shadow, through a slot and its level bus, and writes each clip's gain to `audio/watch/cries/loudness.json`;
   - `--verify` fails if any two clips measure more than 1 LU apart (a test feeds it a table with one gain 1.1 LU off and expects it to fail);
   - `tools/ci.sh` runs `--verify`.
5. **The offline tools.** Given the offline tools in `game/tools/` (the cutting tool, and from story 2.4 the stand-in script), when they are run, then they run through `uv` with numpy, as `game/WATCH.md` says, and need no system package.
6. **The re-cut (DW-11), the last criterion.** Given the original downloads of the 11 recordings (DW-11, Sonlm's), when they are in `source_audio/cries/`, then:
   - the 13 clips are cut again from them with the cutting tool, replace the copies above under the same names, still pass the length test, and are measured again (`--write`, then `--verify`);
   - `CREDITS.md` names each original;
   - this criterion is the last of the story. The story stays open until it is met; the others can be built and reviewed before it.
7. **Manual check for Sonlm** (`--show=cry_gallery`): every clip plays in turn from straight ahead at 0 m. They sound equally loud. Each sounds like its kind (whisper, shriek, sob). After the re-cut, the clips sound cleaner than before, not duller. (Listed as M1 and M2 below. An agent never reports either as heard.)

## Decisions for this story

These are readings taken while writing the story, where the documents leave room. Each is a starting point and can be overruled. The three marked **(asked)** were put to Sonlm as options; Sonlm chose the reading written here each time (see "Decisions taken with Sonlm").

- **D1. The cry gallery is a debug screen of its own, not a night.** `--show=cry_gallery` opens a dark page that plays every clip in turn. No `NightSim` is involved, because no rule plays a cry until story 2.2. `ShowSetups` gets a third screen kind, `GALLERY` (`&"gallery"`), beside `NIGHT` and `PLANNING`. A gallery row has no `NightDef` builder: `def_of()` returns null for it and `screen_of()` returns `GALLERY`. `Main.choose()` asks `show_screen` first: for `GALLERY` it opens `OPEN_GALLERY` with no def. Main then asks the debug tools for the node by call (`make_gallery()`), never by name (boundary 4). AD-56's "a setup is a small `NightDef`" does not hold for this one; say so in the Completion Notes as a variance. **(asked)**
- **D2. One way to play a cry outside a night, shared.** `SoundSetup` owns two functions that the loudness tool, the gallery and, from story 2.2, `CryAudio` all use: `configure_cry_player(player: AudioStreamPlayer3D)` and `route_slot(slot: StringName, level: NightTypes.Level)`. The first sets attenuation `ATTENUATION_DISABLED`, `attenuation_filter_db` 0, doppler off, `max_db` from a constant, `panning_strength` 1. The second sets a slot's send to the level's bus. So what is measured is what is played. AD-51 makes `CryAudio` the owner of a slot's send during a night; outside a night, the tool and the gallery route through the same function.
- **D3. "Straight ahead at 0 m" means no distance loss, centred.** The player is an `AudioStreamPlayer3D` 1 m straight ahead of the listener at ear height. Engine attenuation is off, so the engine's distance changes nothing. "0 m" is `CryMix`'s distance (story 2.2), which adds 0 dB here. The trial measured that a centred 3D player plays 3.0 dB under a plain `AudioStreamPlayer`. That changes no comparison, but the tool must use the same player type and settings the game plays with (D2).
- **D4. One gain per clip.** `loudness.json` is `{ "about", "target_lufs", "gains_db": { "<res path>": gain }, "measured_lufs": { "<res path>": lufs } }`. Each clip plays only through its own level (one kind per level, GDD Mechanics 1), so the ear test's clip × level table does not carry over. Keys are `res://audio/watch/cries/<level>/<file>.wav`. `--write` sets the target to the mean of all measurements and each gain to target − measured, rounded to 0.1 dB, the ear test's method.
- **D5. "More than 1 LU apart" is the spread.** `--verify` passes when the loudest and the quietest clip, each played at its gain, are at most 1.0 LU apart (max − min ≤ 1.0). That is stricter than the ear test's tool, which allowed each clip within 1 LU of the target, a spread of up to 2 LU. The pure check is a static function that the test feeds numbers. A spread of exactly 1.0 passes; 1.1 fails.
- **D6. Every value of every effect is a constant.** `sound_constants.gd` holds every property each effect has: a filter's `cutoff_hz`, `resonance`, `gain` and `db`; a reverb's `room_size`, `damping`, `spread`, `hipass`, `dry`, `wet`, `predelay_msec` and `predelay_feedback`. It also holds each bus's volume, its send, and mute, solo and bypass off. Where the ear test set a value (`trial_plan.gd`, `BUS_FX`, `REAR_SHADOW_CUTOFF_HZ`), it is copied. Where the ear test left Godot's default, the default is written out as a constant, so the room sound is the ear test's exactly. Values the game changes later (a slot's shelf gain and low-pass cutoff, from story 2.2) rest at neutral: shelf gain 1.0 (0 dB) at 2000 Hz, low-pass at 20500 Hz.
- **D7. The bus order**, left to right: `Master`, `Cries`, `Ambience`, `Ally`, `Bridge`, `Town`, `Hands`, `Screens`, `Above`, `Inside`, `Below`, `CrySlot1` to `CrySlot4`, `FallSlot1` to `FallSlot3`, `Hum`. Every volume is 0 dB, and Master has no effect yet (AD-18's stereo effect is story 2.2's, A16). The level buses send to `Cries`; every slot and `Hum` rest sending to `Cries`. `route_slot()` switches a cry slot to its level when a cry takes it. Where `Hum` really goes is epic 5's (the name).
- **D8. When `EngineGlobals.apply()` runs.** It returns its setup problems (`PackedStringArray`, nothing pushed). `Main` calls it once in `_ready()`, adding its problems to the start page's list, and again at the top of each `_show_*()`, ignoring what it returns there because it was reported at start. That covers AD-51's "at start, at each night build, on each return to a menu". `apply()` always replaces the whole layout (`AudioServer.set_bus_layout(load(...))`, preloaded once) and then writes every constant. It never resizes or renames buses (see the trial). `WatchSettings` and `apply_settings()` arrive in story 2.9; `apply()` takes no settings until then.
- **D9. The levels arrive in `NightTypes`.** `enum Level { BELOW, ABOVE, INSIDE }`, as the architecture lists them, and a pure `NightTypes.level_id(level) -> StringName` (`&"below"`, `&"above"`, `&"inside"`) for folders. Bus names live in `SoundConstants` (`LEVEL_BUSES`: `&"Below"`, `&"Above"`, `&"Inside"`). Ears hear the folders in the order above, inside, below; nothing depends on the enum's order.
- **D10. The library lives in the session.** `Main` makes one `WatchCryLibrary`, runs `discover()` in `_ready()` before any screen (AD-25), adds its problems to the start page's list, and hands it on as `WatchSession.cries`. The library pushes no warning itself: `Main` reports every setup problem once. That differs from the ear test, whose library pushes its own.
- **D11. The cutting tool now cuts the game's clips.** `game/tools/cut_cries.py` is not on the ear test's closed list, but as it stands it **deletes and rewrites `game/audio/cries/`**, and `source_audio/cries/README.md` says to run it. It is retargeted to `game/audio/watch/cries/`. It gets a PEP 723 header (`# /// script` with `dependencies = ["numpy"]`), so `uv run game/tools/cut_cries.py` brings numpy, which is not installed on this server. It reads every WAV the originals use (see "The original downloads"), refuses a folder holding two sources with the same Freesound ID, and reads its clip count per recording from `cuts.json`. That file pins 2 clips for `384213` and `172738` and 1 for each of the other nine, so the 13 names cannot change. Its `--replace-placeholders` option goes, since the game's folder never has stand-ins. `make_placeholder_cries.py` is the ear test's and is not touched.
- **D12. The checksum test.** It covers the 28 files under `game/audio/cries/` (13 `.wav`, 13 `.wav.import`, `CREDITS.md`, `loudness.json`). It writes their SHA-256 into the test as literals, computed from the committed files at `b967573`. It also fails if a file is added or removed. Text files (`.md`, `.json`, `.import`) are hashed with `\r` removed, so a Windows checkout with CRLF endings would pass too.
- **D13. NFR21 gets its own check.** A test fails if any `.wav` under `audio/watch/cries/` is not named in `audio/watch/cries/CREDITS.md`, or if any file there starts with `placeholder_`. (A `placeholder_*.wav` never sits beside real clips.) The library also lists a placeholder in a cry folder as a setup problem.
- **D14. Two listens: before and after the re-cut.** "Cleaner than before, not duller" needs a before. The pipeline (AC 1 to 5) is committed and pushed first, on the preview copies. Sonlm runs M1 on that commit, then the re-cut is committed and pushed, and Sonlm runs M2. If the downloads are already on the server when dev starts, the agent still makes two commits and pushes both, saying which commit is "before". **(asked)**
- **D15. How the downloads reach the server** is not in any document: Sonlm works on the laptop, and the cutting runs here. Reading: Sonlm uploads the 11 `.wav` files on GitHub's website (Add file > Upload files, branch `ear-test-prototype`) into `source_audio/cries/<level>/`. The level of each is in `source_audio/cries/sources.json`. The largest file is 7.5 MB, under the website's 25 MB limit, and about 40 MB in all. They are CC0 1.0, so a public repository may hold them. The agent then pulls, removes the 11 `.preview.ogg` files, and cuts. **(asked)**

## Tasks / Subtasks

Build order (AD-46). This story has no rule of play, event or tick step, so it adds no bot path (project-context.md, Testing Rules). Its steps are the tests first, then constants, the layout, the setup, the library, the tool, the gallery, CI, the docs, and the re-cut last.

- [x] **T0. Baseline and trial** (AC 3, 4)
  - [x] Run `tools/ci.sh` on the untouched tree, in the background (about 10 min). Record the counts in the Debug Log: tests, expected, `--start` values, show-me setups.
  - [x] Before relying on the measurement, repeat the trial in "Trial results" on the game's real layout once it exists (T3). Measure CrySlot1 → Above on one clip three times, and CrySlot1 against CrySlot4, and record the scatter. If one run differs from another by more than 0.3 LU, stop and report it: the 1 LU rule would then be within the measuring noise.
- [x] **T1. Failing tests first** (all ACs). The tests are listed under "Tests" below, with their spec values written out. Run them and see them fail or not load. Record that in the Debug Log.
- [x] **T2. Copy the clips** (AC 1)
  - [x] Copy the 13 `.wav` files (only the `.wav` files) from `game/audio/cries/<level>/` to `game/audio/watch/cries/<level>/`, same names. **Never copy a `.wav.import`:** each holds the ear test clip's `uid`, and a copy would duplicate it. Run `godot --headless --path game --import` and commit the `.import` files it writes.
  - [x] Write `game/audio/watch/cries/CREDITS.md`: one row per clip (file, Freesound title, author, link, CC0 1.0), the cutting recipe, and a line saying these were cut from Freesound's lossy previews until the re-cut (AC 6). No AI, no synthesis.
  - [x] Check that `game/audio/cries/` is byte for byte as at `b967573` (`git status` shows nothing there).
- [x] **T3. Constants, layout, setup** (AC 3)
  - [x] `NightTypes.Level` and `level_id()` (D9).
  - [x] `game/watch/sound/sound_constants.gd` (`class_name SoundConstants`): the bus order (D7), `LEVEL_BUSES`, slot and fall-slot names, every effect value (D6), `REAR_SHADOW_CUTOFF_HZ` 2000, `SLOT_LOW_PASS_NEUTRAL_HZ` 20500, `CRY_PLAYER_MAX_DB` 24, the cry folder and `loudness.json` paths, and `CRY_CLIP_S` 4.3. Each has a `##` comment citing its GD-n or AD-n, with unit suffixes.
  - [x] `game/watch/sound/watch_bus_layout.tres`, written by hand: every bus of D7 with its effects in order. Level buses: filter, then reverb. Slots and `Hum`: high shelf, then low-pass. No `uid` invented. Its values may be anything; the constants win.
  - [x] `game/watch/sound/sound_setup.gd` (`class_name SoundSetup`): `install(layout: AudioBusLayout) -> PackedStringArray` replaces the layout whole, then writes every constant. Problems: a bus missing, misnamed or out of order; a bus that sends right; an effect missing, of the wrong type or extra. Also `configure_cry_player()` and `route_slot()` (D2).
  - [x] `EngineGlobals.apply() -> PackedStringArray` calls `SoundSetup.install()` with the preloaded layout (D8). Update the class comment ("the bus values join in epic 2" is now true).
  - [x] `Main`: call `apply()` in `_ready()` and in each `_show_*()` (D8).
- [x] **T4. The library** (AC 2)
  - [x] `game/watch/sound/watch_cry_library.gd` (`class_name WatchCryLibrary`), adapted from `game/scripts/cry_library.gd` and naming nothing in `scripts/` or `scenes/` (AD-65). It keeps the swappable `Callable`s (folder listing, raw-file listing, clip loader) and a swappable table path, and `check_raw_files`. It is built around one gain per clip (D4). It drops `pick()` and `pick_any()`: the clip is the cry player's choice (story 2.2, R1), and mixing kinds is banned.
  - [x] Setup problems, each one line starting with a code: `sound.no_clips`, `sound.not_imported`, `sound.unloadable`, `sound.no_loudness_table`, `sound.no_loudness` (a clip with no entry), `sound.stale_loudness` (an entry with no clip, or a key outside the cry folder), `sound.placeholder` (D13). Another audio format in a cry folder is skipped silently, without even a warning: the AC says "skips other files".
  - [x] `WatchSession.cries` (D10). `Main` discovers it in `_ready()`.
- [x] **T5. The loudness tool** (AC 4)
  - [x] `game/tools/measure_watch_loudness.gd` (`extends SceneTree`), the game's own (AD-39). It preloads no ear-test script and no ear-test tool. The K-weighted LUFS code is copied from `tools/measure_loudness.gd`, and a test checks the copy gives the same number on a fixed buffer.
  - [x] At start: `EngineGlobals.apply()`, then fail on any problem; `WatchCryLibrary.discover()`; a `Camera3D` as listener at ear height facing −Z; one `AudioStreamPlayer3D` 1 m ahead, set up by `configure_cry_player()`, on `CrySlot1`, routed by `route_slot()` to each clip's level. Add an `AudioEffectCapture` to Master in code. For each clip: wait `SETTLE_S` (2.5 s, the cave's tail dies away), clear the capture, play, wait the clip's length plus `MEASURE_TAIL_S` (1.0 s), read the buffer, stop. Fail (exit 1) if the frames read are fewer than the clip's own.
  - [x] `--write` writes D4's table. `--verify` plays each clip at its gain (`volume_db` = gain) and fails on D5. Either fails on a missing or stale entry, or no clips. Without a switch it measures and prints only. It prints one line per clip and the spread. Exit 0 or 1.
  - [x] Pure, static, tested without playback: `gains_for(measured: Dictionary) -> Dictionary`, `spread_lu(values: PackedFloat64Array) -> float`, `verify_ok(values) -> bool` (tolerance `VERIFY_SPREAD_LU` 1.0).
  - [x] Run `--write`, then `--verify` three times. Record each spread and the run-to-run scatter in the Debug Log. Commit `loudness.json`.
- [x] **T6. The cutting tool** (AC 5; D11). Retarget `game/tools/cut_cries.py`, add the PEP 723 header and the WAV reader, and give it a `--self-test`. The self-test writes and reads back, in a temp folder, one short WAV of each format: 16-bit, 24-bit and 32-bit int; 32-bit float; and `WAVE_FORMAT_EXTENSIBLE` with int and with float sub-formats, mono and stereo. Run it with `uv run game/tools/cut_cries.py --self-test` and record the output. Add the clip counts to `source_audio/cries/cuts.json`. **Do not run the cutting itself before T10.**
- [x] **T7. The cry gallery** (AC 7; D1)
  - [x] `game/watch/debug/show/cry_gallery.gd` (`class_name CryGallery`, `extends Node`): a dark page built with `WatchTheme`, with no pixel sizes and no font overrides. It has a `Camera3D` listener and one cry player set up as in T5. It plays every clip of `session.cries` in turn: above, then inside, then below, each folder in file-name order, at its gain, with `GALLERY_GAP_S` (1.5 s) of quiet between clips. It then starts over, with no end. One line names what is playing, for example `above 2 of 5 · 384213_vidrik_1 · gain −1.4 dB`. It handles no input. Leaving is closing the window, as on planning.
  - [x] `ShowSetups`: a `GALLERY` screen and the `cry_gallery` row ("every cry clip in turn, straight ahead at its measured gain (M1, M2 of story 2.1)"). `DebugTools.make_gallery()`. `Main`: `OPEN_GALLERY`, chosen in `choose()`, opened by `_show_gallery()` with `apply()` and `enter_screen(MENU)`.
  - [x] Headless, the gallery runs 120 frames with no warning: CI smoke-runs every listed setup.
- [x] **T8. CI** (AC 4): in `tools/ci.sh`, a step after the tests: `loudness check (the game's cries)`, running `"$GODOT" --headless --path game -s res://tools/measure_watch_loudness.gd -- --verify`. It fails on a non-zero exit or any `BAD_LINES` line, and prints `ok (spread X.X LU)`. Expect about 13 × (2.5 + 5.3) s, about 100 s, on top of CI's 10 minutes.
- [x] **T9. Docs**
  - [x] `game/WATCH.md`: a "Sound: the cries" section. It covers where the clips live; the tools for an agent (`uv run game/tools/cut_cries.py`, the import, `-s res://tools/measure_watch_loudness.gd -- --write`, then `-- --verify`); and the show-me setup in the form Sonlm uses, *Debug > Customize Run Instances > Main Run Args*: `-- --show=cry_gallery`. Also update the CI list and the launch-switch table (`--show` now opens three kinds of screen).
  - [x] `source_audio/cries/README.md`: re-cutting now writes `game/audio/watch/cries/`; the ear test's clips are frozen; the commands go through `uv` and the game's tool. `game/EAR_TEST.md`, around line 162: one sentence saying `cut_cries.py` now cuts the game's clips, and the ear test's are frozen as cut on 2026-11-19.
  - [x] `_bmad-output/project-context.md`: Offline tools ("run through `uv`; numpy is not a system package here"); Sound (D2, D4, D8, the full-layout rule from the trial); the closed list unchanged; "Last Updated".
- [x] **T10. The re-cut** (AC 6; DW-11), only once the 11 originals are in `source_audio/cries/<level>/`. Commit and push the pipeline first (D14).
  - [x] Check each original against "The original downloads": format, rate, channels, length. Remove the 11 `.preview.ogg` files (`git rm`). Update `sources.json`: `file`, and `"source": "Freesound original download"`.
  - [x] `uv run game/tools/cut_cries.py`: the 13 names exactly as before, no more, no fewer. Then the import, the length test, `--write`, and `--verify` three times.
  - [x] `CREDITS.md`: each original named (file name, format, rate, bit depth, as downloaded); the "previews" line removed.
  - [x] `deferred-work.md`: DW-11 `status: done`, with the date and commit.
  - [x] The checksum test still passes: the ear test's clips did not move.
- [x] **T11. Undo each rule** (project-context.md, Testing Rules). In copies of `game/` in the scratchpad, take out or break one thing at a time and run the named test files there. The list of what to undo is under "Undo list". Fix every survivor. Write "undone N, caught N" in the Debug Log.
- [x] **T12. `tools/ci.sh`** on the final tree (background), then the end-of-story chores of `_bmad/custom/gds-dev-story.toml`. M1's page can be rendered on Xvfb. Its sound cannot be heard there: list M1 and M2 as NOT verified.

### Review Findings

Code review of 2026-11-29 (gds-code-review; Blind Hunter, Edge Case Hunter, Acceptance Auditor; the diff `e4146e2..7d4a1f3`, 33 text files, 4,450 lines. This file was the spec and was left out of the diff, with the 13 `.wav` and 11 `.ogg` files, the `.import` and `.uid` files and the memory notes). 51 findings came in; 31 were left after merging the same finding from two or three reviewers. The Acceptance Auditor found AC 1 to 6 met, and for AC 7 that nothing claims M1 or M2 was heard. The reviewers ran no engine, test or tool. Five claims were measured afterwards in scratch copies of `game/` (the project tree was not touched): what `JSON.parse_string()` logs, whether a deep copy keeps a shared effect shared, what a silent clip does to the table, the format the engine holds the clips in and its error, and the cave's echo. Each is written into its finding below. 2 decisions, 19 patches, 1 deferred, 9 dismissed. Sonlm took the recommended option for both decisions and chose "apply every patch"; all 21 were done the same day and each is marked below. `tools/ci.sh` on the tree with the fixes: all checks passed in 7 min 29 s; 2451 tests passed, 0 failed, 70 expected (2324 and 68 before the review); the loudness check at a spread of 0.11 LU; 2 `--start` values and 12 show-me setups, each smoke-run. The story stays in `review`: M1 and M2 are Sonlm's, and M2 is now heard on the commit of these fixes.

- [x] [Review][Decision] The game plays the re-cut clips through a lossy compression — All 13 `game/audio/watch/cries/*/*.wav.import` files have `compress/mode=2`, the engine's default, which is Quite OK Audio (QOA). Measured: each clip loads as `AudioStreamWAV.FORMAT_QOA` with 76,776 bytes of data for a 379,304-byte 16-bit file. Played through a bare Master bus beside an uncompressed import of the same file, the compression's error is 24.4 to 44.8 dB under the clip (the two whispers `193812` and `271633` are the worst, at 24.4 and 25.9 dB). Above 16 kHz it adds up to 19.7 dB of noise (`790475`: −87.0 dB uncompressed, −67.3 dB as played), where the whole difference between the preview cuts and the re-cuts is 4.7 dB at most. No document mentions import compression. The story's T10 comparison was made on the `.wav` files, not on what the engine plays. The ear test's clips have the same setting, and the loudness table was measured through it, so the 1 LU rule holds as measured. The choice is Sonlm's: the game's cry clips uncompressed (about 3.9 MB more in a build, a new measurement of the table), or QOA kept and written down. **Sonlm's choice, 2026-11-29: uncompressed, cries only.** Done: the 13 `.wav.import` files have `compress/mode=0` (their uids are unchanged), the project was imported again, and each clip now loads as `FORMAT_16_BITS` with 379,260 bytes of samples. `_test_real_clip_format` fails on a cry clip that is not 16-bit; proven in a scratch copy with one clip set back to QOA (2 checks red). The table was measured again: 1 of 13 measurements moved, by 0.1 LU (`below/271633_carmsie_1` −12.1 to −12.0, its gain −7.3 to −7.4); target −19.4 LUFS as before; `--verify` three times at a spread of 0.11 LU. Other sounds of the game are DW-64.
- [x] [Review][Decision] In the gallery, a clip after a "below" clip starts over the cave's echo — The gallery waits 1.5 s between clips. Measured through the game's buses: 1.5 s after a below clip ends, its echo is still 13.1 to 18.0 dB under the clip's own level (at 2.5 s, 17.7 to 26.8 dB; at 3.0 s, 21.0 to 30.8 dB). Above's and inside's echoes are more than 115 dB under by 1.5 s. So below's clips 2 to 4, and above's first clip when the round starts over, begin over the last clip's echo, on the page M1 and M2 are judged from. The page's header says "what is heard here is what the loudness tool measured". The choice is Sonlm's: a longer quiet after a below clip, or 1.5 s kept and the sentence corrected. [game/watch/debug/show/cry_gallery.gd:25] **Sonlm's choice, 2026-11-29: a longer quiet after below.** Done: `GALLERY_GAP_AFTER_BELOW_S` 4.0 s after a below clip, 1.5 s after the others (`CryGallery.gap_after()`). Measured through the game's buses: 4.0 s after a below clip ends its echo is 26.7 to 37.5 dB under the clip (13.1 to 18.1 dB at 1.5 s). The header no longer says what is heard is what the tool measured; it names the chain. Undone 7 ways in scratch copies (no gap set, the gap after the wrong level, 3.9 s, 4.1 s, 1.4 s, `tick()` on the short gap always, the quiet not started over): all caught.
- [x] [Review][Patch] `--write` saves a broken table when a clip records as silence: `k_weighted_lufs()` gives −INF for silence and only NaN is refused, so the target becomes −INF and `gains_playable()` lets the gains through. Measured: `JSON.stringify` writes such a table as `-1e99999` and `null`, and the tool exits 0 [game/tools/measure_watch_loudness.gd:87] Done: a run refuses a measurement that is not finite ("was not measured (it recorded as silence)"), and `gains_playable()` refuses a gain that is not finite. Run for real in a scratch copy with one clip replaced by silence: exit 1, nothing written.
- [x] [Review][Patch] A `loudness.json` that is not valid JSON (cut short, empty, merge markers) makes the library log an engine error itself, against "nothing is pushed here", and its problem line says "no loudness table at" for a file that exists. Measured: `JSON.parse_string("{")` and `JSON.parse_string("")` each log `ERROR: Parse JSON failed`. No test feeds it text that does not parse [game/watch/sound/watch_cry_library.gd:118] Done: the table is parsed by a `JSON` instance, which logs nothing; a file that does not parse is `sound.no_loudness_table: ... is not valid JSON (line n: ...)`, a missing file "no loudness table at", a file without `gains_db` "holds no table of gains". `_test_table_that_is_not_json` feeds four broken texts inside an expect window. Run for real in a scratch copy: the game starts on a table holding `{` with one warning, the problem line. One thing the engine still logs by itself: a number too large for a float (`1e999`) gives its own `Exponent too high` warning while parsing; the library then lists that clip as `sound.no_loudness`.
- [x] [Review][Patch] A clip that does not load is reported twice: as `sound.unloadable`, and again as `sound.stale_loudness` with the wrong fix ("run `--write`"), because its table entry has no loaded clip. Two tests step round it: one leaves the entry out of its table, the other asks for "2 or more" problems [game/watch/sound/watch_cry_library.gd:133] [game/tests/watch/test_watch_cry_library.gd:113] [game/tests/watch/test_measure_watch_loudness.gd:134] Done: an unloadable clip's entry is not stale; the test's table now holds the entry, and the tool's test asks for exactly 2 problems.
- [x] [Review][Patch] A gain above the player's 24 dB ceiling, or one that is not finite (`1e999`), is checked only by `--write`: the library accepts any number, and `--verify` never calls `gains_playable()`, so a hand-edited table can pass CI and play capped. The tool allows exactly 24.0 where the library's test asks for under 24 [game/watch/sound/watch_cry_library.gd:126] [game/tools/measure_watch_loudness.gd:95] [game/tests/watch/test_watch_cry_library.gd:278] Done: the library takes only a finite number as a gain; `--verify` fails before playing anything when a table gain is above 24 dB or not finite (run for real in a scratch copy with one gain set to 25: exit 1); the library's test asks for at most 24, as the tool does.
- [x] [Review][Patch] `--write` or `--verify` typed before `--` goes to the engine, which ignores it: the tool then only measures and exits 0, and nothing is written or checked. `LaunchOptions.misplaced()` guards the same slip for the game [game/tools/measure_watch_loudness.gd:58] Done: `misplaced()` looks through the engine's own arguments, and the run stops with exit 1. Run for real in a scratch copy with `--verify` and with `--write` before `--`: exit 1 each, the table untouched.
- [x] [Review][Patch] No test goes red if the tool stops using its frame-count check: `window_complete()` is tested as a pure function, and its one call is in `_measure()`, which only a real run reaches (the undo list names "the frame-count check") [game/tools/measure_watch_loudness.gd:160] Done: `measured_lufs()` is the one function that turns a recording into LUFS, and the frame-count check is inside it (NAN when short); tested on whole, short, empty and silent recordings. What is still reached only by a real run: the three lines of `_run()` that call `misplaced()`, `gains_playable()` for `--verify` and the not-finite check. Each was run for real once, as written in the items above.
- [x] [Review][Patch] When the gallery cannot play (no clips, or the slot is refused), `_play_next()` runs on every frame after the first 1.5 s, where the comment says the first clip "is tried again" after the quiet [game/watch/debug/show/cry_gallery.gd:105] Done: the quiet starts over at each try. Tested with the buses put in place after a refusal: nothing plays a frame later, the clip plays 1.5 s later.
- [x] [Review][Patch] The gallery shows `gain +0.0 dB` for a clip that has no entry in the table, as if 0.0 had been measured; the page never shows the setup problems, so nothing on it says the clip is unmeasured [game/watch/debug/show/cry_gallery.gd:126] Done: the line ends `no gain` for such a clip (`WatchCryLibrary.has_gain()`); a measured 0.0 still reads `gain +0.0 dB`.
- [x] [Review][Patch] The check "the wrong values were really in the layout handed over" cannot fail: it reads a fresh copy of the file after the install and sees that its `wet` is not 0.33, which is always so [game/tests/watch/test_sound_setup.gd:253] Done: three values are read from the layout before the install (reverb wet 0.33, a slot shelf at 777 Hz, a volume of −6 dB). Undone in scratch copies (the reverb values not set; the volume not set): both caught.
- [x] [Review][Patch] `test_main_flow.gd` renames a bus in the one preloaded `EngineGlobals.BUS_LAYOUT` and puts it back only twelve lines later, in the same function; `_after_all()` does not. The rule this story added says a test changes a deep copy, never the loaded `.tres`, and the Debug Log says "the tests change deep copies only" [game/tests/watch/test_main_flow.gd:245] Done: `_after_all()` puts the name back too, the test checks the bus is `Hum` before renaming it, and its comment and `project-context.md` name this test as the one exception to the deep-copy rule. Not proven by undoing: the second restore matters only when a script error stops the test between its two lines.
- [x] [Review][Patch] With `Cries` moved to the far right, the test counts the `sound.bus_send` lines and never looks at the `sound.bus_order` line the same install gives [game/tests/watch/test_sound_setup.gd:319] Done: the test asks for exactly one `sound.bus_order` line saying 'Ambience' is left of 'Cries', and 12 lines in all. Undone in a scratch copy (no order problem given): caught.
- [x] [Review][Patch] The gallery's margin check says "the longest real name" and uses `172738_alucardsbride_2` (22 characters); `319258_the-sound-side_1` is longer (23). The "every character it can show" check leaves out the hyphen that clip names keep, and most letters [game/tests/watch/test_cry_gallery.gd:157] [game/tests/watch/test_cry_gallery.gd:190] Done: the margin is checked on both `319258_the-sound-side_1` (above) and `172738_alucardsbride_2` (inside), and the character check asks for every character of the 13 real names, the levels, both gain forms, `no gain`, the two opening lines and a `sound.bad_slot` line, in both cases. The typeface has them all.
- [x] [Review][Patch] The real clips are tested for length only: nothing checks that each is mono, 44,100 Hz and not looping (a looping clip would never end in the gallery or in a night) [game/tests/watch/test_watch_cry_library.gd:241] Done: `_test_real_clip_format` (16-bit, mono, 44,100 Hz, not looping, 379,260 bytes). Proven in a scratch copy with one clip set to loop: 1 check red.
- [x] [Review][Patch] The cutting tool's WAV reader accepts a chunk whose size runs past the end of the file (a cut-short download is read as a shorter recording), an empty `data` chunk and a block size that does not fit the channel count; its 8-bit branch is reached by no self-test [game/tools/cut_cries.py:96] Done: each is refused with a line naming the file; the 8-bit branch is gone (no original is 8-bit, and such a file is now refused as unsupported). Four self-tests added.
- [x] [Review][Patch] The cutting tool's `cut_all()`: a source the reader refuses ends the run in a traceback, not a "nothing written" line; a recording of 4.3 s or less is written as a short clip; a `cuts.json` rule whose recording is missing is ignored, and `write_all()` then deletes that recording's clips with their `.import` files; a source not named `<id>__<user>__<title>` is written under a name no later run removes [game/tools/cut_cries.py:266] Done: each is a problem line and nothing is written (`source_problem()`, `rule_problem()`, `unmatched_rules()`, `length_problem()`). The self-test now runs `cut_all()` itself on a temp folder of its own (`cut_all(cuts, source_dir)`). A recording with no rule in `cuts.json` still falls back to one or two clips by its length, as before.
- [x] [Review][Patch] `write_all()` is the only code that deletes clips and `.import` files, and the self-test never runs it; the check "writes the game's clips, not the ear test's" compares the folder constant with its own ending [game/tools/cut_cries.py:309] Done: `write_all(clips, clips_dir)` is run by the self-test on a temp folder (a clip cut again keeps its `.import`, a clip no longer cut goes with its `.import`, other files stay); the folder check compares the path relative to `game/`. Self-test: 73 passed (34 before). Undone 22 ways in copies of the tool: 21 caught at once; 1 survived (the length check before cutting gave the same line as the one after it) and got its own check, a stretch of 5 ms. With the final tool the 11 originals still cut to the 13 committed clips byte for byte (cut in memory, nothing written).
- [x] [Review][Patch] The constants rule is partly met: the reverb constants share one `##` line per group of five, several constants cite no GD-n, IN-n or AD-n, and `SoundSetup` writes mute, solo, bypass, effect-enabled and the distance filter's 0 dB as literals where D6 puts them in `sound_constants.gd` [game/watch/sound/sound_constants.gd:72] [game/watch/sound/sound_setup.gd:40] Done: every number in `sound_constants.gd` has its own `##` line and cites IN-19, a GD-n, an AD-n or the story decision that set it; `BUS_MUTE`, `BUS_SOLO`, `BUS_BYPASS_EFFECTS`, `EFFECT_ENABLED` and `CRY_PLAYER_DISTANCE_FILTER_DB` are constants that `SoundSetup` writes. Undone 7 ways in scratch copies (each constant given the other value; mute not written; the filter not written): all caught. A reverb's room size, damping, wet, dry, spread, hipass and feedback are the engine's own 0-to-1 scales and carry no unit suffix; the file says so.
- [x] [Review][Patch] Documents the code contradicts: `game/WATCH.md` says a test holds a checksum of every file of `game/audio/cries/` and `default_bus_layout.tres` (the test covers the cry folder only) and that `uv` brings numpy "from the header of each script" (only `cut_cries.py` has one); `game/EAR_TEST.md` still tells the reader to add, remove or re-cut clips in `game/audio/cries/` and to write its table again, which the new checksum test fails; `project-context.md` ends "Last Updated: 2026-11-28" though the re-cut commit changed it on 2026-11-29; the loudness tool's comment says 2.5 s lets the cave's echo "die away" (measured: it is still 17.7 to 26.8 dB under the clip then) [game/WATCH.md:234] [game/WATCH.md:253] [game/EAR_TEST.md:171] [_bmad-output/project-context.md:213] [game/tools/measure_watch_loudness.gd:30] Done: `WATCH.md` (the checksum sentence; `uv`; the uncompressed clips; the gallery's 4 s and `NO GAIN`), `EAR_TEST.md` (the folder is frozen; its steps on adding clips and writing its table are history), `project-context.md` (the date; the uncompressed rule; reading JSON without logging; the one test that changes the loaded layout), the tool's comment (what was measured: three below clips measured alone read the same to 0.01 LU as in the full run), `source_audio/cries/README.md` and `CREDITS.md` (the import format).
- [x] [Review][Patch] This file: "Where the code differs from the story's text" does not say that `--write` is not stopped by a missing or stale entry (T5 wrote "Either fails on a missing or stale entry"; the code's way is the one that can make a first table); the File List leaves out the three memory notes changed in `7d4a1f3` [_bmad-output/implementation-artifacts/2-1-cries-recut-and-remeasured.md] Done: both are in the record below (Completion Notes, "Code review"; File List).
- [x] [Review][Defer] The gallery's first quiet is 1.5 s on the clock and CI's smoke run is 120 frames: on a machine busy enough that 120 frames take more than 1.5 s, the first clip sounds at the quit, the leak lines print and the commit fails at random [game/watch/debug/show/cry_gallery.gd:61] — deferred (DW-63, which already names this way round as fragile; story 2.2 settles it before its show-me setups)

Dismissed (9), each with its reason:

- "The shared-effect check runs on a deep copy, which may hide sharing in the file": measured, `duplicate(true)` of a layout whose two buses hold one effect keeps them as one, so the check sees it.
- "`BUS_LAYOUT` is a preload, so `sound.no_layout` is reached only by a test": a missing preloaded file is a build that does not load at all, which every smoke run sees; the branch stays as a guard for a layout handed in.
- "`level_of()` answers BELOW and `level_id()` answers inside for a value they do not know": `level_of()`'s comment states it, `stream_for()` gives null for the same path so nothing plays, and `level_id()`'s three cases are the whole enum.
- "A placeholder is reported but still offered as a clip": the problem is on the start page and the credits test fails on any `placeholder_` file, so one cannot be committed.
- "`_show_gallery()` says nothing when the debug tools give no node": `choose()` gives `OPEN_GALLERY` only when the loaded debug tools named the gallery.
- "Hashing the ear test's `.import` files is brittle": D12 chose it; a changed `.import` there is what the test is for.
- "The target is the mean of the clips, so a new clip moves every gain": D4 chose the ear test's method.
- "CI plays all 13 clips on every commit": AC 4 asks for it.
- "Two buses with one name are not noticed": a test pins the real file's 19 names in order.

## Dev Notes

### What this story is

The game's sound pipeline, before any cry is placed. It adds the clips, the bus layout with its slots, the one place that writes bus values, the library, the loudness table, and the tool that measures it through the game's own buses. It ends with the clips re-cut from Freesound's original WAVs. No cry plays in a night yet: story 2.2 adds `CryMix`, `CryAudio`, `voice_rules` and the warnings. Anything that places a sound or decides when one plays is out of scope.

### Trial results (scratch scripts, 2026-11-28, Godot 4.7.2 headless, Dummy audio driver, 44100 Hz)

- **Headless capture works.** An `AudioEffectCapture` on Master records the mix with `--headless`. One clip measured through the same chain three times read −36.54, −36.46 and −36.46 LUFS, a scatter of about 0.08 LU.
- **A wall-clock timer of 4.3 s captured 184,320 frames (4.18 s).** So the tool records past the clip's end (`MEASURE_TAIL_S`) and checks the frame count.
- **A centred 3D player is 3.0 dB under a 2D one** (−16.86 against −13.85 LUFS, `AudioStreamPlayer3D` straight ahead with attenuation off, `3d_panning_strength` 1). Matching is unaffected; the tool uses the game's player (D3).
- **Position does not change the level with attenuation off:** 0 m, 1 m and 6 m straight ahead measured the same.
- **The trap: a resized layout keeps the ear test's effects.** Run with `--path game`, Godot loads `default_bus_layout.tres` at start. Its buses are Shadow, Above, Inside and Below, with their filters and reverbs. Setting `AudioServer.bus_count` and renaming buses keeps each bus's effects. The trial first did that and read 5 to 15 dB "lost per bus". On clean buses (`bus_count = 1` first) the level through 1, 2 and 3 buses was −13.85 LUFS every time. So `SoundSetup` replaces the layout whole with `set_bus_layout()` and treats any effect it does not expect as a setup problem.

### Current state of the files this story changes (read 2026-11-28 at `b967573`)

- `watch/core/engine_globals.gd` (`EngineGlobals`, `RefCounted`, static): owns the tree pause and the mouse (`enter_screen`, `capture_mouse`, `mouse_captured`, `set_paused`, `mouse_mode_for`). Its comment says the bus values join in epic 2. Keep every existing function as it is; add `apply()`. `test_engine_globals.gd`'s four tests must pass unedited.
- `watch/main.gd`: in `_ready()`, it parses options, registers inputs, loads the debug tools by path, calls `choose()`, makes the `WatchSession`, `push_warning`s each problem once, and opens a screen deferred. `choose()` is static and tested (`test_main_flow.gd`): `--show` wins over `--start`, and a show's screen comes from `debug.call(&"show_screen", name)` (`OPEN_NIGHT` or `OPEN_PLANNING`), with its def from `show_def`. Keep all of it. Add the apply and library calls (D8, D10) and `OPEN_GALLERY` (D1). A gallery show has no def, so `choose()` must not require `found is NightDef` for it.
- `watch/core/watch_session.gd`: `options` and `setup_problems` only. Add `cries: WatchCryLibrary`. Its constructor is called in `test_main_flow.gd` and elsewhere: give the new field a default (null, or a library made empty) so existing calls still work.
- `watch/debug/show/show_setups.gd`: `_table()` rows are `[description, builder, screen]`; `names()`, `def_of()`, `screen_of()`, `list_line()`. `test_show_setups.gd` checks every row; its "a setup names its screen" test must now accept `GALLERY`.
- `watch/debug/debug_tools.gd`: `show_names`, `show_def`, `show_screen`, `print_show_list`, `make_trace`, `make_aim_aid`. Add `make_gallery()`.
- `watch/sim/night_types.gd`: `Side`, `Part`, `HandInput`, `Reason`, `HandAction`, `Option`, `Holds`. Its top comment says `Level`, `DeadKind` and `Cue` arrive with the stories that need them. Add `Level` (D9). The event-coverage test counts only `NightEvent.Kind` and `Reason`, so `Level` adds nothing to it.
- `game/tools/cut_cries.py`: see D11. Today `CLIPS_DIR` is `game/audio/cries`. It deletes every `<digits>_*.wav` there and its `.import`, and it reads only WAVs that Python's `wave` module opens. That module rejects IEEE float WAVs and cannot tell int from float in a 32-bit file. Keep the cutting recipe itself as it is (80 Hz high-pass, the densest 4.3 s, mono, DC removed, −18 dBFS RMS of the voiced frames, peaks under −1 dBFS, 10 ms fade in, 60 ms fade out, 16-bit 44.1 kHz) unless the re-cut shows a reason. The ear test's clips came from it, and "cleaner, not duller" compares like with like.
- `game/tools/decode_audio.gd`: decodes `.ogg` and `.mp3` through Godot for `cut_cries.py`. The originals are WAV, so after T10 it is not needed for the cries. Leave it.
- `tools/ci.sh`: import, purity, print, tests, smoke runs (the game, the ear test, each `--start`, each show listed by `--show=list`, a traced night), `--export`. Add T8's step after the tests. The gallery's smoke run comes free from the show list.
- `game/tests/watch/test_project_setup.gd`: keeps the ear test whole. It checks `audio/buses/default_bus_layout` is still `res://default_bus_layout.tres` and that the ear test's two presets keep `include_filter="audio/cries/loudness.json"`. Put D12's checksum test here, beside those.
- **Not touched:** everything in `game/scripts/`, `game/scenes/`, `game/audio/cries/`, `default_bus_layout.tres`, `game/tools/measure_loudness.gd`, `make_placeholder_cries.py`, `export_presets.cfg`. The game's playtest presets and their `loudness.json` filter line are story 2.11's.

### The library (`watch/sound/watch_cry_library.gd`)

- Discovery as in the ear test's: `ResourceLoader.list_directory()` per level folder; `.wav` files only (any case), sorted; each loaded once. Outside exported builds (`check_raw_files = not OS.has_feature("template")`), raw files are compared with imported ones to find a `.wav` not imported yet.
- One gain per clip: `gain_db(path) -> float` (0.0 for an unknown path; a missing entry was already a setup problem). Also `clips_for(level: NightTypes.Level) -> PackedStringArray`, `stream_for(path) -> AudioStream`, `level_of(path) -> NightTypes.Level`, `problems: PackedStringArray`.
- The table is read with `FileAccess` and checked with `is` before use (`Variant`). A value that is not a number is a `sound.no_loudness` problem for that clip.
- An exported build will need `audio/watch/cries/loudness.json` in its preset's `include_filter`. That is story 2.11's, so add nothing to `export_presets.cfg` now.

### The bus layout and `SoundSetup`

- A bus can only send to a bus on its left, or Godot quietly sends it to Master. The order in D7 makes every send leftward. The test reads `AudioServer.get_bus_send()` for each bus after `apply()`, and fails if the target's index is not lower.
- "Identical slots": for `CrySlot1` to `CrySlot4`, the same effect classes in the same order, every property equal, the same volume and send. The same for `FallSlot1` to `FallSlot3`. `Hum` has the same two effects but is its own bus.
- "The constant wins": load `watch_bus_layout.tres`, change a value in memory (for example `Below`'s reverb `wet` to 0.1), install that layout with `SoundSetup.install()`, then read `AudioServer.get_bus_effect()` and see 0.7. Do it for at least one level effect, one slot effect and a bus volume. Nothing is written to disk.
- **The test process is shared.** `tests/ear_test/test_ear_test.gd` runs first, because paths sort `ear_test/` before `watch/`. It checks the ear test's buses 42 times. Every watch test that installs the game's layout puts the default back (`AudioServer.set_bus_layout(load("res://default_bus_layout.tres"))`) in its own `_after_all()`, so order never matters.
- Setup problems are lines with a code: `sound.bus_missing`, `sound.bus_order`, `sound.bus_send`, `sound.effect_missing`, `sound.effect_wrong`, `sound.effect_extra`. `install()` writes what it can and lists the rest.

### The loudness tool (`game/tools/measure_watch_loudness.gd`)

- Runs as `godot --headless --path game -s res://tools/measure_watch_loudness.gd -- --write` (or `--verify`). Allowed to `print` (it is a tool). Real time: about 13 × (2.5 + 4.3 + 1.0) s, roughly 100 s, per run.
- What "before the rear shadow" means here: the slot's shelf at its resting gain, 1.0 (0 dB), exactly as `apply()` leaves it. The wound's low-pass rests at 20500 Hz.
- The gain goes on the player's `volume_db`, which `max_db` (24 dB) caps. The ear test's gains through a clip's own level ran from −12.3 to +6.4 dB. If a measured gain is ever above 24 dB, that is a tool failure, not a silent cap.
- Keep `--verify`'s judgement in the pure functions (D5), so the test that feeds it a table 1.1 LU off is the same code CI runs.

### The original downloads (DW-11; checked on each Freesound page on 2026-11-28)

All 11 are **Wave (.wav), CC0 1.0** on their pages:

| ID | Level | Rate | Bits | Channels | Length | Size | Clips |
|---|---|---|---|---|---|---|---|
| 384213 Vidrik | above | 44.1 kHz | 24 | stereo | 28.46 s | 7.2 MB | 2 |
| 319258 The_Sound_Side | above | 48 kHz | 24 | mono | 16.47 s | 2.3 MB | 1 |
| 520285 hisoul | above | **192 kHz** | 24 | mono | 4.84 s | 2.7 MB | 1 |
| 320740 AderuMoro | above | 48 kHz | 16 | mono | 8.17 s | 0.8 MB | 1 |
| 172738 AlucardsBride | inside | 44.1 kHz | 16 | stereo | 26.54 s | 4.5 MB | 2 |
| 849642 iamthecomet | inside | 44.1 kHz | 16 | stereo | 44.39 s | 7.5 MB | 1 |
| 218184 mvVoiceActing | inside | 44.1 kHz | 16 | stereo | 34.78 s | 5.9 MB | 1 |
| 832739 EvaMusik | below | 44.1 kHz | 16 | stereo | 6.00 s | 1.0 MB | 1 |
| 790475 GreasyPlastic | below | 48 kHz | 24 | mono | 28.29 s | 3.9 MB | 1 (0 to 14 s, `cuts.json`) |
| 271633 carmsie | below | 44.1 kHz | 16 | mono | 12.41 s | 1.0 MB | 1 |
| 193812 geoneo0 | below | 44.1 kHz | **32** | stereo | 10.15 s | 3.4 MB | 1 |

- **193812's "32 bit" does not say int or float.** Read the WAV header's format tag (1 PCM, 3 IEEE float, 0xFFFE extensible with a sub-format GUID) and branch on it, never on the bit depth alone. The tool's numpy reader parses RIFF chunks itself, skipping `LIST`, `bext`, `JUNK` and any other chunk before `data`.
- 520285 at 192 kHz is resampled by the tool's FFT resampler to 44.1 kHz. Its length after the 80 Hz cut is still over 4.3 s (4.84 s).
- Freesound names a download `<id>__<user>__<title>.wav`. The tool takes the ID and user from it as it does from the previews' names, so `the_sound_side` still becomes `the-sound-side` and every output name stays the same.
- The previews were full length, so the clip counts should not change. `cuts.json` pins them anyway (D11).

**Uploaded 2026-11-28** (commits `acf5e13`, `fc640c0`, `e4146e2`). Each header was read on the server, and all 11 match the table:
- **193812 is IEEE float** (format tag 3), not int.
- **Chunks come after `data` too.** 384213 has `iXML`. 319258 and 520285 have `regn`, `umid` and `DGDA`. 193812 has `smpl`, `acid` and `LIST`. The reader walks every chunk by size, padded to even, and must not assume `data` is last.
- **Two groups were uploaded into each other's folders.** The sobs went into `below/` and the whispers into `inside/`. They were moved back with `git mv` before any cutting, so `sources.json` is right as it stands.
- **The file names are longer than the previews' names**, which is why the tool takes only the ID and user from a name:
  - `790475__greasyplastic__female-whisper-you-better-run-run-for-your-life-do-not-stop.wav`
  - `849642__iamthecomet__sobbing-_042742586.wav`
  - `520285__hisoul__zisa-cry-scream-sad-weep-hysteric_7.wav`
  - `193812__geoneo0__four_voices_whispering_6.wav`
- **Each `.preview.ogg` still sits beside its `.wav`**, so the folder holds two sources with the same ID. D11's same-ID refusal fires until T10 removes the previews. Remove them first.

### The cry gallery (`--show=cry_gallery`)

- The gallery is debug code, in `watch/debug/show/`; nothing outside `watch/debug/` names it.
- It uses `session.cries` (the library `Main` discovered) and `SoundSetup` as in D2. It writes no bus value of its own except a slot's send, through `route_slot()`.
- It opens as a menu screen (the mouse visible). On Xvfb its page can be rendered and judged; its sound cannot.

### Tests (new files are one per system: `game/tests/watch/test_<system>.gd`)

Spec values are written out literally, with the GDD's value in a comment. They are never read from the constants under test.

- **`test_watch_cry_library.gd`** (extends `TestCase`), with fakes swapped in for the folder listing, raw files, loader and table:
  - finds `.wav` only;
  - skips other files with no problem;
  - each problem of T4, alone, with its code;
  - a placeholder;
  - a key outside the cry folder is stale;
  - a non-number gain.
  - On the real folder: 5, 4 and 4 clips (above, inside, below); no problem; every name matches `^\d+_[a-z0-9-]+_\d+\.wav$`; every clip's `get_length()` × 60 rounds to 257 to 259 ticks (4.3 s, GDD warnings); every clip has a gain.
  - Problems are collected and none is pushed: a discovery with problems logs nothing.
- **`test_sound_setup.gd`** (extends `TestCase`; `_after_all()` puts the default layout back):
  - the bus names in D7's order;
  - every send leftward;
  - each level bus sends to `Cries`, each slot to `Cries` at rest;
  - the six other buses send to Master;
  - the level effects' classes and values written out: above high-pass 1000 Hz, inside low-pass 650 Hz, below low-pass 2500 Hz; the reverbs 0.25/0.5/0.06/1.0/10, 0.08/0.95/0.45/1.0/3 and 1.0/0.15/0.7/0.6/120 (room, damping, wet, dry, predelay ms; from the ear test, GDD Mechanics 1);
  - the slots identical, fall slots identical;
  - shelf at 2000 Hz with gain 1.0, low-pass at 20500 Hz;
  - the constant wins over the file;
  - a layout missing `CrySlot3`, one with a slot moved left of `Above`, and one with an extra effect each give their problem (wrap engine messages in `_expect_begin()`/`_expect_end()` if any);
  - `configure_cry_player()` sets what D2 says;
  - `route_slot()` sets the send, and refuses a fall slot or an unknown name with a problem, not a crash.
- **`test_measure_watch_loudness.gd`** (extends `TestCase`; preloads the tool's script for its static functions):
  - `gains_for({a: −20, b: −22, c: −18})` gives the target −20 and gains 0, +2, −2;
  - `verify_ok` passes at spreads of 0.9 and 1.0 and fails at 1.1 (the table one gain 1.1 LU off, AC 4);
  - a missing entry fails;
  - the copied K-weighting gives the ear test tool's value on a fixed 1 s, 1 kHz, −20 dBFS sine (both scripts preloaded in the test, which may name tools).
- **`test_engine_globals.gd`**: `apply()` installs the game's layout (its bus count and names) and returns no problem on the real file. The default layout goes back in `_after_all()`.
- **`test_project_setup.gd`**: `_test_ear_test_cries_unchanged` (D12), and `_test_game_cry_credits` (D13).
- **`test_main_flow.gd`**: `--show=cry_gallery` chooses `OPEN_GALLERY` with no def; without the debug tools it is a problem and the title opens.
- **`test_show_setups.gd`**: the `cry_gallery` row; `def_of()` null and `screen_of()` `GALLERY`; listed by `--show=list`.
- **`test_watch_session.gd`** only if the session gains logic. A field needs no file.
- **Not testable headless:** that the clips sound equal, alike in kind, cleaner. Those are M1 and M2.

### Undo list (T11; at least one test must go red for each)

- **The library:** each of its seven problems, and the `.wav` filter. Also the case-insensitive `.wav`, the raw-file check, the stale-entry check, and the non-number check.
- **`SoundSetup`:**
  - each bus in the order;
  - the leftward-send check;
  - each level effect's type and each of its values, at least one per effect;
  - the shelf's cutoff and gain, the low-pass's neutral cutoff;
  - the slots' identity (change one value in `CrySlot3` only);
  - "the constant wins" (skip writing one value);
  - the extra-effect problem;
  - `route_slot()`;
  - each property `configure_cry_player()` sets.
- **The tool:** `VERIFY_SPREAD_LU`, `≤` turned into `<`, the gains' sign, the mean, the frame-count check.
- **`Main`:** the gallery's choice, `apply()` in `_ready()` (its problems reach the title), the library's problems reach the title.
- **The checksum list** (change one byte in a copy of an ear-test file) and the credits check.

### Manual checks for Sonlm (each with its show-me setup)

- **M1, before the re-cut** (on the pipeline commit, D14): run with Main Run Args `-- --show=cry_gallery`. Every clip plays in turn from straight ahead. Do they sound equally loud? Does each sound like its kind: shrieks above, sobs inside, whispers below?
- **M2, after the re-cut** (the re-cut commit): the same setup. Still equally loud? Each like its kind? Cleaner than in M1, not duller?
- The agent may render the gallery's page on Xvfb and judge the text. The sound of M1 and M2 is NOT verified until Sonlm says so. Record Sonlm's words as given.
- **Both on one commit, since 2026-11-29** (Sonlm asked for M1 to be put beside M2; their clone holds the newest commit only): Main Run Args `-- --show=cry_compare`. Every clip plays twice from straight ahead, first as it was before the re-cut (`BEFORE` on the line), then as it is now (`AFTER`). Is each AFTER cleaner than its BEFORE, and not duller? `-- --show=cry_gallery` on the same commit still answers "equally loud" and "like its kind" for the clips the game plays. M1 on `39d5ff8` stays valid and is no longer needed.

### Project Structure Notes

- New folder `game/watch/sound/`, created with its first file. The architecture places there `watch_bus_layout.tres`, `sound_setup`, `sound_constants`, `watch_cry_library` (and from story 2.2 `cry_mix`, `cry_audio`).
- New folder `game/audio/watch/cries/<level>/`, with `CREDITS.md` and `loudness.json` in `game/audio/watch/cries/`.
- `watch/core/` stays the closed list of seven: `apply()` goes into the existing `engine_globals.gd`.
- `class_name`s: `SoundConstants`, `SoundSetup`, `WatchCryLibrary`, `CryGallery`. None is an engine class or a bare word (AD-41). Run the import after adding them.
- No variance from the architecture except D1 (a show-me setup that is not a `NightDef`) and D11 (the shared cutting tool now writes only the game's clips, which the Directory Structure already implies).

### Project Context Rules (the ones this story touches)

- Fully typed GDScript; `:=` only for `const X := preload(...)`. A value from JSON is `Variant`: check it with `is`.
- No autoload. `WatchSession` carries the library, and `LaunchOptions` is unchanged.
- Setup problems: collected at start, reported once by `Main` with `push_warning`, shown on the title. No `assert`, no crash.
- No `print` in runtime code outside `watch/debug/`. Tools and tests may print; the gallery is debug, but it shows text on screen and need not print.
- Never balance loudness with bus volume (project-context.md, Sound). After changing a clip, a slot or level effect, or a sound setting, run `--write` then `--verify`.
- WAVs import mono by project default (`importer_defaults`, `force/mono`). Do not override that per file.
- After adding an asset: `godot --headless --path game --import`, and commit the `.import` and `.uid` files it writes. Never invent a `uid://`.
- The ear test is closed: `scripts/`, `scenes/`, `audio/cries/`, `default_bus_layout.tres`, `tools/measure_loudness.gd`. Its 120 checks (23 expected) must still pass.
- Run CI and any commit touching `game/` in the background, one at a time (10 min). To run only some test files, use a scratch copy of the runner. Never two godot runs on the real tree at once.
- Commit and push the branch after each commit (`ear-test-prototype`, never `main`, never `--no-verify`). The repo is public. CC0 recordings are fine to publish.

### Previous story intelligence (epic 1; story 1.7 last; retrospective 2026-11-27)

- **Records say only what was checked.** Six commits in epic 1 existed only to correct a record. Sound is the extreme case: write what was measured (LUFS, spreads, frame counts), never "sounds equal" (retro A3).
- **The undo pass catches tests that cannot fail.** Every story in epic 1 had some, and story 1.7 still had four tightened at review. Do T11 before review, not after.
- **Screens use `WatchTheme`:** `build()` on the root, `make_label()` per label, sizes from `canvas_px()` of a `DESIGN.md` token, and hand-placed text on an even baseline (`sharp_px()`, `text_rise()`). The gallery's line follows this. A layout test opens the screen in a `SubViewport` of the canvas size.
- **Show-me setups are Sonlm's way in** (kept at the retro). Write them into `WATCH.md` as Main Run Args, never as shell commands.
- Godot quirk found in 1.7: hand a `FontVariation` plain dictionaries, not typed ones.

### Git intelligence

The last five commits (`b967573` back to `7571814`) are planning documents: epic 2's stories, the UX update, the epic 1 retrospective. The last code change is story 1.7's (`d33a8c1` and its review fixes). There are no new libraries or patterns since. Code patterns to follow are in `watch/main.gd`, `debug/show/show_setups.gd` and `screens/watch_theme.gd`. The ear test's `scripts/cry_library.gd` and `tools/measure_loudness.gd` are read, and copied where this story says, never named.

### Latest technical notes (Godot 4.7.2, pinned; no upgrade in this story)

- `AudioServer.set_bus_layout(layout)` replaces every bus; `AudioServer.generate_bus_layout()` returns the current one (useful in tests).
- `AudioEffectFilter` subclasses (`HighShelfFilter`, `LowPassFilter`, `HighPassFilter`) have `cutoff_hz`, `resonance`, `gain` and `db` (slope enum).
- `AudioEffectReverb` has `room_size`, `damping`, `spread`, `hipass`, `dry`, `wet`, `predelay_msec` and `predelay_feedback`.
- `AudioEffectCapture` works headless with the Dummy driver (trial).
- `AudioStreamWAV.get_length()` gives the imported clip's length. Import trimming is off by default; keep it off.
- `ResourceLoader.list_directory()` lists only imported resources.
- Python: no numpy system package on this server (checked). `uv` 0.13.9 is installed and runs a PEP 723 script's dependencies. Python 3.12's `wave` module does not read IEEE float WAVs; hence the tool's own reader.

### Decisions taken with Sonlm

Asked at the end of `gds-create-story`, 2026-11-28. Sonlm chose the recommended option each time:

- **D15, the downloads:** Sonlm uploads the 11 original `.wav` files on GitHub's website into `source_audio/cries/<level>/` on `ear-test-prototype`. The agent pulls, removes the previews and cuts (T10). Declined: build first and wait; another way.
- **D14, before and after:** two pushes. The pipeline on the preview copies is pushed first, for M1; then the re-cut, for M2. Declined: the gallery playing each re-cut clip beside the ear test's old cut.
- **D14, reversed in part by Sonlm on 2026-11-29** (after the code review; "Can't you put M1 into M2 as well so i can see"): the option declined above is now built, as a second setup (`--show=cry_compare`), because M1's commit is not what a fresh clone holds. The two pushes stand. The page reads the ear test's clips, which AD-39 forbids the game: an exception for debug code, written into `project-context.md`, to be removed with the page once the listens are answered (DW-65).
- **D1, the gallery:** its own debug page, a third kind of show-me screen. Declined: the clips played over a night on the landing.

### References

- `_bmad-output/planning-artifacts/gdds/gdd-3d_game-2026-11-19/epics.md`: Epic 2 (goal, in/out, needs); "what the stories must cover" (A1, A2; the elicitation and party-mode notes on 2.1); "Epic 2: story detail" (R1 to R12, story 2.1).
- `_bmad-output/planning-artifacts/gdds/gdd-3d_game-2026-11-19/gdd.md`: Game Mechanics 1 (equal at equal distance, room sound); Asset Requirements (cries); Technical Metrics (1 LU); Background (no AI, commercial use).
- `_bmad-output/game-architecture.md`: Audio Architecture; AD-5, AD-6, AD-17, AD-18; Error Handling (AD-28); Global engine state (AD-51); Directory Structure; System Location Mapping (Bus setup, Cry clips and loudness); Game Assets; Architectural Boundaries 3 and 4; Keeping the ear test whole (AD-43); AD-56, AD-65.
- `_bmad-output/project-context.md`: Sound; Code Organization (assets, the closed ear test); Testing Rules (the undo pass, show-me setups); Platform (import, mono WAVs).
- `_bmad-output/implementation-artifacts/epic-1-retro-2026-11-27.md` (A3); `deferred-work.md` DW-11.
- Ear test sources read for the copies: `game/scripts/cry_library.gd`, `game/scripts/trial_plan.gd` (`BUS_FX`, rear shadow), `game/scripts/ear_test.gd` (`apply_bus_fx`), `game/default_bus_layout.tres`, `game/tools/measure_loudness.gd`, `game/tools/cut_cries.py`, `source_audio/cries/` (README, `cuts.json`, `sources.json`), `game/audio/cries/CREDITS.md`.

## Dev Agent Record

### Agent Model Used

Claude Fable 5.2 (claude-fable-5-2), gds-dev-story, 2026-11-28.

### Debug Log References

All numbers below were measured on the dev server (Godot 4.7.2 headless, Dummy audio driver, 44100 Hz mix). Nothing here was heard.

**T0, baseline.** `tools/ci.sh` on the untouched tree at `e4146e2`: 1794 passed, 0 failed, 66 expected; 2 `--start` values; 11 show-me setups; all checks passed in 4 min 53 s.

**T1, red.** The eight new or changed test files before any implementation: seven did not load (`test_cry_gallery`, `test_engine_globals`, `test_main_flow`, `test_measure_watch_loudness`, `test_show_setups`, `test_sound_setup`, `test_watch_cry_library`), and `test_project_setup` had 74 passed, 4 failed (the game's credits and clips were not there). The ear test's checksum test passed from the start, as it should.

**Engine facts printed before writing code** (not recalled):
- Defaults: every filter `cutoff_hz` 2000, `resonance` 0.5, `gain` 1.0, `db` 0 (6 dB); reverb `predelay_msec` 150, `predelay_feedback` 0.4, `room_size` 0.8, `damping` 0.5, `spread` 1.0, `hipass` 0.0, `dry` 1.0, `wet` 0.5. A cry player's defaults: inverse-distance attenuation, filter −24 dB, `max_db` 3, panning 1, doppler off.
- `AudioServer.set_bus_layout()` keeps the layout's own effect objects, and `generate_bus_layout()` hands the same ones back. `duplicate(true)` and a load with `CACHE_MODE_IGNORE` give separate ones. So the tests change deep copies only.

**T0, the measuring trial, on the game's real layout with the finished tool** (before `--write`): `above/384213_vidrik_1.wav` through CrySlot1 and Above, three runs: −21.74, −21.74, −21.74 LUFS. Through CrySlot4: −21.74 LUFS. Scatter 0.00 LU to two decimals, well under the 0.3 LU stop mark. (The story's first trial, on a wall-clock wait, scattered by 0.08 LU. The tool counts its waits in frames of the mix instead, so every run measures the same 233,730 frames.)

**The level buses are the ear test's exactly (D6).** A scratch script dumped every number of every effect on Above, Inside and Below after the ear test's own `apply_bus_fx()`, and again after `EngineGlobals.apply()`: the three dumps are identical (filter class, cutoff, resonance 0.5, gain 1, slope 6 dB; all eight reverb values; volume 0, not muted, soloed or bypassed). A cry slot's shelf has the ear test's Shadow shelf's values (2000 Hz, 0.5, gain 1, 6 dB). What differs from the ear test's chain: a cry goes through its slot before its level bus, not after; each slot adds a low-pass resting at 20500 Hz; and the level buses send to `Cries`, not straight to Master.

**T5, the table** (the 13 preview copies; `--write`, 1 min 52 s): measured at 0 dB from −26.15 LUFS (`inside/172738_alucardsbride_1`) to −8.47 LUFS (`below/832739_evamusik_1`), a spread of 17.67 LU; target −19.3 LUFS; gains from −10.9 to +6.8 dB (the ceiling is 24). `--verify` three times: spread 0.15, 0.15 and 0.15 LU against the limit of 1.0; no run-to-run difference.

**T6, the cutting tool.** `uv run game/tools/cut_cries.py --self-test`: 34 passed, 0 failed (each of 7 formats read back mono and stereo with other chunks before and after `data`; three bad files refused; the 192 kHz resample; the names; the same-ID check; the pinned counts; the target folder). `--dry-run` with the previews still beside the originals: refused, 11 lines, nothing written. The recipe did not change: cutting the 11 previews in memory with the retargeted tool's own functions gives the ear test's 13 clips byte for byte.

**T7, the engine's exit leak (DW-63).** The gallery's first smoke run failed: Godot printed `WARNING: 2 ObjectDB instances were leaked at exit` and `ERROR: 1 resources still in use at exit` (an `AudioStreamPlaybackWAV` and its clip) when the run quit while a clip was sounding. Stopping the player in `_exit_tree()`, with waits of 0 to 250 ms, changed nothing (8 to 10 of 10 runs still printed the lines). The gallery now opens on its 1.5 s of quiet, and CI's 120 headless frames (6.9 ms each) end inside it: 15 smoke runs of 15 printed nothing. The loudness tool waits 0.1 s of the mix after stopping each clip. The general case, a cry sounding when a night's smoke run quits, is DW-63, for story 2.2.

**T11, the undo pass** (done on the pipeline before T10, while nothing else used the real tree; each undone thing in its own copy of `game/` with its own data folder): 230 undone. 228 were caught by a failing check and 2 by a script error in the code under test (a show-me row with no builder called anyway; the gallery with no clips dividing by zero). Six survived their first run and were fixed:
- `wav_names()`'s folder check was dead code (a folder's name has no extension): removed.
- `sends_leftward()` accepting a bus's own index: a test added.
- `+ 0.0` after `snappedf()` in the tool was dead code (it never gives −0.0): removed; the test stays.
- `--slot=0` was read as the last slot: `--slot=0`, `--slot=-1` and `--slot=` added to the refused list.
- `listener.current = true` in the gallery was dead code (the only camera becomes current): removed; the test stays.
- The gallery's "no cry clips" line at opening was not checked before the first tick: a check added.

One undone thing is not a unit test: with one gain made 1.1 dB wrong in a copy's `loudness.json`, the tool's `--verify` really ran and exited 1 (spread 1.23 LU).

Not undone, because nothing headless can see it: the one line in `Main._ready()` that opens the chosen screen at the end of the frame.

**The pipeline commit.** `39d5ff8`, pushed: its pre-commit CI passed in 6 min 57 s with 2322 tests passed, 0 failed, 68 expected; the loudness check at a spread of 0.15 LU; 2 `--start` values; 12 show-me setups.

**T10, the re-cut** (2026-11-29, after `39d5ff8`).
- Each of the 11 originals' headers was read again and matches the story's table: rate, bit depth, channels and length. `193812` is 32-bit float; `384213`, `319258`, `520285` and `790475` are 24-bit; `520285` is 192 kHz.
- The 11 `.preview.ogg` files were removed with `git rm`; `sources.json` now names the `.wav` files, with `"source": "Freesound original download"` and each one's format.
- `uv run game/tools/cut_cries.py`: 13 clips written under the same 13 names. All 13 `.wav` files changed and none of the 13 `.import` files did, so every clip kept its uid. Each is mono, 16-bit, 44100 Hz, 189,630 frames (4.300 s). Nothing under `game/audio/cries/` changed.
- **Same stretches as before.** Cut in memory from the previews and from the originals, every one of the 13 windows starts at the same time (to the 0.01 s the tool prints), and no pinned clip count differs from what the unpinned rule gives. Lined up, each pair of clips matches at a lag of 0.02 to 0.11 ms (the preview's codec delay) with a correlation of 0.965 to 1.000. So M2 compares like with like.
- **How different they are, measured.** Above 10 kHz the re-cut clips carry from 0.4 dB less to 1.2 dB more energy than the preview cuts, and above 16 kHz from 0.6 dB less to 5.0 dB more (`319258`: −88.9 to −83.9 dB). The previews were good ones. This says nothing about what is heard; it only warns that "cleaner" may be a small difference.
- **The import took:** `--write` measured again (1 min 55 s) and 4 of 13 measurements moved at 0.1 LU, by up to 0.2 LU (`below/832739_evamusik_1` −8.5 to −8.7; `below/271633_carmsie_1` −11.9 to −12.1). Target −19.4 LUFS (was −19.3); gains from −10.7 to +6.8 dB; 5 gains changed, by up to 0.2 dB.
- `--verify` three times: spread 0.11, 0.14 and 0.14 LU (limit 1.0). The first ran while undo copies were using the processor; the 0.03 LU between runs is far under the 0.3 LU stop mark.

**T11 again, after the re-cut.** The 17 undo items on names, lengths, credits, checksums and the table were run again on the re-cut tree: 16 caught, 1 survived and was fixed. The new credits name each clip twice (its own row, and the row of the original it was cut from), so a clip whose own row was gone still counted as credited: the test now asks for a table row that starts with the clip's name. Totals: 230 undone, 228 caught by a failing check, 2 by a script error; 7 survivors found and fixed in all.

**The re-cut commit.** `6a54bd3`, pushed: its pre-commit CI passed in 6 min 54 s with the same counts as T12 below.

**T12, `tools/ci.sh` on the final tree:** all checks passed in 6 min 59 s: 2324 tests passed, 0 failed, 68 expected (530 more tests than the baseline, 2 more expected); the loudness check at a spread of 0.14 LU; 2 `--start` values; 12 show-me setups, the cry gallery among them.

**Code review, 2026-11-29 (after `7d4a1f3`).** All measured in scratch copies of `game/` or on the project tree with one engine at a time; nothing was heard.
- **What the engine played before the review.** Each of the 13 clips loaded as `FORMAT_QOA` (76,776 bytes for a 379,304-byte file). Each was played through a bare Master bus on a plain player, once from the QOA import and once from an uncompressed import of the same file, and the two recordings were lined up (lag 0): the difference is 24.4 to 44.8 dB under the clip. Above 16 kHz the QOA playback carries 0.8 to 19.7 dB more than the uncompressed one. Between the preview cut and the re-cut the same band differs by 4.7 dB at most (`319258`).
- **After the change.** Each clip loads as `FORMAT_16_BITS`, mono, 44,100 Hz, not looping, 379,260 bytes of samples. `--write` (the table again): measured from −26.20 LUFS (`inside/172738_alucardsbride_1`) to −8.67 LUFS (`below/832739_evamusik_1`), a spread of 17.53 LU; target −19.4 LUFS; gains from −10.7 to +6.8 dB; 1 of 13 table entries changed. `--verify` three times: 0.11, 0.11 and 0.11 LU.
- **The cave's echo** (each below clip through CrySlot1 and Below at its gain, the level of 0.1 s of what still rings against the clip's own level): 13.1 to 18.1 dB under at 1.5 s after the clip's end, 17.7 to 26.9 dB at 2.5 s, 21.0 to 30.9 dB at 3.0 s, 26.7 to 37.5 dB at 4.0 s, 32.3 to 43.0 dB at 5.0 s. Above and inside: more than 115 dB under at 1.5 s. Three below clips measured alone by the tool (`--only`), after no other clip, read −12.01, −8.67 and −15.49 LUFS, the same as in the full run.
- **Engine facts printed, not recalled:** `JSON.parse_string()` logs `ERROR: Parse JSON failed` on `{` and on an empty text; a `JSON` instance's `parse()` logs nothing, except the engine's own `Exponent too high` warning on `1e999`. `JSON.stringify()` writes −INF as `-1e99999` and NaN as `null`. `duplicate(true)` of a layout whose two buses hold one effect keeps them as one object.
- **The undo pass on the review's fixes:** 59 undone (37 in copies of `game/` with the named test files, 22 in copies of the cutting tool with its self-test); 58 caught at once, 1 survivor found and fixed (in the cutting tool). Six more things were proven by a real run in a scratch copy, not by a test: a switch before `--` (twice), a gain of 25 dB at `--verify`, a silent clip, a clip set back to QOA, a clip set to loop. The game was also started on a table holding `{`: one warning, the problem line, and it runs.
- **`tools/ci.sh` on the tree with the fixes:** all checks passed in 7 min 29 s: 2451 tests passed, 0 failed, 70 expected (127 more tests than before the review, 2 more expected); the loudness check at a spread of 0.11 LU; 2 `--start` values; 12 show-me setups. Another project's engine was exporting on the same machine during the run; the gallery's smoke run still ended inside its first quiet.
- **The gallery, rendered for 90 s on a virtual display with its sound track** (`--write-movie`, 30 frames a second, a 48,000 Hz mix; Forward+ on llvmpipe, not a real GPU; the final tree). From the frames: the line changes 14 times, first at 1.50 s, then 5.80 to 5.83 s apart through above's five and inside's four clips (1.50 to 1.53 s after each clip's 4.3 s), then 8.37 s apart after each of below's four (4.07 s after the clip's end), the last change being above's first clip again at 87.43 s. From the sound track: the 0.1 s before each clip is digital silence, except before the four clips that follow a below clip, where the echo is 29.1, 31.9, 39.1 and 26.0 dB under the clip that follows. Frames read by the agent: `13 CRY CLIPS` in the first quiet; `BELOW 1 OF 4 · 193812_GEONEO0_1 · GAIN +1.7 DB`; `BELOW 2 OF 4 · 271633_CARMSIE_1 · GAIN −7.4 DB` (the entry that changed); above's first line again after the round. Every character drawn, one centred line. This shows when the page plays and how loud the track is before each clip. It does not show how anything sounds: M1 and M2 stay NOT verified.

**The compare page, 2026-11-29 (after `490f0d4`).**

- **"Before" is in the tree already.** The 13 clips of `game/audio/cries/` (the ear test's) have the same git blob as the 13 the game held at `39d5ff8`, each one, and each `.import` file has the same parameters as the game's had then (`compress/mode=2`, mono forced, no trim, no normalize, no loop). `test_project_setup.gd` already holds every file of that folder to its SHA-256.
- **Measured again through the game's buses** (a scratch copy of today's `game/` with those 13 clips and import settings in the game's cry folder, imported, `measure_watch_loudness.gd` with no switch): each clip within 0.05 LU of `39d5ff8`'s `measured_lufs` (the largest difference is `inside/172738_alucardsbride_1`, -26.15 against -26.1), the same target of -19.3 LUFS and the same gains from -10.9 to +6.8 dB. So `watch/debug/show/cries_before_loudness.json` is that commit's table with only the folder in each key changed. No tool writes or checks it again.
- **Tests on the named files** (`test_cry_gallery`, `test_show_setups`, `test_main_flow`, `test_project_setup`, from the scratch runner): 404 passed, 0 failed, 2 expected.
- **The undo pass:** 37 undone, each in its own copy of `game/` (the playlist's order and its three conditions, which library a clip is read from, the two words and the first line, the folder, the table's path, the library's three settings, the debug tools' condition and default, the setup's row and name, Main's two hand-overs, five edits of the table, one ear-test `.import`). All 37 were caught at the first run.
- **One full round rendered on a virtual display with its sound track** (`--write-movie`, 5,340 frames at 30 a second, a 48,000 Hz mix; Forward+ on llvmpipe, not a real GPU; 5 min 16 s to render). From the frames: the line changes 27 times, first at 1.50 s, then 5.80 to 5.83 s apart through above's ten and inside's eight clips, then 8.33 to 8.37 s apart after each of below's eight (4.03 to 4.07 s after the clip's end); the round starts over at 173.30 s, so one round is 171.8 s. From the sound track: the 0.1 s before each clip is digital silence, except before the eight clips that follow a below clip, where the echo is 24.5 to 39.8 dB under the clip that follows. Each "after" clip's level over its 4.3 s is within 0.2 dB of its "before" clip's (13 pairs; the largest difference is 0.2 dB, `below/271633_carmsie_1`). Frames read by the agent (the line cut out of five frames into one picture): `13 CRY CLIPS BEFORE · 13 AFTER` in the first quiet; `BEFORE · ABOVE 1 OF 5 · 319258_THE-SOUND-SIDE_1 · GAIN +1.2 DB`; `AFTER · ABOVE 1 OF 5 · 319258_THE-SOUND-SIDE_1 · GAIN +1.2 DB`; `AFTER · BELOW 1 OF 4 · 193812_GEONEO0_1 · GAIN +1.7 DB` (its "before" has +1.8); `BEFORE · BELOW 2 OF 4 · 271633_CARMSIE_1 · GAIN −7.4 DB`. One line, centred, inside the margins. Its sound was not heard.
- **`tools/ci.sh` on the tree with the compare page:** all checks passed: 2535 tests passed, 0 failed, 70 expected (84 more tests than after the review's fixes, no more expected); the loudness check at a spread of 0.11 LU, as before; 2 `--start` values; 13 show-me setups, `--show=cry_compare --seed=1` among the smoke runs.

### Completion Notes List

- Ultimate context engine analysis completed - comprehensive developer guide created (gds-create-story, 2026-11-28).
- **Two commits, as D14 asks.** `39d5ff8` is the pipeline on the 13 preview copies: the "before", for M1. `6a54bd3` is the re-cut: the "after", for M2. Both are pushed. The code is the same in both but for one test; only the 13 clips, their table and the credits differ.
- **What was built.** The game's own cry clips (`game/audio/watch/cries/`, 13, with `CREDITS.md` and `loudness.json`); its own bus layout of 19 buses with every value written from `sound_constants.gd` by `SoundSetup.install()`, through `EngineGlobals.apply()`; `WatchCryLibrary`, discovered by `Main` at start and carried by `WatchSession.cries`; the loudness tool `tools/measure_watch_loudness.gd` and its check in `tools/ci.sh`; the cry gallery (`--show=cry_gallery`); the cutting tool retargeted to the game's folder, with its own WAV reader and a self-test. No cry plays in a night yet: that is story 2.2.
- **AC 1 to 6, as measured.** 13 clips, each 4.300 s (258 ticks), named by the rule and credited; the ear test's 28 files match their checksums; the library finds 5, 4 and 4 clips with no problem; the layout installs clean, every send goes leftward, the level buses carry the ear test's values exactly, the four cry slots are identical and separate, and a constant wins over the file for every value of every effect; `--verify` passes at a spread of 0.11 to 0.14 LU against the limit of 1.0, and fails at 1.1 (in the unit test, and once for real at 1.23 LU); the cutting tool runs through `uv` with no system package; the 13 clips were cut again from the 11 originals under the same names and measured again.
- **AC 7 is Sonlm's.** Nothing in this record says how a clip sounds: not that they are equally loud to the ear, not that each sounds like its kind, not that the re-cut ones are cleaner. Equal loudness is measured (LUFS through the game's buses on the dev server at a 44100 Hz mix); a laptop that mixes at 48000 Hz was not measured.
- **M1: NOT verified, needs Sonlm (sound).** On commit `39d5ff8`, Main Run Args `-- --show=cry_gallery`: are the 13 clips equally loud, and does each sound like its kind?
- **M2: NOT verified, needs Sonlm (sound).** On commit `6a54bd3` (or any later one), the same setup: still equally loud, each like its kind, and cleaner than in M1, not duller? The measured difference between the two cuts is small (Debug Log, T10), so "I hear no difference" is a possible answer and would not mean the re-cut failed.
- **M1 and M2 on one commit (2026-11-29, Sonlm's request): still NOT verified, both need Sonlm (sound).** `-- --show=cry_compare` plays each clip as it was before the re-cut and then as it is now. What the page plays was measured (Debug Log, "The compare page"), not heard. The page breaks AD-39 in debug code on purpose and is removed when the listens are answered (DW-65).
- **Closed, 2026-12-10.** M1 and M2 are answered (the listen below), Sonlm set the story to done, and the compare page that the listen used is taken out (DW-65): `-- --show=cry_compare` no longer exists, and the lines above that name it are the record of how the listen was made. `-- --show=cry_gallery` still plays the 13 clips.
- **Sonlm's listen, 2026-12-10 (`-- --show=cry_compare`, on headphones only; the branch was at `846bbdb`).** Before against after, typed: "Barely any differences or my ear is unrefined" (the Debug Log's T10 measured the difference between the two cuts as small, and M2 names "I hear no difference" as a possible answer). Equally loud, picked from options the agent wrote: "All about equally loud" (no clip stood out as louder or quieter). Each like its kind, picked the same way: "Yes, three clear kinds" (every clip plainly a shriek, a sob or a whisper). "Cleaner, not duller" was not asked beyond the first answer. These are M1's and M2's answers; the two NOT verified lines above are from before them. The compare page is still in the game: DW-65 can now be done and is not done here.
- **The gallery's page, verified on a virtual display** (Forward+ on llvmpipe, a CPU renderer, not a real GPU; 1280×720; the final tree): `/tmp/claude-1000/-home-sonlm-project-3d/ada19dc9-1cfc-4e3c-a30a-291701f3571d/scratchpad/M2/frame00000029.png` shows the dark page with `13 CRY CLIPS` centred during the opening quiet; `frame00000059.png` shows `ABOVE 1 OF 5 · 319258_THE-SOUND-SIDE_1 · GAIN +1.2 DB`; `frame00000249.png` shows `ABOVE 2 OF 5 · 320740_ADERUMORO_1 · GAIN −2.5 DB`. One line, centred, inside the margins, every character drawn. The page is the same code in both commits. Its sound was not heard.
- **Variances from the architecture.** D1: `cry_gallery` is a show-me setup that is not a `NightDef` (AD-56). D11: the shared cutting tool now writes only the game's clips.
- **Where the code differs from the story's text, and why.**
  - The tool counts its waits in frames of the mix (2.5 s of quiet, then the clip and 1.0 s), where the story wrote wall-clock waits. A run that falls short of the whole window fails, which is stricter than "fewer frames than the clip's own". The trial's scatter went from 0.08 LU to 0.00.
  - The tool also takes `--slot=<1 to 4>` and `--only=<text>`, for T0's trial; neither goes with `--write` or `--verify`.
  - `route_slot()` returns a problem line (`sound.bad_slot`) or an empty string. `install()` has two codes the Dev Notes do not list: `sound.bus_unknown` (a bus the game does not use, which is what a misnamed bus is) and `sound.no_layout`.
  - `EngineGlobals.apply()` takes the layout as an optional argument, and `Main` has two small seams, `start_sound()` and `_open()`, so that tests can reach what `_ready()` does. `SoundConstants` has `LEVEL_ORDER`, `AUDITION_AHEAD` and `CRY_PLAYER_PANNING_STRENGTH` beside the constants the story lists.
  - The gallery opens on its 1.5 s of quiet, not on the first clip (DW-63), and shows `13 CRY CLIPS` meanwhile. Its line is in capitals, as the theme's label style is.
  - CI prints the spread with two decimals (`ok (spread 0.14 LU)`), the tool's own number, where the story wrote one.
  - A clip that is cut again keeps its `.import` file, so its uid does not change at each re-cut. The tool also has `--dry-run`.
  - `sources.json` gained a `format` line per recording. `game/tests/watch/fake_cries.gd` is a test helper shared by three test files.
- **Code review, 2026-11-29: what changed in this record's own statements.**
  - **The clips are imported uncompressed now** (Sonlm's choice). Until this commit the game played them through Godot's default lossy format, QOA; the story's T10 comparison ("above 16 kHz from 0.6 dB less to 5.0 dB more") was made on the `.wav` files and said nothing about what the engine played. In `39d5ff8` and `6a54bd3` the clips are QOA.
  - **M2 moves to the commit of the review's fixes.** M1 is still `39d5ff8` (the preview cuts, played through QOA). M2 is this commit or any later one (the re-cuts, played uncompressed, and the gallery waiting 4 s after each whisper). So M2 against M1 now compares the whole of what the game plays, the cut and the import both. Neither is verified: both need Sonlm's ears.
  - **`--write` is not stopped by a missing or stale entry, or by no table** (T5 wrote "Either fails on a missing or stale entry"): it measures afresh and replaces the table, and could never make the first one otherwise. `--verify` stops on any of them. This was so before the review and was not listed.
  - "The tests change deep copies only" (Debug Log) has one exception, now named: `test_main_flow.gd` renames a bus in the preloaded layout itself and puts it back.
  - The gallery waits 4 s after a below clip, and its line reads `no gain` for an unmeasured clip. Its page looks the same otherwise.
- **DW-64 (new):** every other sound of the game would be imported in the lossy default unless its story decides.
- **DW-63 (new, for story 2.2):** Godot logs a leak when the game quits while a sound is playing, and CI fails a smoke run on it. The gallery steps round it; a night that plays a cry early cannot. Three ways out are written in `deferred-work.md`.
- **DW-11 is done.**
- Agent time: 2026-11-28 23:04 +0700 to 2026-11-29 00:25 +0700 (1 h 21 min), measured by the agent. The closing commit's own CI run (about 7 min) and the push come after this line was written.
- Agent time for the compare page: 2026-11-29 13:16 +0700 to 13:39 +0700 (23 min), measured by the agent. The commit's own CI run (about 8 min) and the push come after this line was written.

### File List

New:
- `game/audio/watch/cries/CREDITS.md`
- `game/audio/watch/cries/loudness.json`
- `game/audio/watch/cries/above/319258_the-sound-side_1.wav` (+ `.import`)
- `game/audio/watch/cries/above/320740_aderumoro_1.wav` (+ `.import`)
- `game/audio/watch/cries/above/384213_vidrik_1.wav` (+ `.import`)
- `game/audio/watch/cries/above/384213_vidrik_2.wav` (+ `.import`)
- `game/audio/watch/cries/above/520285_hisoul_1.wav` (+ `.import`)
- `game/audio/watch/cries/inside/172738_alucardsbride_1.wav` (+ `.import`)
- `game/audio/watch/cries/inside/172738_alucardsbride_2.wav` (+ `.import`)
- `game/audio/watch/cries/inside/218184_mvvoiceacting_1.wav` (+ `.import`)
- `game/audio/watch/cries/inside/849642_iamthecomet_1.wav` (+ `.import`)
- `game/audio/watch/cries/below/193812_geoneo0_1.wav` (+ `.import`)
- `game/audio/watch/cries/below/271633_carmsie_1.wav` (+ `.import`)
- `game/audio/watch/cries/below/790475_greasyplastic_1.wav` (+ `.import`)
- `game/audio/watch/cries/below/832739_evamusik_1.wav` (+ `.import`)
- `game/watch/sound/sound_constants.gd` (+ `.uid`)
- `game/watch/sound/sound_setup.gd` (+ `.uid`)
- `game/watch/sound/watch_bus_layout.tres`
- `game/watch/sound/watch_cry_library.gd` (+ `.uid`)
- `game/watch/debug/show/cry_gallery.gd` (+ `.uid`)
- `game/tools/measure_watch_loudness.gd` (+ `.uid`)
- `game/tests/watch/fake_cries.gd` (+ `.uid`)
- `game/tests/watch/test_cry_gallery.gd` (+ `.uid`)
- `game/tests/watch/test_measure_watch_loudness.gd` (+ `.uid`)
- `game/tests/watch/test_sound_setup.gd` (+ `.uid`)
- `game/tests/watch/test_watch_cry_library.gd` (+ `.uid`)

The 13 `.wav` files above were written twice: as copies of the ear test's clips in `39d5ff8`, and cut again from the originals in `6a54bd3`. Their `.import` files did not change at the re-cut.

Changed by the code review's fixes (2026-11-29):
- the 13 `game/audio/watch/cries/<level>/*.wav.import` (`compress/mode=0`) and `game/audio/watch/cries/loudness.json` (one entry)
- `game/watch/sound/watch_cry_library.gd`, `sound_constants.gd`, `sound_setup.gd`; `game/watch/debug/show/cry_gallery.gd`
- `game/tools/measure_watch_loudness.gd`, `game/tools/cut_cries.py`
- `game/tests/watch/fake_cries.gd`, `test_watch_cry_library.gd`, `test_measure_watch_loudness.gd`, `test_cry_gallery.gd`, `test_sound_setup.gd`, `test_main_flow.gd`
- `game/WATCH.md`, `game/EAR_TEST.md`, `game/audio/watch/cries/CREDITS.md`, `source_audio/cries/README.md`
- `_bmad-output/project-context.md`, `_bmad-output/implementation-artifacts/deferred-work.md` (DW-63, DW-64)
- `.claude/memory-notes/end-of-story-chores-automatic.md`, `.claude/memory-notes/MEMORY.md`, `.claude/memory-notes/epics-one-night-game.md` (the last two and `.claude/memory-notes/fast-test-runs-and-undo-pass.md` were also changed in `7d4a1f3` and left out of this list then)

Added or changed by the compare page (2026-11-29, after `490f0d4`):
- `game/watch/debug/show/cries_before_loudness.json` (new)
- `game/watch/debug/show/cry_gallery.gd`, `game/watch/debug/show/show_setups.gd`, `game/watch/debug/debug_tools.gd`, `game/watch/main.gd`
- `game/tests/watch/test_cry_gallery.gd`, `test_show_setups.gd`, `test_main_flow.gd`
- `game/WATCH.md`, `_bmad-output/project-context.md`, `_bmad-output/implementation-artifacts/deferred-work.md` (DW-65)
- `.claude/memory-notes/MEMORY.md`, `.claude/memory-notes/epics-one-night-game.md`

Changed:
- `game/watch/core/engine_globals.gd`
- `game/watch/core/watch_session.gd`
- `game/watch/main.gd`
- `game/watch/sim/night_types.gd`
- `game/watch/debug/debug_tools.gd`
- `game/watch/debug/show/show_setups.gd`
- `game/tools/cut_cries.py`
- `game/tests/watch/test_engine_globals.gd`
- `game/tests/watch/test_main_flow.gd`
- `game/tests/watch/test_project_setup.gd`
- `game/tests/watch/test_show_setups.gd`
- `game/WATCH.md`
- `game/EAR_TEST.md`
- `tools/ci.sh`
- `source_audio/cries/README.md`
- `source_audio/cries/cuts.json`
- `source_audio/cries/sources.json`
- `_bmad-output/project-context.md`
- `_bmad-output/implementation-artifacts/deferred-work.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`

Moved (the uploads of 2026-11-28 had two groups in each other's folders; staged before this story began):
- `source_audio/cries/below/193812__geoneo0__four_voices_whispering_6.wav` (from `inside/`)
- `source_audio/cries/below/271633__carmsie__do-you-want-to-know-a-secret.wav` (from `inside/`)
- `source_audio/cries/below/790475__greasyplastic__female-whisper-you-better-run-run-for-your-life-do-not-stop.wav` (from `inside/`)
- `source_audio/cries/below/832739__evamusik__longwhisper.wav` (from `inside/`)
- `source_audio/cries/inside/172738__alucardsbride__crying-woman.wav` (from `below/`)
- `source_audio/cries/inside/218184__mvvoiceacting__girl-crying.wav` (from `below/`)
- `source_audio/cries/inside/849642__iamthecomet__sobbing-_042742586.wav` (from `below/`)

Deleted (the previews, at the re-cut):
- `source_audio/cries/above/319258__the_sound_side__woman-screaming-of-fear.preview.ogg`
- `source_audio/cries/above/320740__aderumoro__horror-shrieks-woman.preview.ogg`
- `source_audio/cries/above/384213__vidrik__woman-scream.preview.ogg`
- `source_audio/cries/above/520285__hisoul__zisa-cry-scream-sad-weep-hysteric-7.preview.ogg`
- `source_audio/cries/inside/172738__alucardsbride__crying-woman.preview.ogg`
- `source_audio/cries/inside/218184__mvvoiceacting__girl-crying.preview.ogg`
- `source_audio/cries/inside/849642__iamthecomet__sobbing.preview.ogg`
- `source_audio/cries/below/193812__geoneo0__four-voices-whispering-6.preview.ogg`
- `source_audio/cries/below/271633__carmsie__do-you-want-to-know-a-secret.preview.ogg`
- `source_audio/cries/below/790475__greasyplastic__female-whisper-you-better-run.preview.ogg`
- `source_audio/cries/below/832739__evamusik__longwhisper.preview.ogg`

## Change Log

- 2026-11-28: story created (gds-create-story).
- 2026-11-28: the pipeline built on the 13 preview copies (T0 to T9): the game's clips, bus layout, `SoundSetup`, `WatchCryLibrary`, the loudness tool and table, the cry gallery, the CI loudness check, the cutting tool retargeted. DW-63 opened.
- 2026-11-29: the re-cut (T10): the 13 clips cut again from the 11 original recordings, measured and verified again; the previews removed; DW-11 done. The undo pass and the final CI (T11, T12).
- 2026-11-29: code review (gds-code-review): AC 1 to 6 found met; 2 decisions (Sonlm: the cry clips imported uncompressed; 4 s of quiet after a below clip in the gallery), 19 patches, all applied; 1 deferred (into DW-63); 9 dismissed; DW-64 opened. The loudness table measured again (1 entry changed), `--verify` at 0.11 LU. Status stays review: M1 and M2 are Sonlm's, and M2 is now this commit.
- 2026-11-29: after `6a54bd3`: the re-cut's commit hash written into this record and DW-11; `game/WATCH.md`'s gallery paragraph corrected (its example line named the wrong clip, and an editor step that was not checked was taken out).
- 2026-11-29: after the code review, at Sonlm's request: `--show=cry_compare`, a second setup on the gallery that plays each clip as it was before the re-cut (the ear test's 13 clips, at `39d5ff8`'s gains) and then as it is now, so M1 and M2 can be heard on one commit. D14's declined option reversed; one exception to AD-39 in debug code; DW-65 opened to remove it. Status stays review.
- 2026-12-10: Sonlm's listen on `cry_compare` recorded (Completion Notes): M1 and M2 are answered, on headphones. No code changed. Status left at review for Sonlm to close; DW-65 (taking the compare page out) is open.
- 2026-12-10: Sonlm: this story is set to done and the compare page taken out (DW-65) in one commit, after story 2.4's code review. Not done yet: status stays review until then.
- 2026-12-10: done. After story 2.4's code review (`acdf750`), the compare page is taken out as decided (DW-65 closed): the setup `cry_compare` and its row, the gallery's second library (`before`, `BEFORE_ROOT`, `BEFORE_TABLE_PATH`, `before_library()`, `playlist()`, the `before`/`after` word and the compare first line), `cries_before_loudness.json`, `make_gallery()`'s second argument, `Main._show_gallery()`'s argument, and the compare cases of `test_cry_gallery.gd`, `test_show_setups.gd` and `test_main_flow.gd`. The gallery script is again what it was before the page, but for its later comment on leaving (story 2.2). `--show=list` prints 19 setups. Nothing in the game's code reads the ear test's folder any more; `project-context.md` has no exception to that rule, and `WATCH.md` says the page is gone. The plain gallery (`--show=cry_gallery`) is as it was. The laptop-speaker half of this story's listens was never a check of its own (M1 and M2 name no device); what was heard is on headphones, in the Completion Notes.
- 2026-12-10: the close-out's own `tools/ci.sh` (the commit `31b0c8b`'s hook): all checks passed; 4061 tests, 0 failed, 99 expected (85 fewer than before it: the compare page's tests); 19 show-me setups; loudness spread 0.11 LU. In a scratch copy with a setup named `cry_compare` put back, the new check "there is no cry_compare setup any more" failed.
