---
name: blender-pack-base-game-models
description: Since 2026-12-22 Sonlm builds the base game's models in Blender with Claude; pack in blender/ in the repo; finish C picked 2026-12-23; surroundings and movement wanted next; nine look rounds still wait for picks
metadata:
  type: project
---

Sonlm asked on 2026-12-22 what to give a Claude in Blender to make the base game ("super good", "detailed as possible", open source and a swarm are fine), then "can you continue with blender". The answer is the root folder `blender/`: START.md first (prompts), BRIEF.md, assets.json (sizes, parts, clips), DECISIONS.md, tools/, make/, out/.

State of 2026-12-23: thirteen assets are finished (planks, beams, posts, ropes, both piers, landing, tally board with its strokes, hook line, name timber, dust). Nine look rounds are drawn and wait for letters from Sonlm: lantern, hammer, hook, trapdoor, swing-beam, pole, gate, town, the dead. They pick on a private claude.ai page, "Pick the bridge's look", which copies one line "My picks: ...". Sonlm has not judged the house style yet (old mountain carpentry, chosen by Claude to be able to start). No round is drawn for ally, bell, oil flask, wedge and the warden's arms; the arms come after lantern and hammer.

**Why:** the design documents plan sourced art only after gate 2; this is a newer wish of Sonlm's, written nowhere else.

**How to apply:** models stay in `blender/`, out of `game/`, until gate 2 or until Sonlm says otherwise. Write a pick into DECISIONS.md and as `"picked"` into assets.json, then build the final model. Each of the three swing-beams changes the GDD (a beam that hangs from the 1 m rail cannot reach across 5 m), so that pick needs a GDD note too. Looks go to Sonlm as rendered variants ([[screens-must-read-on-sonlm-laptop]]), and every reason beside a picture must be true in that picture: a reader without context found five that were not.

**2026-12-23, the finish comes first:** Sonlm on the coloured models: "is that its true form? It looks very basic". Flat colours are not enough. A finish round is on the pick page as its first group: A real surfaces, B ink lines, C both. **Sonlm took C the same day** ("i will take C in blender"). Scripts: `make/look_finish.py`, `make/paint_finish.py`, `tools/surface.py`. `tools/dress.py` writes the surface into a .glb; it ran on hammer_b, lantern_a, plank_a and grappler_a (three at a time at most: four at once ran out of memory). Those four were looked at the same day in Godot (`tools/godot_look/`, two photos on the pick page) and in an open Blender window: the surfaces hold, and a small shader keeps the dead grey in warm light. Sonlm was sent the four as one .blend, `finish_test.blend`. Not done: dress all finished models and give each plank its own grain. Speed on a GTX 1050 and the ink lines in the engine wait for epic 7.

**2026-12-23, surroundings and movement:** in the same message Sonlm wrote: "Also what about the environment and animation in blender. All of them still looks barebone". So a model is not judged alone: Sonlm wants to see the place around the bridge (gorge, ruin, town) and things that move. The sheet for the surroundings is `blender/packages/7_around.md`; every form in it is Claude's proposal.
