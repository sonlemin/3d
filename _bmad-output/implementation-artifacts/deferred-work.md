# Deferred Work

Work carved out of a spec or flagged in review, kept here so it isn't lost.

### DW-1: Trial the Nexus Resonance HRTF plugin in the ear test

status: open
source: gds-quick-dev scope split, 2026-11-12 (spec-ear-test-prototype)
severity: medium

Swap the ear test's built-in spatializer for the Nexus Resonance plugin (Steam Audio for Godot, v1.0.1, MIT, supports Godot 4.6–4.8) in a headphones-only HRTF mode, then rerun the same trial set and compare scores against the built-in baseline. See the brief addendum's "Directional audio" notes: the plugin is young (one review, store in beta, platform coverage not stated), so check it against the pinned Godot 4.7.2 before adopting it. Speakers keep the built-in panning.

**Depends on:** the built-in ear test (spec-ear-test-prototype) being done and scored first.

### DW-2: Export ear-test builds for outside testers

status: done
resolved: 2026-11-12 (export_presets.cfg; Windows + Linux release builds verified)
source: gds-quick-dev planning, 2026-11-12 (spec-ear-test-prototype)
severity: medium

Add Windows and Linux export presets to `game/` and produce builds that the five outside testers can run. This needs the Godot 4.7.2 export templates (about 1 GB; not installed yet) and should wait until Sonlm's real CC0/CC-BY cries replace the placeholders. Check that `ResourceLoader.list_directory()` still finds clips in the exported build, and that results land somewhere testers can find and send back.

**Depends on:** spec-ear-test-prototype done; real cry clips in `game/audio/cries/`.

### DW-3: Session metadata and an abort button for the ear test

status: open
source: gds-quick-dev step-4 review, 2026-11-12 (spec-ear-test-prototype)
severity: low

Two operator features raised by the review, beyond the approved spec:
- **Session metadata in the CSV:** the RNG seed (now printed only to stdout), the session start time, which of the tester's two sessions this is (headphones-first or speakers-first counterbalancing), and a final "complete" row, so concatenated CSVs can be checked for order effects and partial sessions.
- **Abort session:** a button on the pause panel that marks the CSV as aborted (or renames it with an `_aborted` suffix) and returns to setup, so a misconfigured session doesn't leave a partial file that looks genuine.

**Depends on:** nothing; useful before the five outside testers run.

### DW-4: Read GDD draft 0.6 as it stands after the third round of fixes

origin: gds-gdd update run, finalize, 2026-11-19
location: _bmad-output/planning-artifacts/gdds/gdd-3d_game-2026-11-19/gdd.md
owner: gds-game-architecture, as its first step (auto-assigned 2026-11-20)
severity: medium
reason: The GD-52 to GD-55 fixes went in after the validator finished, so nobody has read the result; architecture is the next reader anyway.
status: done 2026-11-20
resolution: Read in full as step 2 of gds-game-architecture. Seven gaps found and listed in game-architecture.md (Project Context, Gaps found); five settled there, two left open for their stories (DW-17).

### DW-5: Walk the UX reviews' medium and low findings

origin: gds-ux reviewer gate, 2026-11-19
location: _bmad-output/planning-artifacts/ux-designs/ux-3d_game-2026-11-19/review-rubric.md and review-accessibility.md
owner: a gds-ux Update run before epic 2's stories are created (auto-assigned 2026-11-20)
severity: medium
reason: About 33 medium and 32 low findings were never walked one by one; only the high ones and a handful of others were handled.
status: done 2026-11-28
resolution: gds-ux update run of 2026-11-27 to 2026-11-28. Every open finding (50, counting the accepted gaps and leftovers) has a disposition in the UX folder's .decision-log.md, "Update run 2026-11-27 to 2026-11-28": 16 decided by Sonlm (UX-46 to UX-61), the rest settled elsewhere, applied as housekeeping, or deferred to a named owner. The cross-check is kept at .working/dw5-triage.md. Follow-ups: DW-58, DW-59, DW-60.
seen-again: 2026-11-20 (validation-report.md now gives a status per finding: 30 not addressed, 15 partly addressed)

### DW-6: Settle the flame as a direction-finder (carry height, minimum lean)

origin: gds-ux accessibility review H3, 2026-11-19
location: EXPERIENCE.md, HUD & Diegetic UI; epics.md epic 7 story 4
owner: story 5.3 (the carved name, which is found by the flame), then epic 7 story 4 for the final lantern, checked on the muted night in epic 8 (Sonlm, 2026-12-22; it was epic 7 story 4 alone)
severity: medium
reason: It was left to the art pass without a story naming it; by sight the flame is the only direction-finder in Cues everywhere.
update: gds-dev-story for story 2.7, 2026-12-22. The flame has its gray box: `LanternView` (`game/watch/night/lantern_view.gd`), the lantern at (0.40, -0.22, -0.6) in the camera's space, the flame leaning up to 35 degrees toward the nearest cry in the lantern's light (`LightRules.lean_target()`), by the bearing in the world. Measured on 1080p frames (llvmpipe): the flame's top stands 18 px left of its foot for a cry ahead to the left, 11 px left for one straight ahead, and only 3 px right for one ahead to the right. The lean is a true direction in the world, but the lantern hangs at the right of the view, so a lean away from the eye is drawn toward the middle of it and eats up most of a lean to the right. So by sight the flame points left far more clearly than right. Whether that can be read at all is M6 and M7 of story 2.7, and its place in the view M12: not answered yet. If M6 says the right lean is not read, the levers are the carry place (nearer the middle, or higher), a larger lean, or a lean drawn by the bearing in the view and not in perspective.
review of story 2.7: code review, 2026-12-22. The sizes above were the middle of the flame's upper half against its lower half; its top against its foot was 42, 23 and 8 px (worked out by projection). The flame leaned to the wrong side of the view for every cry from straight ahead to 34 degrees right. Sonlm chose, from pictures, to turn the lean by the lantern's own line of sight: now 30 px left and 31 px right for a cry 45 degrees to either side, 8 px for one 11 degrees off, on the right side all the way round. What it costs, for this item to settle with the final lantern: a cry straight ahead or straight behind leans the flame along the line of sight, so it looks upright (59 and 46 px high, against 64 with no cry). A lantern carried nearer the middle of the view would not change that; a flame that also changes its shape or its height for a cry ahead would. M6, M7 and M12 are still open.
update: Sonlm, 2026-12-22, after `lantern_cues` on the laptop, on whether the lean is noticed: "I think normal person don't notice that". Picked: fix it in epic 5 (declined: make it clearer now; drop the lean). Until story 5.3 nothing may depend on the lean being noticed. That story must make it noticeable, chosen from rendered pictures; what players who cannot hear well get from it until then is little.
status: open

### DW-7: Add a per-wave economy line to the GDD

origin: third validation of the GDD, minor 18, 2026-11-19
location: gdd.md, Economy and Resources
owner: epic 6 story 5, the tuning pass (auto-assigned 2026-11-20)
severity: low
reason: The whole-night worked example stands in for it; per-wave numbers are better written from playtest data.
status: open

### DW-8: Decide the four accessibility gaps (rebinding, narrated menus, other languages, one-handed play)

origin: gds-ux Accessibility Floor and gdd.md Out of Scope, 2026-11-19
location: n/a
owner: Sonlm, when the Fog Season is planned after gate 2 (auto-assigned 2026-11-20)
severity: low
reason: Accepted as gaps at hobby stakes and marked "not yet planned"; gamepad arrives with the Fog Season, which is the natural time to decide rebinding.
status: open

### DW-9: Find a person to record the ally's lines

origin: gdd.md Dependencies, 2026-11-19
location: n/a
owner: Sonlm, started during epic 1; final recordings needed by epic 6 (auto-assigned 2026-11-20)
severity: high
reason: It has lead time and no date; stand-in recordings carry epics 2 to 5, but gate 2 needs the real ones.
update: gds-dev-story for story 2.6, 2026-12-16. The stand-in lines are Sonlm's own to record (decided 2026-11-28), and the way in is built: the sheet for Sonlm is `game/audio/watch/ally/RECORDING.md` (six lines, one WAV each, into `source_audio/ally/` in the laptop's clone, pushed by Sonlm; the repository is public and Sonlm chose on 2026-12-16 that the recordings may be), and `game/tools/trim_ally_lines.py` trims and levels them into `game/audio/watch/ally/<line id>_1.wav` (`game/WATCH.md`, "When the ally's recordings arrive", is the procedure for that session). Until then the game plays six stand-in tones. The tool has only been tried on made-up recordings. This entry stays open for the final voice, which epic 6 needs.
status: open

### DW-10: Recruit newcomers for the early listen and for gate 2

origin: gdd.md Dependencies, 2026-11-19
location: n/a
owner: Sonlm; two or three people by the end of epic 2, five more by epic 6 (auto-assigned 2026-11-20)
severity: high
reason: Both checks need people who have never seen the game, split across headphones and speakers, and nobody is lined up.
status: open

### DW-11: Get the original Freesound downloads of the 11 recordings

origin: gdd.md Dependencies, 2026-11-19
location: game/audio/cries
owner: Sonlm, before epic 2 story 1 (auto-assigned 2026-11-20)
severity: high
reason: The clips in hand were cut from lossy previews; epic 2 starts by re-cutting them at full quality.
status: done
resolution-2026-11-29: Sonlm uploaded the 11 original WAVs on 2026-11-28 (commits acf5e13, fc640c0, e4146e2). Story 2.1 cut the game's 13 clips from them into game/audio/watch/cries/ and measured them again (commit 6a54bd3, 2026-11-29); the previews were removed from source_audio/cries/. The ear test's clips in game/audio/cries/ stay as cut from the previews. Whether the re-cut clips sound cleaner is Sonlm's M2 of story 2.1. Added by the code review of story 2.1 (2026-11-29): at 6a54bd3 the engine still played the re-cut clips through its default lossy import format (Quite OK Audio); they are imported uncompressed from the commit "Story 2.1: code review fixes" on (Sonlm's choice), and M2 is heard on that commit or later.

### DW-12: Secure a GTX 1050-class machine and an Intel Iris Xe machine

origin: gdd.md Dependencies, 2026-11-19
location: n/a
owner: Sonlm, before epic 7 (auto-assigned 2026-11-20)
severity: medium
reason: The frame-rate targets can only be measured on them, and nothing says where they come from.
status: open

### DW-13: Decide caption backing and a Reduce camera motion setting

origin: gds-ux accessibility review cheap wins 12 and 14, 2026-11-19
location: EXPERIENCE.md, Accessibility Floor
owner: epic 8, with the accessibility extras, decided after the muted night (auto-assigned 2026-11-20)
severity: low
reason: Two reviewer suggestions that were not taken up; each adds a setting, so they belong with the other extras after gate 2.
status: open

### DW-14: Optional closing steps of the UX and GDD runs

origin: gds-ux and gds-gdd finalize, 2026-11-19; asked for by Sonlm on 2026-11-20 and cut short by a usage limit
location: _bmad-output/planning-artifacts/ux-designs/ux-3d_game-2026-11-19/
owner: Claude, next session (auto-assigned 2026-11-20)
severity: low
reason: Still to do: an editorial pass on DESIGN.md and EXPERIENCE.md, the HTML validation report, a visual re-check of the key-screens mock including phone width, and a bmad-help run.
status: done 2026-11-20
resolution: All four run on 2026-11-20; details in the UX folder's .decision-log.md. The report lists 30 findings still not addressed, which stay under DW-5.

### DW-15: Push the planning commits

origin: session of 2026-11-19 (commits eab90cd and e709a12 on ear-test-prototype)
location: n/a
owner: Sonlm
severity: low
reason: Commits are local only; pushing was never asked for.
status: open

### DW-16: Write the architecture's rule changes back into the GDD

origin: gds-game-architecture, validation, 2026-11-20
location: _bmad-output/game-architecture.md, Architecture Validation, Handed on
owner: a gds-gdd Update run before epic 2's stories are created
severity: medium
reason: AD-6 (smooth distance loudness), AD-7 (cut and skip, three falling cries, warning spacing), AD-17 (the wounded ear is per source), AD-26 (what a replay resets; hints on leaving), AD-34 (dawn wins a tie) and AD-50/AD-67 (a hold that becomes impossible cancels on the next tick) change or add to the GDD's wording. The GDD still says "3 dB per section".
status: done 2026-11-20
resolution: GDD draft 0.7, GD-56 to GD-59 and GD-62. The hold wording was left as it is on purpose (see the GDD's decision log).

### DW-17: Two GDD gaps left open by the architecture

origin: gds-game-architecture, 2026-11-20
location: game-architecture.md, Gaps found (6 and 7)
owner: put to Sonlm as options when epic 3 story 3 and epic 5 story 5 are created
severity: low
reason: A Diver whose picked section opens or falls during its 1 s drop; whether a Grappler still hanging stands still for the 20 s after the name is called.
status: done 2026-11-20
resolution: Sonlm chose from options. GD-60: the Diver falls through. GD-61: the dead on and under the span stand still.

### DW-18: Epic 1 needs a setup story, and epic 2's "In" list needs the pieces the architecture moved into it

origin: gds-game-architecture, Built when (AD-54, AD-66), 2026-11-20
location: _bmad-output/planning-artifacts/gdds/gdd-3d_game-2026-11-19/epics.md
owner: gds-create-epics-and-stories, when epic 1's stories are written
severity: medium
reason: epics.md has only its dependency line changed. The setup story (main scene switch, test runner split, CI checks) is not in epic 1's story list or its hours, and epic 2 now also builds warning phases, a timetable with tolls and the carried lantern's light.
status: open (epic level done 2026-11-20)
resolution-so-far: epics.md draft 0.7 has the setup story, epic 2's additions and new hours (GD-63). Draft 0.8 (2026-11-20) has epic 1's seven stories in full with acceptance criteria. Still owed: the same for epics 2 to 8, each before its epic starts, and a re-guess of epics 2 to 5 for the test paths and show-me setups every story now carries, once epic 1's hours are logged.
retro-input: epic 1 retrospective, 2026-11-27. Sonlm's hours were never logged per story (blank in all seven). Since the retrospective, Sonlm gives one rough number per epic at its retrospective, and the per-story line is gone from the dev-story override. Epic 1's number was not given. When epics.md is next revised, change its "hours are logged from epic 1" line to match. The re-guess of epics 2 to 5 uses the per-epic numbers once there are some.
progress-2026-11-28: epic 2's stories are written in full (epics.md, gds-create-epics-and-stories). The "hours are logged from epic 1" line now says one rough number per epic at its retrospective. Still owed: epics 3 to 8 in full, each before it starts, and the re-guess of epics 2 to 5 once per-epic hours exist.

### DW-19: Architecture's second round of validation fixes was not re-read

origin: gds-game-architecture, validation, 2026-11-20
location: _bmad-output/game-architecture.md
owner: gds-check-implementation-readiness
severity: low
reason: Two cold reads found 39 and then 37 problems; the fixes for the second set had mechanical checks only.
status: done 2026-11-20
resolution: Read in full during gds-check-implementation-readiness. No contradiction found that would make two agents write code that does not fit. Three small things noted in planning-artifacts/implementation-readiness-report-2026-11-20.md (UX Alignment Assessment, DW-19): night_ticks.gd and StartState missing from the directory tree; an event's t is undefined before the first toll and in a lesson or round; pause is described for the night and lesson only.

### DW-20: Write epic 2's stories in full, with three things the readiness check found

origin: gds-check-implementation-readiness, 2026-11-20 (findings G3, G7, B3, B4, Q4)
location: _bmad-output/planning-artifacts/gdds/gdd-3d_game-2026-11-19/epics.md, epic 2
owner: gds-create-epics-and-stories, when epic 1 is nearly done and after the UX update of DW-5
severity: medium
reason: Epic 2's stories are still one line each. When they are written they must also: say where the tune comes from, or that a stand-in is allowed until epic 5 story 9 (its 3 variations, resolving phrase and hum have no sourcing story); name the mono-and-swap measurement test, the saved settings, `build_info` and the two playtest presets the architecture builds in epic 2; and name the no-threat-before-its-warning invariant, which the architecture builds in epic 3 and no story mentions.
status: done 2026-11-28
resolution: gds-create-epics-and-stories, 2026-11-28. Epic 2's twelve stories are written in full in epics.md ("Epic 2: story detail"), with the requirements inventory and story map above them. The tune is a stand-in until story 5.9 (2.4). The mono-and-swap measurement (2.2), the saved settings (2.9), `build_info` and the playtest presets (2.11) and epic 2's half of the fairness invariant (2.5) are named. Retro inputs: two checks per sound criterion (every story), DW-31 (2.7, 2.8), DW-44 moved to 5.9, `OFL.txt` in the playtest presets (2.11), DW-26's roll test (2.10). UX inputs: UX-46 to UX-49 and UX-65 (2.9), UX-47 built for in 2.9 and switched on in 5.8, the caption band (2.6), scale B. New rules GD-71 to GD-76 in the GDD's decision log; new item DW-61.
retro-input: epic 1 retrospective, 2026-11-27. When epic 2's stories are written, also: (1) give each sound criterion two checks, one measured by a test (the loudness tool, the mix log, the cry count, the spacing) and one listening check for Sonlm with its own show-me setup, because agents cannot hear and in epic 1 feel was found only in play; (2) any cue about the span's state from more than about 10 m away brings its own cue (DW-31); (3) judge the creak's bow once the creak has its sound (DW-44); (4) add `OFL.txt` to the playtest presets (DW-51); (5) pair the first rule that rolls `sim.rng` with DW-26's "a roll changes the events" test. Sonlm's own items before and during epic 2: DW-11 before story 2.1, DW-10 by the end of epic 2, DW-9 (stand-ins allowed).
ux-input: gds-ux update, 2026-11-28. Story 2.9 (the left/right check and the dusk lesson) takes UX-46 (the line "A bell rings on one side."), UX-48 (one wrong answer rings again from a random side, no word) and UX-49 (two-choice screens open with nothing chosen; A/D answer at once; Down and Enter for "I can't hear it"); UX-47 (Cues everywhere shows each lesson cue from the first playing): story 2.9 builds the lesson so the cue can be shown at once, and story 5.8 switches it on when it builds the setting. Story 2.6 (the caption): check on a frame that the raised forearm stays clear of the caption band. Screens follow DESIGN.md's scale B (floor 42 px) and colour rule.

### DW-21: Choose how the screen effects are drawn

origin: gds-check-implementation-readiness, 2026-11-20 (finding A2)
location: _bmad-output/game-architecture.md; DESIGN.md, Elevation & Depth
owner: put to Sonlm as options before epic 5's stories are created
severity: medium
reason: The Lantern light look needs a soft glow on the chosen item, a soft halo on text over 3D, lines that write in left to right, a hold rule that fills and drains, and the paused view dimmed to 15%. The architecture names no technique for any of them, and agents cannot see the result.
status: open

### DW-22: Split and reorder epic 5; add two cue stories and a frame-time check

origin: gds-check-implementation-readiness, 2026-11-20 (findings G4, Q2, Q3, Q8)
location: epics.md, epic 5
owner: gds-create-epics-and-stories, before epic 5 starts
severity: medium
reason: Epic 5 holds the night's rules and every screen, setting, sound and text in 65 to 90 h; stories 8 and 9 are each epic-sized; the text (story 10) and the look (story 12) come after the stories that need them. No story draws bowing planks in the light or the tune's swaying ropes. Frame rate is first measured in epic 7; one wave 6 night with frame times logged in gray boxes would catch a structural cost earlier.
status: open

### DW-23: Bound epic 6's open-ended stories and give its tooling a story

origin: gds-check-implementation-readiness, 2026-11-20 (findings B6, Q6)
location: epics.md, epic 6
owner: gds-create-epics-and-stories, before epic 6 starts
severity: medium
reason: Story 5 (tuning) has no limit and story 6 (fix and re-run the gate; fallbacks) is a contingency, not a story. The architecture builds night recording, replay, the debug overlay, frame times and refusal counts in epic 6, and none has a story or hours there.
status: open

## Deferred from: code review of 1-1-the-game-starts-beside-the-ear-test.md (2026-11-20)

### DW-24: The Windows ear test build is exported but never started

origin: gds-code-review of story 1.1, 2026-11-20 (Edge Case Hunter)
location: tools/ci.sh, the `--export` start check
owner: Sonlm, the next time a Windows ear test build is handed out
severity: low
reason: `tools/ci.sh --export` starts only the Linux build to prove it opens the ear test and writes to the `Ear Test` user folder. The Windows preset is checked as text only. If its `eartest` feature or the `.eartest` overrides stopped applying, that build would open the game and write to `mourning_watch`, and nothing would say so. Needs a Windows machine or Wine.
status: open

### DW-25: Key names on other keyboard layouts are unchecked

origin: gds-code-review of story 1.1, 2026-11-20 (Edge Case Hunter, inferred)
location: game/watch/core/input_actions.gd, `key_name()`
owner: the story that first draws key names on screen
severity: low
reason: `key_name()` prints `OS.get_keycode_string()` of the layout's label for a physical key. Where that label is a symbol or `KEY_NONE` (the number row on AZERTY, some display servers), the name may be empty or a word such as "Ampersand". On Xvfb with a US layout all 27 actions gave good names. Fall back to the physical key's name when the label is `KEY_NONE` or empty, and try at least one non-US layout.
status: open

## Deferred from: code review of 1-2-the-span-exists-and-is-drawn-to-the-count.md (2026-11-20)

### DW-26: The determinism tests cannot fail on inputs or the generator

origin: gds-code-review of story 1.2, 2026-11-20 (Blind Hunter)
location: game/tests/watch/test_night_sim.gd and test_bot_nights.gd; `NightSim.checksum()`
owner: the first story whose rule rolls `sim.rng` (was story 1.3, which closed the input half)
severity: medium
reason: `checksum()` hashes the tick, the generator's state and the part counts, and no rule reads `rng`, `move_wish`, `yaw`, `pitch` or `commands` yet. "Same seed and inputs, same checksum" therefore passes with any inputs, and "a different seed gives a different rng state" only shows that seeding differs. Once the warden walks, add a check that different inputs give a different checksum and that a roll changes the events.
status: open (narrowed)
resolution: story 1.3, 2026-11-21, in part. The warden walks and `checksum()` hashes its position; `test_night_sim.gd` checks that the same seed with different move wishes gives different checksums and the same wishes the same one. The code review of story 1.3 added `yaw` and `pitch` to the hash, with a test, so the input half is whole. Still open: "a roll changes the events" (no rule rolls `sim.rng` yet); owner: the first story whose rule rolls.

### DW-27: A view test changes part counts outside the tick

origin: gds-code-review of story 1.2, 2026-11-20 (Acceptance Auditor, Blind Hunter)
location: game/tests/watch/test_span_view.gd, the reconcile checks (lines 85 to 94)
owner: story 1.4, which adds the strip command
severity: low
reason: The test calls `SpanRules.move_parts()` directly and then checks that the view follows on the next tick. The testing rule is a `StartState`, then only commands and ticks. No command can change a count until story 1.4; replace the direct call with a strip command then.
status: done 2026-11-21
resolution: story 1.4. `_test_reconcile_follows_state` starts from a `StartState` (section 1 at 5, the warden on it) and drives the counts with strip, rail-strip and re-lay commands and ticks; the view checks are the same. The old last check, "the rail is back", is dropped: no rule puts a rope back on a rail yet (re-hanging is epic 4), and keeping it would need the direct ledger call this item removes.

### DW-28: The trace line has no side, and its "who" is only the event id

origin: gds-code-review of story 1.2, 2026-11-20 (Acceptance Auditor, Blind Hunter)
location: game/watch/debug/trace.gd, `line()`; game/tests/watch/test_trace.gd
owner: the first story that emits an event with a side or an actor (story 1.4 at the latest)
severity: low
reason: The story's Dev Notes give "where" as `s3 L` and "who" as `grappler#3` or `warden`. The trace prints `s3` and the event's `id`, which is right for `NIGHT_STARTED`, the only kind that exists. An event with a section and no id prints the section in the "who" column, and a kind name over 17 characters breaks the columns. The test pins today's format and has to change with it.
status: done 2026-11-21
resolution: story 1.4. `NightTrace.line()` names `warden` as who for the hands' six kinds, followed by the action (`strip_plank`); where is `s3`, plus ` L` or ` R` for a rail action; a refusal ends with its reason. Every kind name fits the 17-wide column (a test checks the longest). `NIGHT_STARTED`'s line is unchanged.

### DW-29: `EYE_HEIGHT` is in `SpanGeometry`, and AD-67 puts it in `WardenConstants`

origin: gds-code-review of story 1.2, 2026-11-20 (Acceptance Auditor)
location: game/watch/sim/span_geometry.gd, line 45
owner: story 1.3, which adds the warden
severity: low
reason: The code follows the story's decision D2; the architecture (AD-67) says `WardenConstants.EYE_HEIGHT` gives the eye for `LookRules` and the camera. Move the constant when `WardenConstants` is created, and point the night camera at it.
status: done 2026-11-21
resolution: story 1.3. `EYE_HEIGHT` moved to `WardenConstants`; the warden's camera uses it; its check is in `test_warden.gd`.

### DW-30: `Main`'s launch branches have no test

origin: gds-code-review of story 1.2, 2026-11-20 (Blind Hunter)
location: game/watch/main.gd, `_ready()`
owner: the next story that changes `Main` (story 1.3 makes the night a first-person screen)
severity: medium
reason: The "--show wins over --start", unknown-show and no-debug branches each raise a warning, and a smoke run fails on any warning, so CI runs only the clean paths. Inverting "--show wins", or opening the night on an unknown show, would pass every check. Move the choice of screen into a function a test can call, or add smoke runs that expect one named warning.
status: done 2026-11-21
resolution: story 1.3. The choice of screen is `Main.choose()`; `tests/watch/test_main_flow.gd` covers the conflict, unknown-show, no-debug and list branches.

### DW-31: Far sections cannot be read from the landing

origin: M1 of story 1.2, re-judged 2026-11-21 (Sonlm chose to move it)
location: game/watch/sim/span_geometry.gd (D2's gray-box sizes); game/watch/night/span_view.gd
owner: story 1.3, its walk check (where D2's sizes are tuned by eye)
severity: medium
reason: From the landing (eye 1.6 m, looking along a 30 m span), sections 20 to 25 m away are seen nearly edge-on: at 4, 1 and 0 planks they are a stack of thin lines that cannot be told apart at a glance. The piers are now 2 m deep, so every gap reads black, but that does not fix the angle. In story 1.3, check whether walking up to a section is enough to read it. If not, levers are plank and gap sizes, more contrast between planks and the void, or a cue other than the gaps. Also check that a 2 m pier still looks like a pier in the fog.
update: gds-dev-story for story 2.7, 2026-12-22. "Within roughly 10 m" was judged in the plain light. Since story 2.7 the night is dim (Sonlm's choice): planks are lit only within the 4 m of the lantern (measured on a frame: the deck at 85 of 255 at 3 m and at the dim night's 24 from 4 m on), and beyond it they are faint shapes. M13 (can you see a gap before you reach it?) and M14 (`walk_close`: how far ahead can a section with missing planks be told?) of story 2.7 put the new reading to Sonlm. This entry stays done: none of story 2.7's cues is meant to be read from beyond the light, so none needs a far cue of its own (the story's criterion 6).
update: gds-dev-story for story 2.8, 2026-12-22. This entry stays done. The tally board is the first thing on the bridge that says something worth knowing far away, and it has the far cue the resolution asks for: the count of the toll's rings says which wave it is, and the board is read up close. Measured on 1080p frames (Forward+ on llvmpipe, not seen by a person): four strokes, and a group of five and one, stand apart from the landing, from the middle of section 6 (8 to 9 px wide) and from the middle of section 5 (3 px); from the middle of section 4 a stroke is 1 to 2 px wide and they are apart only on an enlarged frame.
status: done 2026-11-21 (decided by Sonlm)
resolution: Sonlm looked at `--show=walk_close` on the laptop's real GPU: missing planks read on the sections near the warden and not on the far ones. Sonlm accepted that as it is: planks are read within roughly 10 m, the warden walks closer to check, and nothing is changed to make far sections readable (fog in epic 7 hides them anyway; DW-32 carries the fog check). Any later story that needs the span's state from further away must give its own cue, not lean on the planks. History: reopened the same day by the code review of story 1.3, with this note: The code review could not confirm the reading below from the one llvmpipe frame: sections 5, 4 and 3 are clear, but past about 10 m section 2 (1 plank) and section 1 (8 planks) could not be told apart with confidence. Sonlm judges `--show=walk_close` in M1; if it does not read, the levers are the ones in "reason". The fog check moved to DW-32. What story 1.3 did: (M2, `--show=walk_close`, Xvfb on llvmpipe, not a real GPU). From mid-span, sections 4 and 3 read, but section 2 (1 plank, 12.5 to 17.5 m ahead) did not: any gap more than about 10 m ahead looks down onto the far pier's face, which was gray. Sonlm chose variant B from rendered options: both piers dark (`SpanView.PIER_COLOR` 0.12); D2's sizes unchanged. Re-rendered: 5, 4 and 1 read apart. Not checked: how a 2 m pier looks in fog (no fog until epic 7).

### DW-32: How the dark 2 m piers look in fog is not checked

origin: gds-code-review of story 1.3, 2026-11-21 (Acceptance Auditor); carried over from DW-31
location: game/watch/night/span_view.gd (`PIER_COLOR` 0.12, piers 2 m deep)
owner: epic 7, the story that adds the fog
severity: low
reason: DW-31 asked "check that a 2 m pier still looks like a pier in the fog" and was closed without it, as there is no fog yet. Story 1.3 then darkened both piers from 0.5 to 0.12 gray so far gaps read black. When fog exists, check from the landing and from mid-span that the piers still read as piers and that far gaps still read as gaps.
status: open

### DW-33: A click that refocuses the window reaches the hands

origin: gds-code-review of story 1.3, 2026-11-21 (Edge Case Hunter)
location: game/watch/night/warden.gd, `_unhandled_input`
owner: epic 5, the focus-loss pause
severity: low
reason: After alt-tab the mouse mode is still captured, so the click that gives the window its focus back is not the "take the mouse back" click and passes through unhandled. Harmless in story 1.3 (nothing reads `watch_hammer`); from story 1.4 it is a hammer press the player did not mean. The focus-loss pause of epic 5 is where it is settled.
status: open
note (story 1.4, 2026-11-21): from this story such a click is a real `HAMMER` press: at a deck within 2 m it starts a strip (cancelled when the button comes up, 2 s before it could complete), and anywhere else it is a `REFUSED` (`NO_ACTION_HERE`). No part moves unless the button stays down for 2 s.

### DW-34: A hold made impossible by the span changing under it has no test through the tick

origin: dev-story of story 1.4, 2026-11-21 (Known gap, story 1.4 T1.2 AC 5)
location: game/watch/sim/hold_rules.gd, `tick()` (the `HandRules.check()` cancel branch); game/tests/watch/test_hands.gd
owner: story 1.5, the first rule that can change the span under a running hold (a section falling)
severity: medium
reason: `HoldRules.tick()` cancels a hold whose action `HandRules.check()` no longer allows on its own target (AD-67). Nothing in story 1.4 can change the span under a hold (one action at a time; nothing else moves parts), so that branch is reached only by its pure `check()` test, and deleting it fails no test. Story 1.5 adds a strip hold on a section that falls and checks the `HOLD_CANCELLED` on the tick after it falls (corrected at closing: the fall is step 7 of tick F and `HoldRules` is step 2, so the cancel is on F + 1, as the architecture says). (The unreached side branch of `NightSim.refuse()`, first noted here, is DW-37: it has another owner.)
status: done 2026-11-22
resolution: Story 1.5. A strip, a rail-strip and a re-lay hold on a section that falls on tick F are cancelled on F + 1 with no part moved, also a strip that would have completed on F + 1 (test_hands.gd, `_test_dw34_*`; the overload bot path reaches it too). With the `check()` cancel removed from `HoldRules.tick()`, those tests fail.

### DW-35: D3 can hand the warden on to a neighbouring section that was already bare

origin: dev-story of story 1.4, 2026-11-21
location: game/watch/sim/warden_rules.gd, `walk()` and `held_by_bare()`
owner: story 1.6, which replaces D3 with edging toward the town (GD-68)
severity: low
reason: D3 (Sonlm, 2026-11-21) lets every bare section under the feet or a clearance probe count as floor while the warden cannot stand. If the section next to the one that just went bare was already bare, a warden held near their shared edge may step onto that older bare section too. The rule does what D3 says; whether it should is left to story 1.6, which replaces D3. The bot paths never reach the case (no two neighbouring sections are bare in them), and test_bot_nights.gd's own arithmetic would flag it.
note (story 1.5, 2026-11-22): `held_by_bare()` now skips fallen sections (a fallen section has 0 planks too but is no floor), so D3 can never hand the warden on to a gap; a test in test_warden.gd checks it. The case above, an older bare section that has not fallen, is unchanged.
status: done 2026-11-22
resolution: story 1.6 removed D3 (`held_by_bare()` and its use in `walk()`), so the case can no longer happen. A warden whose last plank goes is on its side beam at once and edges toward the town (GD-68, `ConsequenceRules.warden_on_beams`); a warden beside a section that goes open steps back to 0.3 m from it (story 1.6 D3, `WardenRules.step_back()`); a run of open and fallen sections is crossed one section at a time.

## Deferred from: code review of 1-4-the-warden-strips-re-lays-carries-and-reads-the-forearm.md (2026-11-21)

### DW-36: A release that never arrives leaves a hold or the forearm with no button behind it

origin: gds-code-review of story 1.4, 2026-11-21 (Edge Case Hunter, Blind Hunter)
location: game/watch/night/night.gd, `_unhandled_input`; game/watch/night/warden.gd, `_unhandled_input` (`_swallow_release`)
owner: epic 5, the focus-loss pause (with DW-33)
severity: low
reason: The hands get press and release only as events. If a release is never delivered (the window loses focus while a button is held), a Hold-mode hold runs on and completes with nothing held, and a raised forearm stays up and blocks both hands until Tab is pressed and released. The same lost release leaves the warden's `_swallow_release` set after a "take the mouse back" click, so the next hammer release is swallowed and that strip completes after the player let go. Also: with the mouse freed by Esc (story 1.3 D2) only the left click is kept from the hands; right mouse, E and Tab still act. Whether the engine sends a release on focus loss was not checked. Movement is polled each tick, so it corrects itself; the hands do not. Epic 5's pause on focus loss should release every night button (or cancel the hold and lower the forearm) and clear `_swallow_release`.
status: open

### DW-37: The side branch of `NightSim.refuse()` is reached by nothing

origin: dev-story of story 1.4 (noted on DW-34); split off by gds-code-review of story 1.4, 2026-11-21 (Acceptance Auditor, Blind Hunter)
location: game/watch/sim/night_sim.gd, `refuse()` (a refused rail action names its side)
owner: epic 3, the first refusal of a rail action (a locked rail)
severity: low
reason: A rail is only a look target while it stands, so no rail action is refused at the press yet, and the branch that puts the side on a `REFUSED` event has no test: deleting it fails nothing. `refuse()` also fills section, id and side from the action, while its comment and `NightEvent` describe them by reason (`NO_ACTION_HERE` leaves them empty); the two agree for every refusal that can happen today. The story that adds a refusable rail action checks the side on its `REFUSED` event and settles which of the two decides the fields.
status: open

### DW-38: The view test no longer checks a rail coming back

origin: gds-code-review of story 1.4, 2026-11-21 (all three reviewers); the check was dropped when DW-27 closed
location: game/tests/watch/test_span_view.gd, `_test_reconcile_follows_state`; game/watch/night/section_view.gd (the branch that re-adds a rail)
owner: epic 4, the story that lets a rope be hung again
severity: low
reason: DW-27 made the view test move parts only through commands and ticks. No rule puts a rope back yet, so the check "the rail is back" was dropped, and `SectionView`'s re-add of a rail after it was taken off is run by no test. When a rule can re-hang a rope, add the check back, driven by that rule's command.
status: open

### DW-39: Changing Holds on the pause screen cancels a hold the pause had frozen

origin: gds-code-review of story 1.4, 2026-11-21 (found when the mode-change rule was checked against the planning documents)
location: game/watch/sim/hold_rules.gd, `_set_option()`; game-architecture.md, "Pause (AD-67)"; EXPERIENCE.md, Input Schemes ("Pause freezes a hold and does not cancel it")
owner: epic 5, the pause overlay (the Holds row itself is epic 8)
severity: low
reason: Since the code review of story 1.4 (Sonlm, 2026-11-21), a change of the Holds option cancels the running hold and lowers the forearm, so a mode always starts from idle hands. The architecture applies a Holds change made on the pause screen as `set_option()` on the first tick after resume, and EXPERIENCE.md says a pause freezes a hold and does not cancel it. The two meet in one case only: a player pauses during a hold, changes Holds, and resumes; that hold is then cancelled (no part moves, nothing is lost). No planning document states the old reading ("a mode change leaves the running hold as it is"); it was the story's own. When the pause overlay is built, confirm with Sonlm that this cancel is wanted, and say so in EXPERIENCE.md or the architecture.
status: done 2026-11-28
resolution: Decided in the gds-ux update of 2026-11-28 (UX-53): keep the cancel; EXPERIENCE.md, State Patterns, Pause, now names it as the one case where a pause leads to a cancel.

## Deferred from: Sonlm's play of story 1.4 (2026-11-21)

### DW-40: The strip and re-lay holds felt too slow in play

origin: Sonlm's M1 and M2 of story 1.4, 2026-11-21 ("shouldnt it be faster or even instant")
location: game/watch/sim/span_constants.gd (`STRIP_PLANK_S` 2 s, `STRIP_RAIL_S` 3 s, `RELAY_PLANK_S` 3 s); gdd.md, the costs table of Game Mechanics (GD-19)
owner: epic 5, the first played night with waves (and epic 4 story 1 for how a hold feels once the hands show it)
severity: medium
reason: Played with nothing attacking and nothing showing a hold, the three holds felt like waiting. Sonlm chose to keep the numbers for now (2026-11-21): they are GD-19's starting values, and the time is the cost that makes stripping a choice while the dead arrive. Judge them again once a hold has its own animation and sound and the night has threats. If they still feel slow, shorten them in the GDD and in `SpanConstants` together; the bot and the tests read the lengths from `sim.ticks`, so nothing else changes. Instant actions were offered and not chosen.
status: open

### DW-41: The temporary aim aid must go when the hands arrive

origin: Sonlm's M1 and M2 of story 1.4, 2026-11-21 ("i have to aim because i can't know if i am targetting it or not"); Sonlm chose a temporary aid the same day
location: game/watch/debug/aim_aid.gd; game/watch/debug/debug_tools.gd, `make_aim_aid()`; game/watch/main.gd, `_show_night()`; game/tests/watch/test_aim_aid.gd; game/WATCH.md
owner: epic 4 story 1 (the hands: ready pose, hold feedback, cancel, can't), and in any case before the first gate 2 build
severity: medium
reason: Until the hands show what a click will do (UX-5), a debug aid draws a centre dot over the night view: dim with nothing in reach, the word `deck` or `rail` for what is in reach, bright when a button would start a hold, and a ring for a hold's progress. It is on in every run that has the debug tools (the editor and playtest builds), so a playtest build would show it. EXPERIENCE.md allows nothing over the night view but the caption and the optional plain centre dot, and no bars or rings: the aid breaks that on purpose and must not reach a player. Remove the files and the call in `_show_night()` when epic 4 story 1 lands. The settings' plain centre dot (UX-5, epic 8) is a separate thing and is not built by this.
status: open

## Deferred from: dev-story of 1-5-sections-carry-weight-creak-groan-and-fall.md (2026-11-22)

### DW-42: Test weights are a count in SpanState; the architecture sketches them as the dead

origin: dev-story of story 1.5, 2026-11-22 (Dev Notes, decisions settled without a question)
location: game/watch/sim/span_state.gd (`_weights`, `_lifts`), start_state.gd (`weights`, `lifts`), span_rules.gd (`load_on()`, `take_lifts()`), consequence_rules.gd (`weights_fall()`); game-architecture.md, the test example (`start.weights[3] = 4`) and "a weight is a kind of `DeadState`"
owner: epic 3, when `DeadState` is whole (epic 2 brings the warnings' part, epic 3 the rest)
severity: low
reason: Story 1.5 stores test weights as a count per section, as the architecture's test example writes them, because `DeadState` does not exist yet. The architecture's other sketch makes a weight a kind of `DeadState`. When the dead arrive, decide whether test weights become dead of a "weight" kind (then `load_on()` sums one list, and `weights_fall()` folds into the dead's footing step) or stay a separate count for tests and show-me setups. Story 1.5's decision D1 lifts (`StartState.lifts`, `WEIGHT_LIFTED`) stand in for one of the dead walking off a section: fold them into the dead walking off then, and check that the bot path's `GROAN_STOPPED` coverage still has a path.
status: open

### DW-43: A plankless section with a weight on it falls by the general rule until story 1.6

origin: dev-story of story 1.5, 2026-11-22
location: game/watch/sim/span_rules.gd, `strength()` and `tick_loads()`; game/watch/sim/warden_rules.gd, `step_back()`
owner: story 1.6 (open sections and gaps)
severity: low
reason: In story 1.5 a section's strength is its planks only, so a section with no planks and a load of 1 groans and falls after 2 s (a test checks it). GDD Game Mechanics 2 gives an open section's side beams a load of 2: story 1.6 replaces this by adding the beams to `strength()` for an open section, and that test changes with it. Story 1.5's decision D2 (a warden beside a fallen section within 0.3 m steps straight back to 0.3 m from the gap, in the same tick) is the precedent for a warden beside a section that goes open, if 1.6 needs one; 1.6's edging replaces story 1.4's D3, which `step_back()` deliberately leaves alone (it moves the feet only when a probe is over a fallen section).
note (code review of story 1.5, 2026-11-22): in `game/tests/watch/test_bot_nights.gd`, `_each_tick` drops a held bare section once it has fallen. No bot path yet bares a section that later falls, so removing that clause changes no run: it is a guard, not a proven check. When story 1.6's paths bare sections that can then fall, undo it once to see a run fail.
status: done 2026-11-22
resolution: story 1.6. `SpanRules.strength()` is `SpanConstants.SIDE_BEAM_LOAD` (2) for an open section (decision D4); test_span.gd's L4 (1 weight: nothing; 2: a creak; 3: a groan and a fall on tick 120) replaces the old "bare section with a weight falls" test, and L5 pins that taking the last plank can stop a groan. The step back now covers open sections too (D3). The note's `_held` clause is gone with `_held` itself: test_bot_nights.gd no longer keeps D3's held sections, and its own arithmetic instead records each edging and crossing from its `_STARTED` event (the beams path bares a section that then falls under an edging warden, AC 10).

### DW-44: The creak's bow has not been judged on its own

origin: Sonlm's M1 and M2 of story 1.5, 2026-11-22
location: game/watch/night/section_view.gd (`CREAK_BOW` 0.05 m, `GROAN_BOW` 0.25 m)
owner: story 5.9, where the creak and the groan get their sounds (moved from epic 2 by Sonlm, 2026-11-28, gds-create-epics-and-stories)
severity: low
reason: Story 1.5's decision D4 bows a creaking deck 5 cm at mid-section (`CREAK_BOW` in `game/watch/night/section_view.gd`) until the creak has a sound. On a virtual display the creak moved the planks 5 to 7 pixels. In play on 2026-11-22 Sonlm reported "i can see it sag a bit" and "You can feel the fall is coming", without saying after which strip, so whether the creak alone can be seen is not known. When epic 2 gives the creak its sound, judge whether the bow is still needed and at what depth.
status: open

## Deferred from: Sonlm's play of story 1.6 (2026-11-22)

### DW-45: A newcomer may not understand sliding backward when the last plank goes

origin: Sonlm's M2 of story 1.6, 2026-11-22
location: game/watch/sim/consequence_rules.gd (`warden_on_beams`), game/watch/night/warden.gd (no view turn)
owner: story 5.9 (sound; moved from epic 2 by Sonlm, 2026-11-28), epic 4 story 1 (the hands), the dusk lesson (epic 5); judged at gate 2 with newcomers
severity: low
reason: GD-68 puts a warden whose last plank goes on its side beam at once, edging toward the town. Facing the far pier (the usual stance for stripping), that edging goes backward to the view. Sonlm: "It work. I slide backward. First time player might not understand." Sonlm chose (2026-11-22) to keep it as built, with no view turn (the view is the player's; the fall's catch stays the only turn), and to let the sound, the hands and the lesson explain it. Check at gate 2 whether newcomers read it. Second report, Sonlm's replay after the code review (2026-11-26): "Feels strange to new player. I already know what's going on so seems fine." Nothing changed.
status: open

### DW-46: A section with few planks looks like walking on air

origin: Sonlm's M2 of story 1.6, 2026-11-22
location: game/watch/night/section_view.gd (only the planks left are drawn); GDD Game Mechanics 2 (only a section with no planks cannot be stood on)
owner: epic 7 (the look); checked at gate 2
severity: low
reason: By the GDD a section can be stood on over its whole length while it has any plank, but the gray box draws only the planks left (one plank sits mid-section), so walking over a 1-plank section looks like walking on air. Sonlm: "i am at 1 plank and can still walk through still look rather strange like i am walking on air." Sonlm chose (2026-11-22) to keep the rule and leave it to the look (epic 7) to show what holds the warden up on a sparse section; no gray-box change now. If gate 2 newcomers are confused by it, put a gray-box frame (joists between the side beams) back to Sonlm as an option. Second report, Sonlm's replay after the code review (2026-11-26): "Also just 1 plank and i can walk on thin air seems strange." Offered the frame now, Sonlm chose again to keep the rule and leave it to epic 7.
status: open

### DW-47: Write the rope left across a gap into the GDD

origin: Sonlm's replay of M1 of story 1.6, 2026-11-22
location: GDD Game Mechanics 2 ("A fallen section is a 5 m gap ... The warden crosses hand over hand in 8 s"); game/watch/sim/span_geometry.gd (`gap_rope_points()`, `GAP_ROPE_*`), game/watch/sim/warden_constants.gd (`CROSS_HANG_DROP`)
owner: the next gds-gdd update run
severity: low
reason: The GDD says the warden crosses a gap hand over hand but not what along: everything on a fallen section falls. In play the crossing felt like "walking midair". Sonlm chose (2026-11-22) that one rope stays strung across a fallen section, on its centre line, and the warden hangs under it (feet 2.4 m down) and pulls along it. It is gray box and view only (no rule but the warden's crossing line reads it; the dead do not use it), but the GDD should say it, and say whether it is a rail rope or the bridge's own line, before epic 3 (Grapplers' hooks) and epic 7 (the look).
status: open

### DW-48: Idea: the warden strings a rope across a gap

origin: Sonlm, after the second replay of M1 of story 1.6, 2026-11-22
location: GDD Game Mechanics 2 (a fallen section) and Economy and Resources (rope); GD-19, GD-20
owner: a gds-gdd run after gate 2
severity: low
reason: Sonlm asked whether the warden should be able to attach a rope across a gap. It would be a new action spending rope, the scarcest resource ("Rope runs out first", GDD worked night), and a strung rope could become something Grapplers hook (GD-20). Since one rope already stays across every gap for free (DW-47), an attached rope must give something to be worth its cost (a faster crossing than 8 s, for example); the other way, removing the free rope so stringing one is the only way across, brings back the stranding the GDD ruled out. Sonlm chose (2026-11-22) to log it and decide after gate 2 shows whether rope and crossing time matter in play. Nothing is built for it.
status: open

## Deferred from: code review of 1-6-open-sections-and-gaps.md (2026-11-22)

### DW-49: An open section is stronger than one with a single plank, both ways

origin: story 1.6 decision D4 (Sonlm, 2026-11-22) and its code review, 2026-11-22
location: game/watch/sim/span_rules.gd (`strength()`), game/watch/sim/span_constants.gd (`SIDE_BEAM_LOAD`); GDD Game Mechanics 2, GD-19
owner: gate 2, with the dead on the beams (epic 3); a GDD change if it is judged wrong
severity: low
reason: By the GDD as written a section's strength is its planks, and an open section's side beams carry 2. So a section at 1 plank is weaker than one with none. D4 kept that and said it would be judged at gate 2; no item tracked it. Sonlm was shown one side when choosing: taking the last plank of a section groaning under 2 stops the groan (test L5). The code review measured the other side: re-laying one plank on an open section that carries 2 makes it groan and fall 2 s later with the plank, and a second re-lay (3 s) cannot save it (`test_hands.gd`, `_test_a_relay_onto_a_loaded_open_section_brings_it_down`). In epic 3 that load is the dead: repairing a section they are edging round drops it. The option declined at D4 was strength never below 2 (`max(planks, 2)`, a GD-19 change). Judge both sides at gate 2.
status: open

### DW-50: The warden's moves may feel slow

origin: Sonlm's replay of story 1.6 after its code review, 2026-11-26
location: game/watch/sim/warden_constants.gd (`WALK_SPEED` 3.5, `EDGE_S` 4.0, `CROSS_GAP_S` 8.0); GDD Game Mechanics 2, GD-19, decision log (finalize fix 5)
owner: gate 2 tuning (story 6.5), with the dead on the bridge (epic 3)
severity: low
reason: Sonlm on M1: "Also feels quite slow." Sonlm did not say which move. Walking a 5 m section takes 1.4 s, edging an open section 4 s, crossing a gap 8 s. The 4 s and 8 s come from the validator's fix that let the warden cross at all (the dead take 12 s); no reason for those exact values is written down. Nothing races the warden until epic 3, so "slow" cannot be judged against a threat yet. Sonlm chose (2026-11-26) to keep all three as starting values and judge them at gate 2. Changing them touches the GDD, the epics' 240 and 480 tick criteria and the tests.
status: open

## Deferred from: dev-story of 1-7-the-overhead-read-out.md (2026-11-26)

### DW-51: The typeface's licence must ship with every build that carries the font

origin: story 1.7 (the typeface is bundled), 2026-11-26
location: game/fonts/ (`cormorant_garamond.ttf`, `OFL.txt`, `CREDITS.md`); game/export_presets.cfg; epic 2 (the playtest presets), epic 8 (the public presets; story 8.6, credits and disclosure)
owner: the story that adds the playtest presets (epic 2), then story 8.6
severity: medium
reason: Cormorant Garamond is under the SIL Open Font License 1.1, which asks that the copyright notice and the licence go with every copy of the font. `OFL.txt` is not a Godot resource, so no preset exports it unless it is in the preset's `include_filter`. The game has no presets of its own yet. When the playtest presets are made (epic 2) and the public ones (epic 8), add `fonts/OFL.txt` to each one's include filter, and name the typeface, its designer and its licence in the credits (story 8.6). The ear test's two presets export all resources and so carry the `.ttf` from now on; they are closed and were not edited (one of the ear test's tests counts their filter line). The font file's own metadata holds the copyright and the licence text, and the ear test builds are private. Decide at epic 2 whether that is enough for them or whether they are rebuilt with the licence beside them.
status: open
decided: 2026-11-28 (gds-create-epics-and-stories, Sonlm chose the recommended option): the ear test's private builds are left as they are; the font's own metadata carries its licence. Still owed: `OFL.txt` in the playtest presets (story 2.11) and the public presets and credits (story 8.6).

### DW-52: `DESIGN.md`'s span-section does not say what story 1.7 settled

origin: story 1.7 decisions D2, D3 and D4 (Sonlm, 2026-11-26)
location: _bmad-output/planning-artifacts/ux-designs/ux-3d_game-2026-11-19/DESIGN.md (Components, span-section; Typography); EXPERIENCE.md (span-section, UX-8)
owner: the `gds-ux` update of DW-5
severity: low
reason: Four things the read-out does are in the story and the code but not in the UX documents. (1) D2: a fallen section in the planning view is a dashed outline (`#8d8982` since option C; `dim` when the story was built) that keeps its section number and has no strength (`DESIGN.md` says "a dashed outline only", and only of the dawn view). (2) D3: a rail's line stops 0.15 m short of each end of its section, so each joint shows as a break in both rail lines; the mock draws six squares apart, which the real geometry does not allow. (3) D4: the words FAR PIER and TOWN stand at the two ends in the `label` style, in `ink` since option C (`muted` when the story was built), turned to read upward; `DESIGN.md` names no mark for the ends. (4) The section number's type style is `label`, and both `label` and `number` use lining figures (`number` tabular as well): `DESIGN.md` gives the number's colour but no style, and asks for lining figures only "wherever numbers stack or change". Also not written there: an open section reads 2 (story 1.6 D4, DW-49), and a rail's line lies just outside the deck's edge, since a dashed line over the plank ends cannot be told from them (`dim` over `plank` when the story was built; since option C the dashes and the planks have the same colour). The colours and sizes of this screen are those of DW-54 (Sonlm's option C, 2026-11-27): where this item and DW-54 differ, DW-54 is the later, and the old values must not be written into `DESIGN.md` (code review of story 1.7, 2026-11-27).
status: done 2026-11-28
resolution: Written into DESIGN.md (span-section, span-end, Typography) by the gds-ux update of 2026-11-28, with option C's colours and sizes as DW-54 settled them.

### DW-53: Text is on whole screen pixels only at 720p, 1080p, 1440p and 4K windows

origin: dev-story of story 1.7, measured on the read-out's frames; Sonlm's choice, 2026-11-26
location: game/watch/screens/watch_theme.gd (`even_px()`), game/watch/planning/planning.gd (`_fit()`); architecture AD-69 (the 1280×720 canvas, `canvas_items` stretch)
owner: epic 5 (the title, the settings and the window join the theme), with the look test of epic 7
severity: low
reason: Godot draws each control from a whole canvas pixel. The canvas is 1280×720, so in a 1920×1080 window (1.5 times) a label on an odd canvas pixel is drawn from half a screen pixel and its glyphs are blurred by that half pixel: in the read-out's 1080p frame the steepest step between neighbouring pixels of the strength digits was about 105 of 214, against about 200 at 720p. Sonlm chose to place every hand-placed label on an even canvas pixel (`WatchTheme.even_px()`), which is a whole screen pixel at 1.5, 2 and 3 times the canvas; after it the 1080p digits measure about 200. (2026-11-27: with the larger text of Sonlm's M1 the digits were soft top to bottom again; what has to be on the even pixel is the text's baseline, the label's top plus the font's ascent, so the rule is now `WatchTheme.sharp_px()`.) It does not help a window that is not one of those sizes (1366×768 is 1.067 times), and it does not reach labels placed by containers (the title today, most of epic 5's screens). When epic 5 builds those screens, check their text in a 1080p window the same way, and decide whether a general answer is wanted (for example a fractional-scale-aware snap, or turning the viewport's control snapping off and snapping to screen pixels in one place).
status: open

## Deferred from: Sonlm's look at story 1.7 (2026-11-27)

### DW-54: DESIGN.md's sizes and planning colours were too small and too dim on Sonlm's laptop

origin: Sonlm's M1 of story 1.7, 2026-11-27 ("The section is quite hard to read"; asked which part: all four, the section numbers, the strengths, the planks and the end words; asked why: both too small and too dim; with the window maximised or full screen)
location: _bmad-output/planning-artifacts/ux-designs/ux-3d_game-2026-11-19/DESIGN.md (Colors; Typography; Components, span-section); game/watch/screens/watch_theme.gd; game/watch/sim/span_geometry.gd (`PLAN_RAIL_WIDTH`, `PLAN_DASH_WIDTH`); _bmad-output/game-architecture.md (AD-69); game/tests/watch/test_watch_theme.gd
owner: the `gds-ux` update of DW-5, before epic 5's first screen (story 5.1, the planning view; 5.8, title, pause, key card and settings)
severity: medium
reason: The read-out was built to `DESIGN.md`: strengths 48 px and labels 28 px at 1080p, planks `#55534f`, rails `#8d8982`, dashed lines `#5f5d59`, section numbers in `muted`. On Sonlm's laptop, with the window filling the screen, every part was hard to read. Shown three versions rendered at 1080p (as built; brighter; brighter and larger), Sonlm chose the third. The read-out now uses: strengths 72 px (a size `DESIGN.md` does not have), section numbers and end words 40 px (`value`'s size) in `ink`, planks `#8d8982`, standing rails `#ddd6c8`, dashed lines `#8d8982`, a rail line 0.2 m wide and a dashed line 0.1 m (0.12 and 0.05 before). That settles this one screen and leaves `DESIGN.md` wrong about it. Still to decide, for every other screen: whether the whole type scale grows by the same step (the `label` floor of 28 px is used for tray entries, ledger labels and key names; `body` is 32 px), whether `muted` and `dim` are too dim for text anywhere, and what the tray's counts look like beside a 72 px strength. Planks and dashed lines now share a colour, and `plank` and `muted` share a value; the UX update should name them. Sonlm's laptop screen (its size and resolution) is not recorded: ask before choosing sizes. Not yet judged by Sonlm in the game itself: only the rendered pictures. Also out of step (code review of story 1.7, 2026-11-27): AD-69 says "A test checks every theme size against its token", and 72 px is no token of `DESIGN.md`, so `test_watch_theme.gd` checks the `number` style against the number written out. When the type scale is settled, give that size a token (or change the size) and bring AD-69's sentence and the test back into step.
status: done 2026-11-28
resolution: gds-ux update of 2026-11-28. Sonlm's laptop is 1920x1080 (13 to 14 inch). Five screens were rendered at three scales and captured at 1920x1080 (UX folder, mockups/type-scale/); Sonlm chose B (UX-42: floor 42 px, body 42, value 48, heading 60, title 108, number 72; every size divisible by 3) and all text ink or brighter, with dim retired (UX-43). Option C's planning colours are now DESIGN.md tokens (plank #8d8982, rail #ddd6c8, missing marks muted). Not yet in the code: label 42 (the theme has 40), the label gap from the rail line, AD-69's 720p column and the token test: DW-58. Chosen from pictures; not yet judged in the game.
retro-input: epic 1 retrospective, 2026-11-27. Sonlm's laptop screen is 13 to 14 inch (Sonlm's answer; the resolution is still not recorded). Option C was accepted to close epic 1; the final sizes and colours are settled here.


## Deferred from: code review of 1-7-the-overhead-read-out.md (2026-11-27)

### DW-55: The planning screen's fit looks at the canvas width only

origin: code review of story 1.7, 2026-11-27 (Blind Hunter and Edge Case Hunter)
location: game/watch/planning/planning.gd (`_fit()`); game/tests/watch/test_planning.gd
owner: story 5.1 (the planning view), which lays this screen out again
severity: low
reason: `_fit()` sizes the camera so that the span fills the canvas width less the room at each end, and never asks whether the deck and its two rows of labels fit the height. Worked out from the fit's own numbers (room 76 px, deck 5 m across, a gap of 11 px, a number 33 px and a strength 59 px high, a safe margin of 32 px): 2 sections at 1280×720 put a strength's box at y 712, past the margin at 688; 1 section draws a deck taller than the canvas; 4 sections fit up to a canvas of about 3.1:1 and the one night's 6 sections up to about 4.5:1. Planning opens in two ways today, `--start=planning` and `--show=readout`, and both build the one night's 6 sections (the 4-section def is the tests'); a canvas of 4.5:1 is wider than a 32:9 screen. So nothing shows today. When story 5.1 adds the tray, the why-line and the bell, the fit has to take the height into account anyway: fit to the smaller of the two scales, and add cases for a short span and a very wide canvas.
status: open

### DW-56: The label gap is measured from the deck's edge, under the rail's line

origin: code review of story 1.7, 2026-11-27 (Blind Hunter)
location: game/watch/planning/planning.gd (`_fit()`); game/watch/sim/span_geometry.gd (`PLAN_RAIL_WIDTH`)
owner: the `gds-ux` update of DW-5, with DW-54
severity: low
reason: A section's number stands `spacing.2` (11 canvas px) above the deck's edge and its strength the same below it. The rail's line lies outside that edge, and option C made it 0.2 m wide (0.12 before): at 1280×720 with 6 sections that is 7.5 px of the 11, so 3.5 px are left between the line and a label's box; at 1706×720, under 1 px; with 4 sections the line reaches the boxes. These are the labels' boxes, worked out from the fit's numbers; how near the glyphs themselves come to the line was not measured on a frame. This is how the pictures were drawn that Sonlm chose option C from. Whether the gap should be measured from the line's outer edge is a matter of the look: decide it with DW-54's sizes, and if it changes, the literal places in `test_planning.gd` change with it.
status: done 2026-11-28
resolution: Decided in the gds-ux update of 2026-11-28 (UX-45): the gap is measured from the rail line's outer edge. The code and test_planning.gd follow in story 5.1 (DW-58).

### DW-57: `SpanView.show_span()` is not ready for a span that changes between calls

origin: code review of story 1.7, 2026-11-27 (Edge Case Hunter and Blind Hunter)
location: game/watch/night/span_view.gd (`show_span()`, `on_tick()`); game/watch/night/section_view.gd (`_show_plan()`, `_clear()`)
owner: the first story that shows a changing span through `show_span()` (story 5.1; the result and dawn screens after it)
severity: low
reason: Story 1.7 added `show_span()` as the way in for a screen with no night running, and planning calls it once. Three cases of a later call are not handled. (1) A span with another section count: the view keeps the sections it built, draws the first of them and says nothing. (2) A section shown fallen and later shown standing (no case is known yet that would do it): `_gone` is never reset, so the outline stays and the planks are not drawn again; the night look has the same limit, by design, since nothing stands a fallen section up at night. (3) A plan-look view added as a night consumer would run the night's fall on `SECTION_FELL`, with the plan's shapes dropping for 1.5 s under the new outline. Nothing reaches any of them today. When a story first calls `show_span()` more than once, give each case a rule and a test (a setup problem for another count; the outline dropped when a section stands again; no fall in the plan look).
status: open


## Deferred from: the gds-ux update of 2026-11-28

### DW-58: The read-out's code is behind DESIGN.md in three places

origin: gds-ux update, 2026-11-28 (UX-42, UX-45)
location: game/watch/screens/watch_theme.gd (`LABEL_PX`, `SPACING_2_PX`); game/watch/planning/planning.gd (`_fit()`); game/tests/watch/test_watch_theme.gd; game/tests/watch/test_planning.gd; _bmad-output/game-architecture.md (AD-69); _bmad-output/project-context.md (typeface and theme rule)
owner: story 5.1 (the planning view), which lays this screen out again with the three-line tray (UX-44), DW-55 and DW-57
severity: low
reason: DESIGN.md now holds option C as tokens, so `number` 72 px is a token again and AD-69's "a test checks every theme size against its token" can hold. Three things are still out of step. (1) `label` is 42 px in DESIGN.md and 40 in the theme (28 and 27 canvas px). (2) `spacing.2` is 18 px in DESIGN.md and 16 in the theme, and the gap is measured from the deck's edge where UX-45 measures it from the rail line's outer edge. (3) AD-69 still lists the old 720p column (69, 37, 32, 29, 27, 21, 19; captions 24, 29, 37); the new one is 72, 40, 48, 40, 32, 32, 28, 28, 28. Each change moves the read-out's labels, so the literal places in test_planning.gd change with them, and the label's baseline must be re-checked for sharpness at 1080p (WatchTheme.sharp_px()). Change the theme, the fit and the tests together, put test_watch_theme.gd back to checking every size against its token, update AD-69's sentence, and drop project-context.md's "differs from DESIGN.md on purpose". The theme's comments also still describe the old DESIGN.md values (number 48, label 28, plank #55534f, `dim`, MUTED as "small labels", canvas_px()'s example column); correct them with the code. Scale B and option C were both chosen from pictures: when story 5.1 has built the screen, Sonlm judges it in the game on the laptop (window filling the screen), and that check is recorded as done or not.
status: open

### DW-59: GDD and architecture wording from the UX update of 2026-11-28

origin: gds-ux update, 2026-11-28 (EXPERIENCE.md, GDD impacts, "From the update of 2026-11-28")
location: _bmad-output/planning-artifacts/gdds/gdd-3d_game-2026-11-19/gdd.md (Session shape, dusk lesson; Controls and Input; Mechanics 9; Win/Loss Conditions; Art Style, the comfort sentence at about line 740; the settings list); _bmad-output/game-architecture.md (Project Context, comfort limits, about line 97)
owner: the next gds-gdd update run, with DW-47; the architecture lines with DW-58; the epics part with DW-20 and DW-22 (gds-create-epics-and-stories)
severity: low
reason: The UX update decided or recorded rules that the GDD does not have yet: the check screen's line, one wrong answer and its opening state (UX-46, UX-48, UX-49); the lesson cue in Cues everywhere (UX-47); the edging and crossing trigger and input lock (story 1.6 D1, GD-68); the warden's forced moves are single cuts with one forced turn at the catch (stories 1.5 and 1.6), which narrows "full-view changes are slow fades only" in the GDD and in the architecture's comfort limits; E's ready poses (UX-50); the wound's limits (UX-52); the lost-night input guard (UX-54); dawn's 4 s silence (UX-57); no Text size and the Resolution list (UX-56, UX-60); UX-53, UX-55, UX-64 and UX-65. EXPERIENCE.md lists each with its GDD section. The architecture also gets: losing focus in planning and at dawn opens the pause screen too (EXPERIENCE.md, State Patterns, Pause), beside AD-51 and AD-67. **And `epics.md`** (draft 0.8) cites none of UX-42 to UX-66: add each to the decision list of the story that builds it (epic 4 stories 1, 4 and 10: UX-50, UX-51, UX-52; story 5.1: UX-44, UX-45, UX-55, UX-63; 5.6: UX-57, UX-62; 5.7: UX-54; 5.8: UX-47's switch, UX-49 to UX-65's settings and check-screen rules, UX-56, UX-60, UX-61, UX-64, UX-65; 5.12: UX-42, UX-43, UX-66 in place of UX-34's floors). That can be done by gds-create-epics-and-stories when it writes epics 2 to 5 in full (DW-20, DW-22).
status: open
progress-2026-11-28: the epics part is done. gds-create-epics-and-stories cited UX-42 to UX-66 in epics.md: epic 2's stories carry UX-42, UX-43, UX-46 to UX-49 and UX-65, and the one-line stories 4.1, 4.4, 4.10, 5.1, 5.6, 5.7, 5.8 and 5.12 carry the rest as listed above. Still owed: the GDD wording (next gds-gdd run) and the architecture lines (with DW-58).

### DW-60: A brushed movement key ends a long hold

origin: UX review finding M12, decided in the gds-ux update of 2026-11-28 (UX-51)
location: game/watch/sim/hand_constants.gd (`HOLD_MOVE_LIMIT`); game/watch/sim/hold_rules.gd; GDD Controls and Input ("cancelled by moving more than 0.5 m")
owner: epic 4 story 4 (the building holds), judged in play by Sonlm
severity: low
reason: A hold cancels when the warden moves more than 0.5 m. At 3.5 m/s a 0.14 s brush of W covers that, so a stray key can end a 12 s build. Sonlm chose to judge it in play once building holds exist. If a brush ends builds, the first fix to try is a short time a movement key must be held before it counts (about 0.3 s was suggested), which is a GDD change; DW-40's hold lengths are judged at the same time.
status: open

## Deferred from: gds-create-epics-and-stories for epic 2 (2026-11-28)

### DW-61: The GDD says the early listen tests four cries at once; it does not

origin: elicitation on epic 2's written stories (challenge from a critical view), 2026-11-28
location: _bmad-output/planning-artifacts/gdds/gdd-3d_game-2026-11-19/gdd.md, Assumptions (rows 1 and 2)
owner: the next gds-gdd update run, with DW-47 and DW-59
severity: low
reason: The Assumptions table says assumption 2 ("a player can tell 4 cries apart when they sound at once") and assumption 1 (several cries, a walking player, ambience) are tested at the early listen. The early listen is the lesson and the listening round, which play one cry at a time (GD-46). Story 2.12's write-up says which assumptions it tested. The table should say that assumption 2 rests on gate 2's night log, or the early listen should gain a crowded part; that is a GDD choice for Sonlm.
status: open

### DW-62: GDD and architecture wording owed from epic 2's stories

origin: gds-create-epics-and-stories for epic 2, 2026-11-28
location: _bmad-output/planning-artifacts/gdds/gdd-3d_game-2026-11-19/gdd.md (Core Gameplay Loop, dusk lesson; Game Mechanics 1 and 8; Success Metrics, the listening round and the early listen); _bmad-output/game-architecture.md (Built when; the sound-and-cue table's `CueRules.is_shown`; AD-18)
owner: the next gds-gdd update run (with DW-47, DW-59, DW-61); the architecture lines with DW-58
severity: low
reason: Epic 2's stories settled rules the documents do not yet say. GDD: GD-71 to GD-77 (the lesson's playing and places, the round's draw and start, the place mark, facing judged flat and at 4 s, a warning waiting into a lull, the lesson lines, the 80% mark over both sets of trials), and the round's length (about 4 minutes, not "about 5"). Architecture: `CueRules.is_shown` takes a fourth input, the lesson's cue state (story 2.7); AD-18's fallback mirrors every placed sound across the listener's own forward line in one shared function, not across the span's centre line in `CryMix` only (story 2.2); `CueRules.is_shown`'s new input is named `lesson_cue`; the town gate's light is built in epic 2 (story 2.7), not epic 4; the early listen runs from the editor with `--log`, so "the early listen needs a build" no longer holds, though the playtest presets are still built in epic 2; a `NightDef` holds its wave length and lull (story 2.5). Added by gds-dev-story for story 2.2 (2026-12-02), all architecture unless marked: AD-18 is proven by measurement (`game/tools/measure_watch_stereo.gd`, run by CI: the swap is exact and mono gives two equal channels) and its fallback is not built, so the Decision Summary's "the sound itself is unverified", the record "AD-18 is unproven" and the validation row "Whether `pan_pullout` −1 swaps the channels cleanly" no longer hold, and the fallback wording above is moot unless the tool ever fails; `Main` owns quitting (`Main.leave()`: free the screens, 0.3 s of real time, quit), a row for AD-51's table of engine state; `--frames=N` joins AD-31's launch switches, and unlike the others it is in every build; `DeadRules` emits `CRY_STARTED` for a warning's cry, with the slot `VoiceRules` gave, where the Audio Architecture names the voice allocator as the emitter; the System Location Mapping gains `sim/voice_state.gd`, `sim/voice_constants.gd`, `sim/warning_start.gd` and `sim/dead_constants.gd`, and `tools/measure_watch_stereo.gd`; the Event System's `level` and `dead_kind` stay plain `int` (−1 for none) for good, not "until the enum arrives"; the per-kind rule scripts of the dead arrive in story 2.4, and until then one `dead_rules.gd` holds all three kinds; `NightTypes.Pier` joins the shared enums; `NightSim` has `checksum_values()`, which `checksum()` hashes; `DebugTools.prepare_night()` is a new call `Main` makes on the debug tools for every night; the measurement tool's cases are ordered so that nothing is measured after a `Below` cry on the other side (the cave's echo reads on the far channel). `epics.md`: story 2.3's first criterion (the cry's place, `SpanGeometry.cry_place()` on a 6-section and a 4-section def) is met by story 2.2, so 2.3 adds only the distance loss; `cry_rooms` has its three places ahead of the warden and not at one distance (the rail and the deck 5 m on along the span, the far pier's edge 7.5 m). Added by gds-code-review for story 2.2 (2026-12-03). GDD, Game Mechanics 1 (direction; it needs a GD number): within 2 m of flat distance of the point straight over or under a cry, its side and its rear shadow fade together, in a straight line, to none at that point; beyond 2 m nothing changes (Sonlm chose it from options on 2026-12-03, after a measurement: the engine pans by the flat direction only, so a shriek overhead was in one ear alone, 80 dB between the channels, 0.1 m beside the point under it, and a sob from the town pier flipped ears 6 cm either side of the spot a night starts on; `SoundConstants.CRY_NEAR_FADE` 2.0 m is a starting value to tune by ear, and M4 of story 2.2 is Sonlm's listen for it). Architecture: AD-6's "the engine only pans" gains "and `CryMix` narrows that panning near the point over or under a cry (the player's `panning_strength`)"; `CryMix.Mix` has a fourth value, `pan_strength`; the trace prints one line that is not an event, `GAME_LEFT sounding=N`, when the game leaves (`Main.leave()` asks the debug tools for it under `--trace`, AD-29); `Main.leave()` sets a paused tree running again, which the pause overlay of epic 5 (story 5.8) must keep in mind; CI's cry step runs with the engine's `--fixed-fps 60` so that a frame is a tick. Sonlm also confirmed (D4 of story 2.2 had made it Sonlm's call) that AD-18's fallback stays unbuilt after the stereo tool's first run failed on its own case order. Added by gds-dev-story for story 2.3 (2026-12-03). Architecture, Audio Architecture: `CryMix.mix()` is given the cry's place along the span as its own input beside the source position (`source_along_z`, the world z of `SpanGeometry.cry_along()`; a nest's place is in its pier, and its distance is counted to its pier's end of the span); `CryMix.distance_db()` is the one function for the distance loss, which the warning's other sounds use too (R2; the rope in story 2.4); `CryAudio` keeps one along per cry slot, written at the `CRY_STARTED`. GDD, Game Mechanics 1: "up to 15 dB at 25 m" means that from the landing's centre (32 m from the far pier's end) a cry of section 1 and the far pier's nest are on the cap and equally quiet, while a cry of section 2, which comes from its middle, is 24.5 m along and 14.7 dB down (corrected by gds-code-review for story 2.3, 2026-12-03: this entry said "section 1 and most of section 2", which holds only from the landing's town half); a nest's distance is counted to its pier's end of the span, also for a warden on the landing behind that end (Sonlm, 2026-12-03, from options at the code review of story 2.3: kept as built; measured, the town pier's sob is 1.2 dB down on the spot a night starts on, straight over the nest, 2.2 dB down at the landing's town edge and 0 dB at the span's town end facing the town; declined: no loss while on the landing, and deferring until a setup plays a town-pier sob); the distance loss applies in every night, the show-me nights of story 2.2 included (Sonlm, 2026-12-03, when story 2.3 was written), and is not part of the near fade. `epics.md`, story 2.3: its first criterion was met by story 2.2; the manual check's three whispers are 5.7, 11.7 and 15.0 dB down, so its steps are 6.0 and 3.3 dB (section 1 is past the cap from the landing). Added by gds-dev-story for story 2.4 (2026-12-07). Architecture, the dead: the fourth kind is `DeadKind.RETURNER` (the one who keeps coming back; its warning's length is the Grappler's own number); a warning's later sounds are one table in `DeadRules` (`warning_sounds()`), emitted in step 6 from the countdown (the ticks run are the length less the ticks left; nothing is stored for it), and the per-kind rule scripts arrive in epic 3 with the phases after the warning, not in story 2.4 as story 2.2's record said; a `match` on a kind names all four with no default arm, and the return the parser asks for after it gives a value no kind has (no level, an empty id or sound, 0 ticks, no sounds), which a test fails on (no level since the code review of story 2.4: `level_of()` gave `BELOW` there before). Architecture, Event System: `SOUNDED` (a sound of a warning that is not a cry: `t, dead_id, dead_kind, level, section, side, along, sound`; no slot); a later cry is a `CRY_STARTED` from step 6. Novel Pattern 2: for a sound that is not a level's cry the clips column is `<folder>/<what>` (`<what>_<n>.wav`, or `placeholder_<what>_<n>.wav` while a stand-in); `WatchSoundLibrary` loads those clips and their gains (`sound.placeholder_mixed` is its own code); a `StartState` entry can ask for a warning's first cry only (`WarningStart.with_first_cry_only()`, a base fact in the checksum). Architecture, Audio: `CryAudio` chooses a clip by the event's sound, not by the level (the tune is a cry of the level below with its own clips); `SfxAudio` sets its players up as cry players and applies the distance loss and the near fade, and no rear shadow; every played folder under `audio/watch/` has its own `loudness.json`, measured against the cries' target plus the sound's `SoundConstants.SOUND_LEVEL_LU`, and the tool measures dry sounds before the cries and level-bus sounds after them. GDD, Game Mechanics 1: the straining rope is as loud as a cry at the same distance (Sonlm, 2026-12-03) and has no rear shadow (behind the warden it is up to 2 dB louder against its whisper than ahead); the nest's gaps are 3.3 s falling by a fifth each time (198, 158, 119, 79, 40 and 0 ticks between clips; the sobs start 0, 456, 872, 1249, 1586, 1884 and 2142 ticks in). `epics.md`, story 2.4: the rope's clip is `bridge/placeholder_strain_1.wav` and the tune's `tune/placeholder_phrase_1.wav`; the three older cry setups keep single cries (`first_cry_only`). **From story 2.5 (2026-12-10):** GDD, Game Mechanics 1: the limit of four is counted in places, and a Diver's two shrieks overlap for 0.6 s in its one place; a place freed by a warning's end can be taken on the next tick, not the same one; the wind's 23 LU are held at its loudest 3 s, so it sits 26 LU under a near cry over its loop. Architecture, Data: `NightDef` holds `wave_s`, `lull_from_s` and a timetable of `TimetableEntry`; the one night's entries arrive in story 5.2. Event System: `WARNING_HELD` and its fields (`t, dead_kind, level, section, side, along`; no `dead_id`). The dead: every warning starts through `WaveRules.tick()`, a `StartState`'s too; `WaveState` (`held`, `gap_left`); the fault `voice.no_slot` is gone, and `wave.bad_timetable` is new. Novel Pattern 2: the wind's row and its cue (`fog_drifts`, `PHYSICAL`). Audio: `AmbienceAudio` plays on a plain player, built as `setup(sounds)` (it has nothing to report, so it takes no fault list); `SoundSetup.configure_unplaced_player()`; the loudness tool measures an unplaced sound on a plain player, and a looped clip over one loop and at its loudest 3 s. Testing: the test runner waits 0.3 s before it quits. `epics.md`, story 2.5: the order and places of `four_warnings` (a Grappler under the left rail of section 2, a Diver over section 5, a nest in the far pier, the returner under the right rail of section 5, a Grappler under the right rail of section 2; due 0.5, 1.0, 1.5, 2.0 and 3.0 s into each 50 s round); the seven older listening setups play no wind until their speaker listens are in.
review: code review of story 2.5, 2026-12-11, two wordings more. (1) GDD, Game Mechanics 1, the ambience rule: "the quietest cry" counts the tune too (Sonlm, 2026-12-11: the returner's cry holds a cry's place and counts for the four-cry limit, so the wind's floor is judged against it as well); story 2.5's "Wording owed" line on the 23 LU should say so. (2) GDD, Game Mechanics 1, the spacing: the 1.5 s gap spaces the beginnings of warnings only. A running warning's later sounds follow its own score and can fall beside another warning's beginning: with four starts back to back (T, T + 90, T + 180, T + 270) a Grappler's or the returner's rope (T + 258) sounds 12 ticks before the fourth start, and a Diver's second shriek (T + 222) 42 ticks after one start and 48 before the next. Whether that hides a beginning is what M1 of story 2.5 judges (`--show=four_warnings`, whose text names the rope at 4.8 s and the second shriek at 5.7 s); if it does, the rule to change is this one.
review of story 2.6: code review, 2026-12-17, three wordings more. (1) GD-74 says "within 45°" and "within 1.5 m of it". Story 2.6's D4 reads the first as the angle itself counted and the second as under 1.5 m, so exactly 1.5 m is not near; the code and a test at exactly 1.5 m hold that. The GDD's wording should say which each "within" means (no player can tell the difference: it is for the next reader of the rule). (2) The recording sheet's direction: the three level calls are shouted across the bridge, and the three lesson lines are said firm and calm, to someone standing beside you (Sonlm, 2026-12-17: "Calm, as the sheet says"). Story 5.10 (the lines' final wording) and epic 6 (the final voice) start from that. (3) `DESIGN.md`, Elevation, Halo: the 3 px edge is an `outline_size` of 8 at the caption's size in Godot 4.7.2, by measurement; the engine's size is not a pixel width and not a straight line (12 drew 5.7 px), so the caption-large size of story 5.8 and the soft halo of DW-21 are each measured on a frame.
story 2.6: gds-dev-story for story 2.6, 2026-12-16, wording owed. (1) GDD, Game Mechanics 8: the ally's voice comes from the town pier, as loud as a near cry at any distance (Sonlm, 2026-12-16); a call is dropped on the 240th tick after it was due if it has not started by then; a call can start after its warning has ended; the wave a warning belongs to is the wave running when it starts; when the cue mode changes during a warning, the marks still to come use the new mode and no warning is called twice; a second line starts no sooner than 0.3 s after the last caption went. (2) GDD, GD-74: the point faced is the flat place of the cry (for a nest its pier's centre, not the span's end); exactly 45 degrees counts. (3) Architecture: `NightDef.ally_calls`; `StartState.lines`; `AllyState`; `ALLY_CALLED` and `ALLY_CALL_DROPPED` and their fields; `sim.cue_mode` and `NightTypes.CueMode`; `LookRules.faces()`; `WaveRules.wave_of()`; `SfxAudio` plays the ally's line at `SpanGeometry.ally_place()` with no distance loss (`SoundConstants.NO_DISTANCE_LOSS_BUSES`), and the wound of epic 4 must leave it out although it has a place (AD-17's wording: "every sound that has a place"); the clips column of an ally row is `ally/<line id>` and the files carry `_<n>` (`placeholder_ally_below_1.wav`; Novel Pattern 2's example row and "Game Assets" say `ally/below` and `placeholder_<line id>.wav`); `caption.gd`'s class is `NightCaption`; the rule's own name for "the ally is free" is `AllyRules.is_free()` (`free()` is Object's). (4) `epics.md`, story 2.6: the file names; `ally_calls` has six waves of 30 s, not four of story 2.5's 50 s; every older setup has the ally (Sonlm, 2026-12-16); the forearm was moved 3 cm up. (5) `DESIGN.md` / `EXPERIENCE.md`: the forearm's place was moved to clear the caption's band, measured for `caption-large`; the engine draws a Label's `outline_size` as an edge a quarter as wide on each side (measured on 1080p frames), so the halo's solid 3 px outline is an `outline_size` of 8 on the canvas. (6) For story 5.8: the Field of view setting must run the forearm's band test (`test_hands_view.gd`) over its whole range, since a narrower view draws the forearm larger; the Caption size setting must keep each line under 60% of the view at `caption-large` (measured in the story's trial: the widest line is 660 of 768 canvas px). (7) The trim tool levels each recording to -18 dBFS RMS over its sounding part, where the story's D15 says "over what is left": a line with a pause in it would otherwise come out louder.
story 2.7: gds-dev-story for story 2.7, 2026-12-22, wording owed. (1) GDD, Game Mechanics 1 and 6: exactly 4 m from the lantern is lit (the code allows a tenth of a millimetre for single-precision places); the gate's light is the last section and the landing from rail to rail; the point judged for a pier is the span's end at that pier; a cue shows for as long as the warning runs, the quiet between a nest's sobs included; the flame leans to the nearest cry by flat distance, the lower id at a tie, and stands straight under 1 cm; the gate's light does not make a flame lean; the returner's rope sways for its whole warning, the straining rope's 1.7 s too; two of the dead at one rail sway; the gray-box night is dim (Sonlm, 2026-12-22). (2) Architecture: `CueRules.show()` returns hidden, shown or self-lit and `is_shown()` wraps it; `pointers()` and `CuePointer`; `LightRules`' five functions; `NightDef.carried_lantern`; `DeadState.lesson_cue` and `WarningStart.with_lesson_cue()`; `NightTypes.CueShow` and `LessonCue`; step 10 has nothing to tick until epic 4; `landing_view.gd` begins in story 2.7 with the gate and its lamp; `watch/content/tune_beats.gd`; the caption asks `CueRules`. (3) `epics.md`, story 2.7: three setups where it names one; the stand-ins and the gate; the ten listening setups run in Ears only; story 2.9's question on whether a revealed cry pulls the flame from beyond the light. (4) `EXPERIENCE.md`: where the gray-box lantern sits and that it is clear of the caption band. (5) For epic 3 and 4 to say: while the warden climbs up or crosses a gap the feet are 1.4 or 2.4 m under the deck, and the drawn light hangs 1.15 m over the feet, so the pool leaves the deck though the rule, which is flat, still calls it lit.
review of story 2.7: code review, 2026-12-22, wording more. (1) GDD, the cue modes, and the architecture's sound-and-cue table (`POINTER`: "In the light; also in the dark, self-lit, in Cues everywhere"): in Everywhere a pointer is self-lit in the light too (Sonlm, 2026-12-22: shaded, it went from 107 of 255 to about 26 where the lantern's light begins). `epics.md`, story 2.7, already says "everywhere (self-lit) in Everywhere". (2) GDD, Game Mechanics 1 and 6: the flame leans to the side of the view its cry is on; for a cry straight ahead or behind it looks upright; for a cry in the town pier it points to the gate, where the dust falls, while what is lit and what is nearest are still judged at the span's end (Sonlm, 2026-12-22). (3) The swaying rope dies down over the last half second of the tune's warning (Sonlm, 2026-12-22). (4) Architecture: `SpanGeometry.sign_point()`, `CuePointer.left`, `LanternView.sight_turn()`; `CueRules` and `LightRules` read the sound-and-cue table. (5) For story 2.9: in Ears only a `REVEALED` cry shows its sign and, inside the lantern's light, leans the flame, as criteria 2 and 4 of story 2.7 read; the lesson's text must not promise that Ears only shows nothing. (6) The gate's drawn light ends 0.4 m sooner beside the rails (z -4.60) than on the centre line, where it is sized; the rule counts section 6 from rail to rail.
story 2.8: gds-dev-story for story 2.8, 2026-12-22, wording owed. (1) GDD, Game Mechanics 1: the floor for the town bell is judged on the loudest 3 s of the longest toll, not on one stroke; the tally is chalked on the toll's last stroke; the ally's voice comes from the figure's head, beside the board. (2) GDD, the landing: "the bell" there is the warden's own; the town bell is not drawn. (3) Architecture: `BELL_STRUCK` (`t, sound, amount`: the stroke's number) and `TALLY_CHALKED` (`t, amount`: how many the board holds); `NightDef.tolled_waves`; `WaveRules.stroke_at()`, `tallies_at()`, `toll_problem()`; the fault `wave.bad_toll`; the `town_bell` row (`town/bell`, on `Town`, cue `tally_chalked`, `ALWAYS`); `SoundConstants.NO_DISTANCE_LOSS_BUSES` holds `Town`; `LandingView` is a consumer. (4) `epics.md`, story 2.8: `toll` has waves of 20 s, not story 2.5's 50 s; the ten listening setups have no toll; the ally is drawn in this story.
Blender work, 2026-12-24, wording owed (GD-78, GD-79 in the decision log). (1) GDD, Game Mechanics 4, the row "Needs" of the swing-beam ("The beam hangs from it"), the controls ("placed by clicking the rail it will hang from") and Progression ("the one a swing-beam hangs from"): the beam is a log that hangs from a frame of its own and is tied back at the chosen rail. (2) GDD, Game Mechanics 4, the trapdoor: all planks drop flat and hang on its two ropes from the far edge. (3) `EXPERIENCE.md` (span-section, UX-9) and `DESIGN.md` (rig-mark: "a solid bar along the rail it hangs from"): the same words; the mark itself still fits.
Blender work, 2026-12-24, wording owed (GD-80 to GD-85 in the decision log). (1) GDD, Game Mechanics 5 and 6 and the list of models: the looks of bell, flask, wedge, crack, ally and arms; the lantern has a door on its left side. (2) GDD Controls and `EXPERIENCE.md` (ready poses): the lantern hangs from a strap at the right wrist while the right hand works. (3) `EXPERIENCE.md`, UX-36: where the warden stands at the flask.
status: open

## Deferred from: gds-dev-story for story 2.1 (2026-11-28)

### DW-63: Quitting while a sound plays logs a leak; a cry in a smoke run would fail CI

origin: story 2.1, found when the cry gallery's first smoke run failed (2026-11-28)
location: tools/ci.sh (`smoke()`, `--quit-after 120`, `BAD_LINES`); game/watch/main.gd; game/watch/debug/show/cry_gallery.gd; from story 2.2, game/watch/sound/cry_audio.gd
owner: story 2.2 (the first story that plays a cry in a night), before its show-me setups are written
severity: medium
reason: Godot 4.7.2 prints `WARNING: 2 ObjectDB instances were leaked at exit` and `ERROR: 1 resources still in use at exit` when the game quits while an `AudioStreamPlayer3D` is sounding. The audio server drops a stopped stream only on a later frame, and `--quit-after` (and a closed window) gives it none. Measured on the gallery, headless: 8 to 10 runs of 10 printed the lines when a clip was sounding at the quit, and stopping the player in `_exit_tree()` with a wait of up to 250 ms changed nothing. CI fails a smoke run on any such line (AD-28). Story 2.1 avoids it for the gallery only: the page opens on 1.5 s of quiet, and CI's 120 headless frames (6.9 ms each, about 0.85 s) end inside it. A night that plays a cry in its first 120 frames would fail CI at random, and so would a show-me setup made to put Sonlm straight into a cry. Ways out, to choose in story 2.2: (a) `Main` owns quitting: it frees the screen, lets three frames pass and then quits, and CI ends its smoke runs through that path with a debug launch switch instead of `--quit-after`; (b) show-me setups keep their first cry later than CI's frames, as the gallery does (fragile); (c) CI ignores exactly these two lines (it would then also miss a real leaked node, which AD-51's check relies on). For a player the lines are only noise in the editor's output after closing the window mid-cry. Code review of story 2.1 (2026-11-29; Blind Hunter and Edge Case Hunter): the gallery's own way round is the fragile one of (b). Its first quiet is 1.5 s on the clock and CI counts 120 frames, so on a machine busy enough that the 120 frames take more than 1.5 s (12.5 ms a frame; 6.9 ms was measured on an idle one) the first clip sounds at the quit and the commit fails at random. Not seen in any run so far. Whatever story 2.2 chooses must cover the gallery too. gds-create-story for story 2.2 (2026-12-02): trialled in a scratch copy of `game/`. Frames do not hold (after freeing the screen, 10, 8, 9, 6 and 1 runs of 10 still leaked with 0, 1, 2, 3 and 5 frames; stopping the player and 10 frames, 1 of 10); real time does (50 ms: 9 of 20 leaked with 8 busy loops running; 100, 200, 300 and 500 ms: 0 of 20 each). Sonlm chose way (a): `Main.leave()` frees the screen, waits 0.3 s of real time and quits; the window's close request goes the same way; CI's smoke runs of the game end through a new `--frames=N` switch, and one of them plays a cry. The story file holds the numbers (D1, "Trial results"). Open until story 2.2 is built. gds-dev-story for story 2.2 (2026-12-02): built as chosen, in the commit "Story 2.2: The ear test's cry rules work for a walking, turning listener" on `ear-test-prototype`. `Main.leave()` frees every screen, waits `EngineGlobals.QUIET_BEFORE_QUIT_S` (0.3 s of real time) and quits; `--frames=N` leaves after N drawn frames; a close request leaves the same way (`auto_accept_quit` false while `Main` is in the tree). `tools/ci.sh` ends every smoke run of the game with `--frames=120` under `timeout 120` (`smoke_game()`), and one step runs `--show=cry_turn --trace --frames=240` and must see a `CRY_STARTED` line. Measured in scratch copies of `game/` with the gallery's opening quiet taken out, so a clip sounds at the end of every run: `--frames=60`, 0 runs of 20 logged a leak line; the engine's `--quit-after 60`, 19 of 20; a close request sent on frame 60 with no `--frames`, 0 of 20, each run ending by itself with exit 0; the same with `auto_accept_quit` left `true` (the control), 9 of 10. The gallery's 1.5 s of quiet stays (its tests pin it) and no longer hides anything. Not proven: a real window's close button (the close request was sent by script, headless); Sonlm's closing of the window after M1 of story 2.2 is the last proof. Code review of story 2.2 (2026-12-03): CI's cry step could not fail when no cry sounded (its one check was the sim's `CRY_STARTED` line). It now runs `--fixed-fps 60 -- --frames=90 --show=cry_turn --trace --seed=1` and also asks for the new `GAME_LEFT sounding=N` line with N of 1 or more. Proven red in scratch copies: with `CryAudio` not registered the line reads `sounding=0`; with `leave()` quitting at once, 19 of 20 runs logged the leak lines (17 of 20 with the old 240 plain frames). `leave()` also opens no screen after it, counts its quiet from the first frame after the one it was called on, keeps the first call's exit code and sets a paused tree running again; the loudness tool now waits the same 0.3 s before it quits.
status: done (2026-12-02, story 2.2; its code review's fixes 2026-12-03)

## Deferred from: code review of 2-1-cries-recut-and-remeasured (2026-11-29)

### DW-64: Every game sound but the cries would be imported in Godot's lossy default

origin: code review of story 2.1 (Acceptance Auditor), 2026-11-29; Sonlm chose "uncompressed, cries only"
location: game/audio/watch/ (each sound's `.wav.import`, `compress/mode`); game/project.godot (`[importer_defaults]`, which sets only `force/mono`); game/tests/watch/test_watch_cry_library.gd (`_test_real_clip_format`, the cries' check)
owner: the first story of epic 2 that adds a game sound that is not a cry (its gds-create-story run puts the choice to Sonlm as options, per kind of sound)
severity: low
reason: Godot 4.7.2 imports a `.wav` as Quite OK Audio (`compress/mode=2`) unless told otherwise. Measured on the 13 cry clips on 2026-11-29: the format's error is 24.4 to 44.8 dB under a clip, and above 16 kHz it adds up to 19.7 dB of noise. No document had chosen it. The cry clips are now imported uncompressed and a test holds that. The ally's lines (Sonlm's own recordings), the stand-in sounds, the ambience, the tune and the hands' sounds will each arrive with the default unless their story decides: uncompressed costs about 5 times the size (a 4.3 s mono clip is 379 KB against 77 KB), which matters for a long ambience loop and little for a short line. Options when it comes up: uncompressed per kind of sound, with a test like the cries'; or the project's import default changed for every `.wav` (the ear test's clips keep their committed setting); or the default kept for a kind where it is judged by ear to be clean. Wording owed with it: the uncompressed rule for the cry clips is in `project-context.md` (Platform & Build Rules) and `game/WATCH.md` only; the architecture's Game Assets section (`_bmad-output/game-architecture.md`) does not say how a sound is imported, and has no AD-n for it. It goes in with DW-58's architecture lines. Answered for the first four sounds that are not cries (Sonlm, 2026-12-03, when story 2.4 was written; built by its gds-dev-story, 2026-12-07): the four stand-ins (`tune/placeholder_phrase_1.wav`, `bridge/placeholder_strain_1.wav`, `town/placeholder_bell_1.wav`, `ambience/placeholder_wind_1.wav`) are imported uncompressed, `compress/mode=0`, as the cries are (declined: uncompressed but for the wind; Godot's default for all four). Together they are 2.6 MB on disk, the 20 s wind 1.76 MB of it. `test_watch_sound_library.gd` holds `FORMAT_16_BITS`, mono and 44,100 Hz for all four. The item stays open for every sound that arrives later (the ally lines of story 2.6, the real recordings of story 5.9, the hands' sounds): each still chooses when it arrives.
status: open

## Deferred from: the compare page of story 2.1 (2026-11-29)

### DW-65: The compare page reads the ear test's clips and must go once M1 and M2 are answered

origin: Sonlm, 2026-11-29, after the code review of story 2.1 ("Can't you put M1 into M2 as well"): M1's "before" was only on commit `39d5ff8`, and Sonlm's clone holds the newest commit
location: game/watch/debug/show/cry_gallery.gd (`before`, `BEFORE_ROOT`, `BEFORE_TABLE_PATH`, `before_library()`, `playlist()`, the `before`/`after` word and the compare first line); game/watch/debug/show/cries_before_loudness.json; game/watch/debug/show/show_setups.gd (`CRY_COMPARE` and its row); game/watch/debug/debug_tools.gd (`make_gallery()`'s second argument); game/watch/main.gd (`_show_gallery(show_name)`); the compare cases of game/tests/watch/test_cry_gallery.gd, test_show_setups.gd and test_main_flow.gd; game/WATCH.md ("the compare page"); _bmad-output/project-context.md (the one exception to "the game uses nothing from the ear test")
owner: whoever records Sonlm's answer to M1 and M2 of story 2.1 (the same commit that sets the story to done); at the latest, before any build that leaves the ear test out or goes to a playtester
decided: Sonlm, 2026-12-10, the listens being answered that day (story 2.1's Completion Notes): story 2.1 is set to done and the compare page taken out in one commit, after story 2.4's code review, so that the review's diff holds story 2.4 alone
severity: low
reason: `--show=cry_compare` plays each of the game's 13 cry clips after the clip of the same name from `game/audio/cries/`, the ear test's folder, which holds byte for byte what the game played at `39d5ff8`. That breaks "the game uses nothing from the ear test" (AD-39) in debug code, on purpose and for one use: Sonlm's two listens. It also reverses the option declined in story 2.1's D14 ("the gallery playing each re-cut clip beside the ear test's old cut"); Sonlm asked for it on 2026-11-29. Once the listens are answered nothing needs it. In a build without the ear test's folder the page still opens and plays the game's clips alone (`0 CRY CLIPS BEFORE · 13 AFTER`), so nothing breaks if it is forgotten, but the exception would stay in the rules for no reason. The "before" gains are a copied table that no tool measures again: if the game's buses change (story 2.2 onward), the before clips would no longer be at equal loudness with the after clips, and the page would mislead. `game-architecture.md` still says "nothing of it used by the game" (its summary, AD-12 and boundary 3) and is left as it is, because the exception is meant to be gone before that wording matters; if the page is kept for any reason, the architecture needs the exception written in.
done: 2026-12-10, in the commit that sets story 2.1 to done, after story 2.4's code review. Taken out: `ShowSetups.CRY_COMPARE` and its row; in `cry_gallery.gd` the second library and everything that served it; `cries_before_loudness.json`; `make_gallery()`'s second argument and `Main._show_gallery()`'s; the compare cases of the three test files; the guide's section and the exception in `project-context.md`. `--show=list` prints 19 setups, and a test holds that no setup is named `cry_compare`. `game-architecture.md` was never given the exception, so it needs no change.
status: done 2026-12-10

## Deferred from: gds-create-story for story 2.2 (2026-12-02)

### DW-66: In mono, a cry at the side is 3 dB quieter than the same cry ahead

origin: the trial run while writing story 2.2 (scratch scripts in a copy of `game/`, Godot 4.7.2 headless, 2026-12-02)
location: game/watch/sound/sound_constants.gd and sound_setup.gd (Master's `AudioEffectStereoEnhance`, from story 2.2); game/tools/measure_watch_stereo.gd (from story 2.2); _bmad-output/planning-artifacts/gdds/gdd-3d_game-2026-11-19/gdd.md (Game Mechanics 1, "Equal at equal distance"; the Mono sound setting)
owner: story 8.12 (the Mono sound setting), whose gds-create-story run puts it to Sonlm as options; sooner if a newcomer at the early listen (2.12) or gate 2 plays on one speaker or one earbud
severity: low
reason: Mono sound is one effect on Master with `pan_pullout` 0 (AD-18): each channel becomes the middle of left and right. The engine pans a cry square to one side onto that channel alone, so the fold halves it. Measured on one cry clip through a plain bus: straight ahead, -21.95 dB on each channel in stereo and in mono; square to the left, -18.94 dB on the left alone in stereo and -24.96 dB on each channel in mono, which is 3.0 dB under the same cry ahead (45 degrees off: 0.7 dB under). In stereo the two places carry the same power. So in mono a cry gets quieter as the warden turns side-on to it and louder as they face it or turn their back, by up to 3 dB: one section's distance is 3 dB (GD-56), so a side-on cry would read as a section farther. Nothing in the GDD says how loud a side cry should be in mono; "equal at equal distance" is measured straight ahead. Options when the setting is built: leave it (turning to face a cry makes it louder, which may even help find it); lift a cry by up to 3 dB toward the side while Mono is on (a term in `CryMix`, from the flat angle); or fold in another way than the stereo effect. Story 2.2 changes nothing: it builds the effect and measures that mono gives two equal channels.
update: gds-dev-story for story 2.6, 2026-12-16. The same holds for the ally's voice since that story: it is a placed sound (from the landing; Sonlm, 2026-12-16), so with the warden side-on to the town it is 3 dB quieter in mono than with the warden facing the town or the far pier. Story 8.12 puts it to Sonlm with the cries.
status: open

## Deferred from: code review of 2-3-cries-from-places-and-distance (2026-12-03)

### DW-67: No test draws the warden's node at a place between two ticks

origin: gds-code-review for story 2.3, 2026-12-03 (the Acceptance Auditor, on AC 3; checked by a grep of the tests and one scratch run)
location: game/watch/night/warden.gd (`_process()`: `position = _blend.value(Engine.get_physics_interpolation_fraction())`); game/tests/watch/test_warden_node.gd (reads the blend's two ends, `value(0.0)` and `value(1.0)`, never the node after a frame); game/tests/watch/test_cry_audio.gd (`_test_the_night_mixes_from_its_camera`); tools/ci.sh
owner: the story that next changes the warden's node or what follows its camera (story 2.4's rope follows the same distance rule; epic 5's pause overlay stops the frames); at the latest the epic 2 retrospective, which decides whether the scratch run below becomes a CI step
severity: low
reason: While the tests run, the engine's blend fraction is 1.0 (printed in story 2.3), so a `TickBlend`'s value there is the sim's own place. `test_tick_blend.gd` holds the blend itself at fractions between 0 and 1, and `test_warden_node.gd` holds what the node pushes into it, but no test calls the node's `_process()` at such a fraction: a node drawn straight from the sim's place would pass every test, and the view would step 60 times a second on a faster screen. Everything that follows the camera rests on it, the distance loss of story 2.3 (AC 3, "through the `TickBlend`") included. It dates from story 1.3. Measured once in this review, in a real frame loop: a scratch `SceneTree` script that adds `res://watch/main.tscn` to the root and, after it, a node whose `_process()` prints the engine's fraction, the sim's z, the camera's z and each playing cry player's `volume_db` less its clip's gain; run as `godot --headless --fixed-fps 144 --path <copy of game> -s <script> -- --show=cry_rooms --seed=1 --frames=560` with `watch_move_forward` pressed from frame 100. On 447 of 487 frames the fraction was strictly between 0 and 1, on 297 the camera's z differed from the sim's (by up to 0.058 m, a tick's walk), and on all 487 the volume was the one for the camera's z to 0.000001 dB. The script was not kept (a session's scratch folder). Options when it is taken up: a tool in `game/tools/` run by CI at `--fixed-fps 144` (about 5 s; the stereo and loudness tools are the pattern, with a pure verdict function that a test holds); a way to hand `Warden` its fraction (a `Callable`, as the project swaps in clocks elsewhere) so a headless test can draw it at 0.5; or leave it to the rendered walks each story already makes. Added by gds-dev-story for story 2.4 (2026-12-07): `SfxAudio` (the straining rope) reads the same camera each drawn frame and has the same gap; `test_sfx_audio.gd` holds that the warden's node comes before it among the night's children and at no later process priority, and mixes from the camera where the camera and the sim's feet differ by two ticks, but again draws no place between two ticks. Measured once in a real frame loop, by a scratch `SceneTree` script outside the project that adds the real `Main` and prints, on every frame a rope's player is playing, the camera's z, the sim's feet z, the engine's fraction and the player's `volume_db` less its clip's gain: `godot --headless --fixed-fps 144 --path <copy of game> -s <script> -- --show=warning_grappler --seed=1 --frames=1100`, with `watch_move_forward` pressed from the tick after the rope's `SOUNDED` (288), so that the warden walks while the rope sounds. The player read as playing on 408 frames (ticks 289 to 458: with the Dummy audio driver a clip's end follows the clock, not the frames); the camera went from z -15.0 to z -24.8 (9.8 m, across the section's edge at along 10 on 199 of the frames, and past the rope's own place at z -22.5); on 374 frames the fraction was strictly between 0 and 1 and on 406 the camera's z differed from the sim's (by up to 0.083 m); on all 408 the volume was the one for the camera's z (0.6 dB per metre) to 0.000001 dB, and the greatest change from one frame to the next was 0.0146 dB (3.5 m/s at 144 frames a second). The script was not kept. A CI step, if the epic 2 retrospective asks for one, should cover both audio nodes.
review: code review of story 2.4, 2026-12-10 (both Acceptance Auditors). Two more things no test in the runner can hold, for the same decision. (1) "The mix is written before `play()`" in `SfxAudio._start()` and in `CryAudio._start()` (story 2.2): swapped, the same values are on the player by the time anything in the runner reads them, because no sound time passes there; what is tested is the mix left out. A run in a real frame loop that reads the player's volume on the frame a clip starts could hold it. (2) The loudness tool's `_run()` (`game/tools/measure_watch_loudness.gd`): its pure parts have tests and CI's `--verify` runs the passing path on every commit, but which table file `--write` saves each gain to, and the failing exit, were run by hand once (story 2.4's Debug Log).
status: open

## Deferred from: gds-dev-story for story 2.4 (2026-12-07)

### DW-68: The playtest presets must include the three new loudness tables

origin: gds-dev-story for story 2.4, 2026-12-07
location: game/export_presets.cfg (the playtest presets' `include_filter`, when story 2.11 adds them); game/audio/watch/tune/loudness.json; game/audio/watch/bridge/loudness.json; game/watch/sound/watch_sound_library.gd
owner: story 2.11 (the playtest presets)
severity: low
reason: A JSON file read at runtime is not exported unless a preset's `include_filter` lists it. Since story 2.4 the game reads one `loudness.json` per folder of sounds that are not cries, beside the cries' own table: today `audio/watch/tune/loudness.json`, `audio/watch/bridge/loudness.json` and, since story 2.5, `audio/watch/ambience/loudness.json` (without it the wind plays at 0 dB, 29.2 dB too loud: louder than a cry), and one more for every folder that gains a played sound (the town bell in story 2.8). A playtest build without them starts with `sound.no_loudness_table` on its start page and plays the tune and the rope at 0 dB (11.8 dB and 0.8 dB too loud, as measured on 2026-12-07). Options when the presets are written: a pattern that takes every table (`audio/watch/*/loudness.json`), with a test that counts what it matches; or each file listed by name, with a test that compares the list with the folders `WatchSoundLibrary` reads.
update: gds-dev-story for story 2.6, 2026-12-16. One more table since that story: `audio/watch/ally/loudness.json`, for the ally's six lines (their gains are within 1 dB of 0 while they are the stand-in tones, so a build without it would play them near their level, but the missing table is a setup problem at start all the same). `game/audio/watch/ally/RECORDING.md` is not read by the game and must not be listed.
update: gds-dev-story for story 2.8, 2026-12-22. The fifth table beside the cries' own: `audio/watch/town/loudness.json`. Without it the town bell plays at 0 dB, 27.5 dB too loud: a toll would be louder than any cry.
status: open

### DW-69: The four stand-in sounds are to be replaced and measured again, and SfxAudio plays one clip per sound

origin: gds-dev-story for story 2.4, 2026-12-07
location: game/tools/make_watch_stand_ins.py; game/audio/watch/tune/, bridge/, town/, ambience/ (each `placeholder_*.wav`, its `.import`, `CREDITS.md`, and `loudness.json` in the first two); game/watch/sound/sfx_audio.gd (`_start()`: `clips[0]`)
owner: story 5.9 (the remaining sounds)
severity: low
reason: The tune's phrase, the straining rope, the town bell and the wind bed are synthesised stand-ins (no AI, no recording), each made by the script from one seed. When the real sounds arrive: take each stand-in out of the script's list and its file, `.import` and credits row out of its folder (the script refuses to write beside a real `.wav`, and the library reports `sound.placeholder_mixed` for `tune/` or `bridge/` once both files are imported; corrected at the code review of story 2.4, which found that it does not look into `town/` or `ambience/` or at files not yet imported: see the review line below); set each new clip's `.import` to the mode chosen for it (DW-64) and import again; then `measure_watch_loudness.gd -- --write` and `-- --verify`. The lengths the warnings assume must hold for the real clips too: the tune's phrase 258 ticks and the rope 102, give or take 1 (`test_watch_sound_library.gd`). `SfxAudio` plays a sound's first clip in file-name order: with several recordings of one sound it needs a choice of its own ("never the same clip twice running", as `CryAudio` has per sound), which is a few lines and a generator seeded from the night's seed. Not heard by anyone yet: what the stand-ins sound like is M1 to M4 of story 2.4 (the bell and the wind are played by nothing until stories 2.8 and 2.5). The stand-in script's same-bytes promise was checked on this machine only (its header did not pin numpy's version; since the code review of story 2.4 it pins 2.5.5, the version the committed files were checked with, and each clip's generator comes from a number kept in its own row, so taking one stand-in out of the list no longer changes the bytes of those after it: tried in a scratch copy with the tune's row out, the other three stayed the same bytes, where the script as committed in story 2.4 gave three different files).
review: code review of story 2.4, 2026-12-10 (both Edge Case Hunters, both Blind Hunters), for the story that brings the real recordings. `WatchSoundLibrary` is narrower than the cry library in four ways, all from story 2.4: it has no `sound.not_imported` (a `.wav` on the disk that Godot has not imported is not seen at all, where `WatchCryLibrary._discover_level()` reports it); a `.wav` in a row's folder that no row claims (`strain_2b.wav`, `Strain_2.wav`) is skipped with no problem line; the stand-in prefix is matched by case in `is_clip_of()` and without case in `_note_mixed()` and in the script's `real_sounds()`, so `Placeholder_strain_1.wav` is a stand-in to two of them and nobody's clip to the third; and it lists only the folders a row of `SoundCues` names, so `town/` is never looked into until the bell has its row (story 2.8; `ambience/` is read since story 2.5). Until then `test_project_setup.gd` holds all four folders from the disk, each `.wav` written out, so CI fails on any file the test does not name. Also: `measure_watch_loudness.gd`'s `measuring_order()` puts every sound on a level's bus after the below cries, which is right for the tune (through `Below`); a later sound on `Above` or `Inside` would be measured with the cave's echo in its window and belongs before the below cries, as the above and inside cries are. **What the real wind must keep (story 2.5, 2026-12-10):** it is measured on a plain player and played on one (`SoundSetup.configure_unplaced_player()`; a placed player is 3.0 dB quieter for the same clip); its loop is its import setting (`edit/loop_mode=2`: a new clip's `.import` is written without it, and `test_watch_sound_library.gd` fails until it loops), and its seam must be quiet (the stand-in's greatest step there is half the greatest elsewhere in the clip); the floor of 23 LU is held at its loudest 3 s, so a wind that swells more than the stand-in's 1.78 LU needs a lower `SOUND_LEVEL_LU` than −26, or `--verify` fails. The stand-in is one mono channel played in the centre; a stereo bed needs its own import setting (the project's default is `force/mono=true`) and a look at how the tool's two channels are summed. `AmbienceAudio` plays the first clip only, and has no fade in.
review: code review of story 2.5, 2026-12-11 (both Blind Hunters, the Edge Case Hunter on Claude Fable 5.2), for the real wind. Nothing in the game reports a bed that does not loop: `AmbienceAudio` starts it once, on `NIGHT_STARTED`, and a wind imported without `edit/loop_mode=2` would play once and stop with no setup problem and no fault. The two tests that hold the loop (`test_watch_sound_library.gd`, the wind's clip loops forward from frame 0 to 881999) name the stand-in's path. With the real wind: either the library reports a clip of an unplaced sound that does not loop as a setup problem, or the test walks every clip of the wind's row; and the loudness tool's own check stops a run on a loop that is not forward over the whole clip (a patch of the same review).
review: Sonlm's decision at the same review, 2026-12-11 (picked from options: "Count the tune now"; declined: both now, both with story 5.9). The loudness tool reads the wind's loudest 3 s by sliding the window in 1 s steps (`AMBIENCE_STEP_S`, story 2.5 D12). Measured in triage with 0.1 s steps: the stand-in's loudest 3 s read -14.28 LUFS at 0 dB, not -14.36, so its margin under the quietest cry is 24.04 LU, not 24.12; the tool's run for the wind alone took 1 min 34 s against 35 s (every window is filtered again). With the real wind: read the windows in 0.1 s steps (worked out once from the 100 ms blocks, so the run is not longer), and say so in D12's wording. The tune is counted among the cries for the floor since this review (`floor_cries()`); measure that line again with the real tune.
update: gds-dev-story for story 2.7, 2026-12-22. The real tune brings its own beats: the returner's rope sways on `TuneBeats.TICKS` (`game/watch/content/tune_beats.gd`: 0, 51, 93, 153 and 198 of a 258-tick phrase), read off the stand-in's `PHRASE_NOTES` in `make_watch_stand_ins.py`, and `test_tune_beats.gd` holds the two together. With the real recording: write its beats' ticks there, and change that test, which reads the script's line. A whole cycle of the sway is two beats, and none may take under 20 ticks (3 a second).
update: gds-dev-story for story 2.8, 2026-12-22, for the real bell. The stand-in is an octave up (`BELL_PRIME_HZ` 349.2, near F4; Sonlm picked it by ear over the deeper one), is played (`SfxAudio`, on `Town`) and measured, and `town/` is read by `WatchSoundLibrary` now that the bell has its row, so the review's line above about `town/` no longer holds. A real bell must pass the toll's floor: `--verify` lays its recording over itself six times, 1.5 s apart, and wants the loudest 3 s of that 23 LU under the quietest cry. How long a bell rings sets how far a toll is over one stroke (4.77 LU for the stand-in's 4 s), so a longer ring needs a lower `SOUND_LEVEL_LU` than −28.5. The tool slides the 3 s window in 1 s steps here too; in 0.1 s steps the stand-in's toll reads 0.16 LU louder (worked out offline on the clip), which would make its margin about 23.5. The tool reads the bell with its gain taken off (`lufs_at_gain()`), because the meter's own gate at −70 LUFS cuts the end of a ring that is played 27.5 dB down; any later sound that lies under the cries and ends is read the same way (`is_far_down()`).
status: open

### DW-70: After the tune, the tune's own cave echo is as loud as the rope that follows it

origin: gds-dev-story for story 2.4, 2026-12-07 (measured on renders of `--show=warning_tune`; not heard)
location: game/tools/make_watch_stand_ins.py (the tune's phrase: its last note holds to 0.2 s before the clip's end); game/watch/sound/sound_constants.gd (Below's reverb: room 1.0, wet 0.7, damping 0.15); game/watch/sim/dead_rules.gd (`warning_sounds()`: the rope starts when the first cry's clip ends)
owner: Sonlm's listen M4 of story 2.4 first (does the rope after the tune still read as a rope?); then story 5.9 (the real tune) or a gds-correct-course if the listen says it does not
severity: medium
reason: The straining rope starts on the tick the first cry's clip ends, dry, while the level below's cave still rings with that cry. Measured on a 60 fps render of `warning_tune` with `--seed=1` and on the same render with the ropes left out (RMS over the rope's 1.7 s, not LUFS): after a whisper, the cave's echo under the rope is -34.9 dBFS and the rope itself -26.4 dBFS, so the rope stands 8.5 dB over what is left of the whisper. After the tune, what is left of the tune over the same 1.7 s is -25.4 dBFS: 1.0 dB louder than the rope, and 2.6 dB louder than it in the left ear (the rail is on the left). The tune's stand-in is a sustained hum that holds its last note until 0.2 s before the clip ends, and a sustained low note fills the cave far more than a whisper does. Whether the rope after the tune still reads as a rope is M4, Sonlm's: nobody has heard it. Nothing was changed for it: the stand-in is as story 2.4's D13 describes it, and the rule that the rope follows the clip is the GDD's. Options if the listen says the rope is lost: let the stand-in's last note die away over its last second (a change to the script; then measure the tables again); ask the same of the real tune's recording in story 5.9 (a phrase that ends before its 4.3 s are up); start the returner's rope later or louder (a rule change: GDD and a new GD number); or accept it (the tune is the only warning of its kind, and its rope is not what tells it apart).
listen: Sonlm, 2026-12-10, on headphones (`--show=warning_tune`; the stand-in tune and rope of `846bbdb`), asked about the rope after the tune alone: "As clear as after the whisper" (picked from options the agent wrote). Not heard on the laptop's speakers. Left open for that listen and for Sonlm to close.
status: open

### DW-71: The engine sometimes crashes on a thread of its own while the cry audio tests run

origin: gds-dev-story for story 2.4, 2026-12-08 (seen in the undo pass, then measured on unchanged code)
location: game/tests/watch/test_cry_audio.gd (where every crash happened); game/watch/sound/cry_audio.gd; Godot 4.7.2 stable (official build, headless, the Dummy audio driver)
owner: the epic 2 retrospective decides (a gds-investigate, or a report to the engine's issue list with a small case); until then, a CI run or a commit that fails with "handle_crash" in its log is run again
severity: medium
reason: A run of the tests can end with `handle_crash: Program crashed with signal 11` instead of a result. It is not this story's doing: measured with the tests of `test_cry_audio.gd` alone, 5 engines at a time on this server (8 cores), the tree at `ecb544c` (before story 2.4) crashed in 1 of 200 runs and the final tree of story 2.4 in 1 of 200, with the same five return addresses in the engine (`godot+371a45d`, `+49993d5`, `+3705157`, `+4006195`, `+4ee6c23`; the build has no symbols). With five test files in one run (`test_sound_cues`, `test_watch_sound_library`, `test_measure_watch_loudness`, `test_sfx_audio`, `test_cry_audio`) and the code unchanged, 5 of 150 runs crashed, each of them inside `test_cry_audio.gd`. The hunt was stopped early once the crash had shown on unchanged code: of 100 planned runs with thirteen test files in one run (the group nearest to what CI runs, though without the bot file), only 6 finished, and 1 of those 6 crashed, also inside `test_cry_audio.gd`; 50 planned runs with two files (`test_show_setups`, `test_cry_audio`) were never run. So nothing here says how often a whole CI run would crash. Two runs of story 2.4's undo pass were lost to it; both changes were caught when run again. The crash is on a thread other than the main one: the crash handler's own notification to the scene tree is refused first ("The caller thread can't call the function `propagate_notification()`"). Which thread is not established (the audio thread is the likely one: the Dummy driver mixes in real time while the tests start and stop players in bursts). Where the runs stopped: six after one seed's checks of "200 whispers, never the same clip twice running" (so while the next seed's 200 cries were started on one slot's two players, or while the last seed's node was freed), one after "whispers and shrieks in turn", one after the nest's fed warning, one (the older tree) after a real night was made. Not known: whether one engine alone on the machine crashes at all (no CI run or commit has failed this way so far, each of which runs the file once); whether the game itself can crash this way in play, where cries start seconds apart and not 200 in a millisecond. Nothing was changed for it.
status: open

### DW-72: On headphones the rope reads nearer than the whisper before it

origin: Sonlm's listen M1 of story 2.4, 2026-12-10 (`--show=warning_grappler`, on headphones only, the branch at `846bbdb`); picked from options the agent wrote: "Nearer than the whisper" (the option said: the same direction, but closer, or inside the head)
location: game/watch/sound/sfx_audio.gd (the rope: dry, on the `Bridge` bus); game/watch/sound/cry_audio.gd (the whisper: through the level below's room, the cave); game/tools/make_watch_stand_ins.py (the rope is a stand-in until story 5.9)
owner: story 2.4's code review, which puts it to Sonlm as a decision with the choices below (Sonlm, 2026-12-10: yes, take it to the review); story 5.9 hears it again with the real rope
severity: medium
reason: M1 asks whether the rope seems to come from where the whisper came from, neither nearer nor farther. It did not: it read nearer. In the same listen it read as a thing and not as a second cry ("After the whisper, a thing"), which is the other half of M1. Both sounds are placed at the same point and get the same distance loss (tests; in the setup the whisper plays 4.55 dB down and the rope 4.50). Why it reads nearer was not measured. The agent's guess, not tested: the rope is dry and follows a whisper that carries the cave's long echo, and a dry sound after an echoing one reads as closer; the stand-in's own sound may add to it. Choices: send the rope through some room sound (a rule to write: which room does a rope on the bridge have?); play it quieter than a cry at the same distance (that turns round Sonlm's choice of 2026-12-03, "as loud as a cry at the same distance"); wait for the real rope of story 5.9 and listen again; or accept it. Not heard on the laptop's speakers.
decision: Sonlm, 2026-12-10, at story 2.4's code review, each the recommended option. (1) Wait for the real rope: nothing is changed now, and story 5.9 hears it again with the real recording (declined: a trial now with the rope through the cave's room and 3 dB quieter, heard side by side; playing it 3 dB quieter; accepting it and closing this). (2) The rope keeps no rear shadow, as story 2.4's D10 built it, which had not been put to Sonlm before: with the rail behind the warden the rope is up to 2 dB louder against its whisper than with the rail ahead, and not duller (a whisper straight behind is 2 dB down and 10 dB duller above 2 kHz). `test_sfx_audio.gd` now holds the turned-away case with its numbers written out (declined: the shadow's 2 dB dip on the rope; the dip and the dulling, which needs a filter the `Bridge` bus does not have). No setup plays the rope from behind and nobody has heard it so. **Story 5.9's listen of the real rope: facing it, and turned away from it.** If it still reads nearer then, the choices above stand.
status: open

### DW-73: Three cues were heard only just, on headphones: the rooms, the distance and the nest's quickening

origin: Sonlm's listens of 2026-12-10 for stories 2.2, 2.3 and 2.4 (on headphones only, the branch at `846bbdb`)
location: game/watch/sound/sound_constants.gd (the three rooms; `DISTANCE_LOSS_DB_PER_METRE` -0.6 and `DISTANCE_LOSS_MAX_DB` -15, GD-56); game/watch/sim/dead_rules.gd (`warning_sounds()`: the nest's seven sobs); the GDD's rules behind them
owner: Sonlm; the listening round and the early listen (stories 2.10 and 2.12, with the newcomers of DW-10) are where these are judged by people who did not build them; a gds-correct-course if a rule should change
severity: medium
reason: Each of these was heard, and each only just. The rooms (story 2.2, M2, `cry_rooms`: above thin and open, inside muffled and close, below far off with a long echo?), typed: "seems like yes, hard to tell". The distance (story 2.3, M1, `cry_distance`: can near, middle and far be told apart, at 9.5, 19.5 and 29.5 m?), typed: "yes but not obvious". The nest's quickening (story 2.4, M3, `warning_nest`: over one round, do the sobs come closer together?), picked from options the agent wrote: "Barely" (only noticeable when listening for it; it would not catch the attention in play). By the rule the seven sobs start 7.60, 6.93, 6.28, 5.62, 4.97 and 4.30 s apart, each 4.3 s long, so the quiet between them goes 3.30, 2.63, 1.98, 1.32, 0.67, 0 s. These are the ears of the one who knows what to listen for. No constant or rule was changed for it, and nothing was measured anew. Not heard on the laptop's speakers.
status: open

## Deferred from: code review of 2-4-the-four-warnings (2026-12-10)

Two more of this review's deferred findings are written into the entries they belong to: DW-67 (what no test in the runner can hold) and DW-69 (the sound library's gaps, for the real recordings).

### DW-74: A warning's end stops its slot on the very tick its last cry's clip is due to end

origin: gds-code-review for story 2.4, 2026-12-10 (the Blind Hunter and the Edge Case Hunter on Claude Fable 5.2; read from the code and from the story's own render, nothing run, nothing heard)
location: game/watch/sound/cry_audio.gd (`_end()`: on `WARNING_ENDED` both players of the slot stop); game/watch/sim/dead_rules.gd (`warning_sounds()`: a Diver's second shriek 222 ticks in, a nest's seventh sob 2142 ticks in); game/tests/watch/test_watch_cry_library.gd (a cry clip is 258 ticks, give or take 1)
owner: Sonlm's listens of story 2.4 on the laptop's speakers (M5), and story 5.9 for any new recording; the epic 2 retrospective if a cut tail is heard
severity: low
reason: A Diver's second shriek starts 222 ticks into a warning of 480, and a nest's seventh sob 2142 ticks into one of 2400; a cry clip is 258 ticks, so each is due to end on the tick `WARNING_ENDED` stops the slot's players. Measured once, on the 60 fps render of `warning_diver` in story 2.4's Debug Log: the second clip ended by itself 5 ms before the stop. Two things could put the stop inside the clip: a clip one tick longer than 258 (the length test allows 259), and a slow frame, after which the sim runs several ticks at once while the sound keeps its own clock. What would be cut is the end of a clip's faded tail. Story 2.4's notes ("The players") say this is story 2.2's rule, kept on purpose, and that a clipped tail found by a listen belongs here. Sonlm's listens of 2026-12-10 on headphones (M2, M3) reported none; they were not asked about it. Not known: whether it can be heard at all on a machine that drops frames. If it is heard: let a player whose clip started less than one clip before the end run out by itself (`SfxAudio` does this for the rope), or hold the length test to 258 ticks at most for a warning's last cry. **Since story 2.5 (2026-12-10)** a warning that waits for a slot takes it on the tick after it is freed (T + N + 1), so the next warning's first cry can start in that slot one tick, a sixtieth of a second, after the slot's players were stopped. `four_warnings` does exactly that each round: its fifth warning starts on tick 391 in the slot the first freed on 390.
status: open

## Deferred from: Sonlm's decision on the speaker listens (2026-12-10)

### DW-75: The laptop-speaker listens of stories 2.2 to 2.5 are owed, in one sitting, before the listening round

origin: Sonlm, 2026-12-10, after story 2.4's code review ("Do i really need the speaker"); picked from options the agent wrote: "Later, in one sitting" (declined: dropping them and closing the three stories on the headphone listens alone; doing them now)
location: _bmad-output/implementation-artifacts/2-2-cry-rules-for-a-walking-listener.md (M3), 2-3-cries-from-places-and-distance.md (M3), 2-4-the-four-warnings.md (M5, and M3's second half); game/WATCH.md (how each setup is run from the editor)
owner: Sonlm, before story 2.10 (the listening round) and at the latest before story 2.12 (the early listen with newcomers); the agent then asks each listen as one plain question with options and records the answers
severity: medium
reason: Each of the three stories lists its listens "on headphones and on the laptop's speakers" (`epics.md`, the stories' manual checks). Sonlm heard all of them on headphones on 2026-12-10 and none on speakers, so the three stay in `review`. The listens are not a gate and block no story: story 2.5 is written and built meanwhile. Why they are kept and not dropped: the game is for headphones or speakers (GDD, Sound output), and speakers were the weaker device in the ear test (direction right 87.5% against 95.8%; the three misses were rail cries from below heard as coming from the town), which is the kind of sound a Grappler's whisper and its rope are. Sonlm's own listen is the only speaker check before a newcomer sits down at the early listen, where at least one uses speakers. What is owed, once each on the laptop's speakers: `cry_turn` and `cry_rooms` (story 2.2), `cry_distance` (story 2.3), `warning_grappler`, `warning_diver`, `warning_nest` and `warning_tune` (story 2.4); and, on either device, the one question of story 2.4's M3 never answered: do the nest's seven sobs stay as loud as they began? DW-70, DW-72 and DW-73 each end with "not heard on the laptop's speakers": the same sitting answers them. When the answers are in, the three stories are set to done or a finding is opened. **Story 2.5 adds (2026-12-10):** its M3, once each on the laptop's speakers: `four_warnings` (M1) and `ambience` (M2). **And what closes story 2.5's D13 after this sitting:** the seven older setups were heard with no wind under them (`ShowSetups.NO_BED`), so that the speaker listens compare like with like with the headphone ones. Once the answers are in: empty `ShowSetups.NO_BED`; change its tests (`test_show_setups.gd`: the list written out, and which nights play the wind); make CI's step "a night leaves while a cry sounds" ask for two sounding players or more (in `tools/ci.sh`, `sounding=([2-9]|[1-9][0-9]+)`: the step runs `cry_turn`, and with the wind under it the wind alone would satisfy "at least one" with no cry playing); and expect the saved traces of the seven setups to change in their `GAME_LEFT` line only.
update: gds-dev-story for story 2.6, 2026-12-16. (1) Since that story the ally is in every night, the nine older listening setups too (Sonlm, 2026-12-16: "Put the ally in all of them"). So the speaker listens owed here, and M1 and M2 of story 2.5, will have a tone from the town pier and its words on screen 2 s into every warning, which the headphone listens of 2026-12-10 did not: say so in each question when the sitting is run. In `four_warnings` each of the first three rounds has five tones (2.5, 4.8, 7.1, 9.4 and 11.7 s of a round, traced): the first two fall among the five beginnings, the one at 4.8 s on the same tick as the first rope, and fifteen sounds start in a round's first 12 s; in rounds four and five, facing the far pier, only the Diver and the returner behind are called, 6.0 and 9.0 s in. (2) `ShowSetups.NO_BED` was left as it is: its reason was that the speaker sitting should differ from the headphone listens in one way only, and with the ally it now differs in two anyway. Whether the seven setups then also get the wind is Sonlm's to say at the sitting. (3) M10 of story 2.6 joins this sitting: `--show=ally_calls` once on the laptop's speakers, with M1 to M5 of that story asked again.
update: gds-dev-story for story 2.7, 2026-12-22. The speaker listens will be made in the dim night, with a lantern in the hand, and in the cue mode Ears only, so that no sign on the bridge shows where a cry is (Sonlm, 2026-12-22: "No signs in them"; `ShowSetups.EARS_ONLY`, the ten listening setups). `ShowSetups.NO_BED` was not touched. The traces of all the older night setups are the same, event line for event line, before and after the story. Say the dim night and the lantern in each question when the sitting is run.
update: gds-dev-story for story 2.8, 2026-12-22. (1) The town's bell does not ring in the ten listening setups (Sonlm, 2026-12-22: "Keep the bell out of them"; `ShowSetups.def_of()`). Their traces are the same, event line for event line, before and after the story. (2) What did change in all ten: the ally's voice now comes from the drawn figure's head, 1.17 m from where it was, and that figure and an empty tally board stand at the town pier. From where the warden starts the voice is 1.8 to 3.6 degrees farther to the side in nine of them, and 22 degrees in `cry_distance`, which is heard from the landing beside the ally (measured on the setups' own starts; the story's D11 says 2 to 4 for all ten, which leaves `cry_distance` out). It is as loud as before. Say it in the question for `cry_distance`. (3) M1 of story 2.8 (`--show=toll`: how many rings each time?) joins this sitting if Sonlm answers it on headphones: small speakers carry less of a bell.
status: open

## Deferred from: code review of 2-5-cry-limit-spacing-and-ambience (2026-12-11)

### DW-76: A `NightDef` has no count of waves, and nothing checks whether a timetable's own entries will wait

origin: gds-code-review for story 2.5, 2026-12-11 (both Blind Hunters; read from the code, nothing run)
location: game/watch/sim/night_def.gd (`wave_s`, `lull_from_s`, `timetable`: no wave count); game/watch/sim/wave_rules.gd (`entry_problem()`: a wave under 1 is bad, any wave above is taken; `timetable_problems()`: numbers, the lull and places only); game/tests/watch/test_waves.gd (`_test_no_def_of_the_game_has_a_timetable_problem`)
owner: story 5.2 (the one night's timetable and its six waves)
severity: low
reason: Story 2.5 stores nothing about waves (its D7). So a wave 7 typed into the one night's timetable would be scheduled after the last wave with no fault, and `timetable_problems()` would say nothing. And entries that collide at the gate (less than 1.5 s apart, or a fifth with four sounding) or are pushed past their wave's end show only as `WARNING_HELD` lines in a trace: no test says "no entry of this timetable waits". `NightDefs.one_night()` has no entries until story 5.2, so there is nothing to check today; story 2.5's trial ran the GDD's 40 entries through a model of the gate and found none held and none late. With story 5.2: give the def its wave count and make a wave beyond it a timetable problem; and a test that runs the one night's timetable and expects no `WARNING_HELD` and no start after its wave's end (or the number of each, written out, if the design wants some).
update: gds-dev-story for story 2.8, 2026-12-22. A def now says how many waves the town's bell tolls (`NightDef.tolled_waves`, 6 in the one night), and that is not the count this entry asks for: nothing compares it with the timetable, so a wave 7 would still be scheduled, without a toll. With story 5.2 the two must agree.
status: open

### DW-77: The wind's floor counts a far cry's level, not its dulling

origin: gds-code-review for story 2.5, 2026-12-11 (both Blind Hunters, the Edge Case Hunter on Claude Fable 5.2; read from the code and from the story's own render, nothing heard)
location: game/watch/sound/sound_constants.gd (`ambience_floor_lu()`: 6 + 15 + 2; `REAR_SHADOW_TREBLE_DB` -10); game/tools/measure_watch_loudness.gd (`--verify`'s Ambience line); gdd.md, Game Mechanics 1 (the arithmetic)
owner: Sonlm's listen M2 of story 2.5 (`-- --show=ambience`); if the far whisper is not clearly heard, the GDD's rule and D11
severity: low
reason: The rule is the GDD's and criterion 6 writes it out: the wind sits 6 dB under the quietest a cry can be, which is far (15 dB) and behind (2 dB), so 23 LU under a near cry. A cry behind is also 10 dB duller above 2 kHz (the rear shadow's shelf), and the loudness meter counts treble: as loudness, that cry is more than 17 under a near one, so the wind is less than 6 LU under it. The setup `ambience` plays exactly that cry (16.995 dB down, 9.98 dB duller). The story's render gives the first whisper -39.09 dBFS left and -40.93 right over its 4.3 s against the wind's -45.94 (RMS, which counts the whisper's pauses and is not loudness): 5.0 dB in the right ear. Not known: how many LU the shelf takes from a whisper (not measured), and whether the whisper is clearly heard (M2). Nothing is wrong by the rule as written; this is where to look first if M2's answer is no.
status: done 2026-12-22 (heard). Sonlm's listen M2 of story 2.5 on headphones: the far whisper "Faint but there" (heard each time, but quiet), the wind "Like wind". Put to Sonlm with this finding, who chose the recommended option: the wind stays as it is. Declined: the wind about 3 dB quieter; leaving this open for story 5.9. Not measured, as before: how many LU the shelf takes from a whisper. The real wind of story 5.9 gets the same listen.

## Deferred from: code review of 2-6-ally-calls-with-captions (2026-12-17)

### DW-78: `AllyRules.say()` does not ask whether the ally is free

origin: gds-code-review for story 2.6, 2026-12-17 (the Blind Hunter on Claude Fable 5.2; read from the code, nothing run)
location: game/watch/sim/ally_rules.gd (`say()`: sets `ally.line`, emits `ALLY_CALLED`; `tick()`, its one caller, asks `is_free()` first); _bmad-output/implementation-artifacts/2-6-ally-calls-with-captions.md (D7: "`AllyRules.say()` is what story 2.9's lesson lines will call too")
owner: story 2.9 (the listening lesson), when it is written
severity: low
reason: `say()` is "called only when the ally is free", and that is a comment. A line begins with `line_ticks` 0 because the ally was free; story 2.6's undo pass deleted `line_ticks = 0` from `say()` as a line that writes what is already so. The lesson is the second caller. If it calls `say()` while a line is being said or shown, the new line takes over the old line's ticks: its caption is cut short or never shows, and the gap after it is wrong, with no fault. Story 2.9 decides one of two things and tests it: the lesson's lines go through the queue as a `StartState`'s do (they wait their turn and can be dropped after 4 s, which a lesson may not want), or `say()` gets its own check (a fault and nothing said, or the line that runs is ended first).
status: open

### DW-79: The ally's marks count every one of the dead as in its warning

origin: gds-code-review for story 2.6, 2026-12-17 (the Blind Hunter on Claude Fable 5.2; read from the code, nothing run)
location: game/watch/sim/ally_rules.gd (`_ask()`: for each of `sim.dead`, the warning's length less `ticks_left`, held against the two marks; an id leaves `asked` when `sim.dead_by_id()` gives null); game/watch/sim/dead_rules.gd (`tick()` and `_sound_due()` read `ticks_left` the same way); game/watch/sim/ally_state.gd (`asked`)
owner: story 3.1 (the first phase after the warning)
severity: low
reason: Until epic 3 the dead exist in their warning only, and one leaves `sim.dead` on the tick its warning ends, so "listed" and "in its warning" are the same thing. Once a dead outlives its warning, `ticks_left` counts another phase, and `_ask()` would hold that count against the 2 s and 4 s marks: a call for a warning that is long over. Its id would also stay in `asked` for as long as it is listed, and the checksum would carry it. The story that adds the first later phase makes `_ask()` (and the warning's score in `DeadRules`, which reads the same way) ask the phase, empties `asked` when the warning ends, and has a test with one of the dead in the later phase on ticks 120 and 240 of it.
status: open

## Deferred from: gds-dev-story for story 2.7 (2026-12-22)

### DW-80: A cry from below where there is no rope has no sign

origin: gds-dev-story for story 2.7, 2026-12-22 (the story's D15)
location: game/watch/night/cue_views.gd (`on_tick()`: a rope pointer whose rail has no rope is passed over); game/watch/sim/cue_rules.gd (`pointers()` lists it all the same)
owner: stories 3.1 and 3.2 (the hook on the deck, and what a Grappler does at a rail with no rope)
severity: low
reason: A warning from below can be under a rail whose rope was stripped, or on a section that has fallen. The rule says its sign shows where light falls; there is no rope to shake, so nothing is drawn and no fault is reported (tests hold both). The sound and the flame's lean are not touched. Until the hook of epic 3 exists there is nothing on the bridge that could stand for it. In the cue mode Everywhere, whose player may not hear the cry, the lean is then all there is: the story that brings the hook gives this cry its sign.
status: open

### DW-81: The dim night's 0.06 of ambient light stands in for the fog's glow

origin: gds-dev-story for story 2.7, 2026-12-22 (the story's D1; Sonlm picked "B: Dim" from the server's renders)
location: game/watch/night/night.tscn (`ambient_light_energy = 0.06`); game/tests/watch/test_night_look.gd
owner: story 7.5 (the fog)
severity: low
reason: Sonlm chose how dark the night is from pictures rendered on the server (a software renderer), so that beyond the lantern the bridge's shapes are just made out in those pictures. The number stands in for the faint glow epic 7's fog will give. Sonlm on the laptop, 2026-12-22: "Fine for now". M14 of story 2.7 (how far planks are read) was not asked (DW-84); if not, it is this one number (0.0 is black). When the fog comes, the number is judged again with it, or goes.
status: open

## Deferred from: code review of 2-7-cues-in-the-carried-lanterns-light (2026-12-22)

### DW-82: A glowing event near the lantern may go dark in Everywhere, as the signs did

origin: gds-code-review for story 2.7, 2026-12-22 (found while a decision was built)
location: game/watch/sim/cue_rules.gd (`_at_night()`, the `PHYSICAL_GLOW` arm); game/tests/watch/test_cues.gd (`TABLE`)
owner: the story whose row is the first of the class: a deck hook's rattling planks (stories 3.1 and 3.2), or footsteps and bowing planks (epic 8 story 10)
severity: low
reason: In the cue mode Everywhere a `PHYSICAL_GLOW` cue is drawn shaded where light falls and self-lit in the dark. For the pointers that same rule made a sign nearly go out where the lantern's light begins (107 of 255 in the dark, about 26 at 3.98 m), and Sonlm chose on 2026-12-22 to keep their glow at every distance. This class was not part of that question and no row of the sound table has it, so nothing is drawn wrongly today. Its first row's story asks the same thing: does an event that glows in the dark keep its glow in the light?
status: open

## Deferred from: Sonlm's look at story 2.7 (2026-12-22)

### DW-83: The ropes and the dust are hard to see or understand as signs

origin: Sonlm, 2026-12-22, one run of `lantern_cues` on the laptop
location: game/watch/night/cue_views.gd (`SHAKE_REACH` 0.06 m, `SWAY_REACH` 0.10 m, `DUST_SIZE` 0.1 m, the counts and colours); game/watch/sim/span_geometry.gd (`RAIL_THICKNESS` 0.05 m)
owner: story 2.9 (the lesson shows a cry's sign to a newcomer who has not faced it, so it must be seen and understood there)
severity: medium
reason: Asked whether the signs showed where each cry came from, Sonlm said "Somewhat", and picked falling dust, swaying rope and shaking rope as hard to see or understand; the slats overhead were not picked. Which of the two it is, hard to see or hard to understand, was not asked. In the default cue mode these signs are the eye's only help beside the ally's word, and the slats, which were not picked, are the largest moving pieces of the four. Levers: a wider shake and sway, a thicker or paler rope, the post or the whole rail moving with it, more and larger pieces of dust, and dust that reaches the deck. Limits: nothing over 3 changes a second, no flash, and shake and sway must stay different. Render the options and let Sonlm pick from pictures or loops, not from another playtest.
status: open

### DW-84: Looks of story 2.7 that no person has judged

origin: Sonlm, 2026-12-22 ("Isn't this way too much playtest"): only three questions were asked
location: `_bmad-output/implementation-artifacts/2-7-cues-in-the-carried-lanterns-light.md`, M2, M7 to M12, M14, and the gaps of M13
owner: epic 6 (gate 2's playtest); M11, the far signs in Everywhere, story 5.8 with the setting itself
severity: low
reason: Tests and frames hold that the signs show at the right place and time and go when their light goes. Not judged by a person: the gate's light and its signs (M9, M10), the far signs in Everywhere (M11), the lantern's place in the view (M12), how early a gap or missing planks are seen (M13, M14), and whether anything flickers enough to bother (M8). Do not hand them to Sonlm as a list: ask one or two when a run is played for another reason.
status: open

## Deferred from: gds-dev-story for story 2.8 (2026-12-22)

### DW-85: In waves 4 to 6 a nest's first sob falls over the toll, and a toll with the wind is under 6 dB below the quietest cry

origin: gds-create-story and gds-dev-story for story 2.8, 2026-12-22 (worked out from the GDD's wave table and the measured levels; not heard)
location: _bmad-output/planning-artifacts/gdds/gdd-3d_game-2026-11-19/gdd.md (Enemy Wave Design: waves 4, 5 and 6 each have a nest due at second 0); game/watch/sim/wave_rules.gd (`toll()`); game/watch/sound/sound_constants.gd (`SOUND_LEVEL_LU`, `ambience_floor_lu()`)
owner: story 5.2 (the one night's timetable). Both already sound together in three show-me setups (below), whose timetables are not the game's
severity: low
reason: (Corrected by the code review of story 2.8, 2026-12-23.) Two sides of the same moment, the start of a late wave. (1) The nest's first sob is 4.3 s long and starts with the toll, so it falls over the toll's first three strokes (0, 1.5 and 3.0 s) and may hide them: a near cry is 28.5 LU over one stroke, and in wave 5 it comes from the town pier, the bell's own side. The one who keeps coming back adds to it: their tune, 4.3 s long, starts 4 s into wave 6 and covers strokes 4 to 6 (4.5, 6.0 and 7.5 s), so there all six strokes ring under a cry; in wave 5 it starts at 6 s, on the fifth stroke. A player who counts too few is told the wrong wave. The board is the lasting cue, but it is read only from the town end (DW-31). Heard today only in `lantern_cues`, `gate_cues` and `cues_everywhere`, seen in their traces: at 2:00 a sob lies over both strokes, at 4:00 the Diver's second shriek over the first two of three, at 6:00 two sobs over all four. (2) The other way round: each sound under the cries is held to the floor by itself (the wind 24.12 LU under the quietest cry, a toll 23.64). Together, both at their loudest, they are 20.9 LU under the quietest near cry (worked out), so 3.9 dB and not 6 under the quietest a cry can be, and in waves 4 and 6 that quietest cry can be this very sob from the far pier. Options for story 5.2: start those nests and the returner after the toll (its last stroke comes 4.5, 6.0 and 7.5 s into waves 4, 5 and 6; moving the nests alone leaves the tune over it), leave it and listen, or judge the floor on the wind and a toll together.
status: open

## Deferred from: code review of story 2.8 (2026-12-23)

### DW-86: From the bridge the tally board hides the ally

origin: code review of story 2.8 (Blind Hunter), 2026-12-23; worked out, not looked at
location: game/watch/sim/span_geometry.gd (`tally_board_place()`, `ally_feet()`); game/watch/night/landing_view.gd
owner: the story that models the landing (epic 7), or the first story in which the ally does something that has to be seen
severity: low
reason: Seen from the bridge's middle line the board stands in front of the figure: from the middle of section 5 the board covers 14.7 to 21.4 degrees off the line to the town and the ally 14.6 to 17.0; from mid-span 8.4 to 11.5 and 8.6 to 10.0; from section 1 4.9 to 6.5 and 5.0 to 5.9. The figure is seen from the landing and from the last section. Nothing rests on seeing it today: its call is a voice and a caption, and its tally is on the board. The places are those of the picture Sonlm picked on 2026-12-22, so they were left. Levers: the ally on the board's other side, or a step nearer the lamp.
status: open

### DW-87: Far out, a player who cannot rely on hearing has no sign of which wave it is

origin: code review of story 2.8 (Blind Hunter), 2026-12-23
location: game/watch/content/sound_cues.gd (the row `town_bell`); game/watch/night/landing_view.gd
owner: story 5.8 (the setting Show cues everywhere)
severity: medium
reason: The game's rule is that every sound that says something has a sign for the eye (AD-5). The toll's is the board, and the board's lines can be counted only from the town end; DW-31 settled that far out the count of the rings is the cue. That is a sound, so for a player who turned on Show cues everywhere because they cannot rely on hearing there is no cue at all on most of the bridge. Levers: a caption in that mode ("The town bell: 3"), the ally saying it, or one of the town's windows blinking the count (never faster than 3 a second).
status: open
