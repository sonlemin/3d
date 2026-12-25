"""How far away does one see the dead under each sky? Measured in the pictures of `make/weather.py -- seen:<sky>`.

    uv run --no-project --with numpy --with pillow python tools/how_far.py [sky ...]        writes work/weather/how_far.json and says it

Five of the dead stand 4, 8, 13, 19 and 26 metres away. The same picture is drawn once with them and once without, and a third one says where they are.
A figure counts as seen when more than a tenth of it (11 %) is lighter or darker than what is behind it by 6 of 255 steps or more. The two numbers were
set by eye, on cut-outs of night, full moon and storm: this is where a figure can only just be made out. It is a measure of pictures, not of the game.
"""
import json
import pathlib
import sys

import numpy as np
from PIL import Image

W = pathlib.Path(__file__).resolve().parent.parent / "work" / "weather"
FAR, STEP, SHARE = (4, 8, 13, 19, 26), 6, 0.11


def picture(name):
    return np.asarray(Image.open(W / name).convert("RGB")).astype(np.float32)


where = picture("seen_where.png")[..., 0]
skies = sys.argv[1:] or sorted(f.name[5:-9] for f in W.glob("seen_*_with.png") if (W / f.name.replace("_with", "_without")).exists())
found = {}
for sky in skies:
    gap = np.abs((picture("seen_%s_with.png" % sky) - picture("seen_%s_without.png" % sky)) @ np.array((0.30, 0.59, 0.11), np.float32))
    rows = []
    for k, metres in enumerate(FAR):
        body = np.abs(where - (k + 1) * 0.15 * 255) < 8
        if body.sum() < 30:
            rows.append((metres, 0, 0.0))
            continue
        differs = gap[body]
        rows.append((metres, round(float((differs >= STEP).mean()), 3), round(float(np.percentile(differs, 80)), 1)))
    seen = [m for m, share, _ in rows if share >= SHARE]
    found[sky] = {"rows": rows, "as far as": max(seen) if seen else 0}
    print("%-8s seen as far as %2d m   " % (sky, found[sky]["as far as"]) + "  ".join("%d m: %3.0f %% (%.0f)" % (m, s * 100, d) for m, s, d in rows))
(W / "how_far.json").write_text(json.dumps(found, indent=1) + "\n")
