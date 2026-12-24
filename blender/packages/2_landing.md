# 2. The landing, the gate and the town

The landing is home: the only place where nothing attacks the warden. The lesson starts in mid-span with the view toward the town, so the gate and the lit windows are the first thing a new player ever sees.

Its light is the gate's lamp, which can never be shut or moved. It lights the landing and section 6 from rail to rail.

## `gate`

- The goal of all the dead. It frames the town, so its opening of 5.0 x 3.2 m stays empty: no doors in the way, no chains, no bars. (Whether it has doors at all is not written; open ones would have to stand outside the opening.)
- Gray box: posts 0.6 x 0.6 m, inner sides 2.5 m from the middle, 3.2 m high; a beam 6.2 x 0.6 x 0.5 m across. Keep these outer sizes, because the lamp's light was measured with them.
- `lamp` is a part of its own, centre at (0, 0.6, 3.0), hanging in front of the beam on the bridge's side. It is always lit: a warm core and dark iron round it.
- For now the dust of a nest in the town pier falls from under the beam. A rough underside gives it a reason.
- Its look is Sonlm's pick. Three ideas are drawn: `make/look_gate.py`, `pictures/look_gate.png`. What they taught: from section 6 a straight beam hides the lower half of the town's windows at 9 m, an arch hides none, because it comes down at the sides. Braces and an arch take the upper corners from the opening; nothing walks there.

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
- Gray box 1.74 m tall. Who stands there (age, dress, tools) is Sonlm's pick. The outline must not look like one of the dead: upright, at rest, tools square and clear.
- `idle-loop` 4 s: a breath and a shift of weight. `call`: the head and one hand toward the bridge.
- `chalk` is only a gesture for now: the strokes are 1.1 to 1.9 m from the ally's feet, so no arm reaches them. How the ally gets to the slate (two steps, a long stick, not shown) is open.

## `bell`

- Where it hangs is open. Proposal: left of the paving, across from the board.
- The warden's own bell. Its rope starts the night, and later calls the name: one pull, 1 s, with the right hand. Not to be mixed up with the town's big bell, which is only heard and never seen.
- `bell_rope` hangs where a hand reaches it from 1 m away: its lower end 1.0 to 1.4 m above the ground, a knot or a worn grip at that height. `bell_body` turns about its hanger.
- It must say "pull me" without any sign. The rope is the lightest thing about it.

## `oil_flask`

- One spare filling for the lantern, for the whole night. The lantern is held to it for 4 s.
- Full or empty is seen at the town pier; proposal: at a glance from 2 m, where E begins to work: a glass belly, the oil as a part of its own that the game scales down to nothing from its foot.

## `practice_pin`

- For the lesson at dusk: strike it once. Build it after the trapdoor is picked. Proposal: a copy of the trapdoor's pin in a stump or a short post, at the same height above the ground, so that the blow learned here is the blow used later.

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
- At night a house is what its windows light. A small warm lamp stands before each window that is lit (`BEFORE` and `REACH` in `town.py`), and goes out with it. What it reaches is built; side walls and backs are black bodies.
