"""far_crest: what is left of a higher wall on top of the far pier: broken courses, highest at the left corner, a few stones at the right one.

    python3 <folder>/tools/base.py get moon_rock_02:1k moon_rock_05:1k moon_rock_06:1k rock_07:1k
    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/far_crest.py -- far_crest

What it does in the game: it is an outline. The far pier stands in the middle of nearly every look outward, a block of 7 x 4 x 5 m to the centimetre, and its
top was a line drawn with a ruler. The game keeps that block; these stones only stand on it. They say that the bridge was once held by something that is gone,
like the piers behind it (make/old_bridge.py). Nothing here is a sign: it is the same every night, it lies still, and no dust comes from it.

- High at the left, low at the right: the second pier of the old bridge stands behind the right end, and its arch has to stay free.
- The first stones stand 6 cm behind the wall's face, so that the ledge below them stays: from there the dust of a nest falls.
- Every stone is a scanned rock (rocks() of make/gate_real.py), blown up until it more than fills its place and pressed flat where another one lies on it.
  Where nothing lies, it keeps its own broken form.

Local axes: x as in the world, y 0 is the face of the pier (y 30 in the world), z 0 the deck.
"""
import math
import pathlib
import random
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import bmesh
import bpy
import gate_real
import kit
import numpy as np
from mathutils import Matrix, Vector

SEED = 17
COURSES = [2.86, 3.31, 3.66, 4.03, 4.36]                         # the beds: each course lies between two of them; the lowest sinks into the pier
FACE, DEEP = 0.06, 0.70                                          # where the front row begins, and where it ends
# (first course is 0, along, from, to, how much higher or lower its top lies). Rows: "x" the front, "l" the left side, "r" the right side
STONES = [(0, "x", -3.52, -2.70, 0.00), (0, "x", -2.70, -2.02, 0.02), (0, "x", -2.02, -1.20, 0.00), (0, "x", -1.20, -0.62, -0.10),
          (1, "x", -3.50, -2.96, 0.00), (1, "x", -2.96, -2.20, 0.00), (1, "x", -2.20, -1.50, -0.04),
          (2, "x", -3.47, -2.66, 0.00), (2, "x", -2.66, -2.16, 0.07), (3, "x", -3.40, -2.84, 0.05),
          (0, "l", 0.72, 1.52, 0.00), (0, "l", 1.52, 2.14, 0.02), (0, "l", 2.14, 2.98, 0.00), (0, "l", 2.98, 3.74, -0.06),
          (1, "l", 0.70, 1.26, 0.00), (1, "l", 1.26, 2.06, 0.05), (1, "l", 2.06, 2.66, -0.05), (2, "l", 0.74, 1.44, 0.04),
          (0, "x", 2.06, 2.78, 0.05), (0, "x", 2.78, 3.51, 0.00), (1, "x", 2.94, 3.47, -0.06), (0, "r", 0.72, 1.40, 0.02), (0, "r", 1.40, 2.20, -0.08)]
LOOSE = [((-0.18, 0.52, 3.02), (0.56, 0.44, 0.34), 14), ((0.92, 0.36, 3.00), (0.50, 0.40, 0.28), -9), ((0.35, 1.30, 3.05), (0.74, 0.52, 0.40), 25),
         ((-2.05, 1.62, 3.03), (0.62, 0.50, 0.38), 40), ((1.55, 1.10, 3.02), (0.46, 0.52, 0.32), 70)]      # fallen ones: middle, size, turned by


def pressed(raw, luck, used, low, high, free, loose=False):
    """One rock in the place low to high. `free`: the sides where nothing lies, as (axis, 1 or -1). Returns a closed bmesh, and how many rocks were tried."""
    low, high = np.array(low), np.array(high)
    centre, half = (low + high) / 2.0, (high - low) / 2.0
    walls = []
    for axis in range(3):
        for side in (-1.0, 1.0):
            n = np.zeros(3)
            n[axis] = side
            bare = (axis, int(side)) in free
            walls.append((n, side * centre[axis] + half[axis] - (0.035 if bare else 0.006), 0.075 if bare else 0.0))
    for attempt in range(60):
        levels, size = raw[(used + attempt) % len(raw)]
        spots, faces = levels["near" if half.max() > 0.38 else "mid"]
        order, turn = np.argsort(np.argsort(half)), np.zeros((3, 3))
        for mine, theirs in enumerate(np.argsort(size)):         # its longest side along the place's longest
            turn[int(np.where(order == mine)[0][0]), theirs] = luck.choice((-1.0, 1.0))
        if np.linalg.det(turn) < 0:
            turn[luck.randrange(3)] *= -1.0
        lean = np.array(Matrix.Rotation(math.radians(luck.uniform(-14, 14)), 3, Vector([luck.uniform(-1, 1) for _k in range(3)]).normalized()))
        p = spots @ turn.T @ lean.T
        p = np.sign(p) * np.abs(p) ** (0.92 if loose else 0.78)
        p = p * half * ((1.04 if loose else 1.22) + 0.03 * (attempt % 12)) + centre
        for n, d, swell in walls:
            if swell:
                over = np.maximum(p @ n - d, 0.0)
                p = p - (over - swell * (1.0 - np.exp(-over / swell)))[:, None] * n
        for _pass in range(4):
            for n, d, swell in walls:
                p = p - np.maximum(p @ n - d - swell, 0.0)[:, None] * n
        made = bmesh.new()
        verts = [made.verts.new(q) for q in p]
        for f in faces:
            try:
                made.faces.new([verts[k] for k in f])
            except ValueError:
                pass
        bmesh.ops.remove_doubles(made, verts=made.verts, dist=0.006)
        bmesh.ops.dissolve_degenerate(made, edges=made.edges, dist=0.004)
        bmesh.ops.dissolve_limit(made, angle_limit=math.radians(3.0), verts=made.verts, edges=made.edges)
        bmesh.ops.triangulate(made, faces=made.faces)
        bmesh.ops.dissolve_degenerate(made, edges=made.edges, dist=0.003)
        bmesh.ops.recalc_face_normals(made, faces=made.faces)
        good = all(len(e.link_faces) == 2 for e in made.edges) and len(made.faces) > 20 and all(f.calc_area() > 2e-7 for f in made.faces)
        folded = sum(f.calc_area() for f in made.faces for n, d, swell in walls if f.normal.dot(Vector(n)) < -0.5 and all(abs(v.co.dot(Vector(n)) - d - swell) < max(0.005, 0.6 * swell) for v in f.verts))
        if good and folded < 1e-4 and made.calc_volume() > (0.40 if loose else 0.66) * np.prod(2.0 * half) and len(kit.islands(made)) == 1:
            return made, attempt + 1
        made.free()
    raise RuntimeError("no rock fits %s to %s" % (low, high))


def build(name):
    collection, raw, luck, used, parts = kit.start(name, reference=False), gate_real.rocks(), random.Random(SEED), 0, []

    def lay(made, move=None):
        if move is not None:
            bmesh.ops.transform(made, matrix=move, verts=made.verts)
        mesh = bpy.data.meshes.new("stone")
        made.to_mesh(mesh)
        made.free()
        mesh.materials.append(kit.material("stone_dark"))
        item = bpy.data.objects.new("stone", mesh)
        collection.objects.link(item)
        kit.crisp(item, 38.0)
        parts.append(item)

    for course, row, start, stop, more in STONES:
        above = [(a, b) for c, r, a, b, _m in STONES if c == course + 1 and r == row]
        beside = [(a, b) for c, r, a, b, _m in STONES if c == course and r == row]
        along = 0 if row == "x" else 1
        free = {(2, 1)} if not any(a < stop - 0.15 and b > start + 0.15 for a, b in above) else set()
        free |= {(along, side) for side, end in ((-1, start), (1, stop)) if not any(abs(end - (b if side < 0 else a)) < 0.02 for a, b in beside)}
        side = luck.uniform(-0.02, 0.02)
        if row == "x":
            low, high = (start, FACE + side, COURSES[course]), (stop, DEEP + side + luck.uniform(-0.05, 0.12), COURSES[course + 1] + more)
            free |= {(1, -1), (1, 1)}
        else:
            x = (-3.50 + side, -2.86 + side) if row == "l" else (2.90 + side, 3.49 + side)
            low, high = (x[0], start, COURSES[course]), (x[1], stop, COURSES[course + 1] + more)
            free |= {(0, -1), (0, 1)}
        made, tried = pressed(raw, luck, used, low, high, free)
        used += tried
        middle = Vector([(a + b) / 2.0 for a, b in zip(low, high)])
        tilt = luck.choice((-1, 1)) * luck.uniform(3.0, 6.5) if (2, 1) in free else luck.uniform(-1.8, 1.8)      # what nothing holds down any more has moved
        settled = Matrix.Rotation(math.radians(tilt), 4, Vector([luck.uniform(-1, 1) for _k in range(3)]).normalized())
        lay(made, Matrix.Translation(middle) @ settled @ Matrix.Translation(-middle))
    for middle, size, turned in LOOSE:
        half = [s / 2.0 for s in size]
        made, tried = pressed(raw, luck, used, [-h for h in half], half, {(k, s) for k in range(3) for s in (-1, 1)}, loose=True)
        used += tried
        lay(made, Matrix.Translation(middle) @ Matrix.Rotation(math.radians(turned), 4, "Z") @ Matrix.Rotation(math.radians(luck.uniform(-12, 12)), 4, "X"))
    whole = kit.join(parts, name)
    kit.unwrap(whole, grain="x")
    print("far_crest: %d stones" % len(parts))
    return whole


if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    good = True
    for name in names or ["far_crest"]:
        build(name)
        good = kit.finish(name) and good
    sys.exit(0 if good else 1)
