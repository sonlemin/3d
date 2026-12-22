---
name: blender-pack-base-game-models
description: Since 2026-12-22 Sonlm builds the base game's models in Blender with Claude; the pack to give it is blender/ in the repo, and what is still owed on it
metadata:
  type: project
---

Sonlm asked on 2026-12-22 what to give a Claude in Blender to make the base game ("super good", "detailed as possible", open source and a swarm are fine). The answer is the root folder `blender/`: START.md (prompts), BRIEF.md, assets.json (sizes, parts, clips), tools/, examples/, DECISIONS.md (all looks open), SOURCES.md.

**Why:** the design documents plan sourced art only after gate 2; this is a newer wish of Sonlm's, written nowhere else.

**How to apply:** models stay in `blender/`, out of `game/`, until gate 2 or until Sonlm says otherwise. Looks go to Sonlm as rendered variants ([[screens-must-read-on-sonlm-laptop]]). Tested: tools on Blender 5.2.6 and 5.3.1, 28 broken models caught. Still owed (stopped by the usage limit): a cold read of the brief by a fresh agent, a check of its numbers against the code, research on how Claude connects to Blender (timeouts), a run of the prompts.
