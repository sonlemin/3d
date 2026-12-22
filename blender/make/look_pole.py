"""The look round for the lantern pole: three ideas, and the board Sonlm picks from.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/look_pole.py -- pole_a
    ... -- pole_b      ... -- pole_c      side by side; when all three are done:      ... -- board

Pictures, not models: nothing goes to out/. The pole stands on the right side beam and holds a lantern over the middle
of the section, 2.3 m above the deck. It touches no plank, because the planks of a trapdoor fall away under it. Each of the six
sections has one, so they are always seen in a row.
A  "The gallows": a hewn post and arm with a curved knee between them, pegged.
B  "Grown that way": one bent tree limb, its bark off, a cut-off fork as the hook.
C  "The derrick": a tall post at the corner of the section, a long thin arm, a stay rope from its top.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
import kit
import look_trapdoor
import numpy as np
import shape
from mathutils import Matrix, Vector

NEAR, FAR = look_trapdoor.NEAR, look_trapdoor.FAR
MIDDLE = (NEAR + FAR) / 2.0
HOOK = Vector((0.0, MIDDLE, 2.30))


class Scene(look_trapdoor.Scene):
    def __init__(self, lantern="lantern_a"):
        super().__init__(gone=())
        for item in kit._import(kit.OUT / (lantern + ".glb")):
            if item.name.split(".")[0] == "seams":
                item.hide_render = True
            if item.parent is None:
                item.matrix_world = Matrix.Translation(HOOK) @ Matrix.Rotation(math.radians(24.0), 4, "Z") @ item.matrix_world

    def iron_hook(self, top):
        points = [(0, 0, top), (0, 0, 0.055), (0.004, 0, 0.035), (0.022, 0, 0.005), (0.012, 0, -0.014), (-0.010, 0, -0.012), (-0.022, 0, 0.008)]
        self.rod([Vector(p) + HOOK for p in points], 0.0062, "iron", 6, 0.02)

    def beam(self, start, end, thick, turn=0.0):
        """A hewn timber from `start` to `end`."""
        start, end = Vector(start), Vector(end)
        way = end - start
        made = shape.hewn((-thick[0], -thick[1], 0.0), (thick[0], thick[1], way.length), self.chance, edge=(0.008, 0.018), lean=(0.4, 0.4, 3.0))
        return self.add(made, "wood_beam", Matrix.Translation(start) @ way.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(math.radians(turn), 4, "Z"))

    def peg(self, at, axis="Y", long=0.15):
        turn = Matrix.Rotation(math.radians(90.0), 4, "X") if axis == "Y" else Matrix.Rotation(math.radians(90.0), 4, "Y")
        self.add(shape.cone(0.015, 0.012, long, 6), "wood_beam", Matrix.Translation(at) @ turn @ Matrix.Translation((0, 0, -long / 2)))


def gallows(scene):
    x = 2.385
    scene.beam((x, MIDDLE, -0.09), (x, MIDDLE, 2.78), (0.052, 0.050))
    scene.beam((x + 0.16, MIDDLE, 2.55), (-0.13, MIDDLE, 2.625), (0.038, 0.046))
    knee = shape.smooth([(x - 0.01, MIDDLE, 1.62), (x - 0.10, MIDDLE, 1.93), (x - 0.38, MIDDLE, 2.24), (x - 0.86, MIDDLE, 2.46), (x - 1.18, MIDDLE, 2.565)], 0.16)
    scene.add(shape.tube(knee, [(0.036, 0.050 - 0.012 * abs(k - 3.5) / 3.5) for k in range(len(knee))], 6), "wood_beam", crease=25.0)
    for at in ((x - 0.02, MIDDLE, 1.76), (x - 0.99, MIDDLE, 2.51), (x, MIDDLE, 2.575)):
        scene.peg(at)
    scene.iron_hook(0.285)


def grown(scene):
    x = 2.385
    limb = [(x, MIDDLE, -0.09), (x + 0.015, MIDDLE, 0.45), (x + 0.045, MIDDLE + 0.02, 1.05), (x - 0.01, MIDDLE - 0.015, 1.62), (x - 0.24, MIDDLE + 0.02, 2.14), (x - 0.72, MIDDLE - 0.02, 2.50),
            (x - 1.28, MIDDLE + 0.03, 2.60), (x - 1.80, MIDDLE - 0.02, 2.66), (x - 2.24, MIDDLE, 2.58), (-0.02, MIDDLE, 2.44)]
    path = shape.smooth(limb, 0.15)
    count = len(path)
    sizes = [(0.055 - 0.031 * (k / (count - 1)) ** 0.85) * (1.0 + 0.10 * math.sin(k * 1.9) * (0.4 + 0.6 * math.cos(k * 0.7))) for k in range(count)]
    sizes[0] = 0.058
    scene.add(shape.tube(path, sizes, 7), "wood_beam", crease=22.0)
    for start, end, wide in (((-0.02, MIDDLE, 2.45), (-0.115, MIDDLE + 0.01, 2.36), 0.018), ((x - 0.24, MIDDLE + 0.02, 2.12), (x - 0.02, MIDDLE + 0.05, 2.46), 0.030), ((x - 1.28, MIDDLE + 0.03, 2.60), (x - 1.42, MIDDLE + 0.06, 2.83), 0.021)):
        fork = shape.smooth([start, Vector(start).lerp(Vector(end), 0.5) + Vector((0, 0, -0.014)), end], 0.07)
        scene.add(shape.tube(fork, [wide * (1.0 - 0.22 * k / (len(fork) - 1)) for k in range(len(fork))], 7), "wood_beam", crease=22.0)
    ring = [Vector((-0.045 + 0.034 * math.sin(a), MIDDLE + 0.004, 2.375 + 0.075 * math.cos(a))) for a in (math.tau * i / 14 for i in range(14))]
    scene.add(shape.tube(ring, 0.009, 6, closed=True), "rope", crease=60.0)
    for z in (0.02, 0.07):
        scene.add(shape.band(shape.outline(0.058, 0.058, sides=8), 0.006, -0.017, 0.017), "iron", Matrix.Translation((x + 0.002, MIDDLE, z)))


def derrick(scene):
    x, y = 2.385, FAR - 0.30
    scene.beam((x, y, -0.09), (x, y, 3.05), (0.050, 0.050))
    foot, tip = Vector((x - 0.02, y, 1.52)), Vector((-0.03, MIDDLE - 0.03, 2.585))
    scene.beam(foot, tip, (0.032, 0.034), 20.0)
    way = tip - foot
    held = foot + way * 0.80
    for lift, name in ((0.0, "stay"),):
        scene.rod([Vector((x, y, 2.98)), Vector((x, y, 2.98)).lerp(held, 0.5) + Vector((0, 0, -0.035)), held + Vector((0, 0, 0.03))], 0.015, laid=True, step=0.03)
    for at, move in ((held, 0), (Vector((x, y, 2.95)), 1)):
        turn = way.to_track_quat("Z", "Y").to_matrix().to_4x4() if not move else Matrix.Identity(4)
        half = 0.036 if not move else 0.052
        scene.add(shape.tube(shape.wind(half, half, 0.012, 3.2, corner=0.008, step=0.02), 0.012, 6), "rope", Matrix.Translation(at) @ turn, 60.0)
    scene.add(shape.band(shape.outline(0.052, 0.052, 0.008), 0.007, -0.02, 0.02), "iron", Matrix.Translation((x, y, 1.62)))
    scene.add(shape.band(shape.outline(0.052, 0.052, 0.008), 0.007, -0.02, 0.02), "iron", Matrix.Translation((x, y, 1.44)))
    scene.iron_hook(0.262)


IDEAS = {"pole_a": gallows, "pole_b": grown, "pole_c": derrick}


def views(name):
    pictures = []
    for kind in ("near", "away", "side", "outline"):
        scene = Scene()
        before = set(scene.stage.scene.objects)
        IDEAS[name](scene)
        bpy.context.view_layer.update()
        if kind == "away":  # each of the six sections has one, so they are always seen in a row
            for item in [o for o in scene.stage.scene.objects if o not in before]:
                for along in (-5.0, 5.0, 10.0, 15.0):
                    twin = item.copy()
                    scene.stage.scene.collection.objects.link(twin)
                    twin.matrix_world = Matrix.Translation((0.0, along, 0.0)) @ item.matrix_world
            bpy.context.view_layer.update()
        stage, flame = scene.stage, tuple(HOOK + Vector((0, 0, -0.22)))
        if kind in ("near", "away"):
            feet = (-0.5, NEAR - 0.7, 0.0) if kind == "near" else (-0.9, NEAR - 5.4, 0.0)
            stage.look((feet[0], feet[1], kit.EYE_UP), (0.55, MIDDLE, 1.55) if kind == "near" else (0.9, MIDDLE, 1.75))
            image, _p = kit._seen(stage, 1040, 585, lambda p: kit.game_light(p, stage.eye, None if kind == "near" else feet, hung=flame))
        elif kind == "side":
            stage.look((-3.4, NEAR - 2.9, 2.9), (0.9, MIDDLE, 1.15), angle=math.radians(44.0))
            image, _p = kit._seen(stage, 1040, 585, lambda p: kit._clay(p, stage.eye, p["colour"]))
        else:
            for item in scene.stage.scene.objects:   # only the pole and its lantern
                if item.type == "MESH" and not item.hide_render and (item.name.startswith("S") or item.name.split("_")[0] in ("plank", "side", "rail", "far", "town", "landing", "tally", "chalk") or item.name in ("FarPier", "TownPier", "Landing", "Slate") or item.name.startswith(("Board", "Tally", "Gate", "Ally"))):
                    item.hide_render = True
            stage.look((1.2, NEAR - 9.0, 1.45), (1.2, MIDDLE, 1.45), flat_height=3.6)
            image = np.where(stage.buffers(1040, 585, ("wire",))["hit"][..., None], np.zeros(3), kit.linear(0.62))
        pictures.append(kit._smaller(image, 4))
    kit.column(name, pictures)


if __name__ == "__main__":
    for word in sys.argv[sys.argv.index("--") + 1:]:
        if word == "board":
            kit.board(list(IDEAS), "look_pole.png")
        else:
            views(word)
            print("column: %s is drawn" % word)
