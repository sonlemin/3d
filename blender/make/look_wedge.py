"""look_wedge.py: three ideas for the wooden wedge the warden hammers into a nest's stone, each with the crack it goes into.

    ../ink/light.sh timeout 300 ../blender-5.2.6/blender --background --factory-startup --python-exit-code 1 --python make/look_wedge.py -- wood wall a b c
        wood      work/bases/split_wood/: the photograph of fresh split wood for the cut sides
        wall      work/far_pier_h.glb: the far pier with the hole of block N
        a b c     out/wedge_<letter>.glb and out/nest_crack_<letter>.glb (its part "loose" is what bursts out later: about 60 cm wide)
        d         out/nest_crack_d.glb: not a fourth idea; the same for the town pier, a slab of its paving heaved and broken from below, for one picture

The stone is always block N itself (make/far_pier.py: the same measured rock, the same outline); it is broken here, not modelled anew.

a  The old wedge pockets. Quarrymen cut a row of pockets, drove wooden wedges into them and gave the block up; now it breaks along their row, and the warden's wedge
   goes into the lowest pocket.
   Stone: Roman quarry Hohe Buche, https://commons.wikimedia.org/wiki/File:Roemersteinbruch_Hohe_Buche_B4.jpg
   Wedge: broad and plain, pale where it was split, the old gray skin on one side: "puukiila", Finnish Heritage Agency, https://www.europeana.eu/item/2021009/_C4C8083B_00DC_41DA_9C42_09F54325F547
   and wooden wedge 1976.13.339, Etnografiska museet, https://www.europeana.eu/item/91619/SMVK_EM_objekt_1291097
b  The split stone. Cracks run together in one point and gape at the foot, two pieces stand open like doors: "All Cracked Up",
   https://commons.wikimedia.org/wiki/File:NS-01913_-_All_Cracked_Up.._(29047869241).jpg
   Wedge: a glut on its edge, eight-sided at the head as the "kiila" https://www.europeana.eu/item/2021009/_A96626F35F45BE973F7758ACCA19D44E , with an iron ring against
   splitting as on the maul "Klubba" M25196, https://www.europeana.eu/item/410/S_KPS_object_M25196
c  The burst face. The skin of the stone has flaked off in a shell and lies open, fresh and pale; below it the bed joint gapes, and of the masons' old wedges the middle one
   is gone. Stone: a dark block whose skin has come off in terraces over its bed joint, https://commons.wikimedia.org/wiki/File:Benchmark_at_30A_Hamilton_Street.jpg , and a
   bridge's abutment broken open in a dome, HAER PA-500-8, "Big Conestoga Creek Bridge No. 12", Library of Congress, public domain.
   Old wedges: "wig", https://www.europeana.eu/item/1498/resource_document_maritieme_archeologische_rijkscollectie_maritieme_vondsten_60026258
   Wedge: broad as a hand is long, split in layers: "houten wig", https://www.europeana.eu/item/1498/resource_document_maritieme_archeologische_rijkscollectie_maritieme_vondsten_60003182

Fresh wood: Silver Oak Veneer 01 by Jenelle van Heerden, Poly Haven, CC0; the gray side is a real deck board of the pier (make/boards.py).
A deck plank is 8 cm thick, so no wedge out of one is thicker than that; it is split off along the grain, 42 cm of it.
Metres. nest_crack: x right, z up from the middle of the stone's face, y 0 is the plane of the wall. wedge: its thin end at y 0, pointing to +y.
"""
import json
import math
import pathlib
import random
import sys
import urllib.request

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import base
import bmesh
import boards
import bpy
import far_pier
import kit
import numpy as np
import real_traps
import scanwall
import shape
from mathutils import Euler, Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

ENTRY = {"package": "1_span", "ask": "how the nest's stone is cracked, together with the wedge", "sizes": "the hole in the far pier: exact", "origin": "the middle of its face, in the plane of the wall",
         "box": [[-0.72, -0.12, -0.47], [0.76, 0.2, 0.48]], "fit": "inside", "triangles": 2500, "closed": False, "groups": 0,
         "materials": ["stone_dark", "stone_break", "nest_dark", "wood_beam"], "parts": {"loose": None},
         "game": {"eye": [0.75, 28.1], "at": [-0.05, 30, 1.12], "places": [[0, 30, 1.2, 0]]}}
kit.SPEC["assets"].setdefault("nest_crack", ENTRY)
N = [(x, z - 0.7) for x, z in far_pier.N]                 # round the middle of its face, which is (0, 30, 1.2) on the bridge
BED = -0.4385                                            # the stone under it: where a wedge lies
FACE, SET, HOME = 30.0, 29.98, 30.23                     # the wedge's thin end on the bridge: set, and driven home
STEP = 0.0035
PHOTO = "silver_oak_veneer_01"                           # Poly Haven, CC0


# ------------------------------------------------------------------------------------------------------------------ the stone
def segments(points):
    return list(zip(points, points[1:]))


def outline(points, x, z):
    """Metres from the edge of any outline, more than 0 inside."""
    far, inside = np.full(x.shape, 9.0), np.zeros(x.shape, dtype=bool)
    for (x0, z0), (x1, z1) in segments([*points, points[0]]):
        t = np.clip(((x - x0) * (x1 - x0) + (z - z0) * (z1 - z0)) / ((x1 - x0) ** 2 + (z1 - z0) ** 2), 0, 1)
        far = np.minimum(far, np.hypot(x - x0 - t * (x1 - x0), z - z0 - t * (z1 - z0)))
        if z0 != z1:
            inside ^= ((z0 > z) != (z1 > z)) & (x < (x1 - x0) * (z - z0) / (z1 - z0) + x0)
    return np.where(inside, far, -far)


def loops(f, xs, zs):
    """The lines round what is more than 0 in the field f, as closed rows of points, the inside on their left."""
    on = f > 0
    mixed = np.argwhere((on[:-1, :-1].astype(int) + on[:-1, 1:] + on[1:, 1:] + on[1:, :-1]) % 4 != 0)
    follow = {}
    for i, j in mixed:
        c = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]             # round the cell, against the clock
        cross = []
        for a, b in zip(c, c[1:] + c[:1]):
            if on[a] != on[b]:
                cross.append((min(a, b), max(a, b), bool(on[a])))           # True: the line leaves the inside here
        outs, ins = [k for k in cross if k[2]], [k for k in cross if not k[2]]
        if len(outs) == 1:
            follow[outs[0][:2]] = ins[0][:2]
        else:                                                       # two corners across: they stay apart
            order = [k for k in cross]
            for k, one in enumerate(order):
                if one[2]:
                    follow[one[:2]] = order[k - 1][:2]

    def spot(edge):
        (i, j), (k, l) = edge
        s = f[i, j] / (f[i, j] - f[k, l])
        return (xs[j] + (xs[l] - xs[j]) * s, zs[i] + (zs[k] - zs[i]) * s)
    found = []
    while follow:
        first = here = next(iter(follow))
        row = []
        while here in follow:
            row.append(spot(here))
            here = follow.pop(here)
        if here == first and len(row) > 12:
            found.append(np.array(row))
    return found


def fewer(row, off):
    """A closed row with only the points that matter: none of the others lies more than `off` from it."""
    def thin(a, b):
        if b - a < 2:
            return []
        p, q = row[a], row[b % len(row)]
        way = q - p
        long = np.hypot(*way)
        part = row[a + 1:b]
        d = np.abs(way[0] * (part[:, 1] - p[1]) - way[1] * (part[:, 0] - p[0])) / long if long > 1e-9 else np.hypot(*(part - p).T)
        k = int(d.argmax())
        return thin(a, a + 1 + k) + [a + 1 + k] + thin(a + 1 + k, b) if d[k] > off else []
    other = int(np.hypot(*(row - row[0]).T).argmax())
    return row[sorted({0, other, *thin(0, other), *thin(other, len(row))})]


def tangled(row):
    """The sides of a closed row that cut another one."""
    a, b = row, np.roll(row, -1, 0)
    turn = lambda o, p, q: (p[..., 0] - o[..., 0]) * (q[..., 1] - o[..., 1]) - (p[..., 1] - o[..., 1]) * (q[..., 0] - o[..., 0])
    a1, b1, a2, b2 = a[:, None], b[:, None], a[None], b[None]
    return np.nonzero(((turn(a1, b1, a2) * turn(a1, b1, b2) < -1e-16) & (turn(a2, b2, a1) * turn(a2, b2, b1) < -1e-16)).any(1))[0]


class Stone:
    """Block N as a map: what is stone, and where it is broken. Then the pieces, each a closed solid with the same rock on its face."""
    skins = ("stone_dark", "stone_break", "nest_dark")

    def __init__(self, seed):
        self.chance, self.seed = random.Random(seed), seed
        face, _exact = far_pier.field()
        face.h = face.dressed(face.inside(far_pier.at(far_pier.N)), 0.011, 2, skin=0.95, rim=(0.014, 0.085), lean=(-0.030, 0.026))       # as far_pier.nest_block()
        self.face = face
        self.xs, self.zs = np.arange(-0.70, 0.73, STEP), np.arange(-0.47, 0.48, STEP)
        self.x, self.z = np.meshgrid(self.xs, self.zs)
        self.whole = outline(N, self.x, self.z)
        self.gap, self.old = np.full(self.x.shape, 9.0), np.zeros(self.x.shape, dtype=int)      # old: 0 a fresh break, 1 an old crack, 2 a pocket

    def rock(self, p):
        """How far the stone's face stands out of the wall at places (n, 2)."""
        p = np.asarray(p, dtype=float).reshape(-1, 2)
        return self.face.at(np.stack([far_pier.MIDDLE + p[:, 0], p[:, 1] + 0.7], 1))

    # --------------------------------------------------------------------------------------- how it is broken
    def _take(self, d, old=0):
        self.old = np.where(d < self.gap, old, self.old)
        self.gap = np.minimum(self.gap, d)

    def crack(self, points, rough=0.0085, step=0.027, old=0):
        """A crack through (x, z, half its width) ...: it jumps from grain to grain between them."""
        way = [points[0]]
        for p, q in segments(points):
            long = math.hypot(q[0] - p[0], q[1] - p[1])
            many = max(1, round(long / step))
            across = (-(q[1] - p[1]) / long, (q[0] - p[0]) / long)
            for k in range(1, many + 1):
                off = self.chance.uniform(-rough, rough) if k < many else 0.0
                t = min(1.0, max(0.0, (k + (self.chance.uniform(-0.3, 0.3) if k < many else 0)) / many))
                way.append((p[0] + (q[0] - p[0]) * t + across[0] * off, p[1] + (q[1] - p[1]) * t + across[1] * off, (p[2] + (q[2] - p[2]) * t) * self.chance.uniform(0.8, 1.25)))
        for (x0, z0, w0), (x1, z1, w1) in segments(way):
            t = np.clip(((self.x - x0) * (x1 - x0) + (self.z - z0) * (z1 - z0)) / max(1e-9, (x1 - x0) ** 2 + (z1 - z0) ** 2), 0, 1)
            self._take(np.hypot(self.x - x0 - t * (x1 - x0), self.z - z0 - t * (z1 - z0)) - w0 - t * (w1 - w0), old)

    def pocket(self, x, z, turn, long, high, old=2):
        """A pocket for a wedge, cut with a pick: a box with its long side at `turn` degrees."""
        a = math.radians(turn)
        p, q = (self.x - x) * math.cos(a) + (self.z - z) * math.sin(a), -(self.x - x) * math.sin(a) + (self.z - z) * math.cos(a)
        half = high / 2 * (1.0 - 0.10 * np.clip(p / long, -1, 1) * self.chance.choice((-1, 1)))
        soft = 0.013
        u, v = np.abs(p) - long / 2 + soft, np.abs(q) - half + soft
        self._take(np.hypot(np.maximum(u, 0), np.maximum(v, 0)) + np.minimum(np.maximum(u, v), 0) - soft, old)

    def hole(self, points, old=0):
        """An opening with this outline."""
        self._take(-outline(points, self.x, self.z), old)

    def broken(self):
        """The pieces that are left, the largest first: [(mask, middle)]."""
        self.f = np.minimum(self.whole, self.gap + 0.0032 * (scanwall.noise(self.x, self.z, 0.013, self.seed) - 0.5) * (self.old < 2))
        left, pieces = self.f > 0, []
        while left.any():
            start = tuple(np.argwhere(left)[0])
            mask, stack = np.zeros(left.shape, dtype=bool), [start]
            left[start], mask[start] = False, True
            while stack:
                i, j = stack.pop()
                for k, l in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                    if 0 <= k < left.shape[0] and 0 <= l < left.shape[1] and left[k, l]:
                        left[k, l], mask[k, l] = False, True
                        stack.append((k, l))
            if mask.sum() * STEP ** 2 > 4e-4:                      # crumbs fall out
                pieces.append((mask, (self.x[mask].mean(), self.z[mask].mean())))
        return sorted(pieces, key=lambda p: -p[0].sum())

    def value(self, field, p):
        i, j = (np.asarray(p)[:, 1] - self.zs[0]) / STEP, (np.asarray(p)[:, 0] - self.xs[0]) / STEP
        a, b = np.clip(i.astype(int), 0, len(self.zs) - 2), np.clip(j.astype(int), 0, len(self.xs) - 2)
        i, j = i - a, j - b
        return (field[a, b] * (1 - j) + field[a, b + 1] * j) * (1 - i) + (field[a + 1, b] * (1 - j) + field[a + 1, b + 1] * j) * i

    # --------------------------------------------------------------------------------------- a piece of it
    def piece(self, home, mask, push=(0, 0, 0), turn=(0, 0, 0), about=None, off=0.0026, apart=0.052, deep=0.145, sunk=None, chip=(0.005, 0.011), rim_step=0.075, folds=(), flakes=(), bare=0.0):
        """One piece as an object: its face is the rock of the block, its broken edges are chipped and pale, behind them it is black.
        `push`: metres to the right, out of the wall, up; `turn`: degrees round x, y, z through `about` (x, z); `sunk(p)`: how much of its face has flaked off, in metres;
        `flakes`: (x, z, how far round it, how wide) where stone ground on stone and a flake went off; `bare`: how much of a broken side shows, besides its rim."""
        f = np.where(mask, self.f, np.minimum(-1e-4, -np.abs(self.f)))
        row = max(loops(f, self.xs, self.zs), key=len)
        row = fewer(row, off)
        spots, whole = [], self.value(self.whole, row) < 0.004
        for k, p in enumerate(row):                                  # long straight ways get points of their own
            q = row[(k + 1) % len(row)]
            many = max(1, math.ceil(np.hypot(*(q - p)) / (rim_step if whole[k] and whole[(k + 1) % len(row)] else 0.05)))
            spots += [p + (q - p) * t / many for t in range(many)]
        p = np.array(spots)
        n = len(p)
        rim = self.value(self.whole, p) < 0.004
        age = self.old[np.clip(np.round((p[:, 1] - self.zs[0]) / STEP).astype(int), 0, len(self.zs) - 1), np.clip(np.round((p[:, 0] - self.xs[0]) / STEP).astype(int), 0, len(self.xs) - 1)]
        old = age > 0
        way = np.roll(p, -1, 0) - np.roll(p, 1, 0)
        way /= np.maximum(np.hypot(*way.T), 1e-9)[:, None]
        inward = np.stack([-way[:, 1], way[:, 0]], 1)
        if (self.value(f, p + inward * 0.004) > self.value(f, p - inward * 0.004)).mean() < 0.5:
            inward = -inward
        wide = np.array([self.chance.uniform(*chip) * (1.0 + 0.9 * (scanwall.noise(x, z, 0.09, self.seed + 5) - 0.45)) for x, z in p])
        for x, z, far, much in flakes:
            wide = np.maximum(wide, much * np.clip(1.0 - np.hypot(p[:, 0] - x, p[:, 1] - z) ** 2 / far ** 2, 0, 1) * np.array([self.chance.uniform(0.6, 1.2) for _ in range(n)]))
        wide = np.where(rim, 0.0, np.where(old, 0.0035, wide))
        for _k in range(6):
            wide = np.where(self.value(f, p + inward * wide[:, None]) < 0.45 * wide, wide * 0.6, wide)
        on = np.hypot(*(np.roll(p, -1, 0) - p).T)
        for _k in range(3):                                          # no rim of a flake jumps
            wide = np.minimum(wide, np.minimum(np.roll(wide, -1) + 0.9 * on, np.roll(wide + 0.9 * on, 1)))
        for _k in range(14):
            inner = p + inward * wide[:, None]
            bad = tangled(inner)
            if not len(bad):
                break
            wide[bad] *= 0.72
            wide[(bad + 1) % n] *= 0.72
        under = np.where(rim, 0.0, 0.010)
        for _k in range(8):
            under = np.where(self.value(f, p + inward * under[:, None]) < 0.7 * under, under * 0.55, under)
        made = bmesh.new()
        lift = (lambda q: self.rock(q) - sunk(np.asarray(q))) if sunk else self.rock
        vert = lambda x, z, y: made.verts.new((x, y, z))
        top = [vert(x, z, -h) for (x, z), h in zip(inner, lift(inner))]
        drop = np.where(wide > 0.012, 0.012 + 0.34 * (wide - 0.012), wide) * np.array([self.chance.uniform(0.75, 1.25) for _ in range(n)])
        edge = [top[k] if wide[k] < 1e-5 else vert(*p[k], -h) for k, h in enumerate(lift(p) - drop)]
        jump = np.array([[self.chance.uniform(-0.0035, 0.0035) for _ in range(2)] for _ in range(n)])
        first = p + np.where(rim[:, None], -inward * 0.006, inward * 0.002 + jump)
        second = p + np.where(rim[:, None], -inward * 0.031, inward * under[:, None])
        near = np.maximum(-(lift(p) - drop) + 0.012, np.array([self.chance.uniform(0.018, 0.034) for _ in range(n)])) + np.where(age == 2, 0.022, np.where(rim | old, 0.0, bare))
        one = [vert(*first[k], near[k]) for k in range(n)]
        two = [vert(*second[k], deep) for k in range(n)]
        gap = apart
        inside = []
        for i, z in enumerate(np.arange(self.zs[0], self.zs[-1], gap * 0.866)):
            for x in np.arange(self.xs[0] + gap / 2 * (i % 2), self.xs[-1], gap):
                inside.append((x + self.chance.uniform(-0.28, 0.28) * gap, z + self.chance.uniform(-0.28, 0.28) * gap))
        inside = np.array(inside)
        free = np.where(mask, np.minimum(self.whole + 0.010, self.f - 0.010), -1.0)
        inside = inside[self.value(free, inside) > 0.36 * gap]
        edges, more = [], []
        for line in folds:                                     # a step in the face: two lines 5 mm apart, one on it and one under it
            line = np.array(line, dtype=float)
            way = np.gradient(line, axis=0)
            way /= np.hypot(*way.T)[:, None]
            across = np.stack([-way[:, 1], way[:, 0]], 1) * 0.0026
            inside = inside[np.min(np.hypot(inside[:, None, 0] - line[None, :, 0], inside[:, None, 1] - line[None, :, 1]), 1) > 0.020]
            for s in (-1, 1):
                last = None
                for q in line + s * across:
                    if self.value(free, q[None])[0] > 0.004:
                        more.append(q)
                        if last is not None:
                            edges.append((last, len(more) - 1))
                        last = len(more) - 1
                    else:
                        last = None
        if more:
            edges = [(n + len(inside) + a, n + len(inside) + b) for a, b in edges]
            inside = np.concatenate([inside, np.array(more)])
        flat, _e, faces, came, _oe, _of = delaunay_2d_cdt([Vector(q) for q in np.concatenate([inner, inside])], edges, [list(range(n))], 1, 1e-7)
        middle = [vert(x, z, -h) for (x, z), h in zip(inside, lift(inside))]
        here = []
        for k, q in enumerate(flat):
            here.append((top + middle)[came[k][0]] if came[k] else vert(q.x, q.y, -float(lift([q])[0])))
        kinds = made.faces.layers.int.new("kind")

        def face(corners, kind):
            corners = [c for k, c in enumerate(corners) if c is not corners[k - 1]]
            if len(set(corners)) < 3:
                return
            try:
                made.faces.new(corners)[kinds] = kind
            except ValueError:
                pass                                                # it is there already
        for t in faces:
            centre = np.mean([(here[k].co.x, here[k].co.z) for k in t], 0)
            face([here[k] for k in t], 1 if sunk and float(sunk(centre[None])[0]) > 0.008 else 0)
        for k in range(n):
            o = (k + 1) % n
            skin = rim[k] and rim[o]
            face([top[k], top[o], edge[o], edge[k]], 0 if skin or (old[k] and old[o]) else 1)
            face([edge[k], edge[o], one[o], one[k]], 0 if skin or (old[k] and old[o] and min(age[k], age[o]) == 1) else 1)
            face([one[k], one[o], two[o], two[k]], 0 if rim[k] and rim[o] else 2)
        for t in tessellate_polygon([[Vector((x, z, 0)) for x, z in second]]):
            face([two[k] for k in t], 2)
        x, z = about or (float(p[:, 0].mean()), float(p[:, 1].mean()))
        spot = Vector((x, 0.0, z))
        by = Matrix.Translation(spot + Vector((push[0], -push[1], push[2]))) @ Euler([math.radians(a) for a in turn]).to_matrix().to_4x4() @ Matrix.Translation(-spot)
        bmesh.ops.transform(made, matrix=by, verts=made.verts)
        return self.item(home, made)

    def item(self, home, made, uv_up=0.7):
        """The bmesh as an object; its faces' "kind" says which stone."""
        bmesh.ops.triangulate(made, faces=made.faces)
        bmesh.ops.dissolve_degenerate(made, dist=2e-5, edges=made.edges)
        bmesh.ops.triangulate(made, faces=made.faces)
        bmesh.ops.recalc_face_normals(made, faces=made.faces)
        made.normal_update()
        kinds, layer = made.faces.layers.int["kind"], made.loops.layers.uv.new("UVMap")
        for f in made.faces:
            f.material_index, f.smooth = f[kinds], True
            a, b = (0, 1) if abs(f.normal.z) > 0.85 else (0, 2) if abs(f.normal.y) > abs(f.normal.x) else (1, 2)
            for loop in f.loops:
                c = (loop.vert.co.x, loop.vert.co.y - 2.0, loop.vert.co.z + uv_up)
                loop[layer].uv = (c[a], c[b])
        mesh = bpy.data.meshes.new("piece")
        made.to_mesh(mesh)
        made.free()
        for name in self.skins:
            mesh.materials.append(kit.material(name))
        thing = bpy.data.objects.new("piece", mesh)
        home.objects.link(thing)
        kit.crisp(thing, 34.0)
        return thing

    def black(self, home, y=0.150):
        """What lies behind the cracks: nothing to be seen."""
        made = bmesh.new()
        ring = [(-0.655, -0.428), (0.679, -0.424), (0.682, 0.422), (-0.602, 0.436)]
        a, b = [made.verts.new((x, y, z)) for x, z in ring], [made.verts.new((x, y + 0.018, z)) for x, z in ring]
        made.faces.new(a), made.faces.new(b[::-1])
        for k in range(4):
            made.faces.new((a[k], b[k], b[(k + 1) % 4], a[(k + 1) % 4]))
        kinds = made.faces.layers.int.new("kind")
        for f in made.faces:
            f[kinds] = 2
        return self.item(home, made)


class Slab(Stone):
    """The same with a slab of the landing's floor, for the nest in the town pier: x to the right, z toward the bridge, y downward."""
    skins = ("stone_path", "stone_break", "nest_dark")

    def __init__(self, seed, number=20):
        import landing
        self.chance, self.seed = random.Random(seed), seed
        self.corners, self.photo = next((part, photo) for n, _k, part, _kinds, photo in landing.laid() if n == number)
        self.middle = (self.corners.min(0) + self.corners.max(0)) / 2
        half = np.ptp(self.corners, axis=0) / 2 + 0.01
        self.xs, self.zs = np.arange(-half[0], half[0], STEP), np.arange(-half[1], half[1], STEP)
        self.x, self.z = np.meshgrid(self.xs, self.zs)
        self.whole = outline([tuple(c - self.middle) for c in self.corners], self.x, self.z)
        self.gap, self.old = np.full(self.x.shape, 9.0), np.zeros(self.x.shape, dtype=int)      # old: 0 a fresh break, 1 an old crack, 2 a pocket

    def rock(self, p):
        p = np.asarray(p, dtype=float).reshape(-1, 2)
        return 0.0125 + 0.0022 * (scanwall.noise(p[:, 0], p[:, 1], 0.22, self.seed) - 0.5)

    def item(self, home, made):
        thing = super().item(home, made)                          # the photograph of this very slab, where it lay
        mesh = thing.data
        for f in mesh.polygons:
            if f.material_index == 0:
                for loop in f.loop_indices:
                    x, _y, z = mesh.vertices[mesh.loops[loop].vertex_index].co
                    mesh.uv_layers[0].data[loop].uv = self.photo(np.array([x, z]) + self.middle)
        return thing

    def black(self, home, y=-0.0115):
        """What lies under it: nothing to be seen; 2 mm over the whole slab that is still there in the model of the landing."""
        made = bmesh.new()
        kinds = made.faces.layers.int.new("kind")
        ring = [made.verts.new((*(0.975 * (c - self.middle))[:1], y, (0.975 * (c - self.middle))[1])) for c in self.corners]
        for t in tessellate_polygon([[Vector((v.co.x, v.co.z, 0)) for v in ring]]):
            made.faces.new([ring[k] for k in t])[kinds] = 2
        return super().item(home, made)


def wavy(chance, points, step=0.036, rough=0.007):
    """A line through these points that runs as a shell breaks: with small bays."""
    out = [points[0]]
    for p, q in segments(points):
        many = max(1, round(math.dist(p, q) / step))
        for k in range(1, many + 1):
            off = chance.uniform(-rough, rough) if k < many else 0.0
            out.append((p[0] + (q[0] - p[0]) * k / many - (q[1] - p[1]) / math.dist(p, q) * off, p[1] + (q[1] - p[1]) * k / many + (q[0] - p[0]) / math.dist(p, q) * off))
    return out


def at_point(pieces, x, z, stone):
    """The number of the piece that lies at (x, z)."""
    i, j = int(round((z - stone.zs[0]) / STEP)), int(round((x - stone.xs[0]) / STEP))
    for k, (mask, _middle) in enumerate(pieces):
        if mask[i, j]:
            return k
    raise RuntimeError("no piece of the stone at %.3f %.3f" % (x, z))


# ------------------------------------------------------------------------------------------------------------------ the wedge
def fresh_wood():
    """work/bases/split_wood/: fresh wood where it was split. The colour is Silver Oak Veneer 01 (Poly Haven, CC0), its grain made as deep as an axe leaves it."""
    size, wide = 1024, 0.46
    folder = kit.WORK / "bases" / "split_wood"
    file = folder / "fine" / (PHOTO + "_diff_2k.jpg")
    if not file.exists():
        file.parent.mkdir(parents=True, exist_ok=True)
        asked = urllib.request.Request("https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/%s/%s" % (PHOTO, file.name), headers={"User-Agent": "model-reference-fetcher/1.0"})
        file.write_bytes(urllib.request.urlopen(asked, timeout=600).read())

    def read():
        image = bpy.data.images.load(str(file))
        image.colorspace_settings.name = "Non-Color"
        w, h = image.size
        pixels = np.empty(w * h * 4, dtype=np.float32)
        image.pixels.foreach_get(pixels)
        bpy.data.images.remove(image)
        return pixels.reshape(h, w, 4)[..., :3]
    v, u = np.meshgrid((np.arange(size) + 0.5) / size, (np.arange(size) + 0.5) / size, indexing="ij")
    seen = read()
    pick = lambda picture, s, t: picture[(t * picture.shape[0]).astype(int) % picture.shape[0], (s * picture.shape[1]).astype(int) % picture.shape[1]]
    linear = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    display = lambda c: np.where(c <= 0.0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - 0.055)
    fold = lambda x: np.abs((x % 1.0) * 2.0 - 1.0)                          # there and back, so that it repeats
    s, t = 0.08 + 0.46 * fold(u), 0.10 + 0.62 * fold(v)
    wood = linear(pick(seen, s, t))
    gray = wood.mean(-1, keepdims=True)
    grain = gray / gray.mean()
    noise = lambda a, b, k: scanwall.noise(a, b, 1.0, k)
    fibre = 0.55 * noise(fold(u) * 5.0, fold(v) * 150.0, 3) + 0.45 * noise(fold(u) * 9.0, fold(v) * 330.0, 4)
    split = np.clip((noise(fold(u) * 3.0, fold(v) * 60.0, 7) - 0.62) * 6.0, 0.0, 1.0)                   # where fibres were torn out
    light = np.clip(grain, 0.4, 1.6) ** 2.6 * (0.80 + 0.40 * fibre)[..., None] * (1.0 - 0.42 * split)[..., None]
    hue = np.float32([0.640, 0.490, 0.270])                                # spruce, an hour old
    colour = np.clip(hue * light / light.mean(), 0.0, 0.9)
    high = 0.0009 * fibre - 0.0011 * split
    down, right = np.gradient(high, wide / size)
    long = np.sqrt(down ** 2 + right ** 2 + 1.0)
    normal = np.stack([-right / long, -down / long, 1.0 / long], -1) * 0.5 + 0.5
    arm = np.stack([np.ones_like(u), 0.72 + 0.2 * fibre, np.zeros_like(u)], -1)
    (folder / "textures").mkdir(parents=True, exist_ok=True)
    for name, picture in (("colour", display(colour)), ("normal", normal), ("arm", arm)):
        image = bpy.data.images.new("split " + name, size, size, alpha=False)
        image.colorspace_settings.name = "Non-Color"
        image.pixels.foreach_set(np.dstack([picture, np.ones((size, size))]).astype(np.float32).ravel())
        image.filepath_raw, image.file_format = str(folder / "textures" / (name + ".png")), "PNG"
        image.save()
        bpy.data.images.remove(image)
    (folder / "photographs.json").write_text(json.dumps({"split_wood": {k: "textures/%s.png" % k for k in ("colour", "normal", "arm")}}))
    print("wood: split_wood, mean colour", display(colour.reshape(-1, 3).mean(0)).round(2))


WOOD = 0.46                                              # metres that its photograph covers


def billet(chance, long, wide, thick, strips=5, even=False, chamfer=(0.0025, 0.003), crush=0.005, checks=None, tear=0.006, dent=0.004, step=(0.0014, 0.0034), splinters=10, stations=6, burst=False):
    """A wedge as one bmesh. It lies along y, its thin end at y 0 and pointing to +y, its flat side down (`even`: it narrows from both sides).
    `wide`, `thick`: (at the thin end, at the head); `strips`: how many layers of fibre its split side shows; `checks`: {between which strips: how long}, cracks the blows have opened;
    `burst`: its head has gone to bundles of fibre, as a head does that has no ring.
    Faces carry "side": 0 below, 1 right, 2 above, 3 left, 4 the head, 5 the thin end."""
    checks = checks or {}
    ends = [(0.10 + 0.76 * (k + chance.uniform(0.1, 0.9)) / strips) * long for k in range(strips)] if strips > 1 else []        # where each layer has torn off, from the thin end
    chance.shuffle(ends)
    whole = long - 0.026 if burst else long                    # so far it is one piece
    stops = {0.0, whole} | (set() if burst else {long - 0.022, long - 0.007}) | ({0.013} if tear else set()) | {long * k / stations for k in range(1, stations)}
    stops |= {e + d for e in ends for d in (-0.0015, 0.0015)} | {long - r for r in checks.values()}
    kept = [0.0]
    for s in sorted(stops)[1:]:
        if s - kept[-1] > 0.0025 and s <= whole:
            kept.append(s)
    kept[-1] = whole
    tall = [chance.uniform(*step) * chance.choice((1, 1, -0.7)) for _ in range(strips)]
    cuts = np.cumsum([0.0] + [chance.uniform(0.6, 1.4) for _ in range(strips)])
    cuts = cuts / cuts[-1]
    top = [(1.0, 0, 0.0, None)]                                 # place across from left (0) to right (1), layer, metres beside it, the check
    for k in range(strips - 1, 0, -1):                          # from right to left
        d = 0.0042 if k in checks else 0.0006
        top += [(cuts[k], k, d, None)] + ([(cuts[k], k, 0.0, k)] if k in checks else []) + [(cuts[k], k - 1, -d, None)]
    top[0] = (1.0, strips - 1, 0.0, None)
    top.append((0.0, 0, 0.0, None))
    lean = [[chance.uniform(-1, 1) for _ in range(53)] for _ in range(4)]
    made = bmesh.new()
    side = made.faces.layers.int.new("side")
    rings, labels = [], []
    for number, s in enumerate(kept):
        t = s / long
        w, h, c = wide[0] + (wide[1] - wide[0]) * t, thick[0] + (thick[1] - thick[0]) * t, chamfer[0] + (chamfer[1] - chamfer[0]) * t
        low = -h / 2 if even else -thick[0] / 2
        near = max(0.0, 1.0 - (long - s) / 0.024)
        ring, names = [], []

        def add(x, z, name):
            k = len(ring)
            wave = 0.0010 * math.sin(9.0 * t + lean[0][k] * 3.0) + 0.0005 * lean[1][(k + number * 7) % 53]
            out = Vector((x, z - (low + h / 2)))
            out = out.normalized() if out.length > 1e-6 else out
            grow = 0.0 if burst else crush * near ** 1.6 * (0.5 + 0.9 * abs(lean[2][k])) * (0.62 if s == long else 1.0)
            ring.append(Vector((x + out.x * (grow + wave), 0.0, z + out.y * (grow + wave))))
            names.append(name)
        for k in range(3):                                     # below, from left to right
            add(-w / 2 + c + (w - 2 * c) * k / 2, low, 0)
        for k in range(3):                                     # the right side, upward
            add(w / 2 - 0.0014 * lean[3][k], low + c + (h - 2 * c) * k / 2, 1)
        for place, layer, beside, check in top:                # above, from right to left
            lift = tall[layer] if ends and s > ends[layer] else 0.0
            z = low + h + lift * min(1.0, h / 0.02)
            if check is not None and s > long - checks[check]:
                z -= min(0.55 * h, 0.022) * ((s - long + checks[check]) / checks[check]) ** 0.6
            add(-w / 2 + c + (w - 2 * c) * place + beside * (1.0 if check is None else 0.0), z, 2)
        for k in range(3):                                     # the left side, downward
            add(-w / 2, low + h - c - (h - 2 * c) * k / 2, 3)
        row = []
        for k, p in enumerate(ring):
            y = -s
            if number == 0:
                y += tear * (lean[1][(3 * k) % 53] - 0.3)
            if s == long:                                      # the rim gave way, unevenly
                y += 0.0048 + 0.0030 * lean[2][(5 * k) % 53]
            row.append(made.verts.new((p.x, y, p.z)))
        rings.append(row)
        labels = names
    count = len(labels)
    for one, two in zip(rings, rings[1:]):
        for k in range(count):
            o = (k + 1) % count
            made.faces.new((one[k], one[o], two[o], two[k]))[side] = labels[k] if labels[k] == labels[o] else labels[o] if labels[o] in (0, 2) else labels[k]
    head = rings[-1]
    centre = sum((v.co for v in head), Vector()) / count
    if burst:
        for corners in tessellate_polygon([[Vector((v.co.x, v.co.z, 0)) for v in head]]):
            made.faces.new([head[k] for k in corners])[side] = 4
        bundles(made, side, chance, long, wide[1], thick[1], -thick[1] / 2 if even else -thick[0] / 2, cuts, checks, [tall[k] if ends[k] < long else 0.0 for k in range(strips)], crush)
        rims = [v.co + Vector((0.0, -0.024, 0.0)) + (v.co - centre) * Vector((0.05, 0.0, 0.09)) for v in head]
    else:
        draw = lambda v, share, y: made.verts.new(Vector((centre.x + (v.co.x - centre.x) * share, centre.y + y, centre.z + (v.co.z - centre.z) * share)))
        wreath = [draw(v, chance.uniform(0.80, 0.88), -0.0048 - chance.uniform(0.0, 0.5) * dent) for v in head]
        hollow = [draw(v, chance.uniform(0.44, 0.56), -0.0048 - chance.uniform(-0.5, 0.5) * dent) for v in head[::2]]
        mid = made.verts.new(centre + Vector((0.004, -0.0048 + 0.3 * dent, 0.002)))
        for k in range(count):
            o = (k + 1) % count
            made.faces.new((head[k], head[o], wreath[o], wreath[k]))[side] = 4
        for k in range(count):
            a, b, one, two = wreath[k], wreath[(k + 1) % count], hollow[k // 2], hollow[(k + 1) % count // 2]
            for corners in ((a, b, one),) if one is two else ((a, b, two), (a, two, one), (one, two, mid)):
                made.faces.new(corners)[side] = 4
        rims = [v.co.copy() for v in head]
    tip = rings[0]
    for corners in tessellate_polygon([[Vector((v.co.x, v.co.z, 0)) for v in tip]]):
        made.faces.new([tip[k] for k in corners])[side] = 5
    free = [k for k in range(count) if labels[k] != 0]
    for k in chance.sample(free, min(splinters, len(free))):   # splinters bent outward by the blows, each from its own place
        root, rim = rings[-2 if burst else -3][k].co.lerp(head[k].co, 0.7 if burst else 0.0), rims[k]
        out = Vector((rim.x - centre.x, 0.0, rim.z - centre.z)).normalized()
        across = out.cross(Vector((0, 1, 0))).normalized() * chance.uniform(0.0022, 0.0045)
        base_ = root.lerp(rim, chance.uniform(0.0, 0.5)) - out * 0.002
        tip_ = rim + out * chance.uniform(0.004, 0.011) + Vector((0, chance.uniform(-0.006, 0.006), 0))
        foot = rim - out * 0.003
        a, b, c, d = (made.verts.new(q) for q in (base_ + across, base_ - across, tip_, foot))
        for corners in ((a, b, c), (b, d, c), (d, a, c), (a, d, b)):
            made.faces.new(corners)[side] = 4 if labels[k] != 1 else 2
    return made


def bundles(made, side, chance, long, w, h, low, cuts, checks, tall, crush):
    """What the hammer made of the last 3 cm: every layer of fibre split off for itself, driven back by its own few millimetres, bent outward, its end torn slantwise."""
    last, strips = 0.0, len(cuts) - 1
    for k in range(strips):
        high = h + tall[k]
        rows = [0.0, 1.0] if chance.random() < 0.35 else [0.0, chance.uniform(0.34, 0.66), 1.0]
        for r, (u, v) in enumerate(segments(rows)):
            back = chance.uniform(0.0, 0.0075)
            if abs(back - last) < 0.0030:
                back += 0.0035
            last = back
            sides = (-1.0 if k == 0 else 0.0, 1.0 if k == strips - 1 else 0.0, -1.0 if u == 0.0 else 0.0, 1.0 if v == 1.0 else 0.0)      # which of its sides lie outside: left, right, below, above
            open_ = (0.0034 if k in checks else chance.uniform(0.0003, 0.0011), 0.0034 if k + 1 in checks else chance.uniform(0.0003, 0.0011))
            bent, rings = crush * chance.uniform(0.5, 1.3), []
            for s, out, gap in ((long - 0.034, -0.0013, 0.10), (long - 0.012 - 0.4 * back, 0.55 * bent, 0.55), (long - back, bent, 1.0)):
                x0 = -w / 2 + w * cuts[k] + (sides[0] * out if sides[0] else gap * open_[0] + 0.0002)
                x1 = -w / 2 + w * cuts[k + 1] + (sides[1] * out if sides[1] else -gap * open_[1] - 0.0002)
                z0 = low + high * u + (sides[2] * out if sides[2] else gap * 0.0014 + 0.0002)
                z1 = low + high * v + (sides[3] * out if sides[3] else -gap * 0.0014 - 0.0002)
                ring = []
                for x, z, a, b in ((x0, z0, sides[0], sides[2]), (x1, z0, sides[1], sides[2]), (x1, z1, sides[1], sides[3]), (x0, z1, sides[0], sides[3])):
                    y = -s
                    if gap == 1.0:                                 # the end: slantwise, and rounded off where it lies outside
                        y += chance.uniform(-0.0040, 0.0040) + (0.0040 if a else 0.0) + (0.0030 if b else 0.0)
                    ring.append(made.verts.new((x, y, z)))
                rings.append(ring)
            made.faces.new(rings[0])[side] = 4
            for one, two in segments(rings):
                for j, label in enumerate((0 if sides[2] else 4, 1 if sides[1] else 4, 2 if sides[3] else 4, 3 if sides[0] else 4)):
                    o = (j + 1) % 4
                    made.faces.new((one[j], one[o], two[o], two[j]))[side] = label
            tip = made.verts.new(sum((q.co for q in rings[-1]), Vector()) / 4 + Vector((0.0, chance.uniform(-0.0030, 0.0020), 0.0)))
            for j in range(4):
                made.faces.new((rings[-1][j], rings[-1][(j + 1) % 4], tip))[side] = 4


def outward(made):
    """Every closed piece of a bmesh with its faces to the outside, told by its volume."""
    bmesh.ops.recalc_face_normals(made, faces=made.faces)
    left = set(made.faces)
    while left:
        piece, stack = set(), [left.pop()]
        while stack:
            f = stack.pop()
            piece.add(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g in left:
                        left.discard(g)
                        stack.append(g)
        if sum(f.verts[0].co.dot(f.verts[1].co.cross(f.verts[2].co)) for f in piece) < 0.0:
            bmesh.ops.reverse_faces(made, faces=list(piece))
    made.normal_update()


def wood(home, made, name, sides, number=3):
    """Gives a billet its wood: `sides`: {number of a side: "gray"}, the others were split fresh. Gray is the pier's own deck board; a word of ours stays that material."""
    bmesh.ops.triangulate(made, faces=made.faces)
    outward(made)
    side, layer = made.faces.layers.int["side"], made.loops.layers.uv.new("UVMap")
    fresh = base.use("split_wood", WOOD) if "gray" in sides.values() else None
    gray, metres = boards.stuff("deck", 1.0) if fresh else (None, 1.0)
    slots = [m for m in (fresh, gray, *(kit.material(w) for w in sorted(set(sides.values()) - {"gray"}))) if m is not None]
    for f in made.faces:
        what = sides.get(f[side])
        f.material_index = 0 if what is None or not fresh else 1 if what == "gray" else slots.index(kit.material(what))
        flat = max(range(3), key=lambda k: abs(f.normal[k]))
        for loop in f.loops:
            c = loop.vert.co
            if what == "gray":                                     # a strip of the board without its edge
                loop[layer].uv = (0.35 + 0.17 * number - c.y, 0.115 + (c.x if flat == 2 else c.z))
            else:
                loop[layer].uv = (0.05 - c.y + 0.11 * f[side], 0.23 + 0.07 * f[side] + (c.x if flat == 2 or flat == 1 else c.z) + (0.4 * c.z if flat == 1 else 0.0))
        f.smooth = True
    mesh = bpy.data.meshes.new(name)
    made.to_mesh(mesh)
    made.free()
    for m in slots:
        mesh.materials.append(m)
    thing = bpy.data.objects.new(name, mesh)
    home.objects.link(thing)
    kit.crisp(thing, 28.0)
    return thing


# ------------------------------------------------------------------------------------------------------------------ the three ideas
PLACE = {}                                               # letter: (x, z) of the wedge's thin end on the bridge


def wedge(letter):
    name = kit.named("wedge", letter)
    home, chance = kit.start(name, reference=False), random.Random({"a": 4, "b": 12, "c": 21}[letter])
    if letter == "a":                                      # as broad as a hand, plain
        made = billet(chance, 0.42, (0.128, 0.140), (0.012, 0.076), 5, crush=0.0060, checks={2: 0.17, 4: 0.075}, splinters=12, burst=True)
        items = [wood(home, made, name, {1: "gray", 0: "gray"})]
    elif letter == "b":                                    # on its edge, eight-sided at the head, a ring round it
        made = billet(chance, 0.42, (0.104, 0.126), (0.013, 0.076), 5, even=True, chamfer=(0.003, 0.017), crush=0.0075, checks={3: 0.055}, step=(0.0010, 0.0024), splinters=14)
        bmesh.ops.transform(made, matrix=Matrix.Rotation(math.radians(90.0), 4, "Y"), verts=made.verts)
        items = [wood(home, made, name, {3: "gray"}, 5)]
        s = 0.42 - 0.032
        t, w, h = s / 0.42, 0.104 + 0.022 * s / 0.42, 0.013 + 0.063 * s / 0.42
        c = 0.003 + 0.014 * t
        m = real_traps.Made(3, home=home)
        ring = shape.band(shape.outline(h / 2 + 0.0024, w / 2 + 0.0024, c), 0.0062, -0.016, 0.016)
        m.solid(ring, "iron", by=Matrix.Translation((0, -s, 0)) @ Matrix.Rotation(math.radians(90.0), 4, "X"), crease=40.0)
        items += m.items
    else:                                                  # broad and thin, split in layers
        made = billet(chance, 0.42, (0.150, 0.178), (0.010, 0.064), 6, chamfer=(0.002, 0.002), crush=0.0060, checks={2: 0.19, 4: 0.09}, step=(0.0030, 0.0062), tear=0.012, stations=5, splinters=11, burst=True)
        items = [wood(home, made, name, {1: "gray", 0: "gray"}, 7)]
    whole = kit.join(items, name)
    base.settle(whole)
    print("wedge %s: %d triangles" % (letter, sum(len(p.vertices) - 2 for p in whole.data.polygons)))
    kit.export(name)
    return kit.check(name)


def stone_a(home):
    """A row of quarrymen's pockets with a crack along it. The lowest one, in the middle, is empty: the wedge goes into it. What lies over the row stands out."""
    s = Stone(3)
    row = [(-0.630, -0.312), (-0.420, -0.340), (-0.210, -0.356), (0.0, -0.362), (0.210, -0.334), (0.420, -0.286), (0.630, -0.226)]      # middles of the pockets
    s.crack([(-0.74, -0.300, 0.0050), *[(x, z, 0.0050) for x, z in row], (0.76, -0.185, 0.0046)], rough=0.0040, old=1)
    for k, (x, z) in enumerate(row):                       # they lie level, each a step beside the other, as at Hohe Buche
        some = s.chance.uniform
        s.pocket(x, z, 0.0 if k == 3 else some(-3, 3), 0.150 if k == 3 else some(0.130, 0.146), 0.058 if k == 3 else some(0.052, 0.059))
    s.crack([(-0.335, -0.350, 0.0066), (-0.372, -0.215, 0.0060), (-0.318, -0.105, 0.0062), (-0.262, 0.035, 0.0058), (-0.118, 0.098, 0.0062), (0.020, 0.168, 0.0058), (0.175, 0.106, 0.0062), (0.250, 0.020, 0.0066),
             (0.344, -0.055, 0.0070), (0.318, -0.175, 0.0074), (0.325, -0.310, 0.0080)], rough=0.0135)
    s.crack([(-0.325, -0.350, 0.0040), (-0.318, -0.47, 0.0040)], rough=0.004)
    s.crack([(0.318, -0.310, 0.0040), (0.322, -0.47, 0.0044)], rough=0.004)
    s.crack([(-0.112, 0.098, 0.0052), (-0.140, 0.215, 0.0046), (-0.070, 0.320, 0.0044), (-0.105, 0.47, 0.0058)], rough=0.010)
    pieces = s.broken()
    plug = at_point(pieces, 0.0, -0.15, s)
    flakes = ((0.335, -0.060, 0.090, 0.046), (0.322, -0.185, 0.070, 0.036), (0.190, 0.100, 0.075, 0.036), (-0.262, 0.030, 0.070, 0.034), (-0.118, 0.110, 0.055, 0.026), (-0.350, -0.225, 0.060, 0.028))
    loose = [s.piece(home, pieces[plug][0], (0.0, 0.002, 0.002), (2.4, 0.4, -4.0), (-0.33, -0.36), apart=0.070, flakes=flakes, bare=0.040)]
    rest = []
    for k, (mask, (x, z)) in enumerate(pieces):
        if k != plug:                                      # what lies under the row and before the hole comes out with it
            into = loose if z < -0.33 and abs(x) < 0.33 else rest
            into.append(s.piece(home, mask, (0, 0.004 * (k % 2), 0), (0, 0, 0.35 * (-1) ** k), apart=0.080, flakes=flakes, rim_step=0.10))
    return s, rest, loose, (0.0, -0.362 - 0.0285 + 0.0085)


def stone_b(home):
    """Split from one point; the two lower pieces stand open like doors."""
    s = Stone(8)
    knot = (0.030, 0.115)
    s.crack([(*knot, 0.0070), (-0.004, -0.02, 0.0100), (0.024, -0.15, 0.0135), (0.004, -0.265, 0.0180)], rough=0.011)
    s.hole([(-0.0345, -0.47), (0.0355, -0.47), (0.0330, BED + 0.135), (0.021, BED + 0.162), (-0.015, BED + 0.166), (-0.0310, BED + 0.137)])
    s.crack([(*knot, 0.0070), (-0.095, 0.200, 0.0066), (-0.255, 0.232, 0.0058), (-0.355, 0.345, 0.0055), (-0.43, 0.47, 0.0072)], rough=0.012)
    s.crack([(*knot, 0.0066), (0.140, 0.150, 0.0058), (0.205, 0.275, 0.0052), (0.350, 0.325, 0.0055), (0.42, 0.47, 0.0066)], rough=0.012)
    s.crack([(-0.250, 0.232, 0.0055), (-0.312, 0.085, 0.0058), (-0.262, -0.075, 0.0060), (-0.325, -0.260, 0.0066), (-0.296, -0.47, 0.0082)], rough=0.011)
    s.crack([(0.000, -0.030, 0.0060), (0.105, -0.085, 0.0056), (0.205, -0.050, 0.0056), (0.296, -0.190, 0.0060), (0.268, -0.325, 0.0066), (0.322, -0.47, 0.0080)], rough=0.011)
    pieces = s.broken()
    left, right, cap = at_point(pieces, -0.15, -0.2, s), at_point(pieces, 0.16, -0.25, s), at_point(pieces, 0.0, 0.33, s)
    flakes = ((0.030, 0.115, 0.085, 0.046), (-0.250, 0.225, 0.070, 0.036), (-0.262, -0.075, 0.070, 0.036), (0.205, -0.050, 0.070, 0.036), (0.275, -0.320, 0.080, 0.042), (0.012, -0.150, 0.060, 0.026))
    loose = [s.piece(home, pieces[left][0], (0, 0.008, 0), (-0.8, 0.0, -9.0), (-0.30, -0.2), apart=0.068, flakes=flakes, bare=0.045),
             s.piece(home, pieces[right][0], (0.003, 0.012, 0), (-6.0, 0.0, -4.0), (0.20, -0.06), apart=0.068, flakes=flakes, bare=0.035)]
    rest = [s.piece(home, pieces[cap][0], (0, 0.014, -0.003), (1.6, 0.6, 0), apart=0.085, flakes=flakes)]
    rest += [s.piece(home, mask, (0, 0.003 * (k % 2), 0), (0, 0, 0.3 * (-1) ** k), apart=0.088, flakes=flakes) for k, (mask, _m) in enumerate(pieces) if k not in (left, right, cap)]
    return s, rest, loose, (0.001, BED + 0.0535)


def stone_c(home):
    """Its face has flaked off; the bed joint gapes, and between two old wedges one is missing."""
    s = Stone(14)
    shell = [(-0.335, -0.47), (-0.362, -0.35), (-0.318, -0.24), (-0.370, -0.10), (-0.322, 0.04), (-0.205, 0.110), (-0.135, 0.205), (-0.010, 0.185), (0.065, 0.090), (0.185, 0.105), (0.268, 0.020), (0.238, -0.10),
             (0.318, -0.19), (0.292, -0.31), (0.352, -0.39), (0.330, -0.47)]
    s.crack([(x, z, 0.0032 + 0.0016 * (k % 3)) for k, (x, z) in enumerate(shell)], rough=0.012, step=0.036)
    inside = outline(shell, s.x, s.z)
    s.hole([(-0.265, -0.47), (0.275, -0.47), (0.262, BED + 0.066), (0.10, BED + 0.0545), (0.0, BED + 0.0550), (-0.10, BED + 0.0560), (-0.250, BED + 0.0500)])
    s.crack([(0.02, -0.40, 0.012), (-0.008, -0.27, 0.0085), (0.030, -0.16, 0.0068), (0.000, -0.03, 0.0055), (0.030, 0.13, 0.0045)], rough=0.011)
    s.crack([(0.012, -0.21, 0.0058), (0.12, -0.135, 0.0052), (0.245, -0.105, 0.0042)], rough=0.010)
    s.crack([(0.02, -0.12, 0.0056), (-0.12, -0.060, 0.0050), (-0.215, 0.110, 0.0040)], rough=0.010)
    s.crack([(-0.205, 0.110, 0.0045), (-0.335, 0.215, 0.0040), (-0.375, 0.340, 0.0036), (-0.500, 0.47, 0.0046)], step=0.045)
    first = wavy(s.chance, [(-0.285, -0.47), (-0.300, -0.33), (-0.262, -0.20), (-0.305, -0.06), (-0.185, 0.045), (-0.090, 0.125), (-0.020, 0.050), (0.120, 0.035), (0.190, -0.055), (0.185, -0.17), (0.262, -0.24), (0.250, -0.36), (0.290, -0.47)])
    second = wavy(s.chance, [(-0.200, -0.47), (-0.165, -0.31), (-0.195, -0.20), (-0.080, -0.115), (0.030, -0.165), (0.110, -0.24), (0.172, -0.31), (0.195, -0.47)])
    one, two = outline(first, s.x, s.z), outline(second, s.x, s.z)

    def sunk(p):
        """The flake went off in shells: three terraces, deepest over the open joint."""
        p = np.asarray(p, dtype=float).reshape(-1, 2)
        on = s.value(inside, p) > 0.0
        step = lambda field: scanwall.smooth(-0.0016, 0.0016, s.value(field, p))
        deep = 0.021 + 0.021 * step(one) + 0.022 * step(two) + 0.08 * np.clip(s.value(two, p), 0, 0.12)
        return on * (deep + 0.75 * s.rock(p) - 0.010 * (scanwall.noise(p[:, 0], p[:, 1], 0.055, 9) - 0.5))
    pieces, loose, rest = s.broken(), [], []
    for k, (mask, (x, z)) in enumerate(pieces):
        i, j = np.argwhere(mask)[len(np.argwhere(mask)) // 2]
        if inside[mask].mean() > 0.01:                             # what lies under the flake
            top = float(s.z[mask].max())                              # each leans out over the open joint
            loose.append(s.piece(home, mask, (0, 0.004 * (k % 3), 0), (-s.chance.uniform(2.6, 4.4), 0, s.chance.uniform(-1.6, 0.4)), (x, top), apart=0.062, off=0.0036, sunk=sunk, chip=(0.003, 0.006), folds=(first, second), bare=0.02))
        else:
            rest.append(s.piece(home, mask, (0, 0.003 * (k % 2), 0), apart=0.10, off=0.0036, chip=(0.004, 0.008), rim_step=0.11))
    for x, turn_, seed, out in ((-0.182, 5.0, 2, 0.085), (0.196, -7.0, 6, 0.055)):       # the masons' wedges, gray and split
        made = billet(random.Random(seed), 0.24, (0.098, 0.112), (0.012, 0.052), 1, chamfer=(0.002, 0.005), crush=0.002, tear=0.0, dent=0.006, splinters=0, stations=1)
        bmesh.ops.transform(made, matrix=Matrix.Translation((x, 0.24 - out, BED + 0.0075)) @ Matrix.Rotation(math.radians(turn_), 4, "Z"), verts=made.verts)
        rest.append(wood(home, made, "old", {k: "wood_beam" for k in range(6)}))
    return s, rest, loose, (0.004, BED + 0.0065)


SLOT = {"a": (0.160, 0.058), "b": (0.070, 0.136), "c": (0.184, 0.054)}      # the opening a wedge of ours needs in the floor


def stone_d(home, wedge_="c"):
    """The place at the town pier: a slab of the landing, broken by blows from below, its pieces lifted round the hole."""
    s = Slab(6)
    wide, long = SLOT[wedge_]
    s.crack([(0.0, 0.0, 0.010), (-0.13, 0.055, 0.0085), (-0.27, 0.015, 0.0070), (-0.47, 0.12, 0.0060)], rough=0.012)
    s.crack([(0.0, 0.0, 0.010), (0.14, 0.075, 0.0085), (0.24, 0.060, 0.0070), (0.47, 0.21, 0.0060)], rough=0.012)
    s.crack([(0.02, 0.01, 0.009), (-0.03, 0.20, 0.0075), (0.05, 0.42, 0.0060), (-0.01, 0.62, 0.0052), (0.06, 0.85, 0.0050)], rough=0.012)
    s.crack([(0.0, 0.0, 0.010), (0.075, -0.16, 0.0080), (0.040, -0.33, 0.0070), (0.17, -0.50, 0.0060), (0.13, -0.85, 0.0050)], rough=0.012)
    s.crack([(0.060, -0.20, 0.0070), (-0.12, -0.27, 0.0062), (-0.24, -0.23, 0.0055), (-0.47, -0.36, 0.0050)], rough=0.011)
    s.hole([(-wide / 2, -long / 2), (wide / 2, -long / 2), (wide / 2 - 0.004, long / 2), (-wide / 2 + 0.003, long / 2)])
    flakes = ((0.0, 0.0, 0.16, 0.034), (-0.27, 0.015, 0.07, 0.030), (0.05, 0.40, 0.08, 0.030), (0.24, 0.060, 0.06, 0.028), (0.045, -0.33, 0.08, 0.032))
    loose = []
    for mask, (x, z) in s.broken():
        far = math.hypot(x, z)
        over = min(2.2, 0.9 * min(0.44 / max(abs(x), 1e-3), 0.80 / max(abs(z), 1e-3)))      # it leans on the slab's edge, there
        lift = s.chance.uniform(8.5, 11.5) if far < 0.38 else s.chance.uniform(4.0, 6.0)
        turn = (lift * -z / far, 0.0, lift * x / far)
        loose.append(s.piece(home, mask, (0, 0.002, 0), turn, (x * over, z * over), deep=0.060, apart=0.11, off=0.0034, flakes=flakes, bare=0.012))
    return s, [], loose, (0.0, 0.0)


def nest_crack(letter):
    name = kit.named("nest_crack", letter)
    home = kit.start(name, reference=False)
    s, rest, loose, (x, z) = {"a": stone_a, "b": stone_b, "c": stone_c, "d": stone_d}[letter](home)
    rest.append(s.black(home))
    PLACE[letter] = (round(x, 4), round(1.2 + z, 4))
    whole, burst = kit.join(rest, name), kit.join(loose, "loose")
    spots = np.array([v.co for v in burst.data.vertices])
    print("nest_crack %s: %d triangles, %d of them loose; loose from x %.2f to %.2f, z %.2f to %.2f; the wedge's thin end at x %.3f, z %.3f on the bridge" % (
        letter, sum(len(p.vertices) - 2 for o in (whole, burst) for p in o.data.polygons), sum(len(p.vertices) - 2 for p in burst.data.polygons),
        spots[:, 0].min(), spots[:, 0].max(), spots[:, 2].min() + 1.2, spots[:, 2].max() + 1.2, *PLACE[letter]))
    kit.export(name)
    return kit.check(name)


def wall():
    """work/far_pier_h.glb: the pier with the hole."""
    kit.SPEC["assets"].setdefault("far_pier_h", kit.SPEC["assets"]["far_pier"])
    whole = far_pier.build("far_pier_h", without="N")
    bpy.ops.object.select_all(action="DESELECT")
    whole.select_set(True)
    out = kit.WORK / "far_pier_h.glb"
    bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", use_selection=True, export_yup=True, export_texcoords=True, export_normals=True, export_materials="EXPORT")
    print("wall:", out, sum(len(p.vertices) - 2 for p in whole.data.polygons), "triangles")


# ------------------------------------------------------------------------------------------------------------------ at night, for make/look_night.py
WHERE = {"a": (0.0, 0.8180), "b": (0.001, 0.8150), "c": (0.004, 0.7680)}


def at_night(crack, wedge_, k):
    """The cracked stone in the far pier and the wedge at it: k 0 set, k 1 driven home."""
    import night
    home = bpy.context.scene.collection
    night.stand(home, crack, Matrix.Translation((0.0, FACE, 1.2)))
    x, z = WHERE[kit.letter(wedge_)]
    night.stand(home, wedge_, Matrix.Translation((x, (SET, HOME)[k], z)))


def in_town(crack, wedge_, k):
    """The proposal for the town pier: the slab right of the way, before the tally board; the wedge goes straight down."""
    import landing
    import night
    corners = next(part for n, _k, part, _kinds, _photo in landing.laid() if n == 20)
    x, y = (corners.min(0) + corners.max(0)) / 2 - (0.0, 2.0)
    floor = Matrix.Translation((x, y, 0.0)) @ Matrix.Rotation(math.radians(-90.0), 4, "X")
    home = bpy.context.scene.collection
    night.stand(home, crack, floor)
    night.stand(home, wedge_, floor @ Matrix.Translation((0.0, (SET, HOME)[k] - FACE - 0.05, 0.0 if kit.letter(wedge_) == "b" else -SLOT[kit.letter(wedge_)][1] / 2 + 0.008)))


if __name__ == "__main__":
    good = True
    for word in sys.argv[sys.argv.index("--") + 1:]:
        if word == "wood":
            fresh_wood()
        elif word == "wall":
            wall()
        else:
            good = (word == "d" or wedge(word)) and good
            good = (nest_crack(word) or word == "d") and good              # d is only there for one picture: how it looks at the town pier
    print("places:", PLACE)
