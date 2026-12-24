"""ribs: what carries the warden where planks are missing: seven riven poles on two ropes, one under the middle of each plank. They go with the last plank.

    ../ink/light.sh timeout 300 ../blender-5.2.6/blender --background --factory-startup --python-exit-code 1 --python make/ribs.py              out/ribs.glb with its clip, and the check
    ... -- quick            the same without the nine pictures
The finish: ../ink/dress_turn.sh ribs

Sonlm played the gray game and said: "i am at 1 plank and can still walk through still look rather strange like i am walking on air." By the rule a section carries as long as one plank lies on it.
So here is what one walks on: a rope ladder, hung level under the planks. As long as the deck is whole nobody sees it: each pole lies under the middle of its plank.

After real things. "Mr Colin Shakespear's Portable Rope Bridge", engraving by J. H. Kernot after C. Varley, Wellcome Collection, public domain (https://wellcomecollection.org/works/ad42umx9): ropes
from bank to bank, hauled tight, and on them a floor of thin poles (figures 1 and 6), strung one beside the other on two cords near their ends. Here the floor is only every sixth pole of it. The lashings
and the way it falls are those of a rope ladder. Riven poles: young stems split once down the middle with froe and wedge, as fence rails and hurdles are made of them: the split face runs with the
fibre, so it is never flat and winds a little, and the ends are cut slantwise with the axe. No picture is in the model.
Wood and rope: "Modular Wooden Pier" by Rico Cilliers, Poly Haven, CC0 (make/boards.py); iron: "Rust Coarse 01", Poly Haven, CC0.

How it holds. The two ropes run along the inner faces of the side beams, 15 cm before them. At each corner an eye in the rope's end hangs on an iron hook in the beam, and nothing but the pull keeps it
there. The hooks sit 5 cm higher than the ropes run: the planks press the poles down and draw both ropes tight. The last plank gone, nothing presses: the eyes slip off the hooks, on the town's side
first, and the whole swings down like the rope ladder it is.
Under plank 1 (the far one) there is none: there lies the timber with the carved name (`name_timber`, its top at z -0.15), and the ropes run over it.

Bones: pole_0 (town side) to pole_6, and for each rope its two ends and seven places between the poles. The hooks stay (bone `base`).
"""
import math
import pathlib
import random
import sys

HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(HERE / "tools"), str(HERE / "make")]
import numpy as np

NAME, FPS = "ribs", 30
PLANK = lambda k: -2.1875 + 0.625 * k                    # y of a plank's middle, from the town side on
COUNT = 7
TOP, THICK = -0.098, 0.030                               # z of the poles' flat side; the ropes
ROPE = 2.10                                              # x of the two ropes
HOOK_Y, HOOK_Z = 2.335, -0.1155                          # where the eyes hang
HALF = 2.205                                             # x of the poles' ends, about
LONG = 1.2                                               # seconds of the clip
SIDES = (-1.0, 1.0)
G = 9.81


# ------------------------------------------------------------------------------------------------ the form
class Pole:
    """One riven pole, half round, its split face up: where it runs, how wide and how deep it is at each x."""

    def __init__(self, k):
        c = random.Random(40 + 7 * k)
        self.k, self.butt = k, 1.0 if k % 2 else -1.0                                        # the thick ends lie to the left and to the right by turns
        self.ends = [-HALF - c.uniform(-0.02, 0.025), HALF + c.uniform(-0.02, 0.025)]
        self.bow = (c.uniform(0.010, 0.026) * c.choice((-1, 1)), c.uniform(-0.6, 0.6), c.uniform(0.004, 0.012), c.uniform(0, 6.28), c.uniform(0.002, 0.005), c.uniform(0, 6.28))
        self.wide = (c.uniform(0.045, 0.050), c.uniform(0.034, 0.039))                       # half of it, at the butt and at the tip
        self.wind = (c.uniform(-3.0, 3.0), c.uniform(-5.0, 5.0))                             # degrees: how the split face lies, and how much it winds from end to end
        self.knots = [(x, c.choice((-1, 1)), c.uniform(0.006, 0.011)) for x in (c.uniform(-1.9, -0.9), c.uniform(-0.6, 0.5), c.uniform(0.9, 1.9))]
        self.chance = c

    def at(self, x):
        """Middle of the split face (y, z), half its width to either side, how deep the round side goes, how it lies (radians)."""
        u = x / HALF
        a, p, b, q, d, r = self.bow
        y = PLANK(self.k) + a * math.cos(math.pi / 2 * (u + p) * 0.95) - a * 0.6 + b * math.sin(3.7 * u + q)
        z = TOP - 0.004 + d * math.sin(2.9 * u + r)
        share = 0.5 + 0.5 * u * self.butt
        half = self.wide[1] + (self.wide[0] - self.wide[1]) * share
        sides = [half + sum(m * math.exp(-((x - at) / 0.055) ** 2) for at, side, m in self.knots if side == s) for s in (-1, 1)]
        return y, z, sides, half * 1.02, math.radians(self.wind[0] + self.wind[1] * u)

    def low(self, x):
        """z of its underside there."""
        _y, z, _sides, deep, _wind = self.at(x)
        return z - deep

    def mesh(self):
        """The bmesh, its UVs in metres of two photographs: (made, faces of the split side)."""
        import bmesh
        import boards
        import real_traps
        from mathutils import Vector
        made, c = bmesh.new(), self.chance
        count = 10
        xs = sorted([self.ends[0] + (self.ends[1] - self.ends[0]) * n / (count - 1) for n in range(count)] + [at + d for at, _s, _m in self.knots for d in (0.0,)])
        # across: the split face with a ridge and a hollow, then the bark side
        round_ = [(0.94, -0.38), (0.62, -0.83), (0.0, -1.0), (-0.62, -0.83), (-0.94, -0.38)]
        rings, marks = [], []
        for n, x in enumerate(xs):
            y, z, sides, deep, wind = self.at(x)
            end = -1.0 if n == 0 else 1.0 if n == len(xs) - 1 else 0.0
            a, b = 0.0035 * boards.noise(np.array([x * 2.3 + 9 * self.k]), np.array([0.5]), 5)[0], -0.0045 * boards.noise(np.array([x * 1.9 + 5 * self.k]), np.array([2.5]), 6)[0]
            wave = [c.uniform(-0.0022, 0.0022) for _k in range(2)]
            ring = [(-sides[0] + wave[0], 0.0), (-sides[0] * 0.35, a), (sides[1] * 0.40, b), (sides[1] + wave[1], 0.0)] + [((sides[1] if p > 0 else sides[0]) * p, deep * q) for p, q in round_]
            row, mark = [], []
            for p, q in ring:
                back = -end * 0.75 * max(0.0, -q) + (-end * 0.10 * max(0.0, -q) * 0)          # cut slantwise from below with the axe
                spot = Vector((x + back, y + p * math.cos(wind) - q * math.sin(wind), z + p * math.sin(wind) + q * math.cos(wind)))
                row.append(made.verts.new(spot))
                mark.append(spot.x)
            rings.append(row)
            marks.append((mark, ring))
        layer = made.loops.layers.uv.new("UVMap")
        keep = {}
        flat = real_traps.patch("beam", (1, 4, 2, 0, 3, 6, 9)[self.k], 4.4)      # not board 7: another piece lies in the middle of its photograph
        bark = real_traps.patch("pole", self.k, 4.4)
        materials = [flat[0], bark[0]]
        reach = [min(1.0, (one[2] - one[1] - 0.03) / 4.45) for one in (flat, bark)]               # a board of the photograph that is shorter than the pole is drawn out along its grain
        start = [flat[1] + c.random() * max(0.0, flat[2] - flat[1] - 4.45), bark[1] + c.random() * max(0.0, bark[2] - bark[1] - 4.45)]
        side = [flat[3] + c.uniform(0.05, 0.95) * max(0.0, flat[4] - flat[3] - 0.13), bark[3] + (0.06 + 0.12 * self.k) % 0.8 * max(0.0, bark[4] - bark[3] - 0.2)]
        many = len(rings[0])
        for n in range(len(rings) - 1):
            for i in range(many):
                j = (i + 1) % many
                top = i < 3
                face = made.faces.new((rings[n][i], rings[n][j], rings[n + 1][j], rings[n + 1][i]))
                face.material_index = 0 if top else 1
                for vert, (r, e) in zip(face.verts, ((n, i), (n, i + 1), (n + 1, i + 1), (n + 1, i))):
                    mark, ring = marks[r]
                    if top:
                        v = side[0] + 0.05 + ring[e][0]
                    else:
                        v = side[1] + sum(math.dist(ring[m % many], ring[(m + 1) % many]) for m in range(3, e))
                    keep[(face, vert)] = (start[1 - top] + (mark[e % many] - xs[0]) * reach[1 - top], v)
        for ring, n in ((rings[0][::-1], 0), (rings[-1], len(rings) - 1)):
            face = made.faces.new(ring)
            face.material_index = 0
            for vert in face.verts:
                p, q = marks[n][1][rings[n].index(vert)]
                keep[(face, vert)] = (start[0] + 0.4 + q * 1.2, side[0] + 0.05 + p)
        for face in made.faces:
            for loop in face.loops:
                loop[layer].uv = keep[(face, loop.vert)]
        bmesh.ops.triangulate(made, faces=made.faces)
        bmesh.ops.recalc_face_normals(made, faces=made.faces)
        return made, materials


POLES = [Pole(k) for k in range(COUNT)]
BONES = ["base"] + ["pole_%d" % k for k in range(COUNT)] + ["rope_%s_%s" % (s, n) for s in "lr" for n in ["near", *range(COUNT), "far"]]


def rope_line(s):
    """The places of one rope at rest: [(place, bone)]: its near end, then a pole and a place between by turns, its far end."""
    x = s * ROPE
    out = [(np.array((x, -HOOK_Y + 0.055, HOOK_Z - 0.002)), "near")]
    for k, pole in enumerate(POLES):
        out.append((np.array((x, pole.at(x)[0], pole.low(x) - THICK / 2 + 0.002)), "pole_%d" % k))
        if k + 1 < COUNT:
            other = POLES[k + 1]
            b = np.array((x, other.at(x)[0], other.low(x) - THICK / 2 + 0.002))
            out.append(((out[-1][0] + b) / 2 - (0, 0, 0.002), k))
    b = np.array((x, HOOK_Y - 0.055, HOOK_Z - 0.002))
    out += [((out[-1][0] + b) / 2, COUNT - 1), (b, "far")]
    side = "l" if s < 0 else "r"
    return [(p, n if isinstance(n, str) and n.startswith("pole") else "rope_%s_%s" % (side, n)) for p, n in out]


LINES = [rope_line(s) for s in SIDES]
HEADS = np.zeros((len(BONES), 3))
for _k, _pole in enumerate(POLES):
    HEADS[1 + _k] = (0.0, _pole.at(0.0)[0], _pole.at(0.0)[1])
for _line in LINES:
    for _p, _n in _line:
        if _n.startswith("rope"):
            HEADS[BONES.index(_n)] = _p


def pieces(home, dark=False):
    """All pieces of the ribs in the collection `home`, each with its bones: [(object, bone or a list of shares for each ring of a rope)]."""
    import bpy
    import kit
    import real_traps
    m, out = real_traps.Made(23, home), []
    for k, pole in enumerate(POLES):
        made, materials = pole.mesh()
        mesh = bpy.data.meshes.new("pole")
        made.to_mesh(mesh)
        made.free()
        for one in materials:
            mesh.materials.append(one)
        item = bpy.data.objects.new("pole", mesh)
        home.objects.link(item)
        kit.crisp(item, 38.0)
        out.append((item, "pole_%d" % k))
        for s in SIDES:                                  # a square lashing: over the pole to either side of the rope, under the rope to either side of the pole
            x = s * ROPE
            y, z, sides, deep, _wind = pole.at(x)
            t, a = 0.013, THICK / 2 + 0.004
            high, low, near, far = z + t * 0.45, pole.low(x) - THICK - t * 0.25, y - sides[0] - t * 0.45, y + sides[1] + t * 0.45
            shift = m.chance.uniform(-0.006, 0.006)
            ring = [(x - a - shift, near, high - 0.002), (x - a + shift, far, high - 0.002), (x - a, far - 0.012, z - deep * 0.75), (x - a, far - 0.022, low + 0.008), (x + a, far - 0.022, low + 0.004),
                    (x + a, far - 0.012, z - deep * 0.75), (x + a + shift, far, high - 0.002), (x + a - shift, near, high - 0.002), (x + a, near + 0.012, z - deep * 0.75), (x + a, near + 0.022, low + 0.004),
                    (x - a, near + 0.022, low + 0.008), (x - a, near + 0.012, z - deep * 0.75)]
            out.append((m.rope(ring, t, sides=4, closed=True), "pole_%d" % k))
    for s, line in zip(SIDES, LINES):
        rings = []
        for n, (p, bone) in enumerate(line):
            before, after = line[n - 1] if n else None, line[n + 1] if n + 1 < len(line) else None
            if bone.startswith("pole"):                  # it runs level under the pole, then on to the next place
                for q, name in ((before, before[1]), (after, after[1])):
                    way = q[0] - p
                    rings.append((n + (0.18 if q is after else -0.18), p + way * min(0.5, 0.075 / np.linalg.norm(way)), ((bone, 0.8), (name, 0.2))))
                rings.append((n, p, ((bone, 1.0),)))
            else:
                rings.append((n, p, ((bone, 1.0),)))
                for q in (before, after):
                    if q is not None and np.linalg.norm(q[0] - p) > 0.25 and bone[-1] not in "rf":
                        rings.append((n + (0.45 if q is after else -0.45), p + (q[0] - p) * 0.45, ((bone, 0.55), (q[1], 0.45))))
        rings.sort(key=lambda r: r[0])
        out.append((m.rope([tuple(p) for _n, p, _b in rings], THICK, sides=6), [b for _n, _p, b in rings]))
        for e, name in ((-1.0, line[0][1]), (1.0, line[-1][1])):
            x, y = s * ROPE, e * HOOK_Y
            ring = [(x + 0.004 * math.cos(a), y - e * 0.016 - e * 0.040 * math.cos(a), HOOK_Z + 0.0195 * math.sin(a)) for a in (math.tau * n / 8 for n in range(8))]      # the eye: low, for the planks lie 3 cm over the hook
            out.append((m.rope(ring, 0.022, sides=5, closed=True), name))
            out.append((m.wound((x, y - e * 0.070, HOOK_Z - 0.002), (0.0, 1.0, 0.0), (THICK / 2 + 0.001, THICK / 2 + 0.001), 0.011, 2, step=0.05, sides=4), name))
            path = [(s * 2.262, y + e * 0.004, HOOK_Z), (s * (ROPE - 0.018), y + e * 0.004, HOOK_Z), (s * (ROPE - 0.030), y + e * 0.038, HOOK_Z + 0.004)]
            half = 0.0085
            out.append((m.sweep(path, [(-half, -half), (half, -half), (half, half), (-half, half)], "iron", taper=[1.25, 1.0, 0.6], crease=30.0), "base"))
            out.append((m.nail((s * 2.249, y + e * 0.004, HOOK_Z), (-s, 0.0, 0.0), 0.040, 14), "base"))
    return out


# ------------------------------------------------------------------------------------------------ the clip
def reckon(seconds=LONG, off=((0.10, 0.46), (0.17, 0.39)), seed=3):
    """How the ladder goes: points and links. `off`: when the near and the far eye of the left and of the right rope slip off their hooks. Gives back (turns, places) of every bone in each picture."""
    from trapdoor import carried, unit
    many, fine = int(round(seconds * FPS)) + 1, 24
    rest = np.array([[p for p, _n in line] for line in LINES])                                # 2 ropes, 16 places each
    names = [n for _p, n in LINES[0]]
    is_pole = np.array([n.startswith("pole") for n in names])
    weight = np.where(is_pole, 3.6, 0.22)
    long = np.linalg.norm(np.diff(rest, axis=1), axis=2) * 1.004
    span = np.linalg.norm(rest[1] - rest[0], axis=1)
    chance = np.random.default_rng(seed)
    p, dt = rest.copy(), 1.0 / (FPS * fine)
    speed = np.zeros_like(p)
    speed[:, is_pole, 2] = 0.16 + 0.10 * chance.random((2, is_pole.sum()))                    # what was pressed down springs up a little
    speed[:, :, 0] += chance.normal(0.0, 0.02, speed.shape[:2])
    free = 1.0 / weight
    out = [p.copy()]
    for f in range(1, many):
        for n in range(fine):
            t = (f - 1 + (n + 1) / fine) / FPS
            hold = np.tile(free, (2, 1))
            for s in (0, 1):
                hold[s, 0], hold[s, -1] = (0.0 if t < off[s][0] else free[0]), (0.0 if t < off[s][1] else free[-1])
            before = p.copy()
            speed[..., 2] -= G * dt
            speed *= 1.0 - 0.10 * dt
            p = p + np.where(hold[..., None] > 0, speed * dt, 0.0)
            for _r in range(24):
                for i in [*range(len(names) - 1), *range(len(names) - 2, -1, -1)][::1]:
                    way = p[:, i + 1] - p[:, i]
                    far = np.linalg.norm(way, axis=1)
                    share = hold[:, i] + hold[:, i + 1]
                    much = np.where((far > long[:, i]) & (share > 0), (far - long[:, i]) / np.maximum(far * share, 1e-9), 0.0)[:, None]      # a rope pulls, it does not push
                    p[:, i] += way * much * hold[:, i, None]
                    p[:, i + 1] -= way * much * hold[:, i + 1, None]
                way = p[1] - p[0]                                                             # the poles
                far = np.linalg.norm(way, axis=1)
                much = np.where(is_pole, (far - span) / np.maximum(far, 1e-9) / 2.0, 0.0)[:, None]
                p[0] += way * much
                p[1] -= way * much
            speed = (p - before) / dt
        out.append(p.copy())
    path = np.array(out)                                                                      # pictures, 2, 16, 3
    turns, spots = np.tile(np.eye(3), (many, len(BONES), 1, 1)), np.tile(HEADS, (many, 1, 1))
    along = np.zeros_like(path)
    along[:, :, 1:-1] = unit(path[:, :, 2:] - path[:, :, :-2])
    along[:, :, 0], along[:, :, -1] = unit(path[:, :, 1] - path[:, :, 0]), unit(path[:, :, -1] - path[:, :, -2])
    for f in range(1, many):                                                                  # what has weight does not turn over from one picture to the next
        along[f] = unit(along[f - 1] + (along[f] - along[f - 1]) * 0.55)
    across = unit(path[:, 1] - path[:, 0])
    pole = np.flatnonzero(is_pole)

    def frame(x, y):
        y = unit(y - x * (y * x).sum(-1, keepdims=True))
        return np.stack([x, y, np.cross(x, y)], -1)
    for k, i in enumerate(pole):
        now = frame(across[:, i], unit(along[:, 0, i] + along[:, 1, i]))
        back = now[0].T
        turn = now @ back
        middle = (path[:, 0, i] + path[:, 1, i]) / 2
        turns[:, 1 + k], spots[:, 1 + k] = turn, middle + np.einsum("fij,j->fi", turn, HEADS[1 + k] - middle[0])
    for s in (0, 1):
        for i in np.flatnonzero(~is_pole):
            b = BONES.index(LINES[s][i][1])
            near = pole[np.abs(pole - i).argmin()]
            y = along[:, s, i]
            x = unit(across[:, near] - y * (across[:, near] * y).sum(-1, keepdims=True))
            now = np.stack([x, y, np.cross(x, y)], -1)
            turns[:, b], spots[:, b] = now @ now[0].T, path[:, s, i]
    return turns, spots


def keys(turns, spots, near=3e-4):
    """The pictures that say something, for each bone: (which, turns; which, places), as trapdoor.put_moves() wants them."""
    from trapdoor import thin, to_quat
    turns, out = to_quat(turns) if turns.shape[-1] == 3 else turns, []
    for b in range(turns.shape[1]):
        one, two = thin(turns[:, b], near), thin(spots[:, b], near)
        out.append((one, turns[one, b], two, spots[two, b]))
    return out


def rigged(collection, bones, heads, items):
    """The bones in the collection, and the meshes on them. The helpers are those of make/trapdoor.py, told of these bones."""
    import trapdoor
    trapdoor.BONES, trapdoor.HEADS = list(bones), np.array(heads)
    rig = trapdoor.skeleton(collection)
    for item in items:
        change = item.modifiers.new("rig", "ARMATURE")
        change.object, item.parent = rig, rig
    return rig


def build(quick):
    import base
    import bpy
    import kit
    import trapdoor
    collection = kit.start(NAME, reference=False)
    cost, items = {}, []
    for item, bones in pieces(collection):
        kind = item.name.split(".")[0]
        cost[kind] = cost.get(kind, 0) + sum(len(f.vertices) - 2 for f in item.data.polygons)
        items.append(trapdoor.follow(item, bones))
    print("ribs: %d triangles: %s; %d bones" % (sum(cost.values()), dict(sorted(cost.items(), key=lambda v: -v[1])), len(BONES)), flush=True)
    whole = kit.join(items, NAME)
    base.settle(whole)
    rig = rigged(collection, BONES, HEADS, [whole])
    path = kit.export(NAME)
    moves = {"drop": keys(*reckon())}
    trapdoor.put_moves(path, moves)
    trapdoor.act(rig, moves)
    bpy.ops.wm.save_as_mainfile(filepath=str(kit.WORK / (NAME + ".blend")), copy=True)
    passed = kit.check(NAME)
    if not quick:
        kit.pictures(NAME, None)
    return passed


def at_night(section=4):
    """The ribs under a section of the night pictures (make/look_night.py), at rest."""
    import bpy
    import night
    from mathutils import Matrix
    night.stand(bpy.context.scene.collection, NAME, Matrix.Translation((0.0, 5.0 * (6 - section) + 2.5, 0.0)))


if __name__ == "__main__":
    words = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    sys.exit(0 if build("quick" in words) else 1)
