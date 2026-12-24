# 4. The rigs

The two traps are the heart of the game, and the documents give them rules and seconds but no shape. Three mechanisms of each are built, ready and used: `make/look_trapdoor.py`, `make/look_swingbeam.py`; what they share is in `make/real_traps.py`. Each works like a machine that people really built. Which one stands at the head of the script and in `CREDITS.md`, and on the sheets `pictures/six_trapdoor_*.jpg` and `six_swingbeam_*.jpg` beside ours. At night: `pictures/night_trapdoor.jpg`, `night_swingbeam.jpg`. How they move, and what they do to whoever stands there: `make/traps_move.py` makes a plain film of 3 s of each; `-- count sweep_a` puts ten standing and ten crawling figures on a swing-beam's section, limp as dolls, and counts who goes over the edge (give or take one or two). The table below has thirty of each, at other places: ten are too few, the hung log threw off all of those ten. Sonlm picks; then the entries in `assets.json` are changed to fit, and the picked one is taken apart into the pieces that the game moves.

(The six of the first round, 2026-12-22, were made up by Claude: a blind, a hanging row, a rope ladder; a dragged, a turning and a swinging beam. Their sums told which real machines to look for.)

Rules both share:
- One rig on a section, sections 1 to 5. Nothing on it moves by itself.
- The warden works it from the next section toward the town, at the edge, within 2 m of the eye: about 1.2 m from the feet at deck level. So everything that is struck, cut or hauled sits at the town-side edge.
- The rig answers within 0.3 s of the blow.
- It is made ready again from the same edge. So after it was sprung, something has to lead back to the warden's feet: a line tied beside the pin, or an end within reach. Sprung parts that hang 5 m away with nothing tied to them cannot be hauled.
- Whoever sees a screenshot lit by one lantern must be able to say "that is a trap".
- A hung lantern and its pole survive both rigs.

## `trap_pin`

The trapdoor: "Knock out the pin and a section's planks drop with everything on them."

- It is the section's own planks, a pin and two ropes. It works with 8, 7, 6, 5 or 4 planks at their usual places and loses one for good at every drop. Hauled up again by the right hand in 6 s, by a line that stays tied beside the pin (pale loops say "pull here").
- After the drop the section is open: nobody can stand there, and only along the side beams can one get past.
- A plank of 5 m cannot fall between two side beams that stand 4.5 m apart. So in all three ideas the trap's planks are 30 cm shorter at each end. The black slit this leaves along both rails says "trap" from afar.
- **What can fall that fast.** A plank half a metre wide that tips round its own long edge hangs straight down after 0.34 s; what falls freely has dropped 0.44 m after 0.3 s; one flap of 5 m would need 1.08 s.

| | A, the tipping floor | B, the split floor | C, the strung planks |
|---|---|---|---|
| Made after | the dumping floors of malt kilns, which tip the dry malt through (US patents, 1887 to 1903) | wagons that drop their load (US patents, 1876 to 1906) | needle dams: a river closed with loose planks (a book of 1905) |
| What holds it | every plank turns on two iron pins, 15 cm out of its middle, so its own weight wants to tip it; one long pole ties the arms of all eight together, one peg stops the pole | the planks are sawn through in the middle and hang on strap hinges at both side beams; two long bearers under the free ends hang on ropes, and both ropes end in one slip hook | the planks only lie, with both ends on half-round logs that want to turn; an upright lever holds each log, and one toggle joins the ropes of both levers |
| The blow | the peg goes down | the bright ring flies off the hook | the toggle flies out |
| 0.3 s later | all planks stand on edge | the middle has sunk 0.65 m | all planks have dropped 0.25 m, still flat; the levers have to turn first |
| Of 10 standing and 10 crawling figures fall | 10 and 8: two crawling ones lay across the upright planks | 10 and 10 | 10 and 10 |
| At rest | the same | after 0.7 s the halves hang down both sides | the planks hang on their two ropes from the far edge |
| Made ready | haul the pole back with the tackle on the near post, drive the peg up from below | haul both bearers up by their ropes, hook them, ring on | haul on both ropes, turn the logs back, toggle in |
| Could one person do that in 6 s? | yes (170 W) | no: about 25 s with a winding shaft | no: about a minute at a windlass. The game would cheat |
| Does it look open afterwards? | near the feet yes; two sections away the planks on edge still look like a deck (39 % of the lower half of the picture is black) | yes (57 %) | yes, the most of the three (65 %) |
| Weak | the planks stay in the hole, 43 cm apart: the game needs a rule that nobody can step on them | the hook lies low and flat and does not fit into the box of `trap_pin` | the planks hang like a ladder under the far edge, where the dead climb |

- Claude would take C: the whole floor goes in the same moment with everybody on it and leaves the blackest hole, and the two ropes that were paid for are the two ropes one sees.
- `trap_pin` holds only the pin and its housing. The rest of the picked idea (shorter planks, ropes, levers or hinges) needs entries of its own in `assets.json`.
- The `pin` is the part that flies: a fat peg, ring or toggle with a bright, beaten head, 10 to 20 cm above the deck line, so that it is seen from 1.6 m up and struck from above.
- It is narrow there: the slot is 12.5 cm wide and half of it belongs to the next section, which falls on its own. So nothing goes beyond y -0.03 of the file, and below the deck's top there is only y -0.03 to 0.03.
- Ready and used must look different: pin standing, or an empty hole and slack rope.

## `swing_beam`

"Cut its rope and a hung timber sweeps one section, knocking off whatever is at the rail or on the deck."

- Costs four planks and two ropes; stands or hangs at the left or the right rail, which must be there. Sweeps the whole section in 1.5 s: everything on the deck, everyone who edges along the side beams, every hook on both rails. Made ready again by the right hand in 10 s, with one rope.
- After the sweep the section can be walked, so the timber must end somewhere out of the way.
- **It cannot hang from the rail,** as the GDD has it ("The beam hangs from it"): the rail is 1 m high, so such a beam swings less than 1 m to the side, on a deck of 5 m. Every one of the three changes that line of the GDD.
- All three are held the same way, and that part can stay whichever is picked: one rope from each end of the timber, both over one oak block on the head of the near rail post, scarred by the cuts of other nights. One blow cuts both. The ropes are pale, thick and taut, so the place for the blow is clear.

| | A, the wall on wheels | B, the spiked log | C, the hung log |
|---|---|---|---|
| Made after | the gate stopper of a Chinese army book of 1044: a wall with blades on wheels, pushed into a broken gate | a spiked log with a wheel at each end, let down from a town's wall on ropes (the same book) | the battering ram of the Irish evictions, photographed in 1888: a log on two ropes in a frame of rough poles |
| What moves it | two stones, 120 kg together, that fall 2.5 m outside the right beam and drag it | its own weight: down one bowed way and up the other. The ways are Claude's own | its own weight, on ropes of 3.2 m; two light poles hang under it, for legs and for whoever crawls |
| Across the deck in | 1.5 s | 1.8 s | 1.5 s, at rest after 1.7 s |
| Of 30 standing and 30 crawling figures it throws off | 30 and 29 | 24 and 5: it rolls over whoever lies low | 25 and 25; one or the other stays hanging over the log, as in the film |
| The same with their weight slowing it: 20 and 20, one at a time | 20 and 19 | not tried | 15 and 14 |
| 10 and 10, three at once | 10 and 10 | not tried | 2 and 3: three people stop it |
| While it waits, it hides of the left edge, where the dead climb up | nearly all (91 to 100 %) | 6 to 20 % of the deck's edge (93 % from the place where one cuts), and at the rail's height nearly all | 0 to 15 % of the deck's edge; at the rail's height 20 to 84 %, depending on where one stands |
| Made ready again in 10 s by one person | no (330 W); with half the stones yes, but then it needs 2.0 s across | yes (100 W) | not with bare hands: once the dogs are lifted it swings back by itself for the greater part, the rest is 185 W for 8 s, but the ropes pull with up to 4.2 kN. It needs a tackle of about ten to one, which is not built |
| Rests | at the right rail | in a seat at the right rail | at the right rail, kept by two wooden dogs on the right legs |
| Wood in it (four planks: 0.80 m³) | 0.32 m³ | 0.59 m³ | 0.86 m³, the frame with it |
| Weak | iron points in a wall: a machine of war. Not a beam, and it does not swing | the most warlike of the three. The two ways lie across the deck at both ends: one has to step over them | three people close together would stop it; two pairs of poles, 4.2 m high, stay in the view at both ends of the section |

- Claude would take C: it is the only one that hangs and swings, as its name says, so one understands it before it moves. It keeps the rule's 1.5 s, one sees the deck's edge under it, and its frame stands out against the fog, so one finds it again. A is the surest: nobody stops it. In the game the rule decides who falls, not this test; but if that is what counts, take A.
- `holding_rope` is a part of its own: it is cut, vanishes, and a new one is hung for one rope.
- A lantern pole on the same section stays: its foot is at x 2.31 and beyond, half way along. All six were tried against the three branches of the pole, ready and used, and touch none of them. The closest: the arms of the tipping floor with 1.2 cm, the hung log with 3.7 cm.

## `hook`, `hook_line`

- How a Grappler climbs. It lies over the rail rope, or bites into the deck's edge when no rail is left and tears a plank off. At most two on one rail. It carries the whole weight of the climber for 6 s.
- The warden stands over it, less than 2 m away, and strikes it: the climber slips and starts again. That works once; the hook stays.
- It must be seen in poor light from above: big for a hook, 36 to 42 cm with its shank, with a pale or bright inner edge where the rope runs.
- `hook_line` is one metre of its rope; the game will stretch it along z. Thin (3 to 4 cm) and pale like every rope: a dark one would vanish against the abyss. Two uneven strands and its way straight down tell it from the rail rope. Made: `make/hook_line.py`.
- Three drafts are made: `make/look_hook.py`, `pictures/look_hook.png`. What they taught: at 2 m by lantern light dark iron nearly vanishes against the abyss; pale bone does not.

## `name_timber`

- Somewhere under the planks of one section a name is carved. The game draws nothing there yet, so size and place are a proposal: 7 cm below plank 1, which sinks up to 6 cm when the deck groans.
- It may show only when four planks or fewer are left, so it lies under plank place 1, a strip from 6 to 56 cm from the section's far end, and never reaches into the slots beside it.
- Read by lantern light from less than 2 m, looking down. Letters of 12 cm are 42 pixels high there.
- **Leave it blank.** The six names are not written yet. Make the timber: one planed, honoured board among rough ones, with a shallow sunk field for the letters. The field of the one that is made holds nine letters of 12 cm in one line: whoever writes the names should know. Made: `make/name_timber.py`.

## `dust`

- Chips and grit that fall from a pier while a nest sobs in it, for 40 s: from the far pier's wall top, 2.2 s down to the deck. Sonlm found the gray cubes of 10 cm hard to see or understand.
- Three flat, sharp chips of stone up to 18 cm (`stone_dust`, the game's own paler gray), all different, that catch the light on one large face when they turn. In the file they stand on edge. Made (a, b, c): `make/dust.py`.
