"""between.py: does a limb swing round between two frames? For each clip of a figure: how far a point at frame f + 1/2 lies from the middle of its places at f and f + 1.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/tools/between.py -- out/grappler_d.glb [clip ...]

Each frame alone can look right while a leg turns once round its own axis between two of them (seen in the hatchling's gallop: 80 cm wide). A game draws the
moments in between, so it shows. More than 10 cm is named, with the bones it happens to; exit code 1 then. Fast cloth and hands reach 8 cm without any fault.
"""
import sys

import bpy
import numpy as np

LIMIT = 0.10


def test(file, only=()):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = 30
    bpy.ops.import_scene.gltf(filepath=file)
    rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    body = next(o for o in bpy.data.objects if o.type == "MESH" and o.parent == rig)
    names = {g.index: g.name for g in body.vertex_groups}
    own = np.array([max(((g.weight, g.group) for g in v.groups), default=(0, 0))[1] for v in body.data.vertices])
    clips = {t.name.split(".")[0]: t.strips[0].action for t in rig.animation_data.nla_tracks if t.strips}
    for track in list(rig.animation_data.nla_tracks):
        rig.animation_data.nla_tracks.remove(track)

    def at(f):
        scene.frame_set(int(f), subframe=f - int(f))
        mesh = body.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        spots = np.empty(len(mesh.vertices) * 3)
        mesh.vertices.foreach_get("co", spots)
        return spots.reshape(-1, 3)

    good = True
    for name, action in clips.items():
        if only and name not in only:
            continue
        rig.animation_data.action = action
        if action.slots:
            rig.animation_data.action_slot = action.slots[0]
        first, last = (int(round(f)) for f in action.frame_range)
        bad, most, before = [], 0.0, at(first)
        for f in range(first, last):
            after = at(f + 1)
            off = np.linalg.norm(at(f + 0.5) - (before + after) / 2.0, axis=1)
            before, most = after, max(most, float(off.max()))
            if off.max() > LIMIT:
                found, many = np.unique(own[off > LIMIT], return_counts=True)
                bad.append("frame %d: %.2f m, %s" % (f - first, off.max(), ", ".join("%s %d" % (names[n], k) for n, k in zip(found, many))))
        print("between: %-11s %3d frames, at most %.3f m%s" % (name, last - first, most, "".join("\n    " + b for b in bad)))
        good = good and not bad
    return good


if __name__ == "__main__":
    words = sys.argv[sys.argv.index("--") + 1:]
    sys.exit(0 if test(words[0], words[1:]) else 1)
