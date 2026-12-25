# 8. Sky, weather and light

Sonlm on 2026-12-24: "What about creating more models and environment like rain, fog, smog, thunder, lightning, mist, cloud (volumetric or something), shadow and light, sun, moon, half moon, sunlight, moonlight, rainbow". Everything on this sheet is a proposal of that day. **Which skies the game has is Sonlm's to say.** Until then the game's night stays as it is: cloud, near-black, only lamps.

Thirteen skies are made, all in finish C, all over the same bridge: `make/weather.py`, their settings in `make/weather.json`.

| Sky | Where its light comes from | What moves |
|---|---|---|
| `dusk` | the last red behind the town | mist |
| `night` | only the lamps (the night of `make/night.py`) | mist, flames |
| `pale` | the whole sky, gray, no sun yet | mist |
| `dawn` | the sun behind the far pier | the sun comes up |
| `rainbow` | the sun behind the warden's back | the last rain |
| `half`, `full` | the moon beyond the far pier | clouds go past the moon |
| `sea` | the moon, on mist up to the planks | the mist |
| `rain` | only the lamps, and again in the wet planks | rain, splashes, drips from the gate's arch |
| `storm` | light in the clouds, a bolt behind the ridge | rain, two strokes |
| `fog`, `smog` | the lamps, with a glow round each | the fog itself |
| `snow` | the sky, and the lamps on white planks | flakes in three depths |

## What the documents fix

- "The world is near-black, lit only by lanterns and soft fog. The living are warm, the dead are colorless, and the abyss is true black."
- The night runs dusk, night, and at the last wave "the sky pales"; at dawn all cries stop. So `dusk`, `night`, `pale` and `dawn` have a place in the one-night game already. For all others: "Anything outside the one-night game has to earn its way in."
- After the one-night game the plan has weather at its heart. Brainstorm of 2026-11-12, idea 80: "The gorge has seasons (fog, swell, wind), and each one shifts where the threats come from", "Weather is the wave designer; the same bridge plays differently across the year." So `fog` is made for the Fog Season ("the fog makes your ears matter more than your eyes"), `rain` and `sea` fit the Swell Season ("wet timber won't burn, but it rots faster"), `storm` the Wind Season ("The last season takes away your most reliable sense, because the wind bends sound"). Moon, snow, smog and rainbow stand in no plan yet. Only the Fog Season is outlined in the GDD; the other two are "later, if it lands".
- No flash over the whole picture, and nothing flickers faster than three times a second. So the storm's light swells and dies slowly, and two strokes are never less than a second apart.
- The view never shakes or bobs, not for thunder either.
- **The ear comes first.** The warden hears the dead before seeing them. A sky that shows them far off changes the game; rain and thunder lie over the quiet cries.
- Every fog has a low setting, and flat pictures instead of real fog on weak graphics cards.

## How far one sees the dead

`make/weather.py -- seen:<sky>` puts five of the dead 4, 8, 13, 19 and 26 m before the warden and draws the bridge with and without them. `tools/how_far.py` says how far they can still be made out:

| Sky | Just seen as far as |
|---|---|
| `rain` | 4 m |
| `night` | 8 m |
| `half` | 13 m |
| `fog` | 13 m |
| `smog` | 13 m |
| `snow` | 13 m |
| `full` | 19 m |
| `sea` | 19 m |
| `storm` | 19 m |
| `dusk` | 26 m |
| `pale` | 26 m |
| `dawn` | 26 m |
| `rainbow` | 26 m |

These are pictures from Blender. The game has its own fog and its own screen: measure there again before a rule is built on it.

## How it is made

- **Far light** (`tools/ink.py`, `Night.sun`): one light for moon, sun or bolt, with real shadows, turned to the place where the picture of the sky has it. A second, soft light comes from the whole sky and is weaker under roofs and beams. In Godot: one `DirectionalLight3D` with shadows, and ambient light.
- **Sky** (`tools/heaven.py`): photographed skies of Poly Haven (true brightness, CC0), moved into the night's colours, or clouds that are calculated and can drift and boil. The moon is cut out of plates that Claude Mellan engraved in 1635, so that it has the hand of a woodcut. In Godot: a sky shader.
- **Fog** (`tools/fog.py`): real fog with depth for `fog` and `smog`; the lamps shine into it. The ground mist of all the other skies is the one of `make/night.py`. In Godot: volumetric fog for the strong setting, leaves with soft pictures for the weak one.
- **What falls** (`tools/fall.py`): rain as straight strokes, as Hiroshige drew it, warm where a lamp stands behind it; splashes where it lands; snow as torn clumps. In Godot: `GPUParticles3D`.
- **Wet and snowed on** (`tools/ink.py`): the same models, no second set. Wet wood is darker and mirrors the lamps; snow lies where a face looks up and nothing hangs over it.
- **Bolt**: cut out of a photograph (`tools/plates.py`).
- **Sound** (`tools/cut_sky.py`): thunder, rain and dawn birds recorded in national parks of the USA (public domain).

What it costs the graphics card in the game is not measured. Known to be dear: real fog, shadows of the far light over a bridge full of ropes, mirrors on wet planks.

After a fresh clone the photographs are not there. One command brings them (0.5 GB): `uv run --no-project --with numpy --with pillow --with scipy python tools/fresh.py do skies`.

## Traps

- One sky for each run of Blender: it does not give the memory back, and two of them do not fit into 16 GB.
- Moon, sun and bolt stand beyond the far pier. Seen toward the town ("home") one has only their light.
- A lantern's own frame must not throw shadows into real fog: its glow goes out (`lamp_shadows`).
- Snowflakes with four corners look like confetti. They have seven, uneven.

## As game files

`out/sky/` holds all thirteen skies for Godot, 17.4 MB: `tools/sky_bake.py` and `make/sky_files.py` make them from the same settings as the pictures. Tried in Godot 4.7.2: light, moon, rainbow and shadows stand where the pictures have them (`pictures/skies_in_godot.jpg`).

- High setting: fog with a body, moving clouds, water on the planks. Low setting: plain fog, still clouds, a third of the drops and flakes, dry planks, snow that lies.
- How far one sees the dead in Godot stands in `sky.json` for each sky. Measure it again in the game, with its own lamps and hands, before a rule is built on it.
- How fast it runs on a real graphics card is not known: it was only drawn by software here. Dear are the real fog, the second drawing of wet or snowy models, and the far light's shadows.
- After a hard change from one sky to another the fog keeps the last light for a moment.
