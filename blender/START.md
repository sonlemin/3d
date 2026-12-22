# Start here, Sonlm

This folder is what you give to Claude to build the base game's models in Blender. You need Blender 5.2 LTS or 5.3 (the tools were tested on both).

1. Get the code: `git clone -b ear-test-prototype https://github.com/sonlemin/3d.git`, or `git pull` in a clone you have.
2. Give Claude this folder. Claude Code: open it in the `3d` folder. Claude connected to an open Blender: put the full path of the `blender` folder into the prompt.
3. Paste one of the prompts below.
4. Your part: look at the pictures and pick. Everything that is a matter of taste comes to you as pictures with letters.

Models stay in this folder for now. Your own rule says no art in the game before gate 2 passes.

## Prompt 1: the first model

> Read blender/BRIEF.md completely, then the entry of side_beam in blender/assets.json and blender/examples/make_plank.py. Build side_beam_a and side_beam_b with blender/tools/kit.py. After each kit.finish open every picture it wrote, name three faults and mend them, until the check says PASS and the picture is good. Then show me the pictures. Change nothing in game/.

## Prompt 2: a look round (lantern, hammer, hook, the dead, the gate ...)

> Read blender/BRIEF.md completely and blender/DECISIONS.md. Do the look round of section 8 for: lantern. Three really different ideas, side by side in one picture. Say which one you would take and why, then wait for my pick. Write my pick into blender/DECISIONS.md and build the final model.

## Prompt 3: the swarm (Claude Code in a terminal)

> Read blender/BRIEF.md completely. You are the orchestrator of section 9. Use subagents, at most four at once, one asset each, each with its own background Blender. First the span: side_beam, rail_rope, rail_post, gap_rope, far_pier, town_pier, landing, tally_board, chalk_stroke. Give each finished model to a fresh agent that only looks at the pictures and names faults, and have them mended. Then prepare the look rounds for lantern, hammer and hook, and bring me the comparison pictures. Never pick a look for me. Change nothing in game/.

## Prompt 4: mending

> Read blender/BRIEF.md. In blender/pictures/<name>.png I do not like: <what>. Mend it in blender/make/<name>.py, run it, look at the new pictures, and show me before and after.
