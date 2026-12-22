"""Close-ups of the joints: post, beam, planks and ropes together, from out/*.glb. It makes no model.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/look_close.py -- <view> [<view> ...]

Writes work/<view>.png. For the eyes of whoever builds or judges; look_span.py draws the whole bridge. A view in VIEWS:
what stands on the bridge, the feet (None: no lantern), the eye, the target, its angle, how it is drawn.
"""
import math
import pathlib
import sys

import bpy
import numpy as np
from mathutils import Matrix

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import kit

PLANKS = [15.3125 + .625 * k for k in range(8)]


def section(low, posts=("rail_post_a", "rail_post_b", "rail_post_b", "rail_post_a"), beams=("side_beam_a", "side_beam_b"), planks=True, ropes=(True, True)):
    """[(file, x, y, z, turn)] of one section that begins at y `low`. Posts: right near, right far, left near, left far."""
    out = [(beams[0], 2.375, low + 2.5, -.23, 0), (beams[1], -2.375, low + 2.5, -.23, 180)]
    for name, x, y, turn in zip(posts, (2.5, 2.5, -2.5, -2.5), (low + .05, low + 4.95, low + .05, low + 4.95), (0, 0, 180, 180)):
        out.append((name, x, y, .55, turn))
    if planks:
        out += [("plank_" + "abcab"[(k + int(low)) % 5], 0, low - 15 + y, -.04, 180 * (k % 2)) for k, y in enumerate(PLANKS)]
    for side, there in zip((1, -1), ropes):
        if there:
            out.append(("rail_rope", 2.5 * side, low + 2.5, 1.0, 0 if side > 0 else 180))
    return out


WHOLE = section(15) + section(10) + section(20)
OPEN = section(15, planks=False) + section(10) + section(20)
BARE = section(15, ropes=(False, True)) + section(10) + section(20)
PAIR = [("rail_post_a", 2.5, 15.05, .55, 0), ("rail_post_b", 2.5, 14.95, .55, 0), ("side_beam_a", 2.375, 17.5, -.23, 0), ("side_beam_b", 2.375, 12.5, -.23, 0)]
TURNED = [("rail_post_a", 2.5, 15.05, .55, 180), ("rail_post_b", 2.5, 14.95, .55, 180), ("side_beam_a", 2.375, 17.5, -.23, 0), ("side_beam_b", 2.375, 12.5, -.23, 0)]
ROPES = [("rail_rope", 2.5, 17.5, 1.0, 0), ("rail_rope", 2.5, 12.5, 1.0, 0)]
FALLEN = section(10) + section(20) + [("gap_rope", 0, 17.5, -.1, 0)]
CLIMBED = WHOLE + [("hook_line", 2.55, 17.5, 1.0, 0), ("hook_line", 2.55, 17.5, 0.0, 0)]
VIEWS = {
    "gap_deck": (FALLEN, (.7, 14.0, 0), (.7, 14.0, 1.6), (0, 17.3, -.45), 60, "lit"),
    "gap_deck_print": (FALLEN, (.7, 14.0, 0), (.7, 14.0, 1.6), (0, 17.3, -.45), 60, "woodcut"),
    "gap_hang": (FALLEN, (0, 16.3, -2.4), (0, 16.3, -.8), (0, 18.4, -.42), 75, "lit"),
    "gap_hang_clay": (FALLEN, None, (0, 16.3, -.8), (0, 18.4, -.42), 75, "clay"),
    "gap_hang_print": (FALLEN, (0, 16.3, -2.4), (0, 16.3, -.8), (0, 18.4, -.42), 75, "woodcut"),
    "gap_up": (FALLEN, (.12, 17.2, -2.4), (.12, 17.2, -.8), (0, 17.75, -.48), 60, "lit"),
    "gap_far_end": (FALLEN, (.1, 18.9, -2.4), (.1, 18.9, -.8), (0, 20.05, -.12), 60, "lit"),
    "gap_near_end": (FALLEN, (.1, 16.1, -2.4), (.1, 16.1, -.8), (0, 14.95, -.12), 60, "lit"),
    "hook": (CLIMBED, (1.5, 16.3, 0), (1.5, 16.3, 1.6), (2.52, 17.5, .75), 45, "lit"),
    "hook_print": (CLIMBED, (1.5, 16.3, 0), (1.5, 16.3, 1.6), (2.52, 17.5, .75), 45, "woodcut"),
    "hook_over": (CLIMBED, (2.0, 17.2, 0), (2.0, 17.2, 1.6), (2.6, 17.55, .2), 70, "lit"),
    "hook_seam": (CLIMBED, (2.2, 17.2, -1.2), (3.05, 17.1, .25), (2.55, 17.5, 0), 30, "lit"),
    "hook_seam_clay": (CLIMBED, None, (3.05, 17.1, .25), (2.55, 17.5, 0), 30, "clay"),
    "hook_clay": (CLIMBED, None, (1.5, 16.3, 1.6), (2.52, 17.5, .75), 45, "clay"),
    "seam": (ROPES, (1.7, 14.6, 0), (1.7, 14.6, 1.6), (2.5, 15.0, 1.0), 20, "lit"),
    "seam_clay": (ROPES, None, (1.7, 14.6, 1.6), (2.5, 15.0, 1.0), 20, "clay"),
    "heads": (PAIR + ROPES, (1.5, 14.3, 0), (1.5, 14.3, 1.6), (2.5, 15.0, .96), 26, "lit"),
    "heads_clay": (PAIR + ROPES, None, (1.5, 14.3, 1.6), (2.5, 15.0, .96), 26, "clay"),
    "heads_bare": (PAIR, (1.5, 14.3, 0), (1.5, 14.3, 1.6), (2.5, 15.0, .96), 26, "lit"),
    "heads_bare_clay": (PAIR, None, (1.5, 14.3, 1.6), (2.5, 15.0, .96), 26, "clay"),
    "heads_turned": (TURNED + ROPES, (1.5, 14.3, 0), (1.5, 14.3, 1.6), (2.5, 15.0, .96), 26, "lit"),
    "heads_turned_bare": (TURNED, (1.5, 14.3, 0), (1.5, 14.3, 1.6), (2.5, 15.0, .96), 26, "lit"),
    "walk": (WHOLE, (.8, 13.4, 0), (.8, 13.4, 1.6), (2.5, 15.4, .75), 75, "lit"),
    "walk_print": (WHOLE, (.8, 13.4, 0), (.8, 13.4, 1.6), (2.5, 15.4, .75), 75, "woodcut"),
    "middle": (WHOLE, (0, 13.2, 0), (0, 13.2, 1.6), (.35, 17.5, .75), 75, "lit"),
    "middle_print": (WHOLE, (0, 13.2, 0), (0, 13.2, 1.6), (.35, 17.5, .75), 75, "woodcut"),
    "joint": (WHOLE, (1.3, 13.9, 0), (1.3, 13.9, 1.6), (2.5, 15.0, .85), 42, "lit"),
    "joint_clay": (WHOLE, (1.3, 13.9, 0), (1.3, 13.9, 1.6), (2.5, 15.0, .85), 42, "clay"),
    "joint_print": (WHOLE, (1.3, 13.9, 0), (1.3, 13.9, 1.6), (2.5, 15.0, .85), 42, "woodcut"),
    "bare": (BARE, (1.3, 13.9, 0), (1.3, 13.9, 1.6), (2.5, 15.0, .85), 42, "lit"),
    "bare_far": (BARE, (.8, 17.2, 0), (.8, 17.2, 1.6), (2.5, 19.7, .75), 60, "lit"),
    "edge": (OPEN, (2.2, 13.9, 0), (2.2, 13.9, 1.6), (2.45, 15.3, .1), 75, "lit"),
    "edge_clay": (OPEN, (2.2, 13.9, 0), (2.2, 13.9, 1.6), (2.45, 15.3, .1), 75, "clay"),
    "under": (OPEN, (1.6, 17.2, -2.4), (1.6, 17.2, -.8), (2.5, 15.0, -.1), 75, "lit"),
    "outside": (WHOLE, None, (4.4, 13.6, .9), (2.5, 15.1, .2), 50, "clay"),
    "outside_low": (WHOLE, None, (3.7, 14.4, -.9), (2.5, 15.05, -.2), 50, "clay"),
    "deckside": (WHOLE, None, (.6, 14.7, 1.2), (2.5, 15.05, .55), 42, "clay"),
    "left": (WHOLE, (-1.2, 13.9, 0), (-1.2, 13.9, 1.6), (-2.5, 15.2, .8), 55, "lit"),
    "splice": (WHOLE, (1.3, 15.6, 0), (1.3, 15.6, 1.6), (2.5, 16.55, 1.0), 32, "lit"),
    "splice_clay": (WHOLE, None, (1.3, 15.6, 1.6), (2.5, 16.55, 1.0), 32, "clay"),
    "splice_print": (WHOLE, (1.3, 15.6, 0), (1.3, 15.6, 1.6), (2.5, 16.55, 1.0), 32, "woodcut"),
    "arm": (WHOLE, (2.0, 16.0, 0), (2.0, 16.0, 1.6), (2.5, 16.5, 1.0), 60, "lit"),
    "far": (WHOLE, (0, 12.6, 0), (0, 12.6, 1.6), (2.5, 16.3, 1.0), 30, "lit"),
}


def draw(name, size=(1280, 720)):
    pieces, feet, eye, at, angle, style = VIEWS[name]
    stage = kit.Stage()
    gone = ("S2_", "S3_", "S4_") if any(p[2] > 20 for p in pieces) else ("S3_", "S4_")
    for item in kit._import(kit.REFERENCE / "graybox_bridge.glb"):
        item.hide_render = any(item.name.startswith(g) for g in gone)
    first = {}
    for file, x, y, z, turn in pieces:
        if not (kit.OUT / (file + ".glb")).exists():
            continue
        if file not in first:
            first[file] = kit._import(kit.OUT / (file + ".glb"))[0]
            item = first[file]
            rest = item.matrix_world.copy()
            first[file + "/rest"] = rest
        else:
            item = first[file].copy()
            stage.scene.collection.objects.link(item)
        item.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ first[file + "/rest"]
    bpy.context.view_layer.update()
    stage.look(eye, at, angle=math.radians(angle))
    passes = stage.buffers(*size)
    if style == "clay":
        image = kit._clay(passes, stage.eye, passes["colour"])
    else:
        image = kit.game_light(passes, stage.eye, feet)
        if style == "woodcut":
            image = kit._woodcut(passes, stage.eye, image)
    kit._save(kit._smaller(image, 2), ROOT / "work" / (name + ".png"))
    print("view:", ROOT / "work" / (name + ".png"))


if __name__ == "__main__":
    for view in sys.argv[sys.argv.index("--") + 1:]:
        draw(view)
