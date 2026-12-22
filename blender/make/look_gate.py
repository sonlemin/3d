"""The look round for the gate: three ideas inside the box the game gives, and the board Sonlm picks from.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/look_gate.py -- gate_a
    ... -- gate_b      ... -- gate_c      side by side; when all three are done:      ... -- board

Pictures, not models: nothing goes to out/. The gate frames the first thing a new player sees. Its lamp can never be
shut or moved; it lights the landing and section 6. The windows behind it are idea C of `look_town.py`.
A  "The barn": hewn posts on stone feet, a heavy beam, curved braces in the corners, a lantern as large as a bucket.
B  "Stone posts": laid stone, a timber beam across, iron straps, a fire basket.
C  "The arch": wedge stones from pier to pier with a keystone, a lamp on an iron arm.
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
import kit
import look_span
import look_town
import numpy as np
import shape
from mathutils import Matrix, Vector

Y = -3.7                                # the middle of the posts
LAMP = Vector((0.0, Y + 0.6, 3.0))      # the game's light stands here


class Scene(look_town.Town):
    def __init__(self, town=True):
        self.stage = kit.Stage()
        look_span.Bridge(self.stage, {}, []).hide("Gate*")
        self.where, self.lit, self.count, self.chance, self.windows = self.stage.scene.collection, 12, 0, random.Random(8), []
        if town:
            look_town.gables(self)
        self.before = set(self.stage.scene.objects)

    def block(self, low, high, material="stone_gate", edge=(0.012, 0.030), lean=1.6, corners=0.5):
        self.add(shape.hewn((low[0], low[1] + Y, low[2]), (high[0], high[1] + Y, high[2]), self.chance, edge=edge, lean=lean, corners=corners), material)

    def timber(self, low, high):
        self.block(low, high, "wood_beam", (0.012, 0.028), (0.5, 0.5, 0.7))

    def rod(self, points, radius, material="iron", sides=6):
        self.add(shape.tube(shape.smooth([Vector((x, y + Y, z)) for x, y, z in points], 0.05), radius, sides), material)

    def pier(self, side, top):
        """Laid stone, 60 cm square: one, two or three stones in a course, the joints never over each other."""
        self.block((min(side * 2.53, side * 3.07), -0.27, 0.0), (max(side * 2.53, side * 3.07), 0.27, top), edge=(0.01, 0.02), lean=0.0)   # no light through the joints
        z, k, last = 0.0, 0, None
        while z < top - 0.05:
            high = min(self.chance.uniform(0.26, 0.42), top - z)
            if top - z - high < 0.16:
                high = top - z
            cut = self.chance.choice([c for c in (0.0, 0.22, 0.36, 0.44) if c != last])
            last = cut
            for a, b in ((0.0, cut), (cut, 0.6)) if cut else ((0.0, 0.6),):
                out = [self.chance.uniform(0.0, 0.022) for _ in range(4)]
                x = sorted((side * (2.5 + a), side * (2.5 + b)))
                self.block((x[0] + 0.004 + (out[0] if a == 0 else 0), -0.3 + out[1], z + 0.004), (x[1] - 0.004 - (out[2] if b == 0.6 else 0), 0.3 - out[3], z + high - 0.004), edge=(0.016, 0.040), lean=2.2)
            z, k = z + high, k + 1

    def strap(self, x, low, high, half):
        """An iron band round the beam at x."""
        self.add(shape.band(shape.outline(half, (high - low) / 2, 0.012), 0.010, -0.035, 0.035, "x"), "iron", Matrix.Translation((x, Y, (low + high) / 2)))

    def lantern(self, half, high, roof):
        """A square lamp with a roof, its flame at the game's light."""
        foot = LAMP.z - high * 0.42
        for z in (foot - 0.02, foot + high - 0.01):
            self.add(shape.prism(shape.outline(half + 0.018, half + 0.018, 0.012), z, z + 0.03), "iron", Matrix.Translation((LAMP.x, LAMP.y, 0)))
        for a in (-1, 1):
            for b in (-1, 1):
                self.add(shape.prism(shape.outline(0.011, 0.011), foot, foot + high), "iron", Matrix.Translation((LAMP.x + a * half, LAMP.y + b * half, 0)))
        self.add(shape.lathe([(half * 1.75, 0.0), (half * 1.70, 0.02), (0.03, roof), (0.0, roof + 0.02)], 4, start=0.5), "iron", Matrix.Translation((LAMP.x, LAMP.y, foot + high + 0.02)))
        self.flame(0.040, 0.15)

    def flame(self, wide, high):
        self.add(shape.lathe([(wide * 0.45, 0.0), (wide, high * 0.28), (wide * 0.72, high * 0.55), (wide * 0.25, high * 0.84), (0.0, high)], 8), "flame", Matrix.Translation((LAMP.x, LAMP.y, LAMP.z - high * 0.45)))


def barn(scene):
    for side in (-1.0, 1.0):
        scene.block(tuple(sorted((side * 2.5, side * 3.1))[:1]) + (-0.3, 0.0), tuple(sorted((side * 2.5, side * 3.1))[1:]) + (0.3, 0.42), edge=(0.03, 0.06), lean=3.0)
        x = sorted((side * 2.56, side * 3.02))
        scene.timber((x[0], -0.23, 0.40), (x[1], 0.23, 3.24))
        outer = [(2.60 - 1.42 * (1 - math.cos(a)), 1.62 + 1.62 * math.sin(a)) for a in (math.radians(90.0 * k / 9) for k in range(10))]
        inner = [(2.60 - 0.235 - 1.20 * (1 - math.cos(a)), 1.62 + 1.40 * math.sin(a)) for a in (math.radians(90.0 * k / 9) for k in range(10))]
        rings = [[Vector((side * a[0], Y - 0.085, a[1])), Vector((side * a[0], Y + 0.085, a[1])), Vector((side * b[0], Y + 0.085, b[1])), Vector((side * b[0], Y - 0.085, b[1]))] for a, b in zip(outer, inner)]
        scene.add(shape.solid(rings), "wood_beam")
        for at in ((side * 2.72, 1.98), (side * 1.42, 3.36), (side * 2.79, 3.42), (side * 2.79, 2.98)):   # pegs, their heads stand out
            scene.add(shape.cone(0.030, 0.024, 0.60, 6), "wood_beam", Matrix.Translation((at[0], Y - 0.30, at[1])) @ Matrix.Rotation(math.radians(-90.0), 4, "X"))
    scene.timber((-3.1, -0.21, 3.20), (3.1, 0.21, 3.60))
    scene.add(shape.prism([(-0.30, 3.585), (0.30, 3.585), (0.30, 3.615), (0.03, 3.70), (-0.03, 3.70), (-0.30, 3.615)], -3.08, 3.08, "x"), "wood_beam", Matrix.Translation((0, Y, 0)))   # a cap against the rain
    scene.timber((-0.055, 0.15, 3.30), (0.055, 0.72, 3.42))
    scene.rod([(0, 0.60, 3.32), (0, 0.60, 3.28), (0.0, 0.60, 3.23)], 0.011)
    scene.lantern(0.105, 0.24, 0.10)


def piers(scene):
    for side in (-1.0, 1.0):
        scene.pier(side, 3.06)
        x = sorted((side * 2.44, side * 3.1))
        scene.block((x[0], -0.3, 3.05), (x[1], 0.3, 3.22), edge=(0.02, 0.04))
    scene.timber((-3.1, -0.20, 3.215), (3.1, 0.20, 3.70))
    for x in (-2.62, -0.62, 0.62, 2.62):
        scene.strap(x, 3.215, 3.70, 0.20)
    scene.rod([(0, 0.20, 3.60), (0, 0.42, 3.62), (0, 0.60, 3.56), (0, 0.60, 3.44)], 0.017)
    scene.rod([(0, 0.20, 3.36), (0, 0.34, 3.42), (0, 0.44, 3.60)], 0.013)
    foot, top = LAMP.z - 0.13, LAMP.z + 0.10
    for z, r in ((foot, 0.085), (LAMP.z - 0.02, 0.125), (top, 0.150)):                                  # the basket: three rings and eight bars
        ring = [Vector((LAMP.x + r * math.cos(a), LAMP.y + r * math.sin(a), z)) for a in (math.tau * k / 16 for k in range(16))]
        scene.add(shape.tube(ring, 0.009, 6, closed=True), "iron")
    for a in (math.tau * k / 8 for k in range(8)):
        way = Vector((math.cos(a), math.sin(a), 0.0))
        scene.add(shape.tube([LAMP + way * 0.085 + Vector((0, 0, foot - LAMP.z)), LAMP + way * 0.125 + Vector((0, 0, -0.02)), LAMP + way * 0.155 + Vector((0, 0, top - LAMP.z + 0.03))], 0.007, 6), "iron")
    for a in (math.tau * k / 3 + 0.5 for k in range(3)):
        scene.add(shape.tube([LAMP + Vector((0.150 * math.cos(a), 0.150 * math.sin(a), 0.10)), LAMP + Vector((0, 0, 0.44))], 0.006, 6), "iron")
    for k in range(5):                                                                                 # wood in the fire
        a = 1.1 * k
        scene.add(shape.tube([LAMP + Vector((0.09 * math.cos(a), 0.09 * math.sin(a), -0.11)), LAMP + Vector((-0.07 * math.cos(a + 0.6), -0.07 * math.sin(a + 0.6), 0.03))], 0.020, 6), "wood_beam")
    scene.flame(0.075, 0.27)


def arch(scene):
    rise, crown = 0.75, 3.20
    radius = (2.5 ** 2 + rise ** 2) / (2 * rise)
    middle, reach, count = crown - radius, math.asin(2.5 / radius), 11
    for side in (-1.0, 1.0):
        scene.pier(side, 3.06)
        x = sorted((side * 2.46, side * 3.1))
        scene.block((x[0], -0.3, 3.05), (x[1], 0.3, 3.20), edge=(0.02, 0.04))
        scene.add(shape.lathe([(0.40, 0.0), (0.40, 0.03), (0.10, 0.27), (0.0, 0.29)], 4, start=0.5), "stone_gate", Matrix.Translation((side * 2.79, Y, 3.19)))
    for k in range(count):
        key = k == count // 2
        a, b = -reach + 2 * reach * k / count + 0.0012, -reach + 2 * reach * (k + 1) / count - 0.0012
        low, high = radius - (0.05 if key else scene.chance.uniform(0.0, 0.012)), radius + (0.50 if key else scene.chance.uniform(0.36, 0.42))
        thick = (0.29 if key else scene.chance.uniform(0.235, 0.26))
        points = [(low * math.sin(a), middle + low * math.cos(a)), (low * math.sin(b), middle + low * math.cos(b)), (high * math.sin(b), middle + high * math.cos(b)), (high * math.sin(a), middle + high * math.cos(a))]
        inner = [((x - sum(p[0] for p in points) / 4) * 0.93 + sum(p[0] for p in points) / 4, (z - sum(p[1] for p in points) / 4) * 0.93 + sum(p[1] for p in points) / 4) for x, z in points]
        scene.add(shape.solid([[Vector((x, Y + y, z)) for x, z in ring] for ring, y in ((inner, -thick), (points, -thick + 0.022), (points, thick - 0.022), (inner, thick))]), "stone_gate")
    scene.rod([(0, 0.24, 3.52), (0, 0.44, 3.58), (0, 0.60, 3.50), (0, 0.60, 3.30)], 0.015)
    scene.rod([(0, 0.24, 3.30), (0, 0.36, 3.36), (0, 0.46, 3.56)], 0.011)
    scene.rod([(0, 0.60, 3.31), (0, 0.60, 3.22)], 0.009)
    scene.lantern(0.080, 0.23, 0.11)


IDEAS = {"gate_a": barn, "gate_b": piers, "gate_c": arch}


def views(name):
    pictures = []
    for kind, feet, at, crop in (("far", (-0.8, 14.0), (0.0, -12.0, 2.6), (0.28, 0.18, 0.72, 0.62)), ("walk", (0.4, 4.6), (0.0, -3.7, 2.05), None), ("near", (-0.9, -0.9), (1.75, -3.7, 2.35), None), ("side", None, None, None), ("outline", None, None, None)):
        scene = Scene(town=kind in ("far", "walk", "near"))
        IDEAS[name](scene)
        bpy.context.view_layer.update()
        stage = scene.stage
        if kind == "side":
            stage.look((-5.4, 4.2, 3.6), (0.55, -3.0, 1.7), angle=math.radians(46.0))  # from the other side the tally board is seen on edge
            image, _p = kit._seen(stage, 1040, 585, lambda p: kit._clay(p, stage.eye, p["colour"]))
            pictures.append(kit._smaller(image, 4))
        elif kind == "outline":
            for item in scene.before:
                if item.type == "MESH":
                    item.hide_render = True
            stage.look((0.0, 9.0, 1.95), (0.0, Y, 1.95), flat_height=4.4)
            image = np.where(stage.buffers(1040, 585, ("wire",))["hit"][..., None], np.zeros(3), kit.linear(0.62))
            pictures.append(kit._smaller(image, 4))
        else:
            stage.look((feet[0], feet[1], kit.EYE_UP), at)
            whole = int(round(520 / (crop[2] - crop[0]))) if crop else 1040
            if crop:
                stage.window = crop
            image, _p = kit._seen(stage, whole, int(round(whole * 9 / 16)), lambda p: kit.game_light(p, stage.eye, (*feet, 0.0)))
            pictures.append(kit._smaller(image, 2 if crop else 4)[:292, :520])
    kit.column(name, pictures)


if __name__ == "__main__":
    for word in sys.argv[sys.argv.index("--") + 1:]:
        if word == "board":
            kit.board(list(IDEAS), "look_gate.png")
        else:
            views(word)
            print("column: %s is drawn" % word)
