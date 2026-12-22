"""Paints what make/look_finish.py kept, into work/finish_<scene>_<style>.png, and lays the board pictures/look_finish.jpg.

    uv run --no-project --with numpy --with pillow python <folder>/make/paint_finish.py deck plain rich ink both
    ... paint_finish.py tools ...      ... paint_finish.py dead ...      then: ... paint_finish.py board
"""
import sys, math, json, time, pathlib
import numpy as np
from PIL import Image
K = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(K / "tools"))
import surface
if sys.argv[1:] == ["board"]:
    sheet = Image.new("RGB", (4 * 906 - 6, 3 * 512 - 6))
    for y, place in enumerate(("tools", "deck", "dead")):
        for x, style in enumerate(("plain", "rich", "ink", "both")):
            sheet.paste(Image.open(K / "work" / ("finish_%s_%s.png" % (place, style))).convert("RGB").resize((900, 506), Image.LANCZOS), (906 * x, 512 * y))
    sheet.save(K / "pictures" / "look_finish.jpg", quality=88, subsampling=0)
    sys.exit()
scene, styles = sys.argv[1], sys.argv[2:]
DRAFT = 'draft' in styles; styles = [s for s in styles if s != 'draft']; STEP = 2 if DRAFT else 1
z = np.load(K / "work" / ("_finish_%s.npz" % scene))
entries = json.load(open(K / "assets.json", encoding="utf-8"))["materials"]
colours = {}
for name, e in entries.items():
    c = surface.tint(e["color"])
    colours[name] = c + (0.0)
PIX = (2 * math.tan(math.radians(18.5)) / 1350 if scene == "tools" else 2 * math.tan(math.radians(37.5)) / 2160) * STEP
def passes(pre):
    keys = [k for k in z.files if k.startswith(pre) and (pre or not k.startswith("hand_")) and "pane" not in k]
    return {k[len(pre):]: z[k] if k.endswith("turns") else z[k][::STEP, ::STEP] for k in keys if k[len(pre):] in ("colour", "normal", "place", "uv", "local", "tangent", "mask", "hit", "through", "turns")}
feet, eye = z["feet"], z["eye"]
world = [(feet + [0, 0, 1.15], 4.1620307, 1.6, 0.5), (np.array([0.0, -3.1, 2.9]), 8.603488, 4.0, 1.0)]
if 'flame' in z.files:
    world.append((z['flame'], 1.6, 0.42, 0.8))
for style in styles:
    t = time.time()
    p = passes("")
    image = surface.finish(p, style, colours, eye, world, surface.AMBIENT, PIX, per=2 // STEP)
    small = image if DRAFT else image.reshape(image.shape[0] // 2, 2, image.shape[1] // 2, 2, 3).mean((1, 3))
    Image.fromarray((surface.display(small) * 255 + .5).astype(np.uint8)).save(K / "work" / ("finish_%s_%s.png" % (scene, style)))
    print(scene, style, "%.0f s" % (time.time() - t))
