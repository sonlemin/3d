"""Surfaces for the shared materials: wood with its rings, rope, iron, cloth, skin and stone, worked out for every pixel of
a picture. Needs only numpy.

make/look_finish.py takes from Blender what a surface has to know (see there); finish() paints it in one of these ways:
"plain" as the models are now: one flat colour for each material
"rich"  every material has its own surface: grain, rust, weave, worn edges, dirt where nobody wipes
"ink"   the flat colours, and black lines cut into them that follow the grain and grow thicker as the light fades
"both"  the rich surface under the ink

Every recipe works from metres on the model (u along the grain, v across it, or the model's own x, y, z), so the same
recipes can be baked into textures for the game. Details smaller than a pixel fade out, as a texture's do.
"""
import numpy as np

WARM = np.array([1.0, 0.57112, 0.21404])
AMBIENT = np.array([0.0191, 0.0191, 0.0228])
PALE = np.array([0.93, 0.95, 1.0], dtype=np.float32)


def linear(value):
    value = np.asarray(value, dtype=np.float32)
    return np.where(value <= 0.04045, value / 12.92, ((value + 0.055) / 1.055) ** 2.4).astype(np.float32)


def display(value):
    value = np.clip(value, 0.0, 1.0)
    return np.where(value <= 0.0031308, value * 12.92, 1.055 * np.maximum(value, 1e-9) ** (1.0 / 2.4) - 0.055)


def tint(code):
    return linear([int(code[k:k + 2], 16) / 255.0 for k in (1, 3, 5)])


def unit(ways):
    return ways / np.maximum(np.linalg.norm(ways, axis=-1, keepdims=True), 1e-9)


def step(low, high, value):
    t = np.clip((value - low) / (high - low), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def mix(a, b, share):
    return a + (b - a) * (share[..., None] if 0 < np.ndim(share) < max(np.ndim(a), np.ndim(b)) else share)


# ------------------------------------------------------------------------------------------------------ noise
def _times(x, factor):
    return x * np.uint32(factor) if np.ndim(x) else np.uint32((int(x) * factor) & 0xFFFFFFFF)


def _mixed(a, b, c, seed):
    h = _times(a, 374761393) + _times(b, 668265263) + (_times(c, 1440662683) if np.ndim(c) else np.uint32((int(c) * 1440662683 + seed * 2654435761) & 0xFFFFFFFF))
    if np.ndim(c):
        h = h + np.uint32((seed * 2654435761) & 0xFFFFFFFF)
    h = (h ^ (h >> np.uint32(13))) * np.uint32(1274126177)
    return ((h ^ (h >> np.uint32(16))) & np.uint32(0xFFFFFF)).astype(np.float32) * np.float32(1.0 / 0xFFFFFF)


def _cell(x):
    low = np.floor(x)
    return low.astype(np.int32).view(np.uint32), (x - low).astype(np.float32)


def chance(a, b=0, seed=0):
    """One random number, 0 to 1, for each whole number `a` (and `b`)."""
    a = np.floor(np.asarray(a, dtype=np.float32)).astype(np.int32).view(np.uint32)
    return _mixed(a, np.uint32(b), np.uint32(7), seed)


def noise(x, y, z=None, seed=0):
    """Smooth random numbers from 0 to 1, one hill to each whole number."""
    one = np.uint32(1)
    (xi, fx), (yi, fy) = _cell(np.asarray(x, dtype=np.float32)), _cell(np.asarray(y, dtype=np.float32))
    sx, sy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)

    def sheet(zi):
        low = _mixed(xi, yi, zi, seed) * (1 - sx) + _mixed(xi + one, yi, zi, seed) * sx
        high = _mixed(xi, yi + one, zi, seed) * (1 - sx) + _mixed(xi + one, yi + one, zi, seed) * sx
        return low * (1 - sy) + high * sy

    if z is None:
        return sheet(np.uint32(0))
    zi, fz = _cell(np.asarray(z, dtype=np.float32))
    sz = fz * fz * (3 - 2 * fz)
    return sheet(zi) * (1 - sz) + sheet(zi + one) * sz


def cloud(x, y, z=None, seed=0, octaves=4, rough=0.55):
    total, weight, size = 0.0, 0.0, 1.0
    for k in range(octaves):
        f = 2.03 ** k
        total = total + size * noise(x * f, y * f, None if z is None else z * f, seed + 17 * k)
        weight += size
        size *= rough
    return total / weight


def cells(x, y, z, seed=0):
    """How far the nearest of many scattered points is (one in each cell of 1)."""
    best = np.full(np.shape(x), 9.0, dtype=np.float32)
    (xi, fx), (yi, fy), (zi, fz) = _cell(x), _cell(y), _cell(z)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                i, j, k = xi + np.uint32(a & 0xFFFFFFFF), yi + np.uint32(b & 0xFFFFFFFF), zi + np.uint32(c & 0xFFFFFFFF)
                dx, dy, dz = a + _mixed(i, j, k, seed) - fx, b + _mixed(i, j, k, seed + 1) - fy, c + _mixed(i, j, k, seed + 2) - fz
                best = np.minimum(best, dx * dx + dy * dy + dz * dz)
    return np.sqrt(best)


# ------------------------------------------------------------------------------------------------------ recipes
class Spot:
    """What a recipe knows of the pixels of one material (every value is one number for each pixel)."""

    def __init__(self, passes, chosen, eye, pixel):
        take = lambda key: passes[key][chosen]
        self.u, self.v = take("uv")[:, 0], take("uv")[:, 1]
        self.local, self.place, self.normal = take("local"), take("place"), take("normal")
        self.wear, self.open, self.item = take("mask")[:, 0], take("mask")[:, 1], take("mask")[:, 2]
        self.far = np.linalg.norm(self.place - eye, axis=-1).astype(np.float32)
        self.fu, self.fv = take("fine")[:, 0], take("fine")[:, 1]      # metres to a pixel along and across the grain
        see = np.abs((self.normal * unit(eye - self.place)).sum(-1))
        self.fine = self.far * pixel / np.maximum(see, 0.12)           # metres to a pixel, any way
        self.key = np.round(self.item * 4096.0)
        self.turn = passes["turns"][self.key.astype(int)] if "turns" in passes else None   # the model's own axes, in the world's
        self.grain = passes["grain"][chosen] if "grain" in passes else None      # which way the grain runs in a photograph
        self.facing = self.normal if self.turn is None else np.einsum("nji,nj->ni", self.turn, self.normal)


def seen(size, pixel):
    """1 for a detail of `size` metres that is well larger than a pixel, 0 for one that would only flicker."""
    return np.clip((size / np.maximum(pixel, 1e-6) - 1.6) / 2.4, 0.0, 1.0)


def rings(s, u, v, knots=2, spacing=0.0072, half=0.25):
    """The grain of a sawn board: how many growth rings from the tree's heart, what lies in a knot, and its dark rim and heart."""
    r = [chance(s.key, k, 5) for k in range(6)]
    along = u + 11.0 * r[0]
    heart = 0.035 + 0.10 * r[1] + 0.055 * (noise(along * 0.45, r[1] * 9, seed=1) - 0.5) + 0.03 * (noise(along * 1.3, r[2] * 9, seed=2) - 0.5)
    aside = v - (r[2] - 0.5) * 1.1 * half + 0.022 * (noise(along * 0.9, v * 3.0, seed=3) - 0.5) + 0.0045 * (noise(along * 5.0, v * 26.0, seed=4) - 0.5)
    d = np.sqrt(aside * aside + heart * heart)
    inside, rim = np.zeros_like(d), np.zeros_like(d)
    for k in range(knots):
        ku, kv, kr = (chance(s.key, 20 + k, 6) - 0.5) * 4.4, (chance(s.key, 30 + k, 7) - 0.5) * 1.5 * half, 0.011 + 0.015 * chance(s.key, 40 + k, 8)
        q = np.sqrt(((u - ku) * 0.42) ** 2 + (v - kv) ** 2) + 0.004 * (noise(u * 40, v * 60, seed=9) - 0.5)
        push = np.exp(-(q / (2.3 * kr)) ** 2)
        d = d + np.sign(aside) * push * kr * 1.15
        core = 1.0 - step(0.75 * kr, 1.05 * kr, q)
        d = d * (1 - core) + (q * 1.7) * core
        inside = np.maximum(inside, core)
        rim = np.maximum(rim, np.maximum(np.exp(-((q - 0.92 * kr) / (0.17 * kr)) ** 2), 0.8 * np.exp(-(q / (0.24 * kr)) ** 2)))
    count = d / (spacing * (0.75 + 0.55 * r[3]))
    return count + 1.5 * noise(count * 0.42, 3.0 + s.key * 0.01, seed=10), inside, rim       # good years and bad ones


def board(s, u, v, knots=2, spacing=0.0072, half=0.25):
    """(dark late wood, fibres, cracks, dark streaks, knots, their rims, the rings' count) of a weathered board."""
    count, knot, rim = rings(s, u, v, knots, spacing, half)
    t = count - np.floor(count)
    own = 0.45 + 0.55 * chance(count, 0, 11)
    late = step(0.28, 0.90, t) * (1.0 - step(0.92, 1.0, t)) * own * seen(spacing * 1.7, s.fv)
    along = u + 7.0 * chance(s.key, 3, 12)
    fibre = 0.45 * noise(along * 8.0, v * 330.0, seed=13) * seen(0.0045, s.fv) + 0.30 * noise(along * 3.0, v * 120.0, seed=14) * seen(0.012, s.fv) + 0.45 * noise(along * 1.6, v * 42.0, seed=17) * seen(0.03, s.fv)
    split = noise(along * 1.1, (v + 0.004 * noise(along * 6, np.zeros_like(along), seed=16)) * 58.0, seed=15)
    streak = step(0.76, 0.92, split) * seen(0.009, s.fv)                                                      # dark, but not deep
    wander = v + 0.007 * noise(along * 2.2, np.zeros_like(along), seed=18) + 0.0016 * noise(along * 13.0, np.zeros_like(along), seed=19)
    level = lambda w: 2.0 * noise(along * 0.5, w * 27.0, seed=25) - 1.0
    here = level(wander)
    steep = np.abs(level(wander + 0.002) - here) / 0.002
    opened = step(0.52, 0.74, noise(along * 0.85, v * 8.0, seed=26))
    wide = np.maximum(0.0038 * opened, 1e-5)                                                                  # metres, half a split
    crack = (1.0 - step(0.40 * wide, wide, np.abs(here) / np.maximum(steep, 1.0))) * step(9.0, 22.0, steep) * (opened > 0.02)
    crack = crack * seen(0.0045, s.fv)                                                                        # thin splits that run out at both ends
    return late, fibre, crack, streak, knot, rim * seen(0.006, s.fine), count


def slopes(height, u, v, wide=0.0007):
    """How steeply height(u, v) (metres) climbs along u and across it."""
    here = height(u, v)
    return (height(u + wide, v) - here) / wide, (height(u, v + wide) - here) / wide


def wood(s, light, dark, worn, knots=2, spacing=0.0072, half=0.25, rough=0.85, tall=1.0, paint=True):
    """Weathered wood between the colours `light` (silver) and `dark` (where the damp sits); `worn`: where it is rubbed."""
    late, fibre, crack, streak, knot, rim, count = board(s, s.u, s.v, knots, spacing, half)
    smooth = 0.35 + 0.65 * step(0.36, 0.62, cloud(s.u * 0.8 + s.key * 0.7, s.v * 5.0, seed=24, octaves=3))    # some parts are walked smooth
    late = late * np.maximum(smooth, knot)
    out = {"line": count, "way": "v", "size": spacing}
    if not paint:
        return out
    patch = cloud(s.u * 0.9 + s.key, s.v * 9.0, seed=21, octaves=5, rough=0.62)
    stain = step(0.44, 0.66, patch + 0.10 * (fibre - 0.5))
    base = mix(np.broadcast_to(light, (len(s.u), 3)), dark, 0.10 + 0.74 * stain)
    base = base * (0.80 + 0.36 * chance(s.key, 9, 22))[:, None]                                       # no two boards alike
    base = base * np.clip(1.0 - 0.62 * late - 0.75 * (fibre - 0.42) - 0.42 * streak - 0.90 * crack, 0.03, 1.6)[:, None]
    base = mix(base, dark * np.array([0.95, 0.72, 0.55], dtype=np.float32) * (1.0 - 0.55 * late)[:, None], 0.62 * knot)
    base = base * (1.0 - 0.66 * rim)[:, None]
    shut = 1.0 - step(0.30, 0.97, s.open)
    base = mix(base, dark * 0.35, 0.80 * shut)                                                        # dirt where no broom comes
    rub = np.clip(s.wear * 2.3 * (0.35 + 1.1 * noise(s.u * 23, s.v * 60 + s.key, seed=23)) - 0.10, 0.0, 1.0)
    base = mix(base, worn, 0.75 * rub)

    def height(u, v):
        l, f, c, _s, k, _r, _n = board(s, u, v, knots, spacing, half)
        return tall * (-0.00090 * l - 0.00110 * f - 0.0045 * c + 0.0012 * k)
    out["slope"] = tuple(a * (0.30 + 0.55 * smooth) for a in slopes(height, s.u, s.v))
    return {**out, "base": base, "rough": np.full(len(s.u), rough, dtype=np.float32) - 0.20 * rub, "metal": 0.0}


def hewn(s, light, dark, worn, paint=True):
    """A beam: the same wood, darker, with the hollows an axe leaves."""
    out = wood(s, light, dark, worn, knots=2, spacing=0.0085, half=0.15, paint=paint)
    if paint:
        bite = lambda u, v: 0.0040 * cells(u * 8.0 + s.key, v * 13.0, np.zeros_like(u) + s.key * 0.37, seed=31) ** 1.5
        a, b = slopes(bite, s.u, s.v, 0.002)
        fade = seen(0.05, s.fine)
        out["slope"] = (out["slope"][0] + a * fade, out["slope"][1] + b * fade)
        damp = step(0.42, 0.75, cloud(s.place[:, 0] * 2.0, s.place[:, 1] * 2.0, s.place[:, 2] * 6.0, seed=32))
        out["base"] = out["base"] * (1.0 - 0.35 * damp)[:, None]
    return out


def rope(s, paint=True):
    """Three strands are in the model; here come the yarns in each strand, the fuzz and the dirt between them."""
    twist = s.v * 170.0 + s.u * 95.0
    yarn = twist + 0.5 * noise(s.u * 30, s.v * 90, seed=41)
    out = {"line": yarn, "way": "any", "size": 0.0052}
    if not paint:
        return out
    t = np.abs(yarn - np.floor(yarn) - 0.5) * 2.0
    sight = seen(0.005, s.fine)
    straw, old = tint("#d8c7a0"), tint("#8f8368")
    base = mix(np.broadcast_to(straw, (len(s.u), 3)), old, step(0.35, 0.75, cloud(s.u * 3.0 + s.key, s.v * 14.0, seed=42)))
    base = base * (1.08 - 0.72 * sight * step(0.45, 1.0, t) - 0.45 * (noise(s.u * 260, s.v * 90, seed=43) - 0.4) * seen(0.0035, s.fine))[:, None]
    groove = 1.0 - step(0.35, 0.95, s.open)
    base = mix(base, tint("#3a3022"), 0.80 * groove)
    height = lambda u, v: -0.0011 * np.abs((lambda w: w - np.floor(w) - 0.5)(v * 170.0 + u * 95.0 + 0.5 * noise(u * 30, v * 90, seed=41))) * 2.0
    a, b = slopes(height, s.u, s.v, 0.0006)
    return {**out, "base": base, "slope": (a * sight, b * sight), "rough": np.full(len(s.u), 0.95, dtype=np.float32), "metal": 0.0}


def iron(s, plain, rust=0.5, bright=0.0, scale=1.0, soot=None, paint=True):
    """Forged iron: dents of the hammer, rust where water stays, bare metal where it is rubbed."""
    x, y, z = (s.local * scale).T
    out = {"line": s.v * scale * 250.0 + 0.5 * noise(x * 30, y * 30, z * 30, seed=50), "way": "v", "size": 0.004 / scale, "apart": 7.0}
    if not paint:
        return out
    spots = cloud(x * 34.0, y * 34.0, z * 34.0, seed=51, octaves=5, rough=0.62)
    wet = np.clip(0.62 - s.open, 0.0, 1.0)
    rusty = step(0.60 - 0.26 * rust, 0.74 - 0.22 * rust, spots + 0.55 * wet - 0.30 * s.wear) * min(1.0, rust * 1.6)
    crust = noise(x * 420, y * 420, z * 420, seed=52)
    base = np.broadcast_to(plain, (len(x), 3)) * (0.78 + 0.45 * cloud(x * 60, y * 60, z * 60, seed=53))[:, None]
    brown = mix(np.broadcast_to(tint("#7d4522"), (len(x), 3)), tint("#3c2115"), step(0.3, 0.8, noise(x * 90, y * 90, z * 90, seed=54)))
    brown = brown * (0.75 + 0.5 * crust * seen(0.0024 / scale, s.fine))[:, None]
    base = mix(base, brown, 0.85 * rusty)
    bare = np.clip(bright + s.wear * 2.6 * (0.30 + 1.1 * noise(x * 70, y * 70, z * 70, seed=55)) - 0.16, 0.0, 1.0) * (1.0 - 0.75 * rusty)
    base = mix(base, tint("#a9a49b"), 0.85 * bare)
    if soot is not None:
        base = base * (1.0 - 0.80 * soot)[:, None]
    dent = lambda a, b, c: 0.0016 / scale * np.minimum(cells(a * 62, b * 62, c * 62, seed=56), 0.8) + 0.00022 / scale * noise(a * 420, b * 420, c * 420, seed=52) * rusty
    out["solid"] = _around(dent, x, y, z, 0.0012, scale)
    scratch = step(0.90, 0.97, noise(x * 25 + z * 300, y * 330 - z * 110, z * 25, seed=57)) * seen(0.003 / scale, s.fine) * bare
    base = base * (1.0 + 0.45 * scratch)[:, None]
    return {**out, "base": base, "rough": np.clip(0.52 + 0.42 * rusty - 0.20 * bare, 0.25, 1.0), "metal": 0.75 * (1.0 - rusty)}


def _around(height, x, y, z, wide, scale=1.0):
    """The slope of a height given in the model's own axes: how it climbs along x, y and z."""
    here = height(x, y, z)
    return np.stack([(height(x + wide, y, z) - here), (height(x, y + wide, z) - here), (height(x, y, z + wide) - here)], -1) / wide * scale


def _patches(s, size=0.30, few=0.42):
    """Where a piece has been sewn on: (1 on the piece, 1 on a stitch, 1 on its edge, a number for each piece)."""
    x, y, z = s.local.T
    front = np.abs(s.facing[:, 1]) >= np.abs(s.facing[:, 0])
    a, b = np.where(front, x, y + 7.3) / size + 0.31, z / size + 0.17
    i, j = np.floor(a), np.floor(b)
    key = i * 57.0 + j * 131.0 + np.where(front, 0.0, 977.0)
    p = [chance(key, k, 101) for k in range(6)]
    tilt = (p[0] - 0.5) * 0.7
    da, db = (a - i - 0.38 - 0.24 * p[1]) * size, (b - j - 0.38 - 0.24 * p[2]) * size
    da, db = da * np.cos(tilt) + db * np.sin(tilt), db * np.cos(tilt) - da * np.sin(tilt)
    wide, high = size * (0.13 + 0.10 * p[3]), size * (0.15 + 0.12 * p[4])
    rag = 0.004 * (noise(da * 90, db * 90, seed=102) - 0.5)
    inner = np.minimum(wide - np.abs(da), high - np.abs(db)) + rag           # metres from the edge, inside it
    there = (p[5] < few).astype(np.float32)
    along = np.where(wide - np.abs(da) < high - np.abs(db), db, da)
    beat = along / 0.021 + 0.35 * noise(along * 60, inner * 20, seed=103)
    stitch = (np.abs(inner - 0.002) < 0.0050 + 0.0030 * chance(np.round(beat) + key, 0, 104)) & (np.abs(beat - np.round(beat)) < 0.12)
    return there * (inner > 0), there * stitch, there * (np.abs(inner) < 0.0022), p[4]


STATUE = False                                                  # dress.py sets it: this figure brings a statue's own folds


def cloth(s, plain, worn, thread=0.0042, rubbed=1.0, sewn=True, paint=True, damp=1.0):
    """Heavy woven stuff: threads both ways, pieces sewn on, dirt that has run down, a rubbed edge."""
    x, y, z = s.local.T
    sway = 0.05 * (noise(x * 5, y * 5, z * 3, seed=60) - 0.5)
    out = {"line": (z + 0.22 * x + 0.10 * y + sway) / 0.0115, "way": "any", "size": 0.0115}
    if not paint:
        return out
    u, v = s.u, s.v
    sight, rough_sight = seen(thread, s.fine), seen(0.011, s.fine)
    weave = np.sin(2 * np.pi * u / thread) * np.sin(2 * np.pi * v / thread)
    run = cloud(x * 15.0, y * 15.0, z * 1.5, seed=61)
    blot = cloud(x * 5.0, y * 5.0, z * 2.6, seed=62, octaves=5, rough=0.62)
    base = np.broadcast_to(plain, (len(x), 3)) * (0.70 + 0.62 * run)[:, None]
    if damp >= 1.0:
        base = base * (1.0 - 0.36 * step(0.54, 0.62, blot))[:, None]                                # old damp, with an edge
        base = base * (1.0 - 0.22 * (step(0.515, 0.54, blot) * (1.0 - step(0.54, 0.565, blot))))[:, None]
    else:                                                       # only a soft cloud: spots with an edge look like a cow's hide
        base = base * (1.0 - damp * step(0.40, 0.74, blot))[:, None]
    yarn = 0.55 * noise(v * 210, u * 9.0, seed=69) + 0.45 * noise(u * 210, v * 9.0, seed=59)
    bold = 1.0 if damp >= 1.0 else 0.22                         # on a statue's cloth the photograph gives the threads: stripes both ways became a plaid
    base = base * (1.0 + 0.85 * bold * (yarn - 0.5) * rough_sight + 0.20 * weave * sight)[:, None]
    wale = noise(v * 62, u * 1.8, seed=58)
    base = base * (1.0 - 0.34 * bold * step(0.52, 0.80, wale) * seen(0.03, s.fine))[:, None]
    high = 0.0
    if sewn:
        piece, stitch, edge, shade = _patches(s)
        near = seen(0.008, s.fine)
        base = base * (1.0 + piece * np.where(shade > 0.5, 0.42, -0.38))[:, None]
        base = mix(base, plain * 0.20, 0.75 * edge * near)
        base = mix(base, worn * 0.95, 0.85 * stitch * near)
        high = piece * 0.002
    low = 1.0 - step(0.02, 0.75, s.place[:, 2])
    base = base * (1.0 - 0.55 * low * (0.35 + 0.9 * run))[:, None]
    fold = 1.0 - step(0.30, 0.96, s.open)
    base = base * (1.0 - 0.75 * fold)[:, None]
    rub = np.clip(s.wear * 1.9 * rubbed * (0.30 + 1.2 * noise(x * 40, y * 40, z * 40, seed=66)) - 0.10, 0.0, 1.0)
    base = mix(base, worn, 0.65 * rub)
    crease = lambda a, b, c: 0.0085 * np.abs(cloud(a * 13 + b * 4, b * 13 - a * 4, c * 3.0, seed=67, octaves=4) - 0.5) * 2.0
    out["solid"] = _around(crease, x, y, z, 0.004) * 0.9
    return {**out, "base": base, "rough": np.full(len(x), 0.96, dtype=np.float32), "metal": 0.0}


def skin(s, plain, dark, vein, scale=1.0, paint=True):
    """Skin: blotches, veins under it, dirt in the folds."""
    x, y, z = (s.local * scale).T
    out = {"line": (z + 0.35 * x + 0.30 * y) / 0.0070 + 0.7 * noise(x * 22, y * 22, z * 22, seed=70), "way": "any", "size": 0.0070 / scale, "ink": 0.0 if scale > 1.0 else 0.8}
    if not paint:
        return out
    blotch = cloud(x * 26, y * 26, z * 26, seed=71)
    thread = np.abs(cloud(x * 17, y * 17, z * 11, seed=72, octaves=3) - 0.5) * 2.0
    base = np.broadcast_to(plain, (len(x), 3)) * (0.74 + 0.48 * blotch)[:, None]
    base = mix(base, vein, (0.24 if STATUE else 0.55) * (1.0 - step(0.015, 0.075, thread)) * seen(0.006 / scale, s.fine))
    fold = 1.0 - step(0.25, 0.92, s.open)
    base = mix(base, dark, 0.75 * fold)
    pore = lambda a, b, c: 0.0011 / scale * cloud(a * 130, b * 130, c * 130, seed=73, octaves=2) + 0.0030 / scale * np.abs(cloud(a * 17, b * 17, c * 11, seed=72, octaves=3) - 0.5)
    out["solid"] = _around(pore, x, y, z, 0.0016, scale) * 0.55
    return {**out, "base": base, "rough": np.full(len(x), 0.62, dtype=np.float32), "metal": 0.0}


def stone(s, plain, paint=True):
    x, y, z = s.local.T
    out = {"line": (z + 0.30 * x + 0.35 * y) / 0.016 + noise(x * 6, y * 6, z * 6, seed=80), "way": "any", "size": 0.016}
    if not paint:
        return out
    base = np.broadcast_to(plain, (len(x), 3)) * (0.55 + 0.95 * cloud(x * 7, y * 7, z * 7, seed=81, octaves=5))[:, None]
    base = mix(base, plain * 1.9, np.clip(s.wear * 1.8 - 0.1, 0, 1) * 0.6)
    chip = lambda a, b, c: 0.010 * cloud(a * 16, b * 16, c * 16, seed=82, octaves=4)
    out["solid"] = _around(chip, x, y, z, 0.004) * 0.8
    return {**out, "base": base, "rough": np.full(len(x), 0.9, dtype=np.float32), "metal": 0.0}


def block(s, plain, stain, worn, paint=True):
    """Cut stone, walked on or rained on: patches, pits, hair cracks, dark runs, edges rubbed pale."""
    x, y, z = s.local.T
    out = {"line": (z + 0.30 * x + 0.35 * y) / 0.018 + 1.4 * noise(x * 4, y * 4, z * 4, seed=83), "way": "any", "size": 0.018}
    if not paint:
        return out
    patch = cloud(x * 3.1, y * 3.1, z * 3.1, seed=84, octaves=5, rough=0.6)
    grain = lambda a, b, c: cloud(a * 31, b * 31, c * 31, seed=85, octaves=4, rough=0.65)
    hole = lambda a, b, c: step(0.60, 0.82, noise(a * 85, b * 85, c * 85, seed=87))
    pitted = step(0.42, 0.66, cloud(x * 5.3, y * 5.3, z * 5.3, seed=89, octaves=3)) * seen(0.010, s.fine)
    fine = grain(x, y, z)
    base = np.broadcast_to(plain, (len(x), 3)) * (0.40 + 0.62 * patch + 0.55 * fine)[:, None]
    base = mix(base, stain, 0.68 * step(0.48, 0.70, cloud(x * 2.2, y * 2.2, z * 0.8, seed=86, octaves=5) + 0.12 * (fine - 0.5)))
    split = np.abs(cloud(x * 2.3, y * 2.3, z * 2.3, seed=88, octaves=5, rough=0.62) - 0.5)
    crack = (1.0 - step(0.0025, 0.0110, split)) * step(0.50, 0.62, noise(x * 1.7, y * 1.7, z * 1.7, seed=93)) * seen(0.010, s.fine)
    base = base * (1.0 - 0.50 * hole(x, y, z) * pitted - 0.85 * crack)[:, None]
    base = mix(base, stain * 0.45, 0.80 * (1.0 - step(0.30, 0.97, s.open)))
    rub = np.clip(s.wear * 2.1 * (0.30 + 1.1 * noise(x * 24, y * 24, z * 24, seed=94)) - 0.10, 0.0, 1.0)
    base = mix(base, worn, 0.70 * rub)
    height = lambda a, b, c: 0.0050 * grain(a, b, c) - 0.0022 * hole(a, b, c)
    out["solid"] = _around(height, x, y, z, 0.0022) * (0.35 + 0.65 * pitted)[:, None]
    return {**out, "base": base, "rough": np.full(len(x), 0.92, dtype=np.float32) - 0.20 * rub, "metal": 0.0}


def plaster(s, plain, stain, under, paint=True):
    """Lime plaster on a house wall: trowelled, stained by rain, and fallen off here and there, so that the wall shows."""
    u, v = s.u, s.v
    out = {"line": (v + 0.16 * u) / 0.024 + 1.2 * noise(u * 3.0, v * 3.0, seed=120), "way": "any", "size": 0.024, "ink": 0.75}
    if not paint:
        return out
    trowel = cloud(u * 5.0 + s.key, v * 9.0, seed=121, octaves=4)
    run = cloud(u * 7.0 + s.key, v * 0.7, seed=122, octaves=4)
    base = np.broadcast_to(plain, (len(u), 3)) * (0.66 + 0.60 * trowel)[:, None]
    base = mix(base, stain, 0.60 * step(0.46, 0.74, run))
    gone = cloud(u * 1.6 + s.key * 0.7, v * 1.6, seed=123, octaves=5, rough=0.60)
    bare = step(0.600, 0.612, gone)
    rim = step(0.575, 0.600, gone) * (1.0 - bare)
    courses = v / 0.085
    brick = u / 0.21 + 0.5 * (np.floor(courses) % 2)
    joint = np.maximum(step(0.40, 0.47, np.abs(courses - np.floor(courses) - 0.5)), step(0.44, 0.48, np.abs(brick - np.floor(brick) - 0.5)))
    wall = under[None, :] * (0.70 + 0.65 * chance(np.floor(brick) + 57.0 * np.floor(courses), 0, 124))[:, None] * (1.0 - 0.62 * joint)[:, None]
    base = mix(base, wall, bare)
    base = base * (1.0 + 0.22 * rim)[:, None]
    split = np.abs(cloud(u * 1.9 + s.key, v * 1.9, seed=125, octaves=5) - 0.5)
    base = base * (1.0 - 0.75 * (1.0 - step(0.002, 0.009, split)) * (1.0 - bare) * step(0.5, 0.6, noise(u * 0.9, v * 0.9, seed=126)))[:, None]
    base = mix(base, stain * 0.40, 0.78 * (1.0 - step(0.30, 0.96, s.open)))

    def height(a, b):
        return 0.0030 * cloud(a * 5.0 + s.key, b * 9.0, seed=121, octaves=4) - 0.0100 * step(0.600, 0.612, cloud(a * 1.6 + s.key * 0.7, b * 1.6, seed=123, octaves=5, rough=0.60))
    out["slope"] = slopes(height, u, v, 0.004)
    return {**out, "base": base, "rough": np.full(len(u), 0.95, dtype=np.float32), "metal": 0.0}


def shingles(s, plain, dark, worn, row=0.21, paint=True):
    """Split shingles in rows (rows lie across v), each its own tint, dark where the next one covers it."""
    u, v = s.u + 0.013 * noise(s.v * 9.0, s.u * 2.0, seed=130), s.v
    out = {"line": v / (row / 4.0) + 0.25 * noise(u * 6.0, v * 6.0, seed=131), "way": "any", "size": row / 4.0}
    if not paint:
        return out
    rows = v / row
    level = np.floor(rows)
    across = u / 0.15 + 7.3 * chance(level, 1, 132)
    one = np.floor(across) + 131.0 * level
    down = rows - level + 0.10 * (chance(one, 2, 133) - 0.5)
    gap = step(0.43, 0.49, np.abs(across - np.floor(across) - 0.5))
    grain = 0.55 * noise(u * 160.0, v * 5.0, seed=134) + 0.45 * noise(u * 55.0, v * 2.0, seed=135)
    base = np.broadcast_to(plain, (len(u), 3)) * (0.55 + 0.80 * chance(one, 3, 136))[:, None] * (0.62 + 0.72 * grain)[:, None]
    base = mix(base, dark, 0.85 * step(0.72, 0.99, down))
    base = mix(base, worn, 0.45 * (1.0 - step(0.02, 0.16, down)) * grain)
    base = base * (1.0 - 0.80 * gap)[:, None]
    base = mix(base, dark * 0.5, 0.70 * (1.0 - step(0.30, 0.96, s.open)))
    height = lambda a, b: 0.016 * (1.0 - (b / row - np.floor(b / row))) - 0.004 * step(0.43, 0.49, np.abs(a / 0.15 + 7.3 * chance(np.floor(b / row), 1, 132) - np.floor(a / 0.15 + 7.3 * chance(np.floor(b / row), 1, 132)) - 0.5))
    out["slope"] = tuple(np.clip(x, -0.6, 0.6) for x in slopes(height, u, v, 0.005))
    return {**out, "base": base, "rough": np.full(len(u), 0.93, dtype=np.float32), "metal": 0.0}


def slates(s, plain, dust, paint=True):
    """A writing slate: scratched, and gray where chalk has been wiped away."""
    x, y, z = s.local.T
    out = {"line": (z + 0.42 * x + 0.2 * y) / 0.011 + 0.4 * noise(x * 9, y * 9, z * 9, seed=140), "way": "any", "size": 0.011, "ink": 0.6}
    if not paint:
        return out
    base = np.broadcast_to(plain, (len(x), 3)) * (0.75 + 0.55 * cloud(x * 9, y * 9, z * 9, seed=141, octaves=5))[:, None]
    wiped = cloud(x * 3.0 + z * 1.2, y * 3.0, z * 6.5 - x * 2.0, seed=142, octaves=5, rough=0.62)
    base = mix(base, dust, 0.10 * step(0.44, 0.72, wiped) * (0.6 + 0.8 * noise(x * 60, y * 60, z * 420, seed=143)))
    scratch = step(0.90, 0.97, noise(x * 9 + z * 210, y * 40, z * 90 - x * 140, seed=144)) * seen(0.004, s.fine)
    base = base * (1.0 + 0.9 * scratch)[:, None]
    base = mix(base, plain * 0.5, 0.7 * (1.0 - step(0.30, 0.96, s.open)))
    base = mix(base, plain * 3.4, np.clip(s.wear * 1.8 - 0.12, 0.0, 1.0) * 0.6)
    layer = lambda a, b, c: 0.0030 * cloud(a * 11, b * 11, c * 11, seed=145, octaves=4)
    out["solid"] = _around(layer, x, y, z, 0.002) * 0.7
    return {**out, "base": base, "rough": np.full(len(x), 0.66, dtype=np.float32), "metal": 0.0}


def powder(s, plain, paint=True):
    """Chalk, and whatever has no surface of its own yet: one colour, a little uneven."""
    x, y, z = s.local.T
    out = {"line": (z + 0.4 * x + 0.3 * y) / 0.012, "way": "any", "size": 0.012, "ink": 0.0}
    if not paint:
        return out
    grain = 0.5 * noise(x * 260, y * 260, z * 260, seed=150) * seen(0.004, s.fine) + 0.5 * cloud(x * 60, y * 60, z * 60, seed=151, octaves=3)
    base = np.broadcast_to(plain, (len(x), 3)) * (0.62 + 0.62 * grain)[:, None]
    return {**out, "base": base, "rough": np.full(len(x), 0.95, dtype=np.float32), "metal": 0.0}


def recipe(name, s, paint, soot=None):
    """What a material looks like at these spots: painted, and under a scan of the real thing where there is one (tools/photo.py)."""
    import photo
    if name in photo.SCANS:                                     # a piece of a base model (tools/base.py)
        return photo.scanned(name, s, paint)
    made = painted(name, s, paint, soot)
    return None if made is None else photo.over(name, s, made, paint)


def painted(name, s, paint, soot=None):
    if name == "wood_deck":
        return wood(s, tint("#c3bdaf"), tint("#8a745a"), tint("#ded6c4"), paint=paint)
    if name == "wood_beam":
        return hewn(s, tint("#6a625a"), tint("#3f3227"), tint("#8f8474"), paint=paint)
    if name == "wood_tool":
        return wood(s, tint("#80603f"), tint("#4f3620"), tint("#a9825a"), knots=0, spacing=0.0030, half=0.02, rough=0.55, tall=0.35, paint=paint)
    if name == "rope":
        return rope(s, paint)
    if name == "iron":
        return iron(s, tint("#4b4a4b"), rust=0.55, paint=paint)
    if name == "iron_bright":
        return iron(s, tint("#8c8a88"), rust=0.10, bright=0.62, paint=paint)
    if name == "lantern_iron":
        return iron(s, tint("#4a4039"), rust=0.42, soot=soot, paint=paint)
    if name == "leather":
        return cloth(s, tint("#5a3d29"), tint("#8d6a49"), thread=0.0018, rubbed=0.45, sewn=False, paint=paint)
    if name == "warden_cloth":
        return cloth(s, tint("#5e4933"), tint("#8a7152"), thread=0.0026, sewn=False, paint=paint)
    if name == "warden_skin":
        return skin(s, tint("#d9c1a2"), tint("#6e4a35"), tint("#b08f7c"), scale=2.0, paint=paint)
    if name == "dead_skin":
        return skin(s, tint("#c9c9c9"), tint("#3c3c3e"), tint("#7f7f86"), paint=paint)
    if name in ("dead_cloth", "dead_dark", "dead_linen"):
        plain, worn = {"dead_cloth": ("#757575", "#a8a8a8"), "dead_dark": ("#404040", "#6b6b6b"), "dead_linen": ("#a6a6a6", "#c9c9c9")}[name]
        return cloth(s, tint(plain), tint(worn), sewn=name == "dead_cloth" and not STATUE, paint=paint, damp=0.22 if STATUE else 1.0)
    if name in ("stone_dark", "stone_pier"):
        return stone(s, tint("#1f1f1f"), paint)
    if name in ("stone_landing", "stone_path"):
        return block(s, tint("#a39d92"), tint("#55493b"), tint("#c4beb0"), paint)
    if name == "stone_break":
        return block(s, tint("#8b8478"), tint("#4d453a"), tint("#a8a192"), paint)
    if name == "stone_dust":
        return block(s, tint("#b2ada3"), tint("#6b6255"), tint("#cdc8bc"), paint)
    if name == "stone_gate":
        return block(s, tint("#5b5852"), tint("#2a2620"), tint("#837d73"), paint)
    if name == "town_wall":
        return plaster(s, tint("#6d6250"), tint("#372e25"), tint("#4a3a30"), paint)
    if name == "town_dark":
        return plaster(s, tint("#0d0d0f"), tint("#070708"), tint("#0a0a0b"), paint)
    if name == "town_roof":
        return shingles(s, tint("#30302f"), tint("#0c0c0e"), tint("#53514d"), paint=paint)
    if name == "town_stone":
        return block(s, tint("#6e675c"), tint("#332d26"), tint("#8c8578"), paint)
    if name == "town_shingle":
        return shingles(s, tint("#5e5142"), tint("#1d1813"), tint("#7d6f5d"), paint=paint)
    if name == "wood_board":
        return wood(s, tint("#443a31"), tint("#1f1814"), tint("#6e6153"), spacing=0.0080, paint=paint)
    if name == "wood_new":
        return wood(s, tint("#d2bd92"), tint("#a88a5c"), tint("#e6d6b2"), knots=0, spacing=0.0050, half=0.06, rough=0.8, tall=0.4, paint=paint)
    if name == "slate":
        return slates(s, tint("#17171a"), tint("#b9b6ac"), paint)
    if name == "chalk":
        return powder(s, tint("#ebe8db"), paint)
    if name == "bell_metal":
        return iron(s, tint("#6e5c3c"), rust=0.15, bright=0.25, paint=paint)
    if name == "ally_dark":
        return cloth(s, tint("#1a1a1c"), tint("#29292c"), thread=0.0030, sewn=False, paint=paint)
    return None


# ------------------------------------------------------------------------------------------------------ light
def lamp(p, normal, rough, metal, base, eye, at, reach, energy, decay):
    """Godot's omni light on a rough surface: (what is scattered, what shines), for each point, for light of strength 1."""
    way = np.asarray(at, dtype=np.float32) - p
    far = np.maximum(np.linalg.norm(way, axis=-1), 1e-4)
    way = way / far[..., None]
    see = unit(eye - p)
    half = unit(way + see)
    n_l, n_v, l_h, n_h = (np.clip((a * b).sum(-1), 0.0, 1.0) for a, b in ((normal, way), (normal, see), (way, half), (normal, half)))
    n_v = np.maximum(n_v, 1e-3)
    ninety = 2.0 * l_h * l_h * rough - 0.5
    burley = (1.0 + ninety * (1.0 - n_v) ** 5) * (1.0 + ninety * (1.0 - n_l) ** 5)
    fall = np.clip(1.0 - (far / reach) ** 4, 0.0, 1.0) ** 2 * far ** -decay
    a = np.maximum(rough * rough, 0.03)
    d = a * a / np.maximum(np.pi * ((n_h * n_h) * (a * a - 1.0) + 1.0) ** 2, 1e-6)
    v = 0.5 / np.maximum(n_l * (n_v * (1 - a) + a) + n_v * (n_l * (1 - a) + a), 1e-4)
    f0 = 0.04 * (1.0 - metal) + base.max(-1) * metal
    f = f0 + (1.0 - f0) * (1.0 - l_h) ** 5
    scatter = n_l * burley * fall * energy
    return scatter, np.minimum(d * v * f * n_l * fall * energy * 0.5 * np.pi, 4.0)


def lights(p, normal, rough, metal, base, eye, lamps, floor):
    """The colour of each point under `lamps` [(place, reach, energy, decay)] and the even light `floor`."""
    out = base * floor * (1.0 - 0.5 * metal)[..., None]
    bright = np.zeros(len(p), dtype=np.float32)
    for at, reach, energy, decay in lamps:
        scatter, shine = lamp(p, normal, rough, metal, base, eye, at, reach, energy, decay)
        out = out + base * (scatter * (1.0 - 0.55 * metal))[..., None] * WARM + shine[..., None] * WARM * (0.6 + 0.4 * base / np.maximum(base.max(-1, keepdims=True), 1e-4))
        bright += scatter + 0.8 * shine
    return out, bright


# ------------------------------------------------------------------------------------------------------ the whole picture
def ways(passes):
    """For each pixel: metres to a pixel along u and v, and which way v runs on the surface."""
    uv, place = passes["uv"], passes["place"]
    du, dv = np.gradient(uv[..., 0]), np.gradient(uv[..., 1])
    passes["fine"] = np.stack([np.hypot(*du), np.hypot(*dv)], -1).astype(np.float32)
    dp = np.gradient(place, axis=(0, 1))
    over = du[1] * dv[0] - du[0] * dv[1]
    across = (dp[0] * du[1][..., None] - dp[1] * du[0][..., None]) * np.sign(over)[..., None]
    guess = np.cross(passes["normal"], passes["tangent"])
    passes["across"] = (guess * np.where((guess * across).sum(-1, keepdims=True) < 0, -1.0, 1.0)).astype(np.float32)


def outlines(passes, eye, wide):
    """(where the outline of a nearer thing lies on what is behind it, `wide` pixels; where a sharp corner runs)."""
    depth = np.where(passes["hit"], np.linalg.norm(passes["place"] - eye, axis=-1), 1e3).astype(np.float32)
    least = depth
    for _k in range(wide):
        near = least.copy()
        for axis in (0, 1):
            lead, tail = [slice(None)] * 2, [slice(None)] * 2
            lead[axis], tail[axis] = slice(None, -1), slice(1, None)
            lead, tail = tuple(lead), tuple(tail)
            near[lead] = np.minimum(near[lead], least[tail])
            near[tail] = np.minimum(near[tail], least[lead])
        least = near
    behind = depth > 1.012 * least + 0.006 * wide
    fold = np.zeros(depth.shape, dtype=bool)
    for axis in (0, 1):
        lead, tail = [slice(None)] * 2, [slice(None)] * 2
        lead[axis], tail[axis] = slice(None, -1), slice(1, None)
        lead, tail = tuple(lead), tuple(tail)
        fold[lead] |= ((passes["normal"][lead] * passes["normal"][tail]).sum(-1) < 0.74) & passes["hit"][lead] & passes["hit"][tail] & (np.abs(depth[lead] - depth[tail]) < 0.035 * least[lead])
    return behind, fold


def grow(mask, times):
    for _k in range(times):
        wide = mask.copy()
        wide[1:] |= mask[:-1]; wide[:-1] |= mask[1:]; wide[:, 1:] |= mask[:, :-1]; wide[:, :-1] |= mask[:, 1:]
        mask = wide
    return mask


def finish(passes, style, colours, eye, lamps, floor, pixel, soot=None, per=2):
    """The linear picture. `colours`: {material: its linear colour}; `pixel`: the angle of one pixel; `per`: how many of
    them, side by side, make one pixel of the finished picture (lines are measured in those)."""
    eye, hit = np.asarray(eye, dtype=np.float32), passes["hit"]
    if "fine" not in passes:
        ways(passes)
    out = np.zeros(hit.shape + (3,), dtype=np.float32)
    tone, black = np.zeros(hit.shape, dtype=np.float32), np.zeros(hit.shape, dtype=bool)
    rich, ink = style in ("rich", "both"), style in ("ink", "both")
    flat = passes["colour"]
    left = hit.copy()
    for name, value in colours.items():
        glow = {"flame": 2.0, "seam_glow": 2.0, "window_lit": 2.0}.get(name, 0.0)
        chosen = hit & (np.abs(flat - (np.asarray(value) + glow)).max(-1) < 2e-4)
        if not chosen.any():
            continue
        left &= ~chosen
        if glow:
            out[chosen] = value
            tone[chosen] = 1.0
            continue
        s = Spot(passes, chosen, eye, pixel)
        made = recipe(name, s, rich, soot[chosen] if soot is not None else None) if (rich or ink) else None
        base = np.broadcast_to(np.asarray(value, dtype=np.float32), (len(s.u), 3))
        normal, rough, metal = s.normal, np.ones(len(s.u), dtype=np.float32), np.zeros(len(s.u), dtype=np.float32)
        shut = np.ones(len(s.u), dtype=np.float32)
        if rich and made is not None:
            base, rough, metal = made["base"], made["rough"], metal + made["metal"]
            if "slope" in made:
                a, b = (np.clip(x, -1.2, 1.2) for x in made["slope"])
                normal = unit(normal - passes["tangent"][chosen] * a[:, None] - passes["across"][chosen] * b[:, None])
            if "solid" in made:
                way = np.clip(made["solid"], -1.2, 1.2)
                way = way if s.turn is None else np.einsum("nij,nj->ni", s.turn, way)
                normal = unit(normal - (way - normal * (way * normal).sum(-1, keepdims=True)))
            shut = 0.25 + 0.75 * np.clip(s.open, 0, 1) ** 1.3
        seen_, bright = lights(s.place, normal, rough, metal, base, eye, lamps, floor)
        if through := (name == "oil"):
            bright = np.maximum(bright, 0.35)
            seen_ = base * (floor + 0.55 * WARM)
        seen_ = seen_ * shut[:, None]
        if style != "plain" and name.startswith("dead"):                  # the dead are colourless, also by lantern light
            seen_ = seen_.max(-1, keepdims=True) * PALE
        tone[chosen] = display(seen_.max(-1))
        if ink and made is not None:
            falls = display((floor + bright[:, None] * WARM).max(-1) * (0.35 + 0.65 * shut))
            field = np.full(hit.shape, np.nan, dtype=np.float32)
            field[chosen] = made["line"]
            steep = np.zeros(hit.shape, dtype=np.float32)
            for axis in (0, 1):
                ahead = np.abs(np.diff(field, axis=axis))
                lead, tail = [slice(None)] * 2, [slice(None)] * 2
                lead[axis], tail[axis] = slice(None, -1), slice(1, None)
                one, two = np.full(hit.shape, np.nan, dtype=np.float32), np.full(hit.shape, np.nan, dtype=np.float32)
                one[tuple(lead)], two[tuple(tail)] = ahead, ahead
                steep += np.nan_to_num(np.fmin(one, two)) ** 2
            seen_, dark = _inked(s, made, seen_, base, style, falls, name.startswith("dead"), per, np.sqrt(steep[chosen]))
            black[chosen] = dark
        out[chosen] = seen_
    if left.any():
        s = Spot(passes, left, eye, pixel)
        out[left], _b = lights(s.place, s.normal, np.ones(len(s.u), dtype=np.float32), np.zeros(len(s.u), dtype=np.float32), flat[left], eye, lamps, floor)
    if ink:
        behind, fold = outlines(passes, eye, 2 * per - 1)
        glowing = (flat.max(-1) > 1.5) & hit
        lit = tone > 0.05
        out[black] = 0.0016
        out[grow(fold & lit, 1) & hit & ~glowing] = 0.0014
        out[behind & hit & ~glowing] = 0.0010
    return out


def _inked(s, made, seen_, base, style, light, pale, per, steep):
    """Cuts lines into the lit colour: (the flat colour that is left between them, where the ink is). `light`: how much
    falls on each point (0 to 1, as the eye takes it); `pale`: the dead; `steep`: lines to a pixel. A line is never thicker
    than made["thick"] pixels: broader ones look like a missing plank."""
    body = display(base.max(-1))
    grain = noise(s.u * 7.0, s.v * 95.0 + s.key, seed=92) if made["way"] == "v" else noise(s.local[:, 0] * 38, s.local[:, 1] * 38, s.local[:, 2] * 38, seed=92)
    tone = np.clip(light * (0.62 + 0.42 * body), 0.0, 1.0) + 0.075 * (grain - 0.5)
    pixel = s.fv if made["way"] == "v" else s.fine
    wide = made["size"] / np.maximum(pixel, 1e-6)                     # pixels from line to line, as the surface lies
    level = np.clip(np.log2(np.maximum(made.get("apart", 8.0) * per / np.maximum(wide, 1e-3), 1e-3)), -3.0, 9.0)
    low = np.floor(level)
    share = level - low                                               # every other line thins out on the way to the next level
    line = (made["line"] + 0.30 * (noise(s.u * 55, s.v * 55 + s.key, seed=90) - 0.5)) / 2.0 ** low
    between = 1.0 / np.maximum(steep / 2.0 ** low, 1e-4)              # pixels from line to line, as they really run
    swell = 0.70 + 0.60 * noise(s.local[:, 0] * 26 + s.key, s.local[:, 1] * 26, s.local[:, 2] * 26, seed=91)
    cut = np.clip(1.16 - 1.42 * tone, 0.0, 1.0) * swell * (1.0 if style == "ink" else 0.85) * made.get("ink", 1.0)
    cut = cut * step(0.15, 0.40, tone)                                # they thin out again where the light dies: beyond it only shapes
    thick = np.minimum(np.minimum(cut, 0.80) * between, made.get("thick", 3.6) * per)
    near = np.abs(line - np.round(line)) * between                    # pixels to the middle of the nearest line
    odd = np.round(line) % 2 == 1
    dark = near < 0.5 * thick * np.where(odd, 1.0 - share * 0.9, 1.0)
    dark &= between > 2.0 * per
    night = tone < 0.235
    if style == "ink":                                                # a few flat inks, as from a few blocks
        share = np.where(tone > 0.74, 1.0, np.where(tone > 0.50, 0.70, 0.44))
        flat = linear(np.clip(share * (0.40 + 0.66 * body), 0.0, 1.0))[:, None]
        way = PALE if pale else seen_ / np.maximum(seen_.max(-1, keepdims=True), 1e-5)
        seen_ = np.where(night[:, None], seen_ * 0.9, flat * way)
    else:
        seen_ = seen_ * (1.0 + 0.55 * step(0.16, 0.45, tone))[:, None]
    return seen_, dark
