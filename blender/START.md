# Start here, Sonlm

This folder is what you give to Claude to build the base game's models in Blender. You need Blender 5.2 LTS (the tools were also tested on 5.3).

1. Get the code: `git clone -b ear-test-prototype https://github.com/sonlemin/3d.git`, or `git pull` in a clone you have.
2. Choose how Claude reaches Blender. Details are in `CONNECT.md`.
   - **Best for building:** Claude Code, opened in the `3d` folder. It runs Blender in the background and looks at the pictures itself. No add-on.
   - **Best for looking and changing things together:** Claude Desktop with the official Blender connector. You see every step in the open Blender window.
3. Paste one of the prompts below. In Claude Desktop also give the full path of the `blender` folder.
4. Your part: look at the pictures and pick. Everything that is a matter of taste comes to you as pictures with letters.
5. To see it all alive, open a file from `scene/` in Blender and press Space: you are the warden on the bridge at night, and the dead come, with the game's own sounds. F12 draws one picture with all its ink lines. `make/night.py` and `make/film.py` build these scenes; section 12 of `BRIEF.md` says how.

Models stay in this folder for now. Your own rule says no art in the game before gate 2 passes.

## What is in here

| File | For |
|---|---|
| `BRIEF.md` | the rules, the look, the way of working. Claude reads it first |
| `packages/` | one sheet for each group of assets: what each thing does, how it is seen, the traps |
| `assets.json` | the contract: sizes, budgets, parts, clips. The check reads it |
| `DECISIONS.md` | what you have picked, and what is still open |
| `BLENDER5.md` | old Blender calls that no longer work, and the new ones |
| `SOURCES.md`, `CREDITS.md` | free models and animations with checked licences; what was used |
| `tools/`, `examples/` | the kit that checks and draws every model, the shared forms, a worked figure and a worked pair of arms; the finish you picked (`dress.py`, `ink.py`) |
| `GAME.md` | what the game will have to do for these models, later |
| `make/`, `out/`, `pictures/` | the scripts, the finished .glb files, the pictures |
| `scene/` | the living scene, ready to open, and its textures |

## Your picks come first

You have picked the finish: **C, real surfaces with ink lines on them.** Everything that needed no pick is made: the bridge, the piers, the ropes, the tally board, and what stands round the bridge: cliffs, the old bridge in the fog, mountains, the town's yard. Some things were built on the idea Claude would take, so that the scene could move (`DECISIONS.md`, "Built before you picked"). The rest waits for you. The pictures are drawn, three ideas each, with letters:

`look_lantern.png`, `look_hammer.png`, `look_hook.png`, `look_trapdoor.png`, `look_swingbeam.png`, `look_pole.png`, `look_town.png`, `look_gate.png`, `look_dead.png` in `pictures/`.

`DECISIONS.md` says in one line what each letter is and which one Claude would take. You need not pick all at once. Lantern and hammer help most, because the warden's arms are built around them. "None of these, more like ..." is a good answer too.

## Prompt 1: build what I picked

> My picks: lantern A, hammer B. Read blender/BRIEF.md and blender/BLENDER5.md completely. Write the picks into blender/DECISIONS.md and blender/assets.json. Then read everything `kit.order("lantern")` prints and the draft in blender/make/look_lantern.py, and build the final lantern in blender/make/lantern.py. After each kit.finish open every picture it wrote, name three faults and mend them, until the check says PASS and the picture is good. Show me the pictures. Then do the same for the hammer. Change nothing in game/.

## Prompt 2: a look round, for what has no board yet (ally, bell, oil flask, wedge, the warden's arms)

> Read blender/BRIEF.md completely and blender/DECISIONS.md. Do the look round of section 8 for: the warden's arms. Three really different ideas, side by side in one picture. Say which one you would take and why, then wait for my pick. Write my pick into blender/DECISIONS.md and build the final model.

## Prompt 3: the swarm (Claude Code)

> Read blender/BRIEF.md completely. You are the orchestrator of section 9. My picks: lantern A, hammer B, hook B, trapdoor C. Write them into blender/DECISIONS.md and blender/assets.json. Use subagents, at most four at once, one asset each, each with its own background Blender: they build the final models of what I picked. Give each finished model to a fresh agent that only looks at the pictures and names faults, and have them mended. Meanwhile prepare the look rounds for ally, bell and arms, and bring me the comparison pictures. Never pick a look for me. Change nothing in game/.

## Prompt 4: a new moment in the living scene

> Read blender/BRIEF.md, above all section 12, and the first lines of blender/make/film.py. Add a shot to make/film.py: <what happens, for example "a hatchling runs between my feet while a Grappler is on the rail">. Announce each of the dead by its sign, as the game does. Look at eight moments of it as plain shapes (`plain:`), then in full (`at:`), name three faults, mend them, then draw the shot and give me the video.

## Prompt 5: mending

> Read blender/BRIEF.md. In blender/pictures/<name>.png I do not like: <what>. Mend it in blender/make/<name>.py, run it, look at the new pictures, and show me before and after.
