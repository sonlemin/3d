"""strike_head.py: the one sign for everything the hammer strikes: a stout head of fresh split ash, its end broomed over by blows, and a tight whipping of madder-red wool right below it.
The trapdoor's pin, the swing-beam's latch peg, the practice pin and the wedge of the nests all carry it. Red means "yours to work" and stands nowhere else on the bridge.

    ../ink/light.sh timeout 300 ../blender-5.2.6/blender --background --factory-startup --python-exit-code 1 --python make/strike_head.py -- photographs
                                          work/bases/strike_ash and work/bases/strike_wool: the pictures its two materials use. Once
    ... -- show                           work/strike_show.glb: the peg's head, driven into a scrap of beam, and the wedge's; then ../ink/dress_turn.sh strike_show

In another script (all of it is joined to any body; nothing here makes a body, but `shank` helps):
    import strike_head
    for item in strike_head.peg(home, by=Matrix): ...           round; home: a collection; the middle of the struck end is the origin, the head goes down along -z
    for item in strike_head.butt(home, wide=0.13, high=0.085, by=Matrix): ...      the wedge's: a broad butt, `wide` along x, `high` along y
    strike_head.shank(home, [(z, radius), ...], by=Matrix)      a round body of the same ash below it, from top to foot
Each gives a list of objects with materials and UVs in metres. HEAD and WOOL say how long head and whipping are; so the red band's middle lies at z -(HEAD + WOOL / 2), and what is below
-(HEAD + WOOL) is the body's. `zoom`: so many times finer than the rest of the model is its picture (tools/dress.py gives every model one density; the head lies nearest to the eye).

After real things. A stake that held a guy rope and was hammered in, public domain (https://commons.wikimedia.org/wiki/File:Wooden_stake_holding_guy_rope.jpg): the rim of the end is beaten to threads
that hang outward, its middle is dented and grey. A stone mason's mallet and chisel of Egypt, The Met, CC0 (long splits that run from the struck end, a waist where the hand holds). The adze 96.4.7 of The Met, CC0: a red binding right below a pale worn wooden head. Red wool: the bell rope's (make/look_bell.py, sally()).
Pictures: "Ash Veneer" by Jenelle van Heerden (https://polyhaven.com/a/ash_veneer) and "Curly Teddy Natural" (https://polyhaven.com/a/curly_teddy_natural), Poly Haven, CC0.
"""
import math
import pathlib
import random
import sys
import urllib.request

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import base
import bmesh
import bpy
import kit
import numpy as np
import photo
from mathutils import Matrix, Vector

RADIUS, HEAD, WOOL = 0.050, 0.108, 0.046                         # metres: the head 10 cm across, with its red band 15.4 cm long
ASH, WOOLLY = 0.60, 0.150                                        # metres that the two pictures cover
SIDE, END = 0.445, 0.522                                         # in the picture of the ash: up to here once round the side; the middle of the end grain's row
ENDS = (0.075, 0.235)                                            # where along that row the two ends lie: the round one, the broad one


# ------------------------------------------------------------------------------------------------ the pictures
def _get(name):
    file = base.HERE / "strike_head" / "fine" / name
    if not file.exists():
        file.parent.mkdir(parents=True, exist_ok=True)
        asked = urllib.request.Request("https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/ash_veneer/" + name, headers={"User-Agent": "model-reference-fetcher/1.0"})
        file.write_bytes(urllib.request.urlopen(asked, timeout=600).read())
    return photo.read(file)


def photographs():
    """The ash: split sides and struck ends. The wool: yarn wound turn by turn."""
    import look_bell as lb
    size = 1536
    v, u = np.meshgrid((np.arange(size, dtype=np.float32) + 0.5) / size * ASH, (np.arange(size, dtype=np.float32) + 0.5) / size * ASH, indexing="ij")
    seen = lb.linear(_get("ash_veneer_diff_2k.jpg")).astype(np.float32)
    mean = seen.reshape(-1, 3).mean(0)
    flat = np.stack([u, v, 0 * u], -1)
    long = lambda seed, *sizes: lb.cloud(flat / np.array([14.0, 1.0, 1.0], np.float32), seed, sizes, False)       # streaks along the grain
    # split sides: the grain swings a little, for it was split and not sawn
    swing = 0.006 * np.sin(u * 17.0 + 3.0 * np.sin(v * 9.0)) + 0.003 * np.sin(u * 41.0 + v * 30.0)
    grain = lb.laid(seen, u / 0.55 + 0.13, (v + swing) / 0.42 + 0.07) / mean
    light = grain.mean(-1)
    years = long(5, 0.012, 0.005)                                 # the rings of an ash, broad pale and narrow brown
    dark = lb.step(0.62, 0.80, years)
    torn = lb.step(0.66, 0.86, long(9, 0.004, 0.0018))            # where fibres were pulled out
    blot = lb.cloud(flat, 11, (0.09, 0.035))
    pale = np.float32((0.700, 0.585, 0.420))                      # fresh ash; nearly white by day, honey by lantern light
    colour = pale * (np.clip(light, 0.5, 1.5) ** 1.8)[..., None]
    colour = colour * (1.0 - 0.30 * dark * (0.5 + 0.5 * long(6, 0.05)) - 0.36 * torn)[..., None] * np.stack([0 * u + 1.0, 1.0 - 0.05 * dark, 1.0 - 0.14 * dark], -1)
    colour = colour * (0.88 + 0.24 * blot)[..., None]
    high = 0.0011 * long(9, 0.004, 0.0018) * -1.0 + 0.0009 * long(21, 0.010, 0.003) - 0.0012 * torn
    rough = 0.90 - 0.06 * blot
    # ends: rings that lie nearly straight across (it was split from the outside of a trunk), pores, dents and a grey middle where iron struck, threads at the rim
    row = v > SIDE + 0.004
    for k, middle in enumerate(ENDS):
        x, y = u - middle, v - END
        mine = row & (np.abs(x) < 0.080)
        half = ((0.055, 0.055), (0.072, 0.050))[k]
        r = ((np.abs(x) / half[0]) ** (2.0, 4.0)[k] + (np.abs(y) / half[1]) ** (2.0, 4.0)[k]) ** (1.0 / (2.0, 4.0)[k])
        a = np.arctan2(y, x)
        centre = np.hypot(x + 0.03, y + 0.19 + 0.03 * k)
        wave = centre + 0.0022 * (lb.cloud(flat, 31 + k, (0.03, 0.012)) - 0.5)
        year = (wave / (0.0062 + 0.0014 * k)) % 1.0
        brown = lb.step(0.0, 0.10, year) * lb.step(0.42, 0.20, year)
        pores = lb.step(0.70, 0.86, lb.cloud(flat, 41 + k, (0.0016, 0.0009)))
        ray = lb.step(0.72, 0.90, lb.cloud(np.stack([np.cos(a) * 2.6, np.sin(a) * 2.6, 0 * a], -1), 51 + k, (0.30, 0.12)))
        struck = lb.step(1.02, 0.30, r + 0.55 * (lb.cloud(flat, 61 + k, (0.022, 0.009)) - 0.5))
        dents = lb.cloud(flat, 71 + k, (0.013, 0.006))
        threads = lb.step(0.70, 0.98, r) * lb.cloud(np.stack([np.cos(a) * 9.0, np.sin(a) * 9.0, r * 1.2], -1), 81 + k, (0.22, 0.08))
        tone = pale * (1.08 - 0.46 * brown - 0.20 * pores - 0.34 * ray * lb.step(0.05, 0.35, r) - 0.36 * threads)[..., None]
        grey = np.float32((0.420, 0.355, 0.270)) * (0.72 + 0.55 * dents)[..., None]
        tone = tone * (1.0 - 0.24 * struck)[..., None] + grey * 0.24 * struck[..., None]
        deep = 0.0010 * (year - 0.5) * (1 - struck) + 0.0040 * (dents - 0.5) * (0.35 + 0.65 * struck) - 0.0030 * ray * lb.step(0.05, 0.35, r) - 0.0030 * threads
        colour, high = np.where(mine[..., None], tone, colour), np.where(mine, deep, high)
        rough = np.where(mine, 0.88 - 0.10 * struck, rough)
    lb.write("strike_ash", np.clip(colour, 0.0, 0.86), high, rough, np.zeros_like(u), ASH)
    # ------------------------------------------------------------------ the wool: v runs down the band, one turn of yarn is 7.7 mm; u runs round
    size = 512
    skin, deep = (photo.read(photo.HERE / "curly_teddy_natural" / (n + ".jpg"))[::-1] for n in ("colour", "height"))
    skin, deep = lb.linear(skin).astype(np.float32).mean(-1), deep.mean(-1)
    v, u = np.meshgrid((np.arange(size, dtype=np.float32) + 0.5) / size * WOOLLY, (np.arange(size, dtype=np.float32) + 0.5) / size * WOOLLY, indexing="ij")
    skin, deep = (lb.laid(p, u / 0.11, v / 0.11).astype(np.float32) for p in (skin, deep))
    skin, deep = skin / skin.mean(), (deep - deep.min()) / (deep.max() - deep.min())
    turn = v / (WOOL / 6.0)
    across = np.abs((turn % 1.0) * 2.0 - 1.0)                      # 0 on the back of the yarn, 1 between two turns
    lay = 0.5 + 0.5 * np.sin((u / 0.0100 + turn * 0.9 + 0.25 * np.sin(np.floor(turn) * 2.3)) * math.tau)       # the yarn's own twist, slanting
    madder = np.float32((0.300, 0.050, 0.036))                    # the bell rope's madder; brighter here, for a band lies flat and is only 4.6 cm wide
    light = (0.62 + 0.46 * lay ** 0.7) * (1.0 - 0.32 * across ** 4) * np.clip(0.45 + 0.55 * skin ** 1.3, 0.35, 1.35)
    colour = madder * light[..., None] * (0.86 + 0.28 * lb.cloud(np.stack([u, v, 0 * u], -1), 91, (0.03, 0.012)))[..., None]
    lb.write("strike_wool", colour, 0.0006 * lay + 0.0009 * deep - 0.0005 * across ** 4, np.full((size, size), 0.97), np.zeros((size, size)), WOOLLY)


# ------------------------------------------------------------------------------------------------ the form
def _object(home, made, material, name, crease):
    made.normal_update()
    bmesh.ops.recalc_face_normals(made, faces=made.faces)
    mesh = bpy.data.meshes.new(name)
    made.to_mesh(mesh)
    made.free()
    mesh.materials.append(material)
    item = bpy.data.objects.new(name, mesh)
    home.objects.link(item)
    kit.crisp(item, crease)
    return item


def _edge(a, half, power):
    """The outline: a point at the angle `a` of a round (power 2) or squarish (4) section of these half sizes."""
    c, s = math.cos(a), math.sin(a)
    r = (abs(c) ** power + abs(s) ** power) ** (-1.0 / power)
    return Vector((half[0] * c * r, half[1] * s * r, 0.0))


def _round(half, power, angles):
    spots = [_edge(a, half, power) for a in angles]
    out = [0.0]
    for k in range(len(spots)):
        out.append(out[-1] + (spots[(k + 1) % len(spots)] - spots[k]).length)
    return out


def _head(home, half, power, sides, seed, zoom, head, wool, by):
    chance = random.Random(seed)
    angles = [math.tau * (k + 0.28 * chance.uniform(-1, 1)) / sides for k in range(sides)]
    run = _round(half, power, angles)
    fit = min(1.0, (SIDE - 0.004) / run[-1])
    ash, red = base.use("strike_ash", ASH * zoom), base.use("strike_wool", WOOLLY * zoom)
    splits = sorted(chance.sample(range(sides), 3))                       # where the blows have opened it: one long, two short
    while min((b - a) % sides for a, b in zip(splits, splits[1:] + splits[:1])) < sides // 5:
        splits = sorted(chance.sample(range(sides), 3))
    deep = dict(zip(splits, chance.sample((0.052, 0.030, 0.020), 3)))
    # drawn down with a knife: broad flats, a waist above the wool, a belly; the last centimetre and a half is beaten out over the rim
    flats = [1.0 + 0.022 * math.sin(3.0 * a + seed) + 0.016 * chance.uniform(-1, 1) for a in angles]
    rows = [(-0.0025, 1.060, 0.0012), (-0.0150, 1.045, 0.0016), (-0.0300, 0.975, 0.0010), (-0.0620, 0.985, 0.0008), (-head + 0.012, 0.950, 0.0008), (-head - 0.004, 0.880, 0.0)]
    made = bmesh.new()
    layer = made.loops.layers.uv.new("UVMap")
    rings = []
    for n, (z, wide, loose) in enumerate(rows):
        ring = []
        for k, a in enumerate(angles):
            p = _edge(a, half, power) * (wide * flats[k] if n < 5 else wide) + Vector((0, 0, z + (chance.uniform(-0.0012, 0.0008) if n < 2 else 0.0)))
            p += Vector((math.cos(a), math.sin(a), 0.0)) * chance.uniform(-loose, loose)
            if k in deep and -z < deep[k]:                              # a split: this corner is drawn in, less and less downward
                p -= Vector((math.cos(a), math.sin(a), 0.0)) * min(half) * 0.34 * (1.0 + z / deep[k])
                p.z -= 0.006 * (n == 0)
            ring.append(made.verts.new(p))
        rings.append(ring)
    skin = lambda k, z: ((0.03 + 0.11 * (seed % 4) - z) * zoom, (0.002 + run[k] * fit) * zoom)
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            for corners in (((a[k], k), (b[k], k), (b[j], k + 1)), ((a[k], k), (b[j], k + 1), (a[j], k + 1))):
                for loop, (v, i) in zip(made.faces.new([v for v, _i in corners]).loops, corners):
                    loop[layer].uv = skin(i, loop.vert.co.z)
    # the struck end: domed at the rim, hollow in the middle where the iron falls
    which = 0 if power < 3 else 1
    inner = []
    for share, z in ((0.74, -0.0012), (0.36, -0.0034)):
        inner.append([made.verts.new(_edge(a, half, power) * share * (1.0 - (0.20 * share if k in deep else 0.0)) + Vector((0, 0, z + chance.uniform(-0.0006, 0.0006) - (0.0018 if k in deep and share > 0.5 else 0.0)))) for k, a in enumerate(angles)])
    middle = made.verts.new((0.0, 0.0, -0.0045))
    room = 0.068 / max(half) if max(half) > 0.068 else 1.0
    for a, b in zip([rings[0], *inner], [*inner, None]):
        for k in range(sides):
            j = (k + 1) % sides
            for corners in ((a[k], a[j], b[j]), (a[k], b[j], b[k])) if b else ((a[k], a[j], middle),):
                for loop in made.faces.new(corners).loops:
                    loop[layer].uv = ((ENDS[which] + loop.vert.co.x * room) * zoom, (END + loop.vert.co.y * room) * zoom)
    foot = made.faces.new(rings[-1])
    for loop in foot.loops:
        loop[layer].uv = ((ENDS[which] + loop.vert.co.x * room * 0.9) * zoom, (END + loop.vert.co.y * room * 0.9) * zoom)
    bmesh.ops.triangulate(made, faces=[foot])
    out = [_object(home, made, ash, "strike_head", 38.0)]
    # the broomed rim: a ragged collar of fibre that the blows have driven off the end and folded down over the side, no two tufts alike, and a few slivers that stand off
    made = bmesh.new()
    layer = made.loops.layers.uv.new("UVMap")
    many = sides * 2 + 2
    turn = [math.tau * (n + 0.30 * chance.uniform(-1, 1)) / many for n in range(many)]
    drop, tuft = [], 0.0
    for n in range(many):
        tuft = chance.uniform(0.010, 0.030) if n % 3 == 0 else tuft * chance.uniform(0.72, 1.12)
        drop.append(tuft if n % 2 else tuft * chance.uniform(0.45, 0.80))
    parted = [min(abs((a - angles[k] + math.pi) % math.tau - math.pi) for k in splits) < 0.13 for a in turn]
    collar = []
    for a, d, gap in zip(turn, drop, parted):
        root, out_ = _edge(a, half, power), Vector((math.cos(a), math.sin(a), 0.0))
        off, d = (0.0, 0.004) if gap else (0.0035 + 0.16 * d * chance.uniform(0.6, 1.5), d)
        collar.append([made.verts.new(root * w + out_ * o + Vector((0, 0, z))) for w, o, z in ((0.90, 0.0, -0.0010 - 0.006 * gap), (1.06, 0.4 * off, -0.0022 - 0.006 * gap), (1.075, 0.9 * off, -0.0060 - 0.35 * d), (1.03, off, -0.0060 - d), (0.94, 0.0, -0.010 - 0.6 * d))])
    round_ = [0.0]
    for n in range(many):
        round_.append(round_[-1] + (collar[(n + 1) % many][2].co - collar[n][2].co).length)
    for n in range(many):
        one, two = collar[n], collar[(n + 1) % many]
        for m in range(5):
            q = (m + 1) % 5
            for loop, (i, t) in zip(made.faces.new((one[m], one[q], two[q], two[m])).loops, ((n, m), (n, m + 1), (n + 1, m + 1), (n + 1, m))):
                loop[layer].uv = ((0.33 + 0.011 * t) * zoom, (0.004 + round_[i] * fit * 0.85) * zoom)
    for n in range(2):                                                                        # not on the side of the one who strikes: from there two of them look like eyes
        a = math.radians((22.0, 146.0)[n] + chance.uniform(-8, 8))
        root, out_, side = _edge(a, half, power), Vector((math.cos(a), math.sin(a), 0.0)), Vector((-math.sin(a), math.cos(a), 0.0))
        long, wide = chance.uniform(0.024, 0.040), chance.uniform(0.003, 0.0055)
        spots = [root * 1.00 + Vector((0, 0, -0.012 - long)), root * 1.03 + out_ * 0.005 + Vector((0, 0, -0.010 - long * 0.4)), root * 1.05 + out_ * 0.012 + Vector((0, 0, -0.006))]
        rings_ = [[made.verts.new(p + side * x * w + out_ * o * 0.0022) for x, o in ((-wide, -1), (wide, -1), (wide * 0.6, 1), (-wide * 0.6, 1))] for p, w in zip(spots, (1.0, 0.9, 0.25))]
        for m, (p, q) in enumerate(zip(rings_, rings_[1:])):
            for i in range(4):
                j = (i + 1) % 4
                for loop, (x, t) in zip(made.faces.new((p[i], p[j], q[j], q[i])).loops, ((i, m), (i + 1, m), (i + 1, m + 1), (i, m + 1))):
                    loop[layer].uv = ((0.45 + 0.015 * t) * zoom, (0.02 + 0.05 * n + 0.006 * x) * zoom)
        for row in (rings_[0][::-1], rings_[-1]):
            for loop, (x, t) in zip(made.faces.new(row).loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
                loop[layer].uv = ((0.45 + 0.005 * x) * zoom, (0.02 + 0.05 * n + 0.004 * t) * zoom)
    bmesh.ops.triangulate(made, faces=made.faces)
    out.append(_object(home, made, ash, "strike_fibre", 42.0))
    # the whipping: six turns of yarn, each a swelling of its own, climbing by one turn on the way round; its end is tucked under with a small knot
    made = bmesh.new()
    layer = made.loops.layers.uv.new("UVMap")
    turns, rows = 6, []
    for n in range(turns * 2 + 1):
        z, out_ = -head - wool * n / (turns * 2), 0.0056 if n % 2 else 0.0038
        if n in (0, turns * 2):
            out_ = -0.003
        rows.append([made.verts.new(_edge(a, half, power) * 0.905 + Vector((math.cos(a), math.sin(a), 0.0)) * (out_ + chance.uniform(-0.0003, 0.0003)) + Vector((0, 0, z - (wool / turns * 0.5 * (k / sides - 0.5) if 0 < n < turns * 2 else 0.0))))
                     for k, a in enumerate(angles)])
    for n, (a, b) in enumerate(zip(rows, rows[1:])):
        for k in range(sides):
            j = (k + 1) % sides
            for loop, (i, m) in zip(made.faces.new((a[k], b[k], b[j], a[j])).loops, ((k, n), (k, n + 1), (k + 1, n + 1), (k + 1, n))):
                loop[layer].uv = (run[i] * zoom, (0.150 - (wool * m / (turns * 2)) - 0.0038) * zoom)
    for row, n in ((rows[0], 0), (rows[-1][::-1], 1)):
        face = made.faces.new(row)
        for loop in face.loops:
            loop[layer].uv = ((0.07 + loop.vert.co.x) * zoom, (0.07 + loop.vert.co.y * 0.9) * zoom)
    a = angles[0] + 0.35 - math.pi / 2                                 # toward the one who strikes, a little to the right
    root, out_, side = _edge(a, half, power) * 0.905, Vector((math.cos(a), math.sin(a), 0.0)), Vector((-math.sin(a), math.cos(a), 0.0))
    knot = lambda x, o, z: root + side * x + out_ * o + Vector((0, 0, -head - wool * 0.52 + z))
    for line, thick in (([(-0.009, 0.006, 0.004), (0.0, 0.0125, 0.0), (0.009, 0.006, -0.004)], (0.0045, 0.0075, 0.0045)), ([(0.002, 0.010, -0.002), (0.007, 0.0135, -0.016), (0.010, 0.0120, -0.032)], (0.0042, 0.0040, 0.0022)),
                        ([(-0.003, 0.010, -0.002), (-0.009, 0.0130, -0.013), (-0.011, 0.0125, -0.026)], (0.0042, 0.0038, 0.0020))):
        spots = [knot(*p) for p in line]
        way = (spots[2] - spots[0]).normalized()
        one = way.cross(out_).normalized()
        two = one.cross(way)
        rings_ = [[made.verts.new(p + (one * math.cos(math.tau * i / 5) + two * math.sin(math.tau * i / 5)) * t) for i in range(5)] for p, t in zip(spots, thick)]
        for m, (p, q) in enumerate(zip(rings_, rings_[1:])):
            for i in range(5):
                j = (i + 1) % 5
                for loop, (s, t) in zip(made.faces.new((p[i], p[j], q[j], q[i])).loops, ((i, m), (i + 1, m), (i + 1, m + 1), (i, m + 1))):
                    loop[layer].uv = ((0.01 + 0.014 * t) * zoom, (0.012 + 0.0045 * s) * zoom)
        for row in (rings_[0][::-1], rings_[-1]):
            for loop, i in zip(made.faces.new(row).loops, range(5)):
                loop[layer].uv = ((0.02 + 0.003 * math.cos(math.tau * i / 5)) * zoom, (0.02 + 0.003 * math.sin(math.tau * i / 5)) * zoom)
    bmesh.ops.triangulate(made, faces=made.faces)
    out.append(_object(home, made, red, "strike_wool", 75.0))
    for item in out:
        item.data.transform(by or Matrix())
    return out


def peg(home, radius=RADIUS, sides=16, seed=3, zoom=2.0, head=HEAD, wool=WOOL, by=None):
    """The round head: for the trapdoor's pin, the swing-beam's peg, the practice pin. About 1,150 triangles."""
    return _head(home, (radius, radius), 2.0, sides, seed, zoom, head, wool, by)


def butt(home, wide=0.130, high=0.085, sides=20, seed=5, zoom=1.0, head=0.070, wool=WOOL, by=None):
    """The broad head of a wedge: `wide` along x, `high` along y. Below the wool the body should measure about 0.88 of both."""
    return _head(home, (wide / 2.0, high / 2.0), 4.0, sides, seed, zoom, head, wool, by)


def shank(home, line, sides=10, seed=1, zoom=2.0, by=None, sharp=30.0):
    """A round body of the same ash, whittled: `line` = [(z, radius), ...] from top to foot; closed at both ends."""
    chance, made = random.Random(seed), bmesh.new()
    layer = made.loops.layers.uv.new("UVMap")
    rows = [[made.verts.new((r * m * math.cos(math.tau * k / sides), r * m * math.sin(math.tau * k / sides), z)) for k in range(sides) for m in [1.0 + chance.uniform(-0.035, 0.035)]] for z, r in line]
    wide = max(r for _z, r in line)
    for a, b in zip(rows, rows[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            for loop, i in zip(made.faces.new((a[k], b[k], b[j], a[j])).loops, (k, k, k + 1, k + 1)):
                loop[layer].uv = ((0.02 + line[0][0] - loop.vert.co.z) * zoom, (0.06 + math.tau * wide * i / sides) * zoom)
    for row in (rows[0], rows[-1][::-1]):
        for loop in made.faces.new(row).loops:
            loop[layer].uv = ((ENDS[0] + loop.vert.co.x) * zoom, (END + loop.vert.co.y) * zoom)
    bmesh.ops.triangulate(made, faces=made.faces)
    item = _object(home, made, base.use("strike_ash", ASH * zoom), "strike_shank", sharp)
    item.data.transform(by or Matrix())
    return item


def show():
    """work/strike_show.glb: both heads, each in a scrap of the bridge's old wood, to look at."""
    import real_traps
    m = real_traps.fresh(5)
    m.beam((-0.34, 0.0, -0.09), (0.34, 0.0, -0.09), 0.24, 0.18, 1, triangles=110)
    m.items += peg(m.home, by=Matrix.Translation((-0.15, 0.0, 0.170)))
    m.items.append(shank(m.home, [(0.03, 0.040), (-0.02, 0.038)], by=Matrix.Translation((-0.15, 0.0, 0.0))))
    m.items += butt(m.home, by=Matrix.Translation((0.15, 0.0, 0.135)))
    m.write("strike_show")


if __name__ == "__main__" and "--" in sys.argv:
    for word in sys.argv[sys.argv.index("--") + 1:]:
        {"photographs": photographs, "show": show}[word]()
