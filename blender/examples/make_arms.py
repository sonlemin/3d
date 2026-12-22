"""Worked example 3: the warden's two arms in the space of the view, a hammer in the left hand, two clips. It
shows the way of working; it is NOT the look of the warden's hands (Sonlm picks that).

    blender --background --factory-startup --python-exit-code 1 --python blender/examples/make_arms.py

The space of the view: the eye is the origin, x right, y ahead, z up. The hammer is a file of its own; the
hand only has a bone, "grip.L", where it goes (assets.json: "holds").
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
import figure
import kit


def hammer():
    collection = kit.start("example_hammer", reference=False)
    handle = kit.lump(collection, (0.0, 0.0, -0.125), (0.0, 0.0, 0.225), 0.015, 0.019, 0.85, "wood_tool")
    head = kit.lump(collection, (0.0, -0.075, 0.225), (0.0, 0.09, 0.225), 0.024, 0.026, 1.0, "iron")
    for part in (handle, head):
        kit.crisp(part)
        kit.unwrap(part)
    kit.join([handle, head], "example_hammer")
    return kit.finish("example_hammer")


def arms():
    collection = kit.start("example_arms")
    skin, cloth = [], []
    for x in (1.0, -1.0):
        def at(place):
            return (place[0] * x, place[1], place[2])

        j = figure.ARMS
        cloth.append(kit.lump(collection, at(j["shoulder"]), at(j["elbow"]), 0.058, 0.060, 0.95, "warden_cloth"))
        middle = tuple(a + (b - a) * 0.35 for a, b in zip(j["elbow"], j["wrist"]))
        cloth.append(kit.lump(collection, at(j["elbow"]), at(middle), 0.054, 0.056, 1.02, "warden_cloth"))
        skin.append(kit.lump(collection, at(j["elbow"]), at(j["wrist"]), 0.044, 0.040, 0.62, "warden_skin"))
        skin.append(kit.lump(collection, at((0.190, 0.415, -0.336)), at((0.186, 0.520, -0.333)), 0.017, 0.040, 1.05, "warden_skin"))
        for finger, thick in (("index", 0.0105), ("middle", 0.0110), ("ring", 0.0105), ("little", 0.0090), ("thumb", 0.0130)):
            a, b, c = j[finger]
            skin.append(kit.lump(collection, at(a), at(b), thick * 1.1, thick * 1.1, 0.95, "warden_skin"))
            skin.append(kit.lump(collection, at(b), at(c), thick, thick, 0.80, "warden_skin"))
    body = kit.join([kit.fuse(skin, "skin", 6500, voxel=0.0035, smooth=4, crease=40.0), kit.fuse(cloth, "cloth", 1400, voxel=0.012)], "example_arms")
    kit.crisp(body, 40.0)
    kit.unwrap(body, grain="y")
    rig = figure.arms(collection)
    figure.hang(body, rig, soft=0.008)

    hold = {"curl hand.L": (78, 60, 0), "curl hand.R": (30, 25, 6)}
    rest = {"pin hand.L": (-0.50, 0.44, -0.17), "face hand.L": (-6, 4, -4), "pin hand.R": (0.50, 0.42, -0.18), "face hand.R": (0, 10, -4), **hold}
    low = {**rest, "pin hand.L": (-0.50, 0.445, -0.176), "pin hand.R": (0.50, 0.425, -0.186)}
    figure.act(rig, "idle-loop", 2.0, {0.0: rest, 1.0: low, 2.0: rest})  # a slow breath: 6 mm, nothing more
    back = {**rest, "pin hand.L": (-0.24, 0.30, 0.05), "face hand.L": (62, 6, 4)}      # raised: the head behind the hand
    blow = {**rest, "pin hand.L": (-0.05, 0.62, -0.16), "face hand.L": (-58, 0, -6)}   # down: the face of the hammer on the pin
    figure.act(rig, "hammer_strike", 0.5, {0.0: rest, 0.26: back, 0.33: back, 0.5: blow})
    return kit.finish("example_arms")


if __name__ == "__main__":
    good = hammer()
    sys.exit(0 if arms() and good else 1)
