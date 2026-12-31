"""ally_wear.py: what the ally wears and holds, painted piece by piece (make/ally_a.py, ally_b.py, ally_c.py): each its own cloth, its own dye, its own seams.

The finish of the dead lays one cloth round the whole figure. On a living person that looked like clay: coat, hat, boots, face and tool had one brown. Here each
piece gets a photograph of real cloth, leather or wood of its own (Poly Haven and colormass, CC0, work/photos: caban, rough_linen, hessian_380, brown_leather,
wood_table_worn), dyed as the photographs of real people named in the three scripts show it, and on top what a tailor and the years do: seams, hems, lapels, pockets,
buttons, patches, worn edges, mud. All of it is worked out texel by texel from where the texel lies on the person as he stood before he took his pose, so a
seam follows the garment and not the air. The folds of the fine clay go into the same sheet.

    facts(...)                  work/bases/<name>/wear.npz: for each texel where it lies (written when the figure is built)
    paint(name, looks)          work/bases/ally_worn_<x>/: one square sheet for the whole figure, colour, normal, and arm (shade, rough, metal), for tools/dress.py
"""
import copy
import json
import math
import os
import pathlib
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import clay
import kit
import numpy as np
import photo
import surface
from surface import cloud, noise, step, unit

SIDE = clay.FINE
INK = (0.0045, 0.0032, 0.0025)                                   # a drawn line: not quite black, or it reads as a hole


# ------------------------------------------------------------------------------------------------ where each texel lies
def facts(name, whole, shell, shells, stand, given, labels):
    """`shell`: which skin each face belongs to. Lays out all that paint() needs, from the few triangles and from folds.npz of robed.Robed (which goes away:
    tools/dress.py would lay one cloth round the whole figure if it found it)."""
    mesh = whole.data
    file = clay.BASES / name / "folds.npz"
    got = np.load(file)
    metres = float(got["metres"])
    mesh.calc_loop_triangles()
    mesh.calc_tangents()
    n_loops, n_tri = len(mesh.loops), len(mesh.loop_triangles)

    def of(things, key, size, kind=np.float32):
        out = np.empty(len(things) * size, dtype=kind)
        things.foreach_get(key, out)
        return out.reshape(-1, size) if size > 1 else out
    uv, tangent, flip = of(mesh.uv_layers[0].data, "uv", 2) / metres * SIDE - 0.5, of(mesh.loops, "tangent", 3), of(mesh.loops, "bitangent_sign", 1)
    frame, corner = of(mesh.corner_normals, "vector", 3), of(mesh.loops, "vertex_index", 1, np.int32)
    loops, face = of(mesh.loop_triangles, "loops", 3, np.int32), of(mesh.loop_triangles, "polygon_index", 1, np.int32)
    spots = of(mesh.vertices, "co", 3)
    which, parts = np.full(SIDE * SIDE, -1, dtype=np.int32), np.zeros((SIDE * SIDE, 3), dtype=np.float32)
    for k in range(n_tri):
        a, b, c = uv[loops[k]]
        (x0, y0), (x1, y1) = np.floor(np.minimum(np.minimum(a, b), c)).astype(int), np.ceil(np.maximum(np.maximum(a, b), c)).astype(int) + 1
        x, y = np.meshgrid(np.arange(max(x0, 0), min(x1, SIDE)), np.arange(max(y0, 0), min(y1, SIDE)))
        area = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(area) < 1e-9 or not x.size:
            continue
        p = ((b[0] - x) * (c[1] - y) - (c[0] - x) * (b[1] - y)) / area
        q = ((c[0] - x) * (a[1] - y) - (a[0] - x) * (c[1] - y)) / area
        r = 1.0 - p - q
        near = 1.5 / math.sqrt(abs(area) + 1.0)                   # a little over its edge
        inside = (p > -near) & (q > -near) & (r > -near)
        at = (y * SIDE + x)[inside]
        free = (which[at] < 0) | (np.minimum(np.minimum(p, q), r)[inside] >= 0)
        at = at[free]
        which[at] = k
        parts[at] = np.stack([p[inside][free], q[inside][free], r[inside][free]], 1)
    there = np.flatnonzero(which >= 0)
    k, share = which[there], parts[there]
    mix = lambda values: (values[loops[k]] * share[..., None]).sum(1).astype(np.float32)
    # where each corner lay before the pose: its own weights turned back
    base = spots.copy()
    of_face = shell[face]
    for number, s in enumerate(shells):
        mine = np.unique(corner[loops[of_face == number]])
        few = clay.Piece(spots[mine].astype(float), np.zeros((0, 3), dtype=np.int32))
        few.f = s.high.f[:1]
        import dressed
        dressed.inherit(few, s.high, near=3)
        turn, move = np.zeros((len(mine), 3, 3)), np.zeros((len(mine), 3))
        for j, bone in enumerate(given):
            much = few.w[:, j]
            if much.any():
                r = np.array(stand.turn[bone])
                turn += much[:, None, None] * r
                move += much[:, None] * (np.array(stand.place[bone]) - r @ stand.head[bone])
        back = np.swapaxes(turn, 1, 2)                           # where two bones pull against each other there is no one answer: then the nearest
        base[mine] = np.linalg.solve(back @ turn + 1e-4 * np.eye(3), (back @ (spots[mine] - move)[..., None])[..., 0][..., None] + 1e-4 * spots[mine][..., None])[..., 0]
    n = unit(mix(frame))
    t = mix(tangent)
    t = unit(t - n * (t * n).sum(-1, keepdims=True))
    high = got["normal"].reshape(-1, 3)[there].astype(np.float32)
    high = unit(high)
    a, b, c = (spots[corner[loops[:, i]]] for i in range(3))
    real = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2.0
    a, b, c = (uv[loops[:, i]] / SIDE for i in range(3))
    flat = np.abs((b - a)[:, 0] * (c - a)[:, 1] - (c - a)[:, 0] * (b - a)[:, 1]) / 2.0
    own = np.array([math.sqrt(real[of_face == i].sum() / max(flat[of_face == i].sum(), 1e-12)) for i in range(len(shells))], dtype=np.float32)      # metres to the side of the sheet, skin by skin
    lost = ~np.isfinite(high).all(1) | ((high * n).sum(-1) < 0.05)
    high[lost] = n[lost]
    rest = got["rest"].reshape(-1, 4)[there].astype(np.float32) / 255.0
    np.savez(clay.BASES / name / "wear.npz", metres=metres, own=own, there=there, shell=of_face[k].astype(np.int16), pose=mix(spots[corner]), base=mix(base[corner]), frame=n, tangent=t,
             flip=np.sign(flip[loops[k][:, 0]]).astype(np.float32), high=high, rest=rest, chart=face[k])
    (clay.BASES / name / "wear.json").write_text(json.dumps({"skins": labels, "joints": {a: np.asarray(b, dtype=float).round(5).tolist() for a, b in stand.person.joint.items()}}))
    os.replace(file, file.with_name("folds_kept.npz"))
    print("wear: %s: %d texels, %.0f to a metre, %.1f %% without a fold of their own" % (name, len(there), SIDE / metres, 100.0 * lost.mean()))


def _even(values, there, skins, wide=(1.0, 4.0, 6.0, 4.0, 1.0)):
    """Evens numbers out over their neighbours in the sheet, two texels far, never from one skin to another (the pieces of the sheet lie five apart)."""
    sheet, own = np.zeros(SIDE * SIDE, dtype=np.float32), skins.reshape(SIDE, SIDE)
    sheet[there] = values
    sheet = sheet.reshape(SIDE, SIDE)
    for axis in (0, 1):
        whole, much = np.zeros_like(sheet), np.zeros_like(sheet)
        for step_, w in zip(range(-2, 3), wide):
            same = np.roll(own, step_, axis) == own
            whole += np.where(same, np.roll(sheet, step_, axis), 0.0) * w
            much += same * w
        sheet = whole / much
    return sheet.ravel()[there]


class Part:
    """The texels of one skin. b: where they lay before the pose, p: in it (metres); n: the fine normal; open: 0 shut to 1 free; fold: 0 valley, 1 ridge; mark, dim: what
    the script wrote on the clay (pale=, dim= of Dressed.shell)."""

    def __init__(self, got, some, joint):
        self.b, self.p, self.n, self.f = (got[k][some] for k in ("base", "pose", "high", "frame"))
        self.open, self.fold, self.mark, self.dim = got["rest"][some].T
        self.x, self.y, self.z = self.b.T
        self.joint, self.size = joint, len(some)
        self.height, self.solid = np.zeros(self.size, dtype=np.float32), np.zeros((self.size, 3), dtype=np.float32)
        self.colour, self.rough, self.metal = np.ones((self.size, 3), dtype=np.float32), np.full(self.size, 0.9, dtype=np.float32), np.zeros(self.size, dtype=np.float32)

    # ---- places
    def limb(self, first, second):
        """(share along from the first joint to the second, metres past the first, degrees round it with 0 in front, metres off its line)."""
        a, b = np.array(self.joint[first]), np.array(self.joint[second])
        way = (b - a) / np.linalg.norm(b - a)
        far = (self.b - a) @ way
        off = self.b - a - far[:, None] * way
        front = np.array([0.0, -1.0, 0.0]) - way * -way[1]
        front /= np.linalg.norm(front)
        side = np.cross(way, front)
        return far / np.linalg.norm(b - a), far, np.degrees(np.arctan2(off @ side, off @ front)), np.linalg.norm(off, axis=1)

    def round(self, y=0.0):
        """Degrees round the body, 0 in front, plus to its left."""
        return np.degrees(np.arctan2(self.x, -(self.y - y)))

    def elbow(self, side, first="shoulder", middle="elbow", last="hand"):
        """(metres past the joint in the middle of a limb, below 0 before it; degrees round the limb)."""
        k = "l-" if side == ".L" else "r-"
        t, far, turn, _r = self.limb(k + middle, k + last)
        up, before, turn_, _r = self.limb(k + first, k + middle)
        long = float(np.linalg.norm(np.array(self.joint[k + middle]) - np.array(self.joint[k + first])))
        return np.where(far > 0, far, np.minimum(before - long, 0.0)), np.where(far > 0, turn, turn_)

    def low(self, turns, bins=72):
        """How high each texel lies over the lower edge of the garment, which runs unevenly round it."""
        k = ((turns + 180.0) / 360.0 * bins).astype(int) % bins
        edge = np.array([np.percentile(self.z[k == i], 0.4) if (k == i).any() else np.nan for i in range(bins)])
        some = np.isfinite(edge)
        edge = np.interp(np.arange(bins), np.flatnonzero(some), edge[some])
        for _k in range(2):
            edge = 0.25 * np.roll(edge, 1) + 0.5 * edge + 0.25 * np.roll(edge, -1)
        return self.z - np.interp((turns + 180.0) / 360.0 * bins - 0.5, np.arange(-1, bins + 1), np.r_[edge[-1], edge, edge[0]])

    # ---- cloth
    def stuff(self, name, colour, wide=0.6, contrast=1.5, deep=1.0, rough=0.93, turn=0.0, turned=None):
        """Laid on from three sides, so that no seam of the sheet is seen: a photograph, `wide` metres to a side, in a colour of ours."""
        halves, _mean = photo.scan(name)
        spots, n = self.b, np.abs(self.n if turned is None else turned)
        if turn:
            c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
            spots = spots @ np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], dtype=np.float32)
        share = n ** 4.0
        share /= share.sum(-1, keepdims=True)
        light, bent, dull = np.zeros(self.size, dtype=np.float32), np.zeros((self.size, 3), dtype=np.float32), np.zeros(self.size, dtype=np.float32)
        x, y, z = spots.T
        for axis, (a, b, i, j) in enumerate(((y, z, 1, 2), (x, z, 0, 2), (x, y, 0, 1))):
            got = photo.at(halves, a / wide + 0.31 * axis, b / wide + 0.17 * axis, wide * self.dense)
            light += share[:, axis] * got[:, :3].mean(-1)
            bent[:, i] += share[:, axis] * got[:, 3] * deep
            bent[:, j] += share[:, axis] * got[:, 4] * deep
            dull += share[:, axis] * got[:, 5]
        self.solid = self.solid + bent
        self.colour = np.array(colour, dtype=np.float32) * np.clip(light, 0.1, 3.0)[:, None] ** contrast
        self.rough = np.clip(rough + 0.25 * (dull - dull.mean()), 0.2, 1.0)
        return self

    def tint(self, much):
        self.colour = self.colour * (much[:, None] if np.ndim(much) == 1 else much)

    def over(self, share, colour, rough=None, metal=None):
        """Another colour, or other stuff (n, 3), where `share` says so."""
        share = np.clip(share, 0.0, 1.0).astype(np.float32)
        self.colour = self.colour + (np.asarray(colour, dtype=np.float32) - self.colour) * share[:, None]
        if rough is not None:
            self.rough = self.rough + (rough - self.rough) * share
        if metal is not None:
            self.metal = self.metal + (metal - self.metal) * share

    def laid(self, share, make):
        """Another cloth over this one where `share` says so: `make` gets the same texels, empty, and dyes them."""
        share = np.clip(share, 0.0, 1.0).astype(np.float32)
        new = copy.copy(self)
        new.height, new.solid = np.zeros(self.size, dtype=np.float32), np.zeros((self.size, 3), dtype=np.float32)
        new.colour, new.rough, new.metal = np.ones((self.size, 3), dtype=np.float32), np.full(self.size, 0.9, dtype=np.float32), np.zeros(self.size, dtype=np.float32)
        make(new)
        self.over(share, new.colour)
        self.rough, self.metal = self.rough + (new.rough - self.rough) * share, self.metal + (new.metal - self.metal) * share
        self.solid, self.height = self.solid + (new.solid - self.solid) * share[:, None], self.height + (new.height - self.height) * share
        return self

    def aged(self, wear=0.35, stain=0.30, seed=1, tone=(1.25, 1.10, 0.95)):
        """Years: clouds of old damp and sun, rubbed pale on the folds' backs, dark in their valleys."""
        x, y, z = self.b.T
        damp, sun = cloud(x * 5.0, y * 5.0, z * 3.2, seed=seed, octaves=4), cloud(x * 13.0, y * 13.0, z * 9.0, seed=seed + 7, octaves=3)
        self.tint(1.0 - stain * step(0.45, 0.70, damp) + 0.45 * stain * (sun - 0.5))
        rub = step(0.60, 0.92, self.fold) * (0.45 + 0.9 * noise(x * 60.0, y * 60.0, z * 60.0, seed=seed + 3)) * wear
        self.colour = self.colour * (1.0 + rub[:, None] * np.array(tone, dtype=np.float32))
        self.tint(1.0 - 0.50 * step(0.46, 0.10, self.fold))
        return self

    def wrinkles(self, t, turn, side=0.0, reach=0.085, count=7.0, deep=0.0032, seed=1, inside=None, shade=0.50):
        """The creases that cloth lays round a joint. t: metres past it, turn: degrees round the limb, `side`: where they crowd together (the inside of the bend)."""
        away = np.abs((turn - side + 180.0) % 360.0 - 180.0) / 180.0
        warp = 0.55 * noise(turn * 0.028, t * 9.0, seed=seed) + 0.25 * noise(turn * 0.07, t * 26.0, seed=seed + 1)
        run = t / 0.16 * count * (1.0 - 0.42 * away) + warp * 2.0
        ridge = 1.0 - 1.9 * np.abs(np.sin(np.pi * 0.5 * run)) ** 0.75
        much = np.exp(-(t / reach) ** 2) * (1.0 - 0.60 * away) * (0.35 + 0.95 * noise(turn * 0.022, t * 14.0, seed=seed + 2)) * (1.0 if inside is None else inside)
        self.height = self.height + deep * ridge * much
        self.tint(1.0 + shade * np.clip(ridge, -1.0, 1.0) * np.clip(much, 0.0, 1.0))

    def crumple(self, u, v, deep=0.0040, seed=1, much=1.0, shade=0.44):
        """Long soft creases in cloth that has been slept in: u and v in creases, ridges run along v."""
        w = noise(u * 0.5, v * 0.7, seed=seed)
        a = 1.0 - np.abs(2.0 * cloud(u + 1.6 * w, v, seed=seed + 1, octaves=2) - 1.0) * 1.6
        ridge = np.clip(a, -1.0, 1.0) ** 3
        self.height = self.height + deep * ridge * much
        self.tint(1.0 + shade * (ridge - 0.25) * much)

    def mud(self, height, much=0.7, colour=(0.090, 0.066, 0.044), seed=5):
        """Dried mud of the road: thick at the foot, in splashes above."""
        x, y, z = self.b.T
        torn = cloud(x * 16.0, y * 16.0, z * 16.0, seed=seed, octaves=4)
        self.over(much * step(height, 0.25 * height, z + 0.9 * height * (torn - 0.5) * 1.6) * (0.55 + 0.6 * noise(x * 90.0, y * 90.0, z * 90.0, seed=seed + 1)), colour, rough=0.97)

    def line(self, off, wide=0.0035, much=0.9, sink=0.0012, colour=INK):
        """A drawn line where `off` (metres) is 0: a seam, an edge. It lies a little deeper than the cloth."""
        wide = wide * 1.45                                       # as wide as the ink round the figure from three metres away
        near = step(wide * 0.5 + 0.7 / self.dense, wide * 0.5 - 0.3 / self.dense, np.abs(off))
        self.over(near * much, colour)
        self.height = self.height - sink * np.exp(-(off / (0.8 * wide)) ** 2)

    def valley(self, much=1.0, low=0.16, high=0.34, seed=1, broken=0.45, colour=INK, inside=1.0):
        """Ink in the deep of the folds, as a pen goes along them: it swells, thins out and stops. `broken`: how much of a fold is left without."""
        x, y, z = self.b.T
        hand = cloud(x * 21.0, y * 21.0, z * 21.0, seed=seed, octaves=2)
        edge = low + (high - low) * step(broken - 0.12, broken + 0.22, hand) * 1.0
        self.over(much * step(edge + 0.035, edge - 0.035, self.fold) * step(broken - 0.10, broken + 0.02, hand) * inside, colour)

    def strokes(self, u, v, wide=0.0016, apart=0.012, long=0.035, much=0.8, seed=1, inside=1.0, share=0.5):
        """Short pen strokes: they run along v, lie `apart` in u (metres both), each with its own beginning and end, pointed at both."""
        row = np.floor(u / apart + 0.35 * (noise(v * 22.0, u * 9.0, seed=seed) - 0.5))
        off = (u / apart + 0.35 * (noise(v * 22.0, u * 9.0, seed=seed) - 0.5) - row - 0.5) * apart
        some = np.modf(np.abs(np.sin(row * 12.9898 + seed) * 43758.5453))[0]
        at = v / long + some * 7.0
        cell = np.floor(at)
        there = np.modf(np.abs(np.sin(row * 78.233 + cell * 37.719 + seed) * 24634.6345))[0] < share
        swell = np.clip(np.sin(np.pi * (at - cell)), 0.0, 1.0) ** 0.7
        half = 0.5 * wide * swell
        self.over(much * there * step(half + 0.6 / self.dense, half - 0.3 / self.dense, np.abs(off)) * (swell > 0.12) * inside, INK)

    def seam(self, off, inside=None, much=0.75, pucker=0.0012, along=None):
        """Two cloths sewn together: a thin dark line in a shallow valley, small creases that run off it."""
        some = 1.0 if inside is None else np.clip(inside, 0.0, 1.0)
        near = np.exp(-(off / 0.0032) ** 2) * some
        self.over(near * much, INK)
        self.height = self.height - 0.0022 * np.exp(-(off / 0.0055) ** 2) * some
        if along is not None:
            self.height = self.height + pucker * np.exp(-(np.abs(off) / 0.013) ** 1.5) * np.sin(along * 330.0 + 3.0 * noise(along * 40.0, along * 0.0, seed=9)) * some

    def stitch(self, off, along, colour=(0.30, 0.24, 0.16), long=0.013, much=0.8, inside=None):
        """A row of coarse stitches along a line."""
        t = np.abs((along / long) % 1.0 - 0.5) * 2.0
        near = np.exp(-(off / 0.0017) ** 2) * step(0.72, 0.50, t) * (1.0 if inside is None else inside)
        self.over(near * much, colour)
        self.height = self.height + 0.0006 * near

    def button(self, x, z, there, size=0.011, colour=(0.20, 0.125, 0.065), metal=0.0):
        """A button at (x, z), seen from in front: `there`: 1 on the side of the garment where it sits."""
        far = np.hypot(self.x - x, self.z - z)
        self.over(step(size * 1.45, size * 1.05, far) * 0.9 * there, INK)
        self.over(step(size + 0.0006, size - 0.0006, far) * there, np.array(colour) * 1.0, rough=0.45, metal=metal)
        self.over(step(size * 0.25, size * 0.12, np.abs(np.hypot(np.abs(self.x - x) - 0.003, self.z - z))) * there * 0.8, INK)
        self.height = self.height + 0.0035 * step(size, size * 0.6, far) * there


# ------------------------------------------------------------------------------------------------ the sheet
GATE_LAMP = (0.0, -3.1, 2.9)                                     # where it hangs in the game's world (tools/night.py)
SKIN = ("face", "head", "hand", "arm")


def lamp_side():
    """The way to the gate's lamp in the figure's own frame, as far as the one on the bridge sees it: the ally stands in one place all night (dressed.PLACE)."""
    import dressed
    x, y, turn = dressed.PLACE
    a, way = math.radians(-turn), np.array([GATE_LAMP[0] - x, GATE_LAMP[1] - y])
    way = np.array([math.cos(a) * way[0] - math.sin(a) * way[1], math.sin(a) * way[0] + math.cos(a) * way[1]])
    return unit(np.array([way[0], 0.25 * way[1] - 0.10 * abs(way[0]), 0.24 * np.linalg.norm(way)], dtype=np.float32))


def paint(name, looks, shade=0.62, folds=1.6, crease=0.68, bleached=0.125, never=()):
    """`looks`: {name of a skin: function(Part)}. shade: how dark it is where the clay is shut in; folds: how much deeper than they are the folds are lit;
    crease: how much lighter their backs and darker their valleys are; bleached: how pale the cloth is on the side that hangs in the lamp's light every night: that
    side alone catches it, a narrow warm edge on a dark figure; `never`: skins that have enough pale cloth without it."""
    got = dict(np.load(clay.BASES / name / "wear.npz"))
    about = json.loads((clay.BASES / name / "wear.json").read_text())
    joint = {k: np.array(v) for k, v in about["joints"].items()}
    metres, there, dense = float(got["metres"]), got["there"], SIDE / float(got["metres"])
    own_metres = got["own"] if "own" in got else np.full(len(about["skins"]), metres)
    fine = (SIDE / own_metres[got["shell"]]).astype(np.float32)   # texels to a metre at each spot
    total = len(there)
    colour, way, arm = np.zeros((SIDE * SIDE, 3), dtype=np.float32), np.zeros((SIDE * SIDE, 3), dtype=np.float32), np.zeros((SIDE * SIDE, 3), dtype=np.float32)
    height, solid, skins = np.zeros(SIDE * SIDE, dtype=np.float32), np.zeros((total, 3), dtype=np.float32), np.full(SIDE * SIDE, -1, dtype=np.int32)
    skins[there] = got["shell"]
    got["rest"] = got["rest"].copy()
    for k in (2, 3):                                              # what the script wrote on the clay lies there corner by corner: made even, or a stripe has steps
        got["rest"][:, k] = _even(got["rest"][:, k], there, skins)
    for number, label in enumerate(about["skins"]):
        some, look = np.flatnonzero(got["shell"] == number), looks[label]
        if not len(some):
            continue
        part = Part(got, some, joint)
        part.dense = SIDE / float(own_metres[number])
        soft = look(part) or 1.0                                 # a look may say that its folds count less: skin
        if label not in SKIN and label not in never:
            pale = part.colour.mean(-1, keepdims=True)
            much = step(0.55, 0.92, unit(0.65 * part.f + 0.35 * part.n) @ lamp_side())[:, None] * np.clip((bleached - pale) / bleached, 0.0, 1.0)
            part.colour = part.colour + (part.colour / np.maximum(pale, 1e-4) * 0.75 + 0.25) * bleached * much * 0.9
        light = (1.0 - shade + shade * step(0.05, 0.85, part.open)) * (1.0 + crease * soft * (part.fold - 0.5) * 2.0)
        spots = there[some]
        colour[spots] = np.clip(part.colour * light[:, None], 0.0015, 0.85)
        arm[spots] = np.stack([np.ones(part.size, dtype=np.float32), np.clip(part.rough, 0.05, 1.0), np.clip(part.metal, 0.0, 1.0)], -1)
        height[spots], solid[some] = part.height, part.solid
    # what is drawn in height becomes slopes along the sheet; over the edge of a skin nothing is known, there it is level
    sheet, own = height.reshape(SIDE, SIDE), skins.reshape(SIDE, SIDE)
    slopes = []
    for axis in (1, 0):
        up, down = np.roll(sheet, -1, axis), np.roll(sheet, 1, axis)
        a, b = np.roll(own, -1, axis) == own, np.roll(own, 1, axis) == own
        slopes.append((np.where(a & b, (up - down) / 2.0, 0.0)).ravel()[there] * fine)
    n, t, high = got["frame"], got["tangent"], got["high"]
    b = np.cross(n, t) * got["flip"][:, None]
    bent = unit(n + (high - n) * folds)
    bent = unit(bent - (solid - bent * (solid * bent).sum(-1, keepdims=True)))
    x, y, z = (bent * t).sum(-1), (bent * b).sum(-1), np.maximum((bent * n).sum(-1), 0.25)
    w = np.stack([x / z - np.clip(slopes[0], -1.0, 1.0), y / z - np.clip(slopes[1], -1.0, 1.0), np.ones_like(x)], -1)
    way[there] = unit(np.clip(w, -2.2, 2.2))
    from arms_skin import keep, spread
    inside = (skins >= 0).reshape(SIDE, SIDE)
    where = clay.BASES / ("ally_worn_" + kit.letter(name)) / "textures"
    keep(where / "colour.png", kit.display(spread(colour.reshape(SIDE, SIDE, 3), inside, 6)))
    way = spread(way.reshape(SIDE, SIDE, 3), inside, 6)
    keep(where / "normal.png", np.where(np.abs(way).sum(-1, keepdims=True) > 0, way, np.array([0.0, 0.0, 1.0], dtype=np.float32)) * 0.5 + 0.5)
    keep(where / "arm.png", spread(arm.reshape(SIDE, SIDE, 3), inside, 6))
    note = where.parent / "_new_photographs.json"
    note.write_text(json.dumps({"ally_worn_" + kit.letter(name): {k: "textures/%s.png" % k for k in ("colour", "normal", "arm")}}, indent=1))
    os.replace(note, where.parent / "photographs.json")
    print("wear: painted %s: %d skins, %d texels, mean light %.3f" % (name, len(looks), total, float(colour[there].mean())), flush=True)
    return metres


def material(name):
    """The sheet as the material of the figure (in assets.json)."""
    import base
    return base.use("ally_worn_" + kit.letter(name), float(np.load(clay.BASES / name / "wear.npz")["metres"]))


# ------------------------------------------------------------------------------------------------ what more than one of them has
def skin(part, shadow=1.0, tone=(0.255, 0.140, 0.088), hair=None, seed=2):
    """Weathered skin: uneven, red where the blood is near, dark in its creases. `shadow`: how much light reaches it (a hat); `hair`: (share, colour)."""
    x, y, z = part.b.T
    spots = cloud(x * 55.0, y * 55.0, z * 55.0, seed=seed, octaves=4)
    red = cloud(x * 24.0, y * 24.0, z * 24.0, seed=seed + 4, octaves=2)
    part.colour = np.array(tone, dtype=np.float32) * (0.86 + 0.28 * spots)[:, None] * (1.0 + (red - 0.5)[:, None] * np.array([0.08, -0.16, -0.16], dtype=np.float32))
    part.tint(1.0 - 0.55 * step(0.44, 0.15, part.fold))
    part.colour = part.colour * (1.0 + step(0.58, 0.95, part.fold)[:, None] * np.array([0.30, 0.10, 0.06], dtype=np.float32))
    part.rough = 0.62 + 0.2 * spots
    if hair is not None:
        share, colour = hair
        strand = noise(x * 420.0, y * 420.0, z * 60.0, seed=seed + 9)
        part.over(share, np.array(colour, dtype=np.float32) * (0.45 + 1.05 * strand)[:, None] * (0.7 + 0.6 * part.fold)[:, None], rough=0.85)
    part.tint(shadow if np.ndim(shadow) else np.full(part.size, shadow, dtype=np.float32))
    return 0.35


def hand(part, seed=2):
    """A working hand: brown from the weather, darker toward the sleeve, with red knuckles and dirt in the creases."""
    skin(part, seed=seed)
    grime = cloud(part.x * 70.0, part.y * 70.0, part.z * 70.0, seed=seed + 20, octaves=3)
    part.tint(1.0 - 0.20 * step(0.48, 0.72, grime) - 0.25 * step(0.50, 0.25, part.open))
    return 0.6


def boot(part, colour=(0.062, 0.032, 0.017), sole=0.026, seed=3, damp=0.10, top=None):
    """Old leather: cracked where the foot bends, black with damp below, pale where the toe has been knocked; a sole of its own with a welt."""
    x, y, z = part.b.T
    part.stuff("brown_leather", colour, wide=0.34, contrast=1.3, deep=1.3, rough=0.62)
    old = cloud(x * 22.0, y * 22.0, z * 22.0, seed=seed, octaves=4)
    part.tint(0.70 + 0.65 * old)
    part.tint(1.0 - 0.45 * step(damp, damp * 0.4, z + 0.05 * (old - 0.5)))
    knock = step(0.56, 0.90, part.fold) * step(0.42, 0.62, noise(x * 85.0, y * 85.0, z * 85.0, seed=seed + 1))
    part.over(0.55 * knock, np.array([0.150, 0.090, 0.052]), rough=0.85)
    part.over(step(sole + 0.0015, sole - 0.0015, z), np.array([0.020, 0.013, 0.009]), rough=0.9)
    part.line(z - sole, 0.0040)
    part.stitch(z - sole - 0.0065, x + y, colour=(0.22, 0.17, 0.11), long=0.016)
    part.mud(0.050, 0.40, (0.062, 0.043, 0.028), seed=seed + 5)
    return 1.0


def rope(part, colour=(0.165, 0.112, 0.060), seed=4):
    """Hemp: the lay of its strands comes from the form, the fibres from here."""
    x, y, z = part.p.T
    fibre = noise(x * 260.0, y * 260.0, z * 90.0, seed=seed)
    part.colour = np.array(colour, dtype=np.float32) * (0.45 + 1.0 * fibre)[:, None]
    part.tint((0.75 + 0.5 * cloud(x * 14.0, y * 14.0, z * 14.0, seed=seed + 1)) * (0.40 + 1.15 * step(0.25, 0.80, part.fold)))
    part.rough[:] = 0.95
    return 1.0


def pole(part, foot, top, colour=(0.120, 0.074, 0.040), grip=None, radius=0.015, seed=6):
    """A wooden rod from `foot` to `top` (in the pose): the grain runs along it. `grip`: metres from its foot where hands have darkened it. Returns metres along it."""
    way = (np.asarray(top, dtype=float) - foot)
    long = np.linalg.norm(way)
    way = way / long
    s = (part.p - foot) @ way
    off = part.p - foot - s[:, None] * way
    one = np.cross(way, [0.0, 1.0, 0.0])
    one /= np.linalg.norm(one)
    turn = np.arctan2(off @ np.cross(way, one), off @ one)
    halves, _mean = photo.scan("wood_table_worn")
    got = photo.at(halves, turn * radius / 0.30, s / 0.45, 0.45 * part.dense)
    part.colour = np.array(colour, dtype=np.float32) * np.clip(got[:, :3].mean(-1), 0.1, 3.0)[:, None] ** 1.1
    part.tint(0.72 + 0.6 * cloud(turn * 0.6, s * 7.0, seed=seed, octaves=4))
    part.tint(1.0 - 0.6 * step(0.62, 0.72, noise(turn * 2.4, s * 3.1, seed=seed + 1)) * step(0.45, 0.6, noise(turn * 9.0, s * 22.0, seed=seed + 2)))
    if grip is not None:
        part.tint(1.0 - 0.45 * np.exp(-((s - grip) / 0.13) ** 2))
    part.rough = 0.60 + 0.25 * got[:, 5]
    return s


def iron(part, share, seed=7, colour=(0.085, 0.066, 0.052)):
    """Forged iron with rust in it."""
    x, y, z = part.p.T
    rust = cloud(x * 60.0, y * 60.0, z * 60.0, seed=seed, octaves=3)
    part.over(share, np.array(colour, dtype=np.float32) * (0.6 + 0.8 * rust)[:, None] * (1.0 + step(0.5, 0.7, rust)[:, None] * np.array([0.5, 0.05, -0.25], dtype=np.float32)), rough=0.50, metal=0.8)


def linen(part, colour=(0.300, 0.240, 0.168), stain=0.40, seed=8, wide=0.42):
    """Unbleached linen, washed many times: thick and thin threads, gray where it is soiled."""
    part.stuff("rough_linen", colour, wide=wide, contrast=1.7, deep=1.2)
    x, y, z = part.b.T
    slub = 0.5 * noise(x * 26.0, y * 26.0, z * 330.0, seed=seed) + 0.5 * noise(x * 330.0, y * 330.0, z * 26.0, seed=seed + 1)
    part.tint(0.80 + 0.40 * slub)
    return part.aged(0.20, stain, seed=seed + 2, tone=(1.0, 1.0, 1.0))


def stocking(part, colour=(0.075, 0.034, 0.024), seed=9):
    """Knitted wool: ribs that run down the leg."""
    part.stuff("caban", colour, wide=0.5, contrast=2.0, deep=1.5)
    side = np.where(part.x > 0, 1.0, -1.0)
    middle = np.array([part.x[side == k].mean() if (side == k).any() else 0.0 for k in (1.0, -1.0)])
    rib = np.sin(np.arctan2(part.x - np.where(side > 0, middle[0], middle[1]), -part.y) * 40.0)
    part.tint(0.80 + 0.30 * rib)
    part.height = part.height + 0.0008 * rib
    return 1.0
