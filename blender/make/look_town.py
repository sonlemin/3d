"""The look round for the town: three ways to set its twelve windows, and the board Sonlm picks from.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/look_town.py -- town_a
    ... -- town_b      ... -- town_c      side by side; when all three are done:      ... -- board

Pictures, not models: nothing goes to out/. The windows are the score: twelve at dusk, one goes dark for each of the
dead that gets through. The houses are almost black, so at night the town is what its windows draw. The gate's beam and
posts, still gray boxes, hide what lies between 4 and 8 m up and beside the opening (packages/2_landing.md, `town`).
All twelve must be seen from everywhere on the bridge; `seen` measures that, and without it there is no picture.
A  "The slope": houses climb a hill; windows of all sizes, scattered. Reads as a town at once, hardest to count.
B  "The street": house fronts stand one behind the other on both sides of a street that goes away from the gate.
C  "Four houses": four tall ones side by side, three windows each in a triangle: two houses are seen through the gate,
   one on each side above it. A house goes dark after three.
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
import bpy
import kit
import numpy as np
import shape
from mathutils import Matrix, Vector


class Town:
    def __init__(self, lit=12):
        self.stage = kit.Stage()
        self.boxes = kit._import(kit.REFERENCE / "graybox_bridge.glb")
        for item in self.boxes:  # the finished parts of the bridge are not needed here
            if item.name.startswith(("Town_", "House", "Window")):
                item.hide_render = True
        self.where, self.lit, self.count, self.chance = self.stage.scene.collection, lit, 0, random.Random(4)
        self.windows = []

    def add(self, made, material="town_dark", move=None):
        item = shape.put(self.where, made, "piece", material, move)
        return item

    def house(self, x, y, wide, deep, floor, eaves, ridge, front=True, chimney=0.0):
        """A house whose front stands at `y`. `front`: the gable looks at the bridge; else the long side of the roof."""
        if front:
            self.add(shape.prism([(x - wide / 2, floor), (x + wide / 2, floor), (x + wide / 2, eaves), (x, ridge), (x - wide / 2, eaves)], y - deep, y, "y"))
            for side in (-1, 1):  # the roof stands over the wall
                a, b = (x + side * (wide / 2 + 0.45), eaves - 0.45 * (ridge - eaves) / (wide / 2)), (x, ridge)
                self.add(shape.prism([a, b, (b[0], b[1] + 0.28), (a[0], a[1] + 0.28)], y - deep - 0.3, y + 0.55, "y"))
        else:
            self.add(shape.prism([(y - deep, floor), (y, floor), (y, eaves), (y - deep / 2, ridge), (y - deep, eaves)], x - wide / 2, x + wide / 2, "x"))
            a, b = (y + 0.6, eaves - 0.6 * (ridge - eaves) / (deep / 2)), (y - deep / 2, ridge)
            self.add(shape.prism([a, b, (b[0], b[1] + 0.28), (a[0], a[1] + 0.28)], x - wide / 2 - 0.4, x + wide / 2 + 0.4, "x"))
        if chimney:
            self.add(shape.prism(shape.outline(0.4, 0.4), eaves, ridge + 1.1), move=Matrix.Translation((x + chimney, y - deep * 0.4, 0.0)))

    def window(self, x, y, z, wide=0.9, high=1.3, bars=(1, 2), shutters=False):
        """One window whose middle is at (x, z) in a front at `y`. They go dark in the order they are made, last first."""
        self.count += 1
        self.windows.append((x, y, z, wide, high))
        if self.count > self.lit:
            return
        self.add(shape.prism(shape.outline(wide / 2, high / 2), 0.0, 0.05, "y"), "window_lit", Matrix.Translation((x, y, z)))
        for k in range(bars[0]):
            at = x - wide / 2 + wide * (k + 1) / (bars[0] + 1)
            self.add(shape.prism(shape.outline(0.045, high / 2 + 0.02), 0.03, 0.10, "y"), move=Matrix.Translation((at, y, z)))
        for k in range(bars[1]):
            at = z - high / 2 + high * (k + 1) / (bars[1] + 1)
            self.add(shape.prism(shape.outline(wide / 2 + 0.02, 0.040), 0.03, 0.095, "y"), move=Matrix.Translation((x, y, at)))
        self.add(shape.prism(shape.outline(wide / 2 + 0.16, 0.07), -0.02, 0.20, "y"), move=Matrix.Translation((x, y, z - high / 2 - 0.07)))
        if shutters:
            for side in (-1, 1):
                self.add(shape.prism(shape.outline(0.24, high / 2 + 0.04), 0.0, 0.09, "y"), move=Matrix.Translation((x + side * (wide / 2 + 0.25), y, z)))

    def seen(self, feet):
        """For each window the share of it that is seen from this place on the bridge: nothing stands before it."""
        for item in self.stage.scene.objects:
            item.hide_viewport = item.hide_render
        bpy.context.view_layer.update()
        eye, view, shares = Vector((feet[0], feet[1], kit.EYE_UP)), bpy.context.evaluated_depsgraph_get(), []
        for x, y, z, wide, high in self.windows:
            free = 0
            for i in range(25):
                to = Vector((x + wide * (i % 5 / 4.0 - 0.5) * 0.9, y + 0.05, z + high * (i // 5 / 4.0 - 0.5) * 0.9)) - eye
                hit, place, *_rest = self.stage.scene.ray_cast(view, eye, to.normalized())
                free += not hit or (place - eye).length > to.length - 0.3
            shares.append(free / 25.0)
        return shares


def slope(town):
    houses = [(-6.4, -25.0, 5.2, 7, -1, 3.4, 6.6, True, 1.2), (0.7, -24.0, 5.6, 7, -1, 3.9, 7.0, True, -1.4), (7.2, -25.5, 5.4, 7, -1, 3.2, 6.2, False, 1.0), (-2.9, -30.5, 5.0, 7, 2, 8.2, 11.4, True, 1.1),
              (3.9, -31.0, 5.2, 7, 2, 8.6, 11.9, True, -1.2), (-10.2, -31.0, 5.0, 7, 1, 7.4, 9.6, False, 1.4), (12.9, -31.5, 5.2, 7, 1, 8.0, 10.4, False, -1.3), (0.4, -37.0, 5.4, 7, 5, 12.0, 15.6, True, 1.2), (-7.0, -37.5, 5.4, 7, 5, 11.9, 14.4, False, -1.0), (7.6, -37.5, 5.2, 7, 5, 11.6, 14.8, True, 1.2)]
    for h in houses:
        town.house(*h)
    for w in ((0.0, -23.98, 1.5, .9, 1.3, (1, 2)), (2.1, -23.98, 1.5, .8, 1.1, (1, 1)), (0.9, -23.98, 3.45, .7, .9, (1, 1)), (-2.2, -30.48, 9.5, .9, 1.1, (1, 2)), (4.2, -30.98, 9.4, .8, 1.1, (1, 1)), (0.2, -36.98, 13.0, .7, 1.1, (1, 1)),
              (-6.6, -37.48, 10.6, .9, 1.1, (1, 2)), (8.0, -37.48, 12.2, .8, 1.2, (1, 1)), (9.1, -37.48, 10.65, .8, 1.1, (1, 1)), (-1.55, -23.98, 1.7, .55, .8, (0, 1)), (-4.0, -30.48, 9.2, .6, .9, (0, 1)), (1.7, -36.98, 11.3, .8, 1.2, (1, 2))):
        town.window(*w)


def street(town):
    fronts = [(20.5, 3.1, 11.4, 15.0), (26.5, 2.35, 10.2, 13.6), (33.0, 1.65, 9.0, 12.2), (40.0, 0.95, 7.6, 10.6)]
    for y, edge, eaves, ridge in fronts:
        for side in (-1, 1):
            wide = 6.0
            town.house(side * (edge + wide / 2), -y - (0.6 if side > 0 else 0.0), wide, 5.6, -1, eaves + 0.5 * side, ridge + 0.6 * side, True, 1.4 * side)
    order = [(0, -1, 2.3), (0, 1, 2.1), (1, -1, 2.5), (1, 1, 2.2), (2, -1, 2.4), (2, 1, 2.6), (3, -1, 2.3), (3, 1, 2.5)]
    town.window(-4.4, -20.48, 9.6, 0.9, 1.4, (1, 2), True)
    town.window(4.6, -21.08, 9.9, 0.9, 1.4, (1, 2), True)
    town.window(-6.6, -20.48, 9.6, 0.9, 1.4, (1, 2), True)
    town.window(6.8, -21.08, 9.9, 0.9, 1.4, (1, 2), True)
    for k, side, z in order:
        y, edge, _e, _r = fronts[k]
        wide = (0.62, 0.52, 0.46, 0.42)[k]
        town.window(side * (edge + wide / 2 + 0.12), -y - (0.6 if side > 0 else 0.0) + 0.02, z, wide, wide * 1.75, (0, 2))


def gables(town):
    places = [(-1.72, 1.0), (1.78, 1.0), (-7.4, 0.0), (7.6, 0.0)]
    for k, (x, _s) in enumerate(places):
        near = k < 2
        town.house(x, -24.0 - (0.0 if near else 1.0), 3.3 if near else 6.0, 8, -1, (9.6, 10.2, 8.6, 9.2)[k], (14.2, 14.9, 13.8, 14.4)[k], True, 0.9 * (1 if k % 2 else -1))
    for x in (-1.72, 1.78):
        town.window(x - 0.72, -23.98, 1.55, 0.85, 1.25, (1, 2))
        town.window(x + 0.72, -23.98, 1.55, 0.85, 1.25, (1, 2))
        town.window(x, -23.98, 3.25, 0.85, 1.15, (1, 2))
    for x in (-7.4, 7.6):
        town.window(x - 1.15, -24.98, 9.0, 0.95, 1.45, (1, 2), True)
        town.window(x + 1.15, -24.98, 9.0, 0.95, 1.45, (1, 2), True)
        town.window(x, -24.98, 11.6, 0.80, 1.10, (1, 1))


IDEAS = {"town_a": slope, "town_b": street, "town_c": gables}


def views(name):
    pictures = []
    for lit, feet, at, crop in ((12, (0.0, 8.0), (0.0, -12.0, 2.6), (0.2, 0.1, 0.8, 0.7)), (12, (-0.8, 16.0), (0.0, -12.0, 2.4), (0.3, 0.2, 0.7, 0.6)), (12, (0.5, 27.5), (0.0, -12.0, 2.2), (0.35, 0.25, 0.65, 0.55)), (4, (-0.8, 16.0), (0.0, -12.0, 2.4), (0.3, 0.2, 0.7, 0.6)), (12, None, None, None)):
        town = Town(lit)
        IDEAS[name](town)
        assert town.count == 12, (name, town.count)
        if feet is not None:
            shares = town.seen(feet)
            print("%s from %s: %d of 12 windows are seen, the worst %d %% of it: %s" % (name, feet, sum(s >= 0.6 for s in shares), 100 * min(shares), " ".join("%d" % (100 * s) for s in shares)))
            if min(shares) < 0.6:
                raise SystemExit("%s: a window cannot be seen from %s" % (name, feet))
        bpy.context.view_layer.update()
        stage = town.stage
        if feet is None:
            stage.look((-9.0, 9.0, 7.5), (0.2, -26.0, 5.6), angle=math.radians(34.0))
            image, _p = kit._seen(stage, 1040, 585, lambda p: kit._clay(p, stage.eye, np.where(p["colour"].max(-1, keepdims=True) >= 2.0, p["colour"], np.maximum(p["colour"], 0.10))))
            pictures.append(kit._smaller(image, 4))
            continue
        stage.look((feet[0], feet[1], kit.EYE_UP), at)
        whole = int(round(520 / (crop[2] - crop[0])))
        stage.window = crop
        image, _p = kit._seen(stage, whole, int(round(whole * 9 / 16)), lambda p: kit.game_light(p, stage.eye, (*feet, 0.0)))
        pictures.append(kit._smaller(image, 2)[:292, :520])
    kit.column(name, pictures)


if __name__ == "__main__":
    for word in sys.argv[sys.argv.index("--") + 1:]:
        if word == "board":
            kit.board(list(IDEAS), "look_town.png")
        else:
            views(word)
            print("column: %s is drawn" % word)
