"""The look round for the swing-beam: three ways to sweep a section, and the board Sonlm picks from.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/look_swingbeam.py -- sweep_a
    ... -- sweep_b      ... -- sweep_c      side by side; when all three are done:      ... -- board

Pictures of a mechanism, not models: nothing goes to out/. The beam is four planks on edge, bound with rope. The
warden stands in the next section and cuts the pale holding rope where it runs over the scarred block at the edge.
A  "The dragged beam": it stands along the left rail. Two ropes run from it across the deck and over the other
   edge to a stone that hangs under the bridge. The rope is cut, the stone drops and drags the timber across.
B  "The turning beam": it lies along the left rail, hinged at the far corner post, and swings round like a gate, pulled by a
   stone. It leaves the near right corner out: 74 % of the deck.
C  "The swinging beam": it hangs on long ropes from two frames and swings through. It comes to rest over the deck.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
import kit
import look_span
import look_trapdoor
import shape
from mathutils import Matrix, Vector

NEAR, FAR = look_trapdoor.NEAR, look_trapdoor.FAR
MIDDLE = (NEAR + FAR) / 2.0


class Scene(look_trapdoor.Scene):
    def __init__(self):
        super().__init__(gone=())

    def timber(self, move, long=4.6):
        """Four planks on edge, bound with rope: along y, its middle at the origin of `move`."""
        half = long / 2.0
        for k in range(4):
            x = -0.123 + 0.082 * k
            up = self.chance.uniform(-0.012, 0.012)
            self.add(shape.hewn((x - 0.040, -half + self.chance.uniform(0, 0.09), -0.245 + up), (x + 0.040, half - self.chance.uniform(0, 0.09), 0.245 + up), self.chance, edge=(0.006, 0.014), lean=(0.3, 0.5, 0.3)), "wood_deck", move)
        for y in (-half + 0.35, -half * 0.42, half * 0.42, half - 0.35):
            path = shape.wind(0.166, 0.262, 0.017, 3.2, corner=0.02, step=0.05)
            self.add(shape.tube(path, 0.017, 6), "rope", move @ Matrix.Translation((0, y, 0)) @ Matrix.Rotation(math.radians(90.0), 4, "X"), 60.0)

    def block(self, x, cut):
        """The chopping block at the edge, with the holding rope over it: whole, or cut."""
        self.add(shape.hewn((x - 0.13, NEAR + 0.07, -0.02), (x + 0.13, NEAR + 0.30, 0.20), self.chance, edge=(0.01, 0.02)), "wood_beam")
        for k in (-1, 0, 1):
            self.add(shape.prism([(x - 0.10, 0.196), (x + 0.10, 0.196), (x + 0.10, 0.203), (x - 0.10, 0.203)], NEAR + 0.155 + 0.03 * k, NEAR + 0.161 + 0.03 * k, "y"), "wood_new", crease=20.0) if cut and k == 0 else None

    def stone(self, at, lines):
        self.add(shape.hewn((-0.34, -0.62, -0.60), (0.34, 0.62, 0.0), self.chance, edge=(0.05, 0.11), lean=6, corners=0.7), "stone_landing", Matrix.Translation(at))
        for y in (-0.36, 0.36):
            ring = [Vector(p) + at for p in ((-0.36, y, 0.02), (0.36, y, 0.02), (0.36, y * 1.05, -0.62), (-0.36, y * 1.05, -0.62))]
            self.add(shape.tube([p.lerp(q, i / 3) for p, q in zip(ring, ring[1:] + ring[:1]) for i in range(3)], 0.020, 6, closed=True), "rope", crease=60.0)
        for start in lines:
            self.rod([Vector(at) + Vector((0, 0.36 if start[1] > at[1] else -0.36, 0.01)), Vector(start)], 0.020, step=0.06, laid=True)


def dragged(scene, state):
    x, fell = {"ready": (-2.16, 0.0), "go": (-0.20, 1.96), "spent": (2.12, 4.28)}[state]
    scene.timber(Matrix.Translation((x, MIDDLE, 0.262)) @ Matrix.Rotation(math.radians({"ready": -3.0, "go": 5.0, "spent": -2.0}[state]), 4, "Y"))
    edge = 2.56
    for y in (NEAR + 1.25, FAR - 1.25):
        if x < 2.0:
            scene.rod([(x + 0.17, y, 0.14), (min(x + 0.75, 1.9), y, 0.032), (2.40, y, 0.032), (edge, y + (0.10 if y < MIDDLE else -0.10), -0.05)], 0.021, laid=True, step=0.05)
        else:
            scene.rod([(x + 0.17, y, 0.14), (2.47, y, 0.05), (edge, y + (0.10 if y < MIDDLE else -0.10), -0.05)], 0.021, laid=True, step=0.05)
        scene.add(shape.hewn((2.30, y - 0.10, -0.015), (2.545, y + 0.10, 0.018), scene.chance, edge=(0.004, 0.008)), "wood_beam")             # the worn saddle the rope runs over
    scene.stone(Vector((edge + 0.12, MIDDLE, -0.95 - fell)), [(edge, NEAR + 1.35, -0.05), (edge, FAR - 1.35, -0.05)])
    if state == "ready":
        for y in (NEAR + 0.14, FAR - 0.14):                                                                                               # what holds it at the rail
            scene.rod([(-2.50, y, 0.52), (-2.28, y - 0.02, 0.56), (-1.96, y, 0.50), (-1.97, y, 0.30), (-2.05, y, 0.03)], 0.016)
        scene.rod([(-2.02, NEAR + 0.42, 0.33), (-1.86, NEAR + 0.30, 0.26), (-1.55, NEAR + 0.19, 0.222), (-1.32, NEAR + 0.12, 0.10), (-1.22, NEAR + 0.05, -0.13)], 0.022, laid=True, step=0.022)
    else:
        scene.rod([(-1.62, NEAR + 0.21, 0.218), (-1.50, NEAR + 0.18, 0.222), (-1.32, NEAR + 0.12, 0.10), (-1.22, NEAR + 0.05, -0.13)], 0.022, laid=True, step=0.022)
    scene.block(-1.58, state != "ready")


def boom(scene, state):
    turn, fell = {"ready": (0.0, 0.0), "go": (46.0, 2.4), "spent": (87.0, 4.4)}[state]
    hinge = Vector((-2.30, FAR - 0.20, 0.42))
    place = Matrix.Translation(hinge) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Translation((0.0, -2.32, 0.0))
    scene.timber(place, 4.55)
    scene.add(shape.hewn((-2.47, FAR - 0.30, -0.10), (-2.27, FAR - 0.10, 1.35), scene.chance, edge=(0.012, 0.024)), "wood_beam")                    # the stout post it turns on
    for z in (0.26, 0.58):
        ring = [Vector((-2.36 + 0.19 * math.cos(a), FAR - 0.20 + 0.17 * math.sin(a), z)) for a in (math.tau * i / 12 for i in range(12))]
        scene.add(shape.tube(ring, 0.024, 7, closed=True), "iron", crease=60.0)
    tip = place @ Vector((0.16, -2.1, 0.0))
    over = Vector((2.56, FAR - 1.1, -0.05))
    if state != "spent":
        scene.rod([tip, tip.lerp(over, 0.35) + Vector((0, 0, -0.28)), tip.lerp(over, 0.8) + Vector((0, 0, -0.10)), Vector((2.42, FAR - 1.12, 0.03)), over], 0.021, laid=True, step=0.05)
    else:
        scene.rod([tip, Vector((2.42, FAR - 0.9, 0.06)), over], 0.021, laid=True, step=0.05)
    scene.add(shape.hewn((2.30, FAR - 1.22, -0.015), (2.545, FAR - 1.0, 0.018), scene.chance, edge=(0.004, 0.008)), "wood_beam")
    scene.stone(over + Vector((0.14, 0.0, -0.90 - fell)), [tuple(over + Vector((0, -0.05, 0))), tuple(over + Vector((0, 0.05, 0)))])
    if state == "ready":
        scene.rod([(-2.12, NEAR + 0.46, 0.42), (-1.86, NEAR + 0.30, 0.28), (-1.55, NEAR + 0.19, 0.222), (-1.32, NEAR + 0.12, 0.10), (-1.22, NEAR + 0.05, -0.13)], 0.022, laid=True, step=0.022)
    else:
        scene.rod([(-1.62, NEAR + 0.21, 0.218), (-1.50, NEAR + 0.18, 0.222), (-1.32, NEAR + 0.12, 0.10), (-1.22, NEAR + 0.05, -0.13)], 0.022, laid=True, step=0.022)
    scene.block(-1.58, state != "ready")


def pendulum(scene, state):
    angle = {"ready": -76.0, "go": 8.0, "spent": 0.0}[state]
    long, top = 2.24, 2.86
    for y in (NEAR + 0.42, FAR - 0.42):
        for side in (-1.0, 1.0):
            scene.add(shape.hewn((side * 2.38 - 0.075, y - 0.075, -0.09), (side * 2.38 + 0.075, y + 0.075, top + 0.10), scene.chance, edge=(0.010, 0.02), lean=0.5), "wood_beam")
            scene.rod([(side * 2.36, y, top - 0.62), (side * 1.76, y, top)], 0.045, "wood_beam", 6, 0.9)
        scene.add(shape.hewn((-2.62, y - 0.08, top), (2.62, y + 0.08, top + 0.17), scene.chance, edge=(0.010, 0.02), lean=0.5), "wood_beam")
        end = Vector((long * math.sin(math.radians(angle)), y, top - long * math.cos(math.radians(angle))))
        scene.rod([(0.0, y, top + 0.05), end], 0.021, laid=True, step=0.05)
    low = Matrix.Translation((long * math.sin(math.radians(angle)), MIDDLE, top - long * math.cos(math.radians(angle)) - 0.10)) @ Matrix.Rotation(math.radians(angle * 0.9), 4, "Y")
    scene.timber(low, 4.45)
    if state == "ready":
        hold = low @ Vector((-0.17, -2.0, 0.1))
        scene.rod([hold, Vector((-2.44, NEAR + 0.40, top - 0.02)), Vector((-2.40, NEAR + 0.30, 1.6)), Vector((-1.95, NEAR + 0.24, 0.50)), Vector((-1.58, NEAR + 0.19, 0.222)), Vector((-1.32, NEAR + 0.12, 0.10)), Vector((-1.22, NEAR + 0.05, -0.13))], 0.022, laid=True, step=0.03)
    else:
        scene.rod([(-1.62, NEAR + 0.21, 0.218), (-1.50, NEAR + 0.18, 0.222), (-1.32, NEAR + 0.12, 0.10), (-1.22, NEAR + 0.05, -0.13)], 0.022, laid=True, step=0.022)
    scene.block(-1.58, state != "ready")


IDEAS = {"sweep_a": dragged, "sweep_b": boom, "sweep_c": pendulum}


def views(name):
    pictures = []
    for state, kind in (("ready", "eye"), ("ready", "side"), ("go", "side"), ("spent", "side"), ("spent", "on it")):
        scene = Scene()
        IDEAS[name](scene, state)
        bpy.context.view_layer.update()
        stage = scene.stage
        if kind != "side":  # ready: from where the rope is cut; spent: on the section, so near that the lantern shows what lies in the way
            feet, at = ((-0.55, NEAR - 1.25, 0.0), (-0.45, NEAR + 1.9, 0.78)) if kind == "eye" else ((-0.55, NEAR + 1.55, 0.0), (0.30, NEAR + 4.6, 0.38))
            stage.look((feet[0], feet[1], kit.EYE_UP), at)
            image, _p = kit._seen(stage, 1040, 585, lambda p: kit.game_light(p, stage.eye, feet))
        else:
            stage.look((5.6, NEAR - 3.4, 3.3), (0.35, NEAR + 2.7, -0.55), angle=math.radians(50.0))
            image, _p = kit._seen(stage, 1040, 585, lambda p: kit._clay(p, stage.eye, p["colour"]))
        pictures.append(kit._smaller(image, 4))
    kit.column(name, pictures)


if __name__ == "__main__":
    for word in sys.argv[sys.argv.index("--") + 1:]:
        if word == "board":
            kit.board(list(IDEAS), "look_swingbeam.png")
        else:
            views(word)
            print("column: %s is drawn" % word)
