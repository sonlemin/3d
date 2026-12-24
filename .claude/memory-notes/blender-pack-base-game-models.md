---
name: blender-pack-base-game-models
description: Since 2026-12-22 Sonlm builds the base game's models in Blender with Claude; pack in blender/ in the repo; finish C picked 2026-12-23; the same day Sonlm asked for many real pictures, six-sided sheets and open-source (Poly Haven) base models first, then "Fix the not good yet"; since 2026-12-24 everything visible is built that way and moves
metadata:
  type: project
---

Sonlm asked on 2026-12-22 what to give a Claude in Blender to make the base game ("super good", "detailed as possible", open source and a swarm are fine), then "can you continue with blender". The answer is the root folder `blender/`: START.md first (prompts), BRIEF.md (section 12: the finish and the living scene; section 13: real things first), assets.json (sizes, parts, clips), DECISIONS.md, CREDITS.md, tools/, make/, out/, scene/.

**What Sonlm said, in this order:**
- 2026-12-23, on the flat coloured models: "is that its true form? It looks very basic"
- after a round of three finishes: "i will take C in blender" (real surfaces with ink lines on them)
- "Also what about the environment and animation in blender. All of them still looks barebone"
- "Can't you download your own pictures (just download a lot). Also make a six faced or four face when viewer looking from right left, forward backward. Up down to get a better. What about open source like PolyHaven to get a base design down first. I thought the games have multiple bridges"
- to my list of what was not good yet (the new dead do not move; planks, posts, ropes, piers, houses are my own shapes; no real trapdoor or swing-beam found): "Fix the not good yet"
- 2026-12-24, asked what to keep and which two letters: "Pick C" (trapdoor C, the strung planks, and swing-beam C, the hung log; no change asked for anything else, so work goes on with letter D of all things, which is not a pick)

**State, 2026-12-24:** everything one sees is now built on something real (letter D in DECISIONS.md, every source in CREDITS.md): the three dead on scanned stone mourners with 21 movements; planks, beams, posts and ropes on one real pier; both piers from one photographed castle wall; the town after four real old houses; the landing and the path behind the gate from eleven real slabs, the count's board from a real slab of slate; six working traps after patents and old books (letters A, B, C each; Claude would take trapdoor C, the strung planks, and swing-beam C, the hung log). Only the ruin of the old bridge, a black outline in the fog, is Claude's own shape. All of it stands on the page "Pick the bridge's look" (https://claude.ai/artifact/BTLfNbt5ZQivE2cVYSRrvu) with a film of 84 seconds. Both traps are picked (C and C, written into DECISIONS.md, assets.json and the GDD's decision log as GD-78 and GD-79, wording owed in DW-62). **Since the evening of 2026-12-24:** both picked traps are finished and move; the practice pin is made. For the six open letters Sonlm said the same evening: "Take your pick. Also are you doing any model or asset or just waiting to render". So Claude picked what it had proposed: bell A, oil flask B, wedge and crack C, ally C (the log driver), arms C (the rigger), the lantern on a strap at the right wrist (GD-80 to GD-85). They are final models under plain names (`bell`, `oil_flask`, `wedge`, `nest_crack`, `ally`, `arms`); the lantern got a door on its left side for the refill.

**Why:** the design documents plan sourced art only after gate 2; the Blender work is a newer wish of Sonlm's, written nowhere else. "Basic" and "barebone" are Sonlm's words for forms that Claude made up and for models shown alone. The bar is: real, rich, believable, moving.

**How to apply:**
- Never invent a form that somebody has already photographed or scanned. Download 50 to 100 pictures (`tools/refs.py`), start from an open-source model (`tools/base.py`: Poly Haven, Cleveland Museum of Art, Godot XR Tools; only CC0 or CC BY, the repo is public), draw the real one and ours from six sides (`tools/six.py`, `refs.py pair`), then show ours at night in the living scene (`make/look_night.py -- <group>:d`), moving if it can. For things nobody photographed (traps), old patents and engineering books in the public domain show machines that worked.
- "Take your pick" was said for these six letters only; a new look still goes to Sonlm as pictures, with a recommendation. And "are you doing any model ... or just waiting to render": while pictures are drawn, model something, and say what.
- A list of what is "not good yet" at the end of a message is read as work to do: Sonlm answers "Fix the not good yet". So name only what is really weak, and what I would do about it.
- A file that Sonlm will open is first opened in a real window on a virtual screen (`xvfb-run`) and photographed: the scene given on 2026-12-23 opened plain gray, and only that test showed it.
- A mechanism is tried out before it is recommended, at many places: the hung log threw off all ten figures of the first test, but only 25 of 30 of the next. Say such numbers, and that the game's rule decides, not the test.
- Models stay in `blender/`, out of `game/`, until gate 2 or until Sonlm says otherwise.
- Write a pick into DECISIONS.md and as `"picked"` into assets.json, then build the final model. A pick that changes the GDD gets a GD number in its decision log and a line in DW-62.
- Looks go to Sonlm as rendered pictures ([[screens-must-read-on-sonlm-laptop]]), and every reason beside a picture must be true in that picture.
- The game has ONE bridge, by Sonlm's own design (brainstorm of 2026-11-12, "One Bridge": variety from seasons, scars and rigs). On 2026-12-23 they thought there were several. The second bridge in the fog is only scenery. If they want more, that is a change of the GDD and the epics, not of the models.

**Weather and light (asked 2026-12-24):** "What about creating more models and environment like rain, fog, smog, thunder, lightning, mist, cloud (volumetric or something), shadow and light, sun, moon, half moon, sunlight, moonlight, rainbow,..." **How to apply:** draw them in Blender as options with letters on a page of their own; say plainly what each does to hearing the dead first; none goes into `game/` before gate 2. Thirteen skies are made (`make/weather.py`, sheet `packages/8_sky.md`). Tie them to Sonlm's own seasons (brainstorm of 2026-11-12, idea 80, "Weather is the wave designer"): fog = Fog Season, rain and the sea of mist = Swell Season, storm = Wind Season; the one-night game has only dusk, night, the paling sky and dawn.
