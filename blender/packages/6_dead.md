# 6. The dead

What is known is what they do. Their bodies are Sonlm's pick: height, build, face, clothes, how changed they are.

- **Letter D is the newest proposal: built on real statues,** `make/grappler_d.py`, `make/diver_d.py`, `make/hatchling_d.py`, with bones and with all their clips. Four stone mourners of 1404 to 1445 gave the cloth, MakeHuman's open body the hands and feet. The hoods are empty and black. What is written under "Letter D" for each of them below is about these.
- Ideas A, B and C came first: three families, each with all three kinds, because the three outlines must differ from each other before they differ in detail: `make/look_dead.py`, `pictures/look_dead.png`. They are still figures in one pose. Idea A was then built in full: `make/grappler.py`, `make/diver.py`, `make/hatchling.py`. Their clips are the ones that the figures of letter D play, fitted to the new bodies by `figure.like()`: so do not throw them away.

What the drafts taught:

- A coat, a hood and two hands say "a person" fastest; bare bodies and bandages say "eerie" first.
- At 4 m only what is pale is left of a figure (next table), so the tall Diver needs something pale at its shoulders. That is what `dead_linen` is for.
- Bare bodies have no cloth that could stream in the dive or swing in the fall.
- `make/look_dead.py` holds a way to make such bodies by script: `Clay`, limbs and lumps on a grid that melt together, with folds cut by a gouge. For the final model use it in the rest pose, then `figure.skeleton` and `figure.hang`.

What holds for all:

- They were people once, and they want to get home to the town, not to hurt the warden. "Eerie at first, heavy once the warden knows who they were." No gore, no fangs, no jump scare. (No gore is a proposal; the documents never mention any.)
- Colourless: only `dead_skin`, `dead_linen`, `dead_cloth`, `dead_dark`. Nothing glows, not even eyes: in the dark they are heard, never seen.
- They are seen by one lantern, mostly 1 to 4 m away, and 4 m is where its light ends. What reads there is the pale: head, shoulders, hands. What reads against the lit deck is the dark: legs and hem. So light above, dark below. Calculated for a front that faces the warden, brightness of 255:

  | Material | 1 m | 2 m | 3 m | 3.5 m | 4 m |
  |---|---|---|---|---|---|
  | `dead_skin` | 242 | 199 | 145 | 100 | 39 |
  | `dead_linen` | 193 | 158 | 115 | 79 | 29 |
  | `dead_cloth` | 137 | 112 | 80 | 54 | 17 |
  | `dead_dark` | 74 | 59 | 40 | 25 | 5 |

- At 4 m a figure is about 300 pixels high and a hand 35 (1080p). Three or four large shapes, one odd detail. No faces that need to be read.
- Up to 18 at once in the last wave (6 Grapplers, 3 Divers, 8 hatchlings, one who keeps coming back). Same bones for all where possible (`figure.skeleton`), so moves can be shared.
- Nothing kills them: they fall. A fall in the light is the reward for a well-sprung trap, so `fall-loop` is worth as much care as the walk. There are two other ways to go: the one whose name is called "passes in peace", and at dawn those still on the span "sink back below" (next lines).
- **Variants** (`make/crowd.py <name>`; the bones of letter D, whose clips they borrow): so that eighteen on one bridge are not one coat copied. `grappler_e`: peaked hood, coat tied with a cloth, a coil of rope slung round, left arm bare. `grappler_f`: one pale cloth over head and shoulders, dark coat, longer at its left. `diver_e`: hood drawn far over, short mantle, a wide torn veil instead of the tail, hem in strips. `hatchling_e`: dark, slantwise folds, a cloth over the head. `hatchling_f`: paler, ringed hood, bare arms, two tails. `hatchling_g`: peaked hood, short cloak, a pale bundle roped to its back. After the same mourners, and after Riemenschneider's Saint Jerome.
- Not perfect yet in the variants: `diver_e`'s veil stands up for a moment after the landing, its hand goes 4 cm into the cloth in the walk; `hatchling_e`'s hand 3 cm into the cloak; `hatchling_f`'s thigh shows through the cloak in `burst_up`; `grappler_e` is the palest at 4 m. In the light it is the shared pose that looks copied, not the coat.
- `pass` (5.7 s, only the Grapplers of letter D) stands up, `sink` (3.2 s, all three kinds) lies down: never swap them. **`pass`**: it stops, straightens, back first and head last, the hands open, one goes to the chest, it looks to the town; then nobody is in the coat any more, and the coat falls empty. The fall of coat and hood is a real cloth simulation, kept in seven shape keys. **`sink`**: they turn the hood away, kneel, lay the forehead on the planks and run through between two of them. Both are proposals. `make/farewell.py`; after a photograph series of 1887, El Greco's nobleman with his hand on his chest, and clothes that lie on a floor.
- Not perfect yet in these: in the last 0.3 s of `sink` the cloth lies in scraps on both planks; while the Grappler kneels its wide collar gapes black beside the hood; the fallen coat is thicker than a real one.
- When a name is called, all of them stop where they are for 20 s: walking, hanging, edging, in mid-shove. Any frame may be held that long, so none may look broken.
- Given by the GDD: walking speeds, haul 6 s, drop 1 s, recovery 2 s, crossing times. All other lengths are proposals, also the 0.5 s of `land`: the GDD only says that the landing weighs five times as much for 0.5 s.
- The game will move them. Every loop plays on the spot; the planted foot goes back at the walking speed. `haul`, `burst` and `take_off` do travel: `haul` starts under the deck and ends at the origin. A wrong ring of the bell makes them walk half as fast again: the clip is simply played faster.
- In every loop the left foot lands at the start and the right foot at the middle, because the game hangs footsteps on them.

Clips meet like this, so that nothing jumps: `hang-loop` leads to `haul`, `haul` ends in the first pose of `walk-loop`; `slip` ends in `hang-loop`; `shove` starts and ends in `walk-loop`; `dive-loop` leads to `land`, `land` to `recover`, `recover` to `walk-loop`; `burst` and `burst_up` end in `run-loop`; `sink` and `pass` start in the first pose of the walk or the run.

## `grappler`

Comes from below: throws a hook over a rail, hauls itself up in 6 s, walks for the town. "Straining rope" is its sound. 23 in a night, the one the player learns first.

- Proposal for the outline: bent forward like its own hook, a head that hangs lower than the shoulders, arms down to the knees, thick forearms, big hands. About 1.6 m tall as it stands. Clothes torn off at the knee, so the legs are free to climb.
- `walk-loop`, 1.2 m/s: heavy, hands swinging late, as if it still pulled on something.
- `haul`, 6 s, from below the deck to standing. The boxes in the strip are the rail's rope (1.0 m up), the deck and the side beam under its edge: the rope hangs right over the beam's outer face, so below the deck there is only air to stand on. Beats: three long pulls on the line, hand over hand (to 2.3 s); a hand slaps on to the planks (2.8), the hood comes up over the edge and looks (3.0), the other hand (3.4); it presses itself up, a foot beside the hand (4.2); in **under** the rope on hands and feet; it rises in the last second, the head last.
- It goes in under the rope and not over it: a leg over a rope 1.0 m up needs hips higher than a stooped figure has, hands on the planks are what the lantern shows first, and the same clip then also serves where no rail is left and the hook has bitten into the deck's edge.
- `slip`, when its hook is struck: drops half a metre, jerks to a stop on the line, both hands locked. Then it hauls again from the start.
- `hang-loop`: hangs by both hands, turning a little.
- `cross-loop`: along a line over a gap; 5 m in 12 s, so 67 cm for each loop. Hand over hand, legs dragging behind.
- `edge-loop`: sideways along a side beam, to its own left; 5 m in 12 s, so 50 cm for each loop of 1.2 s (a longer loop would need steps wider than its legs). It faces the bridge, leans back from the rope and hangs by both hands. Played backwards it goes to its right. If the rope was stripped there is nothing to hold: open.
- `shove`: one arm sweeps the warden aside without looking at them.
- `fall-loop`: arms still reaching for the rope that is gone; turns slowly over.
- **Letter D** (`make/grappler_d.py`, 6,962 triangles, 32 bones, all eight clips): coat and sleeves of the mourner 1940.129, the hood of 1958.66. Where the statue holds a book before itself, folds of two other mourners are set in. The statue's own stoop, 41 degrees, is its rest pose. Its thighs are painted black, so that nothing pale shows through the coat in a long stride.
- Not perfect yet in letter D: in `haul` the left forearm goes some 6 cm through the side beam, seen only from outside; in `edge-loop` the fingertips are 2 cm in the beam; from behind the hood is a rather plain dome.
- The one who keeps coming back is a Grappler with a tune. Whether it looks different is open; the documents say that only its tune and a swaying rope show it.

## `diver`

Comes from above: circles unseen and shrieks for 8 s, drops onto a section in 1 s, lands hard enough to break a weak one, gets up, walks for the town. Three at most.

- Proposal for the outline: tall and narrow, about 2 m, everything pointing down: long neck, narrow shoulders, a cloak of rags that hangs like folded wings. In the dive the cloak opens: the only moment when it is wide.
- "A section collapsing under a Diver" is one of the three moments that must work in a ten-second clip.
- `dive-loop`: head first, arms back along the body, rags streaming up. Seen from below and from the side, against black, lit from under.
- `land`, 0.5 s: feet and one hand strike together; the whole body folds over them; the rags fall down last.
- `recover`, 2 s: stays folded for the first half, then unfolds from the back, the head last. This is the moment when the warden can spring a trap: it must read as "not yet up".
- `take_off`: folds and is pulled upward by the shoulders, feet last. It happens when it is stranded beyond a gap.
- `walk-loop`, 1.0 m/s: small, stiff steps, head thrown back, looking up where it came from.
- `edge-loop`: 5 m in 12 s, 50 cm for each loop of 1.2 s, like the Grappler.
- Whether anyone ever sees it circle is open. The GDD says "8 s circling overhead"; the architecture gives it a body only when it dives (AD-8).
- Built on idea A (`make/diver.py`, 6980 triangles, 32 bones, all eight clips): a man with long hair who holds his coat shut with both hands. In the dive the coat opens into two wings on each side; he strikes with his feet and the right hand, and the cloth comes down last.
- Not perfect yet: in `shove` the coat's front edge cuts 4 cm into the left leg for 0.3 s (dark on dark, seen only from his left); in `fall-loop` the cape folds sharply at the shoulders; the hair moves as one piece. Two bones for each strip of the coat are few: fast folds show a crease.
- For the next figure in a long coat take `Drape` and `Skirt` from `make/diver.py` rather than `Hems` in `tools/moves.py`: they know a slit in front and a vent behind, the ground, wind that changes during a clip, and a leg that steps sideways.
- The check looks only at the ends of a clip for hands in the planks. Look at every frame of `recover` and `shove` yourself: a hand was 6 cm under the deck there, and the check said PASS.
- **Made again on 2026-12-31** (`make/diver_d.py`; 9,928 triangles, 40 bones, the same clips): a hooded figure whose torn cloth hangs from its arms like folded wings. In the dive they open into a bird's stoop, head first. `diver_e` is a second one, torn differently. **Weak:** the first 0.2 s of the landing are a heap of cloth, exactly from the side the dive is a thin line, and at 8 m the walker is faint. The next line is about the figure before it.
- **Letter D** (`make/diver_d.py`, 6,934 triangles, 32 bones, all eight clips): robe and hood of the mourner 1958.66, with folds of 1958.67 and 1940.128 where its arms were. In `walk-loop` it holds its hands as the statue does. The robe is hollow, lined dark, slit in front and behind, and opens to two wings in the dive. The legs are bare to below the knee and the cloth above them is torn: that is ours, not the statue's.
- The long tail of its hood hangs down its back, flies in the dive, and lies along its back while it is folded (`"back"` in the air of a clip). Without that it hung before the hood like a trunk.
- Its bones are not all those of the first Diver: `robe1_1` to `robe5_2`, `tail1_1`, `tail1_2`, `bag.L`, `bag.R` stand where `coat`, `cape` and `hair` were. Clips cannot be swapped between the two files.
- Not perfect yet in letter D: in `edge-loop` the hands are 4 cm inside the rope's box; when it crouches the left thigh comes out of the robe's side with a hard edge, and in the walk the left leg cuts the coat; small dark creases at the right cuff, the armholes and the tail's root; seen from the front the wings in the dive are a narrow V.

## `hatchling`

Four at a time break out of a nest in a pier and run for the town: 3 m/s, 10 s from end to end. "Small, fast." Eight at most.

- Proposal for the outline: a low bundle, 65 to 75 cm high, all cloth and long pale hands. It runs on feet and hands. **No child's body and no child's face.**
- `run-loop` has two gallops a second and a half: very low, the back nearly level, the hands reach far ahead.
- `burst`: comes out of a crack folded small, both hands first, and opens as it lands.
- `burst_up`, 0.8 s, letter D only: the same out of the hole in the town's landing: hands on the rim, hood between them, one knee over, off.
- `edge-loop`: along the beam on all fours, head first (its beam runs ahead of it, not beside it), twice as quick as the others: 5 m in 6 s, 67 cm for each loop.
- `fall-loop`: a ball of cloth, two hands out of it.
- Four side by side must not look copied: the game starts each at another moment of the loop. If the budget allows, a second one with another bundle.
- Built on idea A (`make/hatchling.py`, 3490 triangles, 24 bones, all five clips): a coat with a hood, a pale face that is no child's, two long hands. `burst`: the hands clap on to the stone, face and shoulders work through, a long dive, the legs last.
- What the game has to know: it shoves in passing, so it keeps running at 3 m/s all through `shove`, whose leap is a little longer and higher than the gallop's (11 cm). `burst` needs a hole 60 cm wide, from 0.5 to 1.2 m up, with the wall's face 1.0 m behind the clip's origin; the spare block "N" of the far pier only begins at 0.775 m. On the side beam every rail post stands in its way: the game has to swing the body inward at each post, no clip can.
- In a gallop the feet do not fall as in a walk: left foot at 0, right foot at 0.07, left hand at 0.53, right hand at 0.67 of the loop. Hang the sounds on these.
- Not perfect yet: the face is coarse; the hood looks like an egg from the side; in `shove` the shoulder rises to a peak and the clip starts with a jerk; a dark trouser panel shows at the hip; the run skims more than it leaps.
- For another low figure in a coat take `Drape` from `make/hatchling.py`: `Hems` in `tools/moves.py` only knows cloth on an upright body.
- **Letter D** (`make/hatchling_d.py`, 3,468 triangles, 24 bones, all five clips): the cloak of the mourner 1940.128, hollowed from below until only its folds are left, the hood of 1958.66, the sleeves of 1940.129. Hands, feet and shins are a grown person's. There is no face at all: the hood is black. Its back half streams behind in the gallop, which leaps now instead of skimming.
- `shove` (new on 2026-12-24): the right arm opens wide to the side and swings in across its way, against the shins. Thrown straight ahead, as before, it was hidden behind its own hand for the one who is hit.
- `burst` comes out of a hole half a metre up, but the block over the nest begins 28 cm higher. So whoever starts the clip carries the figure that much higher and lets it down during the leap: `nest()` in `make/film.py` does it.
- Not perfect yet in letter D: a narrow black gap between hood and cloak at the right shoulder; in `shove` the cloak crumples for two or three frames where the shoulder comes forward; in `fall-loop` two bumps in the folds on the left; in one frame of `burst` the feet are 1 to 3 cm in the sill.
