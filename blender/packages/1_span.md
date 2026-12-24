# 1. The span

All of these are made. No picture had to be picked for one of them alone, but together they set the house style, and Sonlm has not judged it yet: `pictures/look_span.png`. If something is built again, these are the rules it has to keep.

One section is 5 x 5 m: a frame that stays (two side beams, four rail posts) and parts that go one by one (eight planks, two rail ropes). Six sections stand in a row. So every piece must look right next to a neighbour that is missing.

What happens to a section, and what it asks of the models:

| Event | Time | Seen |
|---|---|---|
| A plank is levered up | 2 s | that one plank is gone |
| A rail rope is taken | 3 s | the rope is gone, its two posts stay |
| Creak | while the load lasts | the planks bow 5 cm at mid-section. Each plank only sinks straight down; none tilts or bends. So no peg or strap may tie a plank to a beam |
| Groan | 2 s | the bow deepens to 25 cm |
| Fall | 1.5 s | every piece of the section drops straight down together and is gone; one rope stays across the gap. So nothing may reach over a joint |

Where the eye comes close:

| Moment | Eye | What fills the view |
|---|---|---|
| Walking | 1.6 m up, never nearer than 0.3 m to an edge | tops of planks, inner sides of ropes and posts |
| At the far pier | up to 0.3 m from the wall | bare stone at arm's length |
| Hanging after a fall, 5 s | 0.2 m over the deck, looking along it toward the town | plank ends and edges |
| Edging round an open section, 4 s | right above a side beam | the beam's top and inner side |
| Crossing a gap, 8 s | 0.8 m below the deck | undersides, beam ends, pier faces |

Six times one model must not look copied. The game turns every second plank by half a turn and mixes the letters; so make the letters differ in outline, not only on the surface.

**Everything of wood and rope on the bridge is one real old pier,** "Modular Wooden Pier" by Rico Cilliers (Poly Haven, CC0): its boards, squared timbers, round poles, nails, lashings and its rope. `make/boards.py` is the box it lies in, for every new wooden thing too. It says how to take a piece out, stretch it, saw it off, drive a nail into it, and how to paint a sheet of its own from the pier's photographs. Two things a board needs that nobody sees at once:

- **The grain may never run along a ruler.** Straight UVs give straight ink lines, and the deck looks like new decking. `boards.Grain` lets the fibres wander and part round the knots, in the UVs and in the painting alike.
- **Another letter needs another board.** The same photograph on a second plank is seen at once. The pier's photographs hold twenty sides of real boards, `plank.py` uses six.

## `plank`

- Made (a to f): `make/plank.py`, six real boards of the pier, about twice as large as there. Ends that split and lost a strip, long cracks, knots that stand a little proud (photographed ones, from old barn boards), a middle trodden hollow and pale, two spikes at each end with a black streak along the grain.
- Eight to a section, 12.5 cm apart. Counted from the far pier they leave in the order 3, 7, 5, 1, 8, 2, 6, 4. The player reads the section's strength from how many are left, so each slot must stay a clean black line: nothing may stick out into it.
- **The long sides are dark** (`scan_bridge_plank_side`, a second material: the pier's own planks, darkened). From 1.6 m up, the abyss in a slot is hidden from 2.5 m on: there one sees the next plank's side instead. With pale sides the far deck became one gray sheet; with dark ones every slot can be counted to the far pier.
- The plan view from above draws the plank as a plain bar of 5.0 x 0.5 m. Nothing sticks out of that; chips and bites may go in.
- The rail posts stand in the corners of planks 1 and 8 (5 x 4 cm). Let them run through each other: it looks like a notch cut round the post.
- 12.5 cm of slot are 8 pixels high on a 1080p screen at 4 m and only 1 pixel at 10 m. Chips and bites at the long edges under 2 cm are seen only right at the feet.

## `side_beam`

- Carries the plank ends. When the planks are gone, the warden and the dead walk along it sideways, so it must look strong enough to stand on: about 25 cm wide, hewn, heavy.
- Made (a, b): `make/side_beam.py`, two squared timbers of the pier, 2.2 times as long as there. Local -x faces the deck in both rows, +x the abyss. The planks lie across it at y -2.1875 + 0.625 k (k = 0 to 7), each 0.5 m wide.
- Twelve at once, two letters, in any order: so all ends must be alike, flush and square, and any one must fit any other. Each joint lies in an open slot between two planks, so it is always seen: show what locks the two. Each section falls alone, so nothing may reach over into the next one (no scarf across the joint).
- What it shows: the marks of the broad axe one behind the other, corners that still have the round of the tree, one long drying crack, iron bands round the ends, bolts over square plates; on top paler wood with nail holes where the planks lie, dark wood in the slots between them. At each end half of a bow-tie key: the other half sits in the neighbour, nothing goes across the joint.
- The rail posts take the outer 5 cm of the beam at both ends (y 2.4 to 2.5): a notch there would be hidden.

## `rail_rope`

- One piece for each section and side, 5 m long, 1.0 m above the deck. It is stripped alone in 3 s; the Grapplers' hooks sit on it; the swing-beam hangs from it.
- **It is also a warning sign.** It shakes 6 cm to each side when a cry sounds below that rail and sways 10 cm in time with a tune. Sonlm, on the gray box (5 cm thick): "hard to see or understand". Which of the two was not asked. A thicker or paler rope is one of the cures written down (DW-83, story 2.9), and Sonlm picks it from pictures. At 4 m, 5 cm are 9 pixels and 8 cm are 14.
- Proposal: straight and at rest, 8 cm thick, pale, three strands laid as real geometry (one turn in 30 cm), in the photographs of the pier's real rope: yarns that run along it, fluff where it rubs, a short splice where it parted once. u of its UVs runs along it in metres, 0 to 5, at every corner, so that the game can bend it later while its ends stay tied. `kit.unwrap` alone gets that wrong at the cut ends: use `measure()` of `make/rail_rope.py`. All ropes take their lay and shading from that script.
- Today the game moves the whole rope as one stiff piece, ends too, 6 to 10 cm past the posts. So nothing of it goes round a post. Each end is made fast in itself: turned back, bound with cord in front of the post, shut in an iron cap on the post. One sees where a rope ends, also when the next one is gone.
- Made: `make/rail_rope.py`.

## `rail_post`

- One just inside each end of a section on both sides, so two stand side by side at every joint with 10 cm between their middles. 10 cm square and 1.1 m high are the game's. They stay when the rope is gone.
- So a bare post must say "a rope was here": a worn saddle at 1.0 m height, a wall toward the abyss, where the pull comes from, and what kept the rope down: an iron strap over it (a) or a peg through an ear (b). Not a stake through the rope: from the deck that looked like a finger. While the game still moves the rope as one stiff piece, a shaking rope passes 6 to 10 cm through strap, peg and wall: `GAME.md` asks for the bend.
- Proposal (the game's post ends at the deck): it goes on down and is let 5 cm into the side beam's outer face, held by a peg or an iron bolt. That is what makes it believable that a hook and a climbing body hang on it.
- If a swing-beam is picked: the near left post of its section carries the oak block with both holding ropes, which pull on it with 1.0 to 1.3 kN, the hung log's (C) with 4.2 kN. The rail's rope cannot carry a timber.
- Made (a, b): `make/rail_post.py`, two real round poles of the pier, at four tenths of their size: wood polished by hands, bands that ropes have worn, cracks from drying, a dark wet foot.

## `gap_rope`

- Strung from section to section where one has fallen: tied 10 cm under the deck's top, sagging 40 cm in the middle. Sonlm on it: "It feels like hanging now."
- The warden hangs under it for 8 s, hand over hand, with the rope 30 to 70 cm above the eye. So its underside matters: thick, taut, dark with use.
- Whether it is a rail rope or the bridge's own line is open; make it look like a sister of the rail rope, a little thinner.
- The game's gray rope ends 6 cm before the next plank, in the air. So the model runs on 24 cm at each end, 18 cm of it under the neighbour's plank. There a staple as thick as a thumb holds it, with a knot behind it. A thin staple looked as if it could not carry anybody.
- Made: `make/gap_rope.py`.

## `far_pier`

- The end of the world the warden may see: a wall 7 m wide that rises 3 m above the deck, 4 m deep, 2 m down. The Far Side behind it is never seen, so nothing shows over or through it.
- **It must stay near-black.** Sonlm picked it that dark, and only 2 m deep, because a lighter or deeper pier turns the gaps between the planks gray.
- The stones are those of a real castle wall (Broken Wall, Poly Haven), found one by one on its photographs by `tools/find_stones.py` and cut as low shapes of their own by `make/scanwall.py`: joints as real grooves of 2 to 4 cm, because only shapes survive in the ink. Dressed blocks are set in where the bridge asks for them: under the ends of the side beams, over the nest, along the top. The face bows out a little.
- In the ink every stone has lines of its own direction (`"stones"` in `tools/ink.py`). With level lines over all of them the wall looked like shingles.
- Beams, posts and ropes end exactly in the plane of its face (y -2). Behind them no stone may stand out; elsewhere up to 6 cm.
- The carried lantern reaches 4 m, so the wall is black until the warden is on the last planks. It is judged from 1 to 2 m.
- Dust falls from the top of this wall (12 places, 0.4 m apart) while a nest sobs inside. A little ledge along the top gives the dust a place to come from. The broken stones above the ledge are a model of their own (`far_crest`, sheet 7): this one keeps the game's size.
- The larger block over the nest, 1.3 x 0.86 m, middle (0, 30, 1.2), is a part of its own, `nest_stone`, with a niche 19 cm deep behind it. When the nest sobs for the first time the game hides it and shows `nest_crack` there (below).
- Made: `make/far_pier.py`.

## `town_pier`

- The same stone. Its top is flat, to 1 cm, because the paving lies on it. It is 7 m wide and the paving only 5, so a bare metre of it shows on each side in the gate's light: there stand the gate's posts, the tally board and the ally. Give that metre as much care as the face.
- Made: `make/town_pier.py`, the wall from the same scan, on it a course of fifteen big dressed blocks. Under the paving its top lies half a millimetre lower, so that it shows as a dark line in the paving's joints.
- The face is seen from below the deck when the warden crosses or hangs, and past section 6.
- A nest sobs in this pier too, in waves 5 and 6. It lies under the landing's old cracked slab (`nest_slab`, below), so the bed under the paving has a hole there, 62 x 138 cm.

## `landing`

- The paving on the town pier: 5 x 4 m, the one safe place, lit by the gate's lamp. Large worn slabs, lighter than the pier. The feet stand on it, so its surface stays between 0 and +1 cm; what lies lower is hidden by the pier's top at 0. So a joint shows 1 cm deep at most, with the pier's dark stone at its bottom.
- Made: `make/landing.py`, from a real floor: "Red Sandstone Pavement" by Amal Kumar (Poly Haven, CC0), five courses of an old street. Its eleven slabs were traced one by one and laid anew, 1.68 times as big, in seven courses from the bridge to the gate; some are turned half round, the last of a course is cut. Each slab has its own photograph on it. The real floor beside it: `pictures/six_floor.jpg`.
- The courses run along the way on purpose. Laid across it, the long slabs looked like more planks of the bridge. For the same reason the stone is grayer than in the photograph: brown with long layers passes for wood by lamplight.
- The feet have worn the middle course, the one with the biggest slabs, and rounded its edge toward the bridge.
- Nothing stands on it. The game has no collisions, so whatever the warden could walk through stands beside it, beyond x 2.5, on the pier's own stone.
- Slab number 8, the one with an old crack, left of the way (middle (-0.93, -2.10), 60 x 137 cm), is a part of its own, `nest_stone`: under it is the town's nest. The game hides it as it does at the far pier.

## `nest_crack` and `nest_slab`

A nest sobs for 40 s inside a pier: wave 4 in the far one, wave 5 in the town's, wave 6 in both. Whoever hears it hammers a wedge in, six blows in 3 s; or it bursts, and four hatchlings come out.

- `nest_crack` is the far pier's stone, picked C: its dark face has flaked off in a shell and lies open, pale. `nest_slab` is a slab of the landing, broken from below in a star, its pieces standing up like a low tent, 12 cm high in the middle. It was chosen for its place: the sobbing sounds from under the middle of the landing, this slab is nearest to it, it was cracked already, and neither the bell, the flask, the stool nor the ally stands on it.
- Each loose stone hangs on its own bone. Clips: `heave` (1.2 s, only the slab: it breaks and stands up), `sob` (2.0 s, one breath: the stones lift a few millimetres), `shut` (3.0 s, six blows; the bone `wedge` goes in with each, 25 cm in all: hang the wedge on it), `burst` (2.6 s: pushed at 0.10 and 0.65 s, open at 1.20 s; the hatchlings start then), `burst_gap` (the far one when the planks before it are gone: the stones fall into the dark).
- How the stones fall is worked out, not drawn: Blender's sums for solid bodies let each fly with its weight, strike the others and come to rest. `make/nests.py` tries up to 144 pushes and keeps the one after which the stones lie beside the hole, not far off and not in the hatchlings' way. If the bodies are too large for their gaps they are shot away: a run without any push shows it, nothing may move faster than it falls.
- Behind both is a rough hole that ends in black, 57 cm deep in the wall and 37 cm deep in the floor.
- Not on any single photograph: a pier stone broken like this one. The shell and the open joint are two real ones put together (`make/look_wedge.py` names them).
- Made: `make/nests.py`.

## `ribs`, `beam_stub`, `section_break`

What happens to a section that loses its planks, and then itself.

- `ribs`: seven split poles on two ropes, 8 to 19 cm under the planks, one below each place but the last. They answer Sonlm's "like i am walking on air": where planks are gone the feet stand on them, and the gap between them still reads as a gap. With the last plank they let go (clip `drop`, 1.2 s). Made after a rope bridge with a floor of poles (an old engraving); a real one has its poles close together, ours has one for each plank.
- `section_break`: the whole section, made of the finished pieces that lie there today, so nobody sees the change. Clips: `creak-loop` (2 s, 5 cm deep, no plank tilts), `groan` (2 s, down to 25 cm: laths spring off at 0.40 and 0.97 s, the right beam cracks half through at 1.42 s, from 1.7 s on it goes), `fall` (2 s; at 1.5 s one sees nothing of it any more). How it falls is worked out from the weights by a free program for solid bodies (MuJoCo; `make/section_fall.py`), and how a beam breaks was learnt from photographs of twenty-four railway beams that were loaded until they broke, 1909.
- `beam_stub` a, b: the torn beam ends that stay at the neighbours, a with the torn rope on its post. After the last picture of `fall` they stand exactly where the pieces are.
- Seen from the next section the fall is dark, if no lantern hangs on that pole. From the edge it reads well.
- `section_break` is too large for `tools/dress.py`: `make/section_break.py` paints itself, in three steps (its first lines tell them).
- Made: `make/ribs.py`, `make/beam_stub.py`, `make/section_break.py`.
