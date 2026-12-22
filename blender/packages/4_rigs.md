# 4. The rigs

The two traps are the heart of the game, and the documents give them rules and seconds but no shape. Three mechanisms of each are drawn, ready, moving and spent: `make/look_trapdoor.py`, `make/look_swingbeam.py`, and the pictures of the same names. Sonlm picks; then the entries in `assets.json` are changed to fit, and only then are they modelled.

Rules both share:
- One rig on a section, sections 1 to 5. Nothing on it moves by itself.
- The warden works it from the next section toward the town, at the edge, within 2 m of the eye: about 1.2 m from the feet at deck level. So everything that is struck, cut or hauled sits at the town-side edge.
- The rig answers within 0.3 s of the blow.
- It is made ready again from the same edge. So after it was sprung, something has to lead back to the warden's feet: a line tied beside the pin, or an end within reach. Sprung parts that hang 5 m away with nothing tied to them cannot be hauled.
- Whoever sees a screenshot lit by one lantern must be able to say "that is a trap".
- A hung lantern and its pole survive both rigs.

## `trap_pin`

The trapdoor: "Knock out the pin and a section's planks drop with everything on them."

- It is the section's own planks, a pin and two ropes. It works with 8, 7, 6, 5 or 4 planks at their usual places and loses one for good at every drop. Hauled up again by the right hand in 6 s, by a thin line that stays tied to the pin's housing (three pale loops beside the pin say "pull here").
- After the drop the section is open: only side beams, posts and ropes are left to see.
- **What can fall that fast.** A plank half a metre wide that tips about its long edge hangs straight down after 0.34 s. A single flap of 5 m needs 1.08 s. So only planks that tip one by one obey the rule of 0.3 s.
- Or the planks simply fall, all at once, and ropes catch them: what stood on them has lost its floor in the same moment. That is ideas B and C.
- A plank of 5 m cannot fall between two side beams that stand 4.5 m apart. So in all three ideas the trap's planks are sawn off 30 cm shorter at each end and lie on the rig instead of the beams. The black slit this leaves along both rails says "trap" from afar.
- `trap_pin` holds only the pin and its housing. The rest of the picked idea (shorter planks, ropes, slats) needs entries of its own in `assets.json`.
- The `pin` is the part that flies: a fat wooden or iron peg with a bright, beaten head, standing 10 to 20 cm out of the deck line, so that it is seen from 1.6 m up and struck from above.
- It is narrow there: the slot is 12.5 cm wide and half of it belongs to the next section, which falls on its own. So nothing goes beyond y -0.03 of the file, and below the deck's top there is only y -0.03 to 0.03.
- The rest of `trap_pin` (housing, rope ends) stays.
- Ready and spent must look different: pin standing, or an empty hole and slack rope.

## `swing_beam`

"Cut its rope and a hung timber sweeps one section, knocking off whatever is at the rail or on the deck."

- Costs four planks and two ropes; hangs on the left or the right rail, which must be standing. Sweeps the whole section in 1.5 s: everything on the deck, everyone who edges along the side beams, every hook on both rails. Hung up again by the right hand in 10 s, with one rope.
- After the sweep the section can be walked, so the timber must end somewhere out of the way.
- **What the sums say:**

| Idea | What works | What does not |
|---|---|---|
| A timber as long as the section lies along the rail and is dragged across the deck by a stone that drops under the bridge | sweeps all of the deck; a stone a little lighter than the timber gives just these 1.5 s; the abyss has room for the stone | low: hooks on the far rail are only shaken off by the blow against its posts |
| A boom hinged at a corner post swings round like a gate | the easiest to understand; passes a pole on the other side | even 4.8 m long it reaches only 74 % of the deck; afterwards its end is 5 m from the warden, so a line has to lead back |
| A pendulum on long ropes | looks like the words "a hung timber sweeps" | a half swing of 1.5 s needs ropes of 2.24 m, so two posts of 3 m or more; cuts through the pole's arm |

- None of the three hangs from the rail, as the GDD has it ("The beam hangs from it"). The rail is 1 m high, so a beam that hangs from it swings less than 1 m to the side, on a deck of 5 m. Tell Sonlm that each pick changes the GDD.
- `holding_rope` is a part of its own: it is cut, vanishes, and a new one is hung for one rope.
- Proposal: the dragged timber: four planks on edge (50 cm high) bound into one heavy beam with rope bands, in two loops on the rail posts; the holding rope runs to the town-side edge, thick, taut and pale, over a scarred chopping block, so that the place for the blow is clear.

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
