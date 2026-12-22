"""Worked example 2: a jointed figure with three moves. It shows the way of working; it is a mannequin in a
hood and NOT the look of any of the dead.

    blender --background --factory-startup --python-exit-code 1 --python blender/examples/make_figure.py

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
    # It comes from outside (+y), over the rail's rope. The rope hangs right over the side beam's outer face, so below
    # the deck there is nothing to stand on: it hangs by its hands, legs in the air, and pulls itself up.
    hands = {"pin hand.L": (0.24, 0.47, 1.05), "pin hand.R": (-0.24, 0.47, 1.05)}  # on the rope (the box in "with")
    figure.act(rig, "over_the_rail", 2.0, {
        0.0: {"at": (0.0, 0.68, -0.92), "spine": (-6, 0, 0), "head": (-30, 0, 0), "thigh.L": (12, 0, 0), "shin.L": (-24, 0, 0), "thigh.R": (-4, 0, 0), "shin.R": (-12, 0, 0), **hands},
        0.6: {"at": (0.0, 0.66, -0.38), "hips": (8, 0, 0), "spine": (12, 0, 0), "head": (-22, 0, 0), "thigh.L": (-6, 0, 0), "shin.L": (-55, 0, 0), "thigh.R": (-14, 0, 0), "shin.R": (-20, 0, 0), **hands},
        1.1: {"at": (0.0, 0.52, 0.26), "hips": (48, 0, 0), "spine": (18, 0, 0), "head": (-30, 0, 0), "thigh.L": (20, 22, 0), "shin.L": (-70, 0, 0), "thigh.R": (-30, 0, 0), "shin.R": (-25, 0, 0), **hands},
        1.5: {"at": (0.0, 0.30, 0.30), "hips": (30, 0, 0), "spine": (22, 0, 0), "head": (-15, 0, 0), "thigh.L": (62, 14, 0), "shin.L": (-70, 0, 0), "thigh.R": (-28, 6, 0), "shin.R": (-60, 0, 0), **hands},
        2.0: {"at": (0.0, 0.0, 0.0), "arm.L": (0, -24, 0), "arm.R": (0, -24, 0)}})
    figure.act(rig, "fall", 1.5, {
        0.0: {"arm.L": (0, -24, 0), "arm.R": (0, -24, 0)},
        0.35: {"hips": (-20, 0, 0), "spine": (-15, 0, 0), "arm.L": (60, 30, 0), "arm.R": (70, 20, 0), "thigh.L": (20, 0, 0), "shin.L": (-30, 0, 0), "at": (0.0, 0.05, -0.12)},
        1.5: {"hips": (-75, 10, 20), "spine": (-20, 0, 0), "head": (-20, 0, 0), "arm.L": (120, 40, 0), "arm.R": (140, 25, 0), "thigh.L": (45, 0, 0), "shin.L": (-60, 0, 0), "thigh.R": (15, 0, 0), "shin.R": (-35, 0, 0), "at": (0.0, 0.1, -2.2)}})
    return kit.finish(NAME)


if __name__ == "__main__":
    sys.exit(0 if build() else 1)
