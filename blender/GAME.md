# What the game has to do for these models

Nothing of this is built. It is for epic 7, after gate 2. Every line is a proposal that a model here already counts on.

| Model | What the game does with it |
|---|---|
| all | Loads `out/<name>.glb`. Blender's axes are turned by the export: x stays, up is up, Blender's +y is the game's -z. Gives each surface the game's own material by the material's name |
| `glass` | See-through. A StandardMaterial3D with alpha, drawn last |
| dressed models | If the finish has real surfaces (A or C in `DECISIONS.md`): each .glb from `tools/dress.py` holds one material with three textures (colour, normal, roughness with metal). Godot's import has to make their small copies (mipmaps), or the grain flickers far away |
| finish C | The ink is drawn by the game: outlines from depth and normals, and the lines of `<name>_lines.exr` (or the grain in the UVs) that swell as the light fades. `tools/ink.py` is the rule book, worked out in Blender's shader nodes; `_inked()` in `tools/surface.py` is the same in Python. Decided in epic 7, story 1 |
| the dead | Colourless in warm light too, as the GDD asks: a shader whose `light()` takes the light's strength and not its colour. Tried in `tools/godot_look/main.gd` (`PALE`) |
| `oil` | Light shines through it (`backlight`), scaled in height from its foot |
| `seams`, `flame` | `seams` shown only when the lantern is shut; `flame` hidden then. Both lean toward the cry about their foot |
| `plank` | Letters a to f mixed, six real boards; every second one turned by half a turn. Two materials (the long sides are dark), so two surfaces each |
| `plank`, under a step | Each gives a few millimetres under whoever stands on it (`give()` in `make/film.py`). Keep it much smaller than the bow of a groaning section, which is a sign |
| `side_beam` | Local -x to the deck: the left row is turned by half a turn |
| `rail_rope` | Today the whole rope moves sideways as one stiff piece, through the posts. Better: tie its ends and bend it (sideways by sin(pi * u / 5), u is metres along the rope in the UVs, 0 to 5). Then it no longer passes through the posts' straps and pegs |
| `gap_rope` | The model is 48 cm longer than the gray rope: its ends lie under the neighbours' planks. If a neighbour's plank there is gone, staple and knot show |
| `tally_board` | One model for the gray slate, its frame and its legs |
| `chalk_stroke` | Where the gray strokes stand, 1 cm before the slate: its back then lies 3 mm in the stone. Letters a, b, c mixed; the letter that comes twice stands on its head. The fifth stroke: one of the three, turned by 60 degrees, 1.3 times as long |
| `name_timber` | New: the game draws nothing there yet. It lies at (0, 2.1875, -0.21) from the middle of a section, under plank 1, and falls with that section. Which section, which name and how the letters get there is open |
| `window_01` to `window_12`, `town` | Each lit window needs a small warm lamp 0.6 m before it (reach 4.5 m, energy 1.2, decay 1), or its house is a black shape with squares in it; it goes out with its window. Smoke stands over the chimneys of the four lit houses |
| `lantern_pole` | Letters a, b, c, so that no two neighbours are alike: sections 1 to 6 take a, c, b, a, c, b. The empty `hang_point` is where a lantern's wire lies in the rope loop: put the lantern there by its own origin |
| `lantern_pole` with a hung lantern | Falls with its section, the lantern still on it and still burning: the light sinks into the dark and shows what falls with it (`bait()` in `make/film.py`). Its lamp fades out after about 1.2 s |
| `hatchling`: a nest opens | `burst` starts behind the wall and ends 1.0 m before it, so the root stands 1.0 m out from the wall's face from the start. It needs a dark opening 60 cm wide, 0.5 to 1.2 m up. The block over the nest in the far pier begins 28 cm higher than that: lift the body so much at first and let it down during the leap (`nest()` in `make/film.py`) |
| the dead on a side beam | Every rail post stands on that beam. Whoever crawls or edges along it has to be swung inward at each post, by the game |
| fog over a section, dust from a pier | Both are cards with a shader, not particles. The fog: three flat discs, one over the other, 1.5 to 2.9 m wide each way, seen from below; the lowest turns once in 5 s (`swirl()` in `tools/ink.py`, `Shot.swirl()` in `make/film.py`). A ring of upright bands was tried first and looked like a jar. The dust: threads that run down 3 m in 2.2 s (`trickle()`). Sizes and speeds are those of `cue_views.gd` |
| `cliff_town`, `cliff_far`, `far_crest`, `old_bridge`, `ridge`, `town_yard` | New: the game draws nothing there yet. They need a dim fog behind them, thin and even, that is black below the deck, or they are black on black |
| the warden's hands | A weak warm light from above, besides the flame: with the flame alone the back of the hand is gray, and the living have to look warm |
| `window_01` to `window_12` | Switched off in that order; the next one flickers low after the first of two hatchlings |
| `grappler`, `diver`, `hatchling` | The GDD's test asks that a Grappler is recognised 4 m away. The carried lantern ends just there: pale skin has 39 of 255 left, a coat 17 (at 3.5 m: 100 and 54). So the ink's outline has to carry it, or the lantern reaches 50 cm further |
| `arms` | Two animation players, one for each arm; what the hands hold hangs on `grip.L` and `grip.R` |
| clips | Names that end in `-loop` repeat by themselves, and Godot drops that ending when it loads the file: `walk-loop` is called `walk` there (tried in 4.7.2). `lantern_hang` backwards is taking it. A wrong ring plays the walks at 1.5 times the speed |
