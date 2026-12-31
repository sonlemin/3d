"""arms_night.py: the moments of the arms' work for make/look_night.py, each on the bridge from the player's own eye: the group "arms_work".

    ../ink/night_new.sh arms_work:d            all of them;   arms_work:d:3   only the third
"""
import math
import sys
import types

MOMENTS = (("idle-loop", 0.0), ("hammer_strike", 0.20), ("rope_haul", 1.20), ("build", 1.60), ("rope_strip", 0.90))      # clip, second
FEET = (0.25, 13.3)


def views():
    """[(feet, where the eye looks, no crop)]: as steep as the clip itself says."""
    import kit
    about, out = kit.spec("arms")["animations"], []
    for clip, _second in MOMENTS:
        look = math.radians(about[clip].get("look", -8.0))
        out.append((FEET, (FEET[0], FEET[1] + 3.0 * math.cos(look), kit.EYE_UP + 3.0 * math.sin(look)), None))
    return out


def at_night(k):
    import bpy
    import hands
    scene = bpy.context.scene
    world = types.SimpleNamespace(scene=scene, eye=scene.camera)
    clip, second = MOMENTS[k]
    hands.take(world, "arms", clip=clip, second=second)
    world.held.mist["finer"] = 1080.0 / (getattr(sys.modules["__main__"], "WIDE", 1560) * 9 / 16)
    return world
