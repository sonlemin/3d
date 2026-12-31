"""trapdoor: the strung planks (idea C of look_trapdoor.py), finished and moving: the one model of this trap that the game uses.

    ../ink/light.sh timeout 900 ../blender-5.2.6/blender --background --factory-startup --python-exit-code 1 --python make/trapdoor.py -- reckon:8
    ... -- reckon:7      ... -- reckon:4       how drop_8 and haul_7 (drop_7 and haul_6 ...) go: work/trapdoor/reckon_8.npz ... Side by side; only when the moves change
    ... -- tar                                 work/bases/pier_tarred, pier_limed and rope_tarred: the pier's boards and rope as pine tar leaves them, and limed. Once
    ... -- build                               the pieces, the bones, the eleven clips: out/trapdoor.glb, and the check
The finish, after each build:
    uv run -q --no-project --with numpy python make/trapdoor.py -- still          work/trapdoor_a.glb: the trap as one still object, its planks pulled apart
    ../ink/dress_turn.sh trapdoor_a                                               its textures
    uv run ... make/trapdoor.py -- finished                                       work/scanned/trapdoor.glb: the ten parts, the bones and the clips again
    uv run ... make/trapdoor.py -- moves:work/scanned/trapdoor.glb                when only a clip has changed

After real things. The floor: needle dams, Thomas and Watt, "The Improvement of Rivers", 1905, p. 218 to 220 (https://archive.org/details/improvementofriv00thomuoft) and the dam that
Prokudin-Gorsky photographed in colour (https://commons.wikimedia.org/wiki/File:Плотина_в_ниловцах.jpg), both public domain: planks that only lie with their ends on a half-round log, which one
lever turns. Wood and rope: "Modular Wooden Pier" by Rico Cilliers (https://polyhaven.com/a/modular_wooden_pier), iron: "Rust Coarse 01" (https://polyhaven.com/a/rust_coarse_01), Poly Haven, CC0.

How it goes. Places are counted from the far end: plank p lies at y = 5 - (p - 0.5) * 0.625. Planks go in one order: 3, 7, 5, 1, 8, 2, 6, 4.
    drop     toggle down (0.17 m), both levers fall in, both ledges turn, after about 0.2 s they let go: the planks fall flat, run up in their ropes from the far edge on, hang. The next plank in
             the order splits along its old cracks when its ropes come tight. The coils on the first plank run out.
    haul     seven pulls bring both ropes in over the edge at x +-0.93; each lays about one turn on the deck. The string's near end comes up first, the last pulls draw it flat, 10 cm under its
             seats. The coils are thrown over on to the first plank (or, when that is gone, on to the ledge's end). The last pull: levers up, ledges under the planks, loops together, toggle up.
What is loose is reckoned with the points and links of make/traps_move.py (`Web`); ropes that hang still are catenaries.
"""
import json
import math
import os
import pathlib
import random
import struct
import sys

HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(HERE / "tools"), str(HERE / "make")]
import numpy as np

KEPT = HERE / "work" / "trapdoor"
FPS, FINE = 30, 24                                       # pictures a second, steps to a picture
G = 9.81
ORDER = (3, 7, 5, 1, 8, 2, 6, 4)                         # in this order the planks leave
SPLIT = (3, 7, 5, 1, 8)                                  # these can be lost in a drop: old boards, cracked through their rope holes
WIDE, HOLE, STEP = 1.32, 0.185, 0.625                    # x of the ropes; y of the rope holes, from a plank's middle; from plank to plank
AXIS, BEAM, HALF = 2.135, -0.08, 0.102                   # the ledges: x and z of their axis, how thick
OPEN, LETS_GO = 88.0, 73.0                               # degrees: where a turned ledge rests, where its edge leaves the planks' ends
FAR = 0.31                                               # rope from the far sill to the first plank
LOW = -HALF * math.sin(math.radians(LETS_GO))            # how far the ledges can let the planks down, or lift them: 9.8 cm
DEEP = np.array((0.0, 2.5, -30.0))                       # where a lost plank ends
SIDES = (-1.0, 1.0)
UP = np.array((0.0, 0.0, 1.0))
OVER = ((0.185, -0.075), (0.171, 0.032), (0.143, 0.0535), (0.0, 0.054), (-0.143, 0.0535), (-0.171, 0.032), (-0.185, -0.075))      # the rope over a plank, from far to near: y, z from its middle
left = lambda n: sorted(set(range(1, 9)) - set(ORDER[:8 - n]))
seat = lambda p: np.array((0.0, 5.0 - (p - 0.5) * STEP, -0.04))


# ------------------------------------------------------------------------------------------------ small sums
def share(v):
    return np.clip(v, 0.0, 1.0)


def soft(v):
    v = np.clip(v, 0.0, 1.0)
    return v * v * (3.0 - 2.0 * v)


def unit(v):
    v = np.asarray(v, dtype=float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def about(axis, degrees):
    """A turn about x, y or z, as a matrix; `degrees` may be many."""
    a = np.radians(np.asarray(degrees, dtype=float))
    c, s, o, i = np.cos(a), np.sin(a), np.zeros_like(a), np.ones_like(a)
    rows = {"x": ((i, o, o), (o, c, -s), (o, s, c)), "y": ((c, o, s), (o, i, o), (-s, o, c)), "z": ((c, -s, o), (s, c, o), (o, o, i))}[axis]
    return np.stack([np.stack(row, -1) for row in rows], -2)


def swung(a, b, v):
    """What becomes of `v` when the way `a` is swung into the way `b` by the shortest turn."""
    axis, c = np.cross(a, b), (a * b).sum(-1, keepdims=True)
    back = c[..., 0] < -0.9995                           # right about: over the x axis, as a rope on a ring swings
    out = v + np.cross(axis, v) + np.cross(axis, np.cross(axis, v)) / np.maximum(1.0 + c, 1e-6)
    if np.any(back):
        x = np.broadcast_to(np.array((1.0, 0.0, 0.0)), v.shape)
        turned = 2.0 * x * (x * v).sum(-1, keepdims=True) - v
        out = np.where(back[..., None], turned, out)
    return out


def carried(ways, first):
    """A side direction for each bone, carried from the first one on without a twist. ways: (pictures, bones, 3)."""
    out = np.empty_like(ways)
    side = np.broadcast_to(first, ways[:, 0].shape)
    out[:, 0] = unit(side - ways[:, 0] * (side * ways[:, 0]).sum(-1, keepdims=True))
    for k in range(1, ways.shape[1]):
        side = swung(ways[:, k - 1], ways[:, k], out[:, k - 1])
        out[:, k] = unit(side - ways[:, k] * (side * ways[:, k]).sum(-1, keepdims=True))
    return out


def to_quat(m):
    """Turns as (w, x, y, z), one after the other without a jump of sign. m: (pictures, ..., 3, 3)."""
    t = np.stack([1.0 + m[..., 0, 0] + m[..., 1, 1] + m[..., 2, 2], 1.0 + m[..., 0, 0] - m[..., 1, 1] - m[..., 2, 2],
                  1.0 - m[..., 0, 0] + m[..., 1, 1] - m[..., 2, 2], 1.0 - m[..., 0, 0] - m[..., 1, 1] + m[..., 2, 2]], -1)
    k = t.argmax(-1)
    a, b, c = m[..., 2, 1] - m[..., 1, 2], m[..., 0, 2] - m[..., 2, 0], m[..., 1, 0] - m[..., 0, 1]
    d, e, f = m[..., 0, 1] + m[..., 1, 0], m[..., 0, 2] + m[..., 2, 0], m[..., 1, 2] + m[..., 2, 1]
    all_ = np.stack([np.stack([t[..., 0], a, b, c], -1), np.stack([a, t[..., 1], d, e], -1), np.stack([b, d, t[..., 2], f], -1), np.stack([c, e, f, t[..., 3]], -1)], -2)
    q = unit(np.take_along_axis(all_, k[..., None, None], -2)[..., 0, :])
    q = np.where(q[..., :1] < 0.0, -q, q) if q.ndim < 2 else q
    first = np.where(q[:1, ..., :1] < 0.0, -1.0, 1.0)
    flips = np.where((q[1:] * q[:-1]).sum(-1, keepdims=True) < 0.0, -1.0, 1.0)
    return q * np.concatenate([first, first * np.cumprod(flips, 0)], 0)


def to_matrix(q):
    w, x, y, z = np.moveaxis(unit(q), -1, 0)
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1), np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1),
                     np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)


def between(a, b, much):
    """Turns between the turns a and b (matrices), by the short way."""
    p, q = to_quat(a[None])[0] if a.ndim == 2 else to_quat(a), to_quat(b[None])[0] if b.ndim == 2 else to_quat(b)
    q = np.where((p * q).sum(-1, keepdims=True) < 0.0, -q, q)
    return to_matrix(p + (q - p) * np.asarray(much, dtype=float)[..., None])


def hang(a, b, long, runs):
    """A rope `long` metres long from a to b: where it is at the lengths `runs` from a on. One that is too short is drawn out straight."""
    way, runs = b - a, np.asarray(runs, dtype=float)
    far = np.linalg.norm(way)
    if long <= far * 1.0003:
        return a + way * (runs / long)[:, None]
    flat = np.array((way[0], way[1], 0.0))
    d, h = np.linalg.norm(flat), way[2]
    if d < 2e-3:
        flat, d = np.array((0.0, 2e-3, 0.0)), 2e-3
    r = math.sqrt(long * long - h * h) / d
    z = math.sqrt(6.0 * (r - 1.0)) if r < 2.5 else math.log(2.0 * r) + math.log(math.log(2.0 * r) + 0.5)
    for _k in range(40):                                 # sinh(z) / z = r
        z -= (math.sinh(z) - r * z) / (math.cosh(z) - r)
    one = d / (2.0 * z)
    x0 = d / 2.0 - one * math.atanh(h / long)
    x = x0 + one * np.arcsinh(runs / one + math.sinh(-x0 / one))
    return a + flat / d * x[:, None] + UP * (one * (np.cosh((x - x0) / one) - math.cosh(x0 / one)))[:, None]


def along(path, runs):
    """Places on a line of points at these lengths."""
    path = np.asarray(path, dtype=float)
    run = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    return np.stack([np.interp(runs, run, path[:, k]) for k in range(3)], -1)


def length(path):
    return float(np.linalg.norm(np.diff(np.asarray(path), axis=0), axis=1).sum())


def rounded(path, step=0.012):
    """A smooth line through these points (Catmull-Rom), finely drawn."""
    p, out = [np.asarray(q, dtype=float) for q in path], []
    for k in range(len(p) - 1):
        a, b, c, d = p[max(0, k - 1)], p[k], p[k + 1], p[min(len(p) - 1, k + 2)]
        many = max(2, int(np.linalg.norm(c - b) / step))
        t = np.arange(many)[:, None] / many
        out.append((b * 2.0 + (c - a) * t + (a * 2.0 - b * 5.0 + c * 4.0 - d) * t ** 2 + (b * 3.0 - a - c * 3.0 + d) * t ** 3) / 2.0)
    return np.concatenate([*out, p[-1][None]])


# ------------------------------------------------------------------------------------------------ the ropes as they were laid
COIL, TURNS, TAILS, THICK = 0.155, 6.72, 48, 0.028       # a coil: its radius, its turns; bones of a tail; how thick the rope is there
COIL_AT = np.array((1.59, 0.310, 0.046))                 # its middle, on the first plank
GRIP = np.array((0.93, -0.052, 0.026))                   # where the hauled ropes bend over the edge: beside the levers, which then lie in the slot from x 1.02 on
PILE_AT = np.array((1.45, -0.250, 0.046))                # where they are laid down while hauling: before the edge, the coil upside down
SIDE_AT, SIDE_TURN = np.array((2.24, 0.320, -0.034)), 135.0      # where the coil lies when the first plank is gone: on the side beam and the ledge
NOTCH = 0.0885                                           # two ropes run round the first plank's near edge, in notches as deep as this (y)


def directions(p):
    """Which way a rope runs at each of its bones. p: (..., bones, 3)."""
    step = unit(np.diff(p, axis=-2))
    ways = np.empty_like(p)
    ways[..., 1:-1, :] = unit(step[..., :-1, :] + step[..., 1:, :] + 1e-6 * step[..., 1:, :])
    ways[..., 0, :], ways[..., -1, :] = step[..., 0, :], step[..., -1, :]
    return ways


class Strand:
    """One of the two long ropes, from the far sill through all eight places and the coil to the ring in the near sill: its bones' places and its rings' (all "ready")."""

    def __init__(self, s):
        chance = random.Random(23 + int(s))
        self.s, x = s, s * WIDE
        self.names, spots, ways, plank, self.rings = [], [], [], [], []           # bones; `plank`: which plank carries it; rings: (place, [(bone, how much), ...])
        bone = lambda name, spot, way, p=0: (self.names.append(name), spots.append(np.array(spot, dtype=float)), ways.append(unit(way)), plank.append(p), len(spots) - 1)[-1]
        ring = lambda spot, *by: self.rings.append((np.array(spot, dtype=float), by))
        letter = "l" if s < 0 else "r"
        root, exit_ = bone("base", (x, 4.932, -0.090), (0, 0, -1)), seat(1) + (x, *OVER[0])
        bight = hang(np.array((x, 4.932, -0.090)), exit_, FAR, np.arange(13) * FAR / 12.0)             # slack, so that the floor can fall flat before this end holds it
        a, b, c = [bone("far_%s_%d" % (letter, k), bight[3 * k], (0, 0, 1)) for k in (1, 2, 3)]
        for k, by in ((0, ((root, 1.0),)), (1, ((root, 0.75), (a, 0.25))), (3, ((a, 1.0),)), (4, ((a, 0.74), (b, 0.26))), (5, ((a, 0.26), (b, 0.74))), (6, ((b, 1.0),)), (7, ((b, 0.74), (c, 0.26))),
                      (8, ((b, 0.26), (c, 0.74))), (9, ((c, 1.0),))):
            ring(bight[k], *by)
        before, at = c, [0.0, FAR / 4.0, FAR / 2.0, FAR * 0.75]
        self.first, self.last = {}, {}                   # of each plank: the bones at its far hole's underside and at its near hole's
        self.holes, run = {}, FAR
        for p in range(1, 9):
            j, k = chance.uniform(-0.008, 0.008), chance.uniform(-0.008, 0.008)
            if p == 1:
                j = 0.0
            self.holes[p] = (x + j, x + k)
            path = [seat(p) + (x + (j * (6 - i) + k * i) / 6.0, y, z) for i, (y, z) in enumerate(OVER)]
            if p > 1:
                run += np.linalg.norm(path[0] - spots[before])
            runs = run + np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
            one = bone("rope_%s_%da" % (letter, p), path[0], unit(path[1] - path[0]) + ((0, -1, 0) if p > 1 else (0, 0, 1)), p)
            two = bone("rope_%s_%db" % (letter, p), (path[1] + path[2]) / 2.0, path[2] - path[1], p)
            three = bone("rope_%s_%dc" % (letter, p), (path[4] + path[5]) / 2.0, path[5] - path[4], p)
            four = bone("rope_%s_%dd" % (letter, p), path[6], unit(path[6] - path[5]) + (0, -1, 0), p)
            at += [runs[0], (runs[1] + runs[2]) / 2.0, (runs[4] + runs[5]) / 2.0, runs[6]]
            if p > 1:
                ring((spots[before] + path[0]) / 2.0, (before, 0.5), (one, 0.5))
            for i, by in ((0, one), (1, two), (2, two), (4, three), (5, three), (6, four)):
                ring(path[i], (by, 1.0))
            self.first[p], self.last[p], before, run = one, four, four, runs[6]
        # the tail: round the first plank's edge, the coil, down through the slot to its ring in the sill
        near, turn = self.rings[-1][0], np.linspace(0.0, TURNS, int(TURNS * 24) + 1)
        coil = self.coil(turn)
        self.ring_at = np.array((s * 1.50, 0.0735, -0.235))
        lead = rounded([near, (x, 0.102, -0.113), (x, 0.080, -0.088), (x, 0.0735, -0.045), (x + s * 0.003, 0.078, -0.004), (x + s * 0.018, 0.098, 0.015), (x + s * 0.055, 0.145, 0.019),
                        (x + s * 0.088, 0.215, 0.017), coil[0], coil[2]])
        lead = lead[:np.argmin(np.linalg.norm(lead - coil[0], axis=1)) + 1]
        tail = rounded([coil[-3], coil[-1], (s * 1.565, 0.128, 0.062), (s * 1.525, 0.098, 0.036), (s * 1.505, 0.079, 0.002), (s * 1.50, 0.0735, -0.050), (s * 1.50, 0.0735, -0.150), self.ring_at])
        tail = tail[np.argmin(np.linalg.norm(tail - coil[-1], axis=1)):]
        self.path = np.concatenate([lead, coil[1:-1], tail])
        self.long, self.coil_from = length(self.path), length(lead)                                    # lengths from the last plank's hole on
        inside = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(coil, axis=0), axis=1))]
        self.coil_to, self._turn = self.coil_from + inside[-1], (self.coil_from + inside, turn)
        runs = np.r_[0.045, 0.125, 0.185 + np.arange(TAILS - 2) * (self.long - 0.185) / (TAILS - 3)]   # the first three: in the bend round the plank's lower edge, before and after the upper one
        self.tails = [bone("tail_%s_%02d" % (letter, k + 1), spot, (0, 0, 1)) for k, spot in enumerate(along(self.path, runs))]
        at += list(run + runs)
        self.at, self.count, self.plank, self.rest, self.ways = np.array(at), len(spots), np.array(plank), np.array(spots), np.array(ways)
        self.run = self.at - run                                                                       # the same, counted from the last hole of all
        loose = np.flatnonzero(self.plank == 0)[1:]
        self.ways[loose] = directions(self.rest)[loose]
        # frames at rest: carried along the rope without a twist; so a rope that lies as it was laid is not turned
        self.sides = np.empty_like(self.ways)
        side = np.array((1.0, 0.0, 0.0))
        for k in range(self.count):
            side = side if k == 0 else swung(self.ways[k - 1], self.ways[k], side)
            side = self.sides[k] = unit(side - self.ways[k] * float(side @ self.ways[k]))
        # the rings of the tail, for the mesh: each hangs on one bone only, so the rope stays round and lies as straight as its bones, wherever it goes
        self.tail_rings, wide = [(near, ((self.last[8], 1.0),))], (runs[-1] - runs[-2]) / 3.0
        for k, (one, run_) in enumerate(zip(self.tails, runs)):
            for off in (-0.021, 0.0, 0.023) if k == 0 else (-0.024, 0.014) if k == 1 else (-0.015, 0.035) if k == 2 else (-wide, 0.0) if k == TAILS - 1 else (-wide, 0.0, wide):
                self.tail_rings.append((along(self.path, np.array([run_ + off]))[0], ((one, 1.0),)))
        # where each bone's piece of rope lies when it is laid down before the edge: the coil upside down, with as many turns more as it takes; the end hangs down to its ring
        turns = np.where(self.run < self.coil_from, (self.run - self.coil_from) / (math.tau * COIL), np.interp(self.run, *self._turn))
        self.pile = np.where(((self.run >= self.coil_from) & (self.run <= self.coil_to))[:, None], self.rest, self.coil(turns))
        self.pile = (self.pile - COIL_AT * (s, 1, 1)) * (1.0, -1.0, -1.0) + PILE_AT * (s, 1, 1)
        end = (coil[-1] - COIL_AT * (s, 1, 1)) * (1.0, -1.0, -1.0) + PILE_AT * (s, 1, 1)
        down = rounded([end, (s * 1.43, -0.085, 0.017), (s * 1.425, -0.032, 0.018), (s * 1.462, 0.034, 0.006), (s * 1.497, 0.070, -0.045), (s * 1.50, 0.0735, -0.150), self.ring_at])
        late = self.run > self.coil_to
        self.pile[late] = along(down, (self.run[late] - self.coil_to) / (self.long - self.coil_to) * length(down))
        self.wound = (self.run >= self.coil_from) & (self.run <= self.coil_to)                         # bones that lie in the coil

    def coil(self, turn):
        """The coil on the first plank: a place for each turn, 0 at the bottom."""
        turn = np.asarray(turn, dtype=float)
        a = math.tau * turn
        r = COIL * (1.0 + 0.13 * np.sin(2.3 * turn + 0.7) + 0.05 * np.sin(2.0 * a + turn))
        return np.stack([self.s * (COIL_AT[0] - r * np.cos(a) - 0.012 * np.sin(4.1 * turn + self.s)), COIL_AT[1] + r * np.sin(a), 0.002 + THICK * (0.5 + 0.32 * turn)], -1)


NECK = 0.118                                             # so far from the pin's middle an eye is bound together: 31 cm of rope go round in it, as much as round the pin's head


class Line:
    """One of the two ropes that hold the levers: from a lever's head through the ring at the post's top and the one at its foot, along the edge to a loop in the middle."""
    BONES, PAIR = 19, 0.018                              # bones; how far before and after a ring of the post one stands

    def __init__(self, s):
        self.s, self.z = s, -0.013 if s < 0 else 0.014      # the two loops lie one on the other in the slot, below the red wool
        self.top, self.foot, self.bend = np.array((s * 2.436, 0.030, 1.030)), np.array((s * 2.426, 0.026, 0.0593)), np.array((s * 2.36, 0.028, 0.052))
        self.hold = np.array((s * (AXIS + 0.045), 0.030, 0.965))
        self.loop = np.array((s * 0.003, 0.008, self.z))
        self.one = 1.457 / 6.0                           # from place to place: six of them run through the rings when the lever falls, so that one is in each ring before and after
        first = np.linalg.norm(self.top - self.hold)
        self.at = first + self.one * np.array([k + off for k in range(15) for off in ((-self.PAIR / self.one, self.PAIR / self.one) if k in (0, 4, 6, 10) else (0.0,))])
        self.long = first + 4 * self.one + np.linalg.norm(self.bend - self.foot) + (2.36 - NECK)
        self.at[-1] = self.long
        letter = "l" if s < 0 else "r"
        self.names = ["line_%s_%02d" % (letter, k + 1) for k in range(self.BONES)]
        self.rest, self.ways = self.lie(np.zeros(1))
        self.rest, self.ways = self.rest[0], self.ways[0]
        self.sides = carried(self.ways[None], np.array((0.0, 1.0, 0.0)))[0]
        # rings for the mesh, each on one bone: so no kink of the rings at the post wanders along when the rope runs out
        path, last = self.path(0.0), self.BONES - 1
        self.rings = [(self.hold, (("ledge", 1.0),))]
        for k, run in enumerate(self.at):
            alone = min(run - self.at[k - 1] if k else 1.0, self.at[k + 1] - run if k < last else 1.0) > 0.05
            for off in (0.0,) if not alone or k < 6 else (-0.05, 0.0) if k == last else (-0.05, 0.05):
                self.rings.append((along(path, np.array([run + off]))[0], ((k, 1.0),)))

    def drawn(self, theta):
        """How much of it has run through the rings when the lever leans `theta` degrees."""
        return np.linalg.norm(self.head(theta) - self.top) - np.linalg.norm(self.hold - self.top)

    def head(self, theta):
        pivot = np.array((self.s * AXIS, 0.0, BEAM))
        return pivot + about("y", -self.s * theta) @ (self.hold - pivot)

    def path(self, theta):
        """Where it runs: a line of points."""
        s, much = self.s, float(soft((theta - 6.0) / 60.0))
        end = NECK + self.drawn(theta)
        x = np.linspace(2.36, end, 40)
        lies = np.interp(x, (0.9, 2.02, 2.20, 2.36), (-0.019, -0.012, 0.030, 0.052))        # on the fallen lever
        straight = np.interp(x, (NECK, 0.35, 2.36), (self.z, self.z, 0.052))
        z = straight * (1.0 - much) + lies * much
        y = 0.028 - 0.020 * np.interp(x, (NECK, 0.9), (1.0, 0.0)) * (1.0 - much) + 0.011 * much * np.sin(9.0 * x + s) * np.interp(x, (2.1, 2.36), (1.0, 0.0))
        return np.concatenate([[self.head(theta), self.top], [self.foot], np.stack([s * x, y, z], -1)])

    def lie(self, theta):
        """The bones' places and ways for these angles: (pictures, bones, 3) twice."""
        spots, ways = [], []
        for one in theta:
            path = self.path(one)
            long = length(path)
            runs = np.minimum(self.at, long)
            runs[-1] = long
            spots.append(along(path, runs))
            ways.append(unit(unit(along(path, np.minimum(runs + 0.02, long)) - spots[-1] + 1e-9 * np.array((-self.s, 0, 0))) + unit(spots[-1] - along(path, runs - 0.02))))
            ways[-1][-1] = unit(path[-1] - path[-4])
        return np.array(spots), np.array(ways)


STRANDS = [Strand(s) for s in SIDES]
LINES = [Line(s) for s in SIDES]
PARTS = ("far", "middle", "near")
BOARDS = [(p, part) for p in range(1, 9) for part in (PARTS if p in SPLIT else ("",))]
BONES = (["base", "ledge_l", "ledge_r", "toggle", "cord"] + ["board_%d%s" % (p, "_" + part if part else "") for p, part in BOARDS]
         + [name for strand in STRANDS for name in strand.names[1:]] + [name for line in LINES for name in line.names])
NUMBER = {name: k for k, name in enumerate(BONES)}
CORD = np.array(((0.16, 0.050, -0.186), (0.085, 0.052, -0.172), (0.0, 0.008, -0.036)))
HEADS = np.zeros((len(BONES), 3))
for _k, _s in enumerate(SIDES):
    HEADS[NUMBER["ledge_" + "lr"[_k]]] = (_s * AXIS, 0.0, BEAM)
    for _n, _spot in zip(STRANDS[_k].names[1:], STRANDS[_k].rest[1:]):
        HEADS[NUMBER[_n]] = _spot
    for _n, _spot in zip(LINES[_k].names, LINES[_k].rest):
        HEADS[NUMBER[_n]] = _spot
HEADS[NUMBER["toggle"]], HEADS[NUMBER["cord"]] = (0.0, 0.008, -0.045), CORD[1]
LIMED = 1.52                                             # from here outward a board of the section is whitened with lime
PIN_Y, PIN_TOP, PIN_FOOT = 0.008, 0.200, -0.045         # the pin: in the middle of the open slot, its struck end 20 cm over the deck; so far down goes its foot
STRIP = {"far": 0.211, "middle": 0.0, "near": -0.211, "": 0.0}
for _p, _part in BOARDS:
    HEADS[NUMBER["board_%d%s" % (_p, "_" + _part if _part else "")]] = seat(_p) + (0.0, STRIP[_part], 0.0)


# ------------------------------------------------------------------------------------------------ the pictures of a clip
class Clip:
    """What stands where in each picture: planks (their middles and turns), the ropes' bones, the ledges, the toggle. bones() makes the moves of all bones of it."""

    def __init__(self, count, planks):
        self.count = count
        self.spot = np.tile(np.array([seat(p) for p in range(1, 9)]), (count, 1, 1))                    # (pictures, planks, 3)
        self.turn = np.tile(np.eye(3), (count, 8, 1, 1))
        self.here = np.tile(np.isin(np.arange(1, 9), planks), (count, 1))                               # which planks are strung
        self.strips = {p: (0, np.array([DEEP + (0.0, STRIP[part], 0.0) for part in PARTS])[None].repeat(count, 0), np.tile(np.eye(3), (count, 3, 1, 1)))
                       for p in SPLIT if p not in planks}                                               # {plank: (its first picture in pieces, from there on: places (pictures, 3, 3), turns (pictures, 3, 3, 3))}
        self.rope = np.tile(np.stack([strand.rest for strand in STRANDS]), (count, 1, 1, 1))            # (pictures, sides, bones, 3)
        self.theta = np.zeros(count)                                                                    # degrees the ledges are turned
        self.toggle = np.tile(np.eye(4), (count, 1, 1))
        self.laid = np.zeros((count, 2, STRANDS[0].count), dtype=bool)                                  # bones of a rope that lie in a coil, turned as `lies` says
        self.lies = np.tile(np.eye(3), (count, 2, 1, 1))
        self.mix = np.ones(count)                                                                       # 0: a tail that hangs is not turned by the coil it will lie in; 1: it is

    def ends(self, f, k):
        """The holes at which the ropes go into the planks and out of them in picture `f`: [(bone, place), ...] from the far sill on."""
        strand, out = STRANDS[k], [(0, STRANDS[k].rest[0])]
        for p in range(1, 9):
            if self.here[f, p - 1]:
                out += [(i, self.spot[f, p - 1] + self.turn[f, p - 1] @ (strand.rest[i] - seat(p))) for i in (strand.first[p], strand.last[p])]
        return out

    def carry(self):
        """Puts the ropes' bones that go through a plank to where the plank is."""
        for k, strand in enumerate(STRANDS):
            for i in np.flatnonzero(strand.plank):
                p = strand.plank[i] - 1
                on = self.here[:, p]
                self.rope[on, k, i] = self.spot[on, p] + np.einsum("fij,j->fi", self.turn[on, p], strand.rest[i] - seat(p + 1))

    def sag(self, f, tight=0.0):
        """Lets the ropes hang between the planks of picture `f`, at empty places and before the far sill. `tight`: 1: drawn straight."""
        for k, strand in enumerate(STRANDS):
            ends = self.ends(f, k)
            for (i, a), (j, b) in zip(ends[0::2], ends[1::2]):
                if j - i > 1:
                    full = strand.at[j] - strand.at[i]
                    long = full + (min(full, np.linalg.norm(b - a) * 1.0004) - full) * tight
                    self.rope[f, k, i + 1:j] = hang(a, b, long, (strand.at[i + 1:j] - strand.at[i]) * long / full)

    def bones(self):
        """(pictures, bones, 3, 3) and (pictures, bones, 3): how each bone is turned, and where its head is."""
        turns, spots = np.tile(np.eye(3), (self.count, len(BONES), 1, 1)), np.tile(HEADS, (self.count, 1, 1))
        for k, s in enumerate(SIDES):
            turns[:, NUMBER["ledge_" + "lr"[k]]] = about("y", -s * self.theta)
        turns[:, NUMBER["toggle"]] = self.toggle[:, :3, :3]
        spots[:, NUMBER["toggle"]] = np.einsum("fij,j->fi", self.toggle[:, :3, :3], HEADS[NUMBER["toggle"]]) + self.toggle[:, :3, 3]
        foot = np.einsum("fij,j->fi", self.toggle[:, :3, :3], CORD[2]) + self.toggle[:, :3, 3]
        lies = (CORD[0] + foot) / 2.0 + (0.0, 0.012, 0.0)
        lies[:, 2] = np.minimum(lies[:, 2], -0.176)                                                     # it lies on the sill
        spots[:, NUMBER["cord"]] = CORD[1] + (lies - (CORD[0] + CORD[2]) / 2.0 - (0.0, 0.012, 0.0) + (0.0, 0.0, 0.0)) * (1.0, 1.0, 0.0)
        for p, part in BOARDS:
            i = NUMBER["board_%d%s" % (p, "_" + part if part else "")]
            turns[:, i] = self.turn[:, p - 1]
            spots[:, i] = self.spot[:, p - 1] + np.einsum("fij,j->fi", self.turn[:, p - 1], np.array((0.0, STRIP[part], 0.0)))
            if p in self.strips:
                first, where, how = self.strips[p]
                j = PARTS.index(part)
                spots[first:, i], turns[first:, i] = where[:, j], how[:, j]
        for k, strand in enumerate(STRANDS):
            made = self.frames(k)
            for i, name in enumerate(strand.names[1:], 1):
                turns[:, NUMBER[name]], spots[:, NUMBER[name]] = made[:, i], self.rope[:, k, i]
        for k, line in enumerate(LINES):
            where, ways = line.lie(self.theta)
            sides = carried(ways, np.array((0.0, 1.0, 0.0)))
            frame = np.stack([ways, sides, np.cross(ways, sides)], -1)
            still = np.stack([line.ways, line.sides, np.cross(line.ways, line.sides)], -1)
            for i, name in enumerate(line.names):
                turns[:, NUMBER[name]], spots[:, NUMBER[name]] = np.einsum("fij,kj->fik", frame[:, i], still[i]), where[:, i]
        return turns, spots

    def frames(self, k):
        """How each bone of a long rope is turned: (pictures, bones, 3, 3). Planks and coils say it for theirs; between them it is carried along the rope, and what is left over there is shared out."""
        strand, n = STRANDS[k], STRANDS[k].count
        ways, given = directions(self.rope[:, k]), np.empty((self.count, n, 3, 3))
        given[:] = self.lies[:, k, None]
        held = np.zeros((self.count, n), dtype=bool)
        for i in np.flatnonzero(strand.plank):
            p = strand.plank[i] - 1
            on = self.here[:, p]
            held[on, i], given[on, i] = True, self.turn[on, p]
        ways[:, 0], held[:, 0], given[:, 0] = strand.ways[0], True, np.eye(3)
        hung = held.copy()                                                                              # without what the coils say
        much = np.where(self.laid[:, k] & ~held, self.mix[:, None], held * 1.0)[..., None]
        ways = unit(ways * (1.0 - much) + np.einsum("fbij,bj->fbi", given, strand.ways) * much)
        held |= self.laid[:, k]
        mine = np.einsum("fbij,bj->fbi", given, strand.sides)
        mine = unit(mine - ways * (mine * ways).sum(-1, keepdims=True))
        roll = lambda v, t, a: v * np.cos(a)[..., None] + np.cross(t, v) * np.sin(a)[..., None]
        angle = lambda a, b, t: np.arctan2((np.cross(a, b) * t).sum(-1), (a * b).sum(-1))

        def carry(held):
            sides, over = np.empty_like(ways), np.zeros((self.count, n))
            sides[:, 0] = mine[:, 0]
            for i in range(1, n):
                got = swung(ways[:, i - 1], ways[:, i], sides[:, i - 1])
                got = unit(got - ways[:, i] * (got * ways[:, i]).sum(-1, keepdims=True))
                on = held[:, i]
                over[on, i] = angle(got[on], mine[on, i], ways[on, i])
                sides[:, i] = np.where(on[:, None], mine[:, i], got)
            much, before = np.zeros((self.count, n)), {}
            for f in range(self.count - 1, -1, -1):                                                     # from the last picture back, so that no whole turn is left over at the end
                marks = np.flatnonzero(held[f])
                for a, b in zip(marks[:-1], marks[1:]):
                    if b - a > 1:
                        left_ = over[f, b]
                        if a in before:
                            left_ += math.tau * round((before[a] - left_) / math.tau)
                        before[a] = left_
                        much[f, a + 1:b] = left_ * (np.arange(a + 1, b) - a) / (b - a)
            return roll(sides, ways, much)
        sides = carry(held)
        early = self.mix < 1.0
        if early.any():
            free = carry(hung)
            off = np.unwrap(angle(free, sides, ways), axis=1)
            sides = np.where(early[:, None, None], roll(free, ways, off * self.mix[:, None]), sides)
        frame = np.stack([ways, sides, np.cross(ways, sides)], -1)
        still = np.stack([strand.ways, strand.sides, np.cross(strand.ways, strand.sides)], -1)
        return np.einsum("fbij,bkj->fbik", frame, still)


# ------------------------------------------------------------------------------------------------ what stands still
def ready(n):
    """The trap ready with n planks: one picture."""
    clip = Clip(1, left(n))
    clip.carry()
    clip.sag(0)
    if 8 in left(n):
        clip.laid[0] = [strand.wound for strand in STRANDS]
    else:                                                                                               # the first plank is gone: the coils lie on the side beams, the ropes hang to them
        for k, strand in enumerate(STRANDS):
            clip.rope[0, k], clip.laid[0, k], clip.lies[0, k] = beside(k, *clip.ends(0, k)[-1], clip.rope[0, k])
    return clip


def beside(k, i, a, rope):
    """The rest of rope `k` from its bone `i` at the place `a` on, when the first plank is gone: over the ledge to a coil on the side beam and down to its ring."""
    strand, s, rope = STRANDS[k], SIDES[k], rope.copy()
    turn = about("z", -s * SIDE_TURN)
    put = lambda q: (np.asarray(q) - COIL_AT * (s, 1, 1)) @ turn.T + SIDE_AT * (s, 1, 1)
    laid = strand.wound & (strand.run <= strand.coil_from + 5.9 * math.tau * COIL)
    rope[laid] = put(strand.rest[laid])
    start, end = np.flatnonzero(laid)[[0, -1]]
    over, on = np.array((s * 2.012, 0.905, -0.062)), rounded([np.array((s * 2.012, 0.905, -0.062)), (s * 2.12, 0.79, -0.066), (s * 2.27, 0.61, -0.060), rope[start], rope[start + 1]])
    on = on[:np.argmin(np.linalg.norm(on - rope[start], axis=1)) + 1]
    run, last = strand.at - strand.at[i], strand.at[start] - strand.at[i] - length(on)
    hangs = (np.arange(strand.count) > i) & (run <= last)
    rope[hangs] = hang(np.asarray(a), over, last, run[hangs])
    lies = (run > last) & (np.arange(strand.count) < start)
    rope[lies] = along(on, run[lies] - last)
    edge = np.array((s * 2.020, rope[end][1] - 0.06, -0.064))
    down = rounded([rope[end - 1], rope[end], (rope[end] + edge) / 2.0 + (0, 0, 0.004), edge])
    down = down[np.argmin(np.linalg.norm(down - rope[end], axis=1)):]
    run, on = strand.at - strand.at[end], length(down)
    lies = (np.arange(strand.count) > end) & (run <= on)
    rope[lies] = along(down, run[lies])
    hangs = (np.arange(strand.count) > end) & (run > on)
    rope[hangs] = hang(edge, strand.ring_at, run[-1] - on, run[hangs] - on)
    return rope, laid, turn


def spent(n, clip=None, f=0):
    """n planks after a drop, at rest: they hang from the far sill, the tails from the last plank to their rings. One picture, or picture `f` of a clip."""
    clip = clip or Clip(1, left(n))
    clip.theta[f], clip.toggle[f] = OPEN, down(1.0)
    drop, spot, last = np.array((0.0, 0.0, -1.0)), np.array((0.0, STRANDS[0].rest[0][1], STRANDS[0].rest[0][2])), 0
    run = lambda i: float(np.mean([strand.at[i] for strand in STRANDS]))
    for j, p in enumerate(left(n)):
        one, two = STRANDS[0].first[p], STRANDS[0].last[p]
        below = n - 1 - j
        pull = math.radians(1.3) / (below + 1)                                                          # the tails draw it a little to the near side
        spot = spot + np.array((0.0, -math.sin(pull), -math.cos(pull))) * (run(one) - run(last))
        lean = math.atan2(0.035, 0.185 + 0.37 * below) - pull                                           # a plank is heavy before its ropes: its lower end goes away from us
        turn = about("x", 90.0 + math.degrees(lean))
        clip.turn[f, p - 1] = turn
        clip.spot[f, p - 1] = spot - turn @ np.array((0.0, HOLE, -0.035))
        spot, last = spot + turn @ np.array((0.0, -2.0 * HOLE, 0.0)), two
    clip.carry()
    clip.sag(f)
    for k, strand in enumerate(STRANDS):
        i, a = clip.ends(f, k)[-1]
        clip.rope[f, k, i + 1:] = hang(a, strand.ring_at, strand.at[-1] - strand.at[i], strand.at[i + 1:] - strand.at[i])
    return clip


def down(v):
    """The pin on its way out: `v` 0 to 0.3: driven down on to the sill, its head level with the planks; to 0.6: it falls over on the sill, under the first plank; to 1: it rolls off it and hangs from its
    cord, head down, below the edge and out of the warden's sight."""
    foot, on = np.array((0.0, PIN_Y, PIN_FOOT)), np.array((0.105, 0.030, -0.140))
    sunk = foot + (0.0, 0.0, -0.145 * float(share(v / 0.3)))
    over, off = float(share((v - 0.3) / 0.3)), float(share((v - 0.6) / 0.4))
    lean = -90.0 * over ** 1.6 - 86.0 * float(soft(off))
    spot = sunk + (on - sunk) * float(soft(over))
    spot = spot + np.array((0.045 * float(soft(off)), 0.086 * float(soft(off / 0.45)), -0.215 * off ** 1.5))
    made = np.eye(4)
    made[:3, :3] = about("y", lean)
    made[:3, 3] = spot - made[:3, :3] @ foot
    return made


def out(t):
    """How far the pin is on that way, so many seconds after the blow."""
    return 0.3 * float(share(t / 0.030)) + 0.3 * float(share((t - 0.05) / 0.13)) + 0.4 * float(share((t - 0.18) / 0.30))


def back(t):
    """And in the haul: the last pull but one brings it up from below, the last one sets it."""
    return 1.0 - 0.4 * float(soft((t - 5.05) / 0.28)) - 0.3 * float(soft((t - 5.33) / 0.27)) - 0.3 * float(soft((t - 5.63) / 0.12))


def newest(name, turns, spots):
    """The pin, its cord and the two ropes that hold the levers are not reckoned but laid, after the ledges' turn: so they are laid anew over what is on disk."""
    clip = Clip(len(turns), [])
    m = to_matrix(turns[:, NUMBER["ledge_r"]])
    clip.theta = np.degrees(np.arctan2(m[:, 0, 2], m[:, 0, 0])) * -SIDES[1]
    clip.toggle = np.array([down((out if name.startswith("drop") else back)(f / FPS)) for f in range(len(turns))])
    new, where = clip.bones()
    for i in [NUMBER["toggle"], NUMBER["cord"]] + [NUMBER[n] for line in LINES for n in line.names]:
        turns[:, i], spots[:, i] = to_quat(new[:, i]), where[:, i]
    return turns, spots


# ------------------------------------------------------------------------------------------------ the drop
KG, STEP_S = 31.0, 1.0 / (FPS * FINE)                    # a metre of plank, old and wet; seconds of a step


def ledges(n, seconds):
    """n planks turn both ledges over: for each step the ledges' degrees and how far the planks have come down with them; and the step at which the ledges let them go."""
    load, lazy, lever, angle, speed, free, rows, fine = n * 4.21 * KG / 2.0, 0.6, 2.2, 0.0, 0.0, None, [], 8     # kg on a ledge; a ledge with its lever: kg m2; the lever's weight: kg m
    for k in range(int(seconds / STEP_S) * fine + 1):
        if k % fine == 0:
            rows.append((math.degrees(angle), -HALF * math.sin(angle)))
        dt, c, d = STEP_S / fine, math.cos(angle), math.sin(angle)
        if k * dt < 0.012:                               # the toggle first
            continue
        if free is None:                                 # the planks lie on the ledges' inner edges and press them down
            speed += (load * G * HALF * c + load * HALF * HALF * c * d * speed * speed + lever * G * d) / (lazy + load * HALF * HALF * c * c) * dt
            free = k // fine + 1 if angle >= math.radians(LETS_GO) else None
        else:
            speed += lever * G * d / lazy * dt
        angle += speed * dt
        if angle > math.radians(OPEN) and speed > 0.0:   # it strikes the beam and springs back a little
            angle, speed = math.radians(OPEN), -0.10 * speed if speed > 1.0 else 0.0
    rows = np.array(rows)
    return rows[:, 0], rows[:, 1], free


def strung(web, planks, holes, far, near, tight=0.0):
    """The links of the planks that are still in the ropes: each stiff for itself, from one to the next no farther than the rope is long."""
    web.links.clear()
    for p in planks:
        for a in range(4):
            for b in range(a):
                spots = [(s * WIDE, e * HOLE) for s in SIDES for e in (1.0, -1.0)]
                web.link(holes[p][a], holes[p][b], 0, math.dist(spots[a], spots[b]))
    for k, strand in enumerate(STRANDS):
        i, at = far[k], 0
        for p in planks:
            web.link(i, holes[p][2 * k], 1, strand.at[strand.first[p]] - strand.at[at])
            if at:                                       # their edges meet before that, and they do not fold over each other
                web.link(i, holes[p][2 * k], -1, 0.125, 0.5)
                web.link(i - 1, holes[p][2 * k], -1, 0.53, 0.3)
                web.link(i, holes[p][2 * k + 1], -1, 0.53, 0.3)
            i, at = holes[p][2 * k + 1], strand.last[p]
        web.link(i, near[k], 1, strand.at[-1] - strand.at[at])


def sill_walls(x, y, z, r, t):
    """The two sills, for the ropes' holes in the planks."""
    if z > -0.34 and y > 4.934:
        return (0.0, -1.0, 0.0), y - 4.934, (0.0, 0.0, 0.0), 0.2
    if z > -0.40 and y < 0.112:
        return (0.0, 1.0, 0.0), 0.112 - y, (0.0, 0.0, 0.0), 0.2
    return None


def falling(n, seconds=3.0, breaks=True):
    """The planks of drop_n: for each step the places of their ropes' holes {plank: (steps, 4, 3)}, the ledges' degrees, and (the step at which the lost plank breaks, its holes' speeds just before)."""
    import traps_move
    web, here, lost, chance = traps_move.Web(), left(n), ORDER[8 - n], random.Random(80 + n)
    theta, low, free = ledges(n, seconds)
    holes = {p: [web.point(seat(p) + (s * WIDE, e * HOLE, -0.035)) for s in SIDES for e in (1.0, -1.0)] for p in here}
    far, near = [web.point(strand.rest[0], 0.0, 0.0) for strand in STRANDS], [web.point(strand.ring_at, 0.0, 0.0) for strand in STRANDS]
    strung(web, here, holes, far, near)
    every = [i for four in holes.values() for i in four]
    for i in every:
        web.keep[i] = 0.9998
        web.led[i] = lambda t, spot=tuple(web.p[i]): (spot[0], spot[1], spot[2] + low[min(len(low) - 1, round(t / STEP_S))])
    web.walls.append((every, sill_walls))
    still, rows, speeds, jerks, broken = spent(n - 1), [np.array(web.p)], [], [], None
    rest = {p: [still.spot[0, p - 1] + still.turn[0, p - 1] @ np.array((s * WIDE, e * HOLE, -0.035)) for s in SIDES for e in (1.0, -1.0)] for p in left(n - 1)}
    for step in range(1, int(seconds / STEP_S) + 1):
        now = step * STEP_S
        if step == free:
            for p in here:
                shove = chance.uniform(-0.03, 0.03), chance.uniform(-0.05, 0.05)
                for i in holes[p]:
                    del web.led[i]
                    web.v[i][0] += shove[0]
                    web.v[i][2] += shove[1] + chance.uniform(-0.05, 0.05)
        firm = float(soft((now - 0.95) / 1.15))          # it swings out: ropes and planks rub, and little by little it goes to where it will hang
        for p in left(n - 1) if firm > 0.0 else ():
            for i, to in zip(holes[p], rest[p]):
                x, v = web.p[i], web.v[i]
                for c in range(3):
                    v[c] += (34.0 * firm * firm * (to[c] - x[c]) - (0.8 + 11.0 * firm) * v[c]) * STEP_S
        was = np.array([web.v[i] for i in holes[lost]])
        web.step(STEP_S, 12)
        jerks.append(float(np.linalg.norm((np.array([web.v[i] for i in holes[lost]]) - was).mean(0) + (0, 0, G * STEP_S))) / STEP_S / G)
        speeds.append(was)
        rows.append(np.array(web.p))
        if breaks and broken is None and step > free + 8 and np.mean(jerks[-6:]) > BREAK:
            broken = step - 6, np.mean(speeds[-14:-6], axis=0)
            here = [p for p in here if p != lost]
            strung(web, here, holes, far, near)
            for i in holes[lost]:
                web.free[i] = 0.0
    rows = np.array(rows)
    return {p: rows[:, four] for p, four in holes.items()}, theta, broken, np.array(jerks)


BREAK = 3.5                                              # how many times its own weight an old plank bears at its rope holes


def posed(holes):
    """Where a plank is, from the places of its four holes: (..., 3) its middle, (..., 3, 3) its turn."""
    x = unit(holes[..., 2, :] + holes[..., 3, :] - holes[..., 0, :] - holes[..., 1, :])
    y = holes[..., 0, :] + holes[..., 2, :] - holes[..., 1, :] - holes[..., 3, :]
    z = unit(np.cross(x, y))
    turn = np.stack([x, np.cross(z, x), z], -1)
    return holes.mean(-2) + 0.035 * z, turn


def plank_wall(spot, turn):
    """A plank that moves, for the light ropes: spot, turn: its place at each step."""
    speed = np.gradient(spot, STEP_S, axis=0).tolist()
    spot, along_, over_ = spot.tolist(), turn[:, :, 1].tolist(), turn[:, :, 2].tolist()

    def touch(x, y, z, r, t):
        i = min(len(spot) - 1, round(t / STEP_S))
        a, b, c = x - spot[i][0], y - spot[i][1], z - spot[i][2]
        if abs(a) + abs(b) + abs(c) > 2.6:
            return None
        u, n = along_[i], over_[i]
        side, high = a * u[0] + b * u[1] + c * u[2], a * n[0] + b * n[1] + c * n[2]
        edge, face = (0.228 if side < 0.0 else 0.246) + r - abs(side), 0.040 + r - abs(high)
        if edge <= 0.0 or face <= 0.0:
            return None
        way, deep = (n, face if high > 0.0 else -face) if face <= edge + 0.02 else (u, edge if side > 0.0 else -edge)
        sign = 1.0 if deep > 0.0 else -1.0
        return (way[0] * sign, way[1] * sign, way[2] * sign), abs(deep), speed[i], 0.35
    return touch


def near_wall(x, y, z, r, t):
    """The near sill's inner side, for the light ropes."""
    return ((0.0, 1.0, 0.0), 0.057 + r - y, (0.0, 0.0, 0.0), 0.2) if -0.40 < z < -0.18 and 0.0 < y < 0.057 + r else None


def running(n, k, planks, free, broken, seconds):
    """Rope k in drop_n: the places of its bones in each picture. planks: {plank: (spots, turns)} at each step."""
    import traps_move
    web, strand, lost = traps_move.Web(), STRANDS[k], ORDER[8 - n]
    begin, still = ready(n).rope[0, k], spent(n - 1).rope[0, k]
    who = [web.point(q, 0.015, 1.0, 0.9988) for q in begin]
    web.free[who[0]] = web.free[who[-1]] = 0.0
    for i in range(strand.count - 1):
        web.link(who[i], who[i + 1], 1, strand.at[i + 1] - strand.at[i])
    for i in range(strand.count - 2):
        web.link(who[i], who[i + 2], -1, 0.35 * (strand.at[i + 2] - strand.at[i]) + 0.01, 0.3)          # it does not fold back on itself
    paths = {}
    for i in range(1, strand.count - 1):
        p = strand.plank[i]
        if p in planks:
            spots, turns = planks[p]
            paths[i] = spots + turns @ (strand.rest[i] - seat(p))
        elif strand.run[i] > 0.0 and strand.run[i] <= strand.coil_to:                                   # the coil lies on the first plank until that falls
            paths[i] = strand.rest[i] + planks[8][0] - seat(8)
    for i, path in paths.items():
        web.led[who[i]] = lambda t, path=path: path[min(len(path) - 1, round(t / STEP_S))].tolist()
    loose = [who[i] for i in range(1, strand.count - 1) if strand.plank[i] not in planks]
    after = [i for i in left(n - 1) if i > 5] or [6]
    web.walls += [(loose, plank_wall(*planks[p])) for p in after] + [(loose, near_wall)]
    out, steps = [begin], int(seconds / STEP_S)
    for step in range(1, steps + 1):
        now = step * STEP_S
        if step == free:
            for i in paths:
                if strand.plank[i] not in planks:
                    del web.led[who[i]]
        if step == broken:
            for i in paths:
                if strand.plank[i] == lost:
                    del web.led[who[i]]
                    loose.append(who[i])
        firm = float(soft((now - 1.15) / 1.10))
        for i in range(1, strand.count - 1):
            if who[i] not in web.led:                    # the air holds a light rope back, the more the faster it goes; later it comes to rest, as the planks do
                x, v = web.p[who[i]], web.v[who[i]]
                slow = 0.13 * math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]) + 11.0 * firm
                for c in range(3):
                    v[c] += (36.0 * firm * firm * (still[i][c] - x[c]) - slow * v[c]) * STEP_S
        web.step(STEP_S, 10)
        if step % FINE == 0:
            out.append(np.array([web.p[i] for i in who]))
    out, calm = np.array(out), soft((np.arange(len(out)) / FPS - 2.2) / 0.65)[:, None, None]
    return out + (still - out) * calm


def drop(n, seconds=3.0):
    """drop_n: the clip."""
    holes, theta, (broken, speeds), _jerks = falling(n, seconds)
    free, lost, count = ledges(n, seconds)[2], ORDER[8 - n], int(seconds * FPS) + 1
    planks = {p: posed(where) for p, where in holes.items()}
    clip, still, now = Clip(count, left(n)), spent(n - 1), np.arange(count) / FPS
    calm = soft((now - 2.2) / 0.65)
    for p, (spots, turns) in planks.items():
        clip.spot[:, p - 1], clip.turn[:, p - 1] = spots[::FINE], turns[::FINE]
        if p != lost:
            clip.spot[:, p - 1] += (still.spot[0, p - 1] - clip.spot[:, p - 1]) * calm[:, None]
            clip.turn[:, p - 1] = between(clip.turn[:, p - 1], np.tile(still.turn[0, p - 1], (count, 1, 1)), calm)
    # the lost plank: three strips, thrown out of the ropes, then only their own weight
    first, chance = math.ceil(broken / FINE), random.Random(180 + n)
    after = np.maximum(0.0, now[first:] - broken * STEP_S)
    middle, turn, way = planks[lost][0][broken], planks[lost][1][broken], speeds.mean(0)
    tip = float((speeds[0] + speeds[2] - speeds[1] - speeds[3]) @ turn[:, 2]) / 2.0 / (2.0 * HOLE)      # how fast it was being tipped, about x
    spots, turns = np.empty((len(after), 3, 3)), np.empty((len(after), 3, 3, 3))
    for j, part in enumerate(PARTS):
        arm = turn @ np.array((0.0, STRIP[part], 0.0))
        kick, spin = {"far": ((chance.uniform(-0.2, 0.2), 0.35, 0.95), (tip - 6.0, chance.uniform(-0.9, 0.9), chance.uniform(-0.25, 0.25))),
                      "middle": ((chance.uniform(-0.1, 0.1), 0.0, -0.45), (tip * 0.6 + chance.uniform(-1.2, 1.2), chance.uniform(0.5, 1.0) * chance.choice((-1, 1)), chance.uniform(-0.2, 0.2))),
                      "near": ((chance.uniform(-0.2, 0.2), -0.35, 0.60), (tip + 5.0, chance.uniform(-1.3, 1.3), chance.uniform(-0.3, 0.3)))}[part]
        spin, speed = np.array(spin), way + np.cross((tip, 0.0, 0.0), arm) + kick
        spots[:, j] = middle + arm + speed * after[:, None] - (0.0, 0.0, G / 2.0) * after[:, None] ** 2
        much, axis = np.linalg.norm(spin), unit(spin)
        cross = np.array(((0.0, -axis[2], axis[1]), (axis[2], 0.0, -axis[0]), (-axis[1], axis[0], 0.0)))
        a = (much * after)[:, None, None]
        turns[:, j] = (np.eye(3) + np.sin(a) * cross + (1.0 - np.cos(a)) * cross @ cross) @ turn
        deep = int(np.argmax(spots[:, j, 2] < -13.0)) or len(after) - 8                                 # nobody sees it any more
        gone = soft(np.arange(len(after) - deep) / (len(after) - deep - 4.0))
        spots[deep:, j] += (DEEP + (0.0, STRIP[part], 0.0) - spots[deep:, j]) * gone[:, None]
        turns[deep:, j] = between(turns[deep:, j], np.tile(np.eye(3), (len(gone), 1, 1)), gone)
    clip.strips[lost], clip.here[first:, lost - 1] = (first, spots, turns), False
    for k in range(2):
        clip.rope[:, k] = running(n, k, planks, free, broken, seconds)
    clip.carry()
    clip.theta = theta[::FINE][:count].copy()
    clip.theta[-20:] = OPEN
    clip.toggle = np.array([down(out(t)) for t in now])
    print("trapdoor: drop_%d: the ledges let go after %.3f s, plank %d breaks after %.3f s; the highest plank is %.2f, %.2f, %.2f m lower after 0.1, 0.2, 0.3 s" % (
        n, free * STEP_S, lost, broken * STEP_S, *[-0.040 - max(clip.spot[f, p - 1, 2] for p in left(n)) for f in (3, 6, 9)]), flush=True)
    return clip


# ------------------------------------------------------------------------------------------------ the haul
PULLS = (1.30, 1.25, 1.15, 1.05, 0.95, 0.85, 0.40)       # how much rope each of the first seven pulls brings in, to each other
GRAB, FLOW = 0.45, 0.60                                  # metres of rope: from the ring to where the first grip takes it; from the edge to where it lies still on the pile


def pulled(t, much=PULLS):
    """How far the pulls have come after t seconds, 0 to 1: one every 0.75 s, from 0.10 to 0.50 s of it, begun and ended softly."""
    return sum(w * soft((np.asarray(t, dtype=float) - 0.75 * k - 0.10) / 0.40) for k, w in enumerate(much)) / sum(much)


def tight(t):
    """How far the slack at the empty places is drawn out: by the fifth to the seventh pull; the last one gives it back."""
    return pulled(t, (0.0, 0.0, 0.0, 0.0, 0.30, 0.40, 0.30)) * (1.0 - soft((np.asarray(t, dtype=float) - 5.35) / 0.42))


def turned(t):
    """The ledges in the haul, in degrees: the last pull draws the levers up."""
    return OPEN * (1.0 - soft((np.asarray(t, dtype=float) - 5.35) / 0.28))


def lifted(t):
    """How far the planks lie under their seats once they are drawn flat: they hang just over the ledges' edges, then these take them up."""
    return -HALF * np.sin(np.radians(np.minimum(turned(t), LETS_GO)))


def route(a, s):
    """The way of a hauled rope from a plank's hole to the edge: straight; near the edge round the head of the lever that lies in the slot."""
    grip, by = GRIP * (s, 1, 1), np.array((s * 0.975, 0.082, -0.060))
    far = np.linalg.norm(grip - a)
    middle = a + (grip - a) * max(0.3, 1.0 - np.linalg.norm(by - grip) / far)
    return np.array([a, middle + (by - middle) * float(soft((2.0 - far) / 1.4)), grip])


def edge_of(n):
    """What piece of each rope lies on the edge, in metres of the rope: when the first grip takes it, and when all is hauled."""
    out = []
    for k, strand in enumerate(STRANDS):
        p = left(n)[-1]
        a = strand.rest[strand.last[p]] + (0.0, 0.0, LOW)
        out.append((strand.at[-1] - GRAB, strand.at[strand.last[p]] + length(route(a, SIDES[k]))))
    return out


def hoisted(n, seconds=5.0):
    """The planks while they are hauled up: {plank: (steps, 4, 3)}, the places of their ropes' holes."""
    import traps_move
    web, still, planks = traps_move.Web(), spent(n), left(n)
    begin = {p: [still.spot[0, p - 1] + still.turn[0, p - 1] @ np.array((s * WIDE, e * HOLE, -0.035)) for s in SIDES for e in (1.0, -1.0)] for p in planks}
    holes = {p: [web.point(q, 0.0, 1.0, 1.0 - 9.0 * STEP_S) for q in begin[p]] for p in planks}
    far, near = [web.point(strand.rest[0], 0.0, 0.0) for strand in STRANDS], [web.point(GRIP * (s, 1, 1), 0.0, 0.0) for s in SIDES]
    strung(web, planks, holes, far, near)
    web.walls.append(([i for four in holes.values() for i in four], sill_walls))
    ropes = [link for link in web.links if link[3] == 1]
    tails, gaps, ends = [link for link in ropes if link[1] in near], [], edge_of(n)
    for link in ropes:                                   # where there is slack to draw out
        if link[1] not in near:
            a, b = [next((seat(p) + (s * WIDE, e * HOLE, -0.035 + LOW) for p in planks for (s, e), i in zip([(s, e) for s in SIDES for e in (1.0, -1.0)], holes[p]) if i == end), None) for end in link[:2]]
            a = STRANDS[far.index(link[0])].rest[0] if a is None else a
            if link[2] > np.linalg.norm(b - a) + 0.02:
                gaps.append((link, link[2], float(np.linalg.norm(b - a)) + 0.001))
    rows = [np.array(web.p)]
    for step in range(1, int(seconds / STEP_S) + 1):
        now = step * STEP_S
        for k, link in enumerate(tails):
            strand, (first, last) = STRANDS[k], ends[k]
            link[2] = first + (last - first) * float(pulled(now)) - strand.at[strand.last[planks[-1]]]
        for link, full, straight in gaps:
            link[2] = full + (straight - full) * float(tight(now))
        for four in holes.values():                      # five times as heavy as they are: so they hang still at once when a pull is over
            for i in four:
                web.v[i][2] -= 4.0 * G * STEP_S
        web.step(STEP_S, 16)
        rows.append(np.array(web.p))
    rows = np.array(rows)
    return {p: rows[:, four] for p, four in holes.items()}


def haul(n, seconds=6.0, again=False):
    """haul_n: the clip. `again`: its planks as they are on disk, only the ropes anew (no simulation: runs without Blender)."""
    count, planks = int(seconds * FPS) + 1, left(n)
    clip, still, end, now = Clip(count, planks), spent(n), ready(n), np.arange(count) / FPS
    if again:
        with np.load(KEPT / ("haul_%d.npz" % n)) as kept:
            for p in planks:
                i = NUMBER["board_%d%s" % (p, "_middle" if p in SPLIT else "")]
                clip.spot[:, p - 1], clip.turn[:, p - 1] = kept["spots"][:, i], to_matrix(kept["turns"][:, i].astype(float))
    clip.theta, clip.mix = turned(now), soft((now - 0.10) / 0.40)
    clip.toggle = np.array([down(back(t)) for t in now])
    for p, where in (hoisted(n) if not again else {}).items():
        spots, turns = posed(where[::FINE])
        spots, turns = [np.concatenate([v, np.repeat(v[-1:], count - len(v), 0)]) for v in (spots, turns)]
        soon, flat = soft((now - 0.10) / 0.45), soft((now - 4.60) / 0.40)
        spots = still.spot[0, p - 1] + (spots - still.spot[0, p - 1]) * soon[:, None]
        turns = between(np.tile(still.turn[0, p - 1], (count, 1, 1)), turns, soon)
        clip.spot[:, p - 1] = spots + (seat(p) + np.outer(lifted(now), UP) - spots) * flat[:, None]
        clip.turn[:, p - 1] = between(turns, np.tile(np.eye(3), (count, 1, 1)), flat)
    clip.carry()
    for f in range(count):
        clip.sag(f, float(tight(now[f])))
    for k, strand in enumerate(STRANDS):
        s, grip, (first, last) = SIDES[k], GRIP * (SIDES[k], 1, 1), edge_of(n)[k]
        i = strand.last[planks[-1]]
        tail, a = np.arange(i + 1, strand.count), strand.at[i + 1:]
        pile, wound, middle = strand.pile[tail], strand.wound[tail], COIL_AT * (s, 1, 1)
        lands, side = end.rope[0, k, tail], end.laid[0, k, tail]
        for f, t in enumerate(now):
            hole, edge = clip.rope[f, k, i], first + (last - first) * float(pulled(t))
            q, line = a - edge, route(hole, s)
            long, straight = edge - strand.at[i], length(line)
            if long > straight * 1.0005 and np.linalg.norm(grip - hole) > 2.0:
                x = hang(hole, grip, long, np.minimum(a - strand.at[i], long))
            else:
                x = along(line, np.minimum(a - strand.at[i], long) * straight / long)
            pull = float(soft((t % 0.75 - 0.10) / 0.40)) if t < 5.25 else 1.0
            on, much = q > 0.0, share(q / FLOW)
            x[on] = (grip + (pile - grip) * soft(much)[:, None] + UP * ((0.055 + 0.60 * pull * (1.0 - pull)) * np.sin(np.pi * much))[:, None])[on]
            w = clip.mix[f]                              # the first pull lifts the ropes' upper ends over the edge
            x = still.rope[0, k, tail] * (1.0 - w) + x * w + UP * (2.0 * w * (1.0 - w) * soft((q + 0.15) / 0.5))[:, None]
            laid, turn = wound & (q >= FLOW), about("x", 180.0)
            begin, long_ = (5.0, 0.35) if 8 in planks else (5.40, 0.45)
            u = float(soft((t - begin) / long_))
            if u > 0.0:                                  # the coil is taken up and thrown over
                home = lands + np.outer(share((strand.long - strand.run[tail]) / (strand.long - strand.coil_to)), UP) * lifted(t) if 8 in planks else lands
                turn = about("z", 0.0 if 8 in planks else -s * SIDE_TURN * u) @ about("x", 180.0 * (1.0 - u))
                there = COIL_AT * (s, 1, 1) + UP * lifted(t) if 8 in planks else SIDE_AT * (s, 1, 1)
                at = PILE_AT * (s, 1, 1) + (there - PILE_AT * (s, 1, 1)) * (u, (1.0 - math.cos(math.pi * u)) / 2.0, u) + UP * 0.28 * math.sin(math.pi * u)
                laid = side.copy()
                gather = (x - pile) * (1.0 - float(soft((t - begin) / 0.14)))
                x = x + (home - x) * u + UP * 0.10 * math.sin(math.pi * u)
                if 8 not in planks:                      # from the ring the rope went up to the pile and will hang down from the beam: between the two it swings out to the side
                    late = np.arange(len(x)) > np.flatnonzero(side)[-1]
                    x[late] += np.outer(np.minimum(strand.long - strand.run[tail][late], 0.40), (s * 0.75, 0.0, 0.0)) * math.sin(math.pi * u)
                x[laid] = (at + (strand.rest[tail] - middle) @ turn.T + gather)[laid]
            x[-1] = strand.ring_at
            clip.rope[f, k, tail], clip.laid[f, k, tail], clip.lies[f, k] = x, laid, turn
    print("trapdoor: haul_%d: %.2f m of rope come in; near the edge after 1, 2, 3, 4, 5 s the first plank's middle at y, z:" % (n, np.mean([a - b for a, b in edge_of(n)])),
          " ".join("(%.2f %.2f)" % tuple(clip.spot[30 * x, planks[-1] - 1, 1:]) for x in (1, 2, 3, 4, 5)), flush=True)
    return clip


# ------------------------------------------------------------------------------------------------ on disk
def keep(name, clip):
    """work/trapdoor/<name>.npz: the moves of all bones in each picture."""
    turns, spots = clip.bones()
    KEPT.mkdir(parents=True, exist_ok=True)
    new = KEPT / ("_new_%s.npz" % name)
    np.savez_compressed(new, turns=to_quat(turns).astype(np.float32), spots=spots.astype(np.float32))
    os.replace(new, KEPT / (name + ".npz"))
    return turns, spots


# ------------------------------------------------------------------------------------------------ the model
NAME = "trapdoor"
CLIPS = ["ready", *["drop_%d" % n for n in range(8, 3, -1)], *["haul_%d" % n for n in range(7, 2, -1)]]


def knife(rings, start=0.0, line=0.0):
    """A closed solid to cut wood with; what it cuts shows the wood's grain along x."""
    import bmesh
    import bpy
    import real_traps
    import shape
    from mathutils import Vector
    made = shape.solid([[Vector(p) for p in ring] for ring in rings])
    bmesh.ops.triangulate(made, faces=made.faces)
    bmesh.ops.recalc_face_normals(made, faces=made.faces)
    material, u0, u1, v0, v1 = real_traps.patch("deck", int(line), 4.2)
    layer = made.loops.layers.uv.new("UVMap")
    for face in made.faces:
        for loop in face.loops:
            x, _y, z = loop.vert.co
            loop[layer].uv = (min(u1, max(u0, u0 + x + 2.15 - start)), v0 + (v1 - v0) * 0.3 + z)
    mesh = bpy.data.meshes.new("knife")
    made.to_mesh(mesh)
    made.free()
    mesh.materials.append(material)
    tool = bpy.data.objects.new("knife", mesh)
    bpy.context.scene.collection.objects.link(tool)
    return tool


def relaid(item):
    """The tool that thinned the boards has pulled the photograph askew in places (a strip under the fifth plank: four times too long). Where that is more than a twentieth of a board's top or
    underside, the photograph is laid on that side anew, flat, as its good faces have it. Gives back how many square metres were askew."""
    import bmesh
    made, mended = bmesh.new(), 0.0
    made.from_mesh(item.data)
    layer = made.loops.layers.uv.active
    for up in (1.0, -1.0):
        side = [face for face in made.faces if face.normal.z * up > 0.9 and face.calc_area() > 1e-6]
        size = np.array([face.calc_area() for face in side])
        spots = [np.array([(*loop.vert.co.xy, 1.0) for loop in face.loops]) for face in side]
        marks = [np.array([loop[layer].uv[:] for loop in face.loops]) for face in side]
        maps = np.array([np.linalg.lstsq(a, b, rcond=None)[0] for a, b in zip(spots, marks)])
        pull = np.linalg.svd(maps[:, :2], compute_uv=False)                                             # how much of the photograph lies on a metre, along and across
        order = np.argsort(pull[:, 1])
        usual = pull[order[np.searchsorted(np.cumsum(size[order]), size.sum() / 2.0)], 1]
        bad = pull[:, 1] < 0.55 * usual
        if size[bad].sum() < 0.05 * size.sum():
            continue
        many = np.sqrt(np.concatenate([np.full(len(a), w) for a, w, off in zip(spots, size, bad) if not off]))[:, None]
        flat = np.linalg.lstsq(np.concatenate([a for a, off in zip(spots, bad) if not off]) * many, np.concatenate([b for b, off in zip(marks, bad) if not off]) * many, rcond=None)[0]
        for face, a in zip(side, spots):
            for loop, uv in zip(face.loops, a @ flat):
                loop[layer].uv = uv
        mended += size[bad].sum()
    made.to_mesh(item.data)
    made.free()
    return mended


def plank(item, p, chance):
    """A board of the picked trap as plank p: the ropes' four holes, in the old ones two cracks right through these, in the first one the notches for the ropes' ends."""
    import base
    import bmesh
    import bpy
    import boards
    import kit
    from mathutils import Matrix
    y0, mesh = seat(p)[1], item.data
    far = max(abs(v.co.x) for v in mesh.vertices)
    if far > 2.112:                                      # it would reach over the ledges' middle
        mesh.transform(Matrix.Diagonal((2.112 / far, 1.0, 1.0, 1.0)))
    boards.eased(item, 2.0)
    askew = relaid(item)
    if askew:
        print("trapdoor: plank %d: the photograph was askew on %.2f m2 and is laid anew on that side" % (p, askew), flush=True)
    for k, s in enumerate(SIDES):
        for x, e in zip(STRANDS[k].holes[p], (1.0, -1.0)):
            ring = lambda y, z, r: [(x + r * math.cos(math.tau * (i + 0.5) / 6), y0 + y + r * math.sin(math.tau * (i + 0.5) / 6), z) for i in range(6)]
            kit.cut(item, knife([ring(e * 0.1845, -0.105, 0.0215), ring(e * 0.1670, 0.025, 0.0215)], line=p), 0.05)
    if p == 8:
        for x in (-1.50, -WIDE, WIDE, 1.50):
            w = 0.021 + chance.uniform(0.0, 0.004)
            kit.cut(item, knife([[(x - w, 0.02, z), (x + w, 0.02, z), (x + w * 0.8, NOTCH + chance.uniform(0.0, 0.002), z), (x - w * 0.8, NOTCH + chance.uniform(0.0, 0.002), z)] for z in (-0.12, 0.03)], line=p), 0.05)
    if p in SPLIT:
        for e in (1.0, -1.0):
            rows, spots = [], sorted([(s * WIDE + chance.uniform(-0.02, 0.02), 0.004) for s in SIDES] + [(-2.25 + 4.5 * i / 10 + chance.uniform(-0.09, 0.09) * (0 < i < 10), 0.011) for i in range(11) if i not in (2, 8)])
            for x, much in spots:
                y, wide = y0 + e * 0.1755 + chance.uniform(-much, much), chance.uniform(0.0016, 0.0032)
                rows.append([(x, y - 0.0005, -0.115), (x, y + 0.0005, -0.115), (x, y + wide, 0.030), (x, y - wide, 0.030)])
            kit.cut(item, knife(rows, line=p + 3), 0.05)
    tarred(item)
    # each strip follows its own bone
    item.vertex_groups.clear()                           # the tool that thinned the board leaves one behind
    made = bmesh.new()
    made.from_mesh(mesh)
    # the last forearm of each board is limed, as kerbs and steps are whitened where one must not step wrong in the dark: two pale rows down the section's sides, seen from afar
    marks = [LIMED + chance.uniform(-0.035, 0.035) for _s in SIDES]
    for s, x in zip(SIDES, marks):
        bmesh.ops.bisect_plane(made, geom=made.verts[:] + made.edges[:] + made.faces[:], dist=1e-5, plane_co=(s * x, y0, 0.0), plane_no=(1.0, chance.uniform(-0.05, 0.05), 0.0))
    bmesh.ops.dissolve_degenerate(made, dist=4e-4, edges=made.edges[:])
    bmesh.ops.triangulate(made, faces=[f for f in made.faces if len(f.verts) > 3])
    metres = next(slot.material["metres"] for slot in item.material_slots if "pier_tarred" in slot.material.name)
    mesh.materials.append(base.use("pier_limed", metres))
    for f in made.faces:
        middle = f.calc_center_median()
        if abs(middle.x) > marks[0 if middle.x * SIDES[0] > 0.0 else 1] and "pier_tarred" in item.material_slots[f.material_index].material.name:
            f.material_index = len(mesh.materials) - 1
    layer = made.verts.layers.deform.verify()
    names = ["board_%d%s" % (p, "_" + part if part else "") for part in (PARTS if p in SPLIT else ("",))]
    for name in names:
        item.vertex_groups.new(name=name)
    pieces = kit.islands(made)
    if len(pieces) != len(names):
        raise RuntimeError("plank %d is in %d pieces, not %d" % (p, len(pieces), len(names)))
    middles = sorted(range(len(pieces)), key=lambda i: -sum((v.co if hasattr(v, "co") else v.calc_center_median()).y for v in pieces[i]) / len(pieces[i]))
    for group, i in enumerate(middles):
        for thing in pieces[i]:
            for v in (thing.verts if hasattr(thing, "verts") else (thing,)):
                v[layer].clear()
                v[layer][group] = 1.0
    made.to_mesh(mesh)
    made.free()
    mesh.validate(clean_customdata=False)
    return item


def tar():
    """work/bases/pier_tarred and rope_tarred: the pier's boards and rope (make/boards.py), black-brown from pine tar and rubbed paler where feet go. So the section that falls is told from the deck
    beside it, and on it the pale ropes and the pin's head are what one sees."""
    import look_bell
    import photo
    import surface
    for name, of, tone, keep_ in (("pier_tarred", "pier_deck", (0.112, 0.085, 0.061), 0.80), ("rope_tarred", "pier_rope", (0.105, 0.078, 0.054), 0.9), ("pier_limed", "pier_deck", (0.66, 0.635, 0.565), 0.40)):
        folder = HERE / "work" / "bases" / of / "textures"
        colour, way, arm = (photo.read(folder / (n + ".png"))[::-1] for n in ("colour", "normal", "arm"))
        colour = surface.linear(colour).astype(np.float32)
        if len(colour) > 2048:
            colour, way, arm = (a.reshape(2048, 2, 2048, 2, 3).mean((1, 3)) for a in (colour, way, arm))
        light = colour.mean(-1)
        light = light / light.mean()
        spots = np.stack([*np.meshgrid(np.arange(2048) / 2048.0, np.arange(2048) / 2048.0, indexing="xy"), np.zeros((2048, 2048))], -1).astype(np.float32)
        worn = look_bell.cloud(spots * (1.0, 6.0, 1.0), 7, (0.16, 0.05)) if of == "pier_deck" else 0.5
        if name == "pier_limed":                         # thin lime, trodden and rained off in places: there the tarred wood shows
            worn = np.clip(1.25 - 1.6 * (1.0 - share(worn * 1.6)), 0.12, 1.0)
        made = np.array(tone, np.float32) * (np.clip(light, 0.05, 2.2) ** keep_ * (0.80 + 0.40 * worn))[..., None]
        n = way * 2.0 - 1.0
        deep = np.maximum(n[..., 2], 0.25)
        look_bell.write(name, made, np.zeros((2048, 2048), np.float32), np.clip(arm[..., 1] * 0.92, 0.0, 1.0), np.zeros((2048, 2048)), 1.0, more=(-n[..., 0] / deep, -n[..., 1] / deep))


def tarred(item):
    """Its board or rope as tar has left it."""
    import base
    for slot in item.material_slots:
        name = slot.material.name.split(".")[0] if slot.material else ""
        new = {"scan_pier_deck": "pier_tarred", "scan_pier_deck__small": "pier_tarred__small", "scan_pier_rope": "rope_tarred", "scan_pier_rope__small": "rope_tarred__small"}.get(name)
        if new:
            slot.material = base.use(new, slot.material["metres"])
    return item


def follow(item, bones):
    """The bones a piece follows: one name for all of it, or for a rope a list [((name, how much), ...)] for each ring."""
    item.vertex_groups.clear()
    if isinstance(bones, str):
        item.vertex_groups.new(name=bones).add(range(len(item.data.vertices)), 1.0, "REPLACE")
        return item
    sides, groups = len(item.data.vertices) // len(bones), {}
    for k, by in enumerate(bones):
        for name, much in by:
            groups.setdefault(name, item.vertex_groups.get(name) or item.vertex_groups.new(name=name)).add(range(k * sides, (k + 1) * sides), much, "REPLACE")
    return item


def smaller(item):
    """The beams are the pier's, pressed to a third of their width, and their grain with them. The same photograph at the scale for small things: the same places of it, lines
    no nearer to each other than on the planks, and in the finish a quarter of the room."""
    import base
    import boards
    for slot in item.material_slots:
        old = slot.material
        if old is not None and old.name.split(".")[0] == "scan_pier_beam":
            slot.material = base.use("pier_beam__small", boards.ONE["beam"])
            share = slot.material["metres"] / old["metres"]
            for face in item.data.polygons:
                if face.material_index == slot.slot_index:
                    for k in face.loop_indices:
                        item.data.uv_layers.active.data[k].uv *= share


def pieces():
    """The picked trap (make/look_trapdoor.py, strung()), piece for piece, each with the bone it follows; the ropes laid anew, where the bones are. Gives back {object of the file: [pieces]}."""
    import bpy
    import look_trapdoor
    import strike_head
    import traps_move
    from mathutils import Matrix
    m = traps_move.Kept(11)
    look_trapdoor.strung(m, "ready")
    notes, out = list(m.asked), {"trapdoor": [], "pin": []}
    by = traps_move.seen_by([n for n in notes if n.kind != "board"])                                    # 0 and 1: the ledges with their levers, 2: the toggle
    chance, seen = random.Random(4), {}
    for note in notes:
        k = seen[note.kind] = seen.get(note.kind, -1) + 1
        if note.kind in ("rope", "coil", "eye") or note.by is by[2]:          # laid anew below; and the drafts' pin
            for item in note.items:
                bpy.data.objects.remove(item, do_unlink=True)
        elif note.kind == "board":
            out["plank_%d" % (8 - k)] = [plank(note.items[0], 8 - k, chance)]
        else:
            bone = {"wound": "ledge_" + "lr"[k % 2]}.get(note.kind) or ("ledge_l" if note.by is by[0] else "ledge_r" if note.by is by[1] else "base")
            out["trapdoor"] += [follow(tarred(item) if note.kind == "wound" else item, bone) for item in note.items]
    # the pin (make/strike_head.py): a pale head with its red band over the deck, a thin foot in the two eyes; it sinks 14.5 cm on to the sill when it is struck
    place = lambda z: Matrix.Translation((0.0, PIN_Y, z))
    neck = PIN_TOP - strike_head.HEAD - strike_head.WOOL
    for item in [*strike_head.peg(m.home, by=place(PIN_TOP)), strike_head.shank(m.home, [(neck + 0.006, 0.038), (neck - 0.012, 0.0265), (-0.030, 0.0250), (PIN_FOOT, 0.0190)], by=place(0.0))]:
        out["pin"].append(follow(item, "toggle"))
    rope = lambda rings, thick, sides, names: out["trapdoor"].append(follow(m.rope([tuple(q) for q, _by in rings], thick, sides=sides), [[(names(b), w) for b, w in by_] for _q, by_ in rings]))
    for k, s in enumerate(SIDES):
        strand, line = STRANDS[k], LINES[k]
        start = [(np.array((s * WIDE, 4.985, -0.046)), ((0, 1.0),)), (np.array((s * WIDE, 4.950, -0.044)), ((0, 1.0),))]      # over the far sill, where it is nailed
        rope(start + strand.rings, 0.030, 5, lambda b: strand.names[b])
        rope(strand.tail_rings, THICK, 6, lambda b: strand.names[b])
        rope(line.rings, 0.028, 6, lambda b: "ledge_" + "lr"[k] if b == "ledge" else line.names[b])
        tarred(out["trapdoor"][-1])
        # its eye, drawn long by the pull, and the thin cord that binds it
        x, y, z = 0.0, line.loop[1], line.z
        eye = [(s * NECK, y + 0.004, z), (s * 0.088, y + 0.020, z), (s * 0.045, y + 0.034, z), (0.0, y + 0.0395, z), (-s * 0.028, y + 0.028, z), (-s * 0.0395, y, z), (-s * 0.028, y - 0.028, z), (0.0, y - 0.0395, z),
               (s * 0.045, y - 0.034, z), (s * 0.088, y - 0.020, z), (s * NECK, y - 0.004, z)]
        out["trapdoor"].append(follow(tarred(m.rope(eye, 0.026, sides=6)), line.names[-1]))
        out["trapdoor"].append(follow(tarred(m.wound((s * (NECK + 0.004), y + 0.002, z), (1.0, 0.0, 0.0), (0.013, 0.017), 0.011, 3, step=0.028, sides=4)), line.names[-1]))
        for y in (4.957, 4.977):
            out["trapdoor"].append(follow(m.nail((s * WIDE + 0.004, y, -0.031), (0.0, 0.0, 1.0), 0.026, 12), "base"))
        # the rope's end: made fast to a ring in the near sill
        x, y, z = strand.ring_at
        out["trapdoor"].append(follow(m.hoop((x, 0.068, z + 0.016), (1.0, 0.0, 0.0), 0.021, 0.009, sides=8), "base"))
        out["trapdoor"].append(follow(m.nail((x, 0.0565, z + 0.030), (0.0, 1.0, 0.0), 0.034, 12), "base"))
        out["trapdoor"].append(follow(m.wound((x, y + 0.001, z + 0.052), (0.0, 0.0, 1.0), (0.009, 0.009), 0.020, 2, step=0.03), strand.names[-1]))
    out["trapdoor"].append(follow(tarred(m.rope([tuple(q) for q in CORD], 0.012, sides=4)), [[("base", 1.0)], [("cord", 1.0)], [("toggle", 1.0)]]))
    cost = {}
    for item in out["trapdoor"]:
        smaller(item)
        kind = item.name.split(".")[0]
        cost[kind] = cost.get(kind, 0) + sum(len(f.vertices) - 2 for f in item.data.polygons)
    print("trapdoor: what the pieces cost:", dict(sorted(cost.items(), key=lambda v: -v[1])), flush=True)
    return out


def skeleton(collection):
    """The bones, all along y and children of `base`: so a bone's move is the move of what follows it."""
    import bpy
    data = bpy.data.armatures.new("rig")
    rig = bpy.data.objects.new("rig", data)
    collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    for name, head in zip(BONES, HEADS):
        bone = data.edit_bones.new(name)
        bone.head, bone.tail, bone.roll = head, head + (0.0, 0.30 if name == "base" else 0.06, 0.0), 0.0
        if name != "base":
            bone.parent = data.edit_bones["base"]
    bpy.ops.object.mode_set(mode="OBJECT")
    data.display_type = "STICK"
    return rig


def thin(values, near):
    """The pictures that say something: between them a straight line is nearer than `near` to all values."""
    count, keep_, todo = len(values), {0, len(values) - 1}, [(0, len(values) - 1)]
    while todo:
        a, b = todo.pop()
        if b - a < 2:
            continue
        t = (np.arange(a + 1, b) - a)[:, None] / (b - a)
        off = np.abs(values[a + 1:b] - values[a] - (values[b] - values[a]) * t).max(1)
        k = int(off.argmax())
        if off[k] > near:
            keep_.add(a + 1 + k)
            todo += [(a, a + 1 + k), (a + 1 + k, b)]
    return np.array(sorted(keep_))


def clips():
    """{clip: [(turns: which pictures, values; places: which pictures, values), ...] for each bone}: the keys that say something."""
    out = {}
    for name in CLIPS:
        if name == "ready":
            both = [ready(n).bones() for n in range(9)]
            turns, spots = to_quat(np.concatenate([t for t, _s in both])), np.concatenate([s for _t, s in both])
        else:
            with np.load(KEPT / (name + ".npz")) as kept:
                turns, spots = newest(name, kept["turns"].astype(float), kept["spots"].astype(float))
        out[name] = []
        for b in range(len(BONES)):
            every = np.arange(len(turns))
            one, two = (every, every) if name == "ready" and (np.ptp(turns[:, b], 0).max() > 1e-6 or np.ptp(spots[:, b], 0).max() > 1e-6) else (thin(turns[:, b], 3e-4), thin(spots[:, b], 3e-4))
            out[name].append((one, turns[one, b], two, spots[two, b]))
    return out


def act(rig, moves):
    """The clips as actions, one for each, for whoever opens the .blend."""
    import bpy
    from bpy_extras import anim_utils
    rig.animation_data_create()
    for bone in rig.pose.bones:
        bone.rotation_mode = "QUATERNION"
    for name, bones in moves.items():
        action = bpy.data.actions.new(name)
        action.use_fake_user = True
        slot = action.slots.new(id_type="OBJECT", name="rig")
        bag = anim_utils.action_ensure_channelbag_for_slot(action, slot)
        for bone, head, (one, turns, two, spots) in zip(BONES, HEADS, bones):
            for path, pictures, values in (("rotation_quaternion", one, turns), ("location", two, spots - head)):
                for i in range(values.shape[1]):
                    curve = bag.fcurves.new('pose.bones["%s"].%s' % (bone, path), index=i)
                    curve.keyframe_points.add(len(pictures))
                    curve.keyframe_points.foreach_set("co", np.c_[pictures, values[:, i]].astype(np.float32).ravel())
                    curve.keyframe_points.foreach_set("interpolation", [1] * len(pictures))              # straight lines
                    curve.update()
        rig.animation_data.action, rig.animation_data.action_slot = action, slot
    rig.animation_data.action = None


def put_moves(path, moves):
    """Writes the clips into a .glb, exactly these keys, in place of the clips that are in it: Blender's own export writes every bone thirty times a second."""
    data = pathlib.Path(path).read_bytes()
    size = struct.unpack_from("<I", data, 12)[0]
    doc, binary = json.loads(data[20:20 + size]), data[20 + size + 8:]
    used, kept, views, out = set(), {}, {}, bytearray()
    for mesh in doc.get("meshes", []):
        for one in mesh["primitives"]:
            used |= {*one["attributes"].values(), *([one["indices"]] if "indices" in one else []), *[v for target in one.get("targets", []) for v in target.values()]}
    used |= {skin["inverseBindMatrices"] for skin in doc.get("skins", []) if "inverseBindMatrices" in skin}

    def view(number):
        if number not in views:
            old = dict(doc["bufferViews"][number])
            start = old.get("byteOffset", 0)
            old["byteOffset"] = len(out)
            out.extend(binary[start:start + old["byteLength"]])
            out.extend(b"\0" * (-len(out) % 4))
            views[number] = (len(views), old)
        return views[number][0]
    accessors = []
    for number in sorted(used):
        old = dict(doc["accessors"][number])
        old["bufferView"] = view(old["bufferView"])
        kept[number] = len(accessors)
        accessors.append(old)
    for image in doc.get("images", []):
        if "bufferView" in image:
            image["bufferView"] = view(image["bufferView"])
    for mesh in doc.get("meshes", []):
        for one in mesh["primitives"]:
            one["attributes"] = {key: kept[v] for key, v in one["attributes"].items()}
            if "indices" in one:
                one["indices"] = kept[one["indices"]]
            for target in one.get("targets", []):
                target.update({key: kept[v] for key, v in target.items()})
    for skin in doc.get("skins", []):
        if "inverseBindMatrices" in skin:
            skin["inverseBindMatrices"] = kept[skin["inverseBindMatrices"]]
    table = [one for _k, one in sorted(views.values(), key=lambda v: v[0])]
    node = {n.get("name"): i for i, n in enumerate(doc["nodes"])}
    times_view, values_view = {"buffer": 0, "byteOffset": 0, "byteLength": 0}, {"buffer": 0, "byteOffset": 0, "byteLength": 0}
    table += [times_view, values_view]
    times_bin, values_bin, known = bytearray(), bytearray(), {}

    def times(pictures):
        key = tuple(pictures)
        if key not in known:
            t = (np.array(pictures) / FPS).astype(np.float32)
            known[key] = len(accessors)
            accessors.append({"bufferView": len(table) - 2, "byteOffset": len(times_bin), "componentType": 5126, "count": len(t), "type": "SCALAR", "min": [float(t[0])], "max": [float(t[-1])]})
            times_bin.extend(t.tobytes())
        return known[key]

    def values(rows, kind):
        accessors.append({"bufferView": len(table) - 1, "byteOffset": len(values_bin), "componentType": 5126, "count": len(rows), "type": kind})
        values_bin.extend(rows.astype(np.float32).tobytes())
        return len(accessors) - 1
    doc["animations"] = []
    for name, bones in moves.items():
        samplers, channels = [], []
        for bone, (one, turns, two, spots) in zip(BONES, bones):
            if bone == "base":
                continue
            for target, pictures, rows, kind in (("rotation", one, unit(turns)[:, (1, 2, 3, 0)], "VEC4"), ("translation", two, spots, "VEC3")):
                if len(pictures) == 2 and np.ptp(rows, 0).max() < 1e-6:                                  # it stands still
                    rows = rows[[0, 0]]
                samplers.append({"input": times(pictures), "output": values(rows, kind), "interpolation": "LINEAR"})
                channels.append({"sampler": len(samplers) - 1, "target": {"node": node[bone], "path": target}})
        doc["animations"].append({"name": name, "samplers": samplers, "channels": channels})
    for one, piece in ((times_view, times_bin), (values_view, values_bin)):
        one["byteOffset"], one["byteLength"] = len(out), len(piece)
        out.extend(piece)
    doc["accessors"], doc["bufferViews"], doc["buffers"] = accessors, table, [{"byteLength": len(out)}]
    text = json.dumps(doc, separators=(",", ":"), ensure_ascii=False).encode()
    text += b" " * (-len(text) % 4)
    out.extend(b"\0" * (-len(out) % 4))
    whole = struct.pack("<4sII", b"glTF", 2, 28 + len(text) + len(out)) + struct.pack("<II", len(text), 0x4E4F534A) + text + struct.pack("<II", len(out), 0x004E4942) + bytes(out)
    new = pathlib.Path(path).with_name("_new_" + pathlib.Path(path).name)
    new.write_bytes(whole)
    os.replace(new, path)
    print("trapdoor: %s: %.2f MB, of that %.2f MB moves" % (path, len(whole) / 1e6, (len(times_bin) + len(values_bin)) / 1e6), flush=True)


def calm(item, degrees=5.0):
    """Corners at one spot whose light turns by less than this become one. The tool that thinned the boards left such creases: nobody sees them, but in the finish each cut a board's top into slanting pieces, and the picture became twice as large."""
    from mathutils import Vector
    mesh, limit = item.data, math.cos(math.radians(degrees))
    uv, light, at = mesh.uv_layers.active.data, [Vector(n.vector) for n in mesh.corner_normals], [[] for _v in mesh.vertices]
    for loop in mesh.loops:
        at[loop.vertex_index].append(loop.index)
    new, moved = list(light), 0.0
    for corners in at:
        groups = []
        for k in corners:
            near = [g for g in groups if any((uv[k].uv - uv[i].uv).length < 2e-5 and light[k].dot(light[i]) > limit for i in g)]
            groups = [g for g in groups if g not in near] + [[k, *(i for g in near for i in g)]]
        for g in groups:
            way = sum((light[i] for i in g), Vector()).normalized()
            for i in g:
                new[i], moved = way, max(moved, light[i].angle(way, 0.0))
    sides = {}
    for face in mesh.polygons:
        face.use_smooth = True
        ring = list(face.loop_indices)
        for a, b in zip(ring, ring[1:] + ring[:1]):
            va, vb = mesh.loops[a].vertex_index, mesh.loops[b].vertex_index
            sides.setdefault((min(va, vb), max(va, vb)), []).append((a, b) if va < vb else (b, a))
    for edge in mesh.edges:
        there = sides.get((min(edge.vertices), max(edge.vertices)), [])
        edge.use_edge_sharp = len(there) != 2 or any((new[a] - new[b]).length > 1e-6 for a, b in zip(*there))
    mesh.normals_split_custom_set(new)
    off = max(math.degrees(Vector(n.vector).angle(way, 0.0)) for n, way in zip(mesh.corner_normals, new))
    print("%s: the light of its corners moved by %.1f degrees at most; %.2f degrees off what was asked" % (item.name, math.degrees(moved), off), flush=True)


def build():
    """out/trapdoor.glb, work/trapdoor.blend with the clips in it, and the check."""
    import base
    import bpy
    import kit
    collection = kit.start(NAME, reference=False)
    made, whole = pieces(), []
    for name, items in made.items():
        cost = sum(len(f.vertices) - 2 for item in items for f in item.data.polygons)
        item = kit.join(items, name)
        base.settle(item)
        calm(item)
        for old in list(item.users_collection):
            old.objects.unlink(item)
        collection.objects.link(item)
        whole.append(item)
        print("trapdoor: %s, %d triangles" % (name, cost), flush=True)
    rig = skeleton(collection)
    for item in whole:
        change = item.modifiers.new("rig", "ARMATURE")
        change.object, item.parent = rig, rig
    path = kit.export(NAME)                              # still, in its rest pose
    lean(path)
    moves = clips()
    put_moves(path, moves)
    act(rig, moves)
    bpy.ops.wm.save_as_mainfile(filepath=str(kit.WORK / (NAME + ".blend")), copy=True)
    return kit.check(NAME)


# ------------------------------------------------------------------------------------------------ the finish
KINDS = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
SHAPES = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
DRESSED = HERE / "work" / os.environ.get("DRESSED", "scanned")


def opened(path):
    """A .glb: (what is in it, its numbers)."""
    data = pathlib.Path(path).read_bytes()
    size = struct.unpack_from("<I", data, 12)[0]
    return json.loads(data[20:20 + size]), data[20 + size + 8:]


def rows(doc, binary, number):
    """The numbers of one accessor, (count, how many each)."""
    one = doc["accessors"][number]
    view, kind, wide = doc["bufferViews"][one["bufferView"]], KINDS[one["componentType"]], SHAPES[one["type"]]
    start, size = view.get("byteOffset", 0) + one.get("byteOffset", 0), np.dtype(kind).itemsize * wide
    step = view.get("byteStride", size)
    raw = np.frombuffer(binary, np.uint8, step * (one["count"] - 1) + size, start)
    return np.lib.stride_tricks.as_strided(raw, (one["count"], size), (step, 1)).copy().view(kind).reshape(one["count"], wide)


class Written:
    """A new .glb, piece by piece."""

    def __init__(self):
        self.bin, self.views, self.accessors = bytearray(), [], []

    def raw(self, data):
        self.bin.extend(b"\0" * (-len(self.bin) % 4))
        self.views.append({"buffer": 0, "byteOffset": len(self.bin), "byteLength": len(data)})
        self.bin.extend(data)
        return len(self.views) - 1

    def rows(self, values, ends=False):
        values = np.ascontiguousarray(values)
        wide = values.shape[1] if values.ndim > 1 else 1
        one = {"bufferView": self.raw(values.tobytes()), "componentType": next(k for k, v in KINDS.items() if values.dtype == v), "count": len(values), "type": next(k for k, v in SHAPES.items() if v == wide)}
        if ends:
            one["min"], one["max"] = values.min(0).tolist(), values.max(0).tolist()
        self.accessors.append(one)
        return len(self.accessors) - 1

    def save(self, path, doc):
        self.bin.extend(b"\0" * (-len(self.bin) % 4))
        text = json.dumps({**doc, "accessors": self.accessors, "bufferViews": self.views, "buffers": [{"byteLength": len(self.bin)}]}, separators=(",", ":"), ensure_ascii=False).encode()
        text += b" " * (-len(text) % 4)
        path = pathlib.Path(path)
        file = path.with_name("_new_" + path.name)
        file.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(text) + len(self.bin)) + struct.pack("<II", len(text), 0x4E4F534A) + text + struct.pack("<II", len(self.bin), 0x004E4942) + bytes(self.bin))
        os.replace(file, path)


def lean(path):
    """The light in the closed cracks of the old boards, in a .glb. The ink draws a fold where the light turns by more than 42 degrees from one pixel to the next. A closed crack is 4 mm wide: 2 or 3 m
    away one pixel falls into it and the next does not, and it was drawn as a line of stitches. Now the upper edge of a crack's wall has the light of the top beside it, so a pixel in the crack sees
    no fold; further down the wall has its own. Only the light changes: no place, no face, no corner of the photograph."""
    doc, binary = opened(path)
    new, seen, turned = Written(), {}, 0
    keep = lambda number: seen.setdefault(number, new.rows(rows(doc, binary, number), "min" in doc["accessors"][number]))
    for node in doc["nodes"]:
        for one in doc["meshes"][node["mesh"]]["primitives"] if "mesh" in node else ():
            light = None
            if node["name"].startswith("plank_") and int(node["name"][6:]) in SPLIT:
                points, light = rows(doc, binary, one["attributes"]["POSITION"]).astype(float), rows(doc, binary, one["attributes"]["NORMAL"]).copy()
                faces = rows(doc, binary, one["indices"]).reshape(-1, 3).astype(int)
                points = np.stack([points[:, 0], -points[:, 2] - seat(int(node["name"][6:]))[1], points[:, 1]], -1)     # up is y in such a file; from the plank's middle
                way = unit(np.cross(points[faces[:, 1]] - points[faces[:, 0]], points[faces[:, 2]] - points[faces[:, 0]]))
                middle = points[faces].mean(1)
                wall = (np.abs(way[:, 1]) > 0.8) & (np.abs(np.abs(middle[:, 1]) - 0.1755) < 0.045) & (np.abs(np.abs(middle[:, 0]) - WIDE) > 0.03)      # not the ropes' holes
                place = np.unique(np.round(points, 5), axis=0, return_inverse=True)[1].reshape(-1)
                flat, says = faces[way[:, 2] > 0.95].reshape(-1), np.zeros((place.max() + 1, 3))
                np.add.at(says, place[flat], light[flat])
                mine = np.setdiff1d(faces[wall], faces[~wall])                                          # corners that only the wall has: its photograph is another one
                mine = mine[np.linalg.norm(says[place[mine]], axis=1) > 1e-6]
                light[mine] = unit(says[place[mine]])
                turned += len(mine)
            one["attributes"] = {key: new.rows(light) if key == "NORMAL" and light is not None else keep(number) for key, number in one["attributes"].items()}
            one["indices"] = keep(one["indices"])
    for skin in doc["skins"]:
        skin["inverseBindMatrices"] = keep(skin["inverseBindMatrices"])
    doc.pop("animations", None)                          # put_moves() writes them again
    new.save(path, doc)
    print("trapdoor: %s: %d corners of the closed cracks have the light of the top" % (path, turned), flush=True)


def corners():
    """What out/trapdoor.glb is made of, in one fixed order: (doc, numbers, [(the mesh, the material, {what: its rows}, faces, the number of its first corner)])."""
    doc, binary = opened(HERE / "out" / "trapdoor.glb")
    found, first = [], 0
    for node in doc["nodes"]:
        for one in doc["meshes"][node["mesh"]]["primitives"] if "mesh" in node else ():
            table = {key: rows(doc, binary, number) for key, number in one["attributes"].items()}
            found.append((node["name"], one["material"], table, rows(doc, binary, one["indices"]).reshape(-1, 3).astype(np.uint32), first))
            first += len(table["POSITION"])
    return doc, binary, found


def still():
    """work/trapdoor_a.glb, for tools/dress.py: the trap as one object that does not move. In ten pieces with bones the finish took more than the quarter of an hour that a job may have.
    The planks are taken out and pulled apart, strip from strip, and the posts' rings are lifted off the ropes: so what touches only at rest does not shade, and the wood in the cracks is painted as
    wood. Each corner carries its number."""
    doc, _binary, found = corners()
    names = [doc["nodes"][j]["name"] for j in doc["skins"][0]["joints"]]
    away = np.zeros(len(names), dtype=np.float32)        # metres down
    for k, name in enumerate(names):
        if name.startswith("board_"):
            away[k] = 1.2 + 0.6 * int(name[6]) - 0.2 * {"far": 1, "near": -1}.get(name[8:], 0)
    wide = {m["name"]: m["extras"]["metres"] for m in doc["materials"] if "metres" in m.get("extras", {})}
    number = {m["name"]: k for k, m in enumerate(doc["materials"])}
    new, parts = Written(), {}
    for mesh, material, table, faces, first in found:
        name, points, uv = doc["materials"][material]["name"], table["POSITION"].copy(), table["TEXCOORD_0"].copy()
        bones = table["JOINTS_0"][np.arange(len(points)), table["WEIGHTS_0"].argmax(1)]
        ring = (np.abs(points[:, 0]) > 2.40) & (points[:, 2] > -0.08) & (np.array(names)[bones] == "base") & (name == "scan_old_iron")      # the posts' rings: the ropes run through them, another piece in each picture
        points[:, 1] -= away[bones] + (1.0 if mesh == "pin" else 0.0) - 0.5 * ring                         # up is y in such a file
        if name == "scan_pier_deck__small" and "scan_pier_deck" in wide:              # the same places of the same photograph, twice as fine: the pin lies nearest to the eye; and one photograph less in memory
            uv[:, 0], uv[:, 1] = uv[:, 0] * wide["scan_pier_deck"] / wide[name], 1.0 - (1.0 - uv[:, 1]) * wide["scan_pier_deck"] / wide[name]
            name = "scan_pier_deck"
        count = np.arange(first, first + len(points))
        parts.setdefault(name, []).append((points, table["NORMAL"], uv, np.stack([count % 4096, count // 4096], -1) / np.float32(4096.0), faces, len(points)))
    primitives = []
    for name, pieces_ in parts.items():
        starts = np.r_[0, np.cumsum([one[5] for one in pieces_])]
        points, normals, uv, marks = (np.concatenate([one[k] for one in pieces_]).astype(np.float32) for k in range(4))
        primitives.append({"attributes": {"POSITION": new.rows(points, True), "NORMAL": new.rows(normals), "TEXCOORD_0": new.rows(uv), "TEXCOORD_1": new.rows(marks)}, "material": number[name],
                           "indices": new.rows(np.concatenate([one[4] + start for one, start in zip(pieces_, starts)]).astype(np.uint32).reshape(-1))})
    new.save(HERE / "work" / "trapdoor_a.glb", {"asset": doc["asset"], "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"name": "trapdoor_a", "mesh": 0}], "meshes": [{"name": "trapdoor_a", "primitives": primitives}],
                                                "materials": doc["materials"]})
    print("trapdoor: work/trapdoor_a.glb: one still object, %d corners, %d materials" % (sum(len(one[2]["POSITION"]) for one in found), len(parts)), flush=True)


def finished():
    """work/scanned/trapdoor.glb from the finish of trapdoor_a: each corner gets back its place, its part, its bones; then the clips. The textures get the model's name."""
    doc, binary, found = corners()
    painted, colours = opened(DRESSED / "trapdoor_a.glb")
    seen, faces, first = [], [], 0
    for node in painted["nodes"]:
        for one in painted["meshes"][node["mesh"]]["primitives"] if "mesh" in node else ():
            uv, marks = (rows(painted, colours, one["attributes"][key]) for key in ("TEXCOORD_0", "TEXCOORD_1"))
            seen.append((uv, np.rint(marks[:, 0] * 4096.0).astype(int) + 4096 * np.rint(marks[:, 1] * 4096.0).astype(int)))
            faces.append(rows(painted, colours, one["indices"]).reshape(-1, 3).astype(int) + first)
            first += len(uv)
    uv, number, faces = np.concatenate([a for a, _b in seen]), np.concatenate([b for _a, b in seen]), np.concatenate(faces)
    whole = {key: np.concatenate([one[2][key] for one in found]) for key in ("POSITION", "NORMAL", "TEXCOORD_0", "JOINTS_0", "WEIGHTS_0")}
    meshes = [one[0] for one in found]
    names = list(dict.fromkeys(meshes))
    part = np.array([names.index(name) for name in meshes])[np.searchsorted([one[4] for one in found], number, side="right") - 1]
    assert number.max() < len(whole["POSITION"]) and (part[faces] == part[faces[:, :1]]).all(), "a corner has lost its number"
    assert len(faces) == sum(len(one[3]) for one in found), "faces are missing: %d of %d" % (len(faces), sum(len(one[3]) for one in found))
    new, made = Written(), []
    for k, name in enumerate(names):
        mine = faces[part[faces[:, 0]] == k]
        used, at = np.unique(mine, return_inverse=True)
        from_ = number[used]
        made.append({"name": name, "primitives": [{"attributes": {"POSITION": new.rows(whole["POSITION"][from_], True), "NORMAL": new.rows(whole["NORMAL"][from_]), "TEXCOORD_0": new.rows(uv[used]),
                                                                  "TEXCOORD_1": new.rows(whole["TEXCOORD_0"][from_]), "JOINTS_0": new.rows(whole["JOINTS_0"][from_]), "WEIGHTS_0": new.rows(whole["WEIGHTS_0"][from_])},
                                                   "indices": new.rows(at.reshape(-1).astype(np.uint16 if len(used) < 65535 else np.uint32)), "material": 0}]})
    skins = [{**skin, "inverseBindMatrices": new.rows(rows(doc, binary, skin["inverseBindMatrices"]))} for skin in doc["skins"]]
    nodes = [{**node, "mesh": names.index(node["name"])} if "mesh" in node else node for node in doc["nodes"]]
    own = next(one["material"] for mesh in painted["meshes"] for one in mesh["primitives"])
    images = [{**{key: v for key, v in image.items() if key != "bufferView"}, "name": image["name"].replace("trapdoor_a", "trapdoor"),
               "bufferView": new.raw(colours[painted["bufferViews"][image["bufferView"]].get("byteOffset", 0):][:painted["bufferViews"][image["bufferView"]]["byteLength"]])} for image in painted["images"]]
    path, ready_ = DRESSED / "trapdoor.glb", HERE / "work" / "trapdoor" / "trapdoor.glb"                 # built aside and exchanged at once: other jobs read it
    new.save(ready_, {"asset": doc["asset"], "scene": doc.get("scene", 0), "scenes": doc["scenes"], "nodes": nodes, "skins": skins, "meshes": made, "materials": [{**painted["materials"][own], "name": "trapdoor"}],
                    "textures": painted["textures"], "samplers": painted.get("samplers", []), "images": images, **({"extensionsUsed": painted["extensionsUsed"]} if "extensionsUsed" in painted else {})})
    put_moves(ready_, clips())
    os.replace(ready_, path)
    for folder in (DRESSED, DRESSED / "half"):
        for ending in ("_colour.png", "_normal.png", "_rough.png", "_lines.exr"):
            if (folder / ("trapdoor_a" + ending)).exists():
                os.replace(folder / ("trapdoor_a" + ending), folder / ("trapdoor" + ending))
    print("trapdoor: %s: %d corners, %d faces, %d pictures" % (path, sum(len(np.unique(faces[part[faces[:, 0]] == k])) for k in range(len(names))), len(faces), len(images)), flush=True)


if __name__ == "__main__":
    for word in sys.argv[sys.argv.index("--") + 1:]:
        if word.startswith("reckon:"):
            n = int(word[7:])
            keep("drop_%d" % n, drop(n))
            keep("haul_%d" % (n - 1), haul(n - 1))
        elif word.startswith("haul:"):                   # only that half
            keep("haul_%s" % word[5:], haul(int(word[5:])))
        elif word.startswith("ropes:"):                  # its ropes again, the planks as they are kept
            keep("haul_%s" % word[6:], haul(int(word[6:]), again=True))
        elif word == "tar":
            tar()
        elif word == "build":
            sys.exit(0 if build() else 1)
        elif word.startswith("moves:"):                  # the clips again into a file that another tool has written (the finish)
            put_moves(pathlib.Path(word[6:]), clips())
        elif word == "lean":                             # only the light in the cracks again
            lean(HERE / "out" / "trapdoor.glb")
            put_moves(HERE / "out" / "trapdoor.glb", clips())
        elif word == "still":                            # before the finish: work/trapdoor_a.glb
            still()
        elif word == "finished":                         # after ../ink/dress_turn.sh trapdoor_a: work/scanned/trapdoor.glb
            finished()
