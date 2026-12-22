"""The look round for the dead: three ideas, each a family of grappler, diver and hatchling, and the board Sonlm picks from.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/look_dead.py -- grappler_a diver_a
    ... -- hatchling_a    and the same for _b and _c: one or two figures for each call, or it takes longer than two minutes
    ... -- views:a    ... -- views:b    ... -- views:c      a family's column, when its three figures are done
    ... -- board                                            puts the columns together: pictures/look_dead.png

A  "Still in their work clothes": the bridge's own people in heavy coats. The grappler walks under its hood with a coil of rope over the
   shoulder, the diver holds its coat shut and has lost a boot, the hatchling runs on hands and feet with the coat over its head.
B  "Bare and thin": pulled long by the fall and twisted like a wet cloth, bare but for torn trousers and a rag. The grappler's hands all but
   drag on the deck, the diver hangs on the tips of its toes, the hatchling holds an arm before its eyes: the lantern blinds it.
C  "Wrapped for burial": tied in linen as the dead are, the face under its cloth, only forearms and hands free. The grappler hauls on
   the band it was tied with, the diver has its hands folded, the hatchling's legs are still bound together.

Still figures in one pose each: no bones, no clips. A body is worked like clay and then like wood, on a grid that keeps the distance to
its surface (Clay): limbs and lumps melt together, a V-shaped gouge cuts folds, and the skin of it is brought down to the triangles
asked for. Figures face -y, their own left is +x, feet on z 0.
"""
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "make")]
import bmesh
import bpy
import kit
import numpy as np
import shape
from mathutils import Matrix, Vector

SKIN, SHEET, CLOTH, DARK = "dead_skin", "dead_linen", "dead_cloth", "dead_dark"
FAR = 0.5  # the distance where nothing is near


def v3(p):
    return np.array(p, dtype=np.float64)


def unit(p):
    p = v3(p)
    return p / max(np.linalg.norm(p), 1e-9)


def spline(rows, step):
    """A smooth run through `rows` (points, and behind them any numbers that go along), a point about every `step` metres."""
    rows, out = np.array(rows, dtype=np.float64), []
    for k in range(len(rows) - 1):
        a, b, c, d = rows[max(0, k - 1)], rows[k], rows[k + 1], rows[min(len(rows) - 1, k + 2)]
        many = max(1, int(math.ceil(np.linalg.norm(c[:3] - b[:3]) / step)))
        for i in range(many):
            t = i / many
            out.append((b * 2.0 + (c - a) * t + (a * 2.0 - b * 5.0 + c * 4.0 - d) * t * t + (b * 3.0 - a - c * 3.0 + d) * t ** 3) / 2.0)
    return np.array(out + [rows[-1]])


def frames(points, side=None):
    """Along a path: its way, a direction across it (as near to `side` as can be) and one toward its back or its top."""
    way = np.gradient(points, axis=0)
    way /= np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-9)
    if side is None:  # across the body; upward for what itself runs across the body
        side = (0.0, 0.0, 1.0) if abs(unit(points[-1] - points[0])[0]) > 0.8 else (1.0, 0.0, 0.0)
    across = v3(side) - way * (way @ v3(side))[:, None]
    across /= np.maximum(np.linalg.norm(across, axis=1, keepdims=True), 1e-9)
    deep = np.cross(way, across)
    return way, across, deep if deep[0] @ v3((0.0, 1.0, 0.6)) >= 0.0 else -deep


# ------------------------------------------------------------------------------------------ clay


class Clay:
    """Stuff on a grid of `step` metres. Every point keeps its distance to the surface, under 0 inside."""

    def __init__(self, low, high, step=0.008):
        self.step, self.low = step, v3(low) - 3.0 * step
        self.far = np.full(np.ceil((v3(high) + 3.0 * step - self.low) / step).astype(int) + 1, FAR, dtype=np.float32)

    def twin(self):
        """An empty one on the same grid."""
        out = Clay.__new__(Clay)
        out.step, out.low, out.far = self.step, self.low, np.full(self.far.shape, FAR, dtype=np.float32)
        return out

    def _near(self, low, high):
        a = np.clip(np.floor((v3(low) - self.low) / self.step).astype(int), 1, np.array(self.far.shape) - 1)
        b = np.clip(np.ceil((v3(high) - self.low) / self.step).astype(int) + 1, 1, np.array(self.far.shape) - 1)
        if (b <= a).any():
            return None
        x, y, z = (np.float32(self.low[i] + self.step * np.arange(a[i], b[i])) for i in range(3))
        return tuple(slice(i, j) for i, j in zip(a, b)), x[:, None, None], y[None, :, None], z[None, None, :]

    def _mix(self, where, new, soft=0.0, cut=False):
        """Lays `new` on, or takes it away; `soft`: how far the joint is rounded, in metres."""
        old, new = self.far[where], -new if cut else new
        if soft > 0.0:
            h = np.clip(0.5 + 0.5 * ((old - new) if cut else (new - old)) / soft, 0.0, 1.0)
            self.far[where] = new * (1.0 - h) + old * h + (soft if cut else -soft) * h * (1.0 - h)
        else:
            self.far[where] = np.maximum(old, new) if cut else np.minimum(old, new)

    def add(self, other, soft=0.0):
        self._mix(tuple(slice(0, n) for n in self.far.shape), other.far, soft)
        return self

    def limb(self, path, sizes, soft=0.0, facets=None, roll=0.0, twist=0.0, sharp=0.0, side=None, step=0.02, cut=False):
        """A limb along `path`. `sizes`: for each point its half width, or (half width, half depth); the width runs toward `side`.
        `facets`: the ways its flat sides look, in degrees from `side` round to the back (without: it is round). `roll` turns them,
        `twist` turns them more and more to the end. `sharp`: 0 for hard corners between them, 6 to 16 for corners worn round."""
        sizes = [s if isinstance(s, (tuple, list)) else (s, s) for s in sizes]
        run = spline([[*p, *s] for p, s in zip(path, sizes)], step)
        points, radii = run[:, :3], np.maximum(run[:, 3:5], 0.002)
        way, across, deep = frames(points, side)
        pad = radii.max(axis=1) * (1.3 if facets else 1.0) + soft + 3.0 * self.step
        found = self._near((points - pad[:, None]).min(axis=0), (points + pad[:, None]).max(axis=0))
        if found is None:
            return self
        whole, x, y, z = found
        first, mine = np.array([s.start for s in whole]), np.full([s.stop - s.start for s in whole], FAR, dtype=np.float32)
        long = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))])
        long /= max(long[-1], 1e-9)
        for k in range(len(points) - 1):
            a, b, reach = points[k], points[k + 1], max(pad[k], pad[k + 1])
            low = np.maximum(np.floor((np.minimum(a, b) - reach - self.low) / self.step).astype(int) - first, 0)
            high = np.minimum(np.ceil((np.maximum(a, b) + reach - self.low) / self.step).astype(int) + 1 - first, mine.shape)
            if (high <= low).any():
                continue
            here = tuple(slice(i, j) for i, j in zip(low, high))
            p = [x[here[0]] - np.float32(a[0]), y[:, here[1]] - np.float32(a[1]), z[:, :, here[2]] - np.float32(a[2])]
            ab = np.float32(b - a)
            t = np.clip(sum(q * c for q, c in zip(p, ab)) / np.float32(max(ab @ ab, 1e-12)), 0.0, 1.0)
            p = [q - t * c for q, c in zip(p, ab)]
            u, v, along = (sum(q * np.float32(c) for q, c in zip(p, unit(axis[k] + axis[k + 1]))) for axis in (across, deep, way))
            ru, rv = (np.float32(radii[k, i]) + t * np.float32(radii[k + 1, i] - radii[k, i]) for i in (0, 1))
            if facets:
                turn = np.float32(math.radians(roll)) + np.float32(math.radians(twist)) * (np.float32(long[k]) + t * np.float32(long[k + 1] - long[k]))
                rows = [np.cos(turn + np.float32(math.radians(f))) * u / ru + np.sin(turn + np.float32(math.radians(f))) * v / rv for f in facets]
                if sharp > 0.0:  # a high power in the place of the largest: worn corners
                    size = sum(np.maximum(r, 0.0) ** np.float32(sharp) for r in rows) ** np.float32(1.0 / sharp)
                else:
                    size = np.maximum(np.maximum.reduce(rows), 0.0)
            else:
                size = np.sqrt((u / ru) ** 2 + (v / rv) ** 2)
            thin = np.minimum(ru, rv)
            size = np.maximum(np.sqrt(size * size + (along / thin) ** 2), 1e-4)
            length = np.sqrt(u * u + v * v + along * along)
            np.minimum(mine[here], np.where(size < 0.02, -thin, length - length / size), out=mine[here])
        self._mix(whole, mine, soft, cut)
        return self

    def blob(self, middle, radii, soft=0.0, turn=(0.0, 0.0, 0.0), cut=False):
        """An egg with the half sizes `radii`; `turn`: degrees about x, y and z, or its three axes."""
        radii = v3(radii)
        found = self._near(v3(middle) - radii.max() - soft - 2 * self.step, v3(middle) + radii.max() + soft + 2 * self.step)
        if found is None:
            return self
        where, x, y, z = found
        axes = np.array(shape.at(turn=turn).to_3x3().transposed()) if np.ndim(turn) == 1 else np.asarray(turn)
        p = [x - np.float32(middle[0]), y - np.float32(middle[1]), z - np.float32(middle[2])]
        q = [sum(np.float32(c) * r for c, r in zip(axis, p)) for axis in axes]
        size = np.maximum(np.sqrt(sum((c / np.float32(r)) ** 2 for c, r in zip(q, radii))), 1e-4)
        length = np.sqrt(sum(c * c for c in q))
        self._mix(where, np.where(size < 0.02, -np.float32(radii.min()), length - length / size), soft, cut)
        return self

    def flat(self, point, out, around=None, reach=9.0, soft=0.0):
        """One stroke of an axe: what lies beyond the plane through `point` that looks toward `out` goes, no farther than `reach` from `around`."""
        around = v3(point if around is None else around)
        found = self._near(around - reach, around + reach)
        if found is None:
            return self
        where, x, y, z = found
        over = sum(np.float32(c) * (q - np.float32(p)) for c, q, p in zip(unit(out), (x, y, z), point))
        if reach < 5.0:
            over = np.minimum(over, np.float32(reach) - np.sqrt(sum((q - np.float32(p)) ** 2 for q, p in zip((x, y, z), around))))
        self._mix(where, np.broadcast_to(-over, [s.stop - s.start for s in where]).astype(np.float32), soft, True)
        return self

    def sample(self, points):
        """The kept distance at `points` (n, 3)."""
        q = np.clip((np.asarray(points) - self.low) / self.step, 0.0, np.array(self.far.shape) - 1.001)
        i = q.astype(int)
        f, out = q - i, np.zeros(len(q))
        for corner in np.ndindex(2, 2, 2):
            out += np.where(corner, f, 1.0 - f).prod(axis=1) * self.far[tuple((i + corner).T)]
        return out

    def hit(self, starts, ways):
        """Where the rays from `starts` along `ways` first meet the stuff; nan where they pass it."""
        steps, out = np.arange(0.0, 4.0, self.step * 0.6), np.full(np.shape(starts), np.nan)
        for n, (start, way) in enumerate(zip(np.asarray(starts, dtype=np.float64), np.broadcast_to(np.asarray(ways, dtype=np.float64), np.shape(starts)))):
            along = start + unit(way) * steps[:, None]
            along = along[((along > self.low) & (along < self.low + self.step * (np.array(self.far.shape) - 1))).all(axis=1)]
            value = self.sample(along) if len(along) else np.zeros(0)
            under = np.nonzero(value < 0.0)[0]
            if len(under) and under[0] > 0:
                k = under[0]
                out[n] = along[k - 1] + (along[k] - along[k - 1]) * (value[k - 1] / (value[k - 1] - value[k]))
        return out

    VIEWS = {"front": ((0, 1, 0), lambda a, b: (a, -2.0, b)), "back": ((0, -1, 0), lambda a, b: (a, 2.0, b)), "left": ((-1, 0, 0), lambda a, b: (2.0, a, b)),
             "right": ((1, 0, 0), lambda a, b: (-2.0, a, b)), "top": ((0, 0, -1), lambda a, b: (a, b, 3.0))}

    def gouge(self, line, deep, wide, view="front", lean=0.0, step=0.02, over=0.05):
        """A stroke of a V-shaped gouge, drawn on the stuff as seen from `view`: `line` is points (across, up); from a side (y, z), from
        the top (x, y). `deep` and `wide`: depth and half width at each of them (depth 0: there it runs out). `lean`, -1 to 1: one side
        steeper than the other, as where cloth lies over cloth."""
        way, lift = self.VIEWS[view]
        run = spline([[a, b, 0.0, d, w] for (a, b), d, w in zip(line, deep, wide)], step)
        spots = self.hit([lift(a, b) for a, b in run[:, :2]], way)
        good = ~np.isnan(spots[:, 0])
        if good.sum() < 2:
            raise RuntimeError("that stroke misses the stuff: %s" % (line,))
        first, last = np.nonzero(good)[0][[0, -1]]
        spots, run, good = spots[first:last + 1], run[first:last + 1], good[first:last + 1]
        for i in range(3):
            spots[~good, i] = np.interp(np.nonzero(~good)[0], np.nonzero(good)[0], spots[good, i])
        out = np.stack([self.sample(spots + v3(e) * 2 * self.step) - self.sample(spots - v3(e) * 2 * self.step) for e in np.eye(3)], axis=1)
        for _ in range(3):  # calm the grid's jitter
            for rows in (spots, out):
                rows[1:-1] = (rows[:-2] + rows[1:-1] * 2.0 + rows[2:]) / 4.0
        out /= np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-9)
        deep, wide = np.maximum(run[:, 3], 0.0), np.maximum(run[:, 4], 0.003)
        base = spots - out * deep[:, None]
        for k in range(len(base) - 1):
            a, b = base[k], base[k + 1]
            pad = max(wide[k], wide[k + 1]) * 1.6 + over + 2 * self.step
            found = self._near(np.minimum(a, b) - pad, np.maximum(a, b) + pad)
            if found is None or np.linalg.norm(b - a) < 1e-6:
                continue
            where, x, y, z = found
            ab, p = np.float32(b - a), [x - np.float32(a[0]), y - np.float32(a[1]), z - np.float32(a[2])]
            t = np.clip(sum(q * c for q, c in zip(p, ab)) / np.float32(ab @ ab), 0.0, 1.0)
            p = [q - t * c for q, c in zip(p, ab)]
            tau = unit(b - a)
            n = unit(out[k] + out[k + 1])
            n = unit(n - tau * (n @ tau))
            high, along, off = (sum(q * np.float32(c) for q, c in zip(p, axis)) for axis in (n, tau, np.cross(n, tau)))
            d, w = (np.maximum(np.float32(r[k]) + t * np.float32(r[k + 1] - r[k]), 1e-4) for r in (deep, wide))
            w = w * np.where(off > 0.0, np.float32(1.0 + lean), np.float32(1.0 - lean))
            tool = np.maximum((np.abs(off) * d - high * w) / np.sqrt(w * w + d * d), high - d - np.float32(over))
            self._mix(where, np.maximum(tool, np.abs(along) - np.float32(0.35 * self.step)), 0.0, True)
        return self

    def notch(self, top, foot, wide, out, deep=0.12):
        """A tear: a wedge that closes at `top` and is `wide` at `foot`, cut along `out`, `deep` to both sides."""
        top, foot = v3(top), v3(foot)
        found = self._near(np.minimum(top, foot) - wide - deep, np.maximum(top, foot) + wide + deep)
        if found is None:
            return self
        where, x, y, z = found
        down, slope = unit(foot - top), np.float32(wide / 2.0 / np.linalg.norm(foot - top))
        out = unit(v3(out) - down * (v3(out) @ down))
        t, s, o = (sum(np.float32(c) * (q - np.float32(p)) for c, q, p in zip(axis, (x, y, z), top)) for axis in (down, np.cross(down, out), out))
        tool = np.maximum((np.abs(s) - np.maximum(t, 0.0) * slope) / np.sqrt(1.0 + slope * slope), -t)
        self._mix(where, np.maximum(tool, np.abs(o) - np.float32(deep)).astype(np.float32), 0.0, True)
        return self

    def hem(self, middle, radius, z, tears):
        """Tears a hem at the height z round `middle`: (degrees round from its left, height, width) for each tear."""
        for angle, high, wide in tears:
            way = v3((math.cos(math.radians(angle)), math.sin(math.radians(angle)), 0.0))
            spot = v3((middle[0], middle[1], 0.0)) + way * radius
            self.notch(spot + v3((0, 0, z + high)), spot + way * 0.02 + v3((0, 0, z - 0.06)), wide * (high + 0.06) / high, way, 0.13)
        return self

    def bands(self, body, rows):
        """Bands of cloth round the distances `body`: (a point in the band's middle, the way across it, width, lift at one edge, at the other)."""
        x, y, z = (np.float32(self.low[i] + self.step * np.arange(self.far.shape[i])) for i in range(3))
        for point, across, wide, low, high in rows:
            s = sum(np.float32(c) * (q - np.float32(p)) for c, q, p in zip(unit(across), (x[:, None, None], y[None, :, None], z[None, None, :]), point))
            lift = np.float32(low) + np.float32(high - low) * np.clip(s / np.float32(wide) + 0.5, 0.0, 1.0)
            np.minimum(self.far, np.maximum(body - lift, np.abs(s) - np.float32(wide / 2.0)), out=self.far)
        return self

    def wound(self, body, path, pitch, lift, first=-99.0, last=99.0, hand=1.0, side=None):
        """One long band wound round the distances `body` along `path`, `pitch` metres for each turn; every turn lies over the one before
        it on the path, `lift` metres high. Only the turns `first` to `last`, counted at its front."""
        points = spline([[*p, 0, 0] for p in path], 0.012)[:, :3]
        way, across, deep = frames(points, side)
        long = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))])
        spots = np.argwhere(body < lift + 2.0 * self.step)
        place = self.low + self.step * spots
        for i in range(0, len(spots), 40000):
            some = place[i:i + 40000]
            off = some[:, None, :] - points[None]
            k = np.einsum("ijk,ijk->ij", off, off).argmin(axis=1)
            off = some - points[k]
            along = long[k] + np.einsum("ij,ij->i", off, way[k])
            round_it = np.arctan2(np.einsum("ij,ij->i", off, across[k]), -np.einsum("ij,ij->i", off, deep[k]))  # 0 in front; its ends meet at the back
            turns = along / pitch + hand * round_it / math.tau
            here = tuple(spots[i:i + 40000].T)
            new = body[here] - lift * (1.0 - (turns - np.floor(turns)))
            new = np.maximum(new, np.maximum(turns - last, first - turns) * pitch * 0.8)
            self.far[here] = np.minimum(self.far[here], new.astype(np.float32))
        return self

    def surface(self):
        """Its skin as (points, triangles). Every cell of the grid is cut into six tetrahedra, so the skin is always closed."""
        f = self.far.copy()
        for axis in range(3):
            for end in (0, -1):
                f[tuple(end if i == axis else slice(None) for i in range(3))] = 1e-2
        inside, (nx, ny, nz) = f <= 0.0, f.shape
        count = np.zeros((nx - 1, ny - 1, nz - 1), dtype=np.int8)
        for dx, dy, dz in np.ndindex(2, 2, 2):
            count += inside[dx:nx - 1 + dx, dy:ny - 1 + dy, dz:nz - 1 + dz]
        cells = np.argwhere((count > 0) & (count < 8)).astype(np.int64)
        base = cells[:, 0] * ny * nz + cells[:, 1] * nz + cells[:, 2]
        corner = np.array([dx * ny * nz + dy * nz + dz for dz in (0, 1) for dy in (0, 1) for dx in (0, 1)], dtype=np.int64)
        four = (base[:, None, None] + corner[np.array([(0, 1, 3, 7), (0, 3, 2, 7), (0, 2, 6, 7), (0, 6, 4, 7), (0, 4, 5, 7), (0, 5, 1, 7)])][None]).reshape(-1, 4)
        within = f.ravel()[four] <= 0.0
        many = within.sum(axis=1)
        four, within, many = (a[(many > 0) & (many < 4)] for a in (four, within, many))
        four = np.take_along_axis(four, np.argsort(~within, axis=1, kind="stable"), axis=1)  # the corners inside come first
        pairs = [np.stack([four[many == n][:, list(edge)] for edge in face], axis=1) for n, faces in (
            (1, [((0, 1), (0, 2), (0, 3))]), (3, [((0, 3), (1, 3), (2, 3))]), (2, [((0, 2), (0, 3), (1, 3)), ((0, 2), (1, 3), (1, 2))])) for face in faces]
        pairs = np.concatenate(pairs)  # (triangles, 3, 2): each corner lies between a point inside and one outside
        unique, index = np.unique((pairs[..., 0] * f.size + pairs[..., 1]).ravel(), return_inverse=True)

        def spot(i):
            return np.stack([i // (ny * nz), i // nz % ny, i % nz], axis=1).astype(np.float64)

        a, b = unique // f.size, unique % f.size
        fa, fb = f.ravel()[a], f.ravel()[b]
        share = np.clip(fa / np.minimum(fa - fb, -1e-9), 0.04, 0.96)
        points, faces = self.low + self.step * (spot(a) + (spot(b) - spot(a)) * share[:, None]), index.reshape(-1, 3)
        normal = np.cross(points[faces[:, 1]] - points[faces[:, 0]], points[faces[:, 2]] - points[faces[:, 0]])
        out = (spot(pairs[..., 1].ravel()) - spot(pairs[..., 0].ravel())).reshape(-1, 3, 3).sum(axis=1)
        turned = (normal * out).sum(axis=1) < 0.0
        faces[turned] = faces[turned][:, ::-1]
        return points, faces

    def skin(self, collection, material, triangles, crease=38.0, smooth=1, least=0.006):
        """Its skin as an object of about so many triangles. Crumbs under the share `least` of the whole are swept away."""
        points, faces = self.surface()
        mesh = bpy.data.meshes.new("skin")
        mesh.vertices.add(len(points))
        mesh.vertices.foreach_set("co", points.astype(np.float32).ravel())
        mesh.loops.add(len(faces) * 3)
        mesh.loops.foreach_set("vertex_index", faces.astype(np.int32).ravel())
        mesh.polygons.add(len(faces))
        mesh.polygons.foreach_set("loop_start", np.arange(0, len(faces) * 3, 3, dtype=np.int32))
        mesh.update(calc_edges=True)
        item = bpy.data.objects.new("skin", mesh)
        collection.objects.link(item)
        bpy.context.view_layer.objects.active = item
        for kind, settings in (("SMOOTH", {"factor": 0.5, "iterations": smooth}), ("DECIMATE", {"ratio": min(1.0, triangles / len(faces)), "use_collapse_triangulate": True})):
            change = item.modifiers.new(kind, kind)
            for key, value in settings.items():
                setattr(change, key, value)
            bpy.ops.object.modifier_apply(modifier=change.name)
        work = bmesh.new()
        work.from_mesh(item.data)
        sizes = [(abs(sum(f.verts[0].co.dot(f.verts[1].co.cross(f.verts[2].co)) for f in {g for v in piece for g in v.link_faces})), piece) for piece in kit.islands(work)]
        crumbs = [v for size, piece in sizes if size < least * sum(s for s, _p in sizes) for v in piece]
        if crumbs:
            bmesh.ops.delete(work, geom=crumbs, context="VERTS")
        work.to_mesh(item.data)
        work.free()
        item.data.materials.append(kit.material(material))
        kit.crisp(item, crease)
        return item


class Figure:
    """One of the dead in the making: pieces of clay and plain solids, each with its material. done() makes one object of them."""

    def __init__(self, name, step):
        low, high = kit.spec(name)["box"]
        self.name, self.low, self.high, self.step, self.clays, self.solids = name, v3(low) + (.01, .01, 0), v3(high) - .01, step, [], []
        self.collection = kit.start(name, reference=False)

    def clay(self, material, triangles, **more):
        self.clays.append((Clay(self.low, self.high, self.step), material, triangles, more))
        return self.clays[-1][0]

    def small(self, middle, reach, material, triangles, step=0.0045, **more):
        """A finer grid round `middle`, for a head, a hand or a foot."""
        self.clays.append((Clay(v3(middle) - reach, v3(middle) + reach, step), material, triangles, more))
        return self.clays[-1][0]

    def solid(self, made, material, crease=36.0):
        self.solids.append(shape.put(self.collection, made, "piece", material))
        kit.crisp(self.solids[-1], crease)

    def done(self):
        whole = kit.join([clay.skin(self.collection, material, many, **more) for clay, material, many, more in self.clays] + self.solids, self.name)
        kit.unwrap(whole)
        return kit.finish(self.name)


# ------------------------------------------------------------------------------------------ what every body has

COAT = (12, 58, 104, 150, 205, 246, 290, 334)  # the ways the flat sides of heavy cloth look, none like the next
SLEEVE, LINEN = (20, 95, 170, 230, 310), (20, 75, 128, 180, 232, 285, 340)
BONE = (270, 30, 95, 165)  # skin and bone: flat in front, long sides
WRUNG = (0, 72, 144, 216, 288)
DOWN = v3((0.0, 0.0, -1.0))


def reach(a, c, upper, lower, toward):
    """A limb of two bones from `a` to `c`, bent toward `toward`: (its joint, its end)."""
    a, c = v3(a), v3(c)
    way, length = unit(c - a), min(np.linalg.norm(c - a), (upper + lower) * 0.998)
    share = (upper * upper + length * length - lower * lower) / (2.0 * upper * length)
    side = unit(v3(toward) - way * (v3(toward) @ way))
    return a + way * (upper * share) + side * (upper * math.sqrt(max(0.0, 1.0 - share * share))), a + way * length


def hand(clay, wrist, along, back, thumb, size=0.28, curl=(18, 28, 22), spread=9.0, thumb_out=0.75):
    """A hand: `along` the way its palm runs, `back` the way its back looks, `thumb` the thumb's side, `curl` each finger's three joints."""
    wrist, along, s = v3(wrist), unit(along), size
    back = unit(v3(back) - along * (v3(back) @ along))
    across = np.cross(back, along)
    across *= 1.0 if across @ v3(thumb) > 0.0 else -1.0
    clay.limb([wrist + along * (k * s) for k in (-0.10, 0.08, 0.30, 0.46)], [(0.115 * s, 0.095 * s), (0.150 * s, 0.100 * s), (0.215 * s, 0.085 * s), (0.205 * s, 0.062 * s)],
              side=across, step=0.015, facets=(0, 55, 125, 180, 235, 305), sharp=10)
    for k, (off, long) in enumerate(((0.155, 0.47), (0.053, 0.54), (-0.050, 0.50), (-0.145, 0.40))):
        aim = unit(along + across * math.tan(math.radians(spread * (1.35 - k))))
        spot = wrist + along * (0.44 - 0.02 * abs(k - 1)) * s + across * off * s
        path, angle, r = [spot - aim * 0.05 * s, spot], 0.0, 0.054 * s * (1.0 if k < 3 else 0.88)
        for share, turn in zip((0.44, 0.31, 0.25), curl):
            angle += math.radians(turn)
            spot = spot + (aim * math.cos(angle) - back * math.sin(angle)) * long * share * s
            path.append(spot)
        clay.limb(path, [r, r * 1.05, r * 0.90, r * 0.84, r * 0.58], soft=0.018 * s, side=across, step=0.012)
    aim, spot = unit(along * 0.65 + across * thumb_out - back * 0.30), wrist + along * 0.10 * s + across * 0.12 * s
    clay.limb([spot, spot + aim * 0.18 * s, spot + aim * 0.33 * s + along * 0.03 * s, spot + aim * 0.42 * s + along * 0.09 * s], [0.075 * s, 0.070 * s, 0.056 * s, 0.036 * s], soft=0.05 * s, side=back, step=0.012)


def foot(clay, ankle, way, size=0.26, ball=None):
    """A foot: `way` the toes point over the ground; `ball`: where its ball stands when the heel is up."""
    ankle, way, s = v3(ankle), unit((way[0], way[1], 0.0)), size
    ball = v3((ankle[0], ankle[1], 0.0)) + way * 0.50 * s if ball is None else v3(ball)
    ball[2], side = 0.030, (way[1], -way[0], 0.0)
    clay.limb([ankle - DOWN * 0.05, ankle, ankle * 0.45 + ball * 0.55 - DOWN * 0.012, ball, ball + way * 0.27 * s + DOWN * 0.012],
              [(0.032, 0.040), (0.036, 0.044), (0.040, 0.032), (0.050, 0.026), (0.036, 0.016)], side=side, step=0.015)
    clay.limb([ankle, ankle + DOWN * min(0.055, ankle[2] - 0.028) - way * 0.16 * s], [(0.034, 0.038), (0.036, 0.036)], soft=0.02, side=side)
    clay.flat((0, 0, 0), DOWN, around=(ball[0], ball[1], 0), reach=0.4)


def leg(dark, hip, knee, ankle, sizes, end, tears):
    """A trouser leg, torn off at the share `end` of the shin. `tears`: (degrees round, height, width)."""
    down = unit(ankle - knee)
    cuff = knee + (ankle - knee) * end
    dark.limb([hip, knee, cuff + down * 0.03], sizes, soft=0.03, facets=BONE, sharp=9)
    dark.flat(cuff, down, around=cuff, reach=0.15)
    for angle, high, wide in tears:
        way = v3((math.cos(math.radians(angle)), math.sin(math.radians(angle)), 0.0))
        dark.notch(cuff - down * high + way * 0.05, cuff + down * 0.04 + way * 0.05, wide, way, 0.05)


class Head:
    """A head's axes: at(across, ahead, up) from its middle between the ears. `bow`, `turn`, `tilt`: degrees down, to its left, onto its left shoulder."""
    SKULL = v3((0.0, -0.018, 0.036)), v3((0.077, 0.094, 0.083))

    def __init__(self, middle, bow=0.0, turn=0.0, tilt=0.0, size=(1.0, 1.0, 1.0)):
        rot = Matrix.Rotation(math.radians(turn), 3, "Z") @ Matrix.Rotation(math.radians(bow), 3, "X") @ Matrix.Rotation(math.radians(tilt), 3, "Y")
        self.s, self.f, self.u = (np.array(rot @ Vector(v)) for v in ((1, 0, 0), (0, -1, 0), (0, 0, 1)))
        self.axes, self.middle, self.size = np.array([self.s, self.f, self.u]), v3(middle), v3(size)

    def at(self, s, f, u):
        return self.middle + self.s * s * self.size[0] + self.f * f * self.size[1] + self.u * u * self.size[2]

    def blob(self, clay, spot, radii, soft=0.0, cut=False):
        clay.blob(self.at(*spot), v3(radii) * self.size, soft, self.axes, cut)

    def limb(self, clay, spots, sizes, soft=0.0, **more):
        sizes = [s if isinstance(s, tuple) else (s, s) for s in sizes]
        clay.limb([self.at(*p) for p in spots], [(a * self.size[0], b * self.size[1]) for a, b in sizes], soft, side=self.s, step=0.012, **more)

    def neck(self, clay, nape, wide=0.052):
        clay.limb([*nape, self.at(0, -.040, -.050), self.at(0, -.020, .0)], [wide * 1.1] + [wide] * (len(nape) + 1), 0.03)

    def bare(self, clay, ears=True):
        """Skin over bone in few planes: brow, sunken eyes, cheekbones, a shut mouth."""
        self.blob(clay, *self.SKULL)
        self.blob(clay, (0, .036, .026), (.066, .052, .050), .03)
        self.limb(clay, [(0, .038, -.005), (0, .044, -.060), (0, .044, -.100)], [(.060, .050), (.046, .044), (.027, .027)], .02, facets=(0, 90, 180, 240, 300), sharp=7)
        for x in (1, -1):
            self.limb(clay, [(x * .056, -.005, -.030), (x * .045, .015, -.075), (x * .010, .048, -.102)], [.020, .019, .018], .02)
            self.blob(clay, (x * .046, .056, -.026), (.022, .026, .015), .012)
            self.blob(clay, (x * .034, .106, -.004), (.025, .025, .015), .010, cut=True)
            if ears:
                self.blob(clay, (x * .080, -.012, -.010), (.007, .017, .030), .004)
        self.limb(clay, [(0, .080, .016), (0, .090, -.010), (0, .097, -.034)], [(.010, .012), (.012, .012), (.018, .012)], .012)
        self.limb(clay, [(-.026, .086, -.071), (0, .094, -.067), (.026, .086, -.071)], [.006, .006, .006], cut=True)

    def on(self, s, f, u, lift=0.0):
        """The skull's surface in the direction of that point, `lift` above it."""
        middle, radii = self.SKULL
        way = v3((s, f, u)) - middle
        return self.at(*(middle + way * (1.0 / np.linalg.norm(way / radii) + lift / np.linalg.norm(way))))

    def hair(self, clay, strands, edge=((0, .052, .060), (0, .88, -.48))):
        """Wet hair: a cap that lies close, cut off at the plane `edge` (a point, the way out), and strands. Each strand runs on the skull from
        (across, ahead) near the crown to (across, ahead, up) and hangs straight down from there: its length, its half width."""
        self.blob(clay, (0, -.022, .040), (.083, .099, .088))
        point, out = edge
        clay.flat(self.at(*point), self.s * out[0] + self.f * out[1] + self.u * out[2], around=self.at(0, .10, -.02), reach=.20)
        clay.flat(self.at(0, -.03, -.035), -self.u, around=self.at(0, -.03, -.10), reach=.17)
        for (s, f), rim, long, wide in strands:
            low = self.on(*rim, .006)
            clay.limb([self.on(s, f, .119, .002), self.on((s + rim[0]) * .55, (f + rim[1]) * .55, (.125 + rim[2]) * .55, .006), low, low + DOWN * long * .45 + self.f * .008, low + DOWN * long],
                      [(wide * .7, .008), (wide, .010), (wide, .011), (wide * .7, .009), (.003, .003)], soft=.006, side=self.s, step=.012)

    def hood(self, coat, dark, face):
        """A hood drawn deep: an arch of cloth, dark under it, and in there a narrow face with two dark hollows for eyes. The hollows
        are holes: without them the nose alone looks like one eye."""
        self.blob(coat, (0, -.014, .012), (.118, .136, .150), .05)
        self.limb(coat, [(0, .000, .118), (0, -.085, .118), (0, -.160, .060)], [(.055, .045), (.048, .040), (.030, .028)], .05)  # its peak has fallen back
        self.blob(coat, (0, .150, -.030), (.086, .124, .126), cut=True)
        self.blob(dark, (0, -.018, .030), (.092, .092, .088))
        self.limb(dark, [(0, -.020, -.020), (0, -.030, -.120)], [.070, .066])
        self.limb(face, [(0, .026, .034), (0, .034, -.010), (0, .040, -.062), (0, .040, -.104)], [(.056, .046), (.061, .052), (.050, .047), (.030, .030)], .012, facets=(0, 90, 180, 240, 300), sharp=7)
        self.limb(face, [(0, .080, .012), (0, .090, -.014), (0, .097, -.038)], [(.009, .012), (.012, .012), (.018, .012)], .010)
        for x in (1, -1):
            self.blob(face, (x * .033, .094, -.006), (.022, .042, .017), .006, cut=True)
            self.blob(dark, (x * .033, .046, -.006), (.030, .022, .024))
        self.limb(face, [(-.024, .094, -.072), (0, .102, -.069), (.024, .094, -.072)], [.006, .007, .006], cut=True)

    def veil(self, clay):
        """A head under linen drawn tight: brow, nose and chin press through, eyes and mouth are only hollows."""
        self.blob(clay, (0, -.018, .036), (.086, .103, .092))
        self.blob(clay, (0, .036, .026), (.072, .056, .054), .03)
        self.limb(clay, [(0, .036, .0), (0, .046, -.060), (0, .046, -.106)], [(.068, .060), (.057, .053), (.038, .038)], .03, facets=(0, 90, 180, 240, 300), sharp=8)
        self.limb(clay, [(0, .082, .026), (0, .098, -.006), (0, .106, -.034)], [(.014, .012), (.017, .013), (.021, .013)], .02)
        for x in (1, -1):
            self.blob(clay, (x * .036, .120, .002), (.027, .030, .019), .016, cut=True)
        self.blob(clay, (0, .118, -.070), (.022, .020, .012), .012, cut=True)


def swathe(clay, body, ties, puff=0.014, soft=0.05):
    """The distances `body` grown by cloth that swells between its `ties` (the rows of Clay.bands)."""
    x, y, z = (np.float32(clay.low[i] + clay.step * np.arange(clay.far.shape[i])) for i in range(3))
    grow = np.full(clay.far.shape, puff, dtype=np.float32)
    for point, across, wide, _low, _high in ties:
        s = sum(np.float32(c) * (q - np.float32(p)) for c, q, p in zip(unit(across), (x[:, None, None], y[None, :, None], z[None, None, :]), point))
        t = np.clip((np.abs(s) - np.float32(wide / 2.0)) / np.float32(soft), 0.0, 1.0)
        np.minimum(grow, np.float32(puff) * np.sqrt(1.0 - (1.0 - t) ** 2), out=grow)
    return body - grow


def linen_head(w, head, nape, foot_of_it=.060, share=1.0):
    """A head under its face cloth, with the band that holds the jaw shut, and the neck wound."""
    face, band = w.small(head.middle, .20, SKIN, int(520 * share)), w.small(head.middle, .20, CLOTH, int(220 * share))
    head.veil(face)
    band.bands(face.far, [(head.at(0, .010, 0), head.f + head.u * .14, .058, .008, .014)])
    path = [*nape, head.at(0, -.03, -.03)]
    neck = w.small((v3(nape[0]) + path[-1]) / 2, .17, CLOTH, int(200 * share), .006)
    neck.wound(neck.twin().limb(path, [foot_of_it] + [.060] * len(nape)).far, path, .052, .012)


def loop(clay, middle, one, two, lift, slack=0.0, count=40):
    """A rope's way round the stuff in the plane of `one` and `two`: taut over its bumps, `lift` above them, hanging `slack` lower."""
    middle, one, two = v3(middle), unit(one), unit(two)
    turns = np.linspace(0, math.tau, 90, endpoint=False)
    ways = np.cos(turns)[:, None] * one + np.sin(turns)[:, None] * two
    spots = clay.hit(middle + ways * 0.9, -ways)
    good = ~np.isnan(spots[:, 0])
    spots = spots[good] + ways[good] * lift
    flat = np.stack([(spots - middle) @ one, (spots - middle) @ two], axis=1)
    order, half = sorted(range(len(flat)), key=lambda i: tuple(flat[i])), []
    for run in (order, order[::-1]):  # the hull: a rope does not go into hollows
        chain = []
        for i in run:
            while len(chain) > 1:
                a, b, c = flat[chain[-2]], flat[chain[-1]], flat[i]
                if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) > 0:
                    break
                chain.pop()
            chain.append(i)
        half += chain[:-1]
    path = shape.smooth([Vector(middle + one * flat[i][0] + two * flat[i][1]) for i in half], 0.02, closed=True)
    low, high = min(p.z for p in path), max(p.z for p in path)
    path = [p - Vector((0, 0, slack * ((high - p.z) / (high - low)) ** 2)) for p in path]
    return shape.smooth(path, sum((a - b).length for a, b in zip(path, path[1:])) / count, closed=True)


def ribbon(path, wide, out, thick=0.012, step=0.035, tail=0.5):
    """A loose band of cloth along `path`; for each point its width and `out`, the way its flat side looks. It ends torn, in a slant."""
    rows = spline([[*p, w, *o] for p, w, o in zip(path, wide, out)], step)
    way, rings = np.gradient(rows[:, :3], axis=0), []
    for k, row in enumerate(rows):
        t = unit(way[k])
        n = unit(row[4:7] - t * (row[4:7] @ t))
        side = np.cross(t, n)
        a, b, up = row[:3] - side * row[3] / 2, row[:3] + side * row[3] / 2, n * thick / 2
        if k == len(rows) - 1:
            a = a - t * row[3] * tail
        rings.append([Vector(p) for p in (a - up, b - up, b + up, a + up)])
    return shape.solid(rings)


def wring(clay, spine, first, last, twist, count=3, deep=0.014, wide=0.036):
    """Folds that wind round a body between the shares `first` and `last` of its `spine`, like those of a cloth wrung out."""
    axis = spline([[*p, 0, 0] for p in spine], 0.01)[:, :3]
    _way, across, back = frames(axis)
    for k in range(count):
        line = []
        for i in range(9):
            t = first + (last - first) * i / 8
            j, turn = int(round(t * (len(axis) - 1))), math.tau * (k + 0.3) / count + math.radians(twist) * t
            out = across[j] * math.cos(turn) + back[j] * math.sin(turn)
            line.append(clay.hit([axis[j] + out * 0.35], [-out])[0] + out * (wide - deep * math.sin(math.pi * i / 8)))
        clay.limb(line, [wide] * 9, soft=0.008, cut=True, step=0.014)


# ------------------------------------------------------------------------------------------ A  "Still in their work clothes"


def grappler_a(w):
    """Bent on its way home under the day's work; the coil of rope is still tied across its breast."""
    coat, dark = w.clay(CLOTH, 2500), w.clay(DARK, 950)
    coat.limb([(0, .15, .86), (0, .12, 1.02), (0, -.02, 1.22), (0, -.15, 1.35)], [(.19, .165), (.18, .15), (.225, .15), (.15, .105)], facets=COAT)
    coat.limb([(0, .03, 1.16), (0, .05, .84), (.01, .04, .36)], [(.19, .17), (.225, .225), (.275, .285)], soft=.04, facets=COAT, roll=8)
    trunk, arms = coat.twin().add(coat), []
    for s, sh, wr, toward in ((1, (.20, -.10, 1.27), (.40, .02, .70), (.6, 1, 0)), (-1, (-.21, -.16, 1.24), (-.37, -.33, .66), (-.7, 1, .1))):
        el, wr = reach(sh, wr, .33, .30, toward)
        arms.append((s, el, wr))
        coat.limb([(s * .10, -.07, 1.34), sh, el, wr], [.095, .098, .080, .080], soft=.035, facets=SLEEVE, roll=s * 12)
        coat.flat(wr, unit(wr - el) + v3((0, .15, 0)), around=wr, reach=.19)
    coat.limb([(.09, .06, .84), (.13, -.17, .50)], [.12, .115], soft=.07)  # the front knee pushes the cloth
    for line, deep, wide in (([(-.10, 1.12), (.00, .86), (.03, .38)], [0, .040, .055], [.03, .045, .060]), ([(.02, 1.10), (.17, .80), (.245, .38)], [0, .030, .045], [.03, .04, .05]),
                             ([(-.15, 1.06), (-.13, .80), (-.11, .38)], [0, .040, .055], [.03, .045, .055])):
        coat.gouge(line, deep, wide, lean=.35)
    for line, deep, wide in (([(-.02, 1.36), (.03, 1.0), (.05, .38)], [0, .035, .06], [.03, .045, .06]), ([(.12, 1.28), (.16, .95), (.19, .38)], [0, .035, .055], [.03, .045, .06]),
                             ([(-.12, 1.28), (-.14, .95), (-.13, .38)], [0, .035, .055], [.03, .045, .06])):
        coat.gouge(line, deep, wide, view="back", lean=-.3)
    for view in ("left", "right"):
        coat.gouge([(-.02, 1.02), (.02, .8), (.00, .38)], [0, .03, .05], [.03, .045, .055], view=view, lean=.3)
        coat.gouge([(.12, 1.05), (.17, .8), (.20, .38)], [0, .03, .05], [.03, .045, .055], view=view, lean=-.3)
    coat.limb([(.01, .04, .30), (0, .05, .70), (0, .06, .92)], [(.245, .25), (.200, .195), (.12, .11)], cut=True)
    coat.flat((0, .04, .42), (.10, -.05, -1))
    coat.hem((.01, .04), .27, .41, ((258, .24, .12), (296, .13, .10), (340, .28, .14), (22, .14, .10), (70, .30, .14), (112, .15, .10), (160, .26, .13), (212, .15, .11)))
    coat.limb([(0, -.10, 1.38), (0, -.24, 1.37)], [(.135, .105), (.118, .105)], soft=.05)
    head = Head((0, -.330, 1.250), bow=20, turn=0, tilt=7)
    face = w.small(head.at(0, .04, -.05), .13, SKIN, 260)
    head.hood(coat, dark, face)
    for s, el, wr in arms:
        hand(w.small(wr + DOWN * .1, .22, SKIN, 420), wr - unit(wr - el) * .02, wr - el + v3((0, -.02, -.12)), (s, -.45, 0), (0, -1, 0), .285, curl=(20, 34, 26))
    dark.limb([(0, .08, .98), (0, .06, .60)], [(.15, .14), (.185, .185)])
    for s, an, ball, tears in ((1, (.12, -.19, .085), None, ((275, .16, .05), (20, .10, .05), (150, .13, .05))), (-1, (-.12, .34, .16), (-.12, .21, 0), ((250, .14, .05), (60, .10, .05), (170, .16, .05)))):
        kn, an = reach((s * .10, .13, .86), an, .43, .42, (0, -1, 0))
        leg(dark, (s * .10, .13, .86), kn, an, [.105, .074, .078], .68, tears)
        dark.limb([kn * .5 + an * .5, an], [.047, .046])
        foot(dark, an, (s * .1, -1), .28, ball)
    coil = []
    for k in range(3):
        path = loop(trunk, (-.055 - .015 * k, 0, 1.12), (.50, -.12 + .03 * k, .80), (.03, 1, .1), .024, slack=.03 + .05 * k)
        coil.append([p + Vector((.040 * (1 - k), 0, .014 * (1 - k))) for p in path])
        w.solid(shape.tube(coil[-1], .0215, 6, closed=True), SKIN, 50)
    spot = min(range(len(coil[1])), key=lambda i: (coil[1][i] - Vector((-.02, -.24, 1.08))).length)  # there it is tied
    middle, along = v3(coil[1][spot]), unit(v3(coil[1][(spot + 1) % len(coil[1])]) - v3(coil[1][spot - 1]))
    across = unit(v3(min(coil[0], key=lambda p: (p - coil[1][spot]).length)) - middle)
    for k in range(3):
        turns = np.linspace(0, math.tau, 14, endpoint=False)
        w.solid(shape.tube([Vector(middle + along * (.036 * (k - 1) + .004 * math.sin(3 * a)) + across * .080 * math.cos(a) + np.cross(along, across) * .040 * math.sin(a)) for a in turns], .0165, 5, closed=True), SKIN, 50)


def diver_a(w):
    """Stands as the cold left it: both hands hold the coat shut, and one boot is gone."""
    coat, dark = w.clay(CLOTH, 2800), w.clay(DARK, 600)
    coat.limb([(0, .055, 1.665), (0, .045, 1.605), (0, .03, 1.42), (0, .01, 1.12), (0, 0, .75), (0, 0, .40), (0, .005, .10)],
              [(.070, .062), (.130, .092), (.158, .120), (.138, .118), (.146, .130), (.132, .126), (.108, .110)], facets=COAT)
    fists = []
    for s, sh, wr, toward in ((1, (.138, .04, 1.575), (.052, -.130, 1.405), (.12, -.05, -1)), (-1, (-.138, .04, 1.560), (-.060, -.145, 1.265), (-.12, -.15, -1))):
        el, wr = reach(sh, wr, .31, .26, toward)
        fists.append((s, wr))
        coat.limb([(s * .06, .05, 1.645), sh, el, wr], [.060, .066, .058, .050], soft=.03, facets=SLEEVE, roll=s * 10)
    coat.limb([(-.100, .00, 1.655), (0, .108, 1.690), (.100, .00, 1.655)], [.036, .055, .036], soft=.03)  # the hood has slid back
    for line, deep, wide, lean in (([(.040, 1.30), (.062, 1.0), (.045, .60), (.030, .07)], [0, .042, .050, .055], [.02, .04, .045, .05], .5), ([(-.055, 1.20), (-.085, 1.0), (-.082, .55), (-.072, .07)], [0, .035, .042, .050], [.02, .035, .04, .045], -.3),
                                   ([(.090, 1.30), (.115, 1.0), (.105, .50)], [0, .028, .0], [.02, .03, .02], .2)):
        coat.gouge(line, deep, wide, lean=lean)
    for x in (.055, -.050):
        coat.gouge([(x, 1.52), (x * 1.2, 1.0), (x * 1.3, .07)], [0, .045, .055], [.02, .045, .05], view="back", lean=.3 if x > 0 else -.3)
    for view in ("left", "right"):
        coat.gouge([(.03, 1.05), (.02, .7), (.01, .07)], [0, .032, .045], [.02, .035, .045], view=view)
    cape = w.clay(SHEET, 620)  # a pale cloth over the shoulders: at 4 m the lantern leaves nothing of the coat
    part(cape, coat.far - .011, 1.44)
    cape.hem((0, .03), .155, 1.44, ((285, .07, .06), (320, .10, .07), (0, .06, .07), (45, .10, .07), (90, .07, .08), (140, .11, .07), (185, .07, .07), (232, .09, .06)))
    coat.limb([(0, 0, .0), (0, 0, .30), (0, 0, .52)], [(.084, .086), (.084, .086), (.04, .04)], cut=True)
    coat.hem((0, 0), .115, .08, ((318, .36, .08), (8, .50, .09), (58, .32, .08), (108, .56, .09), (160, .38, .08), (212, .48, .09), (264, .26, .07)))
    head = Head((0, -.070, 1.810), bow=40, turn=8, tilt=11)
    skin = w.small(head.middle, .24, SKIN, 600)
    head.neck(skin, [(0, .045, 1.63)])
    head.bare(skin)
    head.hair(w.small(head.middle, .25, DARK, 480), [((-.03, .02), (-.068, .040, .060), .15, .021), ((-.012, .02), (-.044, .066, .068), .10, .020), ((.006, .02), (-.014, .080, .070), .055, .018),
                                                      ((.03, .02), (.060, .044, .060), .12, .021), ((.035, .0), (.076, .004, .045), .15, .019), ((-.035, .0), (-.077, .000, .045), .17, .019)])
    for s in (1, -1):
        dark.limb([(s * .045, 0, .66), (s * .047, .0, .45), (s * .052, .0, .33)], [.040, .047, .046], facets=BONE, sharp=9)
    dark.limb([(-.05, .005, .40), (-.053, .025, .24), (-.055, .035, .10)], [.046, .044, .042], facets=BONE, sharp=9)
    foot(dark, (-.055, .035, .085), (-.10, -1), .27)
    bare = w.small((.055, -.06, .18), .23, SKIN, 260)
    bare.limb([(.050, -.005, .38), (.053, -.030, .20), (.055, -.045, .08)], [.036, .034, .028], facets=BONE, sharp=9)
    foot(bare, (.055, -.045, .080), (.08, -1), .25)
    for (s, wr), along, back in zip(fists, ((-.80, -.10, .45), (.85, -.10, .25)), ((-.1, -1, .1), (.1, -1, .1))):
        hand(w.small(wr, .20, SKIN, 420), wr, along, back, (0, 0, 1), .255, curl=(52, 72, 50), spread=3, thumb_out=.45)


def hatchling_a(w):
    """Runs on hands and feet with the coat pulled over its head: the hands are a grown person's."""
    coat, dark = w.clay(CLOTH, 1480), w.clay(DARK, 560)
    coat.limb([(0, .44, .14), (0, .34, .40), (0, .14, .50), (0, -.06, .52), (0, -.15, .50)], [(.20, .05), (.225, .13), (.225, .14), (.225, .12), (.16, .10)], facets=COAT)
    arms = []
    for s, sh, wr, toward in ((1, (.190, -.06, .535), (.240, -.10, .085), (.6, .7, 0)), (-1, (-.190, -.09, .54), (-.212, -.232, .085), (-.7, .6, .2))):
        el, wr = reach(sh, wr, .27, .27, toward)
        arms.append((s, el, wr))
        cuff = el * .80 + wr * .20
        coat.limb([(s * .08, .0, .54), sh, el, cuff], [.085, .100, .078, .074], soft=.05, facets=SLEEVE)
        coat.limb([(s * .06, .0, .54), v3(sh) + v3((0, .01, .002)), v3(sh) * .6 + el * .4], [.090, .106, .088], soft=.04)  # a round shoulder closes the sleeve's bend
        coat.flat(cuff, unit(wr - el), around=cuff, reach=.17)
    coat.limb([(0, .16, .42), (0, .16, .08)], [(.225, .20), (.27, .27)], soft=.05, facets=COAT, roll=10)
    head = Head((0, -.250, .415), bow=12, tilt=-7)
    face = w.small(head.at(0, .04, -.05), .13, SKIN, 220)
    coat.limb([(0, -.06, .53), (0, -.20, .47)], [(.15, .10), (.105, .10)], soft=.05)
    head.hood(coat, dark, face)
    for a, b, c in ((-.09, -.15, -.19), (-.02, -.03, -.05), (.07, .11, .13)):
        coat.gouge([(a, .04), (b, .20), (c, .44)], [0, .026, .050], [.030, .062, .070], view="top", lean=.3 if a > 0 else -.3)
    for view in ("left", "right"):
        coat.gouge([(.12, .36), (.12, .22), (.09, .03)], [0, .035, .05], [.02, .040, .055], view=view)
        coat.gouge([(.22, .44), (.25, .26), (.26, .03)], [0, .04, .05], [.02, .045, .055], view=view)
    coat.limb([(0, .16, .0), (0, .15, .22), (0, .12, .38)], [(.225, .235), (.19, .18), (.10, .08)], cut=True)
    coat.hem((0, .16), .26, .05, ((55, .12, .12), (95, .16, .13), (140, .12, .12), (178, .20, .13), (0, .17, .13), (218, .18, .14), (322, .18, .14), (268, .30, .34)))
    coat.flat((0, .3, .030), (.05, -.03, -1))
    dark.limb([(0, -.14, .42), (0, .10, .38), (0, .26, .28)], [(.12, .08), (.17, .11), (.17, .12)])
    for s in (1, -1):
        kn, an = reach((s * .10, .28, .36), (s * .15, .36, .09), .34, .33, (s * .5, -1, 0))
        dark.limb([(s * .10, .28, .36), kn, an], [.085, .066, .048], soft=.03)
        foot(dark, an, (s * .1, -1), .24, an + v3((0, -.10, 0)))
    for s, el, wr in arms:
        h = w.small((el + wr) / 2 + v3((0, -.06, -.02)), .30, SKIN, 480, .005)
        h.limb([el * .92 + wr * .08, el * .5 + wr * .5, wr], [(.044, .048), (.042, .046), (.032, .034)], facets=(270, 20, 90, 160), sharp=7)
        hand(h, wr, (s * .10, -1, -.20), (0, -.1, 1), (-s, 0, 0), .270, curl=(2, 10, 14), spread=11)
        h.flat((0, 0, .002), DOWN)


# ------------------------------------------------------------------------------------------ B  "Bare and thin"


def long_arm(skin, neck, shoulder, elbow, wrist, s, side=None):
    """An arm of skin and bone that runs down from the neck; its flat sides turn once on the way to the wrist."""
    neck, shoulder, elbow, wrist = v3(neck), v3(shoulder), v3(elbow), v3(wrist)
    skin.limb([neck, (neck + shoulder) / 2 - DOWN * .004, shoulder], [.034, .036, .040], soft=.035)
    skin.blob(shoulder + (elbow - shoulder) * .06, (.044, .044, .050), .03)
    a, b = (lambda t: shoulder * (1 - t) + elbow * t), (lambda t: elbow * (1 - t) + wrist * t)
    skin.limb([a(.06), a(.35), a(.80), elbow, b(.22), b(.60), wrist], [.040, .040, .032, .039, .038, .029, .025], soft=.022, facets=BONE, sharp=9, roll=s * 20, twist=s * 70, side=side)
    skin.blob(elbow + unit(elbow - (shoulder + wrist) / 2) * .014, (.026, .026, .031), .018)


def bare_foot(w, knee, ankle, end, way, size, ball=None):
    """A bare shin and foot that come out of a trouser torn off at the share `end` of the shin."""
    shin = (lambda t: knee * (1 - t) + ankle * t)
    top, toe = shin(end - .18), v3((ankle[0], ankle[1], 0)) + unit((*way, 0)) * size * .8
    skin = w.small((top + toe) / 2, np.abs(top - toe).max() / 2 + .10, SKIN, 300, .005)
    skin.limb([top, shin(max(end, .40)), shin(.75), ankle], [.037, .038, .033, .028], facets=BONE, sharp=9)
    foot(skin, ankle, way, size, ball)


def grappler_b(w):
    """Its arms were pulled so long that the hands all but drag on the deck, and the head hangs."""
    skin, dark, rag = w.clay(SKIN, 2700), w.clay(DARK, 900), w.clay(CLOTH, 360)
    spine = [(0, .205, .92), (0, .17, 1.05), (0, .04, 1.20), (0, -.10, 1.30), (0, -.19, 1.335)]
    skin.limb(spine, [(.086, .066), (.068, .060), (.114, .096), (.126, .088), (.062, .052)], facets=WRUNG, sharp=10, twist=150)
    wring(skin, spine, .10, .62, 230)
    trunk = skin.far.copy()
    for s in (1, -1):
        skin.blob((s * .072, .004, 1.308), (.048, .088, .030), .05, turn=(-36, s * 22, s * 12))  # the shoulder blades
    head = Head((0, -.365, 1.12), bow=60, tilt=5, turn=-5, size=(.88, .97, 1.06))
    head.neck(skin, [(0, -.17, 1.325), (0, -.275, 1.312)], .043)
    head.bare(w.small(head.middle, .22, SKIN, 460))
    head.hair(w.small(head.middle + DOWN * .04, .24, DARK, 420), [((-.03, .02), (-.066, .040, .060), .10, .020), ((-.012, .02), (-.040, .066, .068), .065, .019), ((.006, .02), (-.008, .080, .070), .10, .016),
                                                                   ((.03, .02), (.050, .058, .062), .075, .020), ((.035, .0), (.075, .006, .046), .11, .018), ((-.035, .0), (-.076, .002, .045), .13, .018)])
    for s, sh, wr in ((1, (.150, -.115, 1.265), (.215, -.205, .375)), (-1, (-.150, -.140, 1.250), (-.205, -.355, .425))):
        el, wr = reach(sh, wr, .475, .455, (s * .4, 1, 0))
        long_arm(skin, (s * .035, -.16, 1.335), sh, el, wr, s)
        hand(w.small(wr + DOWN * .12, .24, SKIN, 430), wr, wr - el + v3((s * .02, .02, -.35)), (s * .7, -.6, 0), (0, -1, 0), .290, curl=(12, 20, 18), spread=5)
    for s, an, ball, end, tears in ((1, (.09, -.13, .085), None, .58, ((280, .12, .05), (30, .08, .05), (150, .15, .05))), (-1, (-.10, .37, .17), (-.10, .25, 0), .34, ((250, .10, .05), (60, .15, .05), (170, .09, .05)))):
        kn, an = reach((s * .072, .21, .90), an, .47, .46, (0, -1, 0))
        leg(dark, (s * .072, .21, .90), kn, an, [.068, .048, .054], end, tears)
        bare_foot(w, kn, an, end, (s * .1, -1), .27, ball)
    hips = dark.twin().limb([(0, .215, .87), (0, .180, 1.01)], [(.112, .092), (.090, .078)]).far
    np.minimum(dark.far, hips, out=dark.far)
    rag.bands(np.minimum(trunk, hips), [((0, .180, 1.010), (.22, -.30, 1), .052, .010, .018)])  # a rag wrung round the hips


def diver_b(w):
    """Limp, on the tips of its toes, as if something still held it up by the neck."""
    skin, dark, rag = w.clay(SKIN, 2700), w.clay(DARK, 950), w.clay(CLOTH, 360)
    spine = [(0, .015, 1.05), (0, .0, 1.19), (0, .02, 1.38), (0, .045, 1.55), (0, .06, 1.635)]
    skin.limb(spine, [(.072, .058), (.062, .056), (.104, .084), (.108, .080), (.055, .048)], facets=WRUNG, sharp=10, twist=160)
    wring(skin, spine, .10, .60, 240)
    trunk = skin.far.copy()
    for s in (1, -1):
        skin.blob((s * .062, .118, 1.50), (.036, .026, .070), .03, turn=(0, s * 12, 0))
    head = Head((.010, -.130, 1.775), bow=64, tilt=8, turn=6, size=(.88, .97, 1.06))
    head.neck(skin, [(0, .055, 1.62), (0, .040, 1.76), (.004, -.015, 1.850)], .041)
    head.bare(w.small(head.middle, .22, SKIN, 560))
    head.hair(w.small(head.middle + DOWN * .05, .26, DARK, 420), [((-.050, -.03), (-.077, .014, .038), .20, .017), ((-.050, -.02), (-.074, .036, .026), .14, .015), ((.050, -.03), (.077, .010, .038), .22, .017), ((.050, -.02), (.074, .036, .026), .12, .015)],
              edge=((0, -.030, .096), (0, .50, .86)))  # thin on top, long at the sides
    for s, sh, wr in ((1, (.128, .055, 1.575), (.170, .030, .665)), (-1, (-.128, .062, 1.562), (-.168, .000, .645))):
        el, wr = reach(sh, wr, .48, .46, (s * .3, 1, 0))
        long_arm(skin, (s * .030, .055, 1.635), sh, el, wr, s)
        hand(w.small(wr + DOWN * .12, .24, SKIN, 430), wr, (s * .02, -.03, -1), (s * .8, -.6, 0), (0, -1, 0), .290, curl=(6, 10, 10), spread=3)
    for s, y, end, tears in ((1, .030, .20, ((280, .13, .05), (30, .08, .05), (150, .16, .05))), (-1, .060, .56, ((250, .09, .05), (60, .16, .05), (170, .10, .05)))):
        kn, an = reach((s * .068, .02, 1.02), (s * .046, y, .190), .44, .42, (s * .12, -1, 0))
        leg(dark, (s * .068, .02, 1.02), kn, an, [.058, .044, .049], end, tears)
        bare_foot(w, kn, an, end, (s * .04, -1), .25, (s * .046, y - .065, 0))
    dark.limb([(-.004, -.2, .30), (-.004, -.2, .60), (0, -.2, .90)], [(.013, .4), (.011, .4), (.003, .4)], cut=True, facets=(0, 90, 180, 270))  # air between the legs
    hips = dark.twin().limb([(0, .025, 1.00), (0, .010, 1.13)], [(.104, .080), (.080, .068)]).far
    np.minimum(dark.far, hips, out=dark.far)
    rag.bands(np.minimum(trunk, hips), [((0, .010, 1.120), (.26, .10, 1), .052, .010, .018)])


def hatchling_b(w):
    """Comes on three limbs and holds one arm before its eyes: the lantern blinds it."""
    skin, dark, rag = w.clay(SKIN, 1450), w.clay(DARK, 520), w.clay(CLOTH, 200)
    spine = [(0, .30, .35), (0, .25, .45), (0, .12, .525), (0, -.02, .535), (0, -.10, .505)]
    skin.limb(spine, [(.084, .066), (.074, .068), (.112, .092), (.122, .088), (.070, .056)], facets=WRUNG, sharp=10, twist=150)
    wring(skin, spine, .10, .58, 230)
    trunk = skin.far.copy()
    for s in (1, -1):
        skin.blob((s * .070, .040, .594), (.046, .086, .026), .05, turn=(-8, s * 24, s * 12))
    head = Head((.010, -.245, .405), bow=34, tilt=-8, turn=8, size=(.86, .96, 1.04))
    head.neck(skin, [(0, -.09, .505), (0, -.165, .475)], .043)
    head.bare(w.small(head.middle, .21, SKIN, 360), ears=False)
    head.hair(w.small(head.middle + DOWN * .03, .22, DARK, 260), [((-.03, .02), (-.066, .040, .060), .07, .020), ((.03, .02), (.050, .058, .062), .06, .020), ((.035, .0), (.075, .006, .046), .10, .018), ((-.035, .0), (-.076, .002, .045), .10, .018)])
    el, wr = reach((.138, -.055, .500), (.235, -.235, .080), .29, .28, (.6, .7, .2))
    long_arm(skin, (.035, -.08, .520), (.138, -.055, .500), el, wr, 1)
    h = w.small(wr + v3((0, -.08, .04)), .22, SKIN, 330, .005)
    hand(h, wr, (.10, -1, -.20), (0, -.1, 1), (-1, 0, 0), .270, curl=(2, 10, 14), spread=10)
    h.flat((0, 0, .002), DOWN)
    el, wr = v3((-.275, -.265, .425)), v3((-.030, -.395, .452))
    long_arm(skin, (-.035, -.08, .520), (-.138, -.070, .505), el, wr, -1, side=(0, 0, 1))
    hand(w.small(wr + v3((.08, .0, .01)), .20, SKIN, 330, .005), wr, (1, .06, .16), (0, -.8, .6), (0, 0, 1), .265, curl=(16, 22, 18), spread=7, thumb_out=.5)
    for s in (1, -1):
        kn, an = reach((s * .080, .31, .34), (s * .125, .34, .09), .37, .37, (s * .35, -1, .1))
        dark.limb([(s * .080, .30, .345), kn, an], [.066, .052, .040], soft=.04, facets=SLEEVE, sharp=6)
        foot(dark, an, (s * .12, -1), .24, an + v3((0, -.12, 0)))
    hips = dark.twin().limb([(0, .32, .30), (0, .275, .425)], [(.112, .092), (.088, .078)]).far
    np.minimum(dark.far, hips, out=dark.far)
    rag.bands(np.minimum(trunk, hips), [((0, .272, .420), (.2, -.75, .8), .046, .009, .015)])


# ------------------------------------------------------------------------------------------ C  "Wrapped for burial"


def part(clay, body, low=-9.0, high=9.0):
    """Of the distances `body` what lies between two heights: the same sheet in another stuff."""
    z = np.float32(clay.low[2] + clay.step * np.arange(clay.far.shape[2]))[None, None, :]
    np.minimum(clay.far, np.maximum(body, np.maximum(np.float32(low) - z, z - np.float32(high))), out=clay.far)


def grappler_c(w):
    """A hauler: it leans into the band it was tied with, over the shoulder and down behind it."""
    pale, gray, dark = w.clay(SKIN, 1450), w.clay(CLOTH, 1650), w.clay(DARK, 900)
    spine = [(0, .19, .84), (0, .14, 1.00), (0, -.02, 1.17), (0, -.15, 1.28), (0, -.215, 1.31)]
    body = pale.twin().limb(spine, [(.140, .110), (.120, .102), (.168, .124), (.156, .102), (.080, .064)], facets=LINEN, sharp=11)
    trunk = body.far.copy()
    head = Head((0, -.355, 1.205), bow=34, turn=10, tilt=8)
    body.limb([(0, -.18, 1.312), (0, -.215, 1.306)], [.066, .054], soft=.04)
    cross = [((0, -.03, 1.18), (.62, -.70, .66), .062, .008, .015), ((0, -.03, 1.18), (-.62, -.70, .66), .062, .008, .015)]
    hips = [((0, .145, .985), (.10, -.35, 1), .062, .012, .020)]
    arms = []
    for s, sh, wr, toward, long in ((1, (.170, -.130, 1.255), (.285, -.255, .665), (.5, 1, 0), (.325, .310)), (-1, (-.165, -.155, 1.250), (-.165, -.335, .945), (-.8, .5, -.3), (.31, .27))):
        el, wr = reach(sh, wr, *long, toward)
        arms.append((s, v3(sh), el, wr))
        body.limb([(s * .06, -.13, 1.32), v3(sh) * .8 + v3((s * .06, -.13, 1.32)) * .2], [.056, .044], soft=.04)
        path = [v3(sh), v3(sh) * .20 + el * .80]
        gray.wound(gray.twin().limb([v3((s * .10, -.14, 1.30)), *path], [.046, .056, .046]).far, path, .060, .006, hand=s)  # the arms are wound for themselves
    body.far[:] = swathe(body, body.far, cross + hips, .008, .04)
    for line, deep in (([(.02, .01), (.07, -.05), (.12, -.12)], .016), ([(-.02, .01), (-.07, -.05), (-.12, -.12)], .016), ([(.03, .06), (.09, .07), (.15, .06)], .014), ([(-.03, .06), (-.09, .07), (-.15, .06)], .014),
                       ([(.02, .09), (.06, .14), (.10, .20)], .016), ([(-.02, .09), (-.05, .14), (-.10, .20)], .016)):
        body.gouge(line, [0, deep, 0], [.008, .016, .008], view="top", lean=.4 if line[0][0] > 0 else -.4)  # drawn tight, it creases
    part(pale, body.far, .985)
    gray.bands(trunk, cross)
    skirt = gray.twin().limb([(0, .13, 1.02), (0, .12, .80), (0, .09, .44)], [(.140, .120), (.178, .160), (.205, .225)], facets=LINEN, sharp=11, roll=10)
    skirt.limb([(.08, .06, .82), (.11, -.12, .52)], [.10, .10], soft=.06)
    for line in ([(-.09, .97), (-.07, .74), (-.06, .42)], [(.00, .97), (.02, .74), (.03, .42)], [(.08, .97), (.15, .74), (.19, .42)]):
        skirt.gouge(line, [0, .035, .05], [.02, .040, .05], lean=.3)
        skirt.gouge(line, [0, .035, .05], [.02, .040, .05], view="back", lean=-.3)
    skirt.limb([(0, .09, .38), (0, .11, .68), (0, .12, .88)], [(.176, .19), (.150, .130), (.09, .08)], cut=True)
    skirt.hem((0, .08), .22, .47, ((262, .26, .12), (305, .14, .10), (350, .32, .13), (40, .16, .11), (90, .30, .13), (135, .16, .11), (180, .28, .13), (222, .14, .10)))
    skirt.flat((0, .08, .50), (-.20, -.10, -1))
    part(gray, skirt.far, -9.0, .975)
    pale.bands(np.minimum(trunk, skirt.far), hips)
    for s, an, ball in ((1, (.105, -.17, .085), None), (-1, (-.115, .35, .16), (-.115, .225, 0))):
        kn, an = reach((s * .075, .16, .86), an, .44, .43, (0, -1, 0))
        core = dark.twin().limb([(s * .075, .16, .86), kn, an], [.064, .055, .040], facets=BONE, sharp=9)
        ties = [(kn * (1 - t) + an * t, an - kn + v3((s * .10, 0, 0)), .034, .006, .012) for t in (.16, .52, .86)]
        dark.add(core)
        np.minimum(dark.far, swathe(dark, core.far, ties, .016, .05), out=dark.far)
        gray.bands(core.far, ties)
        foot(dark, an, (s * .1, -1), .27, ball)
    linen_head(w, head, [(0, -.200, 1.308), (0, -.265, 1.295)], .040)
    for s, sh, el, wr in arms:
        h = w.small((el + wr) / 2 + (DOWN * .12 if s > 0 else 0), .34, SKIN, 500, .0055)
        h.limb([sh * .28 + el * .72, el, el * .5 + wr * .5, wr], [.035, .040, .036, .029], facets=BONE, sharp=9, roll=s * 20)
        h.blob(el, (.045, .045, .045), .02)
        if s > 0:
            hand(h, wr, wr - el + v3((0, -.02, -.12)), (s, -.45, 0), (0, -1, 0), .280, curl=(18, 30, 24))
        else:
            hand(h, wr, (.72, -.05, .50), (.1, -1, .1), (-.4, 0, .9), .265, curl=(55, 75, 50), spread=2, thumb_out=.4)
    w.solid(ribbon([(-.098, -.345, .860), (-.104, -.362, .98), (-.112, -.318, 1.17), (-.114, -.215, 1.335), (-.112, -.085, 1.405), (-.108, .070, 1.305), (-.10, .215, 1.125), (-.095, .330, .90), (-.095, .385, .55), (-.12, .43, .24), (-.16, .46, .06)],
                   [.046, .050, .058, .068, .074, .076, .078, .078, .074, .070, .058], [(-.2, -1, 0), (-.2, -1, 0), (-.3, -.9, .3), (-.2, -.6, .8), (0, 0, 1), (0, .6, .8), (0, .8, .6), (0, 1, .3), (.2, 1, .2), (0, 1, .4), (.2, 1, .8)]), CLOTH, 30)
    s, sh, el, wr = arms[0]
    e = sh * .28 + el * .72
    w.solid(ribbon([e + v3((.035, .01, .00)), e + v3((.072, .03, -.04)), e + v3((.070, .07, -.18)), e + v3((.092, .11, -.33))], [.038, .044, .046, .038], [(1, .4, 0), (1, .5, .3), (.8, .2, .2), (1, .3, .1)]), CLOTH, 30)


def diver_c(w):
    """Still tied in its sheet, as it was let down. Only the hands have come out, and they lie folded."""
    pale, gray, dark = w.clay(SKIN, 1550), w.clay(CLOTH, 1650), w.clay(DARK, 700)
    body = pale.twin().limb([(0, .01, .03), (0, .01, .15), (0, .0, .32), (0, .0, .53), (0, .005, .82), (0, .005, 1.15), (0, .02, 1.38), (0, .045, 1.58), (0, .045, 1.68)],
                            [(.080, .090), (.056, .056), (.082, .076), (.078, .070), (.122, .096), (.126, .098), (.156, .106), (.100, .076), (.054, .050)], facets=LINEN, sharp=10)
    for s in (1, -1):
        body.limb([(s * .06, .045, 1.585), (s * .140, .045, 1.535), (s * .182, .020, 1.27), (s * .152, -.045, 1.175)], [.050, .056, .048, .040], soft=.05, facets=SLEEVE, sharp=9)
    cross = [((0, .02, 1.375), (.62, 0, 1), .062, .008, .016), ((0, .02, 1.375), (-.62, 0, 1), .062, .008, .016)]
    waist, knees, ankles = ((0, 0, 1.165), (.10, -.10, 1), .058, .008, .016), ((0, 0, .530), (-.14, .05, 1), .056, .009, .016), ((0, .01, .150), (.12, .06, 1), .050, .008, .014)
    core = body.far.copy()
    body.far[:] = swathe(body, core, cross + [waist, knees, ankles], .010, .05)
    for line, deep, lean in (([(-.075, 1.12), (-.070, .82), (-.045, .57)], .030, -.3), ([(.010, 1.12), (.020, .82), (.010, .57)], .034, .3), ([(.085, 1.12), (.085, .82), (.055, .57)], .028, .3),
                             ([(-.045, .49), (-.045, .33), (-.025, .19)], .026, -.3), ([(.030, .49), (.036, .33), (.020, .19)], .026, .3)):
        for view in ("front", "back"):
            body.gouge(line, [0, deep, 0], [.016, .034, .016], view=view, lean=lean)
    part(dark, body.far, .012, .525)
    part(gray, body.far, .535, 1.160)
    part(pale, body.far, 1.170)
    gray.bands(core, cross + [waist])
    pale.bands(core, [knees, ankles])
    linen_head(w, Head((0, -.045, 1.830), bow=30, tilt=11, turn=6), [(0, .045, 1.61), (0, .035, 1.70)], .058)
    for s, el, wr, along, thumb, curl in ((-1, (-.140, -.060, 1.165), (-.050, -.150, 1.015), (.28, -.05, -1), (1, 0, 0), (6, 10, 10)), (1, (.145, -.060, 1.170), (.055, -.172, 1.040), (-.78, -.04, -.62), (0, 0, 1), (10, 18, 14))):
        h = w.small(v3(wr) + DOWN * .07, .22, SKIN, 440)
        h.limb([el, wr], [.040, .030], facets=BONE, sharp=9)
        hand(h, wr, along, (0, -1, .1 if s > 0 else 0), thumb, .265, curl=curl, spread=2.5, thumb_out=.5)
    for s in (1, -1):
        foot(dark, (s * .042, -.005, .085), (s * .10, -1), .24)
    for path, wide, out, key in (([(.140, .03, 1.33), (.188, .02, 1.27), (.196, .03, 1.02), (.172, .02, .70), (.178, .03, .38)], [.050, .058, .062, .058, .044], [(1, -.6, 0), (1, -.5, 0), (.9, -.8, 0), (1, -.4, 0), (.8, -.9, 0)], CLOTH),
                                 ([(-.140, .06, 1.30), (-.186, .06, 1.22), (-.182, .08, .98), (-.160, .07, .74)], [.050, .056, .058, .044], [(-1, -.2, 0), (-1, -.3, 0), (-.9, -.5, 0), (-1, .1, 0)], CLOTH),
                                 ([(.070, -.03, .535), (.104, -.04, .48), (.104, -.035, .30), (.122, -.05, .07)], [.046, .052, .050, .040], [(1, -.8, 0), (1, -.7, 0), (.7, -1, 0), (1, -.6, .2)], SKIN)):
        w.solid(ribbon(path, wide, out), key, 30)


def hatchling_c(w):
    """Its legs are still tied together: it throws itself forward on long arms and pulls them after."""
    pale, gray, dark = w.clay(SKIN, 760), w.clay(CLOTH, 720), w.clay(DARK, 230)
    path = [(0, -.12, .490), (0, .00, .525), (0, .14, .500), (0, .27, .390), (0, .36, .235), (0, .425, .090)]
    body = pale.twin().limb(path, [(.106, .072), (.160, .102), (.138, .110), (.118, .098), (.090, .078), (.052, .050)], facets=LINEN, sharp=10)
    head = Head((0, -.245, .425), bow=30, tilt=-8, turn=-5)
    body.limb([(0, -.11, .495), (0, -.17, .480)], [.066, .056], soft=.04)
    trunk = body.far.copy()
    cross = [((0, -.005, .52), (.85, 1, .10), .056, .008, .015), ((0, -.005, .52), (-.85, 1, .10), .056, .008, .015)]
    lower = [((0, .215, .445), (.10, .72, -.69), .050, .008, .014), ((0, .345, .245), (-.12, .72, -.69), .046, .008, .014), ((0, .413, .115), (.12, .60, -.80), .040, .007, .012)]
    arms = []
    for s, sh, wr, toward in ((1, (.160, -.045, .495), (.240, -.110, .080), (.6, .7, .2)), (-1, (-.160, -.075, .500), (-.205, -.232, .080), (-.7, .6, .3))):
        el, wr = reach(sh, wr, .28, .28, toward)
        arms.append((s, v3(sh), el, wr))
        body.limb([(s * .06, -.05, .505), v3(sh) * .8 + v3((s * .06, -.05, .505)) * .2], [.052, .040], soft=.04)
        path = [v3(sh), v3(sh) * .24 + el * .76]
        gray.wound(gray.twin().limb([v3((s * .10, -.055, .50)), *path], [.042, .053, .044]).far, path, .052, .006, hand=s)
    body.far[:] = swathe(body, body.far, cross + lower, .008, .04)
    for line, deep in (([(.03, .00), (.08, .01), (.13, .00)], .013), ([(-.03, .00), (-.08, .01), (-.13, .00)], .013), ([(.02, .05), (.045, .12), (.08, .20)], .015), ([(-.02, .05), (-.04, .12), (-.08, .20)], .015)):
        body.gouge(line, [0, deep, 0], [.008, .015, .008], view="top", lean=.4 if line[0][0] > 0 else -.4)
    y, z = (np.float32(body.low[i] + body.step * np.arange(body.far.shape[i])) for i in (1, 2))
    along = y[None, :, None] * .72 - z[None, None, :] * .69  # the way the legs run
    for clay, low, high in ((pale, -9, -.157), (gray, -.147, .075), (dark, .085, 9)):
        np.minimum(clay.far, np.maximum(body.far, np.maximum(low - along, along - high)), out=clay.far)
    gray.bands(trunk, cross)
    pale.bands(trunk, lower)
    linen_head(w, head, [(0, -.11, .497), (0, -.165, .482)], .044, .70)
    for s in (1, -1):
        foot(dark, (s * .040, .425, .090), (s * .10, -1), .22, (s * .040, .345, 0))
    for s, sh, el, wr in arms:
        h = w.small((el + wr) / 2 + v3((0, -.06, .03)), .31, SKIN, 355, .0055)
        h.limb([sh * .30 + el * .70, el, el * .5 + wr * .5, wr], [.034, .039, .036, .030], facets=BONE, sharp=9, roll=s * 20)
        h.blob(el, (.044, .044, .044), .02)
        hand(h, wr, (s * .10, -1, -.20), (0, -.1, 1), (-s, 0, 0), .270, curl=(2, 10, 14), spread=11)
        h.flat((0, 0, .002), DOWN)
    s, sh, el, wr = arms[0]
    e = sh * .30 + el * .70
    w.solid(ribbon([e + v3((.030, .02, .00)), e + v3((.062, .05, -.03)), e + v3((.058, .10, -.13)), e + v3((.072, .17, -.24))], [.034, .040, .042, .034], [(1, .4, 0), (1, .5, .3), (.8, .2, .2), (1, .3, .1)]), CLOTH, 30)
    w.solid(ribbon([(.030, -.165, .425), (.052, -.205, .36), (.045, -.225, .20), (.062, -.245, .07), (.080, -.200, .020), (.115, -.09, .016)], [.036, .042, .044, .044, .044, .036], [(.3, -1, 0), (.3, -1, 0), (.1, -1, .1), (.2, -1, .5), (0, -.3, 1), (0, 0, 1)]), CLOTH, 30)
    w.solid(ribbon([(-.075, .20, .44), (-.128, .21, .41), (-.150, .25, .26), (-.175, .32, .10), (-.215, .44, .030)], [.044, .050, .050, .048, .036], [(-1, 0, .4), (-1, 0, .2), (-1, .1, .2), (-.8, 0, .7), (-.2, 0, 1)]), SKIN, 30)


# ------------------------------------------------------------------------------------------ the pictures

FEET = (0.0, 13.2)  # where the warden stands
FAMILY = {"grappler": (-0.52, 2.95, 30), "hatchling": (0.60, 2.42, -12), "diver": (0.26, 3.85, -8)}  # to the warden's right, ahead, turned by


def person():
    """A living person of 1.74 m, in plain boxes."""
    boxes = [((-.085, -.10, 1.51), (.085, .10, 1.74)), ((-.05, -.05, 1.44), (.05, .05, 1.53)), ((-.21, -.11, .85), (.21, .11, 1.45))]
    boxes += [((a, -.05, .74), (b, .05, 1.43)) for a, b in ((-.30, -.225), (.225, .30))] + [((a, -.08, 0), (b, .08, .84)) for a, b in ((-.18, -.02), (.02, .18))]
    items = []
    for low, high in boxes:
        items.append(kit._box("person", low, high))
        items[-1].display_type, items[-1].hide_select = "SOLID", False
        bpy.context.scene.collection.objects.link(items[-1])
    return items


def bring(kind, letter, x, y, turn):
    for item in person() if kind == "person" else kit._import(kit.OUT / ("%s_%s.glb" % (kind, letter))):
        item.matrix_world = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ item.matrix_world


def family(letter, size=(620, 744), at=(0.05, 16.2, 0.72), centre=(0.512, 0.500), tall=0.69):
    """The three on the bridge by the carried lantern: (as the game lights them, as a print). `tall`: the share of the screen's height that is shown."""
    import look_span
    stage = kit.Stage()
    look_span.Bridge(stage, {}, [])
    for kind, (x, y, turn) in FAMILY.items():
        bring(kind, letter, FEET[0] + x, FEET[1] + y, turn)
    bpy.context.view_layer.update()
    stage.look((*FEET, kit.EYE_UP), at)
    wide = tall * size[0] / size[1] * 9 / 16
    stage.window = (centre[0] - wide / 2, centre[1] - tall / 2, centre[0] + wide / 2, centre[1] + tall / 2)
    lit, passes = kit._seen(stage, int(round(size[0] / wide)), int(round(size[1] / tall)), lambda p: kit.game_light(p, stage.eye, (*FEET, 0.0)))
    return [kit._smaller(i[:size[1] * 2, :size[0] * 2], 2) for i in (lit, kit._woodcut(passes, stage.eye, lit))]


def line_up(letter, places, size, high, outline, lift=0.0, middle=1.0):
    """Side by side to one scale, `high` metres in the picture's height with the height `middle` in its middle; the eye
    stands `lift` above that, 8 m away. `places`: {kind: (x, turn)}."""
    stage = kit.Stage()
    for kind, (x, turn) in places.items():
        bring(kind, letter, x, 0.0, turn)
    bpy.context.view_layer.update()
    stage.look((0, -8, middle + lift), (0, 0, middle), flat_height=high)
    if outline:
        return kit._smaller(np.where(stage.buffers(*size, ("wire",))["hit"][..., None], np.zeros(3), kit.linear(0.62)), 2)
    return kit._smaller(kit._seen(stage, *size, lambda p: kit._clay(p, stage.eye, p["colour"]))[0], 2)


def views(letter):
    kit.column("dead_" + letter, family(letter) + [
        line_up(letter, {"person": (-1.75, 0), "grappler": (-.72, -68), "diver": (.38, -35), "hatchling": (1.42, -68)}, (620, 300), 2.14, True),
        line_up(letter, {"grappler": (-.73, -38), "diver": (.07, -28), "hatchling": (.86, -40)}, (620, 500), 2.14, False, 1.6, .92)])


IDEAS = {f.__name__: f for f in (grappler_a, diver_a, hatchling_a, grappler_b, diver_b, hatchling_b, grappler_c, diver_c, hatchling_c)}


def build(name):
    figure = Figure(name, 0.007 if name.startswith("hatchling") else 0.008)
    IDEAS[name](figure)
    return figure.done()


if __name__ == "__main__":
    good = []
    for word in sys.argv[sys.argv.index("--") + 1:]:
        if word == "board":
            kit.board(["dead_a", "dead_b", "dead_c"], "look_dead.png")
        elif word.startswith("views:"):
            views(word[6:])
        else:
            good.append(build(word))
    sys.exit(0 if all(good) else 1)
