"""fx_fluid.py: a small solver for fog, smoke and dust in a box of cells, and the pictures that come out of it. make/fx.py uses it for every effect.

What it reckons is real air: it cannot be pressed together, it carries its own speed along, warm smoke rises in it and heavy dust drags it down, and it
rolls up into whirls by itself. Nothing in the pictures is drawn or made of noise; noise only says where fog comes in and where the air is poked.

    box = Box((72, 256, 256), 0.024, ends=("oo", "pp", "pp"), stuff=1)      cells up, deep, wide; metres a cell; what stands at the two ends of each way:
                                                                            "w" a wall, "o" open air, "pp" it begins again on the other side
    box.f[..., 0:3]                 the speed of the air, x y z, metres a second;  box.f[..., 3:]  what it carries
    box.step(dt, push, wind)        one step: carried along, pushed, made whole again

    seen(volume, hides)             looks through a volume from its front: how much it hides, and how much light reaches what one sees from six sides
                                    (the "six-way" pictures that games light smoke with). volume: [away from the eye, down, to the right]

How it is done: carried back along the flow and corrected (MacCormack, with limits), so that thin threads stay thin; pressure by cosine and sine sums, exact
in one go; small whirls that the cells swallow are given back (vorticity confinement, Fedkiw, Stam and Jensen 2001).
Needs numba and scipy:   uv run --no-project --with numpy --with scipy --with numba --with pillow python make/fx.py swirl
"""
import math
import os

os.environ.setdefault("NUMBA_NUM_THREADS", os.environ.get("THREADS", "4"))
import numpy as np
import scipy.fft
from numba import njit, prange

THREADS = int(os.environ["NUMBA_NUM_THREADS"])
F32 = np.float32


# ------------------------------------------------------------------------------------------------------------ carried by the air
@njit(inline="always")
def _near(x, n, round_):
    if round_:
        x -= math.floor(x / n) * n
        a = int(x)
        if a >= n:
            a -= n
            x -= n
        b = a + 1
        return a, (0 if b >= n else b), x - a
    if x < 0.0:
        x = 0.0
    if x > n - 1.001:
        x = n - 1.001
    a = int(x)
    return a, a + 1, x - a


@njit(parallel=True, fastmath=True, cache=True)
def _back(f, v, out, way, s, rz, ry, rx):
    """out = f as it was one step ago at the place the air came from; way = how many cells it came."""
    nz, ny, nx, nc = f.shape
    for k in prange(nz):
        for j in range(ny):
            for i in range(nx):
                x, y, z = i - 0.5 * s * v[k, j, i, 0], j - 0.5 * s * v[k, j, i, 1], k - 0.5 * s * v[k, j, i, 2]
                a, b, p = _near(x, nx, rx)
                c, d, q = _near(y, ny, ry)
                e, g, r = _near(z, nz, rz)
                for m in range(3):
                    way[k, j, i, m] = s * ((1 - r) * ((1 - q) * ((1 - p) * v[e, c, a, m] + p * v[e, c, b, m]) + q * ((1 - p) * v[e, d, a, m] + p * v[e, d, b, m]))
                                           + r * ((1 - q) * ((1 - p) * v[g, c, a, m] + p * v[g, c, b, m]) + q * ((1 - p) * v[g, d, a, m] + p * v[g, d, b, m])))
                a, b, p = _near(i - way[k, j, i, 0], nx, rx)
                c, d, q = _near(j - way[k, j, i, 1], ny, ry)
                e, g, r = _near(k - way[k, j, i, 2], nz, rz)
                for m in range(nc):
                    out[k, j, i, m] = ((1 - r) * ((1 - q) * ((1 - p) * f[e, c, a, m] + p * f[e, c, b, m]) + q * ((1 - p) * f[e, d, a, m] + p * f[e, d, b, m]))
                                       + r * ((1 - q) * ((1 - p) * f[g, c, a, m] + p * f[g, c, b, m]) + q * ((1 - p) * f[g, d, a, m] + p * f[g, d, b, m])))


@njit(parallel=True, fastmath=True, cache=True)
def _mend(f, there, way, out, rz, ry, rx, much):
    """Goes the same way back, sees what was lost, and gives half of it back; never more than the neighbours had."""
    nz, ny, nx, nc = f.shape
    for k in prange(nz):
        for j in range(ny):
            for i in range(nx):
                a, b, p = _near(i + way[k, j, i, 0], nx, rx)
                c, d, q = _near(j + way[k, j, i, 1], ny, ry)
                e, g, r = _near(k + way[k, j, i, 2], nz, rz)
                a2, b2, _p = _near(i - way[k, j, i, 0], nx, rx)
                c2, d2, _q = _near(j - way[k, j, i, 1], ny, ry)
                e2, g2, _r = _near(k - way[k, j, i, 2], nz, rz)
                for m in range(nc):
                    home = ((1 - r) * ((1 - q) * ((1 - p) * there[e, c, a, m] + p * there[e, c, b, m]) + q * ((1 - p) * there[e, d, a, m] + p * there[e, d, b, m]))
                            + r * ((1 - q) * ((1 - p) * there[g, c, a, m] + p * there[g, c, b, m]) + q * ((1 - p) * there[g, d, a, m] + p * there[g, d, b, m])))
                    new = there[k, j, i, m] + much * 0.5 * (f[k, j, i, m] - home)
                    s0, s1, s2, s3 = f[e2, c2, a2, m], f[e2, c2, b2, m], f[e2, d2, a2, m], f[e2, d2, b2, m]
                    s4, s5, s6, s7 = f[g2, c2, a2, m], f[g2, c2, b2, m], f[g2, d2, a2, m], f[g2, d2, b2, m]
                    low = min(min(min(s0, s1), min(s2, s3)), min(min(s4, s5), min(s6, s7)))
                    high = max(max(max(s0, s1), max(s2, s3)), max(max(s4, s5), max(s6, s7)))
                    out[k, j, i, m] = low if new < low else (high if new > high else new)


# ------------------------------------------------------------------------------------------------------------ whirls and pressure
@njit(inline="always")
def _side(n, i, round_):
    if round_:
        return (i - 1 if i > 0 else n - 1), (i + 1 if i < n - 1 else 0)
    return (i - 1 if i > 0 else 0), (i + 1 if i < n - 1 else n - 1)


@njit(parallel=True, fastmath=True, cache=True)
def _whirl(f, w, rz, ry, rx, h):
    nz, ny, nx, _nc = f.shape
    t = 0.5 / h
    for k in prange(nz):
        k0, k1 = _side(nz, k, rz)
        for j in range(ny):
            j0, j1 = _side(ny, j, ry)
            for i in range(nx):
                i0, i1 = _side(nx, i, rx)
                x = t * (f[k, j1, i, 2] - f[k, j0, i, 2] - f[k1, j, i, 1] + f[k0, j, i, 1])
                y = t * (f[k1, j, i, 0] - f[k0, j, i, 0] - f[k, j, i1, 2] + f[k, j, i0, 2])
                z = t * (f[k, j, i1, 1] - f[k, j, i0, 1] - f[k, j1, i, 0] + f[k, j0, i, 0])
                w[k, j, i, 0], w[k, j, i, 1], w[k, j, i, 2] = x, y, z
                w[k, j, i, 3] = math.sqrt(x * x + y * y + z * z)


@njit(parallel=True, fastmath=True, cache=True)
def _confine(f, w, rz, ry, rx, much):
    nz, ny, nx, _nc = f.shape
    for k in prange(nz):
        k0, k1 = _side(nz, k, rz)
        for j in range(ny):
            j0, j1 = _side(ny, j, ry)
            for i in range(nx):
                i0, i1 = _side(nx, i, rx)
                x, y, z = w[k, j, i1, 3] - w[k, j, i0, 3], w[k, j1, i, 3] - w[k, j0, i, 3], w[k1, j, i, 3] - w[k0, j, i, 3]
                n = much / (math.sqrt(x * x + y * y + z * z) + 1e-3)
                f[k, j, i, 0] += n * (y * w[k, j, i, 2] - z * w[k, j, i, 1])
                f[k, j, i, 1] += n * (z * w[k, j, i, 0] - x * w[k, j, i, 2])
                f[k, j, i, 2] += n * (x * w[k, j, i, 1] - y * w[k, j, i, 0])


@njit(parallel=True, fastmath=True, cache=True)
def _apart(f, out, ez, ey, ex):
    """How much more air leaves a cell than comes in, times the cell's size. e: 0 it begins again, 1 walls, 2 open, 3 wall below and open above, 4 the other way round."""
    nz, ny, nx, _nc = f.shape
    for k in prange(nz):
        for j in range(ny):
            for i in range(nx):
                u, v, w = f[k, j, i, 0], f[k, j, i, 1], f[k, j, i, 2]
                r = 0.5 * (u + f[k, j, i + 1, 0]) if i < nx - 1 else (0.5 * (u + f[k, j, 0, 0]) if ex == 0 else (0.0 if ex in (1, 4) else u))
                l = 0.5 * (u + f[k, j, i - 1, 0]) if i > 0 else (0.5 * (u + f[k, j, nx - 1, 0]) if ex == 0 else (0.0 if ex in (1, 3) else u))
                b = 0.5 * (v + f[k, j + 1, i, 1]) if j < ny - 1 else (0.5 * (v + f[k, 0, i, 1]) if ey == 0 else (0.0 if ey in (1, 4) else v))
                a = 0.5 * (v + f[k, j - 1, i, 1]) if j > 0 else (0.5 * (v + f[k, ny - 1, i, 1]) if ey == 0 else (0.0 if ey in (1, 3) else v))
                t = 0.5 * (w + f[k + 1, j, i, 2]) if k < nz - 1 else (0.5 * (w + f[0, j, i, 2]) if ez == 0 else (0.0 if ez in (1, 4) else w))
                o = 0.5 * (w + f[k - 1, j, i, 2]) if k > 0 else (0.5 * (w + f[nz - 1, j, i, 2]) if ez == 0 else (0.0 if ez in (1, 3) else w))
                out[k, j, i] = r - l + b - a + t - o


@njit(parallel=True, fastmath=True, cache=True)
def _less(f, p, ez, ey, ex):
    """Takes the pressure's slope away from the speed."""
    nz, ny, nx, _nc = f.shape
    for k in prange(nz):
        for j in range(ny):
            for i in range(nx):
                q = p[k, j, i]
                r = p[k, j, i + 1] - q if i < nx - 1 else (p[k, j, 0] - q if ex == 0 else (0.0 if ex in (1, 4) else -2.0 * q))
                l = q - p[k, j, i - 1] if i > 0 else (q - p[k, j, nx - 1] if ex == 0 else (0.0 if ex in (1, 3) else 2.0 * q))
                b = p[k, j + 1, i] - q if j < ny - 1 else (p[k, 0, i] - q if ey == 0 else (0.0 if ey in (1, 4) else -2.0 * q))
                a = q - p[k, j - 1, i] if j > 0 else (q - p[k, ny - 1, i] if ey == 0 else (0.0 if ey in (1, 3) else 2.0 * q))
                t = p[k + 1, j, i] - q if k < nz - 1 else (p[0, j, i] - q if ez == 0 else (0.0 if ez in (1, 4) else -2.0 * q))
                o = q - p[k - 1, j, i] if k > 0 else (q - p[nz - 1, j, i] if ez == 0 else (0.0 if ez in (1, 3) else 2.0 * q))
                f[k, j, i, 0] -= 0.5 * (r + l)
                f[k, j, i, 1] -= 0.5 * (b + a)
                f[k, j, i, 2] -= 0.5 * (t + o)


@njit(parallel=True, fastmath=True, cache=True)
def _dragged(f, u, dt, h, rz, ry, rx):
    """What a given wind u does to the air's own speed in it: where the wind changes from place to place, whirls take their strength from it."""
    nz, ny, nx, _nc = f.shape
    t = 0.5 * dt / h
    for k in prange(nz):
        k0, k1 = _side(nz, k, rz)
        for j in range(ny):
            j0, j1 = _side(ny, j, ry)
            for i in range(nx):
                i0, i1 = _side(nx, i, rx)
                x, y, z = f[k, j, i, 0], f[k, j, i, 1], f[k, j, i, 2]
                for m in range(3):
                    f[k, j, i, m] -= t * (x * (u[k, j, i1, m] - u[k, j, i0, m]) + y * (u[k, j1, i, m] - u[k, j0, i, m]) + z * (u[k1, j, i, m] - u[k0, j, i, m]))


@njit(parallel=True, fastmath=True, cache=True)
def _calm(f, out, rz, ry, rx, much):
    """Takes the zigzag from cell to cell away, which the pressure cannot see, and leaves everything wider alone (Shapiro's filter)."""
    nz, ny, nx, nc = f.shape
    for k in prange(nz):
        k0, k1 = _side(nz, k, rz)
        k2, k3 = _side(nz, k0, rz)[0], _side(nz, k1, rz)[1]
        for j in range(ny):
            j0, j1 = _side(ny, j, ry)
            j2, j3 = _side(ny, j0, ry)[0], _side(ny, j1, ry)[1]
            for i in range(nx):
                i0, i1 = _side(nx, i, rx)
                i2, i3 = _side(nx, i0, rx)[0], _side(nx, i1, rx)[1]
                for m in range(nc):
                    here = f[k, j, i, m]
                    out[k, j, i, m] = (18.0 * here + f[k2, j, i, m] + f[k3, j, i, m] + f[k, j2, i, m] + f[k, j3, i, m] + f[k, j, i2, m] + f[k, j, i3, m]
                                       - 4.0 * (f[k0, j, i, m] + f[k1, j, i, m] + f[k, j0, i, m] + f[k, j1, i, m] + f[k, j, i0, m] + f[k, j, i1, m]))
    for k in prange(nz):
        for j in range(ny):
            for i in range(nx):
                for m in range(3):
                    f[k, j, i, m] -= much * out[k, j, i, m]
                for m in range(3, nc):
                    f[k, j, i, m] = max(0.0, f[k, j, i, m] - 0.3 * much * out[k, j, i, m])


KINDS = {"pp": 0, "ww": 1, "oo": 2, "wo": 3, "ow": 4}
FORTH = {1: (scipy.fft.dct, 2), 2: (scipy.fft.dst, 2), 3: (scipy.fft.dct, 4), 4: (scipy.fft.dst, 4)}
HOME = {1: (scipy.fft.idct, 2), 2: (scipy.fft.idst, 2), 3: (scipy.fft.idct, 4), 4: (scipy.fft.idst, 4)}


class Box:
    def __init__(self, cells, metre, ends=("oo", "oo", "oo"), stuff=1, keep=1.0):
        self.cells, self.h, self.kinds = tuple(cells), metre, [KINDS[e] for e in ends]
        self.f = np.zeros((*cells, 3 + stuff), dtype=F32)
        self.g, self.b = np.zeros_like(self.f), np.zeros_like(self.f)
        self.way, self.w = np.zeros((*cells, 3), dtype=F32), np.zeros((*cells, 4), dtype=F32)
        self.keep, self.calm, self.time = keep, 1.6, 0.0
        roots, self.round = [], [axis for axis in range(3) if self.kinds[axis] == 0]
        for axis, (n, kind) in enumerate(zip(cells, self.kinds)):
            m = {0: 2.0 * np.arange(n), 1: 1.0 * np.arange(n), 2: 1.0 + np.arange(n), 3: 0.5 + np.arange(n), 4: 0.5 + np.arange(n)}[kind]
            roots.append(2.0 * np.cos(np.pi * m / n) - 2.0)
        if self.round:                                               # the last of these ways is halved by rfft
            last = self.round[-1]
            roots[last] = roots[last][:cells[last] // 2 + 1]
        total = roots[0][:, None, None] + roots[1][None, :, None] + roots[2][None, None, :]
        total[np.abs(total) < 1e-9] = np.inf                         # the even part: pressure has no level of its own
        self.inverse = (1.0 / total).astype(F32)

    def centres(self):
        """Where the cells' middles lie, in metres: z, y, x, from the middle of the box (z from its floor)."""
        nz, ny, nx = self.cells
        return ((np.arange(nz) + 0.5) * self.h).astype(F32), ((np.arange(ny) + 0.5 - ny / 2) * self.h).astype(F32), ((np.arange(nx) + 0.5 - nx / 2) * self.h).astype(F32)

    def whole(self):
        """No air is made or lost: the pressure sees to it."""
        ez, ey, ex = self.kinds
        d = np.empty(self.cells, dtype=F32)
        _apart(self.f, d, ez, ey, ex)
        if getattr(self, "swells", None) is not None:                # where air is blown in: how much, cells a step
            d -= self.swells
        for axis in range(3):
            if self.kinds[axis]:
                how, kind = FORTH[self.kinds[axis]]
                d = how(d, type=kind, axis=axis, norm="ortho", workers=THREADS, overwrite_x=True)
        if self.round:
            d = scipy.fft.rfftn(d, axes=self.round, workers=THREADS)
        d *= self.inverse
        if self.round:
            d = scipy.fft.irfftn(d, s=[self.cells[a] for a in self.round], axes=self.round, workers=THREADS)
        for axis in range(3):
            if self.kinds[axis]:
                how, kind = HOME[self.kinds[axis]]
                d = how(d, type=kind, axis=axis, norm="ortho", workers=THREADS, overwrite_x=True)
        _less(self.f, d.astype(F32, copy=False), ez, ey, ex)

    def step(self, dt, push=None, wind=None, curl=0.0):
        """push(self, dt) changes self.f as it likes: sources, weight, drag. wind: a speed of its own [z, y, x, 3] that everything rides on as well."""
        rz, ry, rx = [k == 0 for k in self.kinds]
        total = self.f[..., :3] if wind is None else self.f[..., :3] + wind
        total = np.ascontiguousarray(total)
        _back(self.f, total, self.g, self.way, F32(dt / self.h), rz, ry, rx)
        if self.keep > 0.0:
            _mend(self.f, self.g, self.way, self.b, rz, ry, rx, F32(self.keep))
            self.f, self.b = self.b, self.f
        else:
            self.f, self.g = self.g, self.f
        if wind is not None:
            _dragged(self.f, wind, F32(dt), F32(self.h), rz, ry, rx)
        if curl > 0.0:
            _whirl(self.f, self.w, rz, ry, rx, F32(self.h))
            _confine(self.f, self.w, rz, ry, rx, F32(curl * self.h * dt))
        if push is not None:
            push(self, dt)
        self.whole()
        _calm(self.f, self.g, rz, ry, rx, F32(self.calm / 48.0))
        self.time += dt


# ------------------------------------------------------------------------------------------------------------ pokes, everywhere and always the same after a while
def pokes(cells, metre, size, many, seed, flat=1.0):
    """`many` small coarse fields of pushes without a source, whirls about `size` metres wide: [many, z, y, x, 3], each repeats on its own box."""
    chance = np.random.default_rng(seed)
    nz, ny, nx = cells
    k = np.meshgrid(np.fft.fftfreq(nz, metre), np.fft.fftfreq(ny, metre), np.fft.fftfreq(nx, metre), indexing="ij")
    far = np.sqrt((k[0] * flat) ** 2 + k[1] ** 2 + k[2] ** 2) * size
    band = np.exp(-((far - 1.0) / 0.42) ** 2)
    band[0, 0, 0] = 0.0
    out = np.empty((many, nz, ny, nx, 3), dtype=F32)
    for m in range(many):
        a = [np.fft.fftn(chance.normal(size=cells)) * band for _ in range(3)]
        turn = [k[1] * a[2] - k[0] * a[1], k[0] * a[0] - k[2] * a[2], k[2] * a[1] - k[1] * a[0]]          # x, y, z of a curl: no sources
        for c in range(3):
            out[m, ..., c] = np.fft.ifftn(1j * turn[c]).real
        out[m] /= out[m].std() + 1e-9
    return out


@njit(parallel=True, fastmath=True, cache=True)
def poke(f, fields, shares, much, scale, turn, sx, sy, sz):
    """Pushes the air with a mix of such fields, laid over the box `scale` coarse cells to a cell, turned about its middle and moved. much: [z, y, x], how strongly."""
    nz, ny, nx, _nc = f.shape
    many, cz, cy, cx, _three = fields.shape
    c, s = math.cos(turn), math.sin(turn)
    for k in prange(nz):
        e, g, r = _near(k * scale + sz, cz, True)
        for j in range(ny):
            for i in range(nx):
                m0 = much[k, j, i]
                if m0 == 0.0:
                    continue
                x, y = i - 0.5 * nx, j - 0.5 * ny
                a, b, p = _near((x * c + y * s) * scale + sx, cx, True)
                d, h, q = _near((y * c - x * s) * scale + sy, cy, True)
                u = v = w = 0.0
                for m in range(many):
                    n = shares[m]
                    for z_, wz in ((e, 1 - r), (g, r)):
                        for y_, wy in ((d, 1 - q), (h, q)):
                            t = n * wz * wy
                            u += t * ((1 - p) * fields[m, z_, y_, a, 0] + p * fields[m, z_, y_, b, 0])
                            v += t * ((1 - p) * fields[m, z_, y_, a, 1] + p * fields[m, z_, y_, b, 1])
                            w += t * ((1 - p) * fields[m, z_, y_, a, 2] + p * fields[m, z_, y_, b, 2])
                f[k, j, i, 0] += m0 * (u * c - v * s)
                f[k, j, i, 1] += m0 * (u * s + v * c)
                f[k, j, i, 2] += m0 * w


# ------------------------------------------------------------------------------------------------------------ grains in the air
@njit(parallel=True, fastmath=True, cache=True)
def fly(p, v, slow, f, dt, h, down, weight, push, parts):
    """Grains fall, and the air holds them up: each needs `slow` seconds until it goes with the air. p, v: [n, 3] places (in cells: x y z) and speeds; push: what
    they do to the air, [parts, z, y, x, 3], to be added up; weight: of one grain, kg for each cubic metre of a cell, over the air's."""
    nz, ny, nx, _nc = f.shape
    push[:] = 0.0
    n = p.shape[0]
    for part in prange(parts):
        for i in range(part * n // parts, (part + 1) * n // parts):
            if p[i, 2] < 0.0:
                continue
            a, b, q = _near(p[i, 0], nx, False)
            c, d, r = _near(p[i, 1], ny, False)
            e, g, s = _near(p[i, 2], nz, False)
            k = 1.0 - math.exp(-dt / slow[i])
            for m in range(3):
                air = ((1 - s) * ((1 - r) * ((1 - q) * f[e, c, a, m] + q * f[e, c, b, m]) + r * ((1 - q) * f[e, d, a, m] + q * f[e, d, b, m]))
                       + s * ((1 - r) * ((1 - q) * f[g, c, a, m] + q * f[g, c, b, m]) + r * ((1 - q) * f[g, d, a, m] + q * f[g, d, b, m])))
                fall = -down * slow[i] if m == 2 else 0.0
                gain = (air + fall - v[i, m]) * k
                v[i, m] += gain
                back = -weight * (gain + (down * dt if m == 2 else 0.0))
                push[part, e, c, a, m] += back * (1 - s) * (1 - r) * (1 - q)
                push[part, e, c, b, m] += back * (1 - s) * (1 - r) * q
                push[part, e, d, a, m] += back * (1 - s) * r * (1 - q)
                push[part, e, d, b, m] += back * (1 - s) * r * q
                push[part, g, c, a, m] += back * s * (1 - r) * (1 - q)
                push[part, g, c, b, m] += back * s * (1 - r) * q
                push[part, g, d, a, m] += back * s * r * (1 - q)
                push[part, g, d, b, m] += back * s * r * q
            for m in range(3):
                p[i, m] += v[i, m] * dt / h


@njit(fastmath=True, cache=True)
def lay(out, p, v, much, sx, sy, sz, trail, bits):
    """Lays grains into a volume [z, y, x], each drawn out over the way it goes in `trail` seconds (cells a second in v already)."""
    nz, ny, nx = out.shape
    for i in range(p.shape[0]):
        if p[i, 2] < 0.0:
            continue
        w0 = much[i] / bits
        for b_ in range(bits):
            t = trail * ((b_ + 0.5) / bits - 0.5)
            x, y, z = (p[i, 0] + v[i, 0] * t + 0.5) * sx - 0.5, (p[i, 1] + v[i, 1] * t + 0.5) * sy - 0.5, (p[i, 2] + v[i, 2] * t + 0.5) * sz - 0.5
            if x < 0 or y < 0 or z < 0 or x > nx - 1.01 or y > ny - 1.01 or z > nz - 1.01:
                continue
            a, c, e = int(x), int(y), int(z)
            q, r, s = x - a, y - c, z - e
            for g, wg in ((e, 1 - s), (e + 1, s)):
                for d, wd in ((c, 1 - r), (c + 1, r)):
                    n = w0 * wg * wd
                    out[g, d, a] += n * (1 - q)
                    out[g, d, a + 1] += n * q


# ------------------------------------------------------------------------------------------------------------ what one sees
SHARES = np.array([0.55, 0.30, 0.15], dtype=F32)                    # light that comes straight, and light that has been thrown from grain to grain
WEAKER = np.array([1.00, 0.34, 0.09], dtype=F32)                    # that one is held up less


@njit(parallel=True, fastmath=True, cache=True)
def _depths(v, right, left, above, below):
    """How much lies between each cell and the four sides."""
    nd, nv, nu = v.shape
    for d in prange(nd):
        for j in range(nv):
            t = 0.0
            for i in range(nu):
                left[d, j, i] = t + 0.5 * v[d, j, i]
                t += v[d, j, i]
            for i in range(nu):
                right[d, j, i] = t - left[d, j, i]
        for i in range(nu):
            above[d, 0, i] = 0.5 * v[d, 0, i]
        for j in range(1, nv):
            for i in range(nu):
                above[d, j, i] = above[d, j - 1, i] + 0.5 * (v[d, j - 1, i] + v[d, j, i])
        for i in range(nu):
            below[d, nv - 1, i] = 0.5 * v[d, nv - 1, i]
        for j in range(nv - 2, -1, -1):
            for i in range(nu):
                below[d, j, i] = below[d, j + 1, i] + 0.5 * (v[d, j + 1, i] + v[d, j, i])


@njit(parallel=True, fastmath=True, cache=True)
def _look(v, right, left, above, below, speed, out, shares, weaker):
    """out: hides, right, left, above, below, front, back, moves right, moves down, how deep."""
    nd, nv, nu = v.shape
    ns = shares.shape[0]
    moving = speed.shape[0] == nd
    for j in prange(nv):
        for i in range(nu):
            whole = 0.0
            for d in range(nd):
                whole += v[d, j, i]
            lit0 = lit1 = lit2 = lit3 = lit4 = lit5 = 0.0
            mu = mv = deep = 0.0
            sum_ = 0.0
            before = 0.0
            for d in range(nd):
                here = v[d, j, i]
                if here <= 1e-7:
                    continue
                share = math.exp(-before) * (1.0 - math.exp(-here))
                middle = before + 0.5 * here
                before += here
                sum_ += share
                for m in range(ns):
                    a, b = share * shares[m], weaker[m]
                    lit0 += a * math.exp(-b * right[d, j, i])
                    lit1 += a * math.exp(-b * left[d, j, i])
                    lit2 += a * math.exp(-b * above[d, j, i])
                    lit3 += a * math.exp(-b * below[d, j, i])
                    lit4 += a * math.exp(-b * middle)
                    lit5 += a * math.exp(-b * (whole - middle))
                deep += share * (d + 0.5) / nd
                if moving:
                    mu += share * speed[d, j, i, 0]
                    mv += share * speed[d, j, i, 1]
            out[j, i, 0] = sum_
            if sum_ > 0.0:
                n = 1.0 / sum_
                out[j, i, 1], out[j, i, 2], out[j, i, 3], out[j, i, 4], out[j, i, 5], out[j, i, 6] = lit0 * n, lit1 * n, lit2 * n, lit3 * n, lit4 * n, lit5 * n
                out[j, i, 7], out[j, i, 8], out[j, i, 9] = mu * n, mv * n, deep * n


def seen(volume, hides, metre, speed=None, sides=(1.0, 1.0)):
    """volume: [away from the eye, down, right]. hides: how much of a metre of it at 1.0 is held up (per metre). speed: metres a second to the right and down
    in every cell. sides: how much wider and higher a cell is than it is deep. Gives [down, right, 10]: hides, light from right, left, above, below, front, back, moves right, moves down, how deep it lies (0 to 1)."""
    v = np.ascontiguousarray(volume, dtype=F32) * F32(hides * metre)
    four = [np.empty_like(v) for _ in range(4)]
    _depths(v, *four)
    for k, much in ((0, sides[0]), (1, sides[0]), (2, sides[1]), (3, sides[1])):
        if much != 1.0:
            four[k] *= F32(much)
    out = np.zeros((*v.shape[1:], 10), dtype=F32)
    _look(v, *four, np.zeros((1, 1, 1, 2), dtype=F32) if speed is None else np.ascontiguousarray(speed, dtype=F32), out, SHARES, WEAKER)
    return out


@njit(parallel=True, fastmath=True, cache=True)
def turned(v, angle, out):
    """A volume [z, y, x] turned about its upright middle, with soft (cubic) reading."""
    nz, ny, nx = v.shape
    c, s = math.cos(angle), math.sin(angle)
    for k in prange(nz):
        for j in range(ny):
            for i in range(nx):
                x, y = i + 0.5 - 0.5 * nx, j + 0.5 - 0.5 * ny
                u, w = x * c - y * s + 0.5 * nx - 0.5, x * s + y * c + 0.5 * ny - 0.5
                a, b = int(math.floor(u)), int(math.floor(w))
                if a < 1 or b < 1 or a > nx - 3 or b > ny - 3:
                    out[k, j, i] = 0.0
                    continue
                p, q = u - a, w - b
                total = 0.0
                for n in range(-1, 3):
                    t = abs(q - n)
                    wy = 1.5 * t * t * t - 2.5 * t * t + 1.0 if t < 1.0 else -0.5 * t * t * t + 2.5 * t * t - 4.0 * t + 2.0
                    row = 0.0
                    for m in range(-1, 3):
                        t = abs(p - m)
                        wx = 1.5 * t * t * t - 2.5 * t * t + 1.0 if t < 1.0 else -0.5 * t * t * t + 2.5 * t * t - 4.0 * t + 2.0
                        row += wx * v[k, b + n, a + m]
                    total += wy * row
                out[k, j, i] = total if total > 0.0 else 0.0


# ------------------------------------------------------------------------------------------------------------ a cloud as it stands before an eye near it, lit by a lamp near it
@njit(parallel=True, fastmath=True, cache=True)
def window(f, metre, eye, eye_high, card, wide, high, near, out, speed):
    """What an eye `eye` metres before the wall and `eye_high` over the floor sees through a window `card` metres before it, `wide` x `high`, that stands on the floor.
    f: [up, from the eye to the wall, right, 4] (speeds x y z, stuff). out: [away from the eye, down, right], the stuff; speed: the same with two, metres a second in the window.
    Nearer to the eye than near[0] nothing is taken, from near[1] on all of it."""
    nz, ny, nx, _nc = f.shape
    nd, rows, cols = out.shape
    for d in prange(nd):
        far = eye - (ny - d - 0.5) * metre
        t = min(1.0, max(0.0, (far - near[0]) / (near[1] - near[0])))
        t = t * t * (3.0 - 2.0 * t)
        if t <= 0.0:
            out[d] = 0.0
            speed[d] = 0.0
            continue
        by = far / card
        for r in range(rows):
            z = (eye_high + (high - (r + 0.5) / rows * high - eye_high) * by)
            k = z / metre - 0.5
            for c in range(cols):
                x = ((c + 0.5) / cols - 0.5) * wide * by
                i = x / metre + 0.5 * nx - 0.5
                if z < -0.5 * metre or k > nz - 1.01 or i < 0.0 or i > nx - 1.01:
                    out[d, r, c] = 0.0
                    speed[d, r, c, 0] = 0.0
                    speed[d, r, c, 1] = 0.0
                    continue
                a, e = int(i), int(max(k, 0.0))
                p, q = i - a, max(k, 0.0) - e
                w0, w1, w2, w3 = (1 - q) * (1 - p), (1 - q) * p, q * (1 - p), q * p
                got0 = w0 * f[e, d, a, 0] + w1 * f[e, d, a + 1, 0] + w2 * f[e + 1, d, a, 0] + w3 * f[e + 1, d, a + 1, 0]
                got1 = w0 * f[e, d, a, 1] + w1 * f[e, d, a + 1, 1] + w2 * f[e + 1, d, a, 1] + w3 * f[e + 1, d, a + 1, 1]
                got2 = w0 * f[e, d, a, 2] + w1 * f[e, d, a + 1, 2] + w2 * f[e + 1, d, a, 2] + w3 * f[e + 1, d, a + 1, 2]
                got3 = w0 * f[e, d, a, 3] + w1 * f[e, d, a + 1, 3] + w2 * f[e + 1, d, a, 3] + w3 * f[e + 1, d, a + 1, 3]
                rim = min(1.0, max(0.0, min(i, nx - 1 - i) / 14.0)) * min(1.0, max(0.0, (nz - 1 - k) / 10.0))      # it ends softly where the box ends
                rim *= min(1.0, z / metre + 0.5)                          # the floor cuts each slice at another height: softly, or one sees the slices
                out[d, r, c] = got3 * t * rim
                speed[d, r, c, 0] = (got0 - x / far * got1) / by
                speed[d, r, c, 1] = -(got2 - (z - eye_high) / far * got1) / by


@njit(parallel=True, fastmath=True, cache=True)
def shaded(v, metre, eye, eye_high, card, wide, high, lamp, dark, depth):
    """How much lies between each spot of such a window's volume (already times `hides` and metre) and a lamp at lamp = (right, up, metres before the eye),
    `dark` times as thick for its light as for the eye: slice by slice from the front."""
    nd, rows, cols = v.shape
    for d in range(nd):
        far = eye - (nd - d - 0.5) * metre
        if d == 0 or far - metre <= lamp[2] + 0.05:
            depth[d] = 0.5 * dark * v[d]
            continue
        by, by2 = far / card, (far - metre) / card
        go = metre / (far - lamp[2])
        for r in prange(rows):
            z = eye_high + (high - (r + 0.5) / rows * high - eye_high) * by
            for c in range(cols):
                x = ((c + 0.5) / cols - 0.5) * wide * by
                u, w = x + (lamp[0] - x) * go, z + (lamp[1] - z) * go             # one slice nearer, on the way to the lamp
                i = (u / by2 / wide + 0.5) * cols - 0.5
                j = (high - eye_high - (w - eye_high) / by2) / high * rows - 0.5
                long = dark * math.sqrt(1.0 + ((u - x) ** 2 + (w - z) ** 2) / (metre * metre))
                i, j = min(max(i, 0.0), cols - 1.01), min(max(j, 0.0), rows - 1.01)
                a, b = int(i), int(j)
                p, q = i - a, j - b
                w0, w1, w2, w3 = (1 - q) * (1 - p), (1 - q) * p, q * (1 - p), q * p
                before = w0 * depth[d - 1, b, a] + w1 * depth[d - 1, b, a + 1] + w2 * depth[d - 1, b + 1, a] + w3 * depth[d - 1, b + 1, a + 1]
                there = w0 * v[d - 1, b, a] + w1 * v[d - 1, b, a + 1] + w2 * v[d - 1, b + 1, a] + w3 * v[d - 1, b + 1, a + 1]
                depth[d, r, c] = before + 0.5 * long * (there + v[d, r, c])


@njit(parallel=True, fastmath=True, cache=True)
def reached(v, depth, shares, weaker, out):
    """How much light comes to what one sees through such a depth."""
    nd, rows, cols = v.shape
    for r in prange(rows):
        for c in range(cols):
            before = lit = sum_ = 0.0
            for d in range(nd):
                here = v[d, r, c]
                if here <= 1e-7:
                    continue
                share = math.exp(-before) * (1.0 - math.exp(-here))
                before += here
                sum_ += share
                for m in range(shares.shape[0]):
                    lit += share * shares[m] * math.exp(-weaker[m] * depth[d, r, c])
            out[r, c] = lit / sum_ if sum_ > 0.0 else 0.0


@njit(parallel=True, fastmath=True, cache=True)
def capped(f, most):
    """No air goes faster than `most` metres a second: what gives small whirls back their strength can feed itself. Gives how fast the fastest was."""
    nz = f.shape[0]
    top = np.zeros(nz, dtype=F32)
    for k in prange(nz):
        for j in range(f.shape[1]):
            for i in range(f.shape[2]):
                q = math.sqrt(f[k, j, i, 0] ** 2 + f[k, j, i, 1] ** 2 + f[k, j, i, 2] ** 2)
                if q > top[k]:
                    top[k] = q
                if q > most:
                    q = most / q
                    f[k, j, i, 0] *= q
                    f[k, j, i, 1] *= q
                    f[k, j, i, 2] *= q
    return top.max()
