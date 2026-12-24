"""scanwall.py: walls cut from a real one that was measured stone by stone.

The scan is Poly Haven's "Broken Wall" (CC0): 3 x 3 m of an old castle's wall, laid without much mortar, its depth known at every spot (0.122 m from the
deepest joint to the furthest stone, found from its own normal map). Here it is laid 1.8 times as big, so that its courses are a good hand high more and fit
a pier. A pier needs more wall than there is, so pieces of it are set side by side, and the cut between two runs along the joints of both: no stone is cut,
and no row of stones comes twice at the same height. Around a corner the wall goes on, and the stones there reach round it.

The blocks that the bridge asks for (the nest's stone, the two that carry the beams, the ledge) are not in that wall: they are dressed blocks with the skin of
"Rock Face 03" (CC0), set into it, with a rim that is broken more here, less there.

Places on a wall: u along it from left to right as one looks at it, t up, h out of it.
"""
import functools
import pathlib
import sys

import bpy
import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools")]
import kit
import photo

#        metres to a side in truth, depth of the whole gray scale in metres, the gray of a common face
TRUE = {"broken_wall": (3.0, 0.122, 0.830), "rock_face_03": (2.7, 0.129, 0.570)}
WALL, ROCK = 5.4, 2.7                                           # metres to a side as they lie here; tools/photo.py lays the photographs just as big
JOINT = 0.045                                                    # so deep is a joint that was cut here


def smooth(low, high, x):
    t = np.clip((np.asarray(x, dtype=float) - low) / (high - low), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


@functools.lru_cache(maxsize=None)
def depth(name, size, soft=2):
    """The scan's depth in metres, laid `size` metres big: [row from below, column]; 0 is a common face."""
    true, deep, face = TRUE[name]
    h = photo.read(photo.HERE / name / "height.jpg")[::-1, :, 0].astype(np.float32)
    for _k in range(soft):
        for axis in (0, 1):
            h = 0.25 * np.roll(h, 1, axis) + 0.5 * h + 0.25 * np.roll(h, -1, axis)
    return (h - face) * deep * size / true


def at(name, size, u, t):
    """The scan at places in metres; it repeats."""
    h = depth(name, size)
    n, m = h.shape
    x, y = (u / size) % 1.0 * m - 0.5, (t / size) % 1.0 * n - 0.5
    i, j = np.floor(y).astype(int), np.floor(x).astype(int)
    fy, fx = y - i, x - j
    return (h[i % n, j % m] * (1 - fx) + h[i % n, (j + 1) % m] * fx) * (1 - fy) + (h[(i + 1) % n, j % m] * (1 - fx) + h[(i + 1) % n, (j + 1) % m] * fx) * fy


@functools.lru_cache(maxsize=None)
def _map(name):
    """tools/find_stones.py's map of a scan: a number for each stone, row 0 below."""
    picture = bpy.data.images.load(str(pathlib.Path(__file__).resolve().parent / (name + "_stones.png")))
    picture.colorspace_settings.name = "Non-Color"
    wide, high = picture.size
    out = np.empty(wide * high * 4, dtype=np.float32)
    picture.pixels.foreach_get(out)
    bpy.data.images.remove(picture)
    return np.round(out.reshape(high, wide, 4)[..., 0] * 255.0).astype(int) + 1


def stone_at(name, size, u, t):
    stones = _map(name)
    n, m = stones.shape
    return stones[np.floor((t / size) % 1.0 * n).astype(int) % n, np.floor((u / size) % 1.0 * m).astype(int) % m]


def noise(x, y, size, seed=0):
    """Clouds from 0 to 1, `size` metres wide."""
    def rough(i, j):
        a = np.sin(i * 127.1 + j * 311.7 + seed * 74.7) * 43758.5453
        return a - np.floor(a)
    out = 0.0
    for k, share in enumerate((0.62, 0.38)):
        p, q = x / size * 2 ** k, y / size * 2 ** k
        i, j = np.floor(p), np.floor(q)
        a, b = p - i, q - j
        a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
        out = out + share * ((rough(i, j) * (1 - a) + rough(i + 1, j) * a) * (1 - b) + (rough(i, j + 1) * (1 - a) + rough(i + 1, j + 1) * a) * b)
    return out


def _seam(one, two):
    """Where to cut from top to bottom so that one stays in the joints of both: a column for each row."""
    cost = (one.max() - one) * 0.0 + np.maximum(one, two) - min(one.min(), two.min()) + 0.35 * np.abs(one - two) + 0.002
    total, back = cost.copy(), np.zeros(cost.shape, dtype=int)
    n, m = cost.shape
    for r in range(1, n):
        best = np.full(m, np.inf)
        for d in range(-4, 5):                                   # a joint may run nearly level for a while
            other = np.full(m, np.inf)
            a, b = max(0, -d), min(m, m - d)
            other[a:b] = total[r - 1, a + d:b + d] + 0.0008 * abs(d)
            take = other < best
            best[take], back[r, take] = other[take], d
        total[r] += best
    path = [int(np.argmin(total[-1]))]
    for r in range(n - 1, 0, -1):
        path.append(path[-1] + back[r, path[-1]])
    return np.array(path[::-1])


class Face:
    """The strip of wall that runs round a pier, as a field: h[row, column] in metres out of the wall, for places u[column], t[row]."""

    def __init__(self, u, t, pieces, sag=None, overlap=0.9):
        """`pieces`: (where it begins, how far the scan is shifted along, up)."""
        self.u, self.t = np.asarray(u, dtype=float), np.asarray(t, dtype=float)
        self.uu, self.tt = np.meshgrid(self.u, self.t)
        self.low = self.tt - (sag(self.uu, self.tt) if sag else 0.0)
        self.pieces = pieces
        self.piece = np.zeros(self.uu.shape, dtype=int)
        self.block = np.zeros(self.uu.shape, dtype=bool)         # what is dressed and not of the real wall
        self.stone = np.zeros(self.uu.shape, dtype=int)          # which stone: numbers of the scan's map, under 0 for dressed blocks
        self.h, self.dress = None, 0
        for k, (start, along, up) in enumerate(pieces):
            new, number = at("broken_wall", WALL, self.uu + along, self.low + up), stone_at("broken_wall", WALL, self.uu + along, self.low + up)
            if self.h is None:
                self.h, self.stone = new, number
                continue
            a, b = np.searchsorted(self.u, (start, start + overlap))
            cut = a + _seam(self.h[:, a:b], new[:, a:b])
            here = np.arange(len(self.u))[None, :] >= cut[:, None]
            both = np.minimum(self.h, new)
            self.h, self.piece, self.stone = np.where(here, new, self.h), np.where(here, k, self.piece), np.where(here, number, self.stone)
            far = np.abs(self.uu - self.u[np.clip(cut, 0, len(self.u) - 1)][:, None])
            self.h = np.where(far < 0.03, np.minimum(self.h, both + 0.4 * far) - 0.014 * (1.0 - smooth(0.0, 0.03, far)), self.h)

    def inside(self, corners):
        """Metres from the edge of a many-cornered, outward bulging outline; more than 0 inside. `corners` in either order."""
        c = np.asarray(corners, dtype=float)
        middle, d = c.mean(0), np.full(self.uu.shape, np.inf)
        for p, q in zip(c, np.roll(c, -1, axis=0)):
            way = (q - p) / max(1e-9, np.linalg.norm(q - p))
            out = np.array([way[1], -way[0]])
            out = out if out @ (p - middle) > 0 else -out
            d = np.minimum(d, -((self.uu - p[0]) * out[0] + (self.tt - p[1]) * out[1]))
        return d

    def dressed(self, d, out, seed, rim=(0.012, 0.075), deep=0.045, skin=1.0, lean=(0.0, 0.0)):
        """The skin of a dressed block: `d` from inside(); it stands `out` metres from the wall; its rim is broken `rim` metres wide."""
        wide = rim[0] + (rim[1] - rim[0]) * noise(self.uu, self.tt, 0.21, seed) ** 2.2 * 1.5
        edge = 1.0 - np.sqrt(np.maximum(0.0, 1.0 - (1.0 - np.clip(d / wide, 0.0, 1.0)) ** 2))
        here = d > 0
        u0, t0 = self.uu[here].mean(), self.tt[here].mean()
        rock = at("rock_face_03", ROCK, self.uu + 0.77 * seed, self.tt + 0.53 * seed)
        rock = rock - rock[here].mean()
        return out + skin * rock + (self.uu - u0) * lean[0] + (self.tt - t0) * lean[1] - deep * edge

    def lay(self, corners, out, seed, groove=0.012, **how):
        """A dressed block in the wall, a dark joint round it."""
        d = self.inside(corners)
        self.h = np.where(d > 0, self.dressed(d, out, seed, **how), np.where(d > -groove, np.minimum(self.h, -JOINT), self.h))
        self.block |= d > 0
        self.dress -= 1
        self.stone = np.where(d > -0.5 * groove, self.dress, self.stone)
        return self.dress

    def ready(self):
        """After the last change of the field: a softer one for the faces of the stones, and the deepest places nearby for the joints."""
        h = self.h
        for _k in range(2):
            wide = np.pad(h, 1, mode="edge")
            h = (wide[:-2, 1:-1] + wide[2:, 1:-1] + wide[1:-1, :-2] + wide[1:-1, 2:] + 2.0 * h) / 6.0
        self.soft, low = h, self.h
        for _k in range(3):
            wide = np.pad(low, 1, mode="edge")
            low = np.minimum.reduce([wide[:-2, 1:-1], wide[2:, 1:-1], wide[1:-1, :-2], wide[1:-1, 2:], low])
        self.deep = low

    def at(self, places, soft=False, low=False):
        """The height at places (u, t)."""
        field = self.deep if low else self.soft if soft else self.h
        i, j = np.interp(places[:, 1], self.t, np.arange(len(self.t))), np.interp(places[:, 0], self.u, np.arange(len(self.u)))
        return field[np.round(i).astype(int), np.round(j).astype(int)]

    def keep_back(self, where, most=0.0, soft=0.04):
        """Nothing stands out further than `most` where `where` is 1."""
        over = np.maximum(0.0, self.h - (most - soft))
        self.h = self.h - np.asarray(where, dtype=float) * (over - soft * (1.0 - np.exp(-over / soft)))

    def level(self, rise):
        self.h = self.h + rise

    def uv(self, u, t, piece):
        """Metres on the photograph for places of the piece `piece`, so that it lies on its own stones."""
        i = np.clip(np.searchsorted(self.t, t), 0, len(self.t) - 1)
        j = np.clip(np.searchsorted(self.u, u), 0, len(self.u) - 1)
        shift = self.low[i, j] - self.tt[i, j]
        move = np.array([p[1:] for p in self.pieces])[piece]
        return np.stack([u + move[..., 0], t + shift + move[..., 1]], -1)


class Box:
    """The way round three sides of a pier: from the back along the left side, the front, and the right side to the back. Its corners are a little round."""

    def __init__(self, wide, front, back, turn=0.055):
        self.wide, self.front, self.back, self.turn = wide, front, back, turn
        self.side = abs(back - front)
        self.long = 2 * self.side + wide

    def out(self, u):
        """(places on the wall, the way out of it) for u, as arrays of (n, 2). The front looks to -y if it lies at a smaller y than the back."""
        first = np.radians(90.0) * smooth(self.side - self.turn, self.side + self.turn, u)
        second = np.radians(90.0) * smooth(self.side + self.wide - self.turn, self.side + self.wide + self.turn, u)
        a = first + second                                       # 0 looks to the left, 90 to the front, 180 to the right
        way = np.stack([-np.cos(a), -np.sin(a)], 1)
        x = np.clip(u - self.side, 0.0, self.wide) - self.wide / 2.0
        y = np.where(u < self.side, self.side - u, np.where(u > self.side + self.wide, u - self.side - self.wide, 0.0))
        near = np.exp(-((u - self.side) / self.turn) ** 2) + np.exp(-((u - self.side - self.wide) / self.turn) ** 2)
        spot = np.stack([x, y], 1) - way * (0.30 * self.turn * near)[:, None]
        return spot, way

    def world(self, spot, way):
        """From (across, back from the front) to the pier's own x and y."""
        if self.back > self.front:
            return np.stack([spot[:, 0], self.front + spot[:, 1]], 1), way
        return np.stack([-spot[:, 0], self.front - spot[:, 1]], 1), -way

    def along(self, x, y):
        """u again, from places near the wall."""
        if self.back > self.front:
            a, b = x, y - self.front
        else:
            a, b = -x, self.front - y
        left, front, right = np.abs(a + self.wide / 2.0), np.abs(b), np.abs(a - self.wide / 2.0)
        u = np.where(b > 0.0, np.where(left < right, self.side - b, self.side + self.wide + b), 0.0)
        return np.where((front <= np.minimum(left, right)) | (b <= 0.0), self.side + a + self.wide / 2.0, u)


def _parts(label):
    """Connected pieces of a field of numbers: another number for each."""
    n, m = label.shape
    start = np.ones((n, m), dtype=bool)
    start[:, 1:] = label[:, 1:] != label[:, :-1]
    run = np.cumsum(start.ravel()).reshape(n, m) - 1             # every run in a row is a piece at first
    root = np.arange(run.max() + 1)

    def find(k):
        while root[k] != k:
            root[k] = root[root[k]]
            k = root[k]
        return k
    same = label[1:] == label[:-1]
    for one, two in np.unique(np.stack([run[1:][same], run[:-1][same]], 1), axis=0).tolist():
        one, two = find(one), find(two)
        if one != two:
            root[max(one, two)] = min(one, two)
    root = np.array([find(k) for k in range(len(root))])
    return np.unique(root[run], return_inverse=True)[1].reshape(n, m)


def _absorb(label, least, keep):
    """Pieces under `least` cells go to the neighbour they touch longest; the ones of `keep` stay as they are."""
    while True:
        area = np.bincount(label.ravel())
        small = {k for k in np.flatnonzero((area > 0) & (area < least)).tolist() if k not in keep}
        if not small:
            return label
        pairs = np.concatenate([np.stack([label[1:].ravel(), label[:-1].ravel()], 1), np.stack([label[:, 1:].ravel(), label[:, :-1].ravel()], 1)])
        pairs = pairs[pairs[:, 0] != pairs[:, 1]]
        pairs, count = np.unique(np.sort(pairs, axis=1), axis=0, return_counts=True)
        best = {}
        for (a, b), n in zip(pairs.tolist(), count.tolist()):
            for one, two in ((a, b), (b, a)):
                if one in small and two not in keep and n > best.get(one, (0, 0))[0]:
                    best[one] = (n, two)
        new, done = np.arange(area.size), set()
        for one in sorted(best, key=lambda k: area[k]):
            two = best[one][1]
            if one not in done and two not in done:
                new[one] = two
                done |= {one, two}
        if not done:
            return label
        label = new[label]


def _thin(line, most):
    """A line with only the points it needs to stay within `most` of its way; its ends stay."""
    keep, todo = {0, len(line) - 1}, [(0, len(line) - 1)]
    while todo:
        a, b = todo.pop()
        if b - a < 2:
            continue
        p, q, r = line[a], line[b], line[a + 1:b]
        way = q - p
        long = way @ way
        share = np.clip((r - p) @ way / long, 0.0, 1.0) if long > 0 else np.zeros(len(r))
        off = np.linalg.norm(r - p - share[:, None] * way, axis=1)
        k = int(np.argmax(off))
        if off[k] > most:
            keep.add(a + 1 + k)
            todo += [(a, a + 1 + k), (a + 1 + k, b)]
    return line[sorted(keep)]


class Net:
    """The joints of a wall as a net: places, lines between them, and for each stone the way round it."""

    def __init__(self, face, label, most):
        """`most(u, t)`: how far a joint may leave its true way, in metres."""
        n, m = label.shape
        wide = np.pad(label, 1, constant_values=-1)              # node (i, j) is the lower left corner of cell (i, j)
        su, st = np.concatenate([[face.u[0]], 0.5 * (face.u[1:] + face.u[:-1]), [face.u[-1]]]), np.concatenate([[face.t[0]], 0.5 * (face.t[1:] + face.t[:-1]), [face.t[-1]]])
        next_to = {}
        i, j = np.nonzero(wide[1:, 1:-1] != wide[:-1, 1:-1])     # a line along u between node (i, j) and (i, j + 1)
        for a, b in zip(i.tolist(), j.tolist()):
            next_to.setdefault((a, b), []).append((a, b + 1))
            next_to.setdefault((a, b + 1), []).append((a, b))
        i, j = np.nonzero(wide[1:-1, 1:] != wide[1:-1, :-1])
        for a, b in zip(i.tolist(), j.tolist()):
            next_to.setdefault((a, b), []).append((a + 1, b))
            next_to.setdefault((a + 1, b), []).append((a, b))
        corners = {(0, 0), (0, m), (n, 0), (n, m)}
        knots = {k for k, v in next_to.items() if len(v) != 2} | corners
        where = lambda k: (su[k[1]], st[k[0]])
        self.spots, self.lines, number, seen = [], [], {}, set()

        def spot(k):
            if k not in number:
                number[k] = len(self.spots)
                self.spots.append(where(k))
            return number[k]
        sides = lambda a, b: (wide[max(a[0], b[0]) + (a[0] == b[0]), max(a[1], b[1]) + (a[1] == b[1])], wide[min(a[0], b[0]) + (a[0] != b[0]), min(a[1], b[1]) + (a[1] != b[1])])

        def cells(a, b):
            """The stones left and right of a step from node a to node b."""
            if a[0] == b[0]:                                     # along u
                c = min(a[1], b[1]) + 1
                above, below = wide[a[0] + 1, c], wide[a[0], c]
                return (above, below) if b[1] > a[1] else (below, above)
            r = min(a[0], b[0]) + 1
            right, left = wide[r, a[1] + 1], wide[r, a[1]]
            return (left, right) if b[0] > a[0] else (right, left)
        for start in sorted(knots):
            for step in next_to.get(start, ()):
                if (start, step) in seen:
                    continue
                way = [start, step]
                while way[-1] not in knots:
                    a, b = next_to[way[-1]]
                    way.append(b if a == way[-2] else a)
                seen |= {(way[0], way[1]), (way[-1], way[-2])}
                self._add(way, where, spot, cells, most)
        rest = {k for k in next_to if k not in knots}            # stones with one neighbour all round
        for a, b in list(seen):
            rest.discard(b)
        for line in self.lines:
            pass
        used = set()
        for way in self.ways:
            used |= set(way)
        for start in sorted(rest - used):
            if start in used:
                continue
            way = [start, next_to[start][0]]
            while way[-1] != start:
                a, b = next_to[way[-1]]
                way.append(b if a == way[-2] else a)
            used |= set(way)
            third = len(way) // 3
            for piece in (way[:third + 1], way[third:2 * third + 1], way[2 * third:]):
                self._add(piece, where, spot, cells, most)
        self.spots = np.array(self.spots)

    ways = ()

    def _add(self, way, where, spot, cells, most):
        self.ways = [*self.ways, way] if isinstance(self.ways, tuple) else self.ways + [way]
        line = np.array([where(k) for k in way])
        for _k in range(3):                                      # a raster's stairs become a slope
            line[1:-1] = 0.25 * line[:-2] + 0.5 * line[1:-1] + 0.25 * line[2:]
        middle = line[len(line) // 2]
        line = _thin(line, most(*middle))
        first, last = spot(way[0]), spot(way[-1])
        between = []
        for p in line[1:-1]:
            between.append(len(self.spots))
            self.spots.append(tuple(p))
        left, right = cells(way[len(way) // 2 - 1], way[len(way) // 2]) if len(way) > 2 else cells(way[0], way[1])
        self.lines.append(([first, *between, last], int(left), int(right)))

    def short(self, least):
        """Corners that lie closer together than `least` become one."""
        root = np.arange(len(self.spots))

        def find(k):
            while root[k] != k:
                k = root[k]
            return k
        for line, _a, _b in self.lines:
            for a, b in zip(line, line[1:]):
                a, b = find(a), find(b)
                if a != b and np.linalg.norm(self.spots[a] - self.spots[b]) < least:
                    p, q = self.spots[a], self.spots[b]
                    if self.fixed(p) and self.fixed(q):
                        continue
                    if self.fixed(q):
                        a, b = b, a
                    if not (self.fixed(p) or self.fixed(q)):
                        self.spots[a] = 0.5 * (p + q)
                    root[b] = a
        lines = []
        for line, left, right in self.lines:
            line = [find(k) for k in line]
            line = [k for k, before in zip(line, [None, *line]) if k != before]
            if len(line) > 1:
                lines.append((line, left, right))
        self.lines = lines

    def fixed(self, p):
        return False

    def round(self, stone):
        """The ways round one stone, each a list of places, the stone at the left hand."""
        steps = {}
        for line, left, right in self.lines:
            for a, b in zip(line, line[1:]):
                if left == stone and right != stone:
                    steps.setdefault(a, []).append(b)
                elif right == stone and left != stone:
                    steps.setdefault(b, []).append(a)
        loops = []
        while steps:
            start = next(iter(steps))
            way = [start]
            while True:
                here = way[-1]
                if here not in steps:
                    break
                after = steps[here].pop()
                if not steps[here]:
                    del steps[here]
                if after == start:
                    break
                way.append(after)
            loops.append(way)
        return loops


def _inward(ring, wide):
    """A ring of places (the inside at its left) moved inward by `wide` (one number or one for each)."""
    p = np.asarray(ring, dtype=float)
    before, after = p - np.roll(p, 1, axis=0), np.roll(p, -1, axis=0) - p
    unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9)
    before, after = unit(before), unit(after)
    a, b = np.stack([-before[:, 1], before[:, 0]], 1), np.stack([-after[:, 1], after[:, 0]], 1)
    way = unit(a + b)
    share = np.clip((way * a).sum(1), 0.45, 1.0)
    room = 0.42 * np.minimum(np.linalg.norm(p - np.roll(p, 1, axis=0), axis=1), np.linalg.norm(p - np.roll(p, -1, axis=0), axis=1))
    return p + way * np.minimum(np.broadcast_to(wide, len(p)) / share, np.maximum(room, 0.6 * np.broadcast_to(wide, len(p))))[:, None]


def _heights(p, tri, h, u, t):
    """The field that triangles over (u, t) make, and which triangle lies over each cell."""
    out, which = np.full((len(t), len(u)), np.nan), np.full((len(t), len(u)), -1, dtype=np.int32)
    for k, (a, b, c) in enumerate(tri):
        q = p[[a, b, c]]
        i0, i1 = np.searchsorted(t, q[:, 1].min() - 1e-9), np.searchsorted(t, q[:, 1].max() + 1e-9)
        j0, j1 = np.searchsorted(u, q[:, 0].min() - 1e-9), np.searchsorted(u, q[:, 0].max() + 1e-9)
        if i0 >= i1 or j0 >= j1:
            continue
        x, y = np.meshgrid(u[j0:j1], t[i0:i1])
        d = (q[1, 0] - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (q[1, 1] - q[0, 1])
        if abs(d) < 1e-12:
            continue
        r = ((x - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (y - q[0, 1])) / d
        s = ((q[1, 0] - q[0, 0]) * (y - q[0, 1]) - (x - q[0, 0]) * (q[1, 1] - q[0, 1])) / d
        inside = (r >= -1e-6) & (s >= -1e-6) & (r + s <= 1 + 1e-6)
        out[i0:i1, j0:j1][inside] = (h[a] + r * (h[b] - h[a]) + s * (h[c] - h[a]))[inside]
        which[i0:i1, j0:j1][inside] = k
    return out, which


def carve(face, triangles, weight, most, wide=0.024, joint=None, hole=None, least=0.013, snap=()):
    """The wall stone by stone: (places (u, t, h), triangles, (stone, piece) of each triangle).

    `triangles`: at most so many. `weight(u, t)`: how much a miss of the true relief counts there, 0: no point inside the stones. `most(u, t)`: how far a joint may leave
    its way. `wide`: from the bottom of a joint to a stone's face. `joint(u, t)`: how deep a joint is at the least. `hole`: the number of a part that lies deep and flat.
    `snap`: [(number, corners)]: outlines that have to be exact."""
    label = _absorb(_parts(face.stone * 100 + face.piece), int(least / ((face.u[-1] - face.u[0]) / len(face.u) * (face.t[1] - face.t[0]))), set())
    kind, piece = {}, {}                                         # what each part was: a stone of the wall, or a dressed block; and of which piece of the wall
    common = lambda values: int(np.argmax(np.bincount(values - values.min())) + values.min())
    for k in np.unique(label).tolist():
        mine = label == k
        kind[k], piece[k] = common(face.stone[mine]), common(face.piece[mine])
    net = Net(face, label, most)
    low, high = np.array([face.u[0], face.t[0]]), np.array([face.u[-1], face.t[-1]])
    exact = [np.asarray(c, dtype=float) for _n, c in snap]

    def edge(p):
        return bool((np.abs(p - low) < 1e-6).any() or (np.abs(p - high) < 1e-6).any())
    held = set()
    for number, corners in snap:                                 # the joint of a dressed block runs along its true outline
        c = np.asarray(corners, dtype=float)
        for line, left, right in net.lines:
            if number in (kind.get(left), kind.get(right)):
                for k in line:
                    p = net.spots[k]
                    if edge(p):
                        continue
                    a, b = c, np.roll(c, -1, axis=0)
                    share = np.clip(((p - a) * (b - a)).sum(1) / ((b - a) ** 2).sum(1), 0, 1)[:, None]
                    near = a + share * (b - a)
                    k2 = int(np.argmin(np.linalg.norm(near - p, axis=1)))
                    tip = int(np.argmin(np.linalg.norm(c - p, axis=1)))
                    net.spots[k] = c[tip] if np.linalg.norm(c[tip] - p) < 0.030 else near[k2]
                    held.add(k)
    spots_held = {tuple(np.round(net.spots[k], 6)) for k in held}
    net.fixed = lambda p: edge(p) or tuple(np.round(p, 6)) in spots_held
    net.short(0.022)
    used = sorted({k for line, _a, _b in net.lines for k in line})
    again = {k: i for i, k in enumerate(used)}
    p = [tuple(net.spots[k]) for k in used]
    ground = face.at(np.array(p), low=True)
    deep = joint(*np.array(p).T) if joint is not None else np.full(len(p), JOINT)
    h = np.minimum(ground, -deep)
    for i, q in enumerate(p):                                    # where the wall ends, it ends at its face
        if edge(np.array(q)):
            h[i] = max(h[i], face.at(np.array([q]))[0] - 0.03)
    h, lines = h.tolist(), [(again[a], again[b]) for line, _a, _b in net.lines for a, b in zip(line, line[1:])]
    for stone in kind:
        loops = net.round(stone)
        for loop in loops:
            if len(loop) < 3:
                continue
            ring = np.array([p[again[k]] for k in loop])
            size = 0.5 * abs(np.sum(ring[:, 0] * np.roll(ring[:, 1], -1) - np.roll(ring[:, 0], -1) * ring[:, 1]))
            if kind[stone] == hole:
                for k in loop:
                    h[again[k]] = -0.19
                continue
            broad = min(wide * (0.8 if kind[stone] < 0 else 1.0), 0.16 * np.sqrt(size))
            if kind[stone] > 0 and not weight(*ring.mean(0)) > 0:   # nobody comes near: a cushion
                continue
            at_edge = np.array([edge(q) for q in ring])
            inner = _inward(ring, np.where(at_edge, 0.0, broad))
            keep = [k for k in range(len(ring)) if not at_edge[k]]
            rim = face.at(inner, soft=True)
            first = len(p)
            index = {}
            for k in keep:
                index[k] = len(p)
                p.append(tuple(inner[k]))
                h.append(float(rim[k]) - 0.004)
            for k in range(len(ring)):
                a, b = k, (k + 1) % len(ring)
                if a in index and b in index:
                    lines.append((index[a], index[b]))
                elif a in index or b in index:
                    lines.append((index.get(a, again[loop[a]]), index.get(b, again[loop[b]])))
            assert first <= len(p)
    return _refined(face, np.array(p), np.array(h), lines, label, kind, piece, triangles, weight, hole)


def _cut(p, lines):
    """Triangles over all places that keep the lines. Returns (places, triangles, for each new place the old one or -1)."""
    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt
    q, _edges, faces, from_, _e, _f = delaunay_2d_cdt([Vector(x) for x in p.tolist()], lines, [], 0, 1e-6)
    return np.array([tuple(x) for x in q]), np.array(faces, dtype=np.int32), np.array([k[0] if k else -1 for k in from_])


def _refined(face, p, h, lines, label, kind, piece, triangles, weight, hole):
    """Points are set where the triangles miss the true relief most, until all triangles are used up."""
    uu, tt = face.uu, face.tt
    cell = (face.u[-1] - face.u[0]) / len(face.u)
    count = weight(uu, tt)
    clear = np.ones(label.shape, dtype=bool)                     # not beside a joint: there the groove is what it is
    border = np.zeros(label.shape, dtype=bool)
    border[1:] |= label[1:] != label[:-1]
    border[:, 1:] |= label[:, 1:] != label[:, :-1]
    grown = border.copy()
    for _k in range(int(round(0.034 / cell))):
        g = grown.copy()
        g[1:] |= grown[:-1]
        g[:-1] |= grown[1:]
        g[:, 1:] |= grown[:, :-1]
        g[:, :-1] |= grown[:, 1:]
        grown = g
    clear = ~grown
    for number, what in kind.items():
        if what == hole:
            clear[label == number] = False
    true = face.soft
    middle = []                                                  # every stone has a middle of its own
    area = np.bincount(label.ravel())
    inside = np.where(clear | (count <= 0), 1.0, 0.0)
    for number, what in kind.items():
        if what == hole:
            continue
        rows, columns = np.nonzero(label == number)
        if len(rows) == 0:
            continue
        mu, mt = face.u[columns].mean(), face.t[rows].mean()
        k = int(np.argmin((face.u[columns] - mu) ** 2 + (face.t[rows] - mt) ** 2))
        middle.append((rows[k], columns[k]))
    add = [(face.u[j], face.t[i], true[i, j]) for i, j in middle]
    p, h = np.concatenate([p, np.array(add)[:, :2]]), np.concatenate([h, np.array(add)[:, 2]])
    for turn in range(14):
        q, faces, from_ = _cut(p, lines)
        new = np.where(from_ >= 0, h[np.maximum(from_, 0)], 0.0)
        for k in np.flatnonzero(from_ < 0):                      # two lines crossed: as deep as the joint there
            new[k] = min(-0.03, float(face.at(q[k][None])[0]) - 0.02)
        left = triangles - len(faces)
        got, which = _heights(q, faces, new, face.u, face.t)
        if turn == 0:
            looked_at = count.ravel()[np.argmin(np.abs(face.t[:, None] - q[faces].mean(1)[:, 1]), 0) * len(face.u) + np.argmin(np.abs(face.u[:, None] - q[faces].mean(1)[:, 0]), 0)] > 0
            print("scanwall: %d stones, their joints alone take %d triangles, %d of them where someone looks" % (len(kind), len(faces), looked_at.sum()))
        if left < 24:
            break
        miss = np.where(clear & np.isfinite(got), np.abs(true - got) * count, 0.0)
        best = np.zeros(len(faces))
        np.maximum.at(best, which[which >= 0], miss[which >= 0])
        want = min(max(12, left // 5), left // 2)
        chosen = [k for k in np.argsort(-best)[:want] if best[k] > 0.0025]
        if not chosen:
            break
        order = np.full(len(faces), -1)
        order[chosen] = np.arange(len(chosen))
        spot = np.full(len(chosen), -1)
        top = np.zeros(len(chosen))
        cells = np.flatnonzero((which.ravel() >= 0) & (order[np.maximum(which.ravel(), 0)] >= 0) & (miss.ravel() > 0.0025))
        for c in cells[np.argsort(miss.ravel()[cells])].tolist():
            spot[order[which.ravel()[c]]] = c
        spot = spot[spot >= 0]
        i, j = np.unravel_index(spot, label.shape)
        taken = []
        for a, b in zip(i.tolist(), j.tolist()):                 # not two at one place
            if all((a - c) ** 2 + (b - d) ** 2 > 12 for c, d in taken):
                taken.append((a, b))
        i, j = np.array(taken).T
        p, h = np.concatenate([p, np.stack([face.u[j], face.t[i]], 1)]), np.concatenate([h, true[i, j]])
    c = q[faces].mean(1)
    i, j = np.clip(np.searchsorted(face.t, c[:, 1]), 0, len(face.t) - 1), np.clip(np.searchsorted(face.u, c[:, 0]), 0, len(face.u) - 1)
    what = np.array([(kind[k], piece[k]) for k in label[i, j].tolist()])
    missed = np.where(clear & np.isfinite(got), np.abs(true - got), 0.0)[(count > 0.5)]
    print("scanwall: %d stones, %d triangles, the relief is met within %.1f mm at 90 %% of the places that are looked at" % (len(kind), len(faces), 1000 * np.quantile(missed, 0.9)))
    return np.concatenate([q, new[:, None]], 1), faces, what


def solid(face, box, wall, top=None):
    """The wall as a closed body with a plain back, lid and foot. `top(u)`: how high the wall ends there. (corners, triangles; those of the wall come first)"""
    p, f, _what = wall
    u, t, h = p.T
    low, high = face.t[0], face.t[-1]
    if top is not None:
        end, start = top(u), high - 0.35
        t = np.where(t > start, start + (t - start) * (end - start) / 0.35, t)
    for corner in (box.side, box.side + box.wide):               # deeper than its own round a corner would fold over
        h = np.where(np.abs(u - corner) < 2.2 * box.turn, np.maximum(h, -0.45 * box.turn), h)
    spot, way = box.world(*box.out(u))
    x, y = spot[:, 0] + way[:, 0] * h, spot[:, 1] + way[:, 1] * h
    first, last = np.abs(u - face.u[0]) < 1e-6, np.abs(u - face.u[-1]) < 1e-6
    y[first | last] = box.back
    v = np.stack([x, y, t], -1)
    p0 = p[:, 1]
    chain = lambda on, key: np.flatnonzero(on)[np.argsort(key[on])]
    left, right, head, foot = chain(first, p0), chain(last, p0), chain(np.abs(p0 - high) < 1e-6, u), chain(np.abs(p0 - low) < 1e-6, u)
    tris = [f]
    a, b = 0, 0                                                  # the back: a ladder between two chains of different length
    while a < len(left) - 1 or b < len(right) - 1:
        if b == len(right) - 1 or (a < len(left) - 1 and v[left[a + 1], 2] <= v[right[b + 1], 2]):
            tris.append(np.array([[left[a], left[a + 1], right[b]]]))
            a += 1
        else:
            tris.append(np.array([[left[a], right[b + 1], right[b]]]))
            b += 1
    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt
    for chain_ in (head, foot):                                  # lid and foot: triangles over the outline, whatever its shape
        ring = chain_.tolist()
        q, _e, faces, from_, _a, _b = delaunay_2d_cdt([Vector(v[k, :2]) for k in ring], [], [list(range(len(ring)))], 1, 1e-7)
        assert len(q) == len(ring), "the outline of the lid crosses itself"
        tris.append(np.array([[ring[from_[k][0]] for k in t] for t in faces], dtype=np.int32))
    f = upright(v, np.concatenate(tris))
    return v, f


def upright(v, f):
    """The triangles of a closed body, all looking outward."""
    import bmesh
    shape = bmesh.new()
    corners = [shape.verts.new(p) for p in v.tolist()]
    shape.verts.index_update()
    faces = [shape.faces.new([corners[k] for k in t]) for t in f.tolist()]
    bmesh.ops.recalc_face_normals(shape, faces=faces)
    f = np.array([[c.index for c in face.verts] for face in faces], dtype=np.int32)
    shape.free()
    return f if volume(v, f) > 0 else f[:, ::-1]


def volume(v, f):
    a, b, c = (v[f[:, k]] for k in range(3))
    return float((np.cross(a, b) * c).sum() / 6.0)


def mesh(v, f, name):
    made = bpy.data.meshes.new(name)
    made.vertices.add(len(v))
    made.vertices.foreach_set("co", np.asarray(v, dtype=np.float32).ravel())
    made.loops.add(len(f) * 3)
    made.loops.foreach_set("vertex_index", np.asarray(f, dtype=np.int32).ravel())
    made.polygons.add(len(f))
    made.polygons.foreach_set("loop_start", np.arange(0, len(f) * 3, 3, dtype=np.int32))
    made.update(calc_edges=True)
    return made


def fewer(v, f, triangles, fine):
    """So many triangles are left, most of them where `fine` (0 to 1 for each corner) is high."""
    thing = bpy.data.objects.new("wall", mesh(v, f, "wall"))
    bpy.context.scene.collection.objects.link(thing)
    group, away = thing.vertex_groups.new(name="away"), np.round(1.0 - 0.85 * np.clip(fine, 0, 1), 1)
    for share in np.unique(away):
        group.add(np.flatnonzero(away == share).tolist(), float(share), "REPLACE")
    step = thing.modifiers.new("fewer", "DECIMATE")
    step.ratio, step.vertex_group, step.vertex_group_factor = triangles / len(f), "away", 1.0
    graph = bpy.context.evaluated_depsgraph_get()
    got = thing.evaluated_get(graph).to_mesh()
    v = np.empty(len(got.vertices) * 3, dtype=np.float32)
    got.vertices.foreach_get("co", v)
    got.calc_loop_triangles()
    f = np.empty(len(got.loop_triangles) * 3, dtype=np.int32)
    got.loop_triangles.foreach_get("vertices", f)
    bpy.data.objects.remove(thing)
    return v.reshape(-1, 3).astype(float), f.reshape(-1, 3)


def put(collection, v, f, name, face=None, box=None, what=None, sharp=38.0):
    """The wall as an object with its two stones and with the photograph in place. `what`: carve()'s third answer, for the first triangles. Without it all is dressed block."""
    made = mesh(v, f, name)
    made.materials.append(kit.material("stone_pier"))
    made.materials.append(kit.material("stone_dark"))
    corners = v[f]
    way = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
    way /= np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-12)
    flat = np.abs(way[:, 2]) > 0.85
    uv = np.where(flat[:, None, None], corners[..., :2], np.stack([np.where(np.abs(way[:, 1:2]) > np.abs(way[:, :1]), corners[..., 0], corners[..., 1]), corners[..., 2]], -1))
    kind = np.ones(len(f), dtype=np.int32)
    if what is not None:
        n = len(what)
        u, t = box.along(corners[:n, :, 0], corners[:n, :, 1]), corners[:n, :, 2]
        wall = what[:, 0] > 0
        kind[:n][wall] = 0
        uv[:n] = np.where(wall[:, None, None], face.uv(u, t, np.repeat(what[:, 1:2], 3, 1)), uv[:n])
    made.polygons.foreach_set("material_index", kind)
    layer = made.uv_layers.new(name="UVMap")
    layer.data.foreach_set("uv", uv.astype(np.float32).ravel())
    made.polygons.foreach_set("use_smooth", np.ones(len(f), dtype=bool))
    made.set_sharp_from_angle(angle=np.radians(sharp))
    thing = bpy.data.objects.new(name, made)
    collection.objects.link(thing)
    return thing


def block(face, box, corners, out, seed, behind=0.20, spread=0.045, **how):
    """A dressed block of its own, for a hole in the wall: (corners, triangles). It gets wider behind, so that no joint can be looked through."""
    d = face.inside(corners)
    rows, columns = np.flatnonzero((d > -0.03).any(1)), np.flatnonzero((d > -0.03).any(0))
    c = np.asarray(corners, dtype=float)
    middle = c.mean(0)
    rings, round_it = 26, 132
    lengths = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.roll(c, -1, axis=0) - c, axis=1))])
    s = np.linspace(0.0, lengths[-1], round_it, endpoint=False)
    k = np.clip(np.searchsorted(lengths, s, side="right") - 1, 0, len(c) - 1)
    share = ((s - lengths[k]) / (lengths[k + 1] - lengths[k]))[:, None]
    rim = c[k] * (1 - share) + np.roll(c, -1, axis=0)[k] * share
    skin = face.dressed(d, out, seed, **how)

    def high(p):
        i, j = np.interp(p[:, 1], face.t, np.arange(len(face.t))), np.interp(p[:, 0], face.u, np.arange(len(face.u)))
        a, b = np.minimum(i.astype(int), len(face.t) - 2), np.minimum(j.astype(int), len(face.u) - 2)
        x, y = j - b, i - a
        return (skin[a, b] * (1 - x) + skin[a, b + 1] * x) * (1 - y) + (skin[a + 1, b] * (1 - x) + skin[a + 1, b + 1] * x) * y
    spots, tall = [], []
    for r in range(rings):                                       # from the rim inward, closer together where the rim is broken
        w = (r / rings) ** 1.35
        p = rim + (middle - rim) * (w * (1 - 0.004) + 0.004)
        spots.append(p)
        tall.append(high(p))
    spots.append(middle[None])
    tall.append(high(middle[None]))
    away = (rim - middle) / np.linalg.norm(rim - middle, axis=1, keepdims=True)
    spots += [rim + away * spread, middle[None]]
    tall += [np.full(round_it, -behind), np.array([-behind])]
    p, h = np.concatenate(spots), np.concatenate(tall)
    spot, way = box.world(*box.out(p[:, 0]))
    v = np.stack([spot[:, 0] + way[:, 0] * h, spot[:, 1] + way[:, 1] * h, p[:, 1]], 1)
    f, tip, rear = [], rings * round_it, rings * round_it + 1
    for q in range(round_it):
        o = (q + 1) % round_it
        for r in range(rings - 1):
            a, b, e, g = r * round_it + q, r * round_it + o, (r + 1) * round_it + o, (r + 1) * round_it + q
            f += [(a, b, e), (a, e, g)]
        f += [((rings - 1) * round_it + q, (rings - 1) * round_it + o, tip), (o, q, rear + q), (o, rear + q, rear + o), (rear + o, rear + q, rear + round_it)]
    return v, upright(v, np.array(f, dtype=np.int32))


def slab(low, high, seed, triangles, skin=None, rim=(0.008, 0.045), plain=(), step=0.032):
    """A dressed block that lies free: (corners, triangles). `low`, `high`: its box, the skin stays inside it. `skin`: how strong the rock's relief is on each side
    ("-x", "+x", "-y", "+y", "-z", "+z"), 1 is nature, 0 is flat; `rim`: how wide its edges are broken; `plain`: sides nobody sees."""
    low, high = np.asarray(low, dtype=float), np.asarray(high, dtype=float)
    size, middle = high - low, 0.5 * (low + high)
    skin = {"-x": .5, "+x": .5, "-y": .5, "+y": .5, "-z": 0., "+z": .12, **(skin or {})}
    count = np.maximum(3, np.round(size / step).astype(int))
    axis = [np.linspace(-1.0, 1.0, c + 1) for c in count]
    spots, faces, number = [], [], {}

    def corner(q):
        key = tuple(np.round(q, 6))
        if key not in number:
            number[key] = len(spots)
            spots.append(key)
        return number[key]
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3
        for end in (-1.0, 1.0):
            grid = np.empty((count[b] + 1, count[c] + 1), dtype=int)
            for i, p in enumerate(axis[b]):
                for j, r in enumerate(axis[c]):
                    q = np.zeros(3)
                    q[a], q[b], q[c] = end, p, r
                    grid[i, j] = corner(q)
            for i in range(count[b]):
                for j in range(count[c]):
                    w, x, y, z = grid[i, j], grid[i + 1, j], grid[i + 1, j + 1], grid[i, j + 1]
                    faces += [(w, x, y), (w, y, z)] if (i + j) % 2 else [(x, y, z), (x, z, w)]
    q = np.array(spots)
    v = middle + 0.5 * size * q
    half = 0.5 * size
    cloud = noise(v[:, 0] + 3.1 * v[:, 2] + 1.7 * seed, v[:, 1] - 2.3 * v[:, 2] + 0.9 * seed, 0.19, seed)
    wide = rim[0] + (rim[1] - rim[0]) * cloud ** 2.2 * 1.5
    away = (1.0 - np.abs(q)) * half                              # metres from the two faces across each axis
    push = np.zeros_like(v)
    for a in range(3):                                           # near an edge both faces draw back, on a round
        on = np.abs(q[:, a]) > 1 - 1e-9
        other = np.sort(np.where(np.arange(3)[None, :] == a, 9.0, away), axis=1)[:, 0]
        k = np.clip(other / wide, 0.0, 1.0)
        push[:, a] -= np.where(on, np.sign(q[:, a]) * wide * 0.8 * (1.0 - np.sqrt(np.maximum(0.0, 1.0 - (1.0 - k) ** 2))) * 0.62, 0.0)
    for name, strength in skin.items():
        a, end = "xyz".index(name[1]), 1.0 if name[0] == "+" else -1.0
        b, c = (a + 1) % 3, (a + 2) % 3
        on = q[:, a] * end > 1 - 1e-9
        if strength and on.any():
            rock = at("rock_face_03", ROCK, v[:, b] + 0.71 * seed, v[:, c] + 0.37 * seed + a)
            edge = smooth(0.0, 0.05, np.minimum(away[:, b], away[:, c]))
            push[:, a] += np.where(on, end * strength * edge * (rock - np.quantile(rock[on], 0.92)).clip(-0.09, 0.0), 0.0)
    v = v + push
    f = upright(v, np.array(faces, dtype=np.int32))
    if triangles and triangles < len(f):
        fine = np.ones(len(v))
        for name in plain:
            a, end = "xyz".index(name[1]), 1.0 if name[0] == "+" else -1.0
            fine[q[:, a] * end > 1 - 1e-9] = 0.05
        v, f = fewer(v, f, triangles, fine)
    return v, f
