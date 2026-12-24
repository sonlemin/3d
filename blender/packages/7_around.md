# 7. Around the bridge

What stands round the bridge. The gray-box game draws none of it: until now everything beyond the deck is empty black. Sonlm on 2026-12-23: "Also what about the environment and animation in blender. All of them still looks barebone". Everything on this sheet is a proposal of that day, and all five models are made (`make/<name>.py`). `make/night.py` puts them round the bridge.

What the documents fix:

- "The world is near-black, lit only by lanterns and soft fog. The living are warm, the dead are colorless, and the abyss is true black."
- The warden holds "the last 30 m of a long bridge over a bottomless abyss". So the bridge goes on behind the far pier.
- At the last wave "the sky pales". Until then no sky is seen.

So two kinds of things stand here:

- **Near things** (within 9 m of the gate's lamp or 4 m of the carried lantern): really lit. They get real forms, joints, marks of use.
- **Far things**: never lit. A pale soft fog stands behind them, and they are dark shapes before it. Only their outline is ever seen: at mid-bridge one degree is 14 pixels (1080p). Make the outline good and spend nothing on the rest.

What must not happen, for all of them:

- **Nothing shows through the deck.** The planks are counted by the black between them. So nothing at y 0.3 to 29.7 with |x| under 6 stands higher than z -7.
- **Nothing falls, swings or swirls.** Falling dust, shaking and swaying ropes, swirling fog and leaning flames are the game's signs for a cry. A hanging rope of the ruin hangs still.
- **No light of its own.** The lamp at the gate and the twelve windows are the town's only lights. Lights draw the Divers, and the windows are the score.
- **The windows stay free.** From the bridge (x -2.2 to 2.2, y 5 to 30, eye 1.6 m up) all twelve are seen. At the plane of the gate (y -4) the view to them passes x -5 to 5, z 1 to 7: nothing new stands in there.
- Near-black stone (`stone_dark`) wherever the deck is before it.
- No text, no names, no graves, no crosses, no bones: what the bridge is, the player finds out late. No sign of a period or a country.

## `cliff_town`

The town's side of the gorge. Today the town pier hangs in the air; here is what carries it.

- The pier is a block at x -3.5 to 3.5, y -4 to 0, z -2 to 0, the paving on it x -2.5 to 2.5. The rock holds it from behind and below: under the pier from z -2 down, out to y -0.4 at most. Let the masonry grow out of the rock: a stepped foot, rock let in between stones.
- The edge of the cliff runs left and right from the pier, never straight: about y -6 at x -10, y -3 at x -22, y -5 at x 9, y 1 at x 22. From there the wall falls to z -32 with ledges, overhangs and deep cracks, steeper than one would like.
- Behind the edge the ground runs back to the houses at y -24, z about -0.2 at the gate and -0.6 before the houses, with a worn path of flat stones 2.4 m wide from the gate (`stone_path`), a little bent. The stones are the real slabs of the landing once more, 1.5 times their size, in four courses that follow the bend: the big ones in the middle, where the feet go.
- Rock shoulders rise left and right of the landing at |x| 7.5 and more, up to 5 or 6 m over the deck, uneven: the left one higher. They frame the gate like a pass. They must not stand in the view to the windows (see above).
- Within 9 m of the lamp (0, -3.1, 3.0) its light falls on it: there the forms count.
- Made again as `cliff_town_d` and `cliff_far_d`: `make/cliffs_real.py`. The masses stayed, their faces got the relief of a scanned wall of rock, at its true size. The tops of the two rocks beside the gate are broken by the same wall, read larger (`crest`): with straight edges they looked like boards against the fog.

## `cliff_far`

What carries the far pier (a block at x -3.5 to 3.5, y 30 to 34, z -2 to 3): a masonry foot that widens from z -2 to about -8, and under it a needle of rock that goes down to z -32 and is lost. Alone in the gorge, thinner than one would like. The foot is seen from sections 1 and 2 over the rail and through a missing plank: near-black stone.

## `far_crest`

What is left of a higher wall on top of the far pier: broken courses, four at the left corner, one or two at the right, a few fallen stones between. The far pier stands in the middle of nearly every look outward, and the game keeps it a block of 7 x 4 x 5 m; its top was a line drawn with a ruler. These stones only stand on it, 6 cm behind its face, so that the ledge stays from which a nest's dust falls. The right end stays low: there the arch of the old bridge shows behind it. Made: `make/far_crest.py`, from the scanned rocks of the gate.

## `old_bridge`

The long bridge behind the far pier: what is left of it, bending away to the right into the fog. The strongest picture this sheet has.

- Its line begins at (0, 34), runs along +y and turns right with a radius of 85 m: after s metres it is at x = 85 (1 - cos(s / 85)), y = 34 + 85 sin(s / 85). A pier every 36 m: s 36, 72, 108, 144, 180. From mid-bridge the far pier hides everything within 13 degrees of straight ahead, so the first pier is hidden, the second stands at 19 degrees, the third at 31, the fourth at 43.
- Each pier is a relative of the far pier: 7 m wide, 4 m thick, from z -32 up to z 3 or more, some with the stump of a gate arch or a wall, one leaning, one broken off below the deck. No two alike.
- Between them what is left of the decks: the same side beams, planks and rail ropes as ours, once whole: one span with only its ropes left, hanging in a curve; one whose deck has come loose at one end and hangs down like a ladder; one nearly whole, sagging, with holes one can see the fog through; beams that stick out into nothing.
- Right behind the far pier a few metres of broken beams and planks at deck height.
- As built its deck climbs about 8 m on the way, so its first pier shows over the far pier, and its ropes are of `wood_beam`: nobody sees at 85 m what a rope is made of.
- Seen at 85 to 190 m as a black shape: a rope is 1 pixel, a plank 2, a beam 4. Make ropes 14 cm thick here and planks a little too thick, or they are lost.

## `ridge`

The mountains round the gorge: two rows, one about 260 m away and 3 to 7 degrees high, one about 420 m away and 5 to 10 degrees high, all the way round. Steep, with hard flat faces, like the pack's stone. Higher behind the town than ahead. Left of the bridge a gap where the gorge goes on. The foot goes down to z -60: below the horizon nothing is seen. As few triangles as the outline needs.

Made: `make/ridge.py`. Its skyline has a point about every 12 pixels, moved by the same scanned wall read 26 times larger than life (`broken`). With straight lines from peak to peak the mountains looked cut out of paper.

## `town_yard`

Things people left between the gate and the houses, seen through the gate's opening by its lamp: a stack of spare planks and two beams on blocks, coils of rope on a peg rail, a hand cart, a chopping block with a woodpile, two barrels, a bench, a trough. Left and right of the path (|x| 1.9 to 6.5, y -6 to -13), so that the path stays free. All of it bridge carpenter's stuff: this is where the planks and ropes come from. It says that people live here and work for the bridge. Within reach of the lamp the forms count, farther back only outlines.

`make/town_yard.py` builds with the class `Town` of `make/houses.py`: after a change there, build the yard too and look whether it came out the same.

Made again as `town_yard_d` and `yard_things`: `make/yard_real.py`, with real barrels, buckets, chests, tools, trunks and a spinning wheel (Poly Haven) where the first one had made-up ones.
