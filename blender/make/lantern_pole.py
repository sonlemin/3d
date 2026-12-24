"""lantern_pole: the three poles that hold a lantern over the bridge, letters a, b and c: real dead trees of Poly Haven (CC0), bent and bound (make/real_branches.py says which and how).

    python3 <folder>/tools/base.py get dry_branches_medium_01:2k dead_quiver_trunk:2k dead_tree_trunk:2k dead_tree_trunk_02:2k
    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/lantern_pole.py -- lantern_pole_a lantern_pole_b lantern_pole_c

The origin is the foot on the side beam's top. `hang_point` is an empty where a lantern's wire lies in the rope loop: hang the lantern there by its own origin.
On the bridge from the town: a, c, b, a, c, b (POLES in make/night.py), so that no two neighbours are alike.
"""
import pathlib
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import bpy
import kit
import numpy as np
import real_branches
from mathutils import Vector


def open_folds(item, rounds=8):
    """A thinned scan has folds that lie flat on themselves, back to back: opens each by a millimetre or a few."""
    mesh = item.data
    for _k in range(rounds):
        mesh.calc_loop_triangles()
        spots = np.empty(len(mesh.vertices) * 3)
        mesh.vertices.foreach_get("co", spots)
        spots = spots.reshape(-1, 3)
        who = np.array([t.vertices[:] for t in mesh.loop_triangles])
        c = spots[who]
        way = np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0])
        size = np.linalg.norm(way, axis=1)
        way, moved = way / np.maximum(size, 1e-12)[:, None], set()
        for i in np.nonzero(size > 1e-9)[0]:
            near = (way[i + 1:] @ way[i] < -0.9998) & (np.abs((c[i + 1:, 0] - c[i, 0]) @ way[i]) < 3e-4) & (size[i + 1:] > 1e-9)
            near &= (c[i + 1:].min(1) <= c[i].max(0) + 1e-6).all(1) & (c[i + 1:].max(1) >= c[i].min(0) - 1e-6).all(1)
            for j in np.nonzero(near)[0] + i + 1:
                k = min((i, j), key=lambda n: size[n])
                sides = [np.linalg.norm(c[k, a] - c[k, b]) for a, b in ((1, 2), (2, 0), (0, 1))]
                corner = int(np.argmin(sides))                  # the corner over its shortest side: the fold's tip or its root
                if who[k, corner] not in moved:
                    moved.add(who[k, corner])
                    spots[who[k, corner]] += way[k] * max(0.0006, 0.05 * size[k] / max(sides))
        if not moved:
            return
        mesh.vertices.foreach_set("co", spots.astype(np.float32).ravel())
        mesh.update()


def pole(name):
    collection = kit.start(name)
    made = real_branches.whole("real_branch_" + name[-1], collection)
    open_folds(made)
    made.name = made.data.name = name
    near = [v.co for v in made.data.vertices if (v.co.xy - Vector((-2.375, 0.0))).length < 0.15 and v.co.z > 2.2]
    low = min(p.z for p in near)                                # the loop's lowest cord: the wire of the lantern runs over it
    under = [p for p in near if p.z < low + 0.012]
    hang = bpy.data.objects.new("hang_point", None)
    hang.empty_display_size = 0.05
    hang.location = (sum(p.x for p in under) / len(under), sum(p.y for p in under) / len(under), low + 0.018)
    collection.objects.link(hang)
    print("hang_point of %s: %s" % (name, [round(v, 3) for v in hang.location]))
    return kit.finish(name)


if __name__ == "__main__":
    good = [pole(word) for word in sys.argv[sys.argv.index("--") + 1:] or ["lantern_pole_" + letter for letter in "abc"]]
    sys.exit(0 if all(good) else 1)
