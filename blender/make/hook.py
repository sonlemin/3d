"""hook: the Grappler's hook, a forged grapnel after real ones (photographs of old grapnels in museums, public domain and CC0).

    python3 <folder>/tools/photo.py get;  python3 <folder>/tools/base.py get cross_pein_hammer:2k          rust and worn iron (Poly Haven, CC0)
    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/hook.py -- hook_d

What it does in the game: it comes flying over the rail's rope and holds the line on which a Grappler climbs. The warden stands
over it and strikes it. How it is made: three rods, laid side by side and welded to one shank, their free ends drawn out to points
and bent over the anvil's horn, each a little differently. The lower end is beaten flat and punched, and a loose ring hangs in it.
The line goes twice round the ring; its end is laid up along the shank and bound there with pale cord, frayed where it comes out.

It has been thrown and struck for a long time: the points are ground bright on planks, the hollow of the claw by the ropes it
hung on, and on top of the bend lie the flat bright dents of the hammer. By lantern light at 2 m these and the cord are what one sees.

The rail's rope (8 cm) runs along y, its top under the origin. hook_line goes on from (0.058, 0, -0.345).
"""
import json
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
import base
import bmesh
import bpy
import kit
import numpy as np
import photo
import shape
from mathutils import Vector

OUT = 0.058                      # how far outside the rope's middle the shank hangs
WIDE = 0.50                      # metres: so much of the iron lies in its picture, up and across
STRIP = {"claw": 0.004, "second": 0.076, "third": 0.148, "shank": 0.220, "eye": 0.312, "ring": 0.384}      # where each piece lies in it
GIRTH = {"claw": 0.066, "second": 0.066, "third": 0.066, "shank": 0.086, "eye": 0.066, "ring": 0.046}
# (from the shank's middle, height, half its width, half its depth): the scarf in the shank, along it, over the rope, the point
CLAW = [(0.0050, -0.196, 0.0052, 0.0030), (0.0078, -0.165, 0.0082, 0.0074), (0.0090, -0.120, 0.0090, 0.0092), (0.0085, -0.078, 0.0092, 0.0098), (0.0050, -0.036, 0.0095, 0.0104),
        (0.0140, -0.003, 0.0102, 0.0108), (0.0400, 0.0125, 0.0112, 0.0100), (0.0750, 0.0100, 0.0108, 0.0098), (0.1030, -0.0110, 0.0096, 0.0094), (0.1210, -0.0440, 0.0086, 0.0088),
        (0.1300, -0.0820, 0.0076, 0.0078), (0.1400, -0.1140, 0.0066, 0.0056), (0.1560, -0.1390, 0.0040, 0.0028), (0.1680, -0.1510, 0.0008, 0.0007)]
SECOND = [(0.0050, -0.192, 0.0050, 0.0030), (0.0080, -0.160, 0.0080, 0.0074), (0.0090, -0.110, 0.0090, 0.0090), (0.0095, -0.070, 0.0092, 0.0096), (0.0110, -0.028, 0.0094, 0.0100),
          (0.0260, 0.0060, 0.0104, 0.0100), (0.0560, 0.0190, 0.0104, 0.0094), (0.0860, 0.0080, 0.0094, 0.0088), (0.1060, -0.0190, 0.0082, 0.0080), (0.1130, -0.0530, 0.0072, 0.0070),
          (0.1210, -0.0820, 0.0056, 0.0044), (0.1290, -0.1010, 0.0010, 0.0008)]
THIRD = [(0.0050, -0.200, 0.0050, 0.0030), (0.0080, -0.168, 0.0080, 0.0072), (0.0090, -0.118, 0.0088, 0.0090), (0.0090, -0.080, 0.0092, 0.0096), (0.0080, -0.040, 0.0096, 0.0102),
         (0.0180, -0.0080, 0.0104, 0.0104), (0.0440, 0.0090, 0.0104, 0.0096), (0.0760, 0.0050, 0.0096, 0.0088), (0.0980, -0.0190, 0.0086, 0.0082), (0.1060, -0.0520, 0.0078, 0.0076),
         (0.1040, -0.0830, 0.0068, 0.0060), (0.0980, -0.1050, 0.0048, 0.0026)]            # its point is broken off


# ------------------------------------------------------------------------------------------------ the iron's own picture
def noise(x, y, seed):
    """Soft blotches, 0 to 1, one to a unit."""
    ix, iy = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
    fx, fy = x - ix, y - iy
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    at = lambda i, j: (((i * 374761393 + j * 668265263 + seed * 144269) ^ ((i * 374761393 + j * 668265263 + seed * 144269) >> 13)) * 1274126177 % 1000003) / 1000003.0
    return ((at(ix, iy) * (1 - fx) + at(ix + 1, iy) * fx) * (1 - fy) + (at(ix, iy + 1) * (1 - fx) + at(ix + 1, iy + 1) * fx) * fy).astype(np.float32)


def along(rod):
    """How far each point of a rod's table lies from its start, in metres."""
    spots = np.array([(r, z) for r, z, _w, _d in rod])
    return np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(spots, axis=0), axis=1))])


def iron():
    """work/bases/hook_iron/: rust and pits from one photograph, worn iron from another, laid where this hook is worn; and
    work/bases/old_iron/: the same without the worn places, for straps, bands and hinges: base.use("old_iron", WIDE)."""
    size = 2048
    v, u = np.meshgrid((np.arange(size) + 0.5) / size * WIDE, (np.arange(size) + 0.5) / size * WIDE, indexing="ij")
    rust, bumps, dull = (photo.read(photo.HERE / "rust_coarse_01" / (k + ".jpg"))[::-1] for k in ("colour", "normal", "rough"))
    tool = photo.read(base.photographs("cross_pein_hammer")["colour"])[::-1]
    take = lambda picture, x, y: picture[(y * picture.shape[0]).astype(int) % picture.shape[0], (x * picture.shape[1]).astype(int) % picture.shape[1]]
    fold = lambda x: np.abs((x % 2.0) - 1.0)                                     # there and back: the piece of the hammer meets itself
    linear = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    display = lambda c: np.where(c <= 0.0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - 0.055)
    brown = linear(take(rust, u / 0.23, v / 0.23))
    gray = brown.mean(-1, keepdims=True)
    brown = (gray + 0.62 * (brown - gray)) * 1.15                               # what belongs to the dead has little colour
    bright = linear(take(tool, 0.612 + 0.082 * fold(u / 0.026), 0.31 + 0.20 * fold(v / 0.070)))
    bright = bright * 0.52 / 0.21 * np.float32([1.0, 0.985, 0.95])
    lumps = 0.6 * noise(u / 0.0085, v / 0.013, 3) + 0.4 * noise(u / 0.0038, v / 0.0050, 4)
    scale = noise(u / 0.030, v / 0.045, 5) * 0.55 + noise(u / 0.011, v / 0.016, 6) * 0.45                    # where the black skin of the forge still holds
    pits = np.clip((noise(u / 0.0024, v / 0.0028, 7) - 0.70) * 4.0, 0.0, 1.0) * np.clip((lumps - 0.35) * 3.0, 0.0, 1.0)
    base_ = brown * (0.62 + 0.75 * lumps)[..., None]
    black = np.clip((scale - 0.53) * 7.0, 0.0, 1.0)[..., None]
    base_ = base_ * (1.0 - 0.62 * black) + np.float32([0.050, 0.050, 0.054]) * 0.62 * black
    base_ = base_ * (1.0 - 0.72 * pits)[..., None]
    worn = np.zeros_like(u)

    def rub(piece, low, high, turn, spread, much, soft=0.012):
        """Bright between `low` and `high` metres along a piece, round the angle `turn` (0.25: the outer side of the bend, 0.75: its hollow)."""
        across = (u - STRIP[piece]) / GIRTH[piece]
        near = np.abs((across - turn + 0.5) % 1.0 - 0.5)
        shift = 0.0075 * (noise(u / 0.0065, v / 0.0065, 12) - 0.5) + 0.004 * (noise(u / 0.0025, v / 0.0025, 13) - 0.5)
        spot = np.clip((v + shift - low) / soft, 0, 1) * np.clip((high - v - shift) / soft, 0, 1) * np.clip((spread - near + 9.0 * shift) / 0.08, 0, 1) * ((across >= -0.05) & (across <= 1.05))
        worn[:] = np.maximum(worn, spot * much)
    for piece, rod in (("claw", CLAW), ("second", SECOND), ("third", THIRD)):
        run = along(rod)
        rub(piece, run[-4] if piece != "third" else run[-2], run[-1] + 0.02, 0.5, 0.6, 1.0, 0.030)                       # the point
        rub(piece, run[5], run[8], 0.75, 0.17, 0.85)                                                             # the hollow, where it holds
        rub(piece, run[5] - 0.004, run[7] + 0.006, 0.25, 0.15, 0.55)
    run = along(CLAW)
    for middle, much in ((run[6] - 0.006, 1.0), (run[6] + 0.016, 1.0), (run[7] + 0.004, 0.9)):                      # the hammer's dents on top
        rub("claw", middle - 0.0085, middle + 0.0085, 0.25, 0.21, much, 0.004)
    rub("ring", -0.01, 0.036, 0.75, 0.30, 0.9)
    rub("ring", 0.080, 0.130, 0.75, 0.30, 0.8)
    rub("eye", 0.0, 0.2, 0.75, 0.16, 0.7)
    step, way = WIDE / size, take(bumps, u / 0.23, v / 0.23) * 2.0 - 1.0
    for called, share in (("hook_iron", np.clip(worn * 1.55 - 0.55 * lumps - 0.35 * noise(u / 0.0016, v / 0.012, 9) - 0.6 * pits, 0.0, 1.0)), ("old_iron", np.zeros_like(u))):
        folder, seen = base.HERE / called, base_ * (1.0 - share)[..., None] + bright * share[..., None]
        high = 0.0010 * lumps * (1.0 - 0.8 * share) - 0.0006 * pits + 0.00025 * noise(u / 0.0011, v / 0.0014, 10) * (1.0 - share)
        down, right = np.gradient(high, step)
        x, y = -right + 0.9 * way[..., 0] * (1.0 - 0.8 * share), -down + 0.9 * way[..., 1] * (1.0 - 0.8 * share)
        long = np.sqrt(x * x + y * y + 1.0)
        normal = np.stack([x / long, y / long, 1.0 / long], -1) * 0.5 + 0.5
        rough = np.clip(0.55 + 0.4 * take(dull, u / 0.23, v / 0.23)[..., 0], 0, 1) * (1.0 - share) + (0.34 + 0.2 * lumps) * share
        arm = np.stack([np.ones_like(u), rough, 0.25 + 0.65 * share], -1)
        (folder / "textures").mkdir(parents=True, exist_ok=True)
        for name, picture in (("colour", display(np.clip(seen, 0, 1))), ("normal", normal), ("arm", arm)):
            image = bpy.data.images.new("iron " + name, size, size, alpha=False)
            image.colorspace_settings.name = "Non-Color"
            image.pixels.foreach_set(np.dstack([picture, np.ones((size, size))]).astype(np.float32).ravel())
            image.filepath_raw, image.file_format = str(folder / "textures" / (name + ".png")), "PNG"
            image.save()
            bpy.data.images.remove(image)
        (folder / "photographs.json").write_text(json.dumps({called: {k: "textures/%s.png" % k for k in ("colour", "normal", "arm")}}))
        print("iron: %s: worn bright on %.0f %%, mean colour %s" % (called, 100 * (share > 0.5).mean(), display(seen.reshape(-1, 3).mean(0)).round(2)))


# ------------------------------------------------------------------------------------------------ the pieces
def skin(collection, rings, runs, girth, start, material, name, closed=False, turned=False, crease=48.0):
    """The skin through `rings`, with a picture that lies flat on it: once round is `girth` metres, along is `runs`. `turned`: for rope, whose picture runs along u."""
    made, count = bmesh.new(), len(rings[0])
    layer = made.loops.layers.uv.new("UVMap")
    corners = [[made.verts.new(p) for p in ring] for ring in rings]
    place = lambda i, run: (run, start + girth * i / count) if turned else (start + girth * i / count, run)

    def face(verts, places):
        new = made.faces.new(verts)
        for loop, spot in zip(new.loops, places):
            loop[layer].uv = spot
    last = len(rings) if closed else len(rings) - 1
    for k in range(last):
        a, b = corners[k], corners[(k + 1) % len(rings)]
        for i in range(count):
            j = (i + 1) % count
            face((a[i], a[j], b[j], b[i]), (place(i, runs[k]), place(i + 1, runs[k]), place(i + 1, runs[k + 1]), place(i, runs[k + 1])))
    if not closed:
        for ring, run, way in ((corners[0], runs[0], -1), (corners[-1], runs[-1], 1)):
            order = list(range(count))[::way]
            face([ring[i] for i in order], [((run, start + girth * 0.5) if turned else (start + girth * (0.5 + 0.10 * math.cos(math.tau * i / count)), run + 0.10 * girth * math.sin(math.tau * i / count))) for i in order])
    bmesh.ops.recalc_face_normals(made, faces=made.faces)
    bmesh.ops.triangulate(made, faces=made.faces)
    mesh = bpy.data.meshes.new(name)
    made.to_mesh(mesh)
    made.free()
    mesh.materials.append(material)
    item = bpy.data.objects.new(name, mesh)
    collection.objects.link(item)
    kit.crisp(item, crease)
    return item


def rod(collection, table, piece, turn, chance, material, sides=8, every=0.0135):
    """One of the three rods: bent in the upright plane that looks to `turn` degrees, beaten by hand."""
    run, table = along(table), np.array(table)
    many = max(8, int(run[-1] / every))
    spots = np.linspace(0.0, run[-1], many)
    way, across = Vector((math.cos(math.radians(turn)), math.sin(math.radians(turn)), 0.0)), Vector((-math.sin(math.radians(turn)), math.cos(math.radians(turn)), 0.0))
    # a soft line through the table's points
    slope = np.gradient(table, run, axis=0)
    def at(s):
        k = int(np.clip(np.searchsorted(run, s, side="right") - 1, 0, len(run) - 2))
        long = run[k + 1] - run[k]
        t = (s - run[k]) / long
        return (2 * t**3 - 3 * t**2 + 1) * table[k] + (t**3 - 2 * t**2 + t) * long * slope[k] + (3 * t**2 - 2 * t**3) * table[k + 1] + (t**3 - t**2) * long * slope[k + 1]
    rows = np.array([at(s) for s in spots])
    rows[:, 2:] = np.maximum(rows[:, 2:], 0.0006)
    sway = [0.0] * many
    for k in range(many):                                       # hands never bend in one plane
        sway[k] = (0.0022 * math.sin(k * 0.9 + turn) + chance.uniform(-0.0007, 0.0007)) * min(1.0, max(0.0, (spots[k] - run[3]) / 0.05))
    points = [Vector((OUT, 0.0, 0.0)) + way * float(r) + Vector((0, 0, float(z))) + across * s for (r, z, _w, _d), s in zip(rows, sway)]
    rings = []
    for k, p in enumerate(points):
        ahead = (points[min(k + 1, many - 1)] - points[max(k - 1, 0)]).normalized()
        out = ahead.cross(across).normalized()
        wide, deep = float(rows[k][2]) * chance.uniform(0.88, 1.10), float(rows[k][3]) * chance.uniform(0.88, 1.10)
        twist = chance.uniform(-5.0, 5.0)
        ring = []
        for i in range(sides):
            a = math.tau * i / sides + math.radians(twist)
            c, s = math.cos(a), math.sin(a)
            square = (abs(c) ** 3.6 + abs(s) ** 3.6) ** (-1 / 3.6)
            ring.append(p + across * (wide * c * square * chance.uniform(0.97, 1.03)) + out * (deep * s * square * chance.uniform(0.97, 1.03)))
        rings.append(ring)
    return skin(collection, rings, [float(s) for s in spots], GIRTH[piece], STRIP[piece], material, piece)


def turned(collection, profile, piece, material, sides=10):
    """The shank: rings round an upright line, (height, half width along x, half width along y)."""
    rings = [[Vector((OUT + a * math.cos(math.tau * i / sides), b * math.sin(math.tau * i / sides), z)) for i in range(sides)] for z, a, b in profile]
    return skin(collection, rings, [profile[0][0] * -1.0 + z for z, _a, _b in profile], GIRTH[piece], STRIP[piece], material, piece)


def hoop(collection, middle, half, thick, lean, piece, material, chance, many=20, sides=7, plane="x"):
    """A ring: `half`: half its height and half its width; its own bar is `thick`, thinner where it is worn at the top."""
    rings, runs, run, before = [], [], 0.0, None
    turn = lean.to_matrix() if hasattr(lean, "to_matrix") else None
    for k in range(many):
        a = math.tau * k / many
        flat = Vector((math.sin(a) * half[1], 0.0, math.cos(a) * half[0]))
        out = Vector((math.sin(a) / max(half[1], 1e-6), 0.0, math.cos(a) / max(half[0], 1e-6))).normalized()
        side = Vector((0.0, 1.0, 0.0))
        size = thick * chance.uniform(0.92, 1.08) * (0.80 if k in (0, 1, many - 1) else 1.0) * (1.22 if k == many // 3 else 1.0)          # worn at the top; the weld is thicker
        if plane == "x":
            flat, out, side = (Vector((v.y, v.x, v.z)) for v in (flat, out, side))
        if turn is not None:
            flat, out, side = turn @ flat, turn @ out, turn @ side
        p = Vector(middle) + flat
        run += (p - before).length if before is not None else 0.0
        runs.append(run)
        before = p
        rings.append([p + side * (size * math.cos(math.tau * i / sides)) + out * (size * math.sin(math.tau * i / sides)) for i in range(sides)])
    runs.append(run + (rings[0][0] - rings[-1][0]).length)
    return skin(collection, rings, runs, GIRTH[piece], STRIP[piece], material, piece, closed=True)


def cord(collection, low, high, thick, turns, chance, radius, sides=12):
    """Pale cord wound tight round shank and rods: one skin with a ridge for every turn, none quite level. `radius`(z, angle): how thick is what it lies on."""
    rings, runs, rows = [], [], turns * 2
    pitch = (high - low) / turns
    for k in range(rows + 1):
        ridge = k % 2 == 1
        if ridge or k == 0:
            lean, lie = 0.0011 + chance.uniform(0.0, 0.0009), 0.9 + chance.uniform(-0.5, 0.5)
        ring = []
        for i in range(sides):
            a = math.tau * i / sides
            z = low + pitch * k / 2 + lean * math.sin(a + lie)
            r = radius(z, a) + (thick * chance.uniform(0.85, 1.1) if ridge else thick * 0.20)
            ring.append(Vector((OUT + r * math.cos(a), r * math.sin(a), z)))
        rings.append(ring)
        runs.append(low + pitch * k / 2)
    # the picture of a cord runs along u: round the shank
    item = skin(collection, rings, runs, 0.15, 0.0, kit.material("rope"), "cord", crease=62.0)
    return item


def strand(collection, path, size, name, sides=6, step=0.010, lay=True):
    """A piece of the line itself: laid of three strands, or only a cord."""
    path = shape.smooth(path, step)
    if lay:
        made = shape.put(collection, shape.rope(path, size), name, "rope")
    else:
        made = shape.put(collection, shape.tube(path, size, sides), name, "rope")
    kit.crisp(made, 60.0)
    kit.unwrap(made, "z")
    return made


def hook(name):
    iron()
    collection, chance = kit.start(name, reference=False), random.Random(33)
    metal = base.use("hook_iron", WIDE)
    parts = [rod(collection, CLAW, "claw", 180.0, chance, metal), rod(collection, SECOND, "second", 57.0, chance, metal, every=0.0145), rod(collection, THIRD, "third", -66.0, chance, metal, every=0.0145)]
    parts.append(turned(collection, [(-0.262, 0.0062, 0.0125), (-0.246, 0.0085, 0.0128), (-0.225, 0.0112, 0.0118), (-0.200, 0.0128, 0.0124), (-0.170, 0.0132, 0.0130), (-0.120, 0.0126, 0.0126), (-0.070, 0.0110, 0.0110), (-0.046, 0.0050, 0.0050)], "shank", metal))
    parts.append(hoop(collection, (OUT, 0.0, -0.2660), (0.0165, 0.0150), 0.0062, None, "eye", metal, chance, many=14, sides=6))
    from mathutils import Euler
    lean = Euler((0.0, math.radians(7.0), math.radians(74.0)))
    parts.append(hoop(collection, (OUT + 0.001, 0.0, -0.3000), (0.0345, 0.0270), 0.0050, lean, "ring", metal, chance, many=20, sides=7))
    whipping = lambda z, a: 0.0176 + 0.0016 * math.cos(3.0 * (a - math.pi)) + 0.0008 * math.sin(2.0 * a + 40.0 * z)
    parts.append(cord(collection, -0.166, -0.104, 0.0060, 6, chance, whipping))
    # the line: up from below, twice round the ring's foot, its end up along the shank and under the cord
    parts.append(strand(collection, [(OUT, 0.0, -0.3595), (OUT, 0.0005, -0.350), (OUT + 0.001, 0.001, -0.3400), (OUT + 0.006, 0.0085, -0.3300), (OUT + 0.0065, 0.0095, -0.3200), (OUT + 0.0, 0.0065, -0.3130), (OUT - 0.0045, -0.001, -0.3180),
                                     (OUT - 0.0030, -0.0085, -0.3290), (OUT + 0.0030, -0.0100, -0.3330), (OUT + 0.0070, -0.0080, -0.3230)], 0.0080, "line", step=0.0085))
    parts.append(strand(collection, [(OUT + 0.0070, -0.0080, -0.3250), (OUT + 0.0110, -0.0150, -0.3080), (OUT + 0.0135, -0.0225, -0.2780), (OUT + 0.0120, -0.0220, -0.2300), (OUT + 0.0110, -0.0180, -0.1800), (OUT + 0.0110, -0.0180, -0.1500)], 0.0064, "tail", step=0.0125))
    for k in range(7):                                          # frayed out above the cord
        a, long = -1.25 + 0.36 * k + chance.uniform(-0.12, 0.12), chance.uniform(0.018, 0.040)
        foot = Vector((OUT + 0.0200 * math.cos(a), 0.0200 * math.sin(a), -0.112))
        side, up = Vector((math.cos(a), math.sin(a), 0.0)), chance.uniform(0.2, 0.9)
        path = [foot, foot + side * long * 0.30 + Vector((0, 0, long * 0.45 * up + 0.004)), foot + side * long * 0.80 + Vector((0, 0, long * 0.62 * up - 0.30 * long * (1 - up)))]
        rings = [[p + side.cross(Vector((0, 0, 1))) * (r * math.cos(t)) + Vector((0, 0, 1)).lerp(side, 0.3) * (r * math.sin(t)) for t in (0.0, 2.1, 4.2)] for p, r in zip(path, (0.0021, 0.0016, 0.0003))]
        parts.append(skin(collection, rings, [0.0, long * 0.5, long], 0.012, 0.0, kit.material("rope"), "fray", turned=True, crease=62.0))
    made = kit.join(parts, name)
    print("hook: %d triangles" % sum(len(p.vertices) - 2 for p in made.data.polygons))
    return kit.finish(name) if "--quick" not in sys.argv else kit.export(name) and kit.check(name)


if __name__ == "__main__":
    good = [hook(word) for word in sys.argv[sys.argv.index("--") + 1:] if word.startswith("hook")]
    sys.exit(0 if all(good) else 1)
