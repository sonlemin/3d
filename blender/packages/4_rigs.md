# 4. The rigs

The two traps are the heart of the game, and the documents give them rules and seconds but no shape. Sonlm picked on 2026-12-24 ("Pick C"; GD-78 and GD-79 in the decision log): **the strung planks** and **the hung log**. Both are made, with their moves and their surface: `make/trapdoor.py`, `make/swing_beam.py`. At night: `pictures/night_trapdoor_done.jpg`, `pictures/night_swing_beam_done.jpg`. In use, with the dead on them: the shots `drop` and `log` in `make/film.py`.

Each was picked from three ideas, and each of the six works like a machine that people really built. They stand ready and used in `make/look_trapdoor.py` and `make/look_swingbeam.py`; what they share is in `make/real_traps.py`, plain films of how they go off in `make/traps_move.py`. The tables at the end of this sheet compare them.

Rules both share:
- One rig on a section, sections 1 to 5. Nothing on it moves by itself.
- The warden works it from the next section toward the town, at the edge, within 2 m of the eye: about 1.2 m from the feet at deck level. So everything that is struck, cut or hauled sits at the town-side edge.
- The rig answers within 0.3 s of the blow.
- It is made ready again from the same edge. So after it was sprung, something has to lead back to the warden's feet: a line tied beside the pin, or an end within reach. Sprung parts that hang 5 m away with nothing tied to them cannot be hauled.
- Whoever sees a screenshot lit by one lantern must be able to say "that is a trap".
- A hung lantern and its pole survive both rigs.
- Second 0 of `drop_*` and `sweep` is the blow, the last picture of the hands' `hammer_strike`. The hands haul in pulls of 0.75 s (pull k: the rope comes in from 0.75k + 0.10 to 0.75k + 0.50 s; eight pulls for the trapdoor, thirteen for the log; the last one locks 0.25 s before the end), and the rigs' own clips are made to that beat.

**One sign for everything that is struck** (since 2026-12-31, `make/strike_head.py`): a stout head of pale beaten ash with a band of madder-red wool below it. The trapdoor's pin, the swing-beam's peg, the practice pin and the wedge carry it. Red stands nowhere else on the bridge. The pale round head carries the sign for whoever sees no red. **Weak:** 8 m away it does not tell the trap from the deck, and near the eye the wool is a flat band.

## `trapdoor`

"Knock out the pin and a section's planks drop with everything on them."

- **How it works.** After the needle dams of the 19th century: a river closed with loose planks that all go at once. The planks only lie, with both ends on half-round logs that want to turn. An upright lever holds each log, and one toggle joins the ropes of both levers, in the open slot at the warden's feet. The blow drives the toggle out: the levers swing in, the logs turn, and the whole floor falls flat. Two ropes run through all planks; they are tied at the far edge, so the planks end up hanging from there like a ladder, and the ropes' other ends lead back to the warden.
- **It is the section's own planks.** Eight parts, `plank_1` (at the far end) to `plank_8` (at the warden's feet), named by the game's places. The game hides the ones that are gone. It works with 8, 7, 6, 5 or 4 planks and loses one for good at every drop, always the next in the game's own order (3, 7, 5, 1, 8, 2, 6, 4): those five are old boards with cracks along the grain, and split when the ropes jerk tight.
- **Clips.** `ready`: nine still pictures, picture n is the trap with n planks. `drop_n`, 3 s: n planks before the blow. `haul_n`, 6 s: n planks left. Each begins exactly where the one before it ends.
- A plank of 5 m cannot fall between two side beams that stand 4.5 m apart. So the trap's planks are 30 cm shorter at each end. The black slit this leaves along both rails says "trap" from afar.
- **What can fall that fast.** What falls freely has dropped 0.44 m after 0.3 s. Here the levers have to turn first: measured on the finished clips, the planks have sunk 0.27 m (four planks) to 0.31 m (eight) after 0.3 s, all nearly flat. The rule asks for 0.25 m.
- After the drop the section is open: nobody can stand there, and only along the side beams can one get past. The black hole is the largest of the three ideas (65 % of the lower half of the picture).
- The `pin` is what is struck: its head stands 20 cm above the deck between two long rope eyes, so that it is seen from 1.6 m up. Driven, it drops 14.5 cm, falls over the sill and hangs out of sight. It is narrow there: the slot is 12.5 cm wide and half of it belongs to the next section, which falls on its own. The eyes reach y -0.045 of the file, the hanging pin about y 0.15. The section's boards are dark with tar and their ends limed white, so that it is told from the deck.
- **Where the game cheats.** In reality one person would need about a minute at a windlass to haul it up, not 6 s.

- **The two haul ropes** lie coiled on the last plank while the trap is ready, and lead back to the warden's feet after the drop. The hands' `rope_haul` pulls to the same beat.
- **Building it again:** `python make/trapdoor.py -- still`, the finish, then `-- finished`; when only a movement changed, `-- moves:work/scanned/trapdoor.glb`. The first lines of the script say it in order.
- **Numbers:** 17,440 triangles, 227 bones. Where one clip follows another nothing jumps (0.013 mm at most). In the film's test the Grappler loses the floor 0.5 s after the blow, the Diver 0.7 s, and the ropes jerk tight at 1.1 s.
- **Weak:** two iron dogs hold the ropes at the end of a haul, and nobody is seen putting them in. The clips go from eight planks down to three.

## `swing_beam`

"Cut its rope and a hung timber sweeps one section, knocking off whatever is at the rail or on the deck."

- **How it works.** After the battering ram of the Irish evictions, photographed in 1888: a log on two ropes in a frame of rough poles, held up at one side. Its own weight carries it across; two light poles hang under it, for legs and for whoever crawls. Two check ropes stop it at the far rail, and two wooden dogs on that side's legs keep it there, so that the section can be walked again.
- Costs four planks and two ropes; hangs at the left or the right rail, which must be there. The file is the one that waits at the warden's left; for the right the game mirrors it (scale x -1). Sweeps the whole section: everything on the deck, everyone who edges along the side beams, every hook on both rails.
- **It cannot hang from the rail,** as the GDD has it ("The beam hangs from it"): the rail is 1 m high, so such a beam swings less than 1 m to the side, on a deck of 5 m. So it stands in a frame of its own (GD-79).
- **Nothing is cut** (since 2026-12-31). One peg in a bored oak block on the near post holds the eyes of both ropes; a blow drives it down, and the eyes come free. `holding_rope` is the peg now; the name stayed. In the clip `rehang` it rises again by itself: nobody is seen putting it in.
- **Clips.** `sweep`, 2.5 s: the log is over the middle at 0.91 s, farthest right (1.94 m) at 1.54 s, and rests at x 1.81, kept by the dogs. `rehang`, 10 s: the dogs turn up and the log swings back over the deck by itself (0.24 to 2.07 s, at up to 3.7 m/s); the tackle's hook flies to its loop (1.6 to 2.0 s); nine pulls of 0.75 s bring the log home (2.4 to 8.8 s); the two eyes are laid over the block and the peg comes up through them (to 9.6 s), a last pull makes all tight, the hook comes off (9.55 s). At 10.0 s everything stands exactly as `sweep` begins
- A lantern pole on the same section stays: its foot is at x 2.31 and beyond, half way along. The log passes it by 16.9, 9.5 and 4.6 cm (poles a, b, c).
- **What it does to people** was tried with limp gray figures: of 30 standing and 30 crawling it throws off 25 and 25. With their weight slowing it, one at a time, 15 and 14 of 20; three close together stop it. In the game the rule decides who falls, not this test.
- Its frame is 4.2 m high and stays in the view: one finds it again against the fog.

- **The tackle** stands folded beside the near rail post: two small wooden blocks with hooks and seven parts of rope between them, as sailors haul with. One end of its rope hangs free; the hands' `rope_haul` pulls to the same beat and covers it.
- **One question for the game:** in the first two seconds of `rehang` the log crosses the deck once more, slower than in `sweep`. What does it do to whoever stands there? The rules do not say.
- **If the hold is broken off:** play `rehang` backwards, three times as fast, and hide `holding_rope` at its start.
- **Numbers:** 14,298 triangles, 110 bones. Between rest, `sweep`, `rehang` and rest nothing jumps. In a few pictures a moving rope cuts 3 to 5 cm into wood.
- **Weak:** hook, dogs and new ropes move without a hand in sight. One tackle at the near end would in truth pull the log askew, and the last pulls (5 to 7 kN) are too heavy for one person.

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
- **The blank one:** one planed, honoured board among rough ones, with a shallow sunk field for the letters. Made: `make/name_timber.py`.
- **With a name:** `make/letters.py -- "<NAME>" <number>` cuts any name into it, stroke by stroke with a knife's V, as carpenters cut theirs into beams (after one of 1595). `name_timber_1` is an example with an invented name. Capitals of 11.5 cm; a long name gets narrower, down to 62 %: "NGUYỄN THỊ HỒNG PHƯỢNG" fits at 75 %. Every accent of the European and the Vietnamese alphabet is there, but not Ł, Ø, Æ and ß. The strokes are heavier than real ones, to be read from 1.6 m. The six names are still to be written. A file carries the section's number, never the name.

## `dust`

- Chips and grit that fall from a pier while a nest sobs in it, for 40 s: from the far pier's wall top, 2.2 s down to the deck. Sonlm found the gray cubes of 10 cm hard to see or understand.
- Three flat, sharp chips of stone up to 18 cm (`stone_dust`, the game's own paler gray), all different, that catch the light on one large face when they turn. In the file they stand on edge. Made (a, b, c): `make/dust.py`.

## The ideas that were not taken

The trapdoor. Claude would have taken C too: the whole floor goes in the same moment with everybody on it and leaves the blackest hole, and the two ropes that were paid for are the two ropes one sees.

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

The swing-beam. C is the only one that hangs and swings, as its name says, so one understands it before it moves. It keeps the rule's 1.5 s, and its frame stands out against the fog. A is the surest: nobody stops it.

| | A, the wall on wheels | B, the spiked log | C, the hung log |
|---|---|---|---|
| Made after | the gate stopper of a Chinese army book of 1044: a wall with blades on wheels, pushed into a broken gate | a spiked log with a wheel at each end, let down from a town's wall on ropes (the same book) | the battering ram of the Irish evictions, photographed in 1888: a log on two ropes in a frame of rough poles |
| What moves it | two stones, 120 kg together, that fall 2.5 m outside the right beam and drag it | its own weight: down one bowed way and up the other. The ways are Claude's own | its own weight, on ropes of 3.2 m; two light poles hang under it, for legs and for whoever crawls |
| Across the deck in | 1.5 s | 1.8 s | 1.5 s, at rest after 1.7 s |
| Of 30 standing and 30 crawling figures it throws off | 30 and 29 | 24 and 5: it rolls over whoever lies low | 25 and 25; one or the other stays hanging over the log, as in the film |
| The same with their weight slowing it: 20 and 20, one at a time | 20 and 19 | not tried | 15 and 14 |
| 10 and 10, three at once | 10 and 10 | not tried | 2 and 3: three people stop it |
| While it waits, it hides of the left edge, where the dead climb up | nearly all (91 to 100 %) | 6 to 20 % of the deck's edge (93 % from the place where one cuts), and at the rail's height nearly all | 0 to 15 % of the deck's edge; at the rail's height 20 to 84 %, depending on where one stands |
| Made ready again in 10 s by one person | no (330 W); with half the stones yes, but then it needs 2.0 s across | yes (100 W) | not with bare hands: once the dogs are lifted it swings back by itself for the greater part, the rest is 185 W for 8 s, but the ropes pull with up to 4.2 kN. It needs a tackle; the finished one has seven parts of rope |
| Rests | at the right rail | in a seat at the right rail | at the right rail, kept by two wooden dogs on the right legs |
| Wood in it (four planks: 0.80 m³) | 0.32 m³ | 0.59 m³ | 0.86 m³, the frame with it |
| Weak | iron points in a wall: a machine of war. Not a beam, and it does not swing | the most warlike of the three. The two ways lie across the deck at both ends: one has to step over them | three people close together would stop it; two pairs of poles, 4.2 m high, stay in the view at both ends of the section |
