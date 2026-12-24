"""six.py: a model seen from six sides, all at one scale: the builder's sheet. Sonlm, 2026-12-23: "make a six faced ... from right left, forward backward. Up down".

    blender --background --factory-startup --python-exit-code 1 --python <folder>/tools/six.py -- <out folder> lantern_a wooden_axe_03.gltf fort.gltf#wall_1 ...

A name is looked up with its surface first (work/scanned/whole/ from tools/surfaced.py, then work/scanned/), then in out/, then in work/. `#part` draws only the objects whose name begins so.
Front is what faces -y, as for every model here (for a .glb: +z). Writes <out folder>/<name>.png: front, right, back / left, top, bottom.
Put the sheet of a real thing beside the sheet of the model that is built after it, and compare side by side: outline, thickness, joints, wear. A figure with bones is shown as it was built, at rest.
"""
import math
import os
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
import kit
import numpy as np
from mathutils import Matrix, Vector

SIDES = {"front": (0, -1, 0), "right": (1, 0, 0), "back": (0, 1, 0), "left": (-1, 0, 0), "top": (0, 0, 1), "bottom": (0, 0, -1)}   # from where one looks
ORDER, SIZE = ("front", "right", "back", "left", "top", "bottom"), 400


def find(word):
    path = pathlib.Path(word)
    for there in (path, kit.DRESSED / "whole" / (word + ".glb"), kit.DRESSED / (word + ".glb"), kit.OUT / (word + ".glb"), kit.WORK / (word + ".glb")):
        if there.is_file():
            return there
    raise SystemExit("six.py: no model called " + word)


def stage():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    r = scene.render
    r.engine, r.resolution_x, r.resolution_y, r.film_transparent = "CYCLES", SIZE, SIZE, False
    r.image_settings.file_format, scene.view_settings.view_transform = "PNG", "Standard"
    c = scene.cycles                                                       # no shaders to compile: two seconds a side, also beside other work
    c.samples, c.use_denoising, c.max_bounces, c.transparent_max_bounces, c.use_adaptive_sampling = 16, True, 3, 6, True
    scene.world = bpy.data.worlds.new("w")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.42, 0.44, 0.48, 1.0)
    scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.55
    eye = bpy.data.objects.new("eye", bpy.data.cameras.new("eye"))
    eye.data.type = "ORTHO"
    scene.collection.objects.link(eye)
    scene.camera = eye
    for turn, tilt, strength in ((-38, -42, 3.4), (55, -8, 1.1)):          # the light goes with the eye: every side is lit alike
        lamp = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
        lamp.data.energy, lamp.data.angle = strength, 0.15
        lamp.parent = eye
        lamp.rotation_euler = (math.radians(tilt), math.radians(turn), 0.0)
        scene.collection.objects.link(lamp)
    return scene, eye


def sheet(word, folder):
    name, _hash, part = word.partition("#")
    path = find(name)
    scene, eye = stage()
    before = set(scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    items = [o for o in scene.objects if o not in before and o.type == "MESH" and not o.name.startswith("Icosphere")]     # the importer's drawing of a bone
    for rig in [o for o in scene.objects if o.type == "ARMATURE"]:         # a figure stands still, as it was built, and not in the first moment of a move
        rig.data.pose_position = "REST"
    try:
        hidden = kit.spec(path.stem).get("off", [])                        # what is hidden at first, like the light in the seams of a shut lantern
    except (KeyError, SystemExit, ValueError):
        hidden = []                                                        # not one of ours
    for other in [o for o in items if o.name.split(".")[0] in hidden]:
        items.remove(other)
        bpy.data.objects.remove(other)
    if part:
        for other in [o for o in items if not o.name.startswith(part)]:
            items.remove(other)
            bpy.data.objects.remove(other)
    bpy.context.view_layer.update()
    corners = np.array([o.matrix_world @ Vector(c) for o in items for c in o.bound_box])
    low, high = corners.min(0), corners.max(0)
    middle, size = Vector((low + high) / 2.0), high - low
    eye.data.ortho_scale, far = float(size.max()) * 1.06, float(size.max()) * 3.0
    eye.data.clip_end = far * 3.0
    tiles = []
    for side in ORDER:
        way = Vector(SIDES[side])
        look = (-way).to_track_quat("-Z", "Y").to_matrix().to_4x4() if abs(way.z) < 0.5 else Matrix.Rotation(0.0 if way.z > 0 else math.pi, 4, "X")
        eye.matrix_world = Matrix.Translation(middle + way * far) @ look
        scene.render.filepath = str(folder / ("_side_%d.png" % os.getpid()))
        bpy.ops.render.render(write_still=True)
        image = bpy.data.images.load(scene.render.filepath, check_existing=False)
        tiles.append(np.array(image.pixels[:], dtype=np.float32).reshape(SIZE, SIZE, 4)[::-1, :, :3])
        bpy.data.images.remove(image)
    (folder / ("_side_%d.png" % os.getpid())).unlink()
    whole = np.concatenate([np.concatenate(tiles[:3], 1), np.concatenate(tiles[3:], 1)])
    whole[SIZE - 1:SIZE + 1] = 0.35
    whole[:, SIZE - 1:SIZE + 1] = whole[:, 2 * SIZE - 1:2 * SIZE + 1] = 0.35
    short = (pathlib.Path(name).stem + ("_" + part if part else "")).replace("_1k", "")
    made = bpy.data.images.new("sheet", whole.shape[1], whole.shape[0], alpha=False)
    made.colorspace_settings.name = "Non-Color"
    made.pixels.foreach_set(np.dstack([whole, np.ones(whole.shape[:2])]).astype(np.float32)[::-1].ravel())
    made.filepath_raw, made.file_format = str(folder / (short + ".png")), "PNG"
    made.save()
    faces = sum(len(p.vertices) - 2 for o in items for p in o.data.polygons)
    print("six: %s: %.0f x %.0f x %.0f cm, %d triangles, %d objects: %s" % (short, *(size * 100.0), faces, len(items), " ".join(o.name for o in items[:40])), flush=True)


if __name__ == "__main__":
    words = sys.argv[sys.argv.index("--") + 1:]
    folder = pathlib.Path(words[0])
    folder.mkdir(parents=True, exist_ok=True)
    for word in words[1:]:
        sheet(word, folder)
