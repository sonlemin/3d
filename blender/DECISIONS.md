# Look decisions

Only Sonlm picks. What stands under "Claude would take" is an idea of 2026-12-23, not a decision. Write the pick and the date into the last column, and as `"picked"` into the asset's entry in `assets.json`.

## Drawn: pictures are ready to pick from

| Question | Picture in `pictures/` | Ideas | Claude would take, and why | Pick |
|---|---|---|---|---|
| Finish: the surface of all models. Sonlm on the flat colours, 2026-12-23: "It looks very basic" | `look_finish.jpg` (columns: as now, A, B, C) | A real surfaces (grain, rust, worn edges, cloth); B ink lines on the flat colours; C both | C: the lines are the woodcut the GDD asks for, the surface under them keeps bright parts from looking empty. In a test with two missing planks (3.9 and 5.8 m ahead) the holes stand out in A, B and C about as well as now or better. A was also looked at in Godot, on four real models. The ink itself is drawn by the game and is decided in epic 7, story 1 | **C** (Sonlm, 2026-12-23: "i will take C in blender") |
| House style | `look_span.png` | Old mountain carpentry: hewn timber, pegs, laid rope, dry stone. Not drawn: ship's rigging; stone causeway patched with timber | The drawn one: its flat cuts give the ink clean lines | open |
| Lantern | `look_lantern.png` | A the house; B the miner's lamp; C oil on top | A: flat sides give clean ink lines, and a small lit house echoes the town's windows. C shows the oil level best: one looks right down onto it | open |
| Hammer | `look_hammer.png` | A hammer and axe; B hammer and broad blade; C the wooden block with a claw | B: A reads as an axe, and the game says "You never hold a weapon". B still cuts, levers and strikes. C has no edge to cut a rope with yet | open |
| Hook | `look_hook.png` | A three claws; B bones; C the bridge's own nail, bent | B: by lantern light at 2 m dark iron nearly vanishes, pale bone does not. Its blow then needs the sound of bone, not of iron (nothing is recorded yet) | open |
| Trapdoor | `look_trapdoor.png` | A the blind; B the hanging row; C the rope ladder | C: its pale ropes say "trap" before the drop; after it the gap is open and one thin line leads back to the warden, to haul the floor up. After A drops, it still looks like a deck | open |
| Swing-beam | `look_swingbeam.png` | A the dragged beam; B the turning beam; C the swinging beam | A: the only one that leaves the way free afterwards. Each of the three changes the GDD, where the beam hangs from the rail: the rail is 1 m high, so such a beam cannot reach across 5 m | open |
| Lantern pole | `look_pole.png` | A post and arm; B the bent branch; C the crane | B: nearly everything else on the bridge is straight, so a bent pole is found at once; six of A in a row look like gallows. B needs two or three letters, or the six look copied | open |
| Town | `look_town.png` | A the slope; B the street; C four houses | C: the windows are the score, and three to a house, set in a triangle, can be counted at a glance | open |
| Gate | `look_gate.png` | A the barn; B stone posts; C the arch | C: stone says home, wood says bridge. From section 6 a straight beam hides the lower half of four windows, the arch hides none. At its sides it is 2.45 m high, enough for everyone | open |
| The dead (Grappler, Diver, hatchling) | `look_dead.png` | A still in their work clothes; B bare and thin; C wrapped for burial | A: one sees at once that they were people, and sad ones, which is what the game wants to say later. Its coats can open in the dive and swing in the fall. C has the best single Diver, and a mix is possible | open |

## Built before you picked

So that the scene could move, these were built in full on the idea Claude would take: **gate C, town C, the dead A** (`"stand_in"` in `assets.json`). In pictures and films also: lantern A, hook B, three bent branches for pole B (`make/look_branches.py`), and one plain hand in a coat's sleeve for the warden (`make/look_hand.py`), which is no idea for the arms yet. That is not your pick. If you take another letter, the model is built again; the bones, the clips and the tools stay.

## Not drawn yet

| Question | Ideas, the proposal first | Pick |
|---|---|---|
| The warden's arms | Rolled sleeves, bare work-worn forearms | open |
| Lantern while that hand works | Hangs by its bail over the wrist; on the belt; set down | open |
| Which forearm carries the ink? | The left | open |
| Do the hands show crossing a gap, climbing back, edging and being knocked down? | Yes, as a second round of `arms`; the documents say nothing of the hands there | open |
| Is a circling Diver ever seen? | No, only heard (the architecture gives it a body when it dives; the GDD says "circling overhead") | open |
| Where does a Diver land when a lantern hangs over the middle of its section? | Half a metre beside it: in the middle it would go through the lantern (seen while making the film's third shot) | open |
| Does the one who keeps coming back look different? | No: only its tune tells | open |
| How does the one whose name is called pass, and how do the rest sink back at dawn? | none yet | open |
| The nest's crack | none yet | open |
| Does the wedge stay in the stone? | Yes: the stone stays closed and shows what was done | open |
| What carries the warden where planks are missing? (DW-46; Sonlm on the gray box: "like i am walking on air") | Thin joists from side beam to side beam that go with the last plank, for an empty section cannot be stood on; a rope to hold; nothing | open |
| How thick and pale is the rail rope? (DW-83, story 2.9) | 8 cm, three pale strands, as in `look_span.png` | open |
| Has the gate doors? | No: an open gate that has to be defended | open |
| How does the ally reach the slate? The strokes are 1.1 to 1.9 m from their feet | Not shown: a gesture, and the stroke is there; two steps; a long stick | open |
| Ally, bell, flask | none yet | open |
