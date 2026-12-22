---
baseline_commit: ec92c97c1e7819ed66d1fcff0e33a7cc9c8cde71
---

<!-- Story 2.7 of epic 2 (The ear). Written by gds-create-story on 2026-12-22 from epics.md draft 0.9. -->
<!-- Validation is optional. Run validate-create-story for a quality check before dev-story. -->

# Story 2.7: The bridge shows where, inside the carried lantern's light, and the flame leans

Status: done

## Story

As the warden,
I want to see the ropes shake, the fog swirl or the dust fall where a warning comes from, and my lantern's flame lean toward it,
so that in the light I can see where a threat is, as well as hear it.

Delivers: GDD Game Mechanics 1 (every sound has a visual cue; the cue modes); Game Mechanics 6 (the carried lantern's reach; the town gate's light). FR28, FR31, FR56 (part); NFR17. GD-9; UX-25, UX-27, UX-29. Architecture A7, A8 (`CueRules`): AD-16, AD-35, AD-45, AD-49. DW-31. Decided 2026-11-28: the gate's light comes in here.

**What a cue is** (for any reader who has not met the word): a sign on the bridge that shows where a warning cry comes from. A cry from below shakes that rail's rope; a cry from above swirls the fog over that section; a cry from inside a pier brings dust down from its stones. The lantern's flame also leans toward the nearest cry. A sign shows only where light falls: within 4 m of the lantern the warden carries, or on the last section and the landing, which the town gate's lamp lights. In the dark there is only the sound.

## Acceptance Criteria

Copied from `epics.md` ("Epic 2: story detail", story 2.7), numbered for the tasks. The Decisions below say how each is read where the text leaves room.

1. **The lantern and what is lit.** Given a night, when it starts, then:
   - the warden carries one lantern, lit, whose light reaches 4 m (oil, the shutter and hung lanterns are epic 4);
   - `light_rules` answers whether a place is lit, flat, by R3: within 4 m of the carried lantern, or on section 6 or the landing (the town gate's light, which cannot be moved or shuttered).
2. **`CueRules`.** Given `CueRules.is_shown(cue_class, lit, cue_mode, lesson_cue)`, where `lesson_cue` is the cue's lesson state (`NONE` at night; `HELD` or `REVEALED` from the lesson, story 2.9), when it is asked for every class, mode and state, then:
   - `HELD` is never shown and `REVEALED` is always shown, self-lit;
   - with `NONE` it gives the architecture's table: `POINTER` where lit in In the light, everywhere (self-lit) in Everywhere, never in Ears only; `PHYSICAL` where lit; `PHYSICAL_GLOW` where lit, and also self-lit in Everywhere; `ALWAYS` always; `EVERYWHERE_ONLY` only in Everywhere;
   - it is the only place that table becomes yes or no;
   - a cue drawn self-lit is an unshaded copy of the cue object (settled 2026-11-28; used by the lesson in 2.9 and by Everywhere from 5.8).
3. **A warning's cue.** Given a warning sounding, when its place is lit, then:
   - its level's cue shows on every tick of the warning, from `WARNING_STARTED` to `WARNING_ENDED`, that its place is lit (walking the lantern away hides it; the log's lit mark, R7, is judged once, at the start): that rail's ropes shake (below), the fog over that section swirls (above), dust falls from that pier's stones (inside);
   - the tune's rail's ropes sway in time with it instead of shaking;
   - the cue comes from sim state, never from whether the audio is playing (a test runs the sim with no audio node and finds the same cues).
4. **The flame.** Given cries sounding, when the carried flame is drawn, then:
   - it leans toward the nearest cry whose place is inside the lantern's own 4 m light and whose lesson state is not `HELD` (a `REVEALED` lesson cry counts), by the flat bearing the sim gives, and stands straight when there is none;
   - in Everywhere (from story 5.8) it leans to the nearest cry anywhere; `light_rules` already answers both.
5. **Comfort.** Given the cue effects and the flame, when they move, then:
   - nothing flashes, nothing flickers faster than 3 times a second, and a self-lit glow does not pulse (NFR17);
   - a test reads every cue view's brightness constants and finds none that changes brightness more than 3 times a second; it cannot see a shader or a noise-driven flame, so the manual check below is the real safeguard.
6. **DW-31.** Given DW-31, when this story's cues are judged, then none of them is meant to be read from more than the lantern's reach, so none needs a far cue of its own.
7. **Bot nights.** Given bot nights walking among warnings of every level, when every tick is checked, then a pointer cue is shown exactly when `CueRules` says, and the flame's lean target is always a cry that is sounding and lit.
8. **The cue views.** Given the cue views, built headless, when they are fed the same ticks, then each cue object is visible exactly when `CueRules` says for its class, its light and the cue mode, and hidden otherwise (a view that ignores `CueRules` fails this).
9. **Manual checks for Sonlm** (`--show=lantern_cues`; M1 to M14 below): walking with the lantern near a rail, a section and a pier while each level's warning sounds. Each cue is seen inside the light and not beyond it, and goes when the lantern is walked away. The flame's lean points the right way. Nothing flickers or flashes. Then the same on section 6, by the gate's light, with no lantern needed.

## Decisions for this story

Readings taken while writing the story, where the documents leave room. Each is a starting point and can be overruled. The numbers rest on scratch trials in a copy of `game/` at `32fed19` ("Trial results"). (The code review of 2026-12-22 changed four points, each Sonlm's choice, marked where they stand: D7's table, D11's direction, D16's lean and D18's sway.) The three marked **(asked)** were put to Sonlm as options on 2026-12-22, with rendered pictures; "Decisions taken with Sonlm" has what was offered and what was declined. Sonlm chose the recommended option each time.

**The three that were asked**

- **D1. The night is dim. (asked)** Sonlm chose "B: Dim": beyond the lantern the bridge's shapes can just be made out. It stands in for the faint glow the fog will give in epic 7.
  - `watch/night/night.tscn`: the `DirectionalLight3D` node is taken out, and the environment's `ambient_light_energy` goes from 0.6 to **0.06**. The ambient colour (0.6, 0.6, 0.65) and the black background stay. Nothing else lights a night but the lantern (D16) and the gate's lamp (D17).
  - It applies to **every** night scene: the epic 1 setups (`walk`, `strip`, `gaps` and the rest) and the listening setups go dim with it. The planning screen has its own camera and no light, and is not touched.
  - A test reads the night scene: no `DirectionalLight3D` anywhere under it, ambient energy 0.06 written out, background black.
  - What this changes that Sonlm has already judged: DW-31's "planks are read within roughly 10 m" was judged in the plain light. In the dim night planks are read as far as the lantern lights them (4 m) and only as faint shapes beyond. M13 and M14 put that to Sonlm on the laptop; say so in DW-31.
  - `HandsView` (the forearm) is unshaded and the caption and the aim aid are canvas layers: none of them changes.
- **D2. Gray pieces stand in for fog and dust, and a plain gate is drawn. (asked)** Sonlm chose "Gray pieces as shown". Fog and stonework are epic 7's (AD-55); until then:
  - **Above** (`fog_swirls`): five pale slats on a ring, turning slowly, over the middle of the section's deck.
  - **Inside** (`dust_falls`): small pieces falling down the far pier's wall, which rises 3 m at the span's far end. The town pier's top is the landing, at deck level, and shows no wall; so a plain **gate** is drawn at the landing's town edge (two posts and a beam, with the gate's lamp under the beam), and the town pier's dust falls in the gate's opening.
  - **Below** (`ropes_shake`, `ropes_sway`): the rail's own rope moves. Nothing new is drawn.
  - Sizes, places and speeds are under D17 and D18. They are gray-box values, as shown on the option page, and not rules.
- **D3. No cue shows in the ten listening setups. (asked)** Sonlm chose "No signs in them". `cry_turn`, `cry_rooms`, `cry_distance`, `warning_grappler`, `warning_diver`, `warning_nest`, `warning_tune`, `four_warnings`, `ambience` and `ally_calls` exist to judge a sound by ear, and their speaker listens are owed (DW-75).
  - They run in the game's own cue mode **Ears only**: `ShowSetups.EARS_ONLY: Array[StringName]` lists the ten, and `DebugTools.prepare_night()` queues `NightCommand.set_option(NightTypes.Option.CUE_MODE, NightTypes.CueMode.EARS_ONLY)` for each of them through `night.command()`, as it queues two commands for `caption` today. The command is taken in step 1 of tick 0, before step 5 starts anything.
  - They keep the lantern (the def's fact, D4), so the deck is lit where the warden walks. No rope shakes, no slat or dust shows, and the flame stands straight.
  - For the ally, Ears only is In the light (story 2.6 D6), so every call in them is as it was: T12 holds the traces of the ten setups the same before and after this story.
  - `caption` and the epic 1 setups are not in the list: they have no warning, so no cue can show.
  - `ShowSetups.NO_BED` is not touched. Add to DW-75: the speaker listens will be made in the dim night, with a lantern, in Ears only.

**The sim**

- **D4. The carried lantern is a fact of the night: `NightDef.carried_lantern: bool`.** Default `false`; `NightDefs.one_night()` sets it `true`, so every night the game can open has the lantern (the listening round of story 2.10 is a def that leaves it false: "no lantern"). A bare `NightDef` (a test's `_def_with()`) has none unless the test sets it, so the sim tests that exist are not moved.
  - It is lit whenever it is carried: oil, the shutter and hanging it on a pole are epic 4, which will replace this switch with the lanterns' own state. Nothing is stored in the sim for it now.
  - **Its flat place is the warden's feet** (`sim.warden.position`, x and z), also while climbing, edging and crossing: the GDD has the warden keep the lantern in hand, lit, through every hold, climb and crossing.
  - A test walks every def the game can open and writes out which have the lantern: all of them but `gate_cues` (D21).
- **D5. "Lit" is flat distance, worked out and never stored (AD-16, AD-35; R3).** New `watch/sim/light_constants.gd` (`LightConstants`): `CARRIED_REACH: float = 4.0` (GDD Game Mechanics 6, GD-44: light reaches 4 m from the carried lantern; metres). New `watch/sim/light_rules.gd` (`LightRules`), static and pure:
  - `in_carried_light(point: Vector3, feet: Vector3, carried: bool) -> bool`: false with no lantern; otherwise the flat distance (x and z only) from `feet` to `point` is 4.0 m or less. **Exactly 4.0 m is lit** ("reaches 4 m"); a test fails a point at 4.01 m that reads lit and a point at 4.0 m that reads dark. Compare squared distances.
  - `in_gate_light(point: Vector3, geometry: SpanGeometry) -> bool`: the point's world z lies from the far edge of the **last** section (`geometry.world_z(geometry.section_start(n))`, asked of the geometry: no literal 6, AD-42) to the landing's town edge (`geometry.landing_box().end.z`), both edges counted. Only z is read: the gate's light covers the last section and the landing from rail to rail, and nothing of the night lies beside them.
  - `lit(point, feet, carried, geometry) -> bool`: either of the two.
  - Height is never read (R3). The drawn lights are sized to end where these rules end (D16, D17), but no rule reads anything drawn.
- **D6. The point that is lit or dark: `SpanGeometry.cue_point(level, section, side, pier) -> Vector3`.** R3: "the point on the span at or under it". It is the x of `cry_place()` and the z of `world_z(cry_along())`, at deck level (y 0):
  - below: the rail's edge at the middle of its section; above: the middle of the section's deck;
  - inside: the middle of the span's end at that pier (the far pier: along 0; the town pier: the span's town end, which is the last section's edge and so always in the gate's light).
  - This is not the point the facing rule uses for a nest (`cry_place()`, the pier's centre, 2 m beyond the span: story 2.6 D4). Facing asks where the sound is; this asks where on the span its sign is seen, which is the pier's wall at the span's end. Say so in the function's comment.
- **D7. The answer has three values: `NightTypes.CueShow { HIDDEN, SHOWN, SELF_LIT }`.** A yes or no cannot say "self-lit", and the views need it. New `watch/sim/cue_rules.gd` (`CueRules`), static and pure:
  - `show(cue_class: NightTypes.Cue, lit: bool, cue_mode: NightTypes.CueMode, lesson_cue: NightTypes.LessonCue) -> NightTypes.CueShow` **is the table**, and the only place it is written:

    | Lesson state | Class | In the light | Everywhere | Ears only |
    |---|---|---|---|---|
    | `HELD` | any | `HIDDEN` | `HIDDEN` | `HIDDEN` |
    | `REVEALED` | any | `SELF_LIT` | `SELF_LIT` | `SELF_LIT` |
    | `NONE` | `POINTER` | lit: `SHOWN`; dark: `HIDDEN` | `SELF_LIT`, lit or dark (code review, Sonlm 2026-12-22; it was `SHOWN` where lit) | `HIDDEN` |
    | `NONE` | `PHYSICAL` | lit: `SHOWN`; dark: `HIDDEN` | the same | the same |
    | `NONE` | `PHYSICAL_GLOW` | lit: `SHOWN`; dark: `HIDDEN` | lit: `SHOWN`; dark: `SELF_LIT` | lit: `SHOWN`; dark: `HIDDEN` |
    | `NONE` | `ALWAYS` | `SHOWN` | `SHOWN` | `SHOWN` |
    | `NONE` | `EVERYWHERE_ONLY` | `HIDDEN` | `SHOWN` | `HIDDEN` |

  - `is_shown(cue_class, lit, cue_mode, lesson_cue) -> bool` is `show(...) != HIDDEN`: the criterion's function, kept by name.
  - `REVEALED` is self-lit even where light falls: the criterion says "always shown, self-lit", and one look for a revealed cue is simpler than two.
  - `NightTypes.Cue` gains `PHYSICAL_GLOW` and `EVERYWHERE_ONLY` (the table needs every class; no row of `SoundCues` has either yet). Every `match` on a class, a mode or a lesson state names every value with no `_:` arm; the return after the match is `HIDDEN`, and a test walks all 90 cells against the table above written out, so a missing arm is seen.
- **D8. The lesson's cue state is a base fact of each of the dead: `DeadState.lesson_cue`.** `NightTypes.LessonCue { NONE, HELD, REVEALED }`, default `NONE`, in `DeadState.values()` and so in the checksum.
  - `WarningStart.with_lesson_cue(state)` (shaped like `with_first_cry_only()`, in `values()`) asks for it; `DeadRules.at_rest()` keeps it and `DeadRules.start_warning()` copies it onto the `DeadState`. A value that is no `LessonCue` is `dead.bad_start` (`DeadRules.start_problem()`), and the entry is dropped.
  - It is a test's and a show-me setup's tool here. Story 2.9's `lesson_rules` will set and change it (`HELD` until the third unfaced playing, then `REVEALED`). A timetable entry never has it.
- **D9. Which warnings have a cue, and on which ticks.** One of the dead has a pointer cue on every tick it is in `sim.dead` **in its warning phase** (`DeadState.Phase.WARNING`: ask the phase, so that epic 3's later phases do not inherit a warning's cue, as DW-79 found for the ally's marks). It joins `sim.dead` on the tick `WARNING_STARTED` is emitted and has left it when `WARNING_ENDED` is emitted, so a warning begun on T of N ticks has its cue on the N ticks T to T + N − 1.
  - **"Sounding" means the warning is running** (its slot is held, as the architecture's "the sim's voice rules say is sounding"), not that a clip is playing at that moment. So a nest's cue and the flame's lean do not drop out in the quiet between two sobs, and a warning asked for with `first_cry_only` keeps its cue for its whole length, as "a cue lasts for the whole of its warning" reads.
  - The cue is the one its cry's row names: `SoundCues.row(DeadRules.cry_sound(kind))`, columns `CUE` and `CUE_CLASS`. A Grappler `ropes_shake`, a Diver `fog_swirls`, a nest `dust_falls`, the returner `ropes_sway`, all `POINTER` today. Read the class from the row; do not write `POINTER` into the rule.
  - The straining rope's row also names `ropes_shake`. A Grappler's rope already shakes for its whole warning, so that row needs nothing of its own. For the returner the rope **sways for the whole warning**, the 1.7 s of straining rope too: the sway is what tells the eye which of the dead this is.
- **D10. One pure function lists what is shown: `CueRules.pointers(dead: Array[DeadState], feet: Vector3, carried: bool, cue_mode: NightTypes.CueMode, geometry: SpanGeometry, ticks: NightTicks) -> Array[CuePointer]`.** For each of the dead in its warning, in `sim.dead` order: its cue point (D6), `LightRules.lit()` of it, `show()` of its row's class with its lesson state; every one that is not `HIDDEN` is one `CuePointer`.
  - `CuePointer` (`watch/sim/cue_pointer.gd`, plain data, never stored): `dead_id`, `cue` (the row's cue id), `show` (`SHOWN` or `SELF_LIT`), `level`, `section`, `side`, `pier`, and `run` (the ticks the warning has run: `DeadRules.warning_ticks(kind, ticks) - ticks_left`, as its score counts them).
  - The views and the bot's check ask this one function. Nothing else decides whether a pointer cue shows.
- **D11. The flame's lean: `LightRules.lean_target(dead, feet, carried, cue_mode, geometry) -> int`** (a dead id; 0 for none), pure. The lean is a pointer cue (GDD cue-mode table: "leaning flames"), so it follows the same table:
  - No lantern: 0.
  - A candidate is one of the dead in its warning whose cue point is **in reach** and whose `CueRules.show(its row's class, true, cue_mode, its lesson_cue)` is not `HIDDEN`. In reach means `in_carried_light()` of its cue point, the lantern's **own** light (the gate's light does not count: "inside its own light"); in Everywhere every point is in reach ("the nearest cry anywhere").
  - So in Ears only there is no candidate but a `REVEALED` cry in the lantern's light (`show()` gives that one self-lit in every mode; corrected by the code review); a `HELD` cry is never one; a `REVEALED` cry is one only inside the lantern's light, like any other (the criterion's words, read plainly: "inside the lantern's own 4 m light and ... not `HELD`"). Whether a revealed lesson cry should pull the flame from farther off is story 2.9's to ask; it would be one line here.
  - The target is the candidate whose cue point is nearest to `feet`, flat; of two equally near, the one with the lower id.
  - `LightRules.lean_bearing(feet: Vector3, point: Vector3) -> Vector2`: the flat unit direction (x, z) from the feet to the point; `Vector2.ZERO` when they are less than 0.01 m apart flat (a cry straight over or under the lantern has no flat direction, and the flame stands straight). The view asks it with the place the target's sign is drawn at, `SpanGeometry.sign_point()` (code review, Sonlm 2026-12-22; it was the target's cue point): the same place but for a nest, whose dust falls 0.1 m in front of the far pier's wall and, for the town pier, in the gate's opening at z 3.3.
- **D12. Nothing new is stored, ticked or emitted.** Step 10 ("Lanterns, oil and what is lit") stays empty: what is lit is worked out when asked (AD-35), and its comment says so and that oil arrives in epic 4. No event is added: a cue is state, not something that just happened (AD-49), so the trace of every night is unchanged, and a test holds that. The only new stored fact is `DeadState.lesson_cue` (D8).
- **D13. The caption asks the table too.** Criterion 2 calls `CueRules` "the only place that table becomes yes or no", and a caption is the `ALWAYS` class. `NightCaption` shows a line only if `CueRules.is_shown()` of that line's row's class says so (with `lit` false, the night's cue mode and `NONE`). It always does today; a test shows the caption in all three modes, and the undo list makes `ALWAYS` hidden in Ears only and must see that test fail. Nothing the player sees changes.
- **D14. Two of the dead at one rail** (a Grappler and the returner under the same rope, as the bot's `calls` path has them): the rope **sways** if any pointer on it is `ropes_sway`, else it shakes. One rope, one movement.
- **D15. A cry from below where there is no rope.** A `StartState` or a timetable can put a Grappler under a rail whose rope is stripped, or on a fallen section. `CueRules.pointers()` still lists it (the rule does not read the span), and the view has nothing to shake, so nothing is drawn. The GDD's answer is the deck hook, whose sign is rattling planks, in epic 3. Open **DW-80** for it (owner: stories 3.1 and 3.2), and hold today's behaviour with a test so it is a known gap and not a surprise.

**The views**

- **D16. `LanternView` (`watch/night/lantern_view.gd`): the lantern in the hand, its flame and its light.** Made by the night only when the def has the lantern, after the forearm; a consumer.
  - **The gray-box lantern** is a child of the warden's camera, like the forearm: a dark body `BODY_SIZE` (0.05, 0.08, 0.05) at `PLACE` **(0.40, −0.22, −0.6)** in the camera's space, and on its top a flame `FLAME_SIZE` (0.02, 0.055, 0.02). Both unshaded and drawn over the world (as `HandsView`'s materials are): body (0.25, 0.22, 0.2), flame (1.0, 0.82, 0.45). Trial: on a 1280×720 canvas it covers columns 921.5 to 986.8 and rows 456.1 to 572.1, clear of the forearm (columns 446.6 to 833.4) and 23 rows above the caption's band (rows 595 to 648). **The option page showed it at (0.36, −0.26, −0.6), where it reaches row 604.8, into the band:** it is built 4 cm to the right and 4 cm higher than Sonlm saw. M12 puts its place to Sonlm.
  - A test projects its bounds, the flame at its full lean both ways included, as `test_hands_view.gd` projects the forearm: lowest row 589 or less (6 px above the band), and its left edge right of the forearm's right edge, at 1280×720, 1680×720 and 1280×960. It fails at `PLACE.y` −0.26.
  - **The flame's lean** follows the sim: each tick the view asks `LightRules.lean_target()` and `lean_bearing()`, turns the flat bearing into the camera's own space (the lantern turns with the view; the lean is a direction in the world, turned besides by the line from the eye to the lantern, 33.7°, so that left is drawn left and right right: code review, Sonlm 2026-12-22), and eases the flame toward it: `LEAN_MAX_DEG` 35, `LEAN_EASE` 0.15 of the remaining way each tick. With no target it eases back upright. Eased in `on_tick()`, not in `_process()`, so a pause freezes it. The flame does not flicker, shrink or sputter (epic 4's oil brings the sputter).
  - **The light** is one `OmniLight3D`, a child of the warden's node (it follows the blended place, not the camera's pitch), `LIGHT_HEIGHT` 1.15 m over the feet: colour (1.0, 0.78, 0.5), `light_energy` 1.6, `omni_attenuation` 0.5, no shadow. **Its `omni_range` is worked out from the rule, never written:** `sqrt(LightConstants.CARRIED_REACH² + LIGHT_HEIGHT²)`, 4.162 m, so the pool on the deck ends 4 m from the feet (trial: the deck's red channel 80 at 3 m, 47 at 3.5 m, 2 at 4 m, 0 at 4.5 m). A test holds the formula with the numbers written out.
  - DW-6 (how the flame is carried and how far it must lean to be read) stays epic 7's. This is its gray box; M6 and M7 say whether the lean can be read at all.
- **D17. `LandingView` (`watch/night/landing_view.gd`): the gate and its lamp.** The architecture's file for the landing; story 2.8 adds the tally board to it. A `Node3D` the night makes after the span view. It is not a consumer yet: nothing on it changes.
  - Shapes from `SpanGeometry` (new, each in the landing's own terms so a 4-section night has them too): `gate_post_boxes() -> Array[AABB]` (two posts 0.6 × 3.2 × 0.6, centred 2.8 m either side of the centre line and 0.3 m in from the landing's town edge, so each stands wholly on the pier and just outside the landing's walkable width; the option page had them 2.6 m out, 0.2 m inside that width, and on the town edge itself, overhanging the pier's end by 0.3 m), `gate_beam_box() -> AABB` (6.2 × 0.5 × 0.6 across their tops, its middle 3.45 m up), `gate_lamp_place() -> Vector3` (the centre line, 0.9 m in from the town edge, 2.9 m up: (0, 2.9, 3.1) on the one-night span, 0.3 m in front of the beam's face toward the span). Gray boxes: stone (0.3, 0.3, 0.3); the lamp a small unshaded box of the flame's colour just above its place.
  - **The lamp's light** is one `OmniLight3D` at `gate_lamp_place()`: the lantern's colour, `light_energy` 4.0, default attenuation, no shadow. **Its `omni_range` is worked out:** the distance from the lamp to the deck at the far edge of the last section, 8.60 m on the one-night span (trial with the lamp 0.3 m nearer the town and a range of 9.0: the deck's red channel 133 at the span's town end, 37 at 4 m onto section 6, 3 at its far edge, 0 beyond). So the pool ends where `in_gate_light()` ends.
  - The gate is drawn by the night look only. The plan look draws no pier and no landing (story 1.7 D4), and `test_span_plan_view.gd` already fails on a light under the span view: keep the gate and both lights out of `SpanView`.
  - The gate blocks nothing: the warden cannot walk past the landing's edge anyway, and `LookRules` is not told of it.
- **D18. `CueViews` (`watch/night/cue_views.gd`): the three kinds of cue object.** A `Node3D` the night makes after the lantern; a consumer. Each tick it asks `CueRules.pointers()` and reconciles (AD-49). It reads no event.
  - **What it shows, by name.** Slats and dust are one node per pointer, named `<cue>_<dead id>` (`fog_swirls_3`), made when missing and freed when its pointer is gone. A rope pointer makes no node while it is `SHOWN` (the rope is the section's own, and the view only shifts it); `SELF_LIT`, its unshaded copy is a node of that name. **`CueViews.shown() -> Array[StringName]`** lists, in pointer order, the name of every cue it is drawing this tick: each node it holds, and each rope pointer whose rope it shifted. It is built from what the view did, never copied from the pointer list, so criterion 8's test can fail. Two pointers on one rope (D14) are two names and one moving rope; a pointer at a rail with no rope (D15) is no name.
  - **Every movement is a pure function of the pointer's `run`** (static functions of the view, tested with numbers written out). No timer, no `_process()`, no random draw: a pause freezes it, two runs draw the same, and a test can ask where a piece is on tick 100.
  - **Shake** (`ropes_shake`): the rail's rope moves sideways by `SHAKE_REACH` 0.06 m × `sin(TAU × SHAKE_HZ × run / 60)`, `SHAKE_HZ` 2.5, times a slow swell, `0.8 + 0.2 × sin(TAU × SHAKE_SWELL_HZ × run / 60)` with `SHAKE_SWELL_HZ` 0.7 (so between 0.6 and 1.0 of the reach; the option page's loop swelled between 0.2 and 1.0). The rope is `SectionView`'s: it gains `shift_rail(side, x)`, which moves a standing rail's rope from its place by `x` (0 puts it back), and `SpanView` hands out a section's view. A rope whose pointer is gone is put back the same tick.
  - **Sway** (`ropes_sway`): `SWAY_REACH` 0.10 m, swinging to the other side at each beat of the tune (D19), eased with a cosine between two beats. Slower and wider than the shake, so the two do not look alike (M5). Over the last half second of the warning it dies down to rest (code review, Sonlm 2026-12-22).
  - **Swirl** (`fog_swirls`): five slats 0.7 × 0.04 × 0.25, pale (0.78, 0.78, 0.8), evenly on a ring of radius 1.0 around `SpanGeometry.fog_swirl_place(section)` (new: the deck's middle, `FOG_SWIRL_HEIGHT` 2.4 m up; the cry itself stays 4 m up), each lifted by up to 0.1 m around the ring, the ring turning `SWIRL_HZ` 0.2 turns a second.
  - **Dust** (`dust_falls`): pieces 0.1 m across, (0.7, 0.68, 0.64), along `SpanGeometry.dust_line(pier) -> Array[Vector3]` (new: the top of the far pier's wall facing the span, 12 places 0.4 m apart, 3.0 m up and 0.1 m in front of it; for the town pier 8 places under the gate's beam, 0.63 m apart, 0.1 m in front of the gate's face toward the span). Each falls from its place to the deck over `DUST_FALL_S` 2.2 s, faster as it falls, and starts again; the pieces are 0.37 of a fall apart in time.
  - **Shaded and self-lit.** For `SHOWN` the slats and the dust are ordinary shaded gray boxes: what light falls on them is what shows them. For `SELF_LIT` each is the same object with an unshaded material in one steady colour, `SELF_LIT_COLOR` (0.42, 0.42, 0.45) (criterion 2: "an unshaded copy"); for a rope the view draws an unshaded copy of it at the rope's shifted place. Nothing else is revealed. The GDD's "made out from 15 m" is a starting value tuned on the muted night (epic 8); M11 is a first look.
  - **Every rate is a named `_HZ` constant** (or a `_S` length for the fall), and a test reads them all: none over 3.0 a second, and the self-lit colour is one constant with nothing that changes it (criterion 5). No shader, no particles node, no noise.
  - **How "3 times a second" is counted: whole cycles.** A rope shaking at 2.5 Hz goes out and back two and a half times a second; it passes its rest place five times, and that is not five flickers. NFR17 is about light that flashes: nothing here changes its own brightness at all (each material is one steady colour), and no movement repeats more than 3 times a second. So T13 counts whole cycles of a movement, and looks for a change of brightness only over a window that holds the movement's whole sweep. Do not slow the shake to pass a count taken another way: Sonlm chose it from the loop.
  - **The drawn light ends sooner higher up, and that is expected.** The lantern's light is 1.15 m up with a range of 4.162 m, so it reaches 4.0 m flat on the deck, 3.97 m at the slats' 2.4 m and 3.73 m at the top of the far pier's wall. A sign the rule calls shown at 3.9 m can be nearly dark at its top. The rule is the deck's 4 m; do not widen the light to fit the tallest sign. T13 records what a frame shows at 3.9 m and at 3.0 m.
- **D19. The tune's beats are content: `watch/content/tune_beats.gd` (`TuneBeats`).** `TICKS: Array[int] = [0, 51, 93, 153, 198]` (where each of the stand-in phrase's five notes begins: its notes last 0.85, 0.70, 1.00, 0.75 and 1.00 s) and `PHRASE_TICKS: int = 258`. After the phrase the beats repeat from its top, so the rope keeps swaying under the straining rope's 1.7 s.
  - A test reads the `PHRASE_NOTES` line of `tools/make_watch_stand_ins.py` as text and fails if the beats are not the notes' starts in ticks, and if `PHRASE_TICKS` is not the sim's clip length. The real tune (story 5.9) brings its own beats: add that to DW-69.
- **D20. `night.gd`.** The consumers in order: span view, warden, forearm, **the lantern** (if the def has one), caption, **the cue views**, cries, placed sounds, bed. `LandingView` is added after the span view. The warden's node still comes before the two placed audio nodes. `lantern_view()` and `cue_views()` hand the two out for tests and the debug tools (null before `setup()`; `lantern_view()` null for a night with no lantern).

**Debug, the bot and the setups**

- **D21. Three setups** (26 in all), each built from `one_night()`, so the ally calls in them and the wind plays: say so in each one's text.
  - **`lantern_cues`**: a full span, the warden mid-span (`WARNING_ALONG`, 15 m) facing the far pier. Five rounds of 75 s (`CUES_ROUND_TICKS` 4500), each: a Grappler under the left rail of section 3 on tick 60; a Diver over section 3 on 600; the returner under the right rail of section 3 on 1260; a nest in the far pier on 1800 (its 40 s end on 4200). From where the warden starts the left rail's point is 3.54 m away, the deck's middle 2.5 m and the right rail's 3.54 m: all three lit with no step taken, and dark after one step back toward the town for the rails. The far pier is 15 m off: its dust shows once the warden is within 4 m of the span's far end.
  - **`gate_cues`**: the same four on the **last** section and in the **town** pier (the section asked of the def), the warden on the middle of the last section, and `carried_lantern` false: no lantern, no flame, no light but the gate's. Also, on tick 960 of each round, a Grappler under the left rail of the section before the last: it gets no sign, which shows where the gate's light ends.
  - **`cues_everywhere`**: as `lantern_cues`, but the Grappler and the returner are under the rails of section 1, the Diver over section 5 (behind), and `DebugTools.prepare_night()` queues the cue mode Everywhere. From mid-span every sign is in the dark and self-lit, and the flame leans to the nearest cry anywhere.
  - **A departure from criterion 9's text,** which names one setup. Proving that section 6 needs no lantern takes a night without one, and the self-lit copy cannot be judged in a night where nothing is self-lit. Wording owed (DW-62).
- **D22. The bot path `NightBot.cues`, and `CueCheck`.** Scripted, no seed changes it: one seed for each def, in `_seeds_of()`, with the test that two seeds give the same events.
  - It sets `carried_lantern` on the def it is handed. Section `a` is 2. The warden starts on the edge between sections 2 and 3 (along 10) and stands until tick 450; walks to along 2.0; walks back by about tick 1400. Warnings, by `StartState`: tick 30 a Grappler under the left rail of `a`; 120 a nest in the far pier; 210 a Diver over the last section (the gate's light); 300 the returner under the right rail of `a`; 780 a Grappler under the left rail of the section before the last (never lit). Commands: Everywhere on tick 700, Ears only on 1000, In the light on 1200. It runs 2600 ticks.
  - So it reaches: a pointer lit by the lantern, one lit by the gate with the lantern far away, one that is hidden as the warden walks off and one that appears as the warden walks up, a self-lit one, none at all in Ears only, and a lean target that changes (the Grappler, the returner, none, the nest).
  - The ticks are from this model, not from the engine: the reach test writes its expected pointers and targets out at chosen ticks, and the first run settles any that differ (say which, and why, in the Debug Log).
  - **`CueCheck`** (`tests/watch/cue_check.gd`, test help like `GateCheck` and `AllyCheck`: no `_test_` function) follows a night by its events (`WARNING_STARTED`, `WARNING_ENDED`) and plain values, with its own arithmetic written out (4.0 m; the last section's far edge from the section count; the table as a literal dictionary), and holds on every tick:
    - `CueRules.pointers()` lists exactly the warnings its own table shows, each with the right cue id and `SHOWN` or `SELF_LIT` (`missing:`, `extra:`, `wrong:`);
    - no pointer names one of the dead whose warning has not started or has ended (`stale:`);
    - `LightRules.lean_target()` is 0 or a warning that is running and, unless the mode is Everywhere, within 4.0 m of the feet (`lean:`), and no nearer candidate exists (`nearer:`);
    - with no lantern the target is 0 (`no_lantern:`).
  - It runs on every tick of every bot path, with counts (shown, self-lit, hidden, leaned): a test that uses it must read its counts, or it passes on a night with no cue. Each line has its can-fail case in `test_bot_nights.gd`.
- **D23. Not in this story.** Oil, the shutter, hung lanterns and their 5 m (epic 4). Diver targeting by light (epic 3). The tally board and the ally's shape on the landing (2.8). The lesson, which sets `HELD` and `REVEALED` (2.9). The round's def with no lantern (2.10). The log's lit mark (2.11; it will call `LightRules.lit()`). The Visual cues setting and its copy into a night (5.8). The hum's lean (5.3, 5.4). Rattling planks at a deck hook, footsteps and bowing planks that glow (epics 3 and 8). The wind's own cue, `fog_drifts`: its class `PHYSICAL` is in the table, but the fog it would move is epic 7's, and nothing draws it. Real fog, stone and the flame's final place (epic 7; DW-6). Pause.

## Tasks / Subtasks

Build order (AD-46): the failing tests first; then the constants, the types, the state and the rules; the sim part passes before anything is drawn; then the geometry, the scene's light and the views; then the bot path and the show-me setups.

- [x] **T0. Baseline** (all ACs)
  - [x] `pgrep -fa "ci.sh|run_tests|godot"` first: never two engines on this tree. (Another project on this server also runs Godot; leave its processes alone.)
  - [x] Run `tools/ci.sh` on the untouched tree, in the background (about 19 min). Record in the Debug Log: tests, expected, show-me setups, the loudness spread, the time. Expect 5174 tests and 23 setups, as `734c7db` had.
  - [x] Before any code changes, save the traces of all 21 night setups (every setup but `readout`, which opens planning, and `cry_gallery`) (`godot --headless --path game --fixed-fps 60 -- --frames=<n> --show=<name> --trace --seed=1`, the ten listening setups long enough for two rounds) for T12. Compare event lines only: a trace's `GAME_LEFT sounding=N` line varies with the wall clock.
  - [x] While CI runs, build in a scratch copy of `game/` with its own `XDG_DATA_HOME` (copy once the CI's import step is past). Build the whole story there and `rsync -rc --exclude .godot/` it over at the end. The scratch tools of earlier sessions may still be in `/tmp/claude-1000/s/*/scratchpad/scripts/` (`runner.gd`, `t.sh`, `undo.py`, `warn_check.sh`, `load_all.gd`, `smoke.sh`): look before writing them again.
- [x] **T1. Failing tests first, and the list of tests the change moves** (AC 1 to 4) Order kept for `test_light.gd` and `test_cues.gd` (seen not loading before the code). Not kept for the others: `test_tune_beats`, `test_night_look`, `test_lantern_view`, `test_cue_views`, `cue_check.gd` and the added tests of older files were written after their code; the undo pass is what shows they can fail.
  - [x] `test_light.gd` and `test_cues.gd` (new), with their spec values written out ("Tests"). Run them from a scratch runner, see them fail or not load, and record which. Say on this line for which other test files this order was kept and for which not.
  - [x] Make a throwaway copy in which `NightDefs.one_night()` also pushes a warning, and another in which `DeadRules.start_warning()` does: the runner's logger check fails exactly the files that open a real night or start a warning. Those lists, in the Debug Log, are what "Tests that pin what changes" must cover.
- [x] **T2. Constants, types and data** (AC 1, 2; D4, D5, D7, D8): `watch/sim/light_constants.gd`; `NightTypes.Cue` (two values more), `CueShow`, `LessonCue`, with the header comment; `NightDef.carried_lantern` and `NightDefs.one_night()`; `DeadState.lesson_cue` in `values()`; `WarningStart.with_lesson_cue()` in `values()`; `DeadRules.start_problem()`, `at_rest()`, `start_warning()`; `watch/sim/cue_pointer.gd`.
- [x] **T3. The geometry** (AC 1, 3; D6, D17, D18): `SpanGeometry.cue_point()`, `fog_swirl_place()`, `dust_line()`, `gate_post_boxes()`, `gate_beam_box()`, `gate_lamp_place()`, each with its named constants and its `##` line.
- [x] **T4. The rules** (AC 1 to 4; D5, D7, D9 to D12): `watch/sim/light_rules.gd` (`in_carried_light()`, `in_gate_light()`, `lit()`, `lean_target()`, `lean_bearing()`); `watch/sim/cue_rules.gd` (`show()`, `is_shown()`, `pointers()`); `night_sim.gd`: the comments of step 10 and of `cue_mode`; the comments that say cues are "story 2.7's" (`sound_cues.gd`, `night_types.gd`, `span_geometry.gd`).
- [x] **The sim part is green here** (`test_light`, `test_cues`, `test_dead`, `test_night_sim`, `test_span_geometry`, `test_sound_cues`), before T5.
- [x] **T5. The night's light** (AC 1; D1): `night.tscn` (the directional light out, ambient energy 0.06); `night.gd`'s header comment, which still says "plain light"; the test of the scene.
- [x] **T6. The gate** (AC 1; D17): `watch/night/landing_view.gd`; `night.gd` adds it after the span view.
- [x] **T7. The lantern** (AC 1, 4; D16): `watch/night/lantern_view.gd`; `night.gd` (made only when the def has the lantern; `lantern_view()`).
- [x] **T8. The cue views** (AC 2, 3, 5, 8; D13, D14, D15, D18, D19, D20): `watch/content/tune_beats.gd`; `SectionView.shift_rail()` and `SpanView`'s way to a section's view; `watch/night/cue_views.gd`; `night.gd` (`cue_views()`, the order of consumers); `caption.gd` asks `CueRules`.
- [x] **T9. The bot** (AC 7; D22): `NightBot.cues` in `paths()`; `tests/watch/cue_check.gd`; in `test_bot_nights.gd` the per-tick check on every path, its can-fail tests, the reach test of the new path with its ticks written out, `_seeds_of()` and the two-seeds test. Record the bot file's run time before and after (a sim tick costs about 0.3 ms: the new path is 2600 ticks on each of two defs).
- [x] **T10. The show-me setups** (AC 9; D3, D21): the three rows and builders with named constants; `ShowSetups.EARS_ONLY`; `DebugTools.prepare_night()` (Ears only for the ten, Everywhere for `cues_everywhere`); the test that says which nights have the lantern (D4).
- [x] **T11. Docs**
  - [x] `game/WATCH.md`: a section "The lantern, the gate's light and the cues" (what a cue is; the 4 m and the gate's light as rules; the three cue modes and what each shows; that the night is dim and why; the gray-box stand-ins and that they are not art); the three setups in the form Sonlm uses (*Debug > Customize Run Instances > Main Run Args*: `-- --show=lantern_cues`), what each plays, tick by tick, **everything that sounds in it** (the ally's tones and words, the wind), and the questions M1 to M14, one plain question each; every older setup's paragraph: it is dim now and the warden carries a lantern, and for the ten listening setups that no sign shows in them; the show list; CI's time (point to `project-context.md`, do not quote it twice).
  - [x] `_bmad-output/project-context.md`: light and cues (`NightDef.carried_lantern`, `LightRules`, the cue point, `CueRules.show()` and its three answers, `pointers()` and `CuePointer`, the lean, `DeadState.lesson_cue` and `with_lesson_cue()`, that nothing is stored or emitted); the night's look (dim, the two lights and how each range is worked out from its rule); `LanternView`, `LandingView`, `CueViews` and that every movement is a function of the warning's run; `TuneBeats`; `ShowSetups.EARS_ONLY`; `CueCheck` and the cues bot path; "No HUD at night" (the lantern in the hand is an object of the world, not a HUD); "Gray boxes until gate 2" (the dim night and the stand-ins are gray boxes); CI's time and counts; "Last Updated".
  - [x] `tools/ci.sh`: only its comments on how many setups it smoke-runs. No step changes.
  - [x] `deferred-work.md`: DW-62 gains the wording owed below; DW-31 gains what the dim night does to its reading; DW-6 gains where the gray-box lantern is and what M6, M7 and M12 said or still owe; DW-69 gains the tune's beats; DW-75 gains that the speaker listens are made in the dim night, with a lantern, in Ears only; **DW-80** (new: a cry from below at a rail with no rope, or on a fallen section, has no drawn sign until the deck hook of epic 3; owner stories 3.1 and 3.2; low); **DW-81** (new: the dim night's 0.06 of ambient light stands in for the fog's glow and was chosen from the server's renders; epic 7's fog replaces it; owner story 7.5; low).
- [x] **T12. Undo each rule** (project-context.md, Testing Rules). Compare the editor's warnings first (raised to errors in two scratch copies' `project.godot`, every script loaded): a headless run does not show them, and a rename afterwards makes an undo round worthless. Then, in copies of `game/` in the scratchpad, each with its own `XDG_DATA_HOME`, break one thing at a time from a script and run the named test files. The list is under "Undo list". Every catch must be a failed check by the runner's own FAIL line, never a file that did not load. Fix every survivor. Write "undone N, caught N" in the Debug Log.
  - [x] **No trace moved:** the traces saved in T0 against the same runs on the final tree. Every event line must be the same, in all 21 night setups (D3, D12).
- [x] **T13. Measured checks, then `tools/ci.sh`** on the final tree (background), then the end-of-story chores of `_bmad/custom/gds-dev-story.toml`. After the final CI, touch nothing under `game/` until the commit has landed. Before the commit: `grep` this file for placeholders, and smoke-run the three new setups as `ci.sh` does.
  - [x] **Frames at 1080p** (story 1.7's way, as story 2.6's T15 used it: a scratch scene in a scratch copy that instances `res://watch/main.tscn`, waits, saves `get_viewport().get_texture().get_image()` and calls the child's `leave()`; `xvfb-run -a -s "-screen 0 1920x1080x24" godot --path <copy> res://<that scene> --resolution 1920x1080 --fixed-fps 60 -- --show=<name> --seed=1`; inputs fed through `Input.parse_input_event` where the warden must stand elsewhere). Say beside every result that the renderer is Forward+ on llvmpipe.
    - `lantern_cues`, tick 300 (the Grappler's warning is running): the rope of section 3's left rail is off its rest place; the lantern's rows and columns in screen px against D16's (columns 1382 to 1480, rows 684 to 858 at 1080p); the flame leans left of upright.
    - The pool on the deck: the deck's brightness at 3 m, 4 m and 5 m ahead of the feet, from a frame looking down the span. Target: 4 m is at most a tenth of 3 m, and 5 m is no brighter than a frame with no lantern.
    - `lantern_cues`, a tick inside the Diver's warning: the slats' pixels against the same view one tick after the warning has ended.
    - `gate_cues`: section 6 and the landing lit with no lantern; the deck's brightness one metre each side of section 6's far edge.
    - `cues_everywhere`: the far pier's dust seen from mid-span, as pixels brighter than the same frame with the mode In the light.
    - The far pier's dust from 3.9 m and from 3.0 m off the span's end: how many of the twelve pieces are brighter than the wall behind them at each (D18: the light ends sooner higher up; a count, not a pass mark).
  - [x] **The 3-a-second rule on frames** (criterion 5, read as D18 reads it): from 120 frames of `lantern_cues` at `--fixed-fps 60` over a shaking rope, and 120 of `cues_everywhere` over a self-lit one. (1) Whole cycles: follow the rope's place (the middle of its bright pixels across the rail) and count how often in a second it passes its middle going the same way. More than 3 fails; 2 or 3 is the 2.5 Hz shake. (2) No flash: the mean brightness of a window that holds the rope's whole sweep, frame by frame; record its largest step between two frames as a part of its mean. Record both for the slats and for the dust too.
  - [x] These are measurements on a software renderer. What a frame can judge, the chores record as "verified on a virtual display" with its frame; **list as NOT verified what a frame cannot judge**: whether a sign is noticed, whether shake and sway look different, whether the lean can be read, whether the night is too dark or too bright on the laptop, whether the lantern's place looks right. M1 to M14 stay Sonlm's.

### Review Findings

Code review of 2026-12-22 (gds-code-review; Blind Hunter, Edge Case Hunter, Acceptance Auditor, each run twice, once on Claude Opus 5.6, the model that wrote the story, and once on Claude Fable 5.2: Sonlm's choice; the diff `ec92c97..5230bcf`, 66 files, 4,835 lines, in one run; this file was the spec). The two hunters were given the `game/` part of the diff (4,298 lines); the records part (432 lines) went to the auditors, and to the Edge Case Hunters only for their last step. 65 findings came in (27, 13 and 25); 31 were left after merging the same finding from up to five reviewers: 4 decisions, 17 patches, 10 dismissed; one was deferred while a decision was built. The reviewers ran no engine and no test. In triage, scratch copies of `game/` were used for eight single changes against the tests (the ones that went unseen are named below) and for frames at 1080p of two trial copies (Xvfb, Forward+ on llvmpipe, not a real graphics card).

- [x] [Review][Decision] On the screen the flame leans to the wrong side for a cry from straight ahead to 34 degrees to the right (the auditor on Opus) — the lean is a true direction in the world, and the lantern hangs at the right of the view (`PLACE` 0.40 right, 0.60 ahead), so a lean away from the eye is drawn toward the middle. Worked out at 1080p, the flame's top against its foot: straight ahead 23 px left, 11 degrees right 16 px left, 45 degrees right 8 px right, 45 degrees left 42 px left. The side is wrong for 67 of the 360 degrees (the mirror case is behind to the left). The records say only that the right lean is small. In `cues_everywhere` the tune's rail is 11 degrees right. Turning the lean by the lantern's own sight line (33.7 degrees) makes the side right all round (31 px right and 30 px left at 45 degrees), at the cost that a cry straight ahead is then upright (5 px shorter than with no cry). [game/watch/night/lantern_view.gd:98] Done: Sonlm chose "Turn it to your view" (recommended; declined: leave it and judge M6 on the laptop). `flame_basis()` turns the lean by `sight_turn()` as well as by the yaw; a test projects all 360 directions through the game's camera and finds the side right at every one but straight ahead and straight behind, where the flame stands upright. **What the question did not say: straight behind is upright too** (46 px high, 59 ahead, 64 with no cry). M6 and M11 are worded for it, so that they do not ask for a lean that is not meant to show.
- [x] [Review][Decision] For a nest in the town pier the flame leans away from its dust, for a warden on the landing (both Edge Case Hunters, the Blind Hunter on Fable) — `cue_point()` for the town pier is the span's town end (z 0; D6), the dust falls in the gate's opening (z 3.3; D18), and a night starts between the two (z 2). No setup has a lantern and a town nest together, so no manual check sees it; the first timetable with a town nest does. [game/watch/night/lantern_view.gd:87] Done: Sonlm chose "Toward the dust in the gate" (recommended; declined: leave it). `SpanGeometry.sign_point()` is where the sign is drawn, and only the lean's direction asks it; what is lit, in reach and nearest stay at `cue_point()`. For the far pier it is 0.1 m nearer than before (its dust's own line). Tested from the landing with the view turned aside: from the spot a night starts on, facing the bridge, the gate is straight behind, and the first choice draws that upright. From the landing's two back corners, up to 4.3 m from the span's end where reach is still judged, the flame stands straight though the dust falls beside it.
- [x] [Review][Decision] In the cue mode Everywhere a sign gets darker where the lantern's light begins (the Blind Hunter on Fable) — D7's table draws a lit sign shaded and a dark one self-lit, and at 4 m the light gives almost nothing. Measured on the far pier's dust, red channel: 107 on all twelve pieces at 4.03 m, one tick of walking later (3.98 m) 26 on average with ten of the twelve at 23 or 24, 96 at 2.98 m, 139 at 1.99 m. Criterion 2 says "everywhere (self-lit) in Everywhere", the architecture "in the light; also in the dark, self-lit". [game/watch/sim/cue_rules.gd:50] Done: Sonlm chose "Keep the glow everywhere" (recommended; declined: leave it as built). `show()` gives `SELF_LIT` for a `POINTER` in Everywhere, lit or not. Measured on the final build: twelve pieces at 107 at 4.03, 3.98, 3.92 and 2.98 m. In the gate's light, which the question did not mention, the glow is 107 where the lamp gave the slats 72 on average (27 to 159) and the dust 143 (255 beside the lamp). `PHYSICAL_GLOW` has the same rule, was not part of the question and has no row: DW-82.
- [x] [Review][Decision] The swaying rope jumps 9 cm to its rest when the tune's warning ends (both Blind Hunters) — on the last tick (run 359) it stands 0.091 m to the right, and D18 puts it back the same tick its pointer goes. The largest step inside the warning is under 0.8 cm, and "it never jumps" is tested inside the warning only. [game/watch/night/cue_views.gd:140] Done: Sonlm chose "Let it settle" (recommended; declined: leave the jump). Over the warning's last 30 ticks the sway dies down; on the last it is 0.3 mm from its rest, and the test of "it never jumps" now takes the end in. `CuePointer` gained `left`, the ticks the warning still has. Walking the light away still stops the rope at once (D18). Not covered, as D14 has it: when the tune ends while a Grappler shakes the same rope, the rope goes on from its rest to where the shake has it, up to 6 cm in one tick.

- [x] [Review][Patch] The bot nights' check never looks at where a cue is (the Blind Hunter on Opus) — `CueCheck.facts_of()` drops section, side and pier. Tried: with every pointer on the left rail, all of the bot file's cue tests pass. [game/tests/watch/cue_check.gd:85] Done: the check holds each cue's section, side and pier against the warning's own event, and the order (`order:`), with five can-fail cases more; the four changes to `pointers()` (side, section, pier, order) are now caught by the bot's cue path alone.
- [x] [Review][Patch] The per-tick check of the cue views never asks whether a named rope has moved (both auditors) — "Tests" asks for it. Tried: with the shake halved, the scripted night passes. [game/tests/watch/test_cue_views.gd:66] Done: each named rope, and its self-lit copy, is held on every tick to D18's formulas, written out in the test.
- [x] [Review][Patch] The careless view's can-fail case names the wrong culprit (the auditor on Opus, the Blind Hunter on Fable) — it asks `CueRules` in another mode, where the spec has it draw from `sim.dead` itself, and the check looks for `ropes_shake_1`, which is rightly shown on that tick; the cue wrongly drawn is `fog_swirls_2`. [game/tests/watch/test_cue_views.gd:168] Done: it draws one cue for every one of the dead, by its own reckoning; the check must fail on tick 125, worked out by hand, and name `fog_swirls_2`.
- [x] [Review][Patch] "The cues do not need the sound" cannot fail for its reason (three reviewers) — it compares the pure rule with itself. Tried: a view that draws nothing in a night with sounds passes every test file named for it. [game/tests/watch/test_cues.gd:263] Done: the test compares what the night screen draws with what a bare sim lists, once with the cries' clips and once with none.
- [x] [Review][Patch] Nothing sees whether the caption asks `CueRules` (three reviewers) — the answer is always yes, so the test passes without the question. Tried: it does. Its comment also says the mode is set a second time while the line shows, and it is not. [game/tests/watch/test_caption.gd:269] Done: the script's own text is read for the question, as the class test does; the next mode is set while the line shows, and the line stays.
- [x] [Review][Patch] The comfort test claims more than it looks at (five reviewers) — "no shader" looks for lights and particles only; "each material over a whole warning" is one slat for 200 of 480 ticks; the lantern and the gate are not in it; and its slats are counted as passes of a place where D18 counts whole cycles. [game/tests/watch/test_cue_views.gd:385] Done: a new test in `test_night_look.gd` looks at every piece of the cue views, the lantern and the gate, and at both lights, on each of 560 ticks in two cue modes: one plain material each, no shader, glow, second pass or overlay, and no change. The rates are counted in whole cycles throughout; the ring of slats, which looks the same again once a second, is said as that.
- [x] [Review][Patch] The lantern's place is tested with four leans, and a diagonal reaches farther (both Edge Case Hunters) — over all directions the flame covers columns 914.1 to 995.0 at 1280 x 720, not 917.1 to 989.7. Every limit still holds. [game/tests/watch/test_lantern_view.gd:74] Done: the test leans the flame every way, a degree apart, and holds 914.1 to 995.0.
- [x] [Review][Patch] `CueViews.shown()` would name a cue that nothing drew, and `CUES` is read by no code (four reviewers) — a new cue id falls through the `match` and is listed. No row reaches it today; epic 3's rattling planks would. Tried: with the dust's arm taken out, the test that says who draws each cue passes. [game/watch/night/cue_views.gd:86] Done: each arm of the `match` adds its name beside its drawing; a test hands the view each cue of `CUES`, and one it does not know, and holds that the first four are drawn and named and the last neither.
- [x] [Review][Patch] A cry's cue point is worked out in three places (the Blind Hunter on Fable) — `pointers()`, `lean_target()` and `LanternView.on_tick()` each write the same call. [game/watch/sim/light_rules.gd:63] Done: `DeadRules.cue_point_of()` for the two that ask where a sign is judged. The third asks another place since the decision above: `sign_point_of()`.
- [x] [Review][Patch] "`light_rules.gd` names no cue class" looks for one of the five (the Blind Hunter on Fable). [game/tests/watch/test_cues.gd:260] Done: any `NightTypes.Cue.` fails it.
- [x] [Review][Patch] The recorded sizes of the lean are not what they are called (three reviewers) — 18, 11 and 3 px are the middle of the flame's upper half against its lower half; its top against its foot is 42, 23 and 8. In `WATCH.md`, DW-6 and the Debug Log. [game/WATCH.md:325] Done: corrected here and in DW-6 as what was built, and measured again for the turned lean in `WATCH.md`.
- [x] [Review][Patch] The slats' and the dust's whole cycles were not counted, and T13 is ticked (both auditors) — `WATCH.md` says "counted over 120 frames each". The frames of the run still exist. [game/WATCH.md:336] Done: counted on the story's own 120 frames each: of the pieces that could be followed, none passed its middle the same way twice in the 2 s. In the Debug Log and `WATCH.md`.
- [x] [Review][Patch] Three texts say no flame leans in Ears only, and a `REVEALED` cry does lean it (the Edge Case Hunter and the auditor on Fable) — the code follows criteria 2 and 4 and a test holds it; D11's sentence, `WATCH.md` and `project-context.md` leave it out, and DW-62 does not tell story 2.9. [_bmad-output/project-context.md:76] Done: D11, `WATCH.md` and `project-context.md` name the exception; DW-62 has it for story 2.9.
- [x] [Review][Patch] Three texts say the sim cannot name the sound table, and two sim scripts now read it (the Edge Case Hunter on Opus). [game/watch/sim/dead_rules.gd:46] Done: the three texts say who reads the table: `CueRules` and `LightRules`, and no other.
- [x] [Review][Patch] `WATCH.md`, run A and the general parts (four reviewers) — it never says to walk back to mid-span before the next round, so M1, M3, M5 and M6 would get a false "no" from round 2 on; it says you carry a lantern in every night setup (`gate_cues` has none) and that every movement depends on the warning's age alone (the flame's lean is eased); and "can just be made out" and "plainly" state what M13 and M4 are to judge. [game/WATCH.md:81] Done: the way back is in run A, with the 6 seconds there are for it; the other sentences are corrected, `night.gd`'s and DW-81's too.
- [x] [Review][Patch] The undo record cannot be matched to the undo list (both auditors) — whether the 90 table cells are among the 128 is not said (they are not); "the feet swapped for the eye" was not run (it changes nothing in a flat rule), nor "the caption's question taken out"; the phase check is held by two tests with a hand-built state, where the list expected a survivor. M7 lacks the "NOT verified" half the other checks have. [this file, Debug Log References] Done: the Debug Log says what the 128 cover, which two entries were not run as written and that the phase check is held by a hand-built state; M7 has its other half.
- [x] [Review][Patch] Small texts (five reviewers) — `test_waves.gd:623` still counts twenty-three setups; `NO_BEARING_UNDER` is "not a rule number" while DW-62 owes the GDD its 1 cm; the lantern's header does not say that the lean follows the view's yaw and not its pitch; the gate's drawn light ends 0.4 m sooner beside the rails than on the centre line; and nothing names the cues and the lean as the exception to "a view that moves holds a `TickBlend`". [game/tests/watch/test_waves.gd:623] Done: all five. The exception in `project-context.md` names the cues' pieces and the flame's lean, which step 60 times a second.
- [x] [Review][Defer] A `PHYSICAL_GLOW` cue has the same step in the light as the pointers had [game/watch/sim/cue_rules.gd] — deferred to the class's first row, DW-82: no row has the class, and Sonlm was asked about the signs only.

The fixes were built in a scratch copy of `game/`: 40 changes undone one at a time, 40 caught by a failed check; every test file but the bot's in one engine, as CI runs them (5119 checks, none failed), and the bot's in six parts (529, none failed); the editor's warnings the same as before (72 and 72); the event lines of all 24 night setups the same as before the review; 30 smoke runs clean. The whole CI on the final tree is the commit's own hook (`a74fe02`): all checks passed, 5770 tests, 106 expected, 26 show-me setups, loudness spread 0.11 LU, 20 min 38 s from the commit's start to its end. Agent time for the fixes: 2026-12-22 16:18 +0700, after Sonlm's answers, to 16:38, when the commit was started (20 min), measured by the agent.

Dismissed (10): the drawn light under the deck while climbing or crossing (declared, in DW-62); the rope passing its rest five times a second (D18 counts whole cycles); the lantern's limits written out in its test (the project's rule for spec values; the forearm's and the caption's own tests hold those edges); `CuePointer.level` read by no view (D10 names it); the flame a tick behind a fast turn of the head, and one frame at a catch (a sixtieth of a second); the caption asking with `lit` false (D13); `gate_cues` starting on the middle of section 6 (D21; the guide says to step back first); "verified on a virtual display" (the end-of-story chores ask for those words); two rows of the table deciding on the mode with an `if` (no `match` there, and all 90 cells are tested); the memory notes missing from the File List (as in story 2.6).

## Dev Notes

### What this story is

The first story of epic 2 that is seen and not heard. Its rules are small and pure: one distance, one rectangle, one table and a nearest-of. No step ticks, no event is added and one fact is stored. Most of the work is in four views and in making the drawn light end where the rule ends.

Two risks. First, a view that draws a cue by its own reckoning: everything shown must come from `CueRules.pointers()` and `LightRules.lean_target()`, and the per-tick check must be able to fail. Second, claims about what is seen: an agent can measure a frame, but only Sonlm can say a sign is noticed or a lean is read.

### Trial results (a scratch copy of `game/` at `32fed19`, 2026-12-22, Godot 4.7.2 on Xvfb, Forward+ on llvmpipe; a scratch scene that instances `main.tscn` and adds the trial lights and shapes; 1920×1080 frames)

**The lantern's light** (`OmniLight3D` 1.15 m over the feet, range 4.16, colour (1.0, 0.78, 0.5), no shadow; no other light; a camera straight down from 9 m; the deck's red channel, 0 to 255, the brightest pixel in a small window at each distance):

| Energy, attenuation | 0 m | 1 m | 3 m | 3.5 m | 4 m | 4.5 m |
|---|---|---|---|---|---|---|
| 1.6, 0.5 (chosen) | 194 | 173 | 80 | 47 | 2 | 0 |
| 1.6, 1.0 | 181 | 155 | 60 | 32 | 1 | 0 |
| 2.4, 1.0 | 217 | 186 | 73 | 41 | 2 | 0 |
| 1.2, 0.2 | 178 | 162 | 82 | 49 | 3 | 0 |

- The pool ends at 4 m in all four: the range decides where, the attenuation only how evenly it is lit inside. (The 2.0 m sample read higher than the 1.5 m one in every run, 179 against 151 for the chosen pair; the cause was not looked into.)
- An `OmniLight3D` renders on llvmpipe, and `omni_range`, `omni_attenuation`, `light_energy`, `light_color` and `shadow_enabled` are its property names.

**The gate's lamp** (`OmniLight3D` at (0, 2.9, 3.4), range 9.0, energy 4.0, default attenuation; no other light; the deck's red channel along the centre line; z 0 is the span's town end and z −5 section 6's far edge):

| z | 3.5 | 2 | 0 | −1 | −2 | −3 | −4 | −4.5 | −5 | −5.5 |
|---|---|---|---|---|---|---|---|---|---|---|
| red | 172 | 159 | 133 | 115 | 88 | 94 | 37 | 33 | 3 | 0 |

**The dim night:** the directional light hidden and `ambient_light_energy` 0.06 is what Sonlm chose from (option B). Option A was the scene as it is with the lantern added; option C was ambient 0.

**The lantern on the canvas** (a `SubViewport`, a `Camera3D` with the engine's defaults, which are the night's: fov 75, keep height; the corners of the body and the flame through `unproject_position()`, the flame's top at 35° to each side included):

| Canvas | `PLACE` | Columns | Rows |
|---|---|---|---|
| 1280×720 | (0.36, −0.26, −0.6), as on the option page | 891.5 to 954.1 | 486.9 to **604.8** |
| 1280×720 | (0.40, −0.22, −0.6), chosen | 921.5 to 986.8 | 456.1 to 572.1 |
| 1680×720 | (0.40, −0.22, −0.6) | 1121.5 to 1186.8 | 456.1 to 572.1 |
| 1280×960 | (0.40, −0.22, −0.6) | 1015.3 to 1102.4 | 608.2 to 762.9 |

- The caption's band is rows 595 to 648 of a 720-row canvas, across the middle 60%; the raised forearm covers columns 446.6 to 833.4 and rows 414.7 to 583.0 at 1280×720 (story 2.6 D18). In a 960-row canvas the band is 240 rows lower.
- In a `SceneTree` script the root is not in the tree during `_initialize()`: a probe that projects through a camera does its work in the first `_process()`.

**The stand-ins as Sonlm saw them** (the option page, section 2): the slats, the dust, the gate and the shake with the sizes, colours and speeds of D17 and D18, but for three things said there: the gate's posts were 0.2 m closer together and 0.3 m nearer the town (with the lamp and the dust), the shake's swell was deeper, and the lantern sat lower and farther left. The loop's frames were compared: the rope of section 3's left rail (`SpanView/Section3/RailL`) is off its rest place on frames 2, 6 and 10 and on it on frame 4 (0.2 s: half a shake). The fall was `y = 3.1 × (1 − p²)` over 2.2 s with `p` the part of the fall done. The page is https://claude.ai/artifact/Mhjz7ou9atMKDDZYNmhuqf (private to Sonlm).

**Not tried:** the flame's lean eased in a running night; the self-lit copies; the sway; the lights in a real walk. T13 measures them.

### Where each cue is, from where each setup starts (worked out by hand from `SpanGeometry`; the one-night span)

- `cry_turn` (feet at along 17.5): the rail of section 3 is 5.59 m away. `cry_rooms` (7.5): the rail of section 1 5.59 m, its deck 5 m, the far pier's point 7.5 m. `cry_distance` (the landing): everything is 9.5 m or more off. The four `warning_*`, `four_warnings` and `ally_calls` (15): sections 2 and 5 are 7.5 m or more off. So standing still nothing would be lit by the lantern in any of them; walking would light them (M4 of story 2.2 walks under the shriek).
- `ambience`: its whisper is under the left rail of the last section, in the gate's light on every tick.
- That is why D3 turns the pointer cues off in the ten by the cue mode, and not by where the warden stands.

### Current state of the files this story changes (read 2026-12-22 at `32fed19`)

- **`watch/night/night.tscn`** (27 lines): `Night` (script), `Warden` with its `Camera3D` (current, no fov set: 75), a `DirectionalLight3D` (energy 0.8) and a `WorldEnvironment` (background black, `ambient_light_source = 2`, colour (0.6, 0.6, 0.65), energy 0.6). Preserve: the scene stays thin (AD-62); the camera's defaults (the forearm's and the lantern's projection tests stand on fov 75).
- **`watch/night/night.gd`** (143 lines): `setup()` builds the span view, the warden, the forearm (a child of `$Warden/Camera3D`), the caption, then `CryAudio`, `SfxAudio`, `AmbienceAudio`, each added as a consumer in that order. `caption()`, `command()`, `cry_audio()`, `sfx_audio()`, `ambience_audio()` hand parts out. Its header says "Gray boxes, plain light and a black sky ... until epics 2 and 7": rewrite that line. Preserve: the warden's node before the two placed audio nodes, and at no later process priority (a test holds both).
- **`watch/night/span_view.gd`** (121 lines) and **`section_view.gd`** (323 lines): the span view builds the piers, the landing's slab and one `SectionView` per section, and keeps them in `_sections`. A section's ropes are `_rails: Dictionary[NightTypes.Side, MeshInstance3D]`, made by `_show_rail()` at `SpanGeometry.rail_box()` when the rail stands and dropped when it does not; `show_state()` never moves a rope that exists. So a shift set by the cue views after the span view's tick stays until it is put back. Preserve: the plan look (it returns early everywhere; a rope's shift is the night look's only), the bow, the fall, and that a fallen section draws only the gap's rope.
- **`watch/night/caption.gd`** (75 lines): `on_tick()` shows `AllyRules.caption(sim.ally, sim.ticks)`'s line or nothing. D13 adds one question before showing.
- **`watch/night/hands.gd`** (177 lines): the pattern for a thing held in the view: a child of the camera, unshaded materials with a render priority and no depth test (`_material(color, priority)`), `PLACE` in the camera's space, a consumer that reconciles each tick. Not changed.
- **`watch/night/warden.gd`** (150 lines): the node's position is the feet (blended in `_process()`), its `rotation.y` the yaw; the camera is its child at `EYE_HEIGHT` (1.6 m), with the pitch. So a light that is a child of the warden's node at 1.15 m follows the feet and turns with the yaw only.
- **`watch/sim/night_sim.gd`** (452 lines): `_step_lanterns()` (step 10) is `pass`, "No rule yet (epic 4)". `cue_mode` exists since story 2.6 and its comment says the drawn cues will read it. `checksum_values()` takes `DeadState.values()` and each pending `WarningStart.values()`: a new fact in those two is in the checksum with no change here; check the comment above `checksum()` names it.
- **`watch/sim/dead_state.gd`** (36 lines), **`warning_start.gd`** (79 lines), **`dead_rules.gd`** (232 lines): `Phase { WARNING }` is the only phase; `start_warning()` is the one place a `DeadState` is made; `at_rest()` copies an entry with the fields its kind does not use at rest; `start_problem()` lists what is wrong with an entry; `warning_ticks(kind, ticks)` gives a warning's length; `cry_sound(kind)` its cry's row.
- **`watch/sim/night_types.gd`** (98 lines): `Cue { POINTER, PHYSICAL, ALWAYS }`; `CueMode` with all three values; its header says no value is added before a rule needs it (the table now needs all five classes).
- **`watch/sim/span_geometry.gd`** (419 lines): `cry_place()` and `cry_along()` (its comment already says "from story 2.7 where its cue is drawn": correct it to say what D6 and D18 do); `far_pier_box()` (7 m wide, 4 m long, from 2 m under the deck to 3 m over it, its face at `world_z(0)`); `town_pier_box()` (its top at deck level); `landing_box()` (5 m wide, 4 m long, a surface); `ally_place()` ((2.0, 1.6, 3.5): inside the gate's opening, beside its right post); `rail_box()`; `section_start()`.
- **`watch/sim/night_def.gd`** (25 lines), **`night_defs.gd`** (20 lines): `ally_calls` is the pattern for `carried_lantern`.
- **`watch/sim/look_rules.gd`** (74 lines): not changed. `faces()` shows how a flat rule is written and commented.
- **`watch/content/sound_cues.gd`** (81 lines): twelve rows; its header says "nothing draws one until then". No row is added.
- **`watch/debug/show/show_setups.gd`** (553 lines): 23 rows; `NO_BED` is the pattern for `EARS_ONLY`; `_warning_start()` gives a full span with the warden at `WARNING_ALONG`. **`debug_tools.gd`** (103 lines): `prepare_night()` reaches the night by `call`, never by type.
- **`watch/debug/bot/night_bot.gd`** (740 lines): `paths()` lists every path; `calls` is the pattern for a scripted path that sets facts on the def it is handed; `_go_to()`, `_ticks()`, `_look()` are there. A path gets `NightDefs.one_night()` or a bare 4-section def (`test_bot_nights.gd`, `_run_paths()`): set `carried_lantern` in the path itself.
- **`tests/watch/test_span_plan_view.gd`**: `_test_flat_colours_and_nothing_of_the_night` fails on any `Light3D` or `WorldEnvironment` under the plan view, and on a node whose name begins `Beam`, `Post`, `Weight`, `GapRope`, `FarPier`, `TownPier`, `Landing` or `Falling`.

### The sim

- **Pure queries take the pieces they read** (AD-67). None of the new functions takes the sim: a view calls `CueRules.pointers(sim.dead, sim.warden.position, sim.def.carried_lantern, sim.cue_mode, sim.geometry, sim.ticks)`.
- `LightRules` and `CueRules` extend `RefCounted` and name nothing outside `watch/sim/`, `watch/content/` and `WatchFaults`: CI's purity check reads them. `CueRules` may name `SoundCues`.
- **No `_:` arm** on a class, a mode, a lesson state or a kind.
- A dead whose cry has no row would be a bug the table test already catches; `pointers()` skips it and reports nothing new.
- The rule does not ask what a sound is doing. A test builds a sim with no night screen and no audio node and reads the same pointers (criterion 3).

### The views

- Build them in code, as the forearm and the caption are (AD-62): no coordinate in a `.tscn`.
- **A view reconciles with state every tick and reads no event** (AD-49). The cue views do not listen for `WARNING_STARTED`.
- A cue's name is `<cue>_<dead id>` (`fog_swirls_3`), and `CueViews.shown()` lists what is drawn (D18); a self-lit rope's copy is the node `ropes_shake_3` or `ropes_sway_3`.
- The lantern's light is a child of the warden's node, the lantern's shapes of the camera. Both are the night look's only: no light under `SpanView`.
- **Measure a look fact on a frame as soon as the view exists,** not in the last task (story 2.6 found its outline four times too thin that way): the lantern's rows, the pool's edge.
- No shadows on either light: llvmpipe pays for them and the gray boxes do not need them. Say so beside the property.

### Tests (one file per system; spec values written out literally, never read from the constants under test)

- **`test_light.gd` (new, extends `WatchTest`).**
  - `in_carried_light()`: 3.99 m and 4.0 m lit, 4.01 m dark, each along x, along z and on a diagonal (the test's own arithmetic); a point 4 m up over the feet is lit and one 3 m down under a spot 5 m off is dark (height is not read); no lantern: nothing is lit.
  - `in_gate_light()` on the one-night def: the middle of section 6, its far edge and the landing's town edge are lit; 0.01 m onto section 5 and 0.01 m beyond the landing are dark; a point at the rail's x on section 6 is lit. On a 4-section def the last section is section 4.
  - `lit()`: either is enough.
  - `lean_target()`: one warning 3.5 m off is the target; at 4.5 m there is none; of two, the nearer; of two equally near, the lower id; a nearer one that is `HELD` loses to a farther one that is not; a `REVEALED` one inside the light is a target and outside it is not; a warning on section 6 with the warden mid-span is no target (the gate's light does not count); Everywhere takes the nearest of all, however far; Ears only none; no lantern none.
  - `lean_bearing()`: a point ahead-left gives a unit vector toward it; under 0.01 m apart gives zero.
  - Many seeds: 2,000 random feet and points (the test's own generator), `lit()` against the test's own arithmetic.
- **`test_cues.gd` (new).**
  - `show()`: all 90 cells against the table of D7, written out as a literal dictionary; `is_shown()` agrees with it in every cell.
  - `pointers()`, each through a `StartState` on the test's own def with `carried_lantern` true: a Grappler 3.54 m off gives one pointer, `ropes_shake`, `SHOWN`, with its section and side and `run` 0 on the tick it starts and 1 on the next; a Diver `fog_swirls`; a nest `dust_falls`; the returner `ropes_sway`.
  - The ticks: a warning begun on T of 360 ticks has a pointer on T and on T + 359 and none on T − 1 and T + 360 (fails at T + 360).
  - Walking: the pointer is gone on the first tick the feet are more than 4.0 m from the cue point and back on the first tick they are within it.
  - The gate: a warning on the last section, or in the town pier, has a pointer with the warden at the far end, and with no lantern at all.
  - The far pier's point is the span's end, not the pier's centre: lit with the feet 4.0 m from the end, where the centre is 6 m away.
  - Modes through `NightCommand.set_option()`: Everywhere turns a dark warning's pointer `SELF_LIT` and leaves a lit one `SHOWN`; Ears only leaves none.
  - Lesson states through `with_lesson_cue()`: `HELD` gives no pointer where light falls; `REVEALED` gives a `SELF_LIT` one in the dark and in the light, and in Ears only.
  - A warning with `first_cry_only` keeps its pointer for its whole length.
  - **No audio:** the pointers of a sim that was built with no night screen are those of the same def in a night screen (criterion 3).
  - A def with `carried_lantern` false: only the gate's light gives a pointer.
- **`test_dead.gd`**: `with_lesson_cue()` reaches the `DeadState`; a value that is no `LessonCue` is `dead.bad_start`; a timetable entry never has one.
- **`test_night_sim.gd`**: the checksum differs between two nights that differ only in one warning's lesson state, pending and started; step 10 still emits nothing.
- **`test_span_geometry.gd`**: `cue_point()` for a rail, a deck and each pier, written out for the one-night span and a 4-section one; `fog_swirl_place()`; `dust_line()` for each pier (12 and 8 places, each inside the pier's width, the far pier's 0.1 m in front of its wall, the town pier's between the gate's posts, under its beam and 0.1 m in front of it); the gate's boxes lie wholly inside the town pier's box flat and outside the landing's walkable width (the posts), and the lamp's place is over the landing.
- **`test_sound_cues.gd`**: every cue id a row names is one a view draws, or is in a written-out list of those not drawn yet (`fog_drifts`: epic 7) or drawn by another (`caption`).
- **`test_tune_beats.gd` (new)**: the five beats and 258 written out; the beats against the stand-in script's `PHRASE_NOTES` line read as text; `PHRASE_TICKS` against `NightTicks`' clip length; a can-fail case.
- **`test_night_look.gd` (new)**: D1's three facts of the scene; the night with the lantern has exactly two `Light3D` (one under the warden's node, one in `LandingView`), and a night with no lantern has one; each range against its formula with the numbers written out (4.162 and 8.60 on the one-night span, within 0.01), and no shadow on either.
- **`test_lantern_view.gd` (new)**: the projection test of D16 at three canvas sizes; made only for a def with the lantern; the flame upright with no target; after 60 ticks with a target to the left its lean is to the left and within 1° of 35°; it turns with the view (the same world bearing with the view turned a quarter turn gives a lean toward or away from the eye, not sideways); `LEAN_EASE` written out against one tick's step; back upright after the warning ends.
- **`test_cue_views.gd` (new)**: over every tick of a scripted night (a walk in and out of the light, a mode change, a lesson state), `shown()` is exactly the pointers' names, less those at a rail with no rope (criterion 8); the nodes under the view are exactly the names that have a node (slats, dust, self-lit ropes); a rope named in `shown()` is off its rest place or on a tick where its shift is 0 by the formula; with a can-fail case (a copy of the view that draws from `sim.dead` itself shows a cue in the dark, and the check names it); shaded for `SHOWN` and unshaded in `SELF_LIT_COLOR` for `SELF_LIT`; the rope's shift on written-out ticks (`run` 0 gives 0; `run` 6, a quarter of a shake, gives 0.06 × its swell of 0.885, 0.0531 m; fails at 0.06); a rope is put back the tick its pointer goes; sway beats shake on one rope (D14); a pointer at a stripped rail draws nothing and reports no fault (D15); the slats' and the dust's places on written-out ticks; **every `_HZ` constant of the view is 3.0 or less and the fall takes 1/3 s or more** (criterion 5), with the constants also written out one by one.
- **`test_caption.gd`**: the caption shows in each of the three cue modes (D13).
- **`test_show_setups.gd`**: 26 names; the three new setups (their entries and due ticks written out, the warden's place, `carried_lantern`); `EARS_ONLY` written out; after `prepare_night()` and one tick each of the ten is in Ears only, `cues_everywhere` in Everywhere, and every other night In the light; which nights have the lantern.
- **`test_bot_nights.gd`** and **`cue_check.gd`**: D22, with a can-fail test for each line of the check.
- **`test_caption.gd`** (it reads the night's consumers in order) and **`test_cry_audio.gd`** (the warden's node before the audio nodes, and its process priority): the new order of D20; the lantern after the forearm, the cue views after the caption.

### Tests that pin what changes (change the test with the code, and say so in the record)

T1's throwaway copies give the true list. Expected on it:

- `test_show_setups.gd`: the count of setups (23 to 26); "for any other setup `prepare_night()` queues no command" (the ten now get one).
- `test_bot_nights.gd`: the paths listed; `_seeds_of()`.
- `test_night_sim.gd`, `test_dead.gd`: any written-out `values()` of a `DeadState` or a `WarningStart`.
- `test_caption.gd`, `test_hands_view.gd`, `test_warden_node.gd`: anything that lists the night's children or consumers in order.
- `test_span_view.gd`: anything that reads a rope's place in a night with a warning beside it.
- Not expected: any trace, any sound test, any sim test on a `_def_with()` def (`carried_lantern` is false there and no event is added). If one of them moves, find out why before touching it.

### Undo list (T12; at least one test must go red for each)

- 4.0 to 3.9 and 4.1; `<=` made `<`; the height let into the distance; the feet swapped for the eye.
- The gate's far edge moved by a section either way; its town edge; the `x` let in; a literal 6 where the def is asked.
- `lit()` made "and".
- Each of the 90 cells flipped in turn (a script can do this from the table); `is_shown()` made to count `SELF_LIT` as hidden.
- `pointers()`: the phase check taken out is a survivor today (one phase): hold it with the comment and DW-79's note, and say so; the lesson state not read; the class written as `POINTER` and not read from the row; the cue point swapped for `cry_place()` (the far pier's test must fail); `run` off by one; the order of `sim.dead` reversed.
- `lean_target()`: the gate's light let in; "nearest" made "first"; the tie's lower id; the `HELD` test; Everywhere's reach; Ears only; the no-lantern guard.
- `lean_bearing()`'s 0.01 m guard.
- `lesson_cue` left out of `DeadState.values()` and of `WarningStart.values()`; not copied by `at_rest()` or by `start_warning()`; the bad-value guard.
- `carried_lantern` not read; set true on a bare def.
- `cue_point()`'s x and z each swapped; `fog_swirl_place()`'s height; each `dust_line()`; each gate box.
- The scene: the directional light put back; ambient 0.6.
- Each light's range made a literal that differs; a shadow switched on.
- `LanternView`: `PLACE.y` to −0.26; the lean's sign; the bearing not turned into the camera's space; the ease; made for a def with no lantern.
- `CueViews`: an object made for a `HIDDEN` warning (it reads `sim.dead` itself); not freed; the self-lit material shaded; sway and shake swapped; the rope not put back; each rate raised over 3.0.
- `caption.gd`'s question taken out, with `ALWAYS` hidden in Ears only in the same copy.
- `TuneBeats`: one beat moved by a tick.
- The setups' constants; `EARS_ONLY` short by one name; the Everywhere command.
- The bot path's walk and its three commands; each line of `CueCheck`.
- Every guard, too. A guard whose state cannot happen is deleted; one that stays gets the test that reaches its state.

### Manual checks for Sonlm (each with its show-me setup)

Each M is asked afterwards as one plain question about what was seen, with options to pick from, one question per thing to judge. Say in the question what the thing is for (a sign shows where a cry comes from; the flame is a pointer) and what is a stand-in. The ally's tones and words and the wind are in all three runs: say so.

- **Run A:** Main Run Args `-- --show=lantern_cues`. You stand mid-span with the lantern. Every 75 s: a whisper from the left rail just ahead, then a shriek over the section ahead, then the tune from the right rail, then sobbing from the far pier for 40 s.
  - **M1:** while the whisper sounded, did the rope of the left rail ahead shake?
  - **M2:** when you stepped back a few steps toward the town during a whisper, did that rope stop shaking?
  - **M3:** while the shriek sounded, did you see the pale slats turning over the section ahead? (They stand in for swirling fog.)
  - **M4:** when you walked to the far end during the sobbing, did small pieces fall down the pier's wall once you were close, and not before? (They stand in for dust.)
  - **M5:** during the tune, did the right rail's rope move differently from the left rail's shake?
  - **M6:** did the lantern's flame lean left for the whisper and right for the tune? (For the shriek, straight ahead, it is meant to stand almost upright.)
  - **M7:** did the flame stand straight when no cry was within your light?
  - **M8:** did anything flash, or flicker fast enough to bother you?
- **Run B:** `-- --show=gate_cues`. You stand on the last section with no lantern. The same four cries come from that section and from the town pier behind you.
  - **M9:** did the rope shake, the slats turn and the dust fall at the gate, with no lantern in your hand?
  - **M10:** a whisper also comes from the next section toward the far pier. Did its rope stay still?
- **Run C:** `-- --show=cues_everywhere`. This is the setting for players who cannot rely on hearing. Every sign is far off, in the dark.
  - **M11:** could you see each far sign as a faint steady shape in the dark, with nothing else lit around it? Did the flame lean a little left for the whisper and a little right for the tune, though they were far away? (For the shriek behind you and the sobbing straight ahead it is meant to stand almost upright.)
- **In any run:**
  - **M12:** is the lantern at the lower right of the view in a good place? (It is 4 cm higher and farther right than on the option page, to stay clear of the ally's words.)
  - **M13:** on your laptop, is the night's darkness right: can you find your way and see a gap before you reach it? (Chosen from the server's pictures on 2026-12-22.)
  - **M14:** run `-- --show=walk_close` once: how far ahead can you tell a section with missing planks now? (In the plain light it was about 10 m.)
- The agent renders the setups and measures frames (T13). Whether a sign is noticed, a lean is read or the dark is right is NOT verified until Sonlm says so. Record Sonlm's words as given.

### Wording owed (goes into DW-62 in T11; no planning document is edited by this story)

- GDD, Game Mechanics 1 and 6: exactly 4 m from the lantern is lit; the gate's light is the last section and the landing from rail to rail; the point judged for a pier is the span's end at that pier; a cue shows for as long as the warning runs, the quiet between a nest's sobs included; the flame leans to the nearest cry by flat distance, the lower id at a tie, and stands straight under 1 cm; the gate's light does not make a flame lean; the returner's rope sways for its whole warning, the straining rope's 1.7 s too; two of the dead at one rail sway; the gray-box night is dim (Sonlm, 2026-12-22).
- Architecture: `CueRules.show()` returns hidden, shown or self-lit and `is_shown()` wraps it; `pointers()` and `CuePointer`; `LightRules`' five functions; `NightDef.carried_lantern`; `DeadState.lesson_cue` and `WarningStart.with_lesson_cue()`; `NightTypes.CueShow` and `LessonCue`; step 10 has nothing to tick until epic 4; `landing_view.gd` begins in story 2.7 with the gate and its lamp; `watch/content/tune_beats.gd`; the caption asks `CueRules`.
- `epics.md`, story 2.7: three setups where it names one; the stand-ins and the gate; the ten listening setups run in Ears only; story 2.9's question on whether a revealed cry pulls the flame from beyond the light.
- `EXPERIENCE.md`: where the gray-box lantern sits and that it is clear of the caption band.

### Project Structure Notes

- New in `game/watch/sim/`: `light_rules.gd` (`LightRules`) and `cue_rules.gd` (`CueRules`), both named by the architecture; `light_constants.gd` (`LightConstants`); `cue_pointer.gd` (`CuePointer`).
- New in `game/watch/content/`: `tune_beats.gd` (`TuneBeats`).
- New in `game/watch/night/`: `lantern_view.gd` (`LanternView`), `cue_views.gd` (`CueViews`), `landing_view.gd` (`LandingView`): the architecture's three files.
- New in `game/tests/watch/`: `test_light.gd`, `test_cues.gd`, `test_tune_beats.gd`, `test_night_look.gd`, `test_lantern_view.gd`, `test_cue_views.gd`, `cue_check.gd`.
- Nine new `class_name`s (with `CueCheck`): run `godot --headless --path game --import` before the tests. Commit the `.uid` files the import writes.
- No new asset, no new sound, no new bus, no loudness run: the four `loudness.json` tables must come out of this story byte for byte.
- `watch/core/` is a closed list: nothing is added there. `lantern_rules.gd` is not made: hanging, taking and oil are epic 4's.
- A variance from the architecture's sketch: it writes `CueRules.is_shown(cue_class, lit, cue_mode)` as the one function; here `show()` holds the table and `is_shown()` wraps it, with the lesson state as a fourth input (DW-62 already owes that line).

### Project Context Rules (the ones this story touches)

- Fully typed GDScript; `:=` only for `const X := preload(...)`. `##` on every script and every non-obvious member, saying why.
- `watch/sim/` is node-free. A pure query takes the pieces it reads; a rule that changes state takes the sim last. This story adds only pure queries.
- Store base facts only, and put every stored fact into the checksum. "Lit", "shown" and the lean are worked out when asked.
- Every `match` on an enum names every value, with no `_:` arm, and the return after it is a value none means.
- Every number that is a rule of play is a named constant with a `##` line citing its source (`CARRIED_REACH`: GDD Game Mechanics 6). A view's sizes and speeds are named constants too, each saying it is a gray-box value and not a rule.
- No literal 6 or 30 outside `night_defs.gd` and tests: the gate's section is the def's last.
- `SpanGeometry` is the only source of positions and shapes. Nothing on the span is placed in a `.tscn`.
- A view reconciles with state every tick and uses events only for one-shot effects (AD-49). Cues come from sim state, never from whether audio is playing.
- No HUD at night: the lantern is an object in the warden's hand, like the forearm. Nothing else is drawn over the view.
- No screen shake, no flash; nothing flickers faster than 3 times a second. Gray boxes until gate 2: no shader, no texture, no particles.
- No `await`, scene-tree timers or tweens for anything timed by a rule; here the views' movements are functions of the warning's run ticks.
- A fault is `faults.report(&"system.what", detail)`; no `assert`, no crash, no `print` in runtime code outside `watch/debug/`.
- `watch/debug/` is one-way: `Main` reaches it by `call`, never by name.
- Tests: spec values written out; a situation only through a `StartState` and commands; a layout test opens its view in a `SubViewport` of the size it is about; a lambda captures a local number by value.
- Undo each rule, guards too; a catch is a failed check, never a file that did not load.
- Headless cannot check what is on screen: M1 to M14 are Sonlm's, each with its show-me setup, and are never reported as verified.
- Run CI and any commit touching `game/` in the background, one at a time (about 19 min). Never two engines on the real tree. Never wait on `pgrep -f`. Probes under `timeout`. A run that ends with `handle_crash` in its log is DW-71: run it again.
- A render of the game ends with `-- --frames=<n>`, never `--quit-after`.
- Commit on `ear-test-prototype` and push it after the commit (never `main`, never `--no-verify`, never a force push). The repository is public.

### Previous story intelligence (stories 2.2 to 2.6 and their code reviews)

- **Records say only what was measured.** Pixels, rows, ticks, counts. Never "can be seen clearly" or "reads as fog": those are Sonlm's.
- **A document must not state as fact what a look is still to judge.** `game/WATCH.md` says what is built and measured, and names the check that will judge it.
- **A check that cannot fail is the usual review finding.** Seen in every story so far: a comparison of two literals, a count raised beside the check and not inside it, an expected value read from the code under test. Here the trap is a per-tick check that calls `CueRules.show()` to work out what `CueRules.pointers()` should say: `CueCheck` has its own table.
- **A finding against a decision of the story is a decision or a test, never a patch** (story 2.6's review sorted "exactly 1.5 m" wrongly at first). D5's "exactly 4.0 m is lit" is the same kind of line.
- **A setup's text must name everything that sounds in it** (story 2.5's review). The three new setups have the ally and the wind in them.
- **Say a check's purpose with its question.** Sonlm answered "What is the point" to story 2.6's M2 when it was asked bare.
- **Build in a scratch copy, test there, copy over once.** One whole CI, the commit's own. Its numbers go into the records in a second commit that touches nothing under `game/` or `tools/ci.sh`.
- **Count a new test's ticks before writing it** (0.3 ms each): the bot path is 5,200 ticks over two defs; `test_cue_views.gd`'s scripted night should be a few hundred.
- **A headless run does not show the script analyser's warnings.** Raise them to errors in a scratch copy before the undo pass: a local or a parameter that shadows a function (`show` is a method of `CanvasItem` and `Node3D`: do not name a view's function or variable `show`; in `CueRules`, a `RefCounted`, it is free, but check the warning list anyway).
- **In the test runner** the engine's blend fraction is 1.0 and no frame passes: a view that moved in `_process()` would stand still there. D16 and D18 move in `on_tick()`.
- **The undo pass's judge** takes only the runner's own line (`FAIL  runner: <file>: does not load`) as "did not load".
- **When a usage limit stops the session mid-story:** copy the scratch build into `game/` (uncommitted) and write "where the work stands" into the Debug Log before stopping.

### Git intelligence

The last commits: `734c7db` (the game draws through Direct3D 12 on Windows: one line in `project.godot`, held by `test_project_setup.gd`) and `32fed19` (Sonlm's headphone listens of stories 2.5 and 2.6 in the records; DW-77 closed). Before them, story 2.6 and its review (`3199997`, `1973c5f`). Patterns to follow: `watch/sim/ally_rules.gd` with `ally_constants.gd` (a rule script and its numbers); `watch/sim/look_rules.gd`, `faces()` (a flat, pure rule with its boundary said and tested); `watch/sim/warning_start.gd`, `with_first_cry_only()` (a fact an entry can ask for); `watch/content/ally_lines.gd` (a small content table); `watch/night/hands.gd` (a thing held in the view) and `caption.gd` (a consumer that shows what state says); `tests/watch/ally_check.gd` (a per-tick check with its own arithmetic and counts); `tests/watch/test_hands_view.gd` (a projection onto the canvas); `watch/debug/show/show_setups.gd`, `NO_BED` (a list of setups the debug tools treat alike). No library was added to the project.

### Latest technical notes (Godot 4.7.2, pinned; no upgrade in this story)

Nothing was looked up on the web: the engine is pinned, and each fact below was seen in the trial.

- `OmniLight3D`: `omni_range`, `omni_attenuation`, `light_energy`, `light_color`, `shadow_enabled`. Its light ends at the range whatever the attenuation; the attenuation shapes the fall inside it.
- `Environment.ambient_light_energy` scales the ambient colour; with the directional light gone and 0.06, a gray box is faint but there.
- An unshaded `StandardMaterial3D` (`shading_mode = SHADING_MODE_UNSHADED`) is drawn as its colour whatever light falls: the self-lit copy, the flame and the lamp.
- `Camera3D.unproject_position()` works headless in a `SubViewport` once the camera is in the tree.
- `--write-movie` writes 1280×720 frames whatever the window's size; a 1080p frame is the window's own pixels, saved by a scratch scene.
- Animated loops for a page: Pillow 12 writes an animated WebP with `save_all=True` (its `features.check('webp_anim')` reports false and can be ignored).
- Not known, to be seen in T13: whether a child of the camera drawn with no depth test (the lantern) takes any of the omni light (it is unshaded, so it should not matter).

### Decisions taken with Sonlm

Asked during `gds-create-story`, 2026-12-22, each with what it is for, and with pictures and moving loops from a trial copy on a page (https://claude.ai/artifact/Mhjz7ou9atMKDDZYNmhuqf).

- **D1, how dark the night is around the lantern:** "B: Dim (Recommended)". Declined: "C: Black beyond the light" (nothing seen outside the lantern's 4 m and the gate's light); "A: As now, plus lantern" (the plain even light stays and the lantern only tints).
- **D2, what stands in for fog and dust until epic 7:** "Gray pieces as shown (Recommended)": the slats, the far pier's dust, and a plain gate with its lamp where the town pier's dust falls. Declined: "As shown, but no gate" (no lamp to be seen, no dust for the town pier); "Ropes and flame only" (a cry from above or inside has no sign of its own until epic 7).
- **D3, whether the signs show in the ten listening setups:** "No signs in them (Recommended)": they run in Ears only and keep the lantern. Declined: "Signs as in any night"; "No lantern in them".

Asked during `gds-code-review`, 2026-12-22, with pictures of the first and the third from a trial copy on a page (https://claude.ai/artifact/UDP37ai8ZaWCNHfXEdSEYK):

- **D16, which way the flame leans on the screen:** "Turn it to your view (Recommended)". Declined: "Leave it, judge it on the laptop".
- **D11, where it leans for a cry in the town pier, from the landing:** "Toward the dust in the gate (Recommended)". Declined: "Leave it toward the bridge's end".
- **D7, what a sign does in Everywhere where light falls on it:** "Keep the glow everywhere (Recommended)". Declined: "Leave it as built".
- **D18, how the swaying rope stops:** "Let it settle (Recommended)", over the last half second. Declined: "Leave the jump".

What changes if one is overruled:

- **D1:** `night.tscn`'s one number (0.0 for black; the old light back for plain) and `test_night_look.gd`; DW-81; M13 and M14.
- **D2:** without the gate, `LandingView` keeps only the lamp's light, `dust_line(TOWN)` is empty and its test says so; with ropes and flame only, `CueViews` draws two cue ids and `test_sound_cues.gd`'s not-drawn list gains two.
- **D3:** `ShowSetups.EARS_ONLY` and its command go, and the traces still must not move.

Not asked, and open to being overruled: the lantern's place in the view, moved from where the page showed it (D16); how far the flame leans and how quickly, 35° and 0.15 a tick, which are gray-box values for one of the architecture's deferred decisions (DW-6; D16); the gate's posts 0.2 m farther apart and 0.3 m farther onto the pier than on the page (D17); three setups where the epic names one (D21); a revealed lesson cry pulls the flame only inside the light (D11); the returner's rope sways for its whole warning and wins over a shake (D9, D14); the caption asks `CueRules` (D13).

### References

- `_bmad-output/planning-artifacts/gdds/gdd-3d_game-2026-11-19/epics.md`: Epic 2 (goal, in and out); "what the stories must cover" (FR28, FR31, FR56; NFR17; A7, A8; DW-31; "the town gate's light ... to 2.7"; the plain self-lit look); "Epic 2: story detail" (story 2.7; R3, R7, R12; stories 2.8 to 2.11 for the boundaries).
- `_bmad-output/planning-artifacts/gdds/gdd-3d_game-2026-11-19/gdd.md`: Game Mechanics 1 ("Every sound has a visual cue"; the cue table; "One setting, three cue modes") and 6 (lanterns and light); Game Mechanics 2 (section 6 stands inside the gate's light); Art Style (light; comfort limits). `decision-log.md`: GD-9, GD-28, GD-44, GD-49.
- `_bmad-output/planning-artifacts/ux-designs/ux-3d_game-2026-11-19/EXPERIENCE.md`: HUD & Diegetic UI (the table of what carries what; the three cue modes; "What a flame's movements mean"); Accessibility Floor (flicker). `.decision-log.md`: UX-3, UX-25, UX-27, UX-29. `DESIGN.md`: "Not screen components".
- `_bmad-output/game-architecture.md`: AD-16, AD-34 (step 10), AD-35, AD-42, AD-45 and Novel Pattern 2 (the cue classes; "How far a flame's lean reaches"), AD-49, AD-55 (fog and the flame are deferred), AD-62, AD-67; System Location Mapping (`light_rules.gd`, `cue_rules.gd`, `lantern_view`, `cue_views`, `landing_view`); "Built when"; Deferred decisions (DW-6).
- `_bmad-output/project-context.md`: The night is a simulation; Rules, time and randomness inside the sim; Where things are; The night screen; Testing Rules.
- `_bmad-output/implementation-artifacts/2-6-ally-calls-with-captions.md`: D4 (facing), D10 (the cue mode), D18 (the caption band), D20 (`prepare_night()` and `night.command()`), D21 (`AllyCheck`); "Review Findings".
- `_bmad-output/implementation-artifacts/2-5-cry-limit-spacing-and-ambience.md`: D8 (the wind's cue), D13 (`NO_BED`).
- `_bmad-output/implementation-artifacts/1-7-the-overhead-read-out.md`: "Frames at 1080p".
- `_bmad-output/implementation-artifacts/deferred-work.md`: DW-6, DW-31, DW-32, DW-41, DW-62, DW-69, DW-71, DW-75, DW-79.

## Dev Agent Record

### Agent Model Used

Claude Opus 5.6 (`claude-opus-5-6`), in Claude Code.

### Debug Log References

- **T0, baseline** (`ec92c97`, untouched tree): `tools/ci.sh` passed: 5174 tests, 104 expected, 23 show-me setups, loudness spread 0.11 LU, 1164 s (19 min 24 s). The time is inflated: scratch engines ran beside it. The traces of the 21 night setups were saved before any code changed, all with exit 0.
- **T1, red first.** `test_light.gd` and `test_cues.gd` did not load on the untouched code (types and classes missing), as wanted.
- **T1, what the change moves.** A warning pushed in `NightDefs.one_night()` was logged by: `test_main_flow`, `test_cry_audio`, `test_span`, `test_night_sim`, `test_trace`, `test_warden`, `test_ally`, `test_show_setups`, `test_waves`, `test_bot_nights`. One pushed in `DeadRules.start_warning()`, by: `test_cry_audio`, `test_sfx_audio`, `test_night_sim`, `test_trace`, `test_voices`, `test_dead`, `test_ally`, `test_show_setups`, `test_waves`, `test_bot_nights`. Of those, checks that pinned something had to change in six: `test_show_setups` (23 to 26 names, 22 to 25 nights, who gets a command), `test_cry_audio` (24 to 27 names tried by the pin test: not on the story's list), `test_bot_nights` (ten to eleven paths, in three places), `test_waves` (22 to 25 nights looked at for a timetable problem: not on the story's list), `test_dead` and `test_sound_cues` (three cue classes to five). `test_caption` also changed (seven consumers to eight). No trace, no other sound test and no other sim test moved.
- **D5, read a hair wider.** "Exactly 4.0 m is lit" cannot be held by `<=` alone: places are single-precision numbers, and a point exactly 4 m off on a diagonal came out dark. `LightRules.REACH_SLACK` is a tenth of a millimetre; 4.0 m is lit in all 360 directions tried and 4.001 m in none. `CueCheck` has the same slack written out, and a test holds the two together. The undo list's "`<=` made `<`" is no change of the rule any more, and was replaced by three undos of the slack.
- **D16's trial columns.** The story has 921.5 to 986.8 for the lantern at 1280x720; the built boxes with every corner of the flame at full lean give 917.1 to 989.7 (the rows agree: 456.1 to 572.1). The test holds the built numbers. Every limit is met at the three canvas sizes.
- **D22's ticks.** All twelve changes of what shows and where the flame leans came on the ticks worked out by hand, on both spans, in the first run.
- **`CueCheck` and the lesson.** The check follows a night by its events, and `WARNING_STARTED` does not carry a lesson's cue state. So it covers warnings with none, says so in its header, and the suite notes any bot path that has one.
- **Guards deleted, their state cannot happen:** a cry with no row in `SoundCues` (in `lean_target()` and `pointers()`), and an unknown cue id in `CueViews`.
- **Editor's warnings** (all raised to errors, every script loaded, before and after): 72 and 72, the same but for one line number. One new one (a shadowed variable in `test_bot_nights.gd`) was fixed before the undo pass.
- **T12, undo:** undone 128, caught 128 (the 90 cells of the table are not among them: they are the separate run at the end of this line). Two entries of the undo list were not run as written: "the feet swapped for the eye" changes nothing in a flat rule, and the caption's question was tried with `ALWAYS` made hidden, not taken out (the code review took it out, and nothing failed: it is held since). "The phase check taken out", which the list expected to survive, is caught by two tests that build one of the dead in no known phase by hand. Four were not caught in the first round: one named the wrong test file; three were gaps, now closed (the view's question whether there is a lantern, the guard for a lean of zero, `section_view()` of the last section). The table of `CueRules.show()`: its 90 cells were flipped one by one, caught 90 of 90.
- **T12, traces:** all 21 night setups give the same event lines before and after (`GAME_LEFT` left out, which varies with the wall clock).
- **The bot file:** 512 s of engine time before the story and 528 s after it, both dealt over six engines at once with other runs beside them: about 16 s more.
- **The whole suite in the scratch copy, before the files were copied over:** every test file run, the bot's in six parts; three files had a check that still counted the old number of setups or paths (`test_cry_audio`, `test_waves`, `test_bot_nights`), corrected and run again, and then nothing failed. The game's smoke runs as `ci.sh` makes them, the three new setups among them: 30 runs, none with an error or a warning; 26 setups listed. All files but the bot's were then run once more in one engine, as CI runs them: 5220 checks, none failed. The whole CI on the final tree is the commit's own hook (`d1d22bc`): all checks passed, 5734 tests, 106 expected, 26 show-me setups, loudness spread 0.11 LU, 1191 s (19 min 51 s).
- `tools/ci.sh`: not changed. Its comments name no number of setups. No loudness run was needed: no sound was added, and the four `loudness.json` files are byte for byte the same.

**Frames at 1080p** (T13; a scratch scene in a scratch copy that opens `main.tscn` and saves the frame of a given sim tick; `--fixed-fps 60 --seed=1`; Xvfb, Forward+ on llvmpipe, not a real graphics card; red channel, 0 to 255):

| What | Measured |
|---|---|
| The pool, `lantern_cues` tick 500, straight ahead | 142 at 2.5 m, 85 at 3 m, 53 at 3.5 m, 24 at 4, 4.5, 5 and 6 m; the same frame with the lantern's light off: 24 everywhere |
| The target "4 m at most a tenth of 3 m" | holds for the lantern's own light (0 of 61 over the dim night's 24); the raw numbers are 24 and 85, because the night is not black |
| Lantern, tick 300 | body in columns 1382 to 1479 and rows 743 to 857; with the flame leaning left, columns 1373 to 1479, rows 686 to 857 |
| Lean, the middle of the flame's upper half against its lower half (the label said top against foot; corrected by the code review: that is -42, -23 and +8 px, worked out by projection) | none: -1 px; Grappler ahead left: -18; Diver ahead: -11; returner ahead right: +3. As built then; the review turned the lean |
| Left rope of section 3, ticks 300 and 303 | drawn at column 256 and 264, its rest place being 256: tick 300, which the story names, is 240 ticks into the warning, exactly ten shakes, so the rope passes its middle there. The shift is seen on 303 |
| Slats, one of the Diver's last ticks against the tick after it ended | 54,070 pixels differ in the upper part of the view |
| Gate's light, `gate_cues` from the landing | 123 at z 0, 101 at -2, 77 at -3, 48 at -4, 34 at -4.5, 24 at -5 (the far edge) and beyond |
| `gate_cues`, section 5's left rope while its whisper runs (ticks 966, 978) | at its rest place on both |
| `cues_everywhere` against In the light | the far pier's dust 331 px brighter, section 1's rope 208 px |
| The far pier's dust, 3.92 m and 2.98 m off the span's end | 12 of 12 pieces brighter than the wall at both; at 3.92 m four of them by the lantern (39 to 59) and eight only by the dim night's own light (23 against 1) |

**The 3-a-second rule**, 120 frames each: whole cycles in 2 s: shake 4 (lit) and 5 (self-lit), sway 1; of the slats and the pieces of dust that could be followed, none passed its middle the same way more than once (counted by the code review on these frames; the count was missing). Largest step of a window's mean brightness between two frames, as a part of its mean: shake 3.4%, self-lit rope 4.5%, sway 1.9%, slats 0.4%, dust 2.5%.

### Completion Notes List

- **What was built.** The warden carries a lantern that lights 4 m; the town gate's lamp lights the last section and the landing. While a warning runs and its place is lit, its sign shows: the rail's rope shakes, or sways with the tune; pale slats turn over the section; pieces fall down the pier. The flame leans to the nearest cry in the lantern's own light. The night is dim. Everything seen comes from two pure rule scripts (`LightRules`, `CueRules`); nothing is stored but the lesson's state, and no event is added.
- **Three setups:** `lantern_cues`, `gate_cues`, `cues_everywhere`. The ten listening setups run in Ears only, as Sonlm chose.
- **For M6 and DW-6: the lean to the right is hard to see.** It is a true direction in the world, and the lantern hangs at the right of the view, so a flame that leans away from the eye is drawn leaning toward the middle. For a cry ahead to the right that takes away nearly all of the lean: 8 px, against 42 to the left (corrected by the code review; this said 3 and 18). Built as the story says; **changed by the code review** (Sonlm's choice): the lean is now turned to the view, 31 px right and 30 px left.
- **For M9: `gate_cues` starts on the middle of section 6, where a level look shows only the last 35 cm of that section's deck,** and the slats turn right overhead. `WATCH.md` tells Sonlm to step back onto the landing first. The setup is as the story's D21 has it.
- **While the warden climbs up or crosses a gap** the feet are 1.4 or 2.4 m under the deck and the drawn light hangs over the feet, so the pool leaves the deck though the flat rule still calls it lit. As D5 and D16 have it; written into DW-62.
- **DW-80 and DW-81 opened;** DW-6, DW-31, DW-62, DW-69 and DW-75 have a line each.

**Screen checks on a virtual display** (Forward+ on llvmpipe, CPU Vulkan, not a real graphics card; frames in the session's scratchpad under `shots/`, not in the repository). They were taken with T13's scratch scene, not with `--write-movie`: it saves the frame of a named sim tick.

- **M1: verified on a virtual display** (`lc_00300.png`, `lc_00303.png`, 120 frames `wshake_*`): the rope of section 3's left rail moves from side to side. Whether it is noticed: NOT verified, needs Sonlm.
- **M2: NOT verified, needs Sonlm** (it is a walk). By test: 20 ticks of walking back hide the sign.
- **M3: verified on a virtual display** (`lc_00700.png`): five slats over the section ahead, gone on tick 1081. Whether they read as a sign overhead: NOT verified, needs Sonlm.
- **M4: verified on a virtual display** (`dust_02150.png` at 3.9 m, `dust_02185.png` at 3.0 m; `m4_01900.png`, from mid-span while the sobbing runs: not one pixel at the far pier differs from a frame with no cry): pieces fall down the far pier's wall when close. The walk itself: NOT verified, needs Sonlm.
- **M5: NOT verified, needs Sonlm** (whether two movements look different). Measured: the sway makes 1 whole cycle in the 2 s in which the shake makes 4.
- **M6: NOT verified, needs Sonlm** (whether a lean is read). Drawn since the code review: left for the whisper, upright for the shriek ahead, right for the tune (`fin_lc_00300.png`, `fin_lc_00700.png`, `fin_lc_01311.png` of the review's scratchpad).
- **M7: verified on a virtual display** (`lc_00500.png`): the flame stands straight with no cry. Whether it is told from the flame of a cry straight ahead, which is 5 px shorter: NOT verified, needs Sonlm.
- **M8: NOT verified, needs Sonlm** (whether anything bothers the eye). Measured above: no more than 2.5 cycles a second, no step of brightness over 4.5%.
- **M9: verified on a virtual display** (`m9_00300.png` and `m9_00306.png`, `gateland_00700.png`, `gatedust_01950.png`): from the landing, with no lantern, section 6's left rope is lit by the gate's lamp and moves (at its rest place on tick 300, 4.5 px of the 1280-wide canvas off it on 306), and the slats and the falling pieces are lit too. Whether they are noticed: NOT verified, needs Sonlm.
- **M10: verified on a virtual display** (`m10_00966.png`, `m10_00978.png`): while the whisper under section 5 runs, its rope is drawn exactly at its rest place on both, and nothing is listed for it. What the ear and eye make of it: NOT verified, needs Sonlm.
- **M11: NOT verified, needs Sonlm** (whether a faint shape 15 m off is seen). Drawn: `every_00300.png` (a thin pale line, 208 px) and `every_02600.png` (twelve small points). They are small.
- **M12, M13, M14: NOT verified, need Sonlm** (the lantern's place, the darkness and how far planks are read, on the laptop's screen).

**Sonlm's answers, 2026-12-22.** Fourteen checks in five runs were too many ("Isn't this way too much playtest"), so Sonlm was asked for one run, `lantern_cues`, and three questions. Typed: could you see where each cry came from: "Somewhat"; did you notice the flame leaning: "I think normal person don't notice that"; the darkness: "Fine for now". Then picked in the choice window:

- **Which signs were hard to see or understand:** falling dust, swaying rope, shaking rope. The pale shapes overhead were not picked. So M1, M4 and M5 are answered "not clearly": **DW-83**, for story 2.9.
- **The flame (M6):** "Fix it in epic 5 (Recommended)". Declined: "Make it clearer now"; "Drop the lean". So the lean is not read as it is: DW-6, now story 5.3's.
- **The darkness (M13):** fine for now; DW-81 stays open for the fog.
- **Not asked, and not verified by a person:** M2, M7 to M12, M14 and M13's gaps: **DW-84**.

The lines above say what a frame showed; these answers are what a person said. Nothing in the game was changed for them in this story.

Agent time: 2026-12-22 13:31 +0700 to 2026-12-22 14:31 +0700, when the commit was started (1 h 0 min), measured by the agent.

### File List

- `_bmad-output/implementation-artifacts/2-7-cues-in-the-carried-lanterns-light.md`
- `_bmad-output/implementation-artifacts/deferred-work.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `_bmad-output/project-context.md`
- `game/tests/watch/cue_check.gd`
- `game/tests/watch/cue_check.gd.uid`
- `game/tests/watch/test_bot_nights.gd`
- `game/tests/watch/test_caption.gd`
- `game/tests/watch/test_cry_audio.gd`
- `game/tests/watch/test_cues.gd`
- `game/tests/watch/test_cues.gd.uid`
- `game/tests/watch/test_cue_views.gd`
- `game/tests/watch/test_cue_views.gd.uid`
- `game/tests/watch/test_dead.gd`
- `game/tests/watch/test_lantern_view.gd`
- `game/tests/watch/test_lantern_view.gd.uid`
- `game/tests/watch/test_light.gd`
- `game/tests/watch/test_light.gd.uid`
- `game/tests/watch/test_night_look.gd`
- `game/tests/watch/test_night_look.gd.uid`
- `game/tests/watch/test_night_sim.gd`
- `game/tests/watch/test_show_setups.gd`
- `game/tests/watch/test_sound_cues.gd`
- `game/tests/watch/test_span_geometry.gd`
- `game/tests/watch/test_span_view.gd`
- `game/tests/watch/test_tune_beats.gd`
- `game/tests/watch/test_tune_beats.gd.uid`
- `game/tests/watch/test_waves.gd`
- `game/watch/content/sound_cues.gd`
- `game/watch/content/tune_beats.gd`
- `game/watch/content/tune_beats.gd.uid`
- `game/watch/debug/bot/night_bot.gd`
- `game/watch/debug/debug_tools.gd`
- `game/watch/debug/show/show_setups.gd`
- `game/WATCH.md`
- `game/watch/night/caption.gd`
- `game/watch/night/cue_views.gd`
- `game/watch/night/cue_views.gd.uid`
- `game/watch/night/landing_view.gd`
- `game/watch/night/landing_view.gd.uid`
- `game/watch/night/lantern_view.gd`
- `game/watch/night/lantern_view.gd.uid`
- `game/watch/night/night.gd`
- `game/watch/night/night.tscn`
- `game/watch/night/section_view.gd`
- `game/watch/night/span_view.gd`
- `game/watch/sim/cue_pointer.gd`
- `game/watch/sim/cue_pointer.gd.uid`
- `game/watch/sim/cue_rules.gd`
- `game/watch/sim/cue_rules.gd.uid`
- `game/watch/sim/dead_rules.gd`
- `game/watch/sim/dead_state.gd`
- `game/watch/sim/light_constants.gd`
- `game/watch/sim/light_constants.gd.uid`
- `game/watch/sim/light_rules.gd`
- `game/watch/sim/light_rules.gd.uid`
- `game/watch/sim/night_def.gd`
- `game/watch/sim/night_defs.gd`
- `game/watch/sim/night_sim.gd`
- `game/watch/sim/night_types.gd`
- `game/watch/sim/span_geometry.gd`
- `game/watch/sim/start_state.gd`
- `game/watch/sim/warning_start.gd`

## Change Log

- 2026-12-22: story created (gds-create-story), with trials in a scratch copy of `game/` at `32fed19`: a lantern light and a gate lamp on a virtual display, the deck's brightness by distance for each, three levels of dark rendered from five places, gray-box stand-ins for fog and dust as moving loops, and the lantern's place projected onto three canvas sizes. Sonlm chose from the pictures: the dim night, the gray pieces with a gate, and no cue in the ten listening setups.
- 2026-12-22: story implemented (gds-dev-story), T0 to T13. The carried lantern and the gate's light as rules, `CueRules`, the lean; the dim night, the lantern in the hand, the gate, the slats, the dust and the moving ropes; the cues bot path with `CueCheck`; three show-me setups, and the ten listening setups in Ears only. Status: review. M1 to M14 are owed by Sonlm.
- 2026-12-22: code review (gds-code-review, each of the three reviewers on two models): 4 decisions, all taken by Sonlm as recommended, 17 patches, 1 deferred (DW-82), 10 dismissed. The flame leans to the cry's side of the view and, for the town pier, to the gate; signs keep their glow near the light in Everywhere; the swaying rope settles before the tune ends; tests that would have missed real mistakes; the guide and the records corrected. Status stays review: M1 to M14 are owed by Sonlm.
- 2026-12-22: Sonlm's answers from one run of `lantern_cues`: the ropes and the dust are hard to see or understand (DW-83, story 2.9), the flame's lean is not noticed (DW-6, story 5.3), the darkness is fine for now; the looks not asked are DW-84. Status done.
