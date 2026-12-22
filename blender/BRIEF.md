# BRIEF: the models of The Mourning Watch (base game)

For the Claude that builds them in Blender. Read all of this once, then your asset's entry in `assets.json`, then the example nearest to it. Facts come from the game's code and documents (2026-12-22). What is only an idea says "proposal".

No tool that reads files? Read through Blender's Python, in parts: `print(open(r"<folder>\BRIEF.md", encoding="utf-8").read()[0:9000])`, then `[9000:18000]`, and so on.

## 1. The game

First person, one night, one bridge. The player is the warden, an unarmed engineer who holds the last 30 m of a long bridge over a bottomless abyss. The dead want the town behind the warden, not the warden. Grapplers climb over the rails from below, Divers drop from above, hatchlings break out of the two piers. Nothing is killed: the warden thins the deck, springs a trapdoor or a swing-beam, and they fall. There is no HUD. Hands, forearm, lantern, bridge and the town's windows tell everything, in near-darkness.

## 2. The look

Decided:
- "Stylized, leaning to woodcut." A later full-screen treatment of ink and hatching makes all models read as one engraving. Its technique is not chosen. So, as a proposal, models carry NO hatching, no drawn lines and no textures: clean shapes, plain shared materials.
- "Near-black world; warm living things; colorless dead; a true black abyss." Realism and low-poly gloom were both turned down.
- Order from light to dark: ropes, planks, beams and posts, piers (near-black, or the gaps stop reading as black), abyss.
- No document names a period, a country or a building style. Proposal: old mountain carpentry (hewn timber, pegs, lashings, dry stone, iron only at pins, hooks, nails and the lantern).

The test it must pass: three people who see one screenshot lit by one lantern can point to the deck's edge, to a Grappler 4 m away and to a rig; and no model looks as if it came from another game.

## 3. Rules that always hold

1. **A look nobody has picked goes to Sonlm as pictures** (section 8). Silence is not permission to choose. `DECISIONS.md` says what is open.
2. **Models stay in this folder.** The project's rule is "gray boxes until gate 2 passes"; nothing goes into `game/` before that.
3. **Sizes are the game's.** The box, the origin and the pivots in `assets.json` are exact. If one seems wrong, say so; do not change it alone.
4. **Licences:** the repository is public, so only CC0 or CC BY 4.0 files, each with a line in `CREDITS.md`. No Mixamo, no store files. `SOURCES.md` lists checked finds.
5. Nothing on the dead glows. Nothing flickers faster than 3 times a second. No text and no names on anything: the six names are not written yet.
6. Only the materials in `assets.json`, by `kit.material(name)`. The game recolours by these names.
7. Never two agents in one open Blender (section 9).

## 4. Axes and places

Metres. Blender x = the warden's right, y = toward the far pier (ahead), z = up; deck top is z 0. Section 6 is y 0 to 5 (at the town), section 1 is y 25 to 30 (at the far pier). The landing is y -4 to 0. Figures face -y, toward the town, feet on z 0. The warden's eye is 1.6 m up; the view is 75 degrees high. The carried lantern lights 4 m, a hung one 5 m; the gate's lamp lights section 6 and the landing. `reference/game_*.png` show the gray-box game as it is today.

## 5. The loop for each asset

```python
import sys; sys.path.insert(0, r"<folder>\blender\tools"); import kit
kit.start("side_beam_a")     # empties the scene (saves what was open first), shows the guide box and the gray-box bridge
# ... build into the collection "side_beam_a" ...
kit.finish("side_beam_a")    # saves, exports, checks, draws
```

1. Read the entry. Collect two or three references. Say in two sentences what the thing does in the game and how it is held together.
2. Rough blocks first. Judge the outline before any detail.
3. Main forms, then joints, then a few marks of use where the warden stands close.
4. `kit.finish`. A FAIL must be mended; a WARN needs your eye.
5. **Open every picture it wrote.** Name three faults before you call it good. Mend, repeat. Three rounds are normal.
6. Keep the building script as `make/<name>.py`, so it can be mended later.

If your connection gives up while pictures are drawn (a plank takes about 13 s), call `kit.export`, `kit.check` and `kit.pictures` one by one.

Helpers: `kit.cut` (a boolean that stops when it went wrong), `kit.lump` and `kit.fuse` (clay barrels melted into one closed skin), `kit.join`, `kit.crisp` (hard edges where ink lines belong), `kit.unwrap` (UVs in metres along the grain), `kit.compare` (variants side by side). Examples: `examples/make_plank.py`, `make_figure.py`, `make_arms.py`. The figure and the arms show the way of working, not the look.

## 6. What good means here

- It reads as a black outline first, then by lantern light, then as a woodcut print. The sheet shows all three.
- Forms as if cut with a gouge: few, large, uneven planes. Bevels of 1 to 2 cm on timber. No long edge perfectly straight, no two ends alike.
- Every joint shows what holds it: peg, notch, lashing, nail. Nothing floats or only touches.
- Big, middle and small shapes, in that order. Detail within 2 m of the warden; nothing under about 5 mm.
- Typical faults: bare primitives, everything the same size, mirrored damage, noise instead of form, detail on hidden sides, faces lying on each other.

## 7. The assets

Sizes, budgets, parts and clips are in `assets.json`. Triangle and bone budgets are proposals. Here is what each must do.

**Span** (no look pick needed; start here)
- `plank` a, b, c: made, as the first example. Eight to a section; they leave in the order 3, 7, 5, 1, 8, 2, 6, 4, counted from the far pier. Their count is read by eye, so the 12.5 cm slots must stay black and the outline close to 5.0 x 0.5 m.
- `side_beam` a, b: carries the plank ends, and is the ledge that people and the dead edge along when planks are gone. Seen from right above. Ends flush, so that six in a row read as one.
- `rail_rope`: one piece for each section and side, taken away alone when stripped, so nothing of it stays on the post. Grapplers hook it. It shakes and sways as a warning, and Sonlm found that hard to see: make it thick and pale, three modelled strands.
- `rail_post` a, b: two stand side by side at every joint and stay when the rope is gone, so show the notch or peg that held it.
- `gap_rope`: hangs across a fallen section. The warden hangs under it, eye 0.8 m below the deck.
- `far_pier`: the wall seen from 0.3 m away. Near-black. A nest sobs inside it; the crack's look is open, so leave the stone whole for now.
- `town_pier`, `landing`: the same stone; the landing's paving is lighter and is the safe place.

**Landing**
- `gate`: keep the opening of 5.0 x 3.2 m clear, because the town is seen through it. The lamp is a part and is never shut.
- `tally_board`, `chalk_stroke` a, b, c: the size is Sonlm's pick. Strokes in fives, the fifth across four.
- `ally`: a silhouette about 1.74 m tall, read by outline in the gate's light. No lit lantern: it was tried and reads as the warden's own flame.
- `bell`: the warden's own, pulled by its rope with the right hand. The town's big bell is never seen; do not model it.
- `oil_flask`: full or empty must be told from 2 m, so the oil is a part.
- `practice_pin`: a copy of the trapdoor's pin on a stump, for the lesson.
- `town`: dark houses with 12 lit windows, the player's score. Each window is a part, because one goes dark for every crossing. Countable at a glance through the gate, from the whole bridge.

**Tools**
- `lantern`: one model for the hand and for the poles. Parts: shutter, glass, oil (its level is read up close), flame, seams (they glow when it is shut). The flame leans up to 35 degrees about its foot, dips and shrinks. Sonlm says normal people do not notice the lean: make the flame tall and its window wide.
- `hammer`: one tool that must believably strike a pin, cut a rope, lever up a plank and drive a wedge.
- `wedge`: hammered into the cracked stone in 3 s.
- `lantern_pole`: stands on a side beam and holds the lantern over the section's middle, no higher than about 3.6 m. Falling planks and the swing-beam must miss it.

**Rigs**
- `trap_pin`: the pin that drops a section's planks within 0.3 s. Struck from the next section toward the town, so it sits at the town-side edge, at deck level. It must work with 8 down to 4 planks.
- `swing_beam`: a hung timber that sweeps the whole section in 1.5 s when its holding rope is cut. A timber hung only from the 1 m high rope rail cannot reach the whole deck: that has to be solved in the look round.
- `hook`, `hook_line`: what a Grappler climbs by; struck by the warden from under 2 m.
- `name_timber`: lies under plank place 1 only, so it shows at 4 planks or fewer. Leave it blank.
- `dust` a, b, c: chips that fall from a pier. Small dust was hard to see; these are large on purpose.

**The warden's arms** (`arms`, space of the view: the eye is the origin)
- Left hand hammer (the documents only imply it), right hand rope and lantern. Bare forearms: tallies are inked on the skin.
- Ready poses show what a click will do: hammer raised to a pin, open hand to a rope, lantern hand to a pole, plank held to a gap, lantern to the flask, tool out at a build spot.
- Holds are read by their progress: a countable rhythm that ends on a heavier last beat. A strike lands at the end of its 0.5 s.
- `let_go`: the hand opens and drops. `cannot_*`: it reaches, stops short and opens empty.
- Forearm and lantern stay out of the caption's band, the blue frame in the pictures.
- Open: the lantern stays in the hand, lit, through every hold, yet that same hand hauls ropes. Proposal: it hangs by its bail over the wrist, flame in view.

**The dead** (colourless; nothing else about their bodies is decided)
- They only fall. There is no burial and no death on the deck. The game moves them, so every clip plays on the spot; the planted foot must not slide. When a name is called they freeze for 20 s, so no pose may look broken when stopped.
- `grappler`, 1.2 m/s: `haul` is 6 s, from hanging below the deck, over the rope at 1.0 m, to standing. `slip` is the jerk when its hook is struck. `cross-loop` goes along a line over a gap, `edge-loop` along a side beam.
- `diver`, 1.0 m/s: drops in 1 s (`dive-loop`), lands hard in 0.5 s, recovers for 2 s, can take off again.
- `hatchling`, 3.0 m/s: "small, fast", four at once. Proposal: no child's body.
- Proposal: three outlines that differ alone: Grappler low and bent like a hook, long arms; Diver tall and narrow, a ragged cloak that opens in the dive; hatchling a low bundle with long hands. Pale head and hands against the black, dark legs against the lit deck.

Lengths the documents give: walk speeds, haul, drop, landing, recovery, strikes and holds. All other lengths are proposals.

`figure.py` makes skeletons, weights and moves from poses; its first lines explain the words. A bone that holds something points straight up at rest with roll 0 (tested in Godot).

## 8. The look round, for everything marked "ask" in assets.json

1. Three quick variants, `<asset>_a`, `_b`, `_c`: really different ideas, not three sizes of one. Outline and main forms only.
2. `kit.finish` each, then `kit.compare(["hook_a", "hook_b", "hook_c"], "hooks.png")`.
3. Show Sonlm that picture with one plain sentence for each letter and say which you would take and why. Wait for the answer.
4. Write the pick and the date into `DECISIONS.md`. Then build the final model under the plain name (`hook`).

## 9. Several agents at once

- One orchestrator, one worker for each asset. Each worker runs its own background Blender: `blender --background --factory-startup --python blender/make/<name>.py`. Three or four at once are enough for a laptop.
- A worker writes only its own `make/`, `work/`, `out/` and `pictures/` files. Only the orchestrator writes `DECISIONS.md`, `CREDITS.md` and `assets.json`.
- A worker's order holds: the asset's name, "read BRIEF.md", the picks that concern it, and what to report: the check's answer, the pictures' paths, what is still weak.
- A second agent that did not build the model looks at its pictures and names faults. The builder mends. Two rounds at most, then it goes to Sonlm.
- Order: span; then look rounds for lantern, hammer and hook; then arms; then the dead; rigs, landing and town beside them.
- `python blender/tools/kit.py list` (needs numpy) shows what is made and what waits for a pick.

## 10. The fields of assets.json

`box` low and high corner; `fit` exact, or inside (and at least 85 % of the height); `origin` in words; `parts` moving objects with their pivots (null: free); `variants` letters that must all exist; `ask` what Sonlm picks first; `animations` with `seconds`, `speed`, `ground`, `with` (boxes to touch), `look` (the view's pitch), `clear_of_caption`; `holds` bone to asset; `game` where the test picture stands and which gray boxes it hides.

## 11. Done means

The check says PASS; every picture was opened and judged; a fresh pair of eyes saw it; the look was picked by Sonlm where `ask` stands; `make/<name>.py` rebuilds it; sources are in `CREDITS.md`.
