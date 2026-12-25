# BRIEF: the models of The Mourning Watch (base game)

For the Claude that builds them in Blender. Read all of this once. Then `kit.order("<asset>")` prints everything that is written about your asset: its contract and its part of `packages/`. Facts come from the game's code and documents (2026-12-22). What is only an idea says "proposal". `<folder>` below is the full path of this `blender` folder.

No tool that reads files? Load the kit (section 5) and read through it: `kit.read("BRIEF.md", 1)`, then 2, and so on. `kit.show("side_beam_a")` puts a picture on the open Blender's screen, so that a screenshot shows it to you.

## 1. The game

First person, one night, one bridge. The player is the warden, an unarmed engineer who holds the last 30 m of a long bridge over a bottomless abyss. The dead want the town behind the warden, not the warden. Grapplers climb over the rails from below, Divers drop from above, hatchlings break out of the two piers. Nothing is killed: the warden thins the deck, springs a trapdoor or a swing-beam, and they fall. There is no HUD. Hands, forearm, lantern, bridge and the town's windows tell everything, in near-darkness.

## 2. The look

Decided:
- "Stylized, leaning to woodcut." A later full-screen treatment of ink and hatching makes all models read as one engraving. Its technique is not chosen. So a model's shape carries NO hatching and no drawn lines: clean shapes, the shared materials. **The finish is picked (Sonlm, 2026-12-23): C, real surfaces with ink lines on top.** The surface (grain, rust, worn edges, cloth) is written into the model's textures; the ink is drawn over it, in the pack's pictures by the painter, later in the game by its own treatment. `tools/surface.py` holds the painted recipes, `tools/photo.py` puts photographs of real wood, stone, plaster and rust in their place, `tools/dress.py` writes them into textures inside a .glb. Four models (plank_a, lantern_a, hammer_b, grappler_a) were looked at that way on 2026-12-23, in Godot with the values of the game's lantern (`tools/godot_look/`) and in an open Blender window: the surfaces hold. Not measured: the speed on a GTX 1050.
- "Near-black world; warm living things; colorless dead; a true black abyss." Realism and low-poly gloom were both turned down.
- Near-black piers, or the gaps between the planks stop reading as black.

Proposals:
- From light to dark, as in the gray box: ropes, planks, beams and posts, piers, abyss.
- Old mountain carpentry: hewn timber, pegs, lashings, dry stone, iron only at pins, hooks, nails and the lantern. No document names a period, a country or a building style.

The test it must pass: three people who see one screenshot lit by one lantern can point to the deck's edge, to a Grappler 4 m away and to a rig; and no model looks as if it came from another game.

## 3. Rules that always hold

1. **A look nobody has picked goes to Sonlm as pictures** (section 8). Silence is not permission to choose. `DECISIONS.md` says what is open. Where no pick is asked, build in the proposed style and list what you invented.
2. **Models stay in this folder.** The project's rule is "gray boxes until gate 2 passes"; nothing goes into `game/` before that.
3. **Sizes.** `sizes` in the contract says whether they are the game's (exact) or a proposal of this pack. Keep to both, so that things fit. If one is wrong or hinders a good form, say so; only the orchestrator changes it.
4. **Licences:** the repository is public, so only CC0 or CC BY 4.0 files, each with a line in `CREDITS.md`. No Mixamo, no store files. `SOURCES.md` lists checked finds. Pictures of real things may be downloaded in any number to look at (`tools/refs.py`): they stay in `work/`, outside the repository.
5. Nothing on the dead glows. Nothing flickers faster than 3 times a second. No text and no names on anything: the six names are not written yet.
6. Only the materials in `assets.json`, by `kit.material(name)`: the game will recolour by these names.
7. Never two agents in one open Blender (section 9).

## 4. Places and light

Metres. Blender x = the warden's right, y = toward the far pier (ahead), z = up; deck top is z 0. Section 6 is y 0 to 5 (at the town), section 1 is y 25 to 30 (at the far pier). The landing is y -4 to 0. Figures face -y, toward the town, feet on z 0. The warden's eye is 1.6 m up; the view is 75 degrees high. `reference/game_*.png` show the gray-box game as it is today.

**The light decides which forms are seen.** The carried lantern lights 4 m from a point 1.15 m up, right under the eye. It throws no shadow. So:
- Two planes that turn less than about 20 degrees from each other look the same. Few, deep, steep cuts; no gentle waves.
- The direction of a cut counts more than its depth. Calculated for a cut in the deck 2 m ahead, against the flat wood beside it (131 of 255):

  | The cut's slope turns | 10 degrees | 20 | 30 | 45 |
  |---|---|---|---|---|
  | toward the lantern | +12 | +23 | +32 | +40 |
  | away from it | -12 | -25 | black | black |
  | to the left or right | -1 | -2 | -5 | -9 |

  So cuts that run across the line of sight are seen, and cuts that run along it are not. The eye may stand on either side: give each important cut one slope each way.
- A hole does not go dark: it is lit to the bottom. Depth shows by a dark material, an undercut or the outline.
- In a row of things seen at a low angle, one does not see the gap but the side of the next one. That is why the planks' long sides are dark: with pale sides the far deck was one gray sheet, with dark ones every gap can be counted.
- The print draws a fold only where the surface turns by more than 37 degrees. So a stone, a board or a knot that shall stand out without a black line round it needs slopes under 24 degrees, and where two of them meet under 42 together (`make/houses.py` raises 57 stones of a wall like that).
- The gate's lamp lights section 6 and the landing; a lantern on a pole lights 5 m around it.

## 5. The loop for each asset

```python
import sys; sys.path.insert(0, r"<folder>/tools"); import kit, shape
kit.order("side_beam")       # all that is written about it
kit.start("side_beam_a")     # empties the scene (saves what was open first), shows the guide box and the gray-box bridge
# ... build into the collection "side_beam_a" ...
kit.finish("side_beam_a")    # saves, exports, checks, draws
```

The master copy of a model is its script. `make/<asset>.py` builds all letters of its asset, each by name, in a Blender of its own:

```
blender --background --factory-startup --python-exit-code 1 --python <folder>/make/side_beam.py -- side_beam_a
```

`--python-exit-code 1` stands before `--python`: without it a script that crashed still reports success. The names after `--` are the letters to build. An open Blender is for looking and deciding. On Windows use the full path, usually `"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"`.

**Before you write a line of Blender code, read `BLENDER5.md`.** Nine of ten first failures are calls from older versions.

**Begin with real things: section 13.** Sonlm asked for it on 2026-12-23, and side by side the difference is large: the first drafts were invented, clean and the same on every side.

1. Read the order. Say in two sentences what the thing does in the game and how it is held together. List its parts with sizes, and for each part what it touches.
2. Rough blocks first. Judge the outline before any detail.
3. Main forms, then joints, then a few marks of use where the warden stands close.
4. `kit.finish`. A FAIL must be mended; a WARN needs your eye. **PASS only means legal:** bare blocks pass too.
5. **Open every picture it wrote.** Name three faults before you call it good. Mend, repeat. Three rounds are normal. Then see it among its neighbours: `make/look_span.py` draws the whole bridge from everything in `out/`, `make/look_close.py` the joints from near.
6. After three rounds stop and let somebody else look (section 9). More rounds of your own rarely help.

One call may last 300 s through the official Blender connector, 180 s through the community one, 2 minutes in Claude Code's shell unless you ask for more (10 at most). A plank takes about 13 s in all, a rig with many clips several minutes: then call `kit.export`, `kit.check` and `kit.pictures` one by one, and draw single clips: `kit.pictures("arms", ["hammer_strike"])`.

| Tool | For |
|---|---|
| `shape.py` | the forms all models share, so that they look cut by one hand: hewn timber and stone, straps, turned things, tubes, laid ropes, and cuts (`Face.scoop`, `split`, `cone`). Its first lines are the guide |
| `kit.cut`, then `shape.tidy` | a boolean that stops when it went wrong; melts the scraps cutting leaves |
| `kit.lump`, `kit.fuse` | clay barrels melted into one closed skin, for bodies and hands |
| `kit.join`, `kit.crisp`, `kit.unwrap` | one object; hard edges where ink lines belong; UVs in metres along the grain |
| `figure.py` | skeletons, weights and moves from poses |
| `moves.py` with `make/dead_body.py` | the bodies and clips of the dead: hems that swing, hands and feet that stay where they hold. `make/grappler.py` is the worked example, `try_clip.py` draws one clip quickly |
| `dress.py`, `sheet.py`, `ink.py` | the finish Sonlm picked, on the models and in a living scene: section 12 |
| `refs.py`, `six.py`, `base.py`, `photo.py` | pictures of real things, six-sided sheets, downloaded models to build on, photographs of real surfaces: section 13 |

Worked examples: `examples/make_figure.py`, `make_arms.py`; in `make/`: `side_beam.py` and `plank.py` (timber and joints), `rail_rope.py` (ropes), `far_pier.py` with `masonry.py` (stone), `tally_board.py` (a thing of many parts), `look_lantern.py` (a look round). The figure and the arms show the way of working, not the look. A bone that holds something points straight up at rest with roll 0 (tested in Godot).

## 6. What good means here

- It reads as a black outline first, then by lantern light, then as a woodcut print. The sheet shows all three.
- Forms as if cut with a gouge: few, large, uneven planes. No long edge perfectly straight, no two broken ends alike. Only ends that must fit any neighbour are the same (side beams).
- Every joint shows what holds it: peg, notch, lashing, nail. The check finds parts that touch nothing; whether it would hold is yours to judge.
- Big, middle and small shapes, in that order. Detail within 2 m of the warden.
- Every mark has a cause: a split runs out of a nail, a swelling has a branch in it, wear is where hands and ropes go.
- Typical faults: bare primitives, everything the same size, mirrored damage, noise instead of form, detail on hidden sides, things laid on instead of let in.

**Build for ink.** The later ink treatment draws a line where the surface turns sharply or steps back. Measured in Godot with a plain filter, not with the game's own (that is not chosen yet):

| Shape | What happens |
|---|---|
| Hard edge between flat planes | one clean line at any distance: the normal case |
| Broken corner, one flat cut | two lines, near each other; wants 1 cm or more within 2 m |
| Smooth rounded edge | the line vanishes as the warden comes near; keep it under 1 cm, or use none |
| Round things (rope, handle, belly) | smooth, with a sharp edge only where the form turns by more than 30 to 40 degrees (`kit.crisp`) |
| 8 to 16 flat facets round a pole | every facet gets a line: only where hewn wood is meant |
| Two parts whose faces are flush | no line between them. Set one back by 2 cm, or leave a gap |
| Gap or groove | needs 7 mm at 2 m from the eye, 18 mm at 5 m, 36 mm at 10 m |
| Rope or rod | needs 4 mm at 2 m, 9 mm at 5 m, 18 mm at 10 m |

Two faces in one plane flicker: let parts sink into each other by 5 mm or more.

## 7. The assets

Sizes, budgets, parts and clips are in `assets.json`. The budgets for triangles and bones are proposals, but the check holds you to them: ask if a form needs more. What each thing does, how it is seen, and the traps, is in `packages/`.

State of 2026-12-24. `python <folder>/tools/kit.py list` prints the state of today.

| Sheet | Made | Ideas are drawn, Sonlm picks | Nothing drawn yet |
|---|---|---|---|
| `1_span` | plank, side_beam, rail_rope, rail_post, gap_rope, far_pier, town_pier, landing; nest_crack (picked: C) and nest_slab, with their movements; ribs, beam_stub, section_break | | |
| `2_landing` | tally_board, chalk_stroke, practice_pin; bell (picked: A), oil_flask (B), ally (C), with their movements; gate and town, letter D | gate, town: keep or change | |
| `3_tools` | lantern with its door, hammer, lantern_pole; wedge (picked: C) | | |
| `4_rigs` | trapdoor and swing_beam, both picked (C), with their movements; hook, hook_line, name_timber (blank, and with any name), dust | | |
| `5_warden` | arms (picked: C, the rigger) with all 34 movements; the lantern hangs from the right wrist; arm_ink | | |
| `6_dead` | grappler, diver, hatchling, letter D, with all their clips, also how they leave (those of idea A are still there); six variants that borrow the clips: grappler_e, grappler_f, diver_e, hatchling_e, hatchling_f, hatchling_g | keep or change | |
| `7_around` | cliff_town, cliff_far, far_crest, old_bridge, ridge, town_yard | | |
| `8_sky` | thirteen skies: moon, sun, clouds, rain, storm, fog, smog, snow, rainbow | which of them the game has: Sonlm picks | |
| `9_effects` | swirl, falling dust, burst, smoke, fog banks, signs for players who cannot hear | | |

The made ones set the house style, and Sonlm has not judged it yet: `pictures/look_span.png` and `pictures/night_style.jpg` show them together. New models must look as if the same hands had built them. Look at that picture and at a made neighbour's script before you start.

What holds everywhere: nothing kills the dead, there is no burial and no death on the deck. The hands and the lantern are the interface; nothing may cover the caption's band, the blue frame in the pictures.

## 8. The look round, for everything marked "ask" in assets.json

1. Three quick drafts, `<asset>_a`, `_b`, `_c`, in one script `make/look_<asset>.py`: really different ideas, not three sizes of one. Outline and main forms only. The check knows a draft by its letter: moving parts, bones and clips may still be missing (LATER lines).
2. Show each idea in the moments that matter: in the hand, in use, spent, from afar. `kit.column(name, [kit.view(...), ...])` draws one idea's column of pictures, each idea in its own Blender; `kit.board([...], "look_<asset>.png")` puts them side by side with letters. `make/look_lantern.py` is the pattern for a thing, `make/look_trapdoor.py` for a mechanism: it draws states on the whole bridge (`look_span.Bridge`) and makes no files in `out/`. `make/look_dead.py` puts several figures on the bridge at once. `kit.compare` is the short way: the nine views of each.
3. Draw every idea once more where it will stand, at night and in finish C: `make/look_night.py`. Dress the drafts (`tools/dress.py`), add the group to `GROUPS` there (what is put where, from where it is seen), look at `plain:<group>` first, then draw it, then `board`. Sonlm said of the plain boards alone: "All of them still looks barebone". A plain board shows the form, the night shows what is left of it.
4. Show Sonlm both with one plain sentence for each letter and say which you would take and why. Wait for the answer.
5. Write the pick and the date into `DECISIONS.md` and as `"picked"` into the asset's entry. If the picked idea needs another box or another part, change the entry first. Then build the final model under the plain name (`hook`).

## 9. Several agents at once

- One orchestrator, one worker for each asset. Each worker runs its own background Blender, with the full command of section 5. Three or four at once are enough for a laptop.
- A worker writes only its own `make/`, `work/`, `out/` and `pictures/` files. Only the orchestrator writes `DECISIONS.md`, `CREDITS.md` and `assets.json`.
- A worker's order holds: the asset's name, "read BRIEF.md, BLENDER5.md and `kit.order`", the picks that concern it, and what to report: the check's answer, the pictures' paths, what it invented, what is still weak.
- A second agent that did not build the model looks at its pictures and names faults. The builder mends. Two rounds at most, then it goes to Sonlm.
- Order from here: the picked lantern and hammer; then a look round and the model for the arms; then the dead; rigs, gate and town beside them.
- `python <folder>/tools/kit.py list` (needs numpy) shows what is made and what waits for a pick.

## 10. The fields of assets.json

| Field | Meaning |
|---|---|
| `sizes` | the game's, or a proposal |
| `box`, `fit`, `tolerance` | low and high corner; exact, or inside it (then at least 85 % of its height); how far off it may be |
| `top`, `seen`, `smooth` | the top is flat to this many metres; the side a long thing is seen from; round shading is meant (ropes) |
| `origin`, `space` | in words; "camera": the origin is the warden's eye |
| `variants`, `ask`, `picked` | letters that must all exist; what Sonlm picks first; the pick |
| `stand_in` | the idea a finished model was built on before Sonlm picked, so that the scene could live. If the pick is another one, the model is built again; clips, bones and tools stay |
| `parts`, `foot`, `off` | moving objects with their pivots (null: free); those whose origin is the middle of their foot; those hidden at first |
| `groups` | how many pieces may stand apart (1 if it is not there, 0 for any number) |
| `animations` | `seconds`; `speed` over the ground; `ground` when something must stand on it; `look`, the view's pitch; `clear_of_caption`; `with`, where the other things are: on the last frame the hand or tool covers them in the picture (only ropes are really in reach) |
| `bones`, `holds` | the budget; which bone carries which asset |
| `game` | where the test picture stands, what it hides, which pose. The places of things the game does not have yet are proposals |

## 11. Done means

The check says PASS; every picture was opened and judged; a fresh pair of eyes saw it; the look was picked by Sonlm where `ask` stands; `make/<asset>.py` rebuilds it; sources are in `CREDITS.md`.

## 12. The finish and the living scene

Sonlm picked finish C on 2026-12-23 (real surfaces with ink lines on them) and said of everything made so far: "what about the environment and animation in blender. All of them still looks barebone". So a model is not judged alone on gray any more, but at night, among everything else, with its surface on and moving.

**Steps 1 to 3 in one:** `uv run --no-project --with numpy --with pillow python tools/fresh.py` says what the scene lacks or has from an older model; `... tools/fresh.py do` makes it. In a fresh clone that is everything, downloads too, an hour or more; after a change of one model it is that model.

| Step | Command | What comes out |
|---|---|---|
| 1 | `blender ... --python tools/dress.py -- grappler plank_a` | `work/scanned/grappler.glb` with its own textures, and its ink lines beside it. `hammer_b:2` would be the same model with other grain; what is covered with photographs of its own, like the planks, stays the same. 20 s to 3 min each, up to 5 GB of memory: two at once at most. **Dress a model again whenever it was built again**, or the scene shows the old one |
| 2 | `uv run --no-project --with numpy python tools/sheet.py stone_dark ...` | sheets that repeat, for what is too big for textures of its own: cliffs, houses, piers. Once |
| 3 | `uv run --no-project --with numpy --with pillow python tools/half.py` | copies half as fine, for scenes in which everything stands at once: in full the textures fill 9 GB |
| 4 | `blender ... --python make/night.py -- still:home still:edge:dawn` | one picture of the whole scene in `work/night/`. The views and moods are listed in its first lines |
| 5 | `blender ... --python make/film.py -- plain:climb:1.0,4.2,9.0` | moments of a shot as plain coloured shapes, all in half a minute. **Begin here with every new movement**: four small ones once ran on the spot for a whole shot, and only this showed it |
| 6 | the same with `at:climb:2.4,4.2` | the moments in full, with finish, light and mist. `frames:climb:1:379` draws the whole shot |
| 7 | `uv run --no-project --with numpy --with imageio-ffmpeg python tools/cut_film.py bridge town climb bait nest home` | the shots joined to `work/film/bridge.mp4`, 1280 wide, with the game's own sounds, each from its place. Was only a sound moved: `sound:climb` first, no new pictures |
| 8 | `uv run --no-project --with numpy --with pillow --with openexr python tools/small.py`, then `... tools/cut_film.py scene: climb` as in step 7, then `give:climb` | `scene/climb.blend` with small textures and its sound beside it, to be opened by hand: it opens lit (Material Preview with the scene's own lights), press Space. A model that stands far away in it can be coarser still: `small.py gate:1024` |

- The outermost row of pixels is not quite right where the outlines are laid on: `tools/cut_film.py` cuts two rows away. Do the same with a single picture.
- `tools/ink.py` is finish C, live: the first lines say how to use it. It reckons the game's own light (Godot's formula), the mist and the lines in shader nodes, so no lamp of Blender's is needed and none would do anything.
- `make/night.py` puts everything together and knows what moves by itself: clouds, mist, smoke, the gate's lamp a little. `make/film.py` adds the warden's way, the dead, and planks that give under a step.
- `make/film_new.py` is a second film in seven short shots (oil, bell, chalk, the town's nest, the section that breaks, a name called, first light), with the same words as `make/film.py`; `tools/cut_film.py new fill bell chalk slab broken away sinks` joins them. The film of the skies is `make/weather.py` with `tools/cut_sky.py` (`packages/8_sky.md`).
- A clip with hands in it needs its small sounds: a hand on wood, the lantern's iron. Without them five seconds of climbing were silent.
- **The game's signs stay signs.** A rope that shakes, fog that swirls overhead, dust that falls from a pier and a flame that leans mean that somebody comes (`packages/7_around.md`). In a scene they are used for that and for nothing else.
- Judge the drawing at its final size: with one sample a pixel thin lines and far planks turn into dots, and in a film the dots crawl. Draw 1.5 or 2 times as wide and shrink the picture (`WIDE=2340` before `make/look_night.py`; `still:` of `make/night.py` does it by itself).
- Lines on folds stand only where a lamp shines (`lit` in `tools/ink.py`). When the night's own glow was enough for them, a stone wall 15 m away got a ragged black net.
- A surface seen flat gets thinner strokes (`slant` in `_ink()`): on the deck ahead the grain was as black and as wide as the gaps between the planks, and one could not count them any more. Nothing on the deck may look as dark as a gap.
- What no pick decides yet is drawn by a stand-in, and `DECISIONS.md` lists them: the lantern poles of `make/real_branches.py`, the hand of `make/real_hand.py` (both in `work/`, not in `out/`), and all models with the letter d. `REAL` in `make/night.py` says what stands in for what.
- `Figure.hold(clip, second)` lets one of the dead stand still in a moment of a clip: for single pictures.
- `Figure.play()` gives back the second at which its **last** clip ends. If the figure walks off after its first clip, call it twice.
- A soft card (smoke, mist, dust) shows its own colour. If it hangs far away, let it be seen through the air before it (`smoke()` in `tools/ink.py` does), or it is a cold hole in a warm glow. Give each card its origin in its own middle: Blender draws soft things in the order of their origins.
- Never subtract light: where a sum falls below zero in green and blue but not in red, warm light turns blood red on black. Multiply by how much is let through instead.
- One drawing of the whole scene takes about 7 GB of memory without a graphics card: one at a time. `plain:` takes under 1 GB and may run beside it.
- An event must be seen when it happens. The first window went dark exactly while the gate's arch hid it: a ray from the eye to the thing says so before anything is drawn.
- A picture of 1920 x 1080 takes about 5 s without a graphics card, and the first one a minute more. Look at moments (`at:`) before you draw a whole shot.
- On a machine without a display Blender may crash while it quits, after all pictures are written: trust the files, not the exit code.

## 13. Real things first

Sonlm on 2026-12-23: "Can't you download your own pictures (just download a lot). Also make a six faced or four face when viewer looking from right left, forward backward. Up down to get a better. What about open source like PolyHaven to get a base design down first." So nothing is invented any more that somebody has already seen, photographed or scanned.

| Step | Command | What for |
|---|---|---|
| 1 | `uv run --no-project --with pillow python tools/refs.py get hook "grappling hook" "grapnel iron" ...`, then `sheet hook` | fifty to a hundred pictures of the real thing, on numbered sheets. Open the ten best in full. Write down what they have that you would not have invented: how it is joined, where it is thick, what wears |
| 2 | `python3 tools/base.py get wooden_axe_03:2k` | a real or scanned model to build on: Poly Haven by its name, the Cleveland Museum's four stone mourners, a hand with bones. All CC0. `SOURCES.md` lists more |
| 3 | `blender ... --python tools/six.py -- <out folder> wooden_axe_03.gltf` | the real thing from six sides at one scale: front, right, back, left, top, bottom |
| 4 | `make/<asset>.py` with `base.bring()` | build. `make/lantern.py` and `make/hammer.py` are the patterns: keep the real thing's boards, dents and crooked lines; change only what the game needs; take pieces out with `split`, `split_seen`, `drop`; bend with `form` |
| 5 | `six.py` on yours, then `refs.py pair <out.jpg> "Real=..." "Ours=..."` (with `photos:hook/033,037,...` instead of a sheet, where no model of the real thing exists) | both sheets side by side. Compare outline, thickness, joints, wear, and what is not the same on two sides. Name three faults |
| 6 | `blender ... --python tools/dress.py -- <name>` | the finish, with real photographs under the ink |
| 7 | `blender ... --python make/look_night.py -- <group>:d` | the thing where it will stand, at night |

- **`work/scanned/`** is where models get their surface and the scenes find them; `tools/fresh.py` makes all of it after a fresh clone. Another folder can be named with `DRESSED=<folder>` before a command, to try something beside it.
- `tools/photo.py` says which photograph lies on which shared material (`TABLE`). The material keeps its own brightness, so all the numbers in `packages/` still hold. The ink lines follow what is in the photograph: grain, cracks, joints. On cloth over a body (`woven()`: the dead) they stand only where a fold turns into its shade: lines all over it looked like bandages at night and hid the folds. The hollow of a hood is black and has none.
- A downloaded model brings its own photographs. They come in as a material called `scan_<its material>`; `assets.json` gives each one a colour of its own, because the painter tells materials apart by it. `base.use("<name>__<word>", metres)` lays the same photograph on something you built, so that it matches.
- No text in this world: stamps and labels in a photograph are painted out (`photo.PATCHES`).
- **A statue that has to move:** `make/drapery.py` takes away what it holds in its hands (`unroll`, `mend`: folds of another statue over the hole) and gives cloth an edge (`hem`); `make/robed.py` puts the pieces on bones and keeps the folds in a map; the clips of the first figures fit the new body through `figure.like()`. `make/grappler_d.py` is the worked example. Under a coat paint the thighs black (`dim=`): pale skin that comes through the cloth for three frames is all one sees.
- **A living person** (`make/dressed.py`, `make/ally_wear.py`): MakeHuman's body in clothes that somebody really cut, and for every piece a photograph of its own cloth, its own dye, its seams, hems and wear. The first three allies had one cloth for all of it, as the dead have: at night they looked like brown clay.
- **Between two frames:** `blender ... --python tools/between.py -- out/<name>.glb` finds a limb that swings once round between two frames that both look right. A short thigh with a long shin, folded tight, did that: `Poser.solve()` now keeps one side for the whole limb. What is left are real ways that are too long for one frame.
- **How open a spot lies is asked of the fine model alone** (`clay._open_material`). Blender's own bake of it "from selected to active" also hits the thin model that lies in the same place: half of every figure came out black, with hard edges, like a cow's hide.
- **A photographed wall as real stones:** `tools/find_stones.py` finds each stone and its height, `make/scanwall.py` cuts the wall. As one height field on 9,000 triangles it turned to mush.
- **A skyline is an outline too.** The two rocks beside the gate had tops made of a few planes: straight lines five metres long against the fog. `crest()` in `make/cliffs_real.py` lifts and lowers them by the same real wall, read larger; `broken()` in `make/ridge.py` does it for the far mountains, which looked cut out of paper. Read the wall as softly as your points lie apart, or single points stand up as needles.
- The big models (piers, cliffs, town) get their sheets of stone only while they are drawn. For six sides, a viewer or another program: `tools/surfaced.py`.
- A scan has 85,000 triangles, a figure of ours 7,000. `base.bring(..., triangles=...)` thins it out; the photograph of its normals keeps the small folds.
- Every downloaded thing that ends in a model gets its line in `CREDITS.md`, also when its licence does not ask for it.
- **What the game has measured stays measured.** A plank is 5 x 0.5 m whatever the real board was, a window stands where the score needs it. The real thing gives all the rest: its pieces, its joints, its wear. Three ways to do that: stretch real pieces and paint them a sheet of their own (`make/plank.py`), lay a wall from single real stones (`make/gate_real.py`, `make/scanwall.py`), or build after drawings with measures and old photographs (`make/houses.py`, `make/real_traps.py`), and write down what you would never have guessed.
