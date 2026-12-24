# 9. Effects

What moves in the air. All of it is made by our own fluid solver (`make/fx_fluid.py`), nothing is painted and no outside picture is in it. The files lie in `out/fx/`, about 14 MB: for each effect one picture for how thick it is, two for the light from six sides, one for how it moves from picture to picture. `fx.json` holds every number, `fx.gd` is a draft for Godot that reads them.

| Effect | When | How it looks |
|---|---|---|
| `swirl` | 8 s over the section that a Diver has picked | the fog turns, 6.2 m wide, clockwise seen from below. After photographs of an aeroplane's trailing vortex and Leonardo's drawings of a deluge |
| `dust_fall` | from the joints around a nest, while it sobs | loose clumps with gaps, single crumbs. The first try read as water: even, unbroken and shining is water, uneven with pauses is dust |
| `dust_burst` | once, when a nest, a section or a trapdoor goes | 1.5 s. It comes low and wide out of the wall, falls on the planks and rolls out over them. Twice as wide as high |
| `smoke` | over each chimney of the town | goes out when the house goes dark |
| `fog_card`, `fog_noise` | beside and under the bridge | banks 6 m wide; the noise is for real fog, should the game use it |
| `footfall`, `cue_glow` | "Cues everywhere": signs for players who cannot hear | pale outlines on rope and planks, a pale mark where a foot falls. The only things on this bridge that shine by themselves, together with the next row |
| `cue_halo` | "Cues everywhere", while a shut lantern leans toward a cry | a pale, soft drop of 30 cm, drawn out toward the cry. The bare seams of the shut lantern cannot be seen from 3 m or more |

- Nothing gets brighter or darker faster than 3 times a second. The largest step from one picture to the next in the swirl is a quarter of one brightness level.
- One effect again: `make/fx.py <name>`, then `make/fx_facts.py`, which writes the numbers. `make/look_night.py -- fx:d` shows them at night.
- The dust stays faint on purpose; its `white` in `make/fx_facts.py` makes it stronger.
- `dust_burst` swells from inside: a push outward alone does nothing in air that cannot be pressed together. Its light is drawn for a lantern in the right hand; light from the left does not move its shadows.
- Not perfect yet: the smoke is fainter and more upright than a real chimney's; on the low setting the dust falls from one corner only; 0.25 s after the break the burst is still a tight clump; from 15 m one sees that a shut lantern leans, but hardly which way; the burst of a section and of a trapdoor has not been tried with the planks gone.
