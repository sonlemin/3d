# 3. The tools

"You never hold a weapon. Hammer, rope, bell and lantern only." They are the things the player looks at for the whole game, at 60 to 80 cm from the eye. Spend the most care here.

## `lantern`

The warden's only light, the bait for the Divers, and the one instrument on the screen. Three of them: one in the hand, two hung on poles; one model does for both.

| State | What is seen |
|---|---|
| Lit | flame, warm light: 4 m from the hand, 5 m from a pole |
| Last 60 s of oil (of 6 minutes) | the flame shrinks and sputters, never faster than 3 times a second |
| Shut | no light, but the seams glow |
| Empty | dark |

What the flame says, by moving:

| Move | Meaning |
|---|---|
| Leans, up to 35 degrees, all of it within half a second | the side the nearest cry comes from |
| Dips for 0.8 s, once for each stroke of the bell | which wave it is |
| Shrinks and sputters | the oil runs out |

- Sonlm on the lean of the gray flame: "I think normal person don't notice that." That flame is 5.5 cm tall, 64 pixels. Proposal (Sonlm picks from pictures, DW-6, story 5.3): a flame of 8 to 9 cm, with a clear pointed tip, in a window at least 12 cm wide inside, so that it can lean 35 degrees without touching a bar. No bar may cross the middle of the side that faces the eye.
- A lean straight toward or away from the eye cannot be seen as a lean. A flame that is flat like a leaf would hide it completely; make it round, with a tip that also gets longer.
- Parts, each an object of its own:
  - `flame`: origin at its foot; the game turns it there and will stretch and shrink it.
  - `glass`: thin, clear, no thick rims in front of the flame.
  - `oil`: the filling of a glass reservoir at the bottom, origin at its foot; the game will scale it in height. Its level must be read at arm's length from slightly above. Light has to shine through it, or full oil looks darker than a quarter of it.
  - `shutter`: one simple move only, either a slide along z or a turn about z; say which in the script's first lines. Origin where it turns.
  - `door`: the real lantern's own door, on the left, with its pane and its ring. Origin on its two pegs; -95 degrees about z is open. It is open only while the lantern is filled.
  - `seams`: thin glowing slits, shown only when shut. With the setting "Cues everywhere" the glow of a shut lantern still leans toward the cry: make the slits tall enough that a lean shows.
- `lantern` itself is the body: the ring on top (what hand and hook hold, the origin), roof, posts, base. Lantern iron, dark: at night it is the black frame that makes the flame bright.
- In the hand, 36 cm of lantern are a third of the screen's height. Hold it to the right of the caption band. Tried out: ring at (0.585, 0.60, -0.03) from the eye, turned -44 degrees about z so that its front faces the eye.
- The eye looks down on it there by about 16 degrees. So the lower edge of a hood or roof must stand at least 2.5 cm higher than the flame's tip, or it hides the tip; and a post behind the flame gives the lean something to be measured against.
- Three drafts are made: `make/look_lantern.py`, `pictures/look_lantern.png`.

## `hammer`

Nobody has described it. It must be believable for four jobs, with one head:

| Job | Time | What it needs |
|---|---|---|
| Strike a pin, a hook | 0.5 s, the blow lands at the end | a heavy square face |
| Cut a holding rope with one blow | 0.5 s | an edge on the other side |
| Lever a plank up | 2 s | a thin end or a claw that goes under a plank |
| Drive a wedge into stone | 3 s, unbroken blows | the face again |

- "Weapon-grade feel: weight, impact, and sound" was the first wish for it.
- Three drafts are made: `make/look_hammer.py`, `pictures/look_hammer.png`. What they taught: a blade that stands along the handle reads as an axe, and "You never hold a weapon"; a blade set across reads as a tool. Face and edge worn bright (`iron_bright`), the rest dark.
- Handle 36 to 40 cm, oval, thicker at its end so that it cannot slip, dark where the hand sits. A thong through the end can hang it on the wrist when the hand must be free (proposal).
- It lies in the left hand, face toward the front.

## `wedge`

- Closes a sobbing nest: driven into the cracked stone by 3 s of blows, costs one plank. So: split from a deck plank, fresh pale wood (`wood_new`) on the cut sides, one old gray side (`wood_deck`).
- About 42 cm long, thick end 12 x 14 cm with a crushed, fibrous head. The thin end points to +y.
- Proposal: it stays in the stone after the wave, so that one sees what was done.
- **Picked on 2026-12-24 (Sonlm: "Take your pick"): c, with the crack c.** They are `wedge` (`make/look_wedge.py -- c`) and `nest_crack` (`make/nests.py`) now. In the town's landing it goes straight down instead (`nest_slab`, sheet 1). The three ideas, each with its crack: a: a wedge with a bundled, beaten head, driven into the lowest of a row of old wedge holes; b: a wedge with an iron ring, in a star of cracks; c: a broad wedge under a patch where the dark skin of the stone has flaked off. All 43 cm long; heads 16 x 9, 10 x 16 and 21 x 8 cm, for a plank is 8 cm thick. The game drives it 25 cm along +y: the thin end goes from 2 cm before the wall to 23 cm behind it, at x 0.00, z 0.82 (a, b) or 0.77 (c). `nest_crack` fills the hole of the far pier's block over the nest.

## `lantern_pole`

- One for each section, on a side beam: six are always there, seen in a row. They are part of the bridge; the player does not build them. It holds a lantern over the middle of the section, 2.5 m from each edge.
- It stays when the trapdoor drops and when the swing-beam sweeps, and falls only with its section. So its foot stands on the beam alone, touches no plank, and the whole post stays outside x 2.25. Up to the deck's top it has only the slot between planks 4 and 5: y -0.06 to 0.06 in its own file.
- `hang_point` is an empty at the hook, 2.3 m above the deck in the contract: a hung lantern ends 1.94 m up, over the warden's head, and is in easy reach (the hands reach 2 m from the eye; 3.6 m would be the limit).
- A 2.4 m arm needs a brace. Three ideas were drawn first: `make/look_pole.py`, `pictures/look_pole.png`.
- Made (a, b, c): `make/lantern_pole.py`, three real dead trees, bent over the way, hewn at the foot and held by an iron strap on the outer side of the beam. Each has a rope loop, and `hang_point` is where the lantern's wire lies in it, 2.39 m up. On the bridge from the town: a, c, b, a, c, b, so that no two neighbours are alike.
- From the walking eye the arm must not hide the way ahead: thin, above 2.3 m.
