# What the game has to do for these models

Nothing of this is built. It is for epic 7, after gate 2. Every line is a proposal that a model here already counts on.

| Model | What the game does with it |
|---|---|
| all | Loads `out/<name>.glb`. Blender's axes are turned by the export: x stays, up is up, Blender's +y is the game's -z. Gives each surface the game's own material by the material's name |
| `glass` | See-through. A StandardMaterial3D with alpha, drawn last |
| `oil` | Light shines through it (`backlight`), scaled in height from its foot |
| `seams`, `flame` | `seams` shown only when the lantern is shut; `flame` hidden then. Both lean toward the cry about their foot |
| `plank` | Letters a, b, c mixed; every second one turned by half a turn |
| `side_beam` | Local -x to the deck: the left row is turned by half a turn |
| `rail_rope` | Today the whole rope moves sideways as one stiff piece, through the posts. Better: tie its ends and bend it (sideways by sin(pi * u / 5), u is metres along the rope in the UVs, 0 to 5). Then it no longer passes through the posts' pegs, and lashings round the posts can be added |
| `gap_rope` | The model is 24 cm longer than the gray rope: its ends lie under the neighbours' planks. If a neighbour's plank there is gone, the staple shows |
| `tally_board` | One model for the gray slate, its frame and its legs |
| `chalk_stroke` | Where the gray strokes stand, 1 cm before the slate: its back then lies 3 mm in the stone. Letters a, b, c mixed. The fifth stroke: one of the three, turned by 60 degrees, 1.3 times as long |
| `name_timber` | New: the game draws nothing there yet. It lies at (0, 2.1875, -0.21) from the middle of a section, under plank 1, and falls with that section. Which section, which name and how the letters get there is open |
| `window_01` to `window_12` | Switched off in that order; the next one flickers low after the first of two hatchlings |
| `arms` | Two animation players, one for each arm; what the hands hold hangs on `grip.L` and `grip.R` |
| clips | Names that end in `-loop` repeat. `lantern_hang` backwards is taking it. A wrong ring plays the walks at 1.5 times the speed |
