"""The look round for the trapdoor: three ways to drop a section's planks, and the board Sonlm picks from.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/look_trapdoor.py -- trap_a
    ... -- trap_b      ... -- trap_c      side by side; when all three are done:      ... -- board

These are pictures of a mechanism, not models: nothing goes to out/. In all three the planks of the trap are sawn off
inside the side beams (4.4 m instead of 5), or they could not fall between them. So a black slit along both rails says
"trap" before anything else does. The warden stands in the next section and knocks out the pin at the edge.
A  "The blind": every plank hangs on its far edge and tips like the leaf of a blind. Eight thin poles stay.
B  "The hanging row": every plank hangs by one end on a cord; they drop and swing down in a row under the left beam.
C  "The rope ladder": two ropes carry all planks. The pin holds the ropes; out it goes, and the deck falls like a
   ladder and hangs from the far edge.
In all three one thin line stays tied to the pin's housing, at the warden's feet: with it the planks are hauled up again.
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
import plank
import shape
from mathutils import Matrix, Vector

SECTION = 4
NEAR, FAR = look_span.base(SECTION), look_span.base(SECTION) + 5.0   # y of the edge at the warden's side, and of the other
HALF = 2.2                                                          # half a sawn-off plank
SEATS = [FAR - 0.3125 - 0.625 * k for k in range(8)]


class Scene:
    def __init__(self, gone=range(1, 9)):
        self.stage = kit.Stage()
        look_span.Bridge(self.stage, {SECTION: list(gone)}, [])
        self.where = self.stage.scene.collection
        self.chance = random.Random(11)

    def add(self, made, material, move=None, crease=32.0):
        item = shape.put(self.where, made, "piece", material, move)
        kit.crisp(item, crease)
        return item

    def plank(self, move):
        wide = 0.25 - self.chance.uniform(0.0, 0.006)
        item = self.add(shape.hewn((-HALF, -wide, -0.04), (HALF, wide, 0.04), self.chance, edge=(0.006, 0.014), lean=(0.8, 0.5, 0.4)), "wood_deck")
        plank.dark_sides(item)  # as on the bridge's own planks: without it the slits between them cannot be seen
        item.data.transform(move)
        return item

    def rod(self, points, radius, material="rope", sides=8, step=0.05, laid=False):
        path = shape.smooth(points, step)
        self.add(shape.rope(path, radius) if laid else shape.tube(path, radius, sides), material, crease=60.0)

    def pin(self, out):
        """The housing on the edge and the pin: standing, or gone."""
        self.add(shape.hewn((-0.17, NEAR + 0.004, -0.27), (0.17, NEAR + 0.058, -0.085), self.chance, edge=(0.006, 0.012)), "wood_beam")
        if not out:
            self.add(shape.cone(0.026, 0.030, 0.40, 8), "wood_beam", Matrix.Translation((0.0, NEAR + 0.031, -0.24)))
            self.add(shape.lathe([(0.034, 0.0), (0.042, 0.010), (0.041, 0.034), (0.030, 0.042)], 8), "iron_bright", Matrix.Translation((0.0, NEAR + 0.031, 0.145)))
            self.add(shape.band(shape.outline(0.027, 0.027, sides=8), 0.007, 0.0, 0.03), "iron", Matrix.Translation((0.0, NEAR + 0.031, 0.085)))

    def haul(self, points, slack=False):
        """The line that brings the planks up again: tied round the housing, from there through `points`. `slack`: what is
        left over hangs under the housing in a coil."""
        for x in (0.095, 0.120, 0.145):
            ring = [Vector((x, NEAR + y, z)) for y, z in ((-0.006, -0.072), (0.031, -0.066), (0.068, -0.072), (0.072, -0.178), (0.068, -0.284), (-0.006, -0.284), (-0.010, -0.178))]
            self.add(shape.tube(shape.smooth(ring, 0.02, True), 0.010, 6, closed=True), "rope", crease=60.0)
        self.rod([(0.120, NEAR + 0.070, -0.20)] + [tuple(p) for p in points], 0.011, sides=6, step=0.08)
        if slack:
            for k in range(4):
                wide, low = 0.055 + 0.008 * k, -0.62 - 0.035 * k
                ring = [Vector((0.12 + wide * math.cos(a), NEAR + 0.045 + 0.014 * k + 0.01 * math.sin(a), (low - 0.27) / 2 + (-0.27 - low) / 2 * math.sin(a))) for a in (math.tau * i / 14 for i in range(14))]
                self.add(shape.tube(ring, 0.010, 6, closed=True), "rope", crease=60.0)


def lying(k, dz=0.0):
    return Matrix.Translation((0.0, SEATS[k], -0.04 + dz))


def blind(scene, state):
    turn = {"ready": 0.0, "drop": 50.0, "spent": 88.0}[state]
    for k in range(8):
        hinge = Vector((0.0, SEATS[k] + 0.25, -0.05))
        scene.plank(Matrix.Translation(hinge) @ Matrix.Rotation(math.radians(turn), 4, "X") @ Matrix.Translation((0.0, -0.25, 0.01)))
        scene.rod([(-2.27, hinge.y + 0.022, -0.112), (0.0, hinge.y + 0.020, -0.125), (2.27, hinge.y + 0.022, -0.112)], 0.026, "wood_beam", 7, 0.9)   # the pole it hangs on
        for x in (-1.75, 1.75):
            ring = [hinge + Vector((x, 0.016 + 0.056 * math.cos(a), -0.028 + 0.062 * math.sin(a))) for a in (math.tau * i / 10 for i in range(10))]
            scene.add(shape.tube(ring, 0.011, 6, closed=True), "rope", crease=60.0)
    slide = {"ready": 0.0, "drop": -0.42, "spent": -0.42}[state]
    down = {"ready": 0.0, "drop": -0.10, "spent": -0.36}[state]
    for x in (-1.45, 1.45):                                                                                       # the two slats that carry the near edges
        scene.add(shape.hewn((x - 0.05, NEAR + 0.10, -0.205), (x + 0.05, FAR - 0.12, -0.128), scene.chance, lean=0.3), "wood_beam", Matrix.Translation((0, 0, down)))
        for y in (NEAR + 0.75, FAR - 0.75):
            scene.rod([(x, y, -0.16 + down), (x * 1.18, y + 0.02, -0.30 + down * 0.6), (x * 1.56, y, -0.21)], 0.012)
    scene.add(shape.hewn((-1.62, NEAR + 0.07, -0.215), (1.62, NEAR + 0.16, -0.125), scene.chance, lean=0.3), "wood_beam", Matrix.Translation((0, 0, down)))
    scene.haul([(0.16, NEAR + 0.105, -0.13 + down), (0.18, NEAR + 0.115, -0.20 + down)])


def chimes(scene, state):
    free = []
    for k in range(8):
        if state == "ready":
            place = lying(k)
        else:
            tilt = {"drop": 9.0 + 2.0 * (k % 3), "spent": 87.0 - 2.0 * (k % 2)}[state]     # the right end drops first
            end = Vector((-2.16, SEATS[k], {"drop": -0.30, "spent": -0.62}[state]))
            place = Matrix.Translation(end) @ Matrix.Rotation(math.radians(tilt), 4, "Y") @ Matrix.Translation((HALF - 0.06, 0.0, 0.0))
        scene.plank(place)
        free.append(place @ Vector((HALF - 0.07, 0.0, -0.052)))
        hold = place @ Vector((-HALF + 0.10, 0.0, 0.0))
        top = Vector((-2.375, SEATS[k] + 0.29, -0.06))
        middle = (hold + top) / 2 + Vector((0.06, 0.0, -0.16 if state == "ready" else 0.02))
        scene.rod([top + Vector((-0.12, 0, -0.10)), top, middle, hold + Vector((0, 0.0, 0.06 if state != "ready" else -0.06)), hold - Vector((0.05, 0, 0.02))], 0.013)
    fold = {"ready": 0.0, "drop": 62.0, "spent": 84.0}[state]
    for side in (-1.0, 1.0):                                                                                      # two ledges that fold down
        item = shape.hewn((-0.13, NEAR + 0.10, -0.035), (0.0, FAR - 0.06, 0.035), scene.chance, lean=0.3)
        scene.add(item, "wood_beam", Matrix.Translation((side * 2.245, 0.0, -0.120)) @ Matrix.Scale(side, 4, (1, 0, 0)) @ Matrix.Rotation(math.radians(-fold), 4, "Y") if side > 0 else
                  Matrix.Translation((-2.245, 0.0, -0.120)) @ Matrix.Rotation(math.radians(180.0), 4, "Z") @ Matrix.Translation((0, -(NEAR + FAR) - 0.04, 0)) @ Matrix.Rotation(math.radians(-fold), 4, "Y"))
    if state == "ready":
        scene.add(shape.hewn((-2.12, NEAR + 0.07, -0.215), (2.12, NEAR + 0.15, -0.135), scene.chance, lean=0.3), "wood_beam")
    middle = Vector((0.120, NEAR + 0.07, -0.2)).lerp(free[-1], 0.5) - Vector((0, 0, 0.10 if state == "ready" else 0.35))
    scene.haul([middle] + list(reversed(free)))  # it runs through the free ends of all planks


def ladder(scene, state):
    def curve(s):
        """How far along the ropes from the far edge -> (y, z, the slope there in degrees)."""
        if state == "ready":
            return FAR - s, -0.105, 0.0
        y, z, step = FAR - 0.03, -0.105, 0.01
        slope = 0.0
        for i in range(int(s / step)):
            t = i * step
            slope = 74.0 * math.exp(-t / 0.36) + 3.0 if state == "drop" else min(88.0, 40.0 + 200.0 * t) + 1.5 * math.sin(t * 3.0)
            y, z = y - math.cos(math.radians(slope)) * step, z - math.sin(math.radians(slope)) * step
        return y, z, slope
    for k in range(8):
        y, z, slope = curve(FAR - SEATS[k])
        scene.plank(Matrix.Translation((0.0, y, z)) @ Matrix.Rotation(math.radians(slope), 4, "X") @ Matrix.Translation((0.0, 0.0, 0.062)))
        for x in (-2.03, 2.03):                                                                                   # the lashing that ties the plank to the rope
            around = [Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(slope), 4, "X") @ Vector((0.0, a, 0.062 + b)) for a, b in ((-0.268, -0.055), (-0.268, 0.053), (0.268, 0.053), (0.268, -0.055))]
            scene.add(shape.tube([p.lerp(q, i / 2) for p, q in zip(around, around[1:] + around[:1]) for i in range(2)], 0.012, 6, closed=True), "rope", crease=60.0)
    for side in (-1.0, 1.0):
        x = side * 2.03
        path = [Vector((side * 2.36, FAR - 0.05, -0.02)), Vector((side * 2.25, FAR - 0.03, -0.06))] + [Vector((x, *curve(0.12 + s * 0.30)[:2])) for s in range(16)]
        if state == "ready":
            path = path[:-1] + [Vector((x, NEAR + 0.20, -0.105)), Vector((x * 0.93, NEAR + 0.055, -0.085)), Vector((x * 0.45, NEAR + 0.032, 0.012)), Vector((side * 0.075, NEAR + 0.031, 0.050)), Vector((0.0, NEAR - 0.015, 0.052))]
        else:
            end = path[-1]
            path = path + [end + (Vector((-side * 0.10, -0.25, 0.10)) if state == "drop" else Vector((-side * 0.05, 0.05, -0.35))), end + (Vector((-side * 0.5, -0.36, 0.22)) if state == "drop" else Vector((side * 0.03, 0.02, -0.75)))]
        scene.rod(path, 0.021, laid=True, step=0.022)
        if side > 0:
            y, z, _slope = curve(4.93)
            foot = Vector((0.10, y, z))  # the middle of the last plank's lower edge
            scene.haul([foot + Vector((0, 0.05, -0.02))] if state == "ready" else [Vector((0.12, NEAR + 0.07, -0.2)).lerp(foot, 0.5) - Vector((0, 0, 0.55)), foot], slack=state == "ready")
        scene.rod([(side * 2.375, FAR - 0.20, -0.075), (side * 2.52, FAR - 0.16, -0.20), (side * 2.375, FAR - 0.10, -0.39), (side * 2.24, FAR - 0.06, -0.22), (side * 2.30, FAR - 0.05, -0.05)], 0.019)


IDEAS = {"trap_a": blind, "trap_b": chimes, "trap_c": ladder}


def views(name):
    pictures = []
    for state, kind in (("ready", "eye"), ("ready", "below"), ("drop", "side"), ("spent", "side"), ("spent", "eye")):
        scene = Scene()
        IDEAS[name](scene, state)
        scene.pin(out=state != "ready")
        bpy.context.view_layer.update()
        stage = scene.stage
        if kind == "eye":
            feet = (0.35, NEAR - 0.75, 0.0)
            stage.look((feet[0], feet[1], kit.EYE_UP), (-0.05, NEAR + 1.6, -0.15))
            image, _p = kit._seen(stage, 1040, 585, lambda p: kit.game_light(p, stage.eye, feet))
        else:
            eye = (-6.6, NEAR - 1.9, 1.3) if kind == "side" else (-3.6, NEAR - 2.6, -2.2)
            at = (0.0, NEAR + 2.7, -1.25) if kind == "side" else (0.0, NEAR + 1.7, 0.0)
            stage.look(eye, at, angle=math.radians(46.0))
            image, _p = kit._seen(stage, 1040, 585, lambda p: kit._clay(p, stage.eye, p["colour"]))
        pictures.append(kit._smaller(image, 4))
    kit.column(name, pictures)


if __name__ == "__main__":
    for word in sys.argv[sys.argv.index("--") + 1:]:
        if word == "board":
            kit.board(list(IDEAS), "look_trapdoor.png")
        else:
            views(word)
            print("column: %s is drawn" % word)
