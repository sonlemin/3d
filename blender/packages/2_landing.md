# 2. The landing, the gate and the town

The landing is home: the only place where nothing attacks the warden. The lesson starts in mid-span with the view toward the town, so the gate and the lit windows are the first thing a new player ever sees.

Its light is the gate's lamp, which can never be shut or moved. It lights the landing and section 6 from rail to rail.

## `gate`

- The goal of all the dead. It frames the town, so its opening of 5.0 x 3.2 m stays empty: no doors in the way, no chains, no bars. (Whether it has doors at all is not written; open ones would have to stand outside the opening.)
- Gray box: posts 0.6 x 0.6 m, inner sides 2.5 m from the middle, 3.2 m high; a beam 6.2 x 0.6 x 0.5 m across. Keep these outer sizes, because the lamp's light was measured with them.
- `lamp` is a part of its own, centre at (0, 0.6, 3.0), hanging in front of the beam on the bridge's side. It is always lit: a warm core and dark iron round it.
- For now the dust of a nest in the town pier falls from under the beam. A rough underside gives it a reason.
- Its look is Sonlm's pick. Three ideas are drawn: `make/look_gate.py`, `pictures/look_gate.png`. What they taught: from section 6 a straight beam hides the lower half of the town's windows at 9 m, an arch hides none, because it comes down at the sides. Braces and an arch take the upper corners from the opening; nothing walks there.

- **Made again on 2026-12-31** (`make/gate_real.py`, 18,745 triangles): a true arch of 17 wedge stones on slanting end stones, and a hooded oil lantern. Its iron is turned to the bridge and its panes to the town, so the flame is never mistaken for a window: from 549 places on the deck it is seen from none (before: from all). After each finish: `make/gate_real.py -- tone`. **Weak:** the top of the arch is dim, and from the first 4 m of the bridge it hides 1 to 5 windows.
- **The ground** was made again too (`make/landing_floor.py`): old flags bedded in earth, grit and moss. **Weak:** the path behind the gate (`make/cliffs_real.py`) still has wide black joints.
- **Both nests carry one sign:** a star of seven cracks with a black hole in the middle and fresh pale breaks (`make/nests.py`). The wedge is 39 cm of split ash with the pale head and the red wool of everything that is struck (`packages/4_rigs.md`). **Weak:** at the far pier set and driven look much alike.

## `tally_board`

- Size, place and angle are Sonlm's pick from pictures (2026-12-22): slate 1.5 x 1.05 m, a wooden frame, two legs, turned 115 degrees so that it faces the landing and a little the bridge. Smaller boards were tried and dropped.
- The slate's front must be flat at y -0.015, because the chalk strokes lie on it, and free from x -0.6 to 0.4: there they stand, 18 cm apart. All character goes into the frame, the legs and a chipped slate edge.
- Made: `make/tally_board.py`. The slab is one stone of a real floor of dark split slate ("Slab Tiles", Poly Haven, CC0), with its own scratches and the gray traces of a cloth. The frame is hewn as before and has the wood of the bridge. The real slab beside it: `pictures/six_floor.jpg`. By the gate's lamp the frame and the slate are both dark, so the strokes are the brightest thing on it.

## `chalk_stroke`

- One for each wave, chalked by the ally when the toll ends: at most six, four upright, the fifth across them, then one more. On a 1080p screen a stroke is 13 pixels wide from the landing and 3 from the middle of section 5.
- Three letters of the same stroke: a hand's stroke, thick where the chalk was pressed, thin where it slid, but one piece. Flat, 1 to 2 cm at most.
- Four strokes need one letter twice. Turned half round, it does not look like the same stroke again.
- The fifth is no model of its own: the game turns one of the three by 60 degrees and stretches it 1.3 times. Each must bear that.
- Made (a, b, c): `make/chalk_stroke.py`.

## `ally`

- The one friend. Stands beside the board on the stone, cannot be hurt, calls the level of every cry, and chalks the board.
- "A silhouette": it is read by its outline alone, near-black in the gate's light. **No lit lantern:** one was tried and reads as the warden's own flame. Tools may show.
- **Picked on 2026-12-24 (Sonlm: "Take your pick"): c, the log driver.** It is `ally` now (`make/ally_c.py -- ally`); the other two keep their letters. The three ideas: a: the listener, an old man in a broad hat and a long coat, his ear on a listening stick, a coil of rope over the shoulder, after the men who keep watch above Salzburg while others knock on the cliff. b: the one who is awake, a woman with the long light cane of a knocker-up, who woke people at their windows; her dress is that of the fishwives of Newhaven, photographed in 1843-47. c: the log driver, a big man in a cap, shirt sleeves and tall boots with a hook pole, after photographs from the rivers of Norway. With their tools they are 1.76, 2.09 and 2.08 m high; about 12,000 triangles and 17 to 23 bones each. Proposed place: (1.80, -2.15), turned by -165 degrees. Where the gray boxes have the ally, at (2.9, -2.75), the slate hides head and breast from section 6 and from everything farther out. The outline must not look like one of the dead: upright, at rest, tools square and clear.
- **Made again on 2026-12-31** (`make/ally_c.py`, `make/ally_face.py`; 17,826 triangles, 22 bones): about sixty, gray moustache, bent nose, both hands on the pole and the weight on the right leg. Shirt, sleeves and waistcoat are separate skins, so a raised arm does not pull at the chest. A pouch for the chalk hangs on the belt. **Weak:** from 10 m away on the bridge only the outline shows, there is little ink on the cloth, and the right elbow swells in `call`.
- `idle-loop` 4 s: a breath, a shift of weight, the head turns after a sound. `call` 1.5 s: the right hand cups the mouth, the chest lifts, and the pole leans outward. `chalk` 1.5 s: the end of the long tool draws the fourth stroke on the slate, from 0.62 to 0.88 s, right for that stroke and for this place only. The other strokes need an aim of their own: open.

## `bell`

- The warden's own bell. Its rope starts the night, and later calls the name: one pull, 1 s, with the right hand. Not to be mixed up with the town's big bell, which is only heard and never seen.
- **Picked on 2026-12-24 (Sonlm: "Take your pick"): a, the forked post.** It is `bell` now (`make/look_bell.py -- bell_a`). The three ideas, each after a real one, and each with its place left of the paving, across from the board. a: an old forked oak post at the edge of the paving, the bell between its two arms under a small shingle roof, swung by a lever, after the bell post of Lavice in Moravia. b: a wall bell on a forged iron bracket at the gate's left pier, after the one at St. Helena near Neumarkt. c: a low arch of dry stone; the bell hangs still and the rope pulls its clapper, after the bell wall of Pala in California. Place, turn, and where the ringer's feet are: a (-2.95, -2.60), 135 degrees, (-2.04, -1.84); b (-2.80, -3.16), 180 degrees, (-2.98, -2.59); c (-3.02, -2.45), 115 degrees, (-2.28, -1.91). Each is one mesh on the bones `frame`, `bell`, `clapper`, `hold` and `rope_1` to `rope_8` (b: to `rope_7`).
- Its rope hangs where the ringer's right hand finds it: a worn grip 1.68 m above the ground, the loose end 1.2 to 1.3 m above it. The rope is the lightest thing about it: it must say "pull me" without any sign. A bare rope was two pixels wide from the bridge and drowned in its own ink lines, so the picked bell has what English ringers call a sally: 60 cm of thick wool round the rope, cream and faded red, pressed thin where hands take it.
- `pull`, 3 s: the hand has the rope at 0.12 s, draws it down 0.35 m until 0.50 s, the clapper strikes at 0.45 s, the rope rises until 0.95 s, the bell swings out. That is the hands' `bell_pull`. The bone `hold` is where the hand is.

## `oil_flask`

- One spare filling for the lantern, for the whole night. The lantern is held under its mouth for 4 s.
- **Picked on 2026-12-24 (Sonlm: "Take your pick"): b, the glass measure.** It is `oil_flask` now (`make/look_flask.py -- b`). The three ideas: a: a glass bottle in an iron strap basket, hung neck down in a wooden trestle, after a bottle in a Swedish museum. b: the glass measure of a filler from a miners' lamp room, on a hooped log in a crib of timber. c: a glass balloon with a tap in a slatted wooden frame. Their mouths are 0.92, 0.86 and 0.88 m above the ground.
- Full or empty is seen at a glance from 2 m, where E begins to work: a glass belly, and the oil in it is a part of its own. The clip `fill`, 4.0 s, turns the tap; the part `stream` is shown from 0.3 to 3.7 s and hidden in the file. The oil goes down with s from 1 to 0 and is hidden at 0.05: b by z = s; a by x, y and z = s, for its origin lies in the bottle's throat; c by z = s and x, y = 0.60 + 0.38 s. Measured: it stays inside the glass. **How the oil gets in:** the lantern has a door on its left side, and its filler cap stands just inside. The spout of b is 4 cm longer than the real one's and reaches through the open door. The warden stands with their feet at (-2.03, -1.67) and looks along -x, over the dark gorge: 0.62 m before the spout and 0.18 m left of it, so that no arm hides the glass or the oil that runs (`flask_fill` in `make/arms_moves.py`).

## `practice_pin`

- For the lesson at dusk: strike it once. The trapdoor's own toggle in a frame that a carpenter nails together out of two plank ends: two ropes, one from each side, and their loops lie one on the other round the pin, as at the trap. It lies on the landing at (-2.75, -0.8), turned by 97 degrees, left of the way to the bridge. The part `pin` goes 12 cm down and is lifted again.
- The blow learned here is the blow used later: the same toggle as the trapdoor's, with the same bright, beaten head.

## `town`

- **The windows are the score:** 12 lit at dusk, one goes dark for each of the dead that gets through (hatchlings count two to a window: after the first, the next window flickers low), and the night is lost with the last. A first-time player reaches dawn with about three. "She turns and counts four left."
- Each window is a part with its own name, `window_01` to `window_12`; the game switches them off in that order. Lit: `window_lit`. What a window's own lamp reaches is built and has its real surface; the rest of the houses is an outline against black, `town_dark`.
- Seen from the whole bridge: a window of 0.9 x 1.3 m is 26 x 38 pixels from section 6, 16 x 23 from mid-bridge and 12 x 17 from the far pier (1080p). Leave at least 0.8 m between two of them.
- **Where the gate, the board and the landing's edge hide them.** Calculated for the plane of the houses, 24 m behind the landing's bridge end: from how much of the deck a window at this place is seen (percent).

| Height above the deck | x 0 to 2 | x 3 | x 4 to 5 | x 6 to 8 | x 9 to 14 |
|---|---|---|---|---|---|
| 10 m and more | 92 | 92 | 92 | 92 | 93 |
| 8 m | 84 | 84 | 84 | 86 | 90 |
| 5 to 6 m | 47 to 72 | 46 to 72 | 45 to 73 | 57 to 85 | 85 to 92 |
| 0 to 4 m | 100 | 92 | 59 to 76 | 59 to 86 | 73 to 95 |

  So: as many as fit between x -3 and 3 and 0 to 4 m up, seen through the gate; the others high, above 8 m; none at 5 to 6 m, where the gate's beam cuts them off, and none low at x 4 to 7, where a post does.
- The town's shape is Sonlm's pick. Three ideas are drawn: `make/look_town.py`, `pictures/look_town.png`. What they taught: seen from the bridge the town is little more than what its windows draw (since then each lit window has a small lamp before it, which shows the wall round it); windows in groups of three, each group a triangle, can be counted at a glance, scattered ones cannot. A roof or a neighbour hides a window easily: `seen()` of that script measures from three places on the bridge that all twelve are free. Use it for the model too.
- A town that sleeps, not a castle. Everything but the windows is almost black.
- Made: `make/town.py`, on the idea of four houses, and each of the four is a real old house now (`make/houses.py` names the drawings and photographs, and what nobody would have guessed): high on the left a farmhouse of Nidwalden hung with small shingles, high on the right a log house of the Lötschental, near on the left a stone house of the Verzasca valley, near on the right a log house of Vlkolínec in the Carpathians. The places and sizes of the windows stayed the game's; no year, name or sign was taken over.
- The twelve dark houses round them are only outlines, so their outlines come from real villages: nearly all gables look down the valley, the roofs lie over each other like steps.
- **Bigger on 2026-12-31** (21,600 triangles): the high houses are 1.35 times as big, the near windows 0.95 x 1.40 m. All twelve can be counted from 194 of 225 places on the deck (before: 184). **Weak:** the lantern poles still cross a window here and there.
- At night a house is what its windows light. A small warm lamp stands before each window that is lit (`BEFORE` and `REACH` in `town.py`), and goes out with it. What it reaches is built; side walls and backs are black bodies.
