---
name: blender-pack-base-game-models
description: Since 2026-12-22 Sonlm builds the base game's models in Blender with Claude; pack in blender/ in the repo; finish C picked 2026-12-23; the same day Sonlm asked for many real pictures, six-sided sheets and open-source (Poly Haven, CC0) base models first, so everything important was built again that way
metadata:
  type: project
---

Sonlm asked on 2026-12-22 what to give a Claude in Blender to make the base game ("super good", "detailed as possible", open source and a swarm are fine), then "can you continue with blender". The answer is the root folder `blender/`: START.md first (prompts), BRIEF.md (section 12: the finish and the living scene; section 13: real things first), assets.json (sizes, parts, clips), DECISIONS.md, CREDITS.md, tools/, make/, out/, scene/.

**What Sonlm said, 2026-12-23, in this order:**
- on the flat coloured models: "is that its true form? It looks very basic"
- after a round of three finishes: "i will take C in blender" (real surfaces with ink lines on them)
- "Also what about the environment and animation in blender. All of them still looks barebone"
- "Can't you download your own pictures (just download a lot). Also make a six faced or four face when viewer looking from right left, forward backward. Up down to get a better. What about open source like PolyHaven to get a base design down first. I thought the games have multiple bridges"

**State, evening of 2026-12-23:** built again on real things, letter D: lantern, hammer, hook, three lantern poles, gate, the dead (on three museum scans of stone mourners), the warden's hand (a stand-in), the things on landing and in the yard. Still Claude's own shapes, with photo surfaces: planks, posts, ropes, piers, the town's houses, the old bridge, the outline of the cliffs (a scanned wall's relief is pressed into them). The new dead do not move yet; the old ones have the clips. Waiting for Sonlm on the private page "Pick the bridge's look" (updated the same day; one line comes back, "My answers: ..."): keep or change for each D, a letter for trapdoor (Claude would take C) and swing-beam (A). A 42 s film exists with the first models; the arms, ally, bell, oil flask and wedge are not drawn. Not judged and not asked on the page: the house style (old mountain carpentry, chosen by Claude to be able to start) and the town. Speed on a GTX 1050 and the ink lines in the engine wait for epic 7.

**Why:** the design documents plan sourced art only after gate 2; the Blender work is a newer wish of Sonlm's, written nowhere else. "Basic" and "barebone" are Sonlm's words for forms that Claude made up and for models shown alone. The bar is: real, rich, believable.

**How to apply:**
- Never invent a form that somebody has already photographed or scanned. Download 50 to 100 pictures (`tools/refs.py`), start from an open-source model (`tools/base.py`: Poly Haven, Cleveland Museum of Art, Godot XR Tools; only CC0 or CC BY, the repo is public), draw the real one and ours from six sides (`tools/six.py`, `refs.py pair`), then show ours at night in the living scene (`make/look_night.py -- <group>:d`), moving if it can.
- Models stay in `blender/`, out of `game/`, until gate 2 or until Sonlm says otherwise.
- Write a pick into DECISIONS.md and as `"picked"` into assets.json, then build the final model. Each of the three swing-beams changes the GDD (a beam that hangs from the 1 m rail cannot reach across 5 m), so that pick needs a GDD note too.
- Looks go to Sonlm as rendered pictures ([[screens-must-read-on-sonlm-laptop]]), and every reason beside a picture must be true in that picture.
- The game has ONE bridge, by Sonlm's own design (brainstorm of 2026-11-12, "One Bridge": variety from seasons, scars and rigs). On 2026-12-23 they thought there were several. The second bridge in the fog is only scenery. If they want more, that is a change of the GDD and the epics, not of the models.

**Unfinished round (2026-12-23, 22:15):** Sonlm asked "Fix the not good yet" (the new dead move; planks, posts, ropes, piers and town on real things; trapdoor and swing-beam after real mechanisms). It stopped at the usage limit, with nothing of it in the repository or on the page yet. Read `~/blender_round_2026-12-23/STATE.md` first: what is done, what is not checked, what is left.
