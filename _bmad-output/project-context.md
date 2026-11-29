---
project_name: '3d_game'
user_name: 'Sonlm'
date: '2026-11-20'
sections_completed: ['technology_stack', 'engine_rules', 'performance_rules', 'organization_rules', 'testing_rules', 'platform_rules', 'anti_patterns']
existing_patterns_found: 14
status: 'complete'
rule_count: 102
optimized_for_llm: true
architecture: '_bmad-output/game-architecture.md (AD-1 to AD-68, 2026-11-20)'
---

# Project Context for AI Agents

_This file contains critical rules and patterns that AI agents must follow when implementing game code in this project. Focus on unobvious details that agents might otherwise miss._

**Two things live in this repository.** The **ear test** (`game/scripts/`, `game/scenes/`, `game/audio/cries/`) is closed and keeps its own conventions. The **game**, The Mourning Watch, is built under `game/watch/` and follows `_bmad-output/game-architecture.md`. Rules below are for the game unless they say "ear test". AD-n ids point to the architecture; GD-n and UX-n to the design decision logs.

---

## Technology Stack & Versions

- **Engine:** Godot 4.7.2 stable, pinned. Forward+ renderer. Binary: `godot` on PATH or `$GODOT`. Do not change the version or the renderer. Upgrades happen only between epics.
- **Language:** GDScript, fully typed. No C#, no GDExtension, no addons, no autoloads, no MCP server. No HRTF plugin (DW-1 is a separate trial and would be an architecture change).
- **Physics is not used in the night** (AD-52): no bodies, colliders, rays or areas. The physics tick is only the simulation's clock, fixed at 60 per second.
- **Offline tools:** Python 3 + numpy, in `game/tools/` only. Never a runtime dependency. **Run them through `uv`** (`uv run game/tools/cut_cries.py`): numpy is not a system package on this server, and each script's PEP 723 header (`# /// script`, `dependencies = ["numpy"]`) brings it. A new offline tool gets that header and needs no system package.
- **The Godot project root is `game/`**, not the repo root: every command uses `--path game`.
- **Targets:** Windows 10/11 x64 and Linux x86-64, on itch.io. Stereo output. Keyboard and mouse.
- **Canvas (AD-69):** 1280×720, `canvas_items` stretch, `expand` aspect, as `project.godot` has it. Never change those lines. `DESIGN.md` sizes are at 1080p; only `watch_theme.gd` turns a token into a canvas size (two thirds, rounded). No other script writes a pixel size for a screen.
- **Typeface and theme (story 1.7):** Cormorant Garamond is bundled as `game/fonts/cormorant_garamond.ttf` (a variable font, with `OFL.txt` and `CREDITS.md` beside it). `watch/screens/watch_theme.gd` (`WatchTheme`) exists in its first form and is the only script that names the font file or a font size: it holds the `number` and `label` styles (weight 600, lining figures, tabular in `number`), the colours the read-out uses, and `canvas_px()`. **`DESIGN.md` now holds option C** (Sonlm's M1 of story 1.7, 2026-11-27, and the UX update of 2026-11-28, UX-42 to UX-45): `number` 72 px at 1080p, planks `#8d8982`, standing rails `#ddd6c8`, dashed lines `muted`, every label in `ink`, and all text `ink` or brighter (`dim` is retired). The theme still differs in three ways, all for story 5.1 (DW-58): `label` is 40 px here and 42 in `DESIGN.md`, `spacing.2` is 16 here and 18 there, and the read-out measures its label gap from the deck's edge where `DESIGN.md` measures it from the rail line's outer edge. Change those only in story 5.1, with the tests' literal places. When a choice is about how a screen looks, render the options and let Sonlm look at them on the laptop. A screen sets `WatchTheme.build()` on its root and a style on each label (`WatchTheme.make_label()`); no label gets a font, size or colour override, and no screen writes a pixel size: gaps and margins come from `canvas_px()` of a `DESIGN.md` token, and a layout measures the labels themselves. A label a script places by hand is placed so that its text starts on an even canvas pixel (`WatchTheme.sharp_px()` with `text_rise()`, Sonlm 2026-11-26): Godot draws from whole canvas pixels, and in a 1080p window (1.5 times the canvas) an odd one is half a screen pixel, which blurs the text (measured on the read-out's digits; DW-53 for other window sizes). What must be even is the text's start, the left edge and the **baseline** (the label's top plus the font's ascent), not the label's corner: when a font size changes the ascent's parity can change, so measure the glyphs' edges in a 1080p capture again. The theme is never the project's theme (the ear test shares `project.godot`). Hand a `FontVariation` plain dictionaries for its features, not typed ones (the engine logs an error on a typed one).
- **Menu keys (AD-70):** menus read the `watch_menu_*` actions from the `InputActions` table, not Godot's `ui_*` actions.
- **CI:** `tools/ci.sh` (repo root) = import, the purity and `print` checks, tests, the loudness check of the game's cries (`measure_watch_loudness.gd -- --verify`, about 100 s since story 2.1), and smoke runs of 120 frames: the game's main scene, `res://scenes/ear_test.tscn`, the game once per `--start` value with `--seed=1` (two since story 1.7: `night`, the third smoke run, and `planning`), the game once per show-me setup that `--show=list` prints, and one traced night (`--start=night --trace --seed=1`) whose first line must name the seed. `--export` adds the ear test's builds and one start of the Linux build. Local only, run by the pre-commit hook. The purity check also fails on a base type other than `RefCounted` or a class of `watch/sim/` itself, and the `print` check covers the whole `print` family.
- **Agents work headless: no editor, no screen, no speakers.** CI sees no rendering and hears no sound.
- **`project.godot` is the game's** since story 1.1: the main scene is `res://watch/main.tscn`, the user folder is pinned to `mourning_watch`, and `.eartest` overrides of the name, the main scene and the user folder keep the ear test's two presets opening the ear test and writing to `app_userdata/Ear Test` (AD-12, AD-43). Run the ear test from source with `godot --path game res://scenes/ear_test.tscn`.

## Critical Implementation Rules

### Engine-Specific Rules

**Typing and scripts**

- **Type everything:** variables, parameters, returns, loop variables, lambdas. An untyped declaration is a parse error (`untyped_declaration=2`).
- Write the type out (`var x: float = 0.0`). `:=` is used only for `const X := preload(...)`.
- Use typed arrays and typed dictionaries (`Dictionary[int, DeadView]`). A value read from JSON or `ConfigFile` is `Variant`: check it with `is` before use.
- **Game scripts use `class_name`** (AD-11): one per script that another script names by type, PascalCase, matching the file. A script nobody names by type (a screen's root, `main.gd`) declares none. Ear test scripts keep `const X := preload(...)` and get no `class_name`.
- **No bare generic or engine word as a `class_name`** (AD-41): `NightPlan`, `NightCommand`, `WatchSettings`, `WatchSession`, `WatchFaults`, `watch_theme.gd`. Never `Plan`, `Settings`, `Theme`.
- After adding or renaming a `class_name`, run `godot --headless --path game --import`, or the name does not resolve.
- `##` doc comment on every script and every non-obvious member, saying why.

**The night is a simulation (AD-1, AD-2, AD-32)**

- One node-free `NightSim` (`watch/sim/`) owns every rule and all state of a night. **Something is a rule, and lives in the sim, if a pause must freeze it, the gate 2 log scores it, or another rule depends on it.** That includes the warden's walking, what the warden is looking at, which cry holds which slot, and when the ally calls.
- **Into the sim, nothing but:** `set_move(Vector2)` (world X/Z wish, length ≤ 1), `set_view(yaw, pitch)` in radians, and `command(NightCommand)` for each press and release. Nodes send button states, never meanings.
- **Out of the sim:** `advance()` moves one tick and returns an ordered `Array[NightEvent]`; state is read through typed fields. Only the sim changes night state. Nothing outside `watch/sim/` assigns to a sim field.
- **State says what exists; events say what just happened** (AD-49). A view reconciles with sim state every tick (creates what is missing, frees what is gone) and uses events only for one-shot effects. A consumer handles its events first, then reconciles.
- Consumers are callbacks registered with the night screen (`on_tick(events, sim)`), not a base class. They never emit events or call the sim while handling one. An event about an unknown id is a fault and is skipped.
- Godot signals are for UI wiring inside one screen. They never carry a rule of play.

**Rules, time and randomness inside the sim**

- Rule scripts are `*_rules.gd`: static functions only. A **pure query** takes the pieces it reads and returns a value. A function that **changes state** takes `sim: NightSim` last, returns nothing, and reports with `sim.emit(event)` or `sim.refuse(reason, target, action)` (AD-67).
- **Store base facts only** (planks, rails, hooks, positions, oil). Strength, "open", load, "lit" and "locked" are computed when needed, never stored (AD-35): `SpanRules.open(n, span)` is "no planks and not fallen" (story 1.6), and `SpanRules.strength()` is the planks while there are any and `SpanConstants.SIDE_BEAM_LOAD` (2, the side beams) when open (decision D4: as the GDD is written, so taking a section's last plank can stop its groan). Since story 1.5, `SpanState` also stores whether a section has fallen (a section with no planks may be open or fallen, so it cannot be worked out), the test weights, the lifts still to come, and each section's creak and groan ticks left (a phase and a countdown, needed to emit an event on the tick one starts or stops). All of them go into the checksum.
- **Load against strength** (story 1.5, `SpanRules.tick_loads()`, step 7): load equal to strength and above 0 creaks; above it groans for `SpanConstants.GROAN_S` (2 s) and then falls for good, unless the load drops back first. The groan is counted from its first tick and is not restarted by more load. The constant is `GROAN_S`, where the architecture's Data Patterns example writes `CREAK_GROAN_S` (a creak has no length). Load is a `float` (multiples of 0.5, exact), compared with an `int` strength by `==`.
- **A fallen section has no deck and no floor:** `LookRules` neither targets it nor is blocked by it, `WardenRules` never walks on it, `HandRules.check()` refuses a re-lay onto it with `NO_ACTION_HERE`, and the ledger has no room on it, on its deck or its rails.
- `advance()` runs the current tick, then adds 1: the first call is tick 0, and its events carry `t = 0.0`.
- **Time is whole ticks** (AD-33). Constants are in seconds with `_S`; they are converted once into `sim.ticks` (`NightTicks`). Rules count ticks down; nothing adds up float seconds. Begun on tick T and lasting N ticks means done on tick T + N.
- **Every rule has a numbered step in the tick order** (AD-34, 13 steps). Add the step before writing the rule. Nothing ticks outside it. Dawn wins a tie with a loss on the same tick.
- **Randomness:** the sim's one seeded generator is `sim.rng`, used only inside the sim. A consumer that needs variety owns its own generator seeded from the night's seed. Never `randi()`, `randf()`, `randomize()`, `Array.shuffle()` or `pick_random()`.
- **Parts move only through `SpanRules.move_parts()`** (the parts ledger). No other code changes a plank or rope count. It never loses a part: a wrong place or a negative count moves nothing, too few at `from` moves what there is, too little room at `to` (a deck holds the def's planks per section, a rail one rope) moves what fits, and each is a fault.
- **The seed is on `NIGHT_STARTED`** (`event.seed`, AD-3), and `sim.night_seed` holds it. A night started without `--seed` gets one that `--seed=N` accepts.
- **When the span changes, change only the span.** `ConsequenceRules.settle()` decides what follows for the dead, rigs, lanterns, parts, hooks and the warden, as an ordered list of small named steps (AD-48, AD-64). `HoldRules` alone cancels a hold that became impossible. Since story 1.6 it runs at steps 4 and 8 with four steps (`weights_fall`, `parts_lost`, `warden_footing`, `warden_on_beams`): a fallen section's weights fall, its parts go to lost through the ledger, a warden on it (or edging along it, story 1.6 AC 10) catches the edge and climbs back, and a walking warden whose feet are on a floor within 0.3 m of a section that cannot be stood on (fallen, story 1.5 D2, or open, story 1.6 D3) steps back to 0.3 m from it in the same tick; that step is not charged to a running hold's 0.5 m (`HoldRules.feet_moved()`). `warden_on_beams` is GD-68: a walking warden whose feet (the point) are on a section that went open, and on no walkable floor, is on its side beam at once and edges toward the town for `roundi(ticks.edge × left / 5)` ticks, at least 1. The step back runs only while the feet point is on a walkable floor, so the two never both apply. A warden already climbing whose edge falls is cut to the next edge in the same tick, with no event and the same 300 ticks (`WardenRules.hang_on()`). A new consequence is a new step, never a branch in an old one; a second `settle()` in a tick changes nothing. A hold on a section that fell on tick F is cancelled by `HoldRules` on F + 1.
- **Timed moves are `WardenRules`'** (AD-52): `WardenState.move` (`WALKING`, `CLIMBING`, `EDGING`, `CROSSING`; knockdown in epic 4). All are counted down in step 1 before the walk; meanwhile the move wish is ignored and `HoldRules` ignores every press (Tab too), cancels a running hold and lowers the forearm; a button still down when a move ends starts nothing until a fresh press. The climb back after a fall lasts 300 ticks and goes onto the first section toward the town that has planks and has not fallen (an open section is passed), else the landing. Story 1.6: edging round an open section (240 ticks, at deck height, sidestepping onto the nearer side beam's line x ±2.2 in its first 30 ticks, then straight along it; its line ends at the spot the feet step off at, 0.3 m onto the next floor, when a floor lies beyond as it begins, so every tick is the same size; an edging shorter than 30 ticks, GD-68 with little left, sidesteps at the same pace and stops short of the beam line; code review of story 1.6) and crossing a gap (480 ticks, hand over hand under the one rope left strung across it on the centre line, the feet 2.4 m below the deck, in reaches of 0.5 m, each a pull eased over 60 % of its time then still; Sonlm's play of M1, 2026-11-22; `SectionView` draws that rope, `SpanGeometry.gap_rope_points()`), one move per section, each with its `_STARTED`/`_ENDED` pair. A walking warden begins one by pushing straight into it at the stop (within 45°) for 30 ticks: it begins in step 1 of the 31st (`WardenState.pushed`, decision D1), only if the run that way ends on a floor (`WardenRules.way_on()`; toward the town it always does). An edging warden's footing is the section edged (`move_section`), never the feet, also for the 0.3 m at each end where they are over the next section. When one ends, the next section decides: a floor and the feet are on it 0.3 m in; open or fallen and the next move begins on the same tick; toward the far pier with no floor left at the end, the warden turns back over the section just crossed. A move's feet are `WardenRules.move_point()` from the ticks done, never summed. Ask `WardenRules.walking(sim)`. The view is the player's: the one time the game turns it is the catch, when the warden's node cuts it to face the town, level (code review of story 1.5; view only, the sim gets it through `set_view`). The warden's node snaps its blend while climbing and on `WARDEN_CAUGHT`, `WARDEN_CLIMBED`, `CROSSING_STARTED` and `CROSSING_ENDED`; it blends everything else, an edging included.
- A phase change always emits exactly one event, from the function that makes the change. Event kinds are past tense, upper snake, and name who (`DEAD_FELL`, `SECTION_FELL`).
- No `await`, scene-tree timers or tweens for anything timed by a rule.

**Where things are**

- `SpanGeometry` is the only source of positions and shapes. **Scenes are thin** (AD-62): a `.tscn` holds a root node, its script and children with no place on the span. Everything on the span is created in code and placed by asking `SpanGeometry`. Never type a span coordinate into a `.tscn`.
- **The span's numbers:** sections are 1 to 6 (1 at the far pier), never zero-based; `0` means none. `along` is metres from the far pier. The span runs along Z with the town at +Z; `world_z = along − length`. Left and right are the warden's when facing the far pier (`LEFT` = −X), also in planning.
- **No literal 6 or 30** outside `night_defs.gd` and tests: ask the `NightDef` (AD-42).
- The warden's position is `sim.warden.position` (the feet; `WardenState`). What can be walked on is `WardenRules.can_stand()` (pure forms on given floor rectangles: `stands_on()`, `reach()`); the eye is `WardenConstants.EYE_HEIGHT` above the feet. A walking warden is never on a section that cannot be stood on (story 1.4's D3 is gone since story 1.6: GD-68 puts them on its beam, D3 steps them back). Where a move starts and ends is asked of `SpanGeometry` (`beam_line_x()`, `near_edge()`, `far_edge()`, `edging_point()`, `crossing_point()`, `move_end()`).
- What the warden looks at is `sim.look` (`LookRules.target()`: the view line from the eye for 2 m against `SpanGeometry` boxes; derived each tick). A rail is hit through `SpanGeometry.rail_grab_box()`, wider than the drawn rope.
- A hold is `sim.hands` (`HandsState`). `HoldRules` alone starts, runs, cancels and completes it; `HandRules.check()` says whether an action can start on a target, and `HoldRules` asks it every tick about the hold's own target. Durations are `sim.ticks` (`NightTicks` fields). The Holds option (Press once) is `sim.holds`, set by `NightCommand.set_option()`; a change of it cancels the running hold and lowers the forearm, so a mode always starts from idle hands. In Press once, a hold's own button is ignored for `HandConstants.PRESS_ONCE_GRACE_S` after it completes (a press meant to stop it that lands late must not start another).
- A designed "no" is `REFUSED` with a `NightTypes.Reason`, from `sim.refuse(reason, target, action)`. A re-lay reads the hand before the deck (`NO_PLANK_IN_HAND` before `DECK_FULL`).
- A view that moves holds a `TickBlend` and blends the last two ticks; a teleport calls `snap()`. Project-wide physics interpolation stays off.
- In a hand-written scene, reference resources by `res://` path only and never invent a `uid://` value. Commit the `.uid` and `.import` files the import writes.

**Sound**

- The game loads its own bus layout (`watch/sound/watch_bus_layout.tres`); the ear test's `default_bus_layout.tres` is not touched and stays the project's default. Slot buses sit to the right of the level buses: a bus can only send to a bus on its left, or Godot silently sends it to Master.
- Bus values have one owner each (AD-51): constants through `EngineGlobals.apply()` (never during a night); the settings layer through `apply_settings()` (story 2.9); a cry slot's send and filters through `CryAudio` (story 2.2). Edits in the editor's Audio panel are overwritten. Change the constant.
- **`EngineGlobals.apply()` (story 2.1)** calls `SoundSetup.install()`, which **replaces the whole layout** (`AudioServer.set_bus_layout()`) and then writes every bus's volume, send and switches and every value of every effect from `sound_constants.gd`. Never resize or rename the buses already loaded: they keep their effects, and the ear test's would sit unseen on the game's buses (found by trial, 2026-11-28). It returns its setup problems (`sound.bus_missing`, `sound.bus_order`, `sound.bus_send`, `sound.bus_unknown`, `sound.effect_missing`, `sound.effect_wrong`, `sound.effect_extra`, `sound.no_layout`) and pushes nothing. `Main` calls it once at start through `Main.start_sound()` (which also discovers the cry library; those problems reach the start page) and again at the top of each `_show_*()`.
- **AudioServer keeps the very effect objects of the layout it is handed**, and `generate_bus_layout()` hands the same ones back. A test that needs a changed layout works on a deep copy (`duplicate(true)`), never on the loaded `.tres`. One test is the exception: `test_main_flow.gd` renames a bus in `EngineGlobals.BUS_LAYOUT` itself, because the real `Main` installs only that object; it puts the name back at once and again in its `_after_all()`. Do not add a second. Every effect in the layout file is its own sub-resource: two buses sharing one would move together.
- **The test process is shared with the ear test's tests.** A test that installs the game's layout puts the default back in its `_after_all()` (`AudioServer.set_bus_layout(load("res://default_bus_layout.tres"))`).
- **One way to play a cry (story 2.1 D2):** `SoundSetup.configure_cry_player(player)` (attenuation off, distance filter 0 dB, doppler off, `max_db` 24, panning 1) and `SoundSetup.route_slot(slot, level)` (a cry slot's send to its level's bus; a `sound.bad_slot` line for anything else). The loudness tool, the cry gallery and, from story 2.2, `CryAudio` all use them, so what is measured is what is played.
- **The levels** are `NightTypes.Level { BELOW, ABOVE, INSIDE }`; `NightTypes.level_id()` gives the folder name, `SoundConstants.LEVEL_BUSES` the bus (keyed by the level, never by position), and `SoundConstants.LEVEL_ORDER` the order above, inside, below that the library, the tool and the gallery go through. Three different orders: never index one by another.
- **The cry library is `WatchCryLibrary`** (`watch/sound/`), made and discovered by `Main` at start and handed on as `WatchSession.cries` (never null). It pushes nothing: its `problems` (`sound.no_clips`, `sound.not_imported`, `sound.unloadable`, `sound.placeholder`, `sound.no_loudness_table`, `sound.no_loudness`, `sound.stale_loudness`) go to the start page through `Main`. It does not pick a clip. A runtime script that must push nothing reads JSON with `JSON.new().parse()`, never `JSON.parse_string()`: that one logs an engine error on text that does not parse (the library gives `sound.no_loudness_table` for a file that is not valid JSON, and for one with no `gains_db`). A clip that does not load is `sound.unloadable` only; its table entry is not also stale. A gain must be a finite number; `has_gain(path)` tells a measured 0 dB from no entry.
- **Never let a run quit while a sound is playing (DW-63).** Godot 4.7.2 then logs `ObjectDB instances were leaked at exit` and `resources still in use at exit`, and a smoke run fails on them. Stopping the player on the way out does not help: the audio server lets go of a stopped stream only on a later frame. The cry gallery opens on 1.5 s of quiet for this reason, and the loudness tool waits 0.1 s of the mix after each clip. A night or a show-me setup that plays a cry within CI's 120 frames needs DW-63 settled first (story 2.2).
- **One gain per clip (story 2.1 D4):** `audio/watch/cries/loudness.json` is `{ about, target_lufs, gains_db, measured_lufs }`, keyed by the clip's `res://` path. `tools/measure_watch_loudness.gd` measures each clip straight ahead through `CrySlot1` and its own level's bus, with waits counted in frames of the mix (so a busy machine measures the same window). `--verify` passes when the loudest and the quietest clip at their gains are at most 1.0 LU apart (stricter than the ear test's tool).
- The audio node never schedules or decides anything: the sim emits each part of a warning as a timed event, and `CRY_STARTED` carries its slot.
- **A sound that is not a row in `content/sound_cues.gd` cannot be played**, and every row names its visual cue (AD-45). Cues come from sim state, never from whether audio is playing.

**Errors and logs (AD-28, AD-29)**

- A designed "no" (a second strike on a shaken hook) is `sim.refuse(reason, target, action)`: an event, never an error.
- A setup problem (a missing clip, bus or table entry) is collected at start, reported with `push_warning` or `push_error`, and shown on the title. No `assert`, no crash.
- A fault (a bug) is `faults.report(&"system.what", detail)` on the night's `WatchFaults`, the only code that calls `push_error` for one. Put the value back in range and carry on.
- **No `print` in runtime code** outside `watch/debug/`. A clean run prints nothing.

### Performance Rules

- **Frame rate (GD-31)**, over the whole 12-minute night including wave 6:
  - GTX 1050-class, 1080p, low fog: average 60 FPS or more, 1% lows 45 or more.
  - Intel Iris Xe, 720p, fog-sprite fallback: average 30 FPS or more, 1% lows 24 or more.
- **Peak scene to budget for:** 18 dead on the span, 3 lanterns, fog, 4 cries.
- Every fog effect needs a low setting and a sprite fallback. The low end is met with those and resolution, never by choosing another renderer. Godot can fall back to OpenGL by itself when Vulkan fails: the game records which renderer started and treats anything but `forward_plus` as a setup problem (AD-57).
- A sprung rig reacts within 0.3 s of the blow. Replaying a lost night starts within 3 s. Start-up time and download size: GDD, Technical Specifications.
- **Nothing carries over between nights** (AD-4, AD-51): each night is a new `NightSim` and a freshly instanced night scene; the old ones are freed. Engine state that outlives a scene (audio buses, mouse mode, tree pause) is reset through `EngineGlobals`. Never reset a night in place.
- Preload everything once behind the title. No `load()` during play.
- The dead have no physics or navigation: a position along the span, a side lane and a phase. Their views are made and freed only by `DeadViews`; pooling is decided in epic 7 by measurement, not before.
- Neither reference machine is in hand yet (DW-12). Never report a frame-rate target as met from the dev server.

### Code Organization Rules

- **Planning (story 1.7):** `watch/planning/planning.gd` is the planning screen in its first form, the overhead read-out: the night's own `SpanView` in its plan look (`use_plan_look()`, then `show_span(geometry, span, groan_ticks)`: the way in for a screen with no night running) under a camera with no perspective looking straight down, with labels laid over it at the places `Camera3D.unproject_position()` gives. The camera's right is world +Z and its up is world +X, so the LEFT rail is the bottom edge: any other basis mirrors the rails. It reads an un-advanced `NightSim` built from the `NightDef` until epic 5's `PlanEditor`, and handles no input. The plan look's shapes and sizes are `SpanGeometry`'s `plan_*` (in metres). Headless, `root`'s canvas is not 1280×720: a test of a screen's layout opens it in a `SubViewport` of the size it is about.
- **Game code:** `game/watch/` by system, each scene beside its script: `core/` (a closed list of seven scripts), `content/`, `sim/`, `night/`, `sound/`, `planning/`, `lesson/`, `screens/`, `log/`, `debug/`. The architecture's System Location Mapping names the file for every system. A folder is created with its first file.
- **`watch/sim/` is node-free.** Scripts extend `RefCounted` and name nothing outside `watch/sim/`, `watch/content/` and `WatchFaults`. CI fails on `Node`, `get_tree`, `Input.`, `AudioServer`, `FileAccess`, `Time.`, `await`, `print(` or a global random call there.
- **The ear test is closed.** Do not edit anything in `game/scripts/`, `game/scenes/`, `game/audio/cries/`, `default_bus_layout.tres` or `game/tools/measure_loudness.gd`, and keep its 120 checks passing. The game uses nothing from it: its cry library, clips, loudness table and loudness tool are its own (AD-39, AD-65). **One exception, in debug code only, until story 2.1's listens are answered (Sonlm, 2026-11-29; DW-65):** the compare page (`--show=cry_compare`) loads the ear test's 13 clips read-only as the "before" of the re-cut (`CryGallery.BEFORE_ROOT`), with gains of its own in `watch/debug/show/cries_before_loudness.json`. Nothing else may follow it.
- `watch/debug/` (overlay, trace, replay, the bot, show-me setups) is one-way: nothing outside it names a debug class, and public builds leave it out. A show-me setup names the screen it opens (`ShowSetups.screen_of()`: the night or planning); `Main` asks the debug tools (`show_screen`) by call. Since story 2.1 a setup can also open the cry gallery (`ShowSetups.GALLERY`, `watch/debug/show/cry_gallery.gd`), a debug page that is not a night: its row has no builder, `def_of()` gives null for it, and `Main` gets the node from `DebugTools.make_gallery(session, show_name)`. Two setups open it: `cry_gallery`, and `cry_compare` (`ShowSetups.CRY_COMPARE`), whose gallery is also handed a second library, `before`.
- `tests/` and `tools/` are not runtime: no runtime script names anything in them.
- Screens do not reach into each other. A screen is handed `WatchSession` and reports to `Main` with a signal; `Main` holds the flow and nothing else.
- **Names:** files lower snake; sim suffixes `_rules`, `_state`, `_constants`; outside the sim `_view`, `_audio`; screen scripts in `watch/screens/` end in `_screen` (`watch_theme.gd` is in that folder, where the architecture places it; it is not a screen and has no suffix). String ids lower snake; bus names PascalCase `StringName` (`&"CrySlot1"`); input actions `watch_` + lower snake; fault codes `system.what`.
- **Every number that is a rule of play or of sound is a named constant** with a `##` comment citing its GD-n or UX-n and a unit suffix (`_S`, `_MS`, `_DB`, `_HZ`; metres carry none), in one `*_constants.gd` per system. GDD numbers are starting values; tuning is a commit (AD-9). There are no tuning files.
- **A night's content** (timetable, section count, starting parts, names, hints, lines) is a `NightDef` built in `night_defs.gd`, never constants and never a `.tres`.
- Settings are read through the `WatchSession` a screen was handed. Launch switches are parsed once into `LaunchOptions`. Nothing reads a global.
- **Assets:** the game's sounds live under `game/audio/watch/`, each folder with its own `CREDITS.md`. Cry clips: `<freesound id>_<author>_<n>.wav` in `game/audio/watch/cries/<level>/`, each with an entry in that folder's `loudness.json`. A `placeholder_*.wav` never sits beside real clips. Raw recordings stay in `source_audio/`, outside the Godot project.

### Testing Rules

- **No test framework** (AD-27). One test file per system, `game/tests/watch/test_<system>.gd`, extending `TestCase` (`tests/test_case.gd`); tests that need a night extend `WatchTest` (`tests/watch/watch_test.gd`), which builds test defs and sims and keeps the sim's `WatchFaults` in `_faults`. The runner finds every `test_*.gd` and every `_test_<topic>()` by itself. A test runs to its end in one go: no `await`, and a script error inside an expect window fails it. The ear test's tests are in `tests/ear_test/test_ear_test.gd`.
- Assert with `_check(name, ok, detail)`. Any engine error or warning during the run fails the suite; a test that provokes one on purpose wraps it in `_expect_begin()` / `_expect_end(name, [[kind, text, count]])`.
- **Build order for every story** (AD-46): the failing test first, then constants, state, the tick-order step, the rule and its events, shapes and consequences, the sound-and-cue row; only then the view and the sound; then a bot path and a show-me setup. The sim part passes before anything is drawn.
- **Set up a situation only through a `StartState` on the test's own `NightDef`**, then use commands and ticks. Never write sim fields from a test.
- Write spec values literally in the test, with the GDD's value in a comment. Never read them from the constants under test.
- Tests drive the sim by ticks. Outside the sim, swap in `Callable`s and paths (folder listing, clip loader, results folder). No real waiting, no mocks.
- **Every story adds a scripted bot path** to its own situation. A story with no new rule, event or tick step adds none (story 1.7: a screen that only reads the span). The suite fails if any `NightEvent.Kind` or `NightTypes.Reason` has never been produced (AD-63), and bot nights check on every tick that parts are conserved and no threat arrives before its full warning.
- Test seeded logic over many seeds. Tests write only under a `user://..._selftest` folder, and remove it first.
- **Undo each rule before review** (epic 1 retrospective, 2026-11-27). In all seven of epic 1's stories, the review found checks that could not fail or branches no test reached. For every rule, branch and constant the story adds, make a copy of `game/` in the scratchpad, take out or break that one thing in the copy, and run the named test files there. At least one test must go red. Never change the project tree to do this. Several copies can run in parallel. Fix every survivor before the story goes to review, and write the count in the Debug Log (for example "undone 25, caught 25").
- **Headless cannot check** real sound, panning, what is on screen, mouse capture or feel. List those as manual checks for Sonlm in the story, each with a **show-me setup** (`--show=<name>`, in `watch/debug/show/`) that puts Sonlm in exactly that situation (AD-56), on the night or on the planning screen (story 1.7). A story without one is not done. Never report such a check as verified.
- Run `tools/ci.sh` before calling work done. Never commit with `--no-verify`.

### Platform & Build Rules

- **After adding or changing any asset, and on a fresh clone:** `godot --headless --path game --import`. `ResourceLoader.list_directory()` only sees imported files.
- **Non-resource files read at runtime** (JSON, text) are not exported unless listed in the `include_filter` of each preset that needs them. The ear test's two presets must keep exactly their own filter line: one of its tests counts it.
- **Presets:** `Linux` and `Windows` are the ear test's (names kept, feature `eartest`). The game adds two playtest presets (feature `playtest`) in epic 2 and two public ones in epic 8. Keep each Windows and Linux pair in step.
- `tests/*` and `tools/*` are excluded from builds. Public builds also exclude `watch/debug/` and the ear test.
- **In an exported build `res://` is read-only and raw source files do not exist.** Guard editor-only checks with `OS.has_feature("template")`. Write only to `user://`.
- **The playtest log and night recordings are written only with the `playtest` feature or `--log`** (AD-53). A test, a smoke run or a plain editor run writes nothing. Log files are never overwritten (a clash gets `_2`, `_3`), and every row is flushed as it is written. Only `PlaytestLog` writes them.
- Debug tools are guarded by `OS.has_feature("playtest") or OS.has_feature("editor")`; the F3 overlay also needs `--debug`. No cheat keys.
- WAVs import as mono by project default. Do not override that per file for cries.
- **The game's cry clips import uncompressed** (Sonlm, 2026-11-29, code review of story 2.1): `compress/mode=0` in each `game/audio/watch/cries/<level>/*.wav.import`. Godot's default for a `.wav` is 2, Quite OK Audio, which is lossy (measured: its error is 24 to 45 dB under a clip, and it adds up to 20 dB of noise above 16 kHz). A clip cut again keeps its `.import`; a **new** clip's `.import` is written with the default and must be set to 0 and imported again, and `test_watch_cry_library.gd` fails until every cry clip loads as `FORMAT_16_BITS`. After changing it, measure the table again (`--write`, then `--verify`). The ear test's clips keep their own committed setting (frozen). Every other sound of the game chooses when it first arrives (DW-64): never assume the default was chosen.
- **Input:** actions are registered in code from the one table in `InputActions`, by physical position (`physical_keycode`), and shown as the player's keyboard prints them. `project.godot`'s input map stays empty. No rebinding and no gamepad in the one-night game.
- Every night hold has a press-once alternative with the same timing (UX-39), handled inside `HoldRules`; views do not know which is on. Planning's two 1 s holds stay holds.
- Losing window focus pauses the lesson and the night. Pause is an overlay, not a screen change: it resets nothing.
- **No network code.** The public build collects nothing.
- Fresh clone: run `git config core.hooksPath .githooks`, or the pre-commit CI does not run.

### Critical Don't-Miss Rules

**Sound is the game**

- **One kind of cry per level:** shrieks above, sobs inside, whispers below. The ear test's `MIX_CRY_KINDS = true` was a test condition. The game never mixes kinds.
- **Loudness:** every clip plays at its measured gain (one per clip: a clip plays only through its own level). Two cries at the same distance stay within 1 LU. After changing a game clip, a slot or level effect, or a sound setting, run `godot --headless --path game -s res://tools/measure_watch_loudness.gd -- --write`, then the same with `-- --verify`. Never balance with bus volume.
- **Distance loudness is a rule, not the engine's** (AD-6): 0.6 dB per metre along the span only, capped at 15 dB. Players use `ATTENUATION_DISABLED`; `CryMix` sets the gain and the engine only pans.
- **Four cry slots** (AD-5, AD-7). A warning holds a slot for its whole length and may cut the farthest deck cry; a deck cry without a slot skips to its next 8 s mark. At most three falling cries at once.
- Keep the rear-shadow front/back cue, applied per cry in its slot. No HRTF.
- **A wound** (GD-62, GD-66) cuts every sound that has a place by up to 12 dB, growing from nothing ahead or behind to the full cut at that side of the head; cries, the tune and the wind are also dulled. The ally's voice and the warden's hands are never cut. One pure function gives the cut for every sound.
- **The tune** takes a free cry slot before any other deck cry and is never the cry a warning cuts (GD-65).
- No AI voices and no AI-made cries. Every asset allows commercial use and is credited.

**The night screen**

- The night is a first-person screen (`EngineGlobals.ScreenKind.FIRST_PERSON`, mouse captured). Until epic 5's pause overlay, Esc only frees the mouse (`EngineGlobals.capture_mouse(false)`) and a left click takes it back; the night keeps running. Ask `EngineGlobals.mouse_captured()` whether mouse look is on, never `Input.mouse_mode` (with no display it never reads as captured, so nothing built on it can be tested).

- The forearm is `HandsView` (`watch/night/hands.gd`), a child of the warden's camera, drawn over the world (unshaded, no depth test). `night.gd` sends every night button as `NightCommand.press`/`release` from `InputActions.NIGHT_INPUTS`; the warden's node sees input first and swallows the click that takes the mouse back.
- **No HUD at night:** no prompts, bars, rings or icons. The only things drawn over the view are the ally's caption and, if switched on, the centre dot. The F3 overlay is a debug tool and never appears in a session. Until epic 4 story 1, the debug tools also draw a temporary aim aid at the centre of the night view (`watch/debug/aim_aid.gd`, a dot, the word `deck` or `rail`, and a ring for a hold; Sonlm, 2026-11-21): it is removed with the hands and before any gate 2 build (DW-41), and is no precedent for anything drawn over the view.
- No screen shake, no full-screen flash, no camera bob or roll. Nothing flickers faster than 3 times a second. Full-view changes are slow fades.
- **Gray boxes until gate 2 passes.** No art, shader or woodcut work before epic 7. The planning read-out's flat colours (unshaded materials, no light, no texture) are `DESIGN.md`'s palette as Sonlm's M1 re-assigned it (see "Typeface and theme"), not art.
- Pause stops and silences everything (UX-24).

**Decisions**

- Rules and numbers are decided in the GDD and UX decision logs (GD-n, UX-n); structure in the architecture (AD-n). Read the decision log first. GDD draft 0.7 carries the rules the architecture changed (GD-56 to GD-62). If the two still differ on a rule of play, the GDD holds and the difference goes to Sonlm.
- **Deferred on purpose** (AD-55): the woodcut technique, fog and its fallback, pooling, the hands' models, HRTF, gamepad and rebinding, saving, and several spans. An agent that meets one stops and puts options to Sonlm. Silence is not permission to choose.
- A case neither the GDD nor the architecture covers goes to Sonlm as options. Never pick one silently.
- Never claim that newcomers can place threats by ear (only Sonlm was tested), or that the game is deaf-playable (the muted night in epic 8 has not run).

---

## Usage Guidelines

**For AI agents**

- Read this file before implementing any game code, then the sections of `_bmad-output/game-architecture.md` your story touches. Its Executive Summary says how to read it.
- Follow every rule as written. When in doubt, take the more restrictive reading.
- This file is a digest. Where it and the architecture differ, the architecture holds; say so, so this file can be corrected.

**For humans**

- Update when the architecture, the engine version, CI or the folder layout changes.
- Remove a rule once the code makes it obvious.

Last Updated: 2026-11-29 (story 2.1 and its code review: the game's buses, cry library, loudness table and tool; cry clips imported uncompressed; the compare page's one read of the ear test's clips)
