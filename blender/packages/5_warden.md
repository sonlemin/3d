# 5. The warden's arms

There is no HUD: "the hands are the interface, so the action picker must explain itself through poses alone." A newcomer must see from the hands alone what a click will do and how far along it is.

- Left mouse button: the hammer hand. Right button and E: the rope and lantern hand. The right hand is the rope and lantern hand; that the hammer is in the left one follows from it and is written nowhere.
- Who the warden is (age, sex, skin, sleeves, gloves) is not written. Only this follows from "ink on skin": the forearm is bare.
- The living are warm: warm skin, warm cloth. Hands and forearm must be readable with every lantern dark, so the game gives them a floor of light. Their form has to work in flat light too: clear planes on the back of the hand, fingers with a gap between them.

## `arms`

One file with both arms, seen from the warden's own eyes. The eye is the origin, x right, y ahead, z up. `make/arms_base.py` makes the skeleton: 40 bones, and 15 more with the movements (`strap.R`, `wire.R`, `load`, and six for each hauled rope). What the hands hold is not in this file: `grip.L` carries the hammer, `grip.R` the lantern by its wire. Only the leather strap and the two ropes that a hand hauls are.

**What the picture shows at a distance from the eye** (metres):

| Ahead | Picture's half height | Half width | Caption band: from z ... to z | Band's half width |
|---|---|---|---|---|
| 0.25 | 0.19 | 0.34 | -0.122 to -0.153 | 0.205 |
| 0.35 | 0.27 | 0.48 | -0.171 to -0.215 | 0.286 |
| 0.45 | 0.35 | 0.61 | -0.220 to -0.276 | 0.368 |
| 0.60 | 0.46 | 0.82 | -0.293 to -0.368 | 0.491 |
| 0.80 | 0.61 | 1.09 | -0.390 to -0.491 | 0.655 |

So a resting hand lives at the left or right of the band, or above it: `(-0.50, 0.44, -0.17)` works (`examples/make_arms.py`).

**Line up on the screen, not in space.** The eye stays 1.6 m above the deck in every action, and no arm is that long. A blow on a pin is right when the hammer's head covers the pin in the picture on the last frame. The blue boxes in the strips show where things are; `look` is how far the view is tilted down then.

**One hand, one clip.** The game plays the two arms separately. A clip of one hand leaves the other arm exactly in the first pose of `idle-loop`.

**Clips fit together.** Every `..._ready` starts in the first pose of `idle-loop` and ends in the pose where its action starts. A strike ends on the blow. A hold ends on its last, heavier beat. The game blends the way back.

| Clip | Hand | Seconds | What it shows |
|---|---|---|---|
| `idle-loop` | both | 4 | hammer low at the left, lantern low at the right; one slow breath of 5 mm. The view never bobs, so the hands do not either |
| `hammer_ready` | left | 0.25 | the hammer rises to the pin, its face turned to it |
| `hammer_strike` | left | 0.5 | back over the wrist in 0.3 s, then down; the blow is the last frame. No pause and no bounce |
| `plank_pry` | left | 2 | the blade goes under the plank's edge, three levers, the last one with the whole arm |
| `wedge_drive` | left | 3 | six even blows, the last heavier. Never more than three a second |
| `rope_ready` | right | 0.25 | the open hand toward the rope, fingers spread, thumb up |
| `rope_strip` | right | 3 | the rope comes in: four pulls, each closes the hand, draws to the chest and lets go; the last is a jerk that frees it |
| `haul_ready` | right | 0.25 | the open hand goes down to the hauling rope |
| `rope_haul` | right | 6 | eight pulls of 0.75 s against a weight, the last one locks it. The trapdoor takes all eight; the swing-beam's 10 s are thirteen pulls at the same speed (`GAME.md`) |
| `bell_ready` | right | 0.25 | the open hand toward the bell's rope |
| `bell_pull` | right | 1 | takes the bell's rope, pulls it down once to the chest, lets it rise |
| `lantern_ready` | right | 0.25 | the lantern lifts toward the hook of a pole |
| `lantern_hang` | right | 0.5 | the wire goes over the hook and the hand comes away open. Taking it is the same clip backwards |
| `plank_ready` | right | 0.25 | the end of a plank held over the gap |
| `plank_lay` | right | 3 | set down, pushed home, two blows with the heel of the hand, the last heavier |
| `flask_ready` | right | 0.25 | the lantern tips toward the flask; the game opens its door in the same time |
| `flask_fill` | right | 4 | the open door under the spout, held still and slowly righted as it fills. Made for a warden who stands 0.65 m from the spout: here the hand is where the thing is, not only on the picture |
| `shutter` | right | 0.3 | a flick of the thumb |
| `tool_ready` | both | 0.25 | the tool comes out at a build spot: the sign that 1, 2 and R will do something |
| `build` | both | 4 | tie, tighten, one blow. Once for taking a rig down, twice for a trapdoor (8 s), three times for a swing-beam (12 s): so it must repeat without a jump |
| `let_go_left`, `let_go_right` | one | 0.3 | a hold broken off: the hand opens and drops back; the left one keeps the hammer |
| `cannot_left`, `cannot_right` | one | 0.6 | reaches, stops short, opens empty. It must also look right when it reaches into empty air. The left hand holds the hammer: it lets the head sink instead (proposal) |
| `forearm_raise` | left | 0.3 | the inked forearm turns up in front of the eye; only the end must be clear of the caption |
| `forearm_ink` | left | 2 | held there while the name appears, a slight tremble of effort, no pen in sight |
| `climb_back` | both | 5 | fingers over the planks' edges, the hammer lies beside them, the lantern on its side; elbows out, then arms like pillars. The hammer is in the hand again at 4.3 s |
| `knocked_down` | both | 1.5 | the hammer slips, is taken again at 0.8 s, both hands push from 1.1 s |
| `edge_right-loop`, `edge_left-loop` | both | 1.6 | round an open section on the beam: one hand goes along the rail's rope, two holds a round |
| `edge_bare-loop` | both | 1.6 | the same where the rope was stripped: arms out for balance |
| `cross-loop` | both | 1.6 | hand over hand under the rope across a gap |
| `empty-loop` | right | 4 | the right hand while the lantern hangs on its pole. `lantern_hang` ends in its first pose |
| `wedge_down` | left | 3 | six blows straight down, for the town's nest |

Lengths of strikes and holds are the game's. The quarter-second poses, `let_go`, `cannot`, `shutter` and `build` are proposals. Which forearm carries the ink is written nowhere: the left is a proposal. Sonlm finds the holds a little slow, so a clip must survive being played faster.

**The forearm is the only number display.** The game draws the ink itself: a row of strokes for planks, led by a small bar; a row for ropes, led by a small ring; strokes in fives; one name. So the inner side stays bare and calm: no veins, scars or hair, one gently curved face, with u of its UVs along the arm in metres. The gray plate is 27 x 12 cm at 35 cm from the eye; a real forearm, 19 x 8.5 cm, looks just as large at 25 cm.

**Made.** **Picked on 2026-12-24 (Sonlm: "Take your pick"): c, the rigger**, and the lantern hangs from a strap at the right wrist while that hand works. These arms are `arms` now (`make/look_arms.py -- c`, the finish, then `-- clips:c`). The other two ideas: `arms_a` (night watchman), `arms_b` (herring woman). `make/arms_base.py` has the bare forearms and the skeleton, `make/arms_skin.py` the skin from photographs, `make/arms_cloth.py` the clothes, `make/look_arms.py` puts them together. All three share one skeleton, so the movements of `make/arms_moves.py` fit each: 55 bones with them, 40 of them the arms' own.
- **Made again on 2026-12-31** (`make/arms_form.py`; 21,588 triangles, 55 bones, 34 clips): muscles that run into cords at the wrist, live ink along the furrows, old rope burns and scars, rolled sleeves with worn edges. No clip moved by a millimetre. **Weak:** the grip on the rope still looks a little like a mitten, and the backs of the hands are smooth.
- **The movements come on last:** `python tools/dress.py arms_c`, then `make/look_arms.py -- clips:c`. Arms that already have clips take more memory in the finish than 16 GB.
- **What they add:** `wrist_strap`, `haul_rope`, `haul_rope_right`, parts that are shown only while a hand hauls.
- **Field for the ink:** on the inner side of the left forearm, from 3 to 22 cm above the wrist and 8.5 cm wide. It is bare in all three ideas.

- **What happens to the warden** is in `make/arms_falls.py`: seven more things the hands tell, each after photographs of people who do it. `make/look_night.py -- falls:c` (k, e, x, w) and `falls_empty` draw them.
- **The ink:** `arm_ink` is a thin patch of skin on that field, cut from the arms themselves (`make/arm_ink.py patch`, again after every rebuild of the arms). `out/arm_ink/` holds 108 marks written by hand with a pen: strokes, bar, ring and an alphabet, and for each point of a mark the moment at which the pen comes by, so the name writes itself. A name of 23 letters comes out at 55 % of full size; that is the limit.

**Build it so.**
- Do not start from nothing: hands are the hardest thing here. `SOURCES.md`, section 1, lists free ones (CC0): the Godot XR Tools hands, WRAD ARMS, or arms cut from an MPFB body. Bring one in, scale it to `figure.ARMS`, cut it to the game's planes, hang it on the skeleton with `figure.hang`.
- Work-worn, not old: broad knuckles, short nails, a thick thumb. Sleeve rolled above the elbow so that its end hides where the arm stops.
- The curl that grips a 3 cm handle is about 75 to 85 degrees. Look at the strip from the palm's side too: fingers that pass through the handle are the commonest fault.

**Where the lantern goes while the right hand works.** All clips are made for the strap at the right wrist, as picked (`DECISIONS.md`). The wire's opening is 8 x 3.5 cm, so no hand goes through it: a leather strap joins wire and wrist. With the belt or the other hand nearly all clips of the right hand are made again, with the other hand those of the left too.

**Weak points of the movements.** 
- While the right hand works, one looks 25 to 55 degrees down and sees the lantern's hood, its glow and the lit planks, but not the flame. No pose of the arm changes that. A way out for the game: let the pierced holes of the hood glow.
- In `bell_pull` and `cannot_right` the lantern leaves the picture for up to 0.45 s.
- `lantern_hang`: the hook is 1.75 m from the eye and the arm 0.6 m long, so the lantern glides the rest of the way in 0.15 s.
- In `climb_back` the lantern's glass is turned away until 3 s: one sees its light and not its flame.
- In `knocked_down` a cut sleeve end shows for a moment to someone who looks 30 degrees down.
- The rope in the fist is nearest to the lamp and burns out to yellow: the game gives it half of the light.
- Clips of a quarter second last 0.267 s, eight pictures.

**Second round, not in the contract yet.** The documents describe these moves but say nothing of the hands: crossing a gap hand over hand (ten reaches of 0.8 s, 0.48 s of it pulling), climbing back over the edge (5 s; a hand lying on the deck is in view from 26 cm ahead), edging along a beam (4 s), being knocked down (1.5 s). Ask Sonlm once the first round is liked.
