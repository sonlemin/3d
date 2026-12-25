# Start here, Sonlm

This folder is what you give to Claude to build the base game's models in Blender. You need Blender 5.2 LTS (the tools were also tested on 5.3).

1. Get the code: `git clone -b ear-test-prototype https://github.com/sonlemin/3d.git`, or `git pull` in a clone you have.
2. Choose how Claude reaches Blender. Details are in `CONNECT.md`.
   - **Best for building:** Claude Code, opened in the `3d` folder. It runs Blender in the background and looks at the pictures itself. No add-on.
   - **Best for looking and changing things together:** Claude Desktop with the official Blender connector. You see every step in the open Blender window.
3. Paste one of the prompts below. In Claude Desktop also give the full path of the `blender` folder.
4. Your part: look at the pictures and pick. Everything that is a matter of taste comes to you as pictures with letters.
5. To look around in it, open a file from `scene/` in Blender: you are the warden on the bridge at night. The first time, Blender prepares the surfaces for a while; then everything is lit. If the view is plain gray, click the third of the four round buttons at its top right (Material Preview). F12 draws one picture in full.
   - `look.blend`: everything in one place. The dead in it are held in the middle of a movement.
   - `climb.blend`: press Space, and one of the dead climbs up beside you, with the game's own sounds.
   - `make/look_night.py` and `make/film.py` build these scenes and more of them; section 12 of `BRIEF.md` says how.

Models stay in this folder for now. Your own rule says no art in the game before gate 2 passes.

## Built on real things

On 2026-12-23 you asked for real pictures, for all six sides, and for open-source models as a base. That is how it is done now (section 13 of `BRIEF.md`): Claude downloads fifty to a hundred pictures of a thing, takes a real or scanned model to start from (Poly Haven and others, all free for any use), looks at it from six sides, changes only what the game needs, and puts both side by side. Nearly everything in the scene is built this way now: lantern, hammer, hook and lantern poles; the bridge's planks, beams, posts and ropes, and its two piers; the paving, the slate on which the night is counted, the gate and the town's houses; the dead with all their movements; the warden's hand; the things on the landing and in the yard. The cliffs and the mountains stand where Claude put them, with a real wall of rock pressed into them. Still Claude's own shape: the ruin of the old bridge, far off in the fog, where only its outline is seen. The two traps you picked, and the bell, the oil flask, the wedge, the ally's clothes and the warden's arms, follow things that people really built, wore and used. `CREDITS.md` names everybody whose work is in it.

After a fresh clone the downloads and the surfaces are not there. One command makes them, it takes an hour or more: `uv run --no-project --with numpy --with pillow python tools/fresh.py do`. You need it only to build or to draw. To look around, open a file from `scene/`.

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
| `scene/` | two scenes, ready to open, and their textures |

## Your part

You have picked the finish (**C**, real surfaces with ink lines on them), the trapdoor (**C**, the strung planks) and the swing-beam (**C**, the hung log). On 2026-12-24 you said "Take your pick" about the six open letters, so Claude took what it had proposed:

| Thing | Picked | Why, in one line |
|---|---|---|
| Your own bell | **A**, the forked post | it stands free beside the gate, and its rope has a thick wool grip that you find from the bridge |
| The oil flask | **B**, the glass measure | one sees at once whether it is full |
| The wedge and the crack | **C** | a pale patch in the dark stone is found at once |
| The ally | **C**, the log driver | the outline that looks least like the dead |
| Your arms | **C**, the rigger | bare wrists, so every turn of the hand shows |
| The lantern, while your right hand works | on the right wrist | it stays in the picture, and the hammer stays ready |

**Say which skies belong in the game.** You asked for rain, fog, thunder, moon, sun and a rainbow on 2026-12-24. Thirteen skies are made (`sky_<name>.jpg`, and `packages/8_sky.md`). Dusk, night, the pale sky and sunrise fit the one night already. The others change how one plays, and each is yes, another night, or no.

All of them are finished and stand in the night; bell, flask, ally, arms and lantern have their movements. What was still missing is built too: the town's nest, a section that breaks, what your hands do when you fall, how the dead leave, a carved name and the ink on your arm, the effects, and thirteen skies as game files. **You need not do anything.** If one of them is wrong for you, say which letter you want instead, or use prompt 2. `DECISIONS.md` has all pictures side by side.

## Prompt 1: finish what I pick

> I pick bell <letter> after all. Read blender/BRIEF.md and blender/BLENDER5.md completely. Write it into blender/DECISIONS.md and blender/assets.json. Then make the final model under its plain name, `bell`, from the script that drew the idea, and mend what the check still names, until it says PASS. Show me six sides of it and how it looks at night. Change nothing in game/.

## Prompt 2: none of them is right

> Read blender/BRIEF.md completely, above all section 13, and blender/DECISIONS.md. None of the three oil flasks is right for me: <what is missing>. Download many pictures of <what kind of thing> and show me the best on one sheet. Find an open-source model to start from. Show me the real one from six sides. Build a fourth idea on it, show both side by side, then ours at night on the bridge. Name three faults yourself and mend them before you show it to me.

The same prompt works for things nobody has thought of yet.

## Prompt 3: the swarm (Claude Code)

> Read blender/BRIEF.md completely. You are the orchestrator of section 9. I want these things new or better: <things>. Use subagents, at most four at once, one asset each, each with its own background Blender: they work on real things, as section 13 says, and give me three ideas where nothing is picked yet. Give each finished model to a fresh agent that only looks at the pictures and names faults, and have them mended. Never pick a look for me. Change nothing in game/.

## Prompt 4: a new moment in the living scene

> Read blender/BRIEF.md, above all section 12, and the first lines of blender/make/film.py. Add a shot to make/film.py: <what happens, for example "a hatchling runs between my feet while a Grappler is on the rail">. Announce each of the dead by its sign, as the game does. Look at eight moments of it as plain shapes (`plain:`), then in full (`at:`), name three faults, mend them, then draw the shot and give me the video.

## Prompt 5: mending

> Read blender/BRIEF.md. In blender/pictures/<name>.png I do not like: <what>. Mend it in blender/make/<name>.py, run it, look at the new pictures, and show me before and after.
