"""Worked example 2: a jointed figure with three moves. It shows the way of working; it is a mannequin in a
hood and NOT the look of any of the dead.

    blender --background --factory-startup --python blender/examples/make_figure.py

The body: rough closed lumps laid along the bones, melted into one skin (kit.fuse). The cloth and the skin are
fused apart, so each keeps its material, and joined into one mesh. The bones and the moves: figure.py.
"""
import math
import pathlib
import sys

from mathutils import Matrix

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
import figure
import kit

NAME = "example_figure"


def build():
    collection = kit.start(NAME)
    j = figure.BODY
    cloth = [kit.lump(collection, j["waist"], j["hips"], 0.13, 0.10, 1.15, "dead_cloth"), kit.lump(collection, j["neck"], j["waist"], 0.15, 0.11, 0.85, "dead_cloth"),
             kit.lump(collection, (0.0, 0.05, 1.42), (0.0, -0.01, 1.80), 0.12, 0.13, 0.75, "dead_cloth")]  # the hood
    skin = [kit.lump(collection, (0.0, -0.045, 1.52), (0.0, -0.055, 1.70), 0.065, 0.075, 0.9, "dead_skin")]
    for x in (1.0, -1.0):
        at = {k: (v[0] * x, v[1], v[2]) for k, v in j.items()}
        cloth += [kit.lump(collection, at["shoulder"], at["elbow"], 0.062, 0.066, 0.75, "dead_cloth"), kit.lump(collection, at["elbow"], at["wrist"], 0.050, 0.054, 1.05, "dead_cloth"),
                  kit.lump(collection, at["hip"], at["knee"], 0.090, 0.095, 0.70, "dead_cloth"), kit.lump(collection, at["knee"], (at["ankle"][0], at["ankle"][1], 0.12), 0.062, 0.070, 0.80, "dead_cloth")]
        skin += [kit.lump(collection, at["wrist"], at["fingers"], 0.040, 0.026, 0.55, "dead_skin"),
                 kit.lump(collection, (at["ankle"][0], at["ankle"][1], 0.16), (at["ankle"][0], at["ankle"][1], 0.05), 0.036, 0.040, 1.0, "dead_skin"),
                 kit.lump(collection, (at["ankle"][0], at["ankle"][1] + 0.035, 0.030), (at["toes"][0], at["toes"][1], 0.024), 0.042, 0.030, 0.9, "dead_skin")]
    body = kit.join([kit.fuse(cloth, "cloth", 1700, voxel=0.016), kit.fuse(skin, "skin", 900, voxel=0.009)], NAME)
    kit.crisp(body)
    low = min(v.co.z for v in body.data.vertices)
    body.data.transform(Matrix.Translation((0.0, 0.0, -low)))  # the soles on z = 0
    kit.unwrap(body)

    rig = figure.skeleton(collection)
    figure.hang(body, rig)
    figure.walk(rig, "walk-loop", seconds=1.0, speed=1.2, extra=lambda phase: {"head": (14.0, 6.0 * math.sin(math.tau * phase), 0.0)})
    hands = {"pin hand.L": (0.24, 0.45, 1.04), "pin hand.R": (-0.24, 0.45, 1.04)}  # on the rail it has climbed over (the box in "with")
    figure.act(rig, "over_the_rail", 2.0, {
        0.0: {"at": (0.0, 0.62, -0.10), "spine": (20, 0, 0), "head": (-15, 0, 0), "foot.L": (0, 0, 0), "thigh.L": (20, 0, 0), "shin.L": (-40, 0, 0), "thigh.R": (10, 0, 0), "shin.R": (-20, 0, 0), **hands},
        0.9: {"at": (0.0, 0.42, 0.42), "hips": (35, 0, 0), "spine": (20, 0, 0), "thigh.L": (60, 10, 0), "shin.L": (-80, 0, 0), "thigh.R": (-10, 0, 0), "shin.R": (-30, 0, 0), **hands},
        2.0: {"at": (0.0, 0.0, 0.0), "arm.L": (0, -24, 0), "arm.R": (0, -24, 0)}})
    figure.act(rig, "fall", 1.5, {
        0.0: {"arm.L": (0, -24, 0), "arm.R": (0, -24, 0)},
        0.35: {"hips": (-20, 0, 0), "spine": (-15, 0, 0), "arm.L": (60, 30, 0), "arm.R": (70, 20, 0), "thigh.L": (20, 0, 0), "shin.L": (-30, 0, 0), "at": (0.0, 0.05, -0.12)},
        1.5: {"hips": (-75, 10, 20), "spine": (-20, 0, 0), "head": (-20, 0, 0), "arm.L": (120, 40, 0), "arm.R": (140, 25, 0), "thigh.L": (45, 0, 0), "shin.L": (-60, 0, 0), "thigh.R": (15, 0, 0), "shin.R": (-35, 0, 0), "at": (0.0, 0.1, -2.2)}})
    return kit.finish(NAME)


if __name__ == "__main__":
    sys.exit(0 if build() else 1)
