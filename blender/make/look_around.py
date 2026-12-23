"""The bridge with everything that stands round it, as the player sees it: from what is in out/, in the game's light
and a soft fog. What is not made yet is left out.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/look_around.py -- ahead
    ... -- right   ... -- left   ... -- back   ... -- home   ... -- rail      (several names at once are fine)
    ... -- start      from the landing down the whole bridge: the first thing one sees
    ... -- clay:rail  a bright, even light instead, to judge the forms nobody sees at night
    ... -- clay:over  the whole world from outside, as a bird sees it

Every view becomes work/around_<view>.png and, with a fog five times as bright, work/around_<view>_bright.png: the
first one is the game's darkness, the second one is there to judge the outlines.

The fog is a stand-in, the game has none yet. A surface farther away than 25 m is mixed with it, more with every metre.
It lies above the horizon only: it begins 3 degrees under it, is full at 4 degrees and thins out toward the zenith.
Looking down one sees none, so the abyss stays black, and what stands far away and low sinks into it.
"""
import math
import pathlib
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import bpy
import kit
import look_span
import numpy as np
from mathutils import Matrix

AROUND = ("cliff_town", "cliff_far", "old_bridge", "ridge", "town", "town_yard", "gate")
FOG = np.array([0.030, 0.033, 0.040])  # linear light, where it is full
CLEAR_TO, THICK = 25.0, 110.0          # metres: so far there is none, and then it takes 63 % of a thing over so many
BRIGHT = 5.0


def turned(eye, right, down=1.5):
    """A point the eye looks at: `right` degrees to the right of the far pier, `down` degrees under the horizon."""
    a, b = math.radians(right), math.radians(-down)
    return (eye[0] + math.sin(a) * math.cos(b), eye[1] + math.cos(a) * math.cos(b), kit.EYE_UP + math.sin(b))


VIEWS = {  # feet (x, y), or an eye in the air (x, y, z), and what is looked at (x, y, z)
    "ahead": ((0.0, 15.0), (0.0, 30.0, 1.2)),
    "right": ((0.0, 15.0), turned((0.0, 15.0), 40.0)),
    "left": ((0.0, 15.0), turned((0.0, 15.0), -60.0)),
    "back": ((0.0, 17.0), (0.0, -4.0, 1.5)),
    "home": ((0.5, 7.0), (0.0, -3.0, 1.2)),
    "rail": ((2.2, 24.0), (3.7, 31.0, -4.6)),
    "start": ((0.3, -1.6), (0.0, 30.0, 1.2)),
    "over": ((-64.0, 14.0, 21.0), (34.0, 47.0, -9.0)),
}


def step(low, high, x):
    x = np.clip((x - low) / (high - low), 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def fog(ways, strength=1.0):
    """The fog's own light, for each direction (..., 3)."""
    up = np.degrees(np.arcsin(np.clip(ways[..., 2], -1.0, 1.0)))
    return FOG * strength * (step(-3.0, 4.0, up) * (1.0 - 0.7 * step(4.0, 45.0, up)))[..., None]


def ways(stage, height, width):
    """The direction each pixel of a (height, width) picture looks in."""
    tall = math.tan(kit.VIEW_ANGLE / 2.0)
    right, up = np.meshgrid((np.arange(width) + 0.5) / width * 2.0 - 1.0, 1.0 - (np.arange(height) + 0.5) / height * 2.0)
    seen = np.stack([right * tall * width / height, up * tall, -np.ones(right.shape)], axis=-1)
    seen = seen @ np.array(stage.camera.matrix_world.to_3x3()).T
    return seen / np.linalg.norm(seen, axis=-1, keepdims=True)


def in_fog(lit, passes, stage, strength):
    """The lit picture with the fog between the eye and everything, and nothing but fog where nothing stands."""
    behind = fog(ways(stage, *lit.shape[:2]), strength)
    far = np.linalg.norm(passes["place"] - stage.eye, axis=-1)
    share = np.where(passes["hit"], 1.0 - np.exp(-np.maximum(far - CLEAR_TO, 0.0) / THICK), 1.0)[..., None]
    return lit * (1.0 - share) + behind * share


def surround(stage, bridge, names=AROUND):
    """Puts everything of `names` that is in out/ where the contract says, and takes the gray boxes away that it stands
    for. Returns the objects."""
    made = []
    for name in names:
        if name not in kit.SPEC["assets"] or not (kit.OUT / (name + ".glb")).exists():
            print("around: there is no %s yet" % name)
            continue
        x, y, z, turn = kit.spec(name)["game"]["places"][0]
        for pattern in kit.spec(name)["game"].get("hide", []) if bridge else []:
            bridge.hide(pattern)
        for item in kit._import(kit.OUT / (name + ".glb")):
            item.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ item.matrix_world
            made.append(item)
    return made


def draw(name, clay=False):
    feet, at = VIEWS[name]
    stage = kit.Stage()
    stage.camera.data.clip_end = 1000.0
    surround(stage, look_span.Bridge(stage, {}, []))
    stage.look(feet if len(feet) == 3 else (*feet, kit.EYE_UP), at)
    bpy.context.view_layer.update()
    kit.WORK.mkdir(exist_ok=True)
    if clay:
        image, _passes = kit._seen(stage, 1280, 720, lambda p: kit._clay(p, stage.eye))
        kit._save(kit._smaller(image, 2), kit.WORK / ("around_%s_clay.png" % name))
        print("pictures: %s" % (kit.WORK / ("around_%s_clay.png" % name)))
        return
    lit, passes = kit._seen(stage, 1280, 720, lambda p: kit.game_light(p, stage.eye, (*feet, 0.0) if len(feet) == 2 else None))
    for tag, strength in (("", 1.0), ("_bright", BRIGHT)):
        file = kit.WORK / ("around_%s%s.png" % (name, tag))
        kit._save(kit._smaller(in_fog(lit, passes, stage, strength), 2), file)
        print("pictures: %s" % file)


if __name__ == "__main__":
    for word in sys.argv[sys.argv.index("--") + 1:]:
        kind, _colon, view = word.rpartition(":")
        draw(view, clay=kind == "clay")
