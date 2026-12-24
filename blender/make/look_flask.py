"""look_flask.py: three ideas for the spare filling of lamp oil at the town pier. Each after a real thing, each works with one hand only: the lantern itself opens it.

    ../ink/light.sh timeout 300 ../blender-5.2.6/blender --background --factory-startup --python-exit-code 1 --python make/look_flask.py -- a b c
        out/oil_flask_a.glb ... : the parts oil_flask_<letter>, glass, oil, tap, stream (hidden at first), and the clip `fill` (4.0 s) on tap; show stream from 0.3 to 3.7 s of it

a  The tilted balloon. An amber oil balloon in its basket of riveted iron straps, hung by two journals in a folding stand, neck down, as one pours acid out of a carboy.
   Basket and glass: "damejeanne, flaska", Norrbottens museum, https://www.europeana.eu/item/901/nbm_objekt_1127812 (measured in the photograph).
   Stand and journals: L. Hillebrand, "Carboy carrier and stand", US patent 367,980 of 1887, https://patents.google.com/patent/US367980A ; the yoke at the neck: J. H. Nason,
   US patent 395,504 of 1889, https://patents.google.com/patent/US395504A . The plug with its stepped spout and the needle that shuts it by its own weight: needle
   lubricators, "Smorjkopp", Tekniska museet, https://www.europeana.eu/item/916118/S_TEK_object_TEKS0016462 . Push the needle in and the oil runs.
b  The lamp room's glass. The glass vessel of a filling device for miners' petrol lamps: brass plates, five guard rods with nuts, cock, wooden handle, slanted nozzle, vent pipe.
   "Fuellgeraet fuer Benzin-Sicherheitslampen", Friemann & Wolf, Deutsches Bergbau-Museum Bochum 030006985001, https://westfalen.museum-digital.de/object/17549 , at
   2.2 times its size and without the tank behind it: the tank would promise more oil than there is. It stands on a log of the pier's own poles with two riveted iron
   hoops, as on "Roderstock", Sjohistoriska museet, https://www.europeana.eu/item/916108/smm_mm_object_MM04317 , held in a crib of timbers notched over each other, as
   under the anvil "Stadstabbe, modell", Tekniska museet, https://www.europeana.eu/item/916118/S_TEK_object_TEKS0018525 .
c  The balloon with a tap. A glass balloon in its slatted frame, the tap set in at its foot: "Glasballon mit Auslauf", public domain,
   https://commons.wikimedia.org/wiki/File:Glasballon_mit_Auslauf.jpg (measured in the photograph); the frame on long legs, the tap with a tail that the lantern pushes back.

Wood, straps, nails and bolts come from the real pier of the bridge (make/real_traps.py, make/boards.py: Modular Wooden Pier, Rust Coarse 01, Poly Haven, CC0).
Metres; the ground is z 0; the mouth looks toward -y. MOUTH says where the oil comes out.
How the oil goes down, s from 1 to 0 (measured against the glass; hide the part at 0.05): a: x, y and z by s, toward the throat of the bottle, where its origin lies;
b: z by s; c: z by s, x and y by 0.60 + 0.38 s, for its balloon is narrower below.
"""
import math
import pathlib
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import base
import bmesh
import bpy
import kit
import real_traps
import shape
from mathutils import Matrix, Vector
from real_traps import move

MOUTH = {}                                               # letter: where the oil comes out; filled while building
LONGER = 0.040                                           # b's spout is this much longer than the real one's: it reaches through the lantern's open door to its cap
FILL, OPEN, SHUT = 120, 8, 112                           # frames: the clip, open from, shutting from


def turn(axis, degrees):
    return Matrix.Rotation(math.radians(degrees), 4, axis)


def arc(middle, radius, start, end, count, plane="yz"):
    """Points of a bow, in degrees."""
    out = []
    for k in range(count + 1):
        a = math.radians(start + (end - start) * k / count)
        p, q = radius * math.cos(a), radius * math.sin(a)
        out.append(Vector(middle) + (Vector((0, p, q)) if plane == "yz" else Vector((p, 0, q)) if plane == "xz" else Vector((p, q, 0))))
    return out


class Flask:
    def __init__(self, letter, seed):
        self.letter, self.name = letter, kit.named("oil_flask", letter)
        self.home = kit.start(self.name, reference=False)
        self.m = real_traps.Made(seed, home=self.home)
        self.parts = {"glass": [], "oil": [], "tap": [], "stream": []}
        self.origins = {}

    def own(self, made, material, grain="z", by=None, crease=35.0, part=None):
        """A piece of my own in a shared material, unwrapped where it stands."""
        item = shape.put(self.home, made, "piece", material)
        if by is not None:
            item.data.transform(by)
        kit.crisp(item, crease)
        kit.unwrap(item, grain)
        (self.parts[part] if part else self.m.items).append(item)
        return item

    def to(self, part, *items):
        """Pieces of real_traps that move belong to a part."""
        for item in items:
            self.m.items.remove(item)
            self.parts[part].append(item)

    def bar(self, a, b, wide, high, up=(0.0, 0.0, 1.0), head=False, number=None, steps=3, by=None, wood="deck"):
        """A planed bar of deck wood from a to b, `high` towards `up`: straight, its edges broken by hand, a little uneven. `head`: its end at b is rounded off."""
        a, b = Vector(a), Vector(b)
        way, long, roll = (b - a).normalized(), (b - a).length, self.m.chance
        side = way.cross(Vector(up)).normalized()
        frame = Matrix((side, side.cross(way) * -1.0, way)).transposed().to_4x4()
        frame.translation = a
        spots = [(0.0, 0.94), (0.004, 1.0)] + [(long * k / (steps + 1), 1.0) for k in range(1, steps + 1)]
        spots += [(long - 0.014, 1.0), (long - 0.005, 0.86), (long, 0.55)] if head else [(long - 0.004, 1.0), (long, 0.94)]
        rings = []
        for z, share in spots:
            w, h = wide / 2 * share + roll.uniform(-0.0006, 0.0006), high / 2 * share + roll.uniform(-0.0006, 0.0006)
            x, y = roll.uniform(-0.0009, 0.0009), roll.uniform(-0.0009, 0.0009)
            c = [min(w, h) * roll.uniform(0.14, 0.30) for _ in range(4)]
            rings.append([Vector((x + p, y + q, z)) for p, q in ((w, -h + c[0]), (w, h - c[1]), (w - c[1], h), (-w + c[2], h), (-w, h - c[2]), (-w, -h + c[3]), (-w + c[3], -h), (w - c[0], -h))])
        return self.m.solid(shape.solid(rings), wood, "z", (by or Matrix()) @ frame, 30.0, number)

    def lathe(self, profile, material, sides=20, by=None, part=None, crease=35.0):
        return self.own(shape.lathe(profile, sides), material, "z", by, crease, part)

    def vessel(self, profile, by, level, sides=24, glints=(), thick=0.006):
        """The glass, a skin after `profile`; the oil in it up to `level` (z of the world); `glints`: (from, to in degrees, from, to along the profile) that shine."""
        self.lathe(profile, "glass", sides, by, "glass", 60.0)
        for a0, a1, h0, h1 in glints:
            rows = [p for p in dense(profile, 0.018) if h0 <= p[1] <= h1 and p[0] > 0.0]
            made = bmesh.new()
            grid = []
            for i, (r, z) in enumerate(rows):
                ends = 0.35 if i in (0, len(rows) - 1) else 1.0           # it runs out in points
                mid, half = (a0 + a1) / 2, (a1 - a0) / 2 * ends
                grid.append([made.verts.new(((r + 0.003) * math.cos(math.radians(a)), (r + 0.003) * math.sin(math.radians(a)), z)) for a in (mid - half, mid, mid + half)])
            for one, two in zip(grid, grid[1:]):
                for k in range(2):
                    made.faces.new((one[k], one[k + 1], two[k + 1], two[k]))
            item = shape.put(self.home, made, "glint", "glass", by)
            middle = (by or Matrix()) @ Vector((0, 0, (h0 + h1) / 2))
            if sum((p.center - middle).dot(p.normal) for p in item.data.polygons) < 0:
                item.data.flip_normals()
            kit.crisp(item, 60.0)
            kit.unwrap(item, "z")
            self.parts["glass"].append(item)
        inner = []                                        # the same outline, `thick` inside of it
        for i, (r, z) in enumerate(profile):
            if r <= 0.0:
                inner.append((0.0, z + (thick if i == 0 else -thick)))
                continue
            (r0, z0), (r1, z1) = profile[i - 1], profile[i + 1]
            one, two = Vector((z - z0, r0 - r)).normalized(), Vector((z1 - z, r - r1)).normalized()      # outward, (r, z)
            out = (one + two).normalized()
            reach = thick / max(0.5, out.dot(one))
            inner.append((max(0.004, r - out.x * reach), min(max(z - out.y * reach, profile[0][1] + thick), profile[-1][1] - thick)))
        made = shape.lathe(inner, sides)
        if by is not None:
            bmesh.ops.transform(made, matrix=by, verts=made.verts)
        cut = bmesh.ops.bisect_plane(made, geom=made.verts[:] + made.edges[:] + made.faces[:], dist=1e-6, plane_co=(0, 0, level), plane_no=(0, 0, 1), clear_outer=True)
        rim = [e for e in cut["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        bmesh.ops.edgeloop_fill(made, edges=rim)
        bmesh.ops.triangulate(made, faces=made.faces)
        self.own(made, "oil", "z", None, 60.0, "oil")

    def stream(self, mouth, long, thick=0.0045):
        """The thin stream of oil: its origin is the mouth."""
        mouth = Vector(mouth)
        MOUTH[self.letter] = tuple(round(c, 3) for c in mouth)
        path = [mouth - Vector((0, 0, long * t)) for t in (0.0, 0.3, 0.7, 1.0)]
        self.own(shape.tube(path, [thick, thick * 0.8, thick * 0.65, thick * 0.6], 6), "oil", "z", None, 60.0, "stream")
        self.origins["stream"] = mouth

    # ------------------------------------------------------------------------------------------------ the end
    def finish(self, opened, foot=None):
        """Joins the parts, sets their origins, makes the clip and writes the file. `opened`: (axis, degrees) or a way to slide, for the part tap;
        `foot`: the point toward which the oil shrinks, if it is not the middle of its foot."""
        joined = {"": kit.join(self.m.items, self.name)}
        base.settle(joined[""])
        for part, items in self.parts.items():
            if items:
                joined[part] = kit.join(items, part)
                if part == "tap":
                    base.settle(joined[part])
        oil = joined["oil"]
        spots = [v.co.copy() for v in oil.data.vertices]
        if foot is None:                                   # the middle of its foot
            foot = Vector([(min(p[k] for p in spots) + max(p[k] for p in spots)) / 2 for k in (0, 1)] + [min(p.z for p in spots)])
        self.origins["oil"] = Vector(foot)
        for part, spot in self.origins.items():
            joined[part].data.transform(Matrix.Translation(-Vector(spot)))
            joined[part].location = spot
        clip = bpy.data.actions.new("fill")
        tap = joined["tap"]
        tap.animation_data_create()
        tap.animation_data.action = clip
        still = tap.location.copy()
        tap.rotation_mode = "QUATERNION"
        for frame, much in ((0, 0.0), (OPEN - 2, 1.08), (OPEN + 3, 1.0), (SHUT, 1.0), (SHUT + 5, -0.03), (FILL, 0.0)):
            if isinstance(opened[0], str):
                tap.rotation_quaternion = Matrix.Rotation(math.radians(opened[1] * much), 4, opened[0]).to_quaternion()
                tap.keyframe_insert("rotation_quaternion", frame=frame)
            else:
                tap.location = still + Vector(opened) * much
                tap.keyframe_insert("location", frame=frame)
        tap.location, tap.rotation_quaternion = still, (1, 0, 0, 0)
        bpy.context.scene.frame_start, bpy.context.scene.frame_end = 0, FILL
        bpy.context.scene.frame_set(0)
        count = {part or "solid": sum(len(p.vertices) - 2 for p in item.data.polygons) for part, item in joined.items()}
        print("flask %s: %d triangles %s; mouth %s; oil from z %.3f to %.3f; costs %s" % (self.letter, sum(count.values()), count, MOUTH.get(self.letter), foot.z, max(p.z for p in spots), self.costs))
        return joined

    def write(self):
        kit.export(self.name)
        entry = kit.SPEC["assets"]["oil_flask"]
        kept = entry.get("foot")
        if self.letter == "a":                             # its oil runs together in the neck, not under its middle
            entry["foot"] = []
        kit.check(self.name)
        entry["foot"] = kept


def dense(profile, step):
    """More points along an outline (r, z)."""
    out = [profile[0]]
    for a, b in zip(profile, profile[1:]):
        many = max(1, round(math.hypot(b[0] - a[0], b[1] - a[1]) / step))
        out += [(a[0] + (b[0] - a[0]) * k / many, a[1] + (b[1] - a[1]) * k / many) for k in range(1, many + 1)]
    return out


def chamfer(item, top, deep, share):
    """Strikes off the upper edge of a log that ends at z = `top`: the last `deep` metres run in to `share` of its thickness."""
    made = bmesh.new()
    made.from_mesh(item.data)
    bmesh.ops.bisect_plane(made, geom=made.verts[:] + made.edges[:] + made.faces[:], dist=1e-5, plane_co=(0, 0, top - deep), plane_no=(0, 0, 1))
    ring = [v.co for v in made.verts if abs(v.co.z - top) < 2e-3]
    middle = sum(ring, Vector()) / len(ring)
    for v in made.verts:
        if v.co.z > top - deep + 1e-4:
            much = 1.0 - (1.0 - share) * (v.co.z - top + deep) / deep
            v.co.x, v.co.y = middle.x + (v.co.x - middle.x) * much, middle.y + (v.co.y - middle.y) * much
    bmesh.ops.triangulate(made, faces=[f for f in made.faces if len(f.verts) > 3])
    made.to_mesh(item.data)
    made.free()
    kit.crisp(item, 34.0)


def around_it(item, z, wide, gap=0.0012):
    """The way a hoop takes round a log at height z: over its highest places, as iron does."""
    from mathutils.geometry import convex_hull_2d
    spots = []
    for h in (z - wide / 2, z, z + wide / 2):
        made = bmesh.new()
        made.from_mesh(item.data)
        cut = bmesh.ops.bisect_plane(made, geom=made.verts[:] + made.edges[:] + made.faces[:], dist=1e-6, plane_co=(0, 0, h), plane_no=(0, 0, 1))
        spots += [e.co.xy.copy() for e in cut["geom_cut"] if isinstance(e, bmesh.types.BMVert)]
        made.free()
    ring = [spots[i] for i in convex_hull_2d(spots)]
    middle = sum(ring, Vector((0, 0))) / len(ring)
    while len(ring) > 15:                                  # the least corners go first
        flat = min(range(len(ring)), key=lambda i: abs((ring[i] - ring[i - 1]).cross(ring[(i + 1) % len(ring)] - ring[i])))
        ring.pop(flat)
    return [tuple(p + (p - middle).normalized() * gap) for p in ring]


def around(radius, high, degrees, by):
    a = math.radians(degrees)
    return by @ Vector((radius * math.cos(a), radius * math.sin(a), high))


# ---------------------------------------------------------------------------------------------------- a: the tilted balloon
# measured in the photograph (pixels from its foot and from its middle), 1 pixel = 0.597 mm
BASKET = [(0, 95), (8, 119), (45, 158), (110, 192), (200, 214), (310, 226), (370, 222), (408, 210), (440, 180), (470, 139), (505, 88), (535, 56), (565, 43), (601, 39), (606, 45), (616, 40), (626, 45), (636, 44)]


def a(seed=5):
    f = Flask("a", seed)
    m, k = f.m, 0.000597
    lean, middle = 42.0, Vector((0.0, 0.05, 1.168))       # degrees under level that the neck points; the journals
    high = 0.165                                          # of the journals over the foot of the glass, along the bottle
    by = Matrix.Translation(middle) @ turn("X", 90.0 + lean) @ move(0, 0, -high)
    profile = [(0.0, 0.0)] + [(half * k, up * k) for up, half in BASKET] + [(0.0, BASKET[-1][0] * k)]
    f.vessel(profile, by, middle.z + 0.052, 24, glints=((62, 78, 0.13, 0.27), (106, 112, 0.10, 0.25)))
    # the basket: ten straps, curled over the rim as in the photograph, three hoops, the ring it stood on
    rim, up = 0.160, 0.282
    way = lambda r, h, a_: around(r, h, a_, by)
    m.solid(shape.tube([Vector((rim * math.cos(math.tau * q / 24), rim * math.sin(math.tau * q / 24), up)) for q in range(24)], 0.0075, 6, closed=True), "iron", by=by, crease=60.0)
    hoops = ((0.166, 0.1512), (0.030, 0.1185))
    straps = [22.5 + 45 * q for q in range(8)]            # a gap looks up at the warden: the oil must be seen
    for degrees in straps:
        out = (way(1.0, 0.0, degrees) - way(0.0, 0.0, degrees)).normalized()
        path = [way(r, h, degrees) for r, h in ((0.1525, up - 0.020), (0.1515, up + 0.004), (0.1575, up + 0.0088), (0.1665, up + 0.004), (0.1660, up - 0.012), (0.1558, 0.205), (0.1512, 0.166), (0.1360, 0.082), (0.1185, 0.030), (0.0960, -0.026))]
        side = (by.to_3x3() @ Vector((0, 0, 1))).cross(out).normalized()
        m.strap(path, 0.019, 0.0032, side=-side)
    for h, r in hoops:
        made = shape.band(shape.outline(r + 0.0040, r + 0.0040, sides=20), 0.0032, h - 0.0105, h + 0.0105)
        m.solid(made, "iron", by=by, crease=50.0)
        for degrees in straps:
            spot = way(r + 0.0068, h, degrees)
            m.nail(spot, spot - way(0.0, h, degrees), 0.013, 8)
    m.solid(shape.band(shape.outline(0.0925, 0.0925, sides=18), 0.0035, -0.040, -0.014), "iron", by=by, crease=50.0)
    for degrees in (22.5, 112.5):                         # two straps under the foot of the glass
        m.strap([way(r, h, degrees) for r, h in ((0.094, -0.018), (0.080, -0.006), (0.0, -0.0045), (-0.080, -0.006), (-0.094, -0.018))], 0.024, 0.0030, up=(by.to_3x3() @ Vector((0, 0, -1))))
    # the yoke that holds the bottle in: a ring round the neck, four stays hooked into the rim
    neck = 0.345
    m.solid(shape.band(shape.outline(0.0285, 0.0285, sides=14), 0.004, neck - 0.011, neck + 0.011), "iron", by=by, crease=50.0)
    f.own(shape.band(shape.outline(0.0245, 0.0245, sides=14), 0.0038, neck - 0.015, neck + 0.015), "leather", "z", by, 50.0)
    for degrees in (45, 135, 225, 315):
        path = [way(r, h, degrees) for r, h in ((0.1690, up - 0.010), (0.1710, up + 0.004), (0.1600, up + 0.0125), (0.128, 0.303), (0.080, 0.325), (0.046, 0.341), (0.0325, neck + 0.004), (0.0325, neck + 0.011))]
        side = (by.to_3x3() @ Vector((0, 0, 1))).cross(way(1.0, 0.0, degrees) - way(0.0, 0.0, degrees)).normalized()
        m.strap(path, 0.016, 0.0032, side=side)
    # the plug of the needle lubricators: wood in the neck, a brass collar, the stepped spout, the needle
    top = 638 * k
    f.lathe([(0.0, top - 0.025), (0.0205, top - 0.025), (0.0215, top - 0.0005), (0.0275, top), (0.0285, top + 0.006), (0.0255, top + 0.022), (0.0, top + 0.022)], "wood_tool", 14, by)
    f.lathe([(0.0, top + 0.018), (0.0195, top + 0.018), (0.0205, top + 0.024), (0.0175, top + 0.031), (0.0120, top + 0.036), (0.0115, top + 0.075), (0.0130, top + 0.077), (0.0130, top + 0.083), (0.0088, top + 0.086),
             (0.0076, top + 0.140), (0.0088, top + 0.142), (0.0088, top + 0.150), (0.0050, top + 0.152), (0.0, top + 0.152)], "bell_metal", 12, by)
    end = top + 0.152
    f.lathe([(0.0, end - 0.030), (0.0028, end - 0.030), (0.0028, end + 0.018), (0.0045, end + 0.020), (0.0045, end + 0.024), (0.0, end + 0.026)], "iron_bright", 6, by, "tap")
    f.origins["tap"] = by @ Vector((0, 0, end))
    mouth = by @ Vector((0, 0, end + 0.004))
    # the journals, riveted to the upper hoop, and the folding stand they lie in
    for s in (-1, 1):
        m.block((s * 0.1590 - 0.004, middle.y - 0.030, middle.z - 0.034), (s * 0.1590 + 0.004, middle.y + 0.030, middle.z + 0.034), "iron", edge=(0.002, 0.004), lean=0.3)
        m.rod((s * 0.150, middle.y, middle.z), (s * 0.262, middle.y, middle.z), 0.024, sides=10)
        for dy, dz in ((-0.019, -0.022), (0.019, 0.022)):
            m.nail((s * 0.1628, middle.y + dy, middle.z + dz), (s, 0, 0), 0.013, 8)
        m.hoop((s * 0.2545, middle.y, middle.z), (1, 0, 0), 0.0122, 0.0055, 0.008, 10)
    cross, foot_ = middle.z - 0.128, 0.335
    for s in (-1, 1):
        for q, x in ((-1, 0.2035), (1, 0.2370)):
            run = foot_ / cross
            top_ = middle.z + 0.085
            f.bar((s * x, middle.y + q * foot_, 0.0), (s * x, middle.y - q * run * (top_ - cross), top_), 0.046, 0.031, (1, 0, 0), True, 3 * q + s + 4)
        m.bolt((s * 0.2530, middle.y, cross), (s, 0, 0), 0.030, 0.0, 30)
        m.bolt((s * 0.1875, middle.y, cross), (-s, 0, 0), 0.026, 0.0, 30)
    for q, z, which in ((-1, 0.17, 1), (1, 0.17, 3), (1, 0.72, 4)):
        y = middle.y + q * foot_ * (1 - z / cross)
        reach = 0.2160 if q < 0 else 0.2510
        f.bar((-reach, y + q * 0.034, z), (reach, y + q * 0.034, z), 0.024, 0.052, (0, 0, 1), False, which, 2)
        for s in (-1, 1):
            m.nail((s * (0.2035 if q < 0 else 0.2370), y + q * 0.0465, z + 0.006 * s), (0, q, 0.0), 0.017, 12)
    # the hook that keeps the bottle at its slant: from the ring of its foot down to the rail behind
    tail, rail = by @ Vector((0.0, -0.094, -0.030)), Vector((0.0, middle.y + foot_ * (1 - 0.72 / cross) + 0.034, 0.755))
    path = [tail + Vector((0, -0.016, -0.010)), tail + Vector((0, -0.010, 0.012)), tail + Vector((0, 0.008, 0.014)), tail + Vector((0, 0.015, -0.006)), rail + Vector((0, 0.030, 0.10)), rail + Vector((0, 0.024, 0.0)),
            rail + Vector((0, 0.022, -0.066)), rail + Vector((0, 0.0, -0.076)), rail + Vector((0, -0.021, -0.066)), rail + Vector((0, -0.021, -0.040))]
    m.solid(shape.tube(path, 0.0048, 6), "iron", crease=60.0)
    f.stream(mouth, 0.085)
    f.costs = m.triangles()
    slide = by.to_3x3() @ Vector((0, 0, -0.016))
    f.finish(slide, by @ Vector((0, 0, 0.295)))              # where the neck begins: from there every line to the glass runs inside of it
    f.write()


# ---------------------------------------------------------------------------------------------------- b: the lamp room's measure
def b(seed=7):
    f = Flask("b", seed)
    m = f.m
    floor = 1.075                                          # upper side of the lower plate: the oil stands on it
    glass, rods, tall = 0.074, 0.0905, 0.205
    # what it stands on: a short log of the pier's own poles, its top edge struck off, bound with two riveted hoops, its foot held by a crib of notched timbers
    top = 0.932
    log = m.pole((0, 0, 0.0), (0, 0, top), 0.196, 6, triangles=300, roll=40.0)
    chamfer(log, top, 0.030, 0.74)
    for z_, wide in ((0.822, 0.044), (0.318, 0.044)):
        ring = around_it(log, z_, wide)
        m.solid(shape.band(ring, 0.0055, z_ - wide / 2, z_ + wide / 2), "iron", crease=50.0)
        front = min(range(len(ring)), key=lambda i: abs(math.atan2(ring[i][1], ring[i][0]) - math.radians(-58)))
        p, q = Vector((*ring[front], z_)), Vector((*ring[(front + 1) % len(ring)], z_))
        out = Vector((q.y - p.y, p.x - q.x, 0.0)).normalized()
        out = out if out.dot(p) > 0 else -out
        for share in (0.28, 0.72):                         # riveted where the hoop's ends lie over each other
            m.nail(p.lerp(q, share) + out * 0.0056, out, 0.017, 14)
    side, high_, reach = 0.074, 0.084, 0.238
    for course in range(4):
        low_, off = 0.055 * course, 0.0985 + side / 2
        for s in (-1, 1):
            r1, r2 = m.chance.uniform(-0.012, 0.012), m.chance.uniform(-0.012, 0.012)
            ends = [(-reach + r1, s * off, low_ + high_ / 2), (reach + r2, s * off, low_ + high_ / 2)]
            if course % 2:
                ends = [(-y, x, z_) for x, y, z_ in ends]
            f.bar(*ends, side, high_, (0, 0, 1), False, 2 * course + s + 1, 2, wood="beam")
    for s in (-1, 1):
        for r_ in (-1, 1):                                 # a wooden peg through each corner
            f.own(shape.lathe([(0.0, 0.0), (0.0115, 0.0), (0.0110, 0.014), (0.0080, 0.017), (0.0, 0.017)], 7), "wood_tool", "z", move(s * 0.1355, r_ * 0.1355, 0.055 * 3 + high_ - 0.004), 40.0)
    f.own(shape.hewn((-0.052, -0.048, top - 0.003), (0.052, 0.048, 0.9385), m.chance, edge=(0.002, 0.004), lean=0.2), "iron", "x", None, 30.0)
    for x_, y_ in ((-0.040, -0.037), (0.040, -0.037), (0.040, 0.037), (-0.040, 0.037)):
        m.nail((x_, y_, 0.9382), (0, 0, 1), 0.020, 14)
    # the cock under the glass: a brass body, its plug lies across, the nozzle slants down and forward
    z = 0.996
    f.lathe([(0.0, 0.938), (0.034, 0.938), (0.036, 0.943), (0.036, 0.952), (0.026, 0.958), (0.024, 0.966), (0.031, 0.975), (0.034, z), (0.031, 1.017), (0.024, 1.026), (0.024, 1.036), (0.030, 1.042), (0.030, 1.052),
             (0.018, 1.056), (0.018, 1.066), (0.0, 1.066)], "bell_metal", 18)
    across = Matrix.Translation((0, 0, z)) @ turn("Y", 90.0)
    f.lathe([(0.0, -0.066), (0.012, -0.066), (0.0155, -0.063), (0.0155, -0.051), (0.012, -0.049), (0.012, -0.044), (0.022, -0.041), (0.024, -0.030), (0.024, 0.030), (0.022, 0.041), (0.016, 0.043), (0.0, 0.043)], "bell_metal", 12, across)
    # the plug's end with the wooden handle: this is what moves
    end = 0.074
    f.lathe([(0.0, 0.040), (0.0105, 0.040), (0.0105, 0.058), (0.0165, 0.060), (0.0165, end + 0.014), (0.0125, end + 0.018), (0.0, end + 0.018)], "bell_metal", 12, across, "tap")
    grip = Matrix.Translation((end, 0, z)) @ turn("X", 90.0 + 38.0)       # it points forward and down; the lantern's side lifts it
    f.lathe([(0.0, 0.006), (0.0085, 0.006), (0.0085, 0.024), (0.0125, 0.026), (0.0125, 0.034), (0.0, 0.034)], "bell_metal", 10, grip, "tap")
    f.lathe([(0.0, 0.032), (0.0095, 0.032), (0.0085, 0.040), (0.0120, 0.052), (0.0165, 0.078), (0.0170, 0.098), (0.0125, 0.124), (0.0095, 0.136), (0.0130, 0.146), (0.0135, 0.156), (0.0085, 0.166), (0.0, 0.168)], "wood_tool", 12, grip, "tap")
    f.origins["tap"] = Vector((0, 0, z))
    slant = Matrix.Translation((0, -0.012, z - 0.004)) @ turn("X", 90.0 + 36.0)
    f.lathe([(0.0, 0.0), (0.017, 0.0), (0.017, 0.030), (0.021, 0.032), (0.021, 0.046), (0.0165, 0.049), (0.0135, 0.062), (0.0100, 0.140), (0.0078, 0.206 + LONGER), (0.0093, 0.208 + LONGER), (0.0093, 0.216 + LONGER),
             (0.0045, 0.216 + LONGER), (0.0045, 0.210 + LONGER), (0.0, 0.210 + LONGER)],
            "bell_metal", 12, slant)
    mouth = slant @ Vector((0, 0, 0.217 + LONGER))
    # the glass between its plates, five rods with nuts above and below, two bands of leather that make it tight
    low, high = floor - 0.013, floor + tall
    f.lathe([(0.0, low - 0.006), (0.060, low - 0.006), (0.066, low), (0.106, low), (0.108, low + 0.004), (0.108, floor - 0.003), (0.105, floor), (0.0, floor)], "bell_metal", 30, None, None, 30.0)
    f.lathe([(0.0, high), (0.105, high), (0.108, high + 0.003), (0.108, high + 0.010), (0.105, high + 0.013), (0.074, high + 0.014), (0.068, high + 0.022), (0.056, high + 0.036), (0.036, high + 0.048), (0.026, high + 0.052), (0.026, high + 0.060),
             (0.0, high + 0.060)], "bell_metal", 30, None, None, 30.0)
    f.lathe([(0.0, high + 0.058), (0.030, high + 0.058), (0.032, high + 0.061), (0.032, high + 0.074), (0.029, high + 0.078), (0.012, high + 0.081), (0.010, high + 0.088), (0.016, high + 0.094), (0.016, high + 0.101), (0.008, high + 0.107), (0.0, high + 0.108)], "bell_metal", 16)
    f.vessel([(0.0, floor + 0.0015), (glass, floor + 0.0015), (glass, floor + tall * 0.5), (glass, high - 0.0015), (0.0, high - 0.0015)], None, floor + tall * 0.86, 28,
             glints=((218, 230, floor + 0.02, high - 0.02), (238, 243, floor + 0.03, high - 0.04)))
    for ring in (floor, high - 0.007):
        f.own(shape.band(shape.outline(glass + 0.0006, glass + 0.0006, sides=28), 0.0055, ring + 0.0008, ring + 0.0062), "leather", "z", None, 40.0)
    for q in range(5):
        a_ = math.radians(-90 + 36 + 72 * q)
        x, y = rods * math.cos(a_), rods * math.sin(a_)
        m.rod((x, y, low - 0.018), (x, y, high + 0.030), 0.0092, "iron_bright", 8)
        for lower, upper in ((high + 0.0125, high + 0.0235), (low - 0.0115, low + 0.0005)):
            f.own(shape.prism([(x + 0.0098 * math.cos(math.tau * (i + 0.5) / 6 + a_), y + 0.0098 * math.sin(math.tau * (i + 0.5) / 6 + a_)) for i in range(6)], lower, upper), "bell_metal", "z", None, 30.0)
    # the vent: a thin pipe out of the lid, bent back down, as on the real one
    x0, y0 = 0.046, 0.040
    path = [Vector((x0, y0, high + 0.020)), Vector((x0, y0, high + 0.075)), *arc((x0, y0 + 0.028, high + 0.090), 0.028, 180, 0, 6), Vector((x0, y0 + 0.056, high + 0.050)), Vector((x0, y0 + 0.054, high - 0.02)),
            Vector((x0 * 0.7, y0 + 0.052, floor + 0.10)), Vector((x0 * 0.4, y0 + 0.050, floor - 0.02)), Vector((0.014, 0.052, 0.985)), Vector((0.010, 0.040, 0.965))]
    f.own(shape.tube(shape.smooth(path, 0.026), 0.0048, 6), "bell_metal", "z", None, 60.0)
    f.stream(mouth, 0.085)
    f.costs = m.triangles()
    f.finish(("X", -26.0))
    f.write()


# ---------------------------------------------------------------------------------------------------- c: the balloon with a tap
# measured in the photograph (pixels from its foot and from its middle), 1 pixel = 0.523 mm
BALLOON = [(0, 118), (6, 136), (45, 173), (110, 204), (200, 232), (300, 253), (373, 258), (430, 253), (473, 237), (503, 207), (527, 168), (550, 117), (577, 80), (610, 57), (660, 45), (687, 41), (692, 48), (700, 43), (716, 47), (724, 45)]


def c(seed=9):
    f = Flask("c", seed)
    m, k = f.m, 0.000523
    floor = 0.902                                          # the slats the balloon stands on
    profile = [(0.0, 0.0)] + [(half * k, up * k) for up, half in BALLOON] + [(0.0, BALLOON[-1][0] * k)]
    f.vessel(profile, move(0, 0, floor + 0.002), floor + 0.262, 24, glints=((222, 236, 0.10, 0.262), (244, 249, 0.12, 0.24)))
    top = floor + 0.002 + BALLOON[-1][0] * k
    f.lathe([(0.0, top - 0.02), (0.0185, top - 0.02), (0.0195, top), (0.0235, top + 0.0015), (0.0225, top + 0.026), (0.019, top + 0.031), (0.0, top + 0.032)], "wood_tool", 12)
    # the frame: four posts, their heads rounded off, rails nailed on outside, as in the photograph; its legs run on to the ground
    px, py = 0.166, 0.153
    for n, (x, y) in enumerate(((-px, -py), (px, -py), (px, py), (-px, py))):
        head = 1.372 if y < 0 else 1.330
        f.bar((x, y, 0.0), (x, y, head), 0.032, 0.040, (1, 0, 0) if n % 2 else (-1, 0, 0), True, n + 1)
    front, side = turn("X", 90.0), turn("Z", 90.0) @ turn("X", 90.0)
    long, deep = 2 * px + 0.047, 2 * py + 0.036

    def rail(which, z, high, y, thick=0.015, wide=long, nails=2):
        way = 1 if y > 0 else -1
        if way < 0:
            m.board(which, wide, high, thick, move(0, y - thick / 2, z) @ front, triangles=90)
        else:
            m.block((-wide / 2, y, z - high / 2), (wide / 2, y + thick, z + high / 2), "deck", "x", edge=(0.002, 0.005), lean=0.5, number=which)
        for s in (-1, 1):
            for n in range(nails):
                m.nail((s * (px + 0.003 * n), y + way * (thick - 0.0004), z + (n - (nails - 1) / 2) * high * 0.46), (0, way, 0), 0.0135, 10)

    def slat(which, z, high, x, thick=0.014):
        way = 1 if x > 0 else -1
        m.block((min(x, x + way * thick), -deep / 2, z - high / 2), (max(x, x + way * thick), deep / 2, z + high / 2), "deck", "y", edge=(0.002, 0.005), lean=0.5, number=which)
        for t in (-1, 1):
            m.nail((x + way * (thick - 0.0004), t * py, z + 0.004 * t), (way, 0, 0), 0.0135, 10)
    outer = py + 0.0165
    rail(2, 0.870, 0.056, -outer)                          # under the balloon
    rail(5, 1.002, 0.040, -outer, nails=1)                 # before its belly, low enough that the oil shows over it
    rail(6, 0.870, 0.056, outer)
    rail(1, 1.150, 0.054, outer, nails=1)
    rail(8, 1.292, 0.050, outer)
    for s in (-1, 1):
        slat(3 + s, 0.866, 0.052, s * (px + 0.0205))
        slat(6 + s, 1.100, 0.048, s * (px + 0.0205))
        slat(0 if s < 0 else 9, 0.330, 0.050, s * (px + 0.0205))
    rail(7, 0.330, 0.050, outer)
    for n, x in enumerate((-0.128, -0.045, 0.040, 0.124)):  # the slats it stands on
        m.block((x - 0.035, -deep / 2 + 0.006, floor - 0.013), (x + 0.035, deep / 2 - 0.006, floor), "deck", "y", edge=(0.002, 0.004), lean=0.0, number=n + 2)
    # the tap: a leather bush in the glass, a brass nut, the cock with its plug across, the spout, and a tail of flat iron that the lantern pushes back
    z, y0 = floor + 0.058, -0.0965
    out = Matrix.Translation((0, y0, z)) @ turn("X", 90.0)       # along -y
    f.lathe([(0.0, -0.010), (0.019, -0.010), (0.0205, 0.000), (0.0215, 0.010), (0.0175, 0.013), (0.0, 0.013)], "leather", 14, out)
    f.own(shape.prism([(0.0165 * math.cos(math.tau * (i + 0.5) / 6), 0.0165 * math.sin(math.tau * (i + 0.5) / 6)) for i in range(6)], 0.0125, 0.0235), "bell_metal", "z", out, 30.0)
    f.lathe([(0.0, 0.020), (0.0088, 0.020), (0.0088, 0.108), (0.0125, 0.110), (0.0125, 0.117), (0.0, 0.117)], "bell_metal", 10, out)
    cock = y0 - 0.136
    f.lathe([(0.0, 0.112), (0.0125, 0.112), (0.0165, 0.120), (0.0185, 0.136), (0.0165, 0.152), (0.0105, 0.159), (0.0, 0.159)], "bell_metal", 14, out)
    across = Matrix.Translation((0, cock, z)) @ turn("Y", 90.0)
    f.lathe([(0.0, -0.024), (0.0125, -0.024), (0.0135, -0.019), (0.0135, 0.019), (0.0125, 0.024), (0.0, 0.024)], "bell_metal", 12, across)
    nose = Matrix.Translation((0, cock - 0.006, z - 0.003)) @ turn("X", 90.0 + 38.0)
    f.lathe([(0.0, 0.0), (0.0120, 0.0), (0.0120, 0.018), (0.0148, 0.020), (0.0148, 0.030), (0.0112, 0.033), (0.0098, 0.060), (0.0074, 0.112), (0.0092, 0.114), (0.0092, 0.122), (0.0044, 0.122), (0.0044, 0.116), (0.0, 0.116)],
            "bell_metal", 12, nose)
    mouth = nose @ Vector((0, 0, 0.123))
    f.lathe([(0.0, 0.020), (0.0092, 0.020), (0.0092, 0.034), (0.0125, 0.036), (0.0125, 0.0435), (0.0085, 0.046), (0.0, 0.046)], "bell_metal", 10, across, "tap")
    f.lathe([(0.0, -0.034), (0.0070, -0.034), (0.0085, -0.031), (0.0085, -0.022), (0.0, -0.022)], "iron_bright", 8, across, "tap")
    tail = m.strap([(0.040, cock + 0.030, z + 0.040), (0.040, cock + 0.016, z + 0.020), (0.040, cock, z), (0.040, cock - 0.024, z - 0.032), (0.036, cock - 0.044, z - 0.062), (0.020, cock - 0.054, z - 0.084)], 0.015, 0.0035,
                   side=(1, 0, 0), taper=[0.6, 0.8, 1.15, 0.9, 1.0, 1.0])
    plate = m.solid(shape.hewn((-0.034, -0.002, -0.018), (0.034, 0.002, 0.018), m.chance, edge=(0.003, 0.006), lean=0.3), "iron", by=Matrix.Translation((0.0, cock - 0.0585, z - 0.094)) @ turn("X", 28.0), crease=30.0)
    ball = m.solid(shape.lathe([(0.0, -0.011), (0.008, -0.009), (0.0115, 0.0), (0.008, 0.009), (0.0, 0.011)], 10), "iron", by=move(0.040, cock + 0.035, z + 0.049), crease=60.0)
    f.to("tap", tail, plate, ball)
    f.origins["tap"] = Vector((0, cock, z))
    f.stream(mouth, 0.085)
    f.costs = m.triangles()
    f.finish(("X", 17.0))
    f.write()


# ---------------------------------------------------------------------------------------------------- at night, for make/look_night.py
PLACE = Matrix.Translation((-2.7, -1.7, 0.0)) @ turn("Z", 168.0)     # left of the paving, its mouth toward the bridge; the warden fills the lantern standing on the paving, the dark gorge behind the glass
FILLS = (-2.034, -1.665)                                 # there stand his feet then, and he looks along -x: MOUTH and SPOUT in make/arms_moves.py, as this flask stands


def at_night(name, k):
    """Puts a flask at the town pier; k = 1: it has been used up; k = 2: half of it has run into the lantern that the warden holds under it. Its glass has a
    rim and light shines through its oil, as the game's materials should do it: the two flat colours of tools/ink.py say neither."""
    import ink
    import night
    glass, oil = through(ink)
    for item in night.stand(bpy.context.scene.collection, name, PLACE):
        word = item.name.split(".")[0]
        if word in (("stream",), ("stream", "oil"), ())[k]:
            bpy.data.objects.remove(item)
        elif word in ("glass", "oil"):
            item.data = item.data.copy()
            for slot in item.material_slots:
                if slot.material.name.startswith(("ink glass", "ink oil")):
                    slot.material = glass if word == "glass" else oil
            if k == 2 and word == "oil":
                item.scale.z = 0.5
    if k == 2:
        import hands
        before = night.carry

        def carry(world):
            night.carry = before                                 # only for this one picture
            return hands.take(world, "arms", "flask_fill", 1.8).hold
        night.carry = carry


def through(ink, lamp=(0.0, -3.1, 2.9)):
    """Glass that shows its outline; oil as a body that the lamp shines through: brightest on the side away from it, deep where one looks through much of it."""
    if "lit oil" in bpy.data.materials:
        return bpy.data.materials["lit glass"], bpy.data.materials["lit oil"]
    glass, net = ink._empty("lit glass")
    glass.surface_render_method = "BLENDED"
    shine, clear_, both, out = (net.node(n) for n in ("ShaderNodeEmission", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader", "ShaderNodeOutputMaterial"))
    edge = ink.Wire(net, net.node("ShaderNodeLayerWeight").outputs["Facing"])
    net.join((0.34, 0.25, 0.14), shine.inputs["Color"])
    net.join(0.07 + 0.80 * edge * edge * edge, both.inputs[0])
    for a, b in ((clear_.outputs[0], both.inputs[1]), (shine.outputs[0], both.inputs[2]), (both.outputs[0], out.inputs["Surface"])):
        net.tree.links.new(a, b)
    oil, net = ink._empty("lit oil")
    space, view = net.node("ShaderNodeNewGeometry"), net.node("ShaderNodeCameraData")
    point, way, see = (ink.Wire(net, space.outputs[n], True) for n in ("Position", "Normal", "Incoming"))
    away = net.unit(point - Vector(lamp))
    much = net.clip(0.5 + 0.62 * net.dot(way, away))
    deep = net.clip(net.dot(way, see))
    level = net.clip(way.net.split(way)[2] * 1.6 - 0.9)            # the level itself mirrors the lamp's light a little
    light = (0.20 + 0.95 * much * much) * (0.45 + 0.55 * deep) + 0.35 * level
    air = net.call(ink.Night.one.air, point=point, see=see, far=ink.Wire(net, view.outputs["View Distance"]))
    seen = light * Vector((1.02, 0.365, 0.022))
    ink._shown(net, seen * (1.0 - air["veil"]) + air["air"], air["air"], 0.0)
    return glass, oil


if __name__ == "__main__":
    for word in sys.argv[sys.argv.index("--") + 1:] or "abc":
        {"a": a, "b": b, "c": c}[word]()
    print("mouths:", MOUTH)
