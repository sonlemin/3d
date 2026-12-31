"""floor_night.py: what the word `floor` of round 6 looks at in make/look_night.py (group "floor"): both nests open, with the wedge set, with it driven home; the wedge near; the yard."""
import sys

LANDING, PIER = ("nest_slab", ((-0.35, 0.20), (-0.88, -2.1, 0.05), None)), ("nest_crack", ((0.55, 27.25), (-0.05, 30.0, 0.98), None))
END = ((-0.05, 0.95), (-0.85, -2.1, 0.05), None)
NEAR = ((-0.55, -1.02), (-0.93, -2.1, 0.10), None)
VIEWS = [END, *[LANDING[1]] * 3, *[PIER[1]] * 3, NEAR, ((0.0, -2.2), (0.0, -20.0, 2.0), None)]
STATES = [("nest_slab", "sob", 0.65, None), *[(n, *s) for n in ("nest_slab", "nest_crack") for s in (("sob", 0.65, None), ("shut", 0.0, "wedge"), ("shut", 3.0, "wedge"))], ("nest_slab", "shut", 0.0, "wedge"), None]


def at_night(k):
    import nests
    if STATES[k]:
        name, clip, second, wedge = STATES[k]
        nests.awake(name, clip, second, wedge=wedge)


# the hands' own clips with the wedge where it is now (group "floor_blow"): the first blow and the last, in the floor and in the wall. The eye and the look the game has to take: see make/nests.py, TILT
def ahead(eye, look):
    import math
    side = -1.0 if eye[1] < 10 else 1.0
    return (eye[0], eye[1] + side * math.cos(math.radians(look)), eye[2] + math.sin(math.radians(look)))


FLOOR, WALL = (-0.93, -1.460, 1.6), (0.004, 28.777, 1.6)
BLOW = [(FLOOR[:2], ahead(FLOOR, -56.5), None, 1.6)] * 2 + [(WALL[:2], ahead(WALL, -9.0), None, 1.6)] * 2


def blow(k):
    import types
    import bpy
    import hands
    import nests
    import night
    scene, main = bpy.context.scene, night.ink.Night.one
    world = types.SimpleNamespace(scene=scene, eye=scene.camera)
    clip, name = (("wedge_down", "nest_slab"), ("wedge_drive", "nest_crack"))[k // 2]
    second = (0.5, 3.0)[k % 2]
    both = hands.take(world, "arms", clip, second, right="lantern")
    world.held.mist["finer"] = 1080.0 / (getattr(sys.modules["__main__"], "WIDE", 1560) * 9 / 16)
    lamp, higher = main.lamps["lantern"], both.empty("light of the lantern")
    for item, kind, goal in ((higher, "COPY_LOCATION", world.held.lamps["flame"]), (lamp, "COPY_LOCATION", higher), (world.flame, "COPY_ROTATION", both.hold)):
        item.constraints.new(kind).target = goal
    nests.awake(name, "shut", max(0.0, second - 0.034), wedge="wedge")          # just before the wedge gives way
    return world
