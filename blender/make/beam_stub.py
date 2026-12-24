"""beam_stub_a and beam_stub_b: what a fallen section leaves at its neighbours for the rest of the night: a torn end of the side beam, still held by its iron band and the key.

    ../ink/light.sh timeout 300 ../blender-5.2.6/blender --background --factory-startup --python-exit-code 1 --python make/beam_stub.py              both, and their checks
    ... -- a quick            only this one, without the nine pictures
The finish: ../ink/dress_turn.sh beam_stub_a beam_stub_b

After real things: how squared bridge timbers break, in photographs that nobody has to ask for (all public domain in the USA):
   A. N. Talbot, "Tests of Timber Beams", University of Illinois Bulletin 41, 1909, plates 1 to 8, twenty-four stringers of railway bridges after failure, https://archive.org/details/testsoftimberbea00talbrich
   S. J. Record, "The Mechanical Properties of Wood", 1914, figure 17 (the six ways in which a beam breaks), figure 18, figure 20 (torn hickory, U. S. Forest Service), https://www.gutenberg.org/ebooks/12299
What one sees there and would not have invented: a timber does not break across. The tear runs along the grain for two or three times its height, steps across at one ragged place, and runs along again
in another layer. On the side that was pulled long laths come out, flat, as wide as a hand, each torn off slantwise at another length; on the side that was pressed it is short and crushed. Inside it is
pale: the gray is only the skin.
Here the half beam swung down on this end like a door before it tore: so the upper side was pulled, and the long laths point into the gap at the top, bent down a little; below it is short.

The wood is the finished beam itself (make/side_beam.py), so nobody sees the change; the torn faces are fresh split wood: `split_wood`, mixed by make/look_wedge.py from "Silver Oak Veneer 01",
Poly Haven, CC0. Post and rope are the finished ones as well (make/rail_post.py, rail_rope.py).

Letter a is the end at y -2.5 of a side_beam, letter b the one at y 2.5, both with the side_beam's own origin and turn: put them where the beam stood. So the two stubs at one edge of the gap are
never alike: at a the post still stands, askew, and the torn end of the rail's rope hangs from it (part `rope`); at b the post has broken off over the deck.

make/section_break.py takes all of it from here: there the same ends tear off, and come to rest exactly so (left()).
"""
import math
import pathlib
import random
import sys

HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(HERE / "tools"), str(HERE / "make")]
import numpy as np

NAME = "beam_stub"
END = 2.5                                                # half a side_beam
SIGN = {"a": -1.0, "b": 1.0}
BOX = (0.150, 0.172)                                     # half the size of a tear across: a little more than the timber
RAIL = 1.23                                              # the rope's middle over the beam's


# ------------------------------------------------------------------------------------------------ the tear
class Tear:
    """How a timber along y comes apart: one surface through its whole section, y at each (x, z), made of laths that end at different lengths.

    rows: the laths in layers from the top down: [(how thick, [(share of the width, y), ...]), ...]; box: half the size across. Where a lath is longer than those beside it, its end is a chisel or a point;
    where it is shorter, the other half's lath is: so the two halves fit into each other."""

    def __init__(self, seed, rows, box=BOX, taper=(0.035, 0.085), slant=0.030, inset=0.0030, flat=0.40):
        from mathutils import Vector
        from mathutils.geometry import delaunay_2d_cdt
        c = random.Random(seed)
        self.box = box
        deep = np.cumsum([0.0] + [r[0] for r in rows])
        deep = box[1] - deep / deep[-1] * 2 * box[1]
        seeds, long = [], []
        for (_t, laths), high, low in zip(rows, deep, deep[1:]):
            cuts = np.cumsum([0.0] + [w for w, _y in laths])
            cuts = -box[0] + cuts / cuts[-1] * 2 * box[0]
            for (_w, y), a, b in zip(laths, cuts, cuts[1:]):
                seeds.append(((a + b) / 2 + c.uniform(-0.007, 0.007), (high + low) / 2 + c.uniform(-0.005, 0.005)))
                long.append(y)
        seeds = np.array(seeds) * (flat, 1.0)            # measured so, a lath is as wide as it is thick
        points, high, lines = [], [], []
        self.laths = []                                  # (x, z, y, which way it points, its size), for the splinters on it
        for k, p in enumerate(seeds):
            ring, beside = [np.array(q) for q in ((-box[0] * flat, -box[1]), (box[0] * flat, -box[1]), (box[0] * flat, box[1]), (-box[0] * flat, box[1]))], []
            for j, q in enumerate(seeds):
                if j != k:
                    way = (q - p) / np.linalg.norm(q - p)    # the line half way, drawn in by `inset`: so two laths' edges never cross
                    new = clipped(ring, (p + q) / 2 - way * inset * math.hypot(way[0] * flat, way[1]), way)
                    if len(new) != len(ring) or any(np.abs(a - b).max() > 1e-9 for a, b in zip(new, ring)):
                        beside.append(j)
                    ring = new
            ring = plain([r / (flat, 1.0) for r in ring])
            middle, size = np.mean(ring, 0), np.ptp(np.array(ring), axis=0)
            y, way = long[k], 1.0 if long[k] >= np.mean([long[j] for j in beside]) else -1.0
            lean = np.array((c.uniform(-1, 1) * slant / max(size[0], 0.03), c.uniform(-0.6, 0.6) * slant / max(size[1], 0.02)))
            far = c.uniform(*taper)
            height = lambda q: y + float(lean @ (q - middle)) + c.uniform(-0.006, 0.006)
            start = len(points)
            points += ring
            high += [height(q) - way * far for q in ring]
            lines += [(start + i, start + (i + 1) % len(ring)) for i in range(len(ring))]
            tip = middle + size * (c.uniform(-0.20, 0.20), c.uniform(-0.12, 0.12))
            share = np.array((c.uniform(0.30, 0.62), c.uniform(0.40, 0.62)))
            small = []
            for q in ring:                               # its end, narrower and to one side
                r = tip + (q - middle) * share
                if all(np.hypot(*(r - s)) > 0.006 for s in small):
                    small.append(r)
            if len(small) >= 3 and size.min() > 0.012:
                start = len(points)
                points += small
                high += [height(q) + way * c.uniform(-0.010, 0.012) for q in small]
                lines += [(start + i, start + (i + 1) % len(small)) for i in range(len(small))]
            self.laths.append((float(tip[0]), float(tip[1]), y, way, size))
        verts, _edges, faces, whose, _e, _f = delaunay_2d_cdt([Vector((float(p[0]), float(p[1]))) for p in points], lines, [], 0, 1e-6)
        self.points = np.array([(v.x, v.y) for v in verts])
        near = lambda p: high[int(np.argmin([np.hypot(p[0] - q[0], p[1] - q[1]) for q in points]))]
        self.high = np.array([np.mean([high[i] for i in w]) if w else near(v) for v, w in zip(self.points, whose)])
        self.faces = [tuple(f) for f in faces if abs(area([self.points[i] for i in f])) > 1e-10]

    def at(self, x, z):
        """y of the tear at this place of the section."""
        for f in self.faces:
            a, b, c = (self.points[i] for i in f)
            d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            u, v = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (z - c[1])) / d, ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (z - c[1])) / d
            if min(u, v, 1 - u - v) >= -1e-6:
                return float(u * self.high[f[0]] + v * self.high[f[1]] + (1 - u - v) * self.high[f[2]])
        return float(self.high.mean())

    def tool(self, way, slot, count, far=8.0, start=0.0):
        """A closed solid: all that lies beyond the tear toward `way` (1: +y, -1: -y). Its faces have material `slot`, one of `count`."""
        import bmesh
        import bpy
        made = bmesh.new()
        layer = made.loops.layers.uv.new("UVMap")
        made.loops.layers.float_vector.new("keep")       # (0, 0, 0): shaded as its creases say
        verts = [made.verts.new((x, h, z)) for (x, z), h in zip(self.points, self.high)]
        for f in self.faces:
            made.faces.new([verts[i] for i in f])
        rim = [e for e in made.edges if len(e.link_faces) == 1]
        back = {v: made.verts.new((v.co.x, way * far, v.co.z)) for e in rim for v in e.verts}
        beside = {}
        for e in rim:
            a, b = e.verts
            made.faces.new((a, b, back[b], back[a]))
            beside.setdefault(a, []).append(b)
            beside.setdefault(b, []).append(a)
        loop, step = [rim[0].verts[0]], rim[0].verts[1]
        while step is not loop[0]:
            loop.append(step)
            step = next(v for v in beside[step] if v is not loop[-2])
        made.faces.new([back[v] for v in loop])
        bmesh.ops.triangulate(made, faces=made.faces[:])
        bmesh.ops.recalc_face_normals(made, faces=made.faces[:])
        made.normal_update()
        for face in made.faces:
            face.material_index = slot
            n = face.normal
            for corner in face.loops:
                p = corner.vert.co
                if abs(n.y) > 0.86:                      # torn right across: the ends of the fibres
                    corner[layer].uv = (0.11 + 0.35 * p.z + start, 0.17 + p.x)
                else:
                    corner[layer].uv = (p.y + start, 0.23 + (p.x if abs(n.z) > abs(n.x) else p.z + 0.31))
        mesh = bpy.data.meshes.new("tear")
        made.to_mesh(mesh)
        made.free()
        for _k in range(count):
            mesh.materials.append(None)
        item = bpy.data.objects.new("tear", mesh)
        bpy.context.scene.collection.objects.link(item)
        return item


def area(ring):
    return 0.5 * sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, list(ring[1:]) + [ring[0]]))


def clipped(ring, spot, out):
    """What is left of a polygon on the near side of the line through `spot` that looks to `out`."""
    kept = []
    for a, b in zip(ring, ring[1:] + ring[:1]):
        one, two = float((a - spot) @ out), float((b - spot) @ out)
        if one <= 0:
            kept.append(a)
        if (one < 0) != (two < 0) and abs(one - two) > 1e-12:
            kept.append(a + (b - a) * (one / (one - two)))
    return kept


def plain(ring):
    """The polygon without corners that lie nearer than 6 mm to the one before."""
    out = []
    for q in ring:
        if not out or np.linalg.norm(q - out[-1]) > 0.006:
            out.append(q)
    if len(out) > 3 and np.linalg.norm(out[0] - out[-1]) < 0.006:
        out.pop()
    return out


# ------------------------------------------------------------------------------------------------ the finished pieces, and cutting them
def whole(home, name, at=None):
    """A finished model of out/ as one object, moved by the matrix `at`; its own shading kept in "keep", its materials by their plain names."""
    import bmesh
    import bpy
    import kit
    items = [o for o in kit._import(kit.OUT / (name + ".glb")) if o.type == "MESH"]
    assert len(items) == 1, "%s: %d objects" % (name, len(items))
    item, mesh = items[0], items[0].data
    normals = np.empty(len(mesh.loops) * 3, dtype=np.float32)
    mesh.corner_normals.foreach_get("vector", normals)
    if mesh.attributes.get("custom_normal") is not None:
        mesh.attributes.remove(mesh.attributes["custom_normal"])
    mesh.attributes.new("keep", "FLOAT_VECTOR", "CORNER").data.foreach_set("vector", normals)
    mesh.uv_layers[0].name = "UVMap"
    while len(mesh.uv_layers) > 1:
        mesh.uv_layers.remove(mesh.uv_layers[-1])
    for colours in list(mesh.color_attributes):
        mesh.color_attributes.remove(colours)
    made = bmesh.new()
    made.from_mesh(mesh)
    bmesh.ops.remove_doubles(made, verts=made.verts, dist=2e-5)
    made.to_mesh(mesh)
    made.free()
    for slot in item.material_slots:
        plain = slot.material.name.split(".")[0]
        known = next((m for m in bpy.data.materials if m.name == plain and m is not slot.material), None)
        if known is None:
            slot.material.name = plain
        else:
            for key in slot.material.keys():             # how many metres its photograph covers
                known[key] = slot.material[key]
            slot.material = known
    if at is not None:
        moved(item, at)
    for old in list(item.users_collection):
        old.objects.unlink(item)
    home.objects.link(item)
    item.name = mesh.name = name
    return item


def kept(item, new=None):
    """The shading that a piece brings with it, a row for each corner; `new`: puts it there."""
    layer = item.data.attributes.get("keep")
    if layer is None:
        return None
    if new is not None:
        layer.data.foreach_set("vector", new.astype(np.float32).ravel())
        return new
    out = np.empty(len(item.data.loops) * 3, dtype=np.float32)
    layer.data.foreach_get("vector", out)
    return out.reshape(-1, 3)


def moved(item, by):
    """Moves the corners themselves, their shading with them."""
    item.data.transform(by)
    now = kept(item)
    if now is not None:
        kept(item, now @ np.array(by.to_3x3().normalized()).T)
    return item


def spots(item):
    out = np.empty(len(item.data.vertices) * 3, dtype=np.float32)
    item.data.vertices.foreach_get("co", out)
    return out.reshape(-1, 3).astype(float)


def posed(item, shares, moves):
    """Bends a piece as its bones would: `shares`: {bone: how much each corner follows it}, `moves`: {bone: its move, 4 x 4}. The same sum as in the game."""
    p, new, turn = spots(item), 0.0, 0.0
    for bone, much in shares.items():
        by = np.array(moves[bone])
        new = new + much[:, None] * (p @ by[:3, :3].T + by[:3, 3])
        turn = turn + much[:, None, None] * by[:3, :3]
    item.data.vertices.foreach_set("co", new.astype(np.float32).ravel())
    now = kept(item)
    if now is not None:
        at = np.empty(len(item.data.loops), dtype=np.int32)
        item.data.loops.foreach_get("vertex_index", at)
        n = np.einsum("nij,nj->ni", turn[at], now)
        size = np.linalg.norm(n, axis=1, keepdims=True)
        kept(item, np.where(size > 1e-6, n / np.maximum(size, 1e-6), 0.0))
    item.data.update()
    return item


def loose(item):
    """Its separate pieces as objects, the largest first. The object itself is gone."""
    import bpy
    bpy.ops.object.select_all(action="DESELECT")
    item.select_set(True)
    bpy.context.view_layer.objects.active = item
    before = set(bpy.data.objects)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.separate(type="LOOSE")
    bpy.ops.object.mode_set(mode="OBJECT")
    return sorted([item] + [o for o in bpy.data.objects if o not in before], key=lambda o: -len(o.data.polygons))


def copied(item):
    """One more of it."""
    new = item.copy()
    new.data = item.data.copy()
    for home in item.users_collection:
        home.objects.link(new)
    return new


def fresh(item):
    """The slot of the fresh wood in this piece."""
    import base
    import look_wedge
    material = base.use("split_wood", look_wedge.WOOD)
    if material.name not in [m.name for m in item.data.materials]:
        item.data.materials.append(material)
    return [m.name for m in item.data.materials].index(material.name)


def cut(item, tear, way, start=0.0, by=None):
    """Tears off what lies beyond the tear toward `way`. `by`: where the tear stands, when it is not at the origin (a matrix)."""
    slot = fresh(item)
    tool = tear.tool(way, slot, len(item.data.materials), start=start)
    if by is not None:
        tool.data.transform(by)
    return carved(item, tool)


def carved(item, tool, how="DIFFERENCE"):
    """The piece without the tool, or (INTERSECT) what of it lies in the tool. The tool goes."""
    import bpy
    import kit
    while len(tool.data.materials) < len(item.data.materials):
        tool.data.materials.append(None)
    for k, one in enumerate(item.data.materials):        # the same slots on both sides, or the cut adds an empty one
        tool.data.materials[k] = one
    change = item.modifiers.new("cut", "BOOLEAN")
    change.operation, change.solver, change.object = how, "MANIFOLD", tool
    bpy.context.view_layer.update()
    bpy.context.view_layer.objects.active = item
    bpy.ops.object.modifier_apply(modifier=change.name)
    bpy.data.objects.remove(tool, do_unlink=True)
    assert len(item.data.polygons) > 3, "the cut left nothing of " + item.name
    kit.crisp(item, 30.0)
    return item


def blade(home, rows, tip, start=0.0, name="splinter"):
    """A long splinter of split wood: rings of four corners from its root on, then its tip."""
    import base
    import bmesh
    import bpy
    import kit
    import look_wedge
    made = bmesh.new()
    rings = [[made.verts.new(p) for p in ring] for ring in rows]
    end = made.verts.new(tip)
    made.faces.new(rings[0])
    for one, two in zip(rings, rings[1:]):
        for i in range(4):
            made.faces.new((one[i], one[(i + 1) % 4], two[(i + 1) % 4], two[i]))
    for i in range(4):
        made.faces.new((rings[-1][i], rings[-1][(i + 1) % 4], end))
    bmesh.ops.triangulate(made, faces=made.faces[:])
    bmesh.ops.recalc_face_normals(made, faces=made.faces[:])
    made.normal_update()
    layer = made.loops.layers.uv.new("UVMap")
    for face in made.faces:
        for loop in face.loops:
            p = loop.vert.co
            loop[layer].uv = (p.y + start, 0.2 + start + (p.x if abs(face.normal.z) > abs(face.normal.x) else p.z))
    mesh = bpy.data.meshes.new(name)
    made.to_mesh(mesh)
    made.free()
    mesh.materials.append(base.use("split_wood", look_wedge.WOOD))
    item = bpy.data.objects.new(name, mesh)
    home.objects.link(item)
    kit.crisp(item, 35.0)
    return item


def slivers(home, tear, way, count, seed, long=(0.05, 0.13), wide=(0.010, 0.021), timber=(0.125, 0.15), where=None):
    """Splinters that stand out of the ends of the longest laths, flat and pointed. way: 1 when the wood lies toward -y and they point to +y."""
    from mathutils import Vector
    c, out = random.Random(seed), []
    laths = [(k, one) for k, one in enumerate(tear.laths) if one[3] == way and abs(one[0]) < timber[0] - 0.012 and abs(one[1]) < timber[1] - 0.010 and (where is None or where(one[0], one[1]))]
    laths.sort(key=lambda one: -one[1][2] * way)
    for k in range(count):
        number, (x, z, _y, _w, size) = laths[k % len(laths)]
        x, z = x + c.uniform(-0.30, 0.30) * size[0], z + c.uniform(-0.15, 0.15) * size[1]
        x, z = max(-timber[0] + 0.012, min(timber[0] - 0.012, x)), max(-timber[1] + 0.008, min(timber[1] - 0.008, z))
        far, w, t = c.uniform(*long), c.uniform(*wide), c.uniform(0.0022, 0.0040)
        root = tear.at(x, z) - way * 0.030
        side, rise, roll = c.uniform(-0.16, 0.16), c.uniform(-0.12, 0.20), c.uniform(-0.5, 0.5)
        rows = []
        for s, thin in ((0.0, 1.0), (0.42, 0.80), (0.78, 0.42)):
            m = Vector((x + side * far * s, root + way * (far + 0.030) * s, z + rise * far * s * s))
            a, u = Vector((math.cos(roll), 0, math.sin(roll))) * w * thin, Vector((-math.sin(roll), 0, math.cos(roll))) * t * (0.6 + 0.4 * thin)
            shift = Vector((w * 0.5 * (1 - thin) * (1 if k % 2 else -1), 0, 0))
            rows.append([m + shift + p for p in (-a - u, a - u, a + u, -a + u)])
        out.append(blade(home, rows, (x + side * far + w * 0.45 * (1 if k % 2 else -1), root + way * (far + 0.030), z + rise * far), 0.13 * k))
        out[-1]["lath"] = number                         # it hangs as that lath hangs
    return out


# ------------------------------------------------------------------------------------------------ the two ends
# how far from the timber's end each lath reaches, from the top layer down, from the deck's side (-x) to the abyss
LATHS = {"a": [(0.030, [(0.30, 0.250), (0.28, 0.415), (0.42, 0.300)]), (0.032, [(0.52, 0.365), (0.48, 0.255)]), (0.030, [(0.22, 0.450), (0.45, 0.290), (0.33, 0.385)]), (0.040, [(0.40, 0.270), (0.35, 0.330), (0.25, 0.225)]),
               (0.045, [(0.30, 0.300), (0.40, 0.210), (0.30, 0.260)]), (0.050, [(0.55, 0.200), (0.45, 0.245)]), (0.055, [(0.35, 0.235), (0.35, 0.185), (0.30, 0.215)])],
         "b": [(0.028, [(0.44, 0.385), (0.26, 0.225), (0.30, 0.295)]), (0.034, [(0.30, 0.270), (0.40, 0.435), (0.30, 0.350)]), (0.036, [(0.60, 0.315), (0.40, 0.240)]), (0.040, [(0.28, 0.365), (0.32, 0.230), (0.40, 0.285)]),
               (0.048, [(0.45, 0.215), (0.55, 0.265)]), (0.050, [(0.30, 0.245), (0.40, 0.190), (0.30, 0.230)]), (0.050, [(0.50, 0.180), (0.50, 0.215)])]}
JOINT = {"a": -END + 0.255, "b": END - 0.265}            # about where the halves hang before they tear off
POST = [(0.022, [(1.0, 0.030)]), (0.018, [(0.55, 0.105), (0.45, -0.010)]), (0.020, [(0.40, -0.030), (0.60, 0.060)]), (0.020, [(0.62, 0.150), (0.38, 0.040)]), (0.022, [(0.45, 0.020), (0.55, 0.110)])]      # the post at b: its laths, from the side toward the gap, which was pressed, to the back, which was pulled
BROKEN = 0.43                                            # where, over the beam's middle

_tears = {}


def tear(which):
    """The tear of a letter, or of the post ("post"), made once."""
    if which not in _tears:
        if which == "post":
            _tears[which] = Tear(9, [(t, laths) for t, laths in POST], (0.066, 0.066), (0.020, 0.055), 0.020, 0.0022, 0.75)
        else:
            s = SIGN[which]
            _tears[which] = Tear(8 if which == "a" else 13, [(t, [(w, s * (END - y)) for w, y in laths]) for t, laths in LATHS[which]])
    return _tears[which]


STUMP = lambda: _matrix((0.125, 2.45, BROKEN), ((1, 0, 0), (0, 0, -1), (0, 1, 0)))        # the tear of the post at b: its y is up the post, its z looks into the gap: there it was pressed


def _matrix(spot, turn=((1, 0, 0), (0, 1, 0), (0, 0, 1))):
    from mathutils import Matrix
    return Matrix.Translation(spot) @ Matrix(turn).to_4x4()


DROOP = 24.0                                             # degrees: how far a lath hangs down that is all but off
HANG = {"a": (0.10, 0.42, 0.16, 0.75, 0.12, 0.30, 0.10, 0.95, 0.15, 0.05, 0.25, 0.05, 0.0, 0.10, 0.0, 0.05, 0.0, 0.05, 0.0),      # for each lath: how much of that it hangs
        "b": (0.50, 0.08, 0.12, 0.10, 0.28, 1.0, 0.20, 0.05, 0.60, 0.05, 0.15, 0.0, 0.10, 0.0, 0.0, 0.05, 0.0, 0.0)}
LEAN = (9.0, -3.0)                                       # degrees: how far the post at a leans into the gap, and inward
ROPE = (0.0, 0.10, 0.18, 0.25, 0.32, 0.40, 0.50, 0.64, 0.82, 1.02)       # metres along the rope from the section's end: a bone at each
HANGS = 1.02                                             # so much of the rope is left


def lath_shares(letter, p, number=None):
    """How much each place of a torn end follows the bone `lath`; `number`: all of it as this lath."""
    far = END - SIGN[letter] * p[:, 1]
    laths = np.array([(x * 0.45, z) for x, z, _y, _w, _s in tear(letter).laths])
    mine = np.full(len(p), number) if number is not None else np.hypot(p[:, None, 0] * 0.45 - laths[None, :, 0], p[:, None, 2] - laths[None, :, 1]).argmin(1)
    return np.clip((far - 0.215) / 0.21, 0.0, 1.0) ** 1.3 * np.array(HANG[letter])[mine]


def rope_shares(letter, p):
    """{bone: how much}, by the distance along the rope."""
    u = np.clip(END - SIGN[letter] * p[:, 1], ROPE[0], ROPE[-1])
    return {"rope_%d" % k: np.interp(u, ROPE, np.eye(len(ROPE))[k]) for k in range(len(ROPE))}


def droop(letter, degrees=DROOP):
    """The move of the bone `lath`: the laths of an end hang down by so much."""
    from mathutils import Matrix, Vector
    pivot = Vector((0.0, SIGN[letter] * (END - 0.150), 0.0))
    return Matrix.Translation(pivot) @ Matrix.Rotation(math.radians(SIGN[letter] * degrees), 4, "X") @ Matrix.Translation(-pivot)


def leaning(letter, much=1.0):
    """The move of the post at a: askew, its bolt has torn a longer hole."""
    from mathutils import Matrix, Vector
    s = SIGN[letter]
    bolt = Vector((0.125, s * 2.45, 0.092))
    return (Matrix.Translation(bolt + Vector((0.0, -s * 0.022, -0.008)) * much) @ Matrix.Rotation(math.radians(s * LEAN[0] * much), 4, "X")
            @ Matrix.Rotation(math.radians(LEAN[1] * much), 4, "Y") @ Matrix.Translation(-bolt))


SADDLE = lambda letter: (0.125, SIGN[letter] * (2.45 - 0.030), RAIL + 0.004)                     # where the rope bends over the head of the post


def left(letter):
    """How it all comes to rest: {bone: its move, 4 x 4}, in the side_beam's axes."""
    from mathutils import Matrix, Vector
    s = SIGN[letter]
    out = {"end": Matrix(), "fray": Matrix()}
    out["lath"] = droop(letter)
    if letter == "b":
        return out
    lean = leaning(letter)
    out["post"] = lean
    # the rope: from the neighbour's end to the saddle, over its edge, and down
    first = np.array((0.125, s * END, RAIL))
    saddle = np.array(lean @ Vector(SADDLE(letter)))
    run = saddle - first
    level = np.linalg.norm(run)
    flat = run / level
    fine = np.linspace(0.0, ROPE[-1], 511)
    line, ways = [first], []
    for a in fine[:-1]:
        t = np.clip((a - level + 0.01) / 0.24, 0.0, 1.0)
        turn = math.radians(86.0) * t * t * (3 - 2 * t) - 0.09 * math.sin((a - level) * 6.0) * t
        dip = math.asin(-flat[2])
        ways.append((flat * (1 - t) + np.array((0.0, -s, 0.0)) * t, dip * (1 - t) + turn))
        way = ways[-1][0] * (1, 1, 0)
        way = way / np.linalg.norm(way) * math.cos(ways[-1][1]) + np.array((0.0, 0.0, -math.sin(ways[-1][1])))
        line.append(line[-1] + way * (fine[1] - fine[0]))
    ways.append(ways[-1])
    for k, u in enumerate(ROPE):
        n = int(round(u / ROPE[-1] * 510))
        aside, down = ways[n]
        side = math.atan2(aside[0], -s * aside[1])
        turn = Matrix.Rotation(-s * -side, 4, "Z") @ Matrix.Rotation(s * down, 4, "X")
        out["rope_%d" % k] = Matrix.Translation(Vector(line[n])) @ turn @ Matrix.Translation(-Vector((0.125, s * (END - u), RAIL)))
    return out


def torn_rope(home, end, seed, many=3, long=(0.09, 0.19), thick=0.0175, lay=0.30, row="strand"):
    """The strands of a rope that has parted, at `end` (a matrix: z along the rope, out of it): each unlaid a little further than the other, its yarns torn at different lengths. [object]"""
    import rail_rope
    from mathutils import Vector
    c, out = random.Random(seed), []
    for k in range(many):
        a0, far, wide = math.tau * k / many + 0.4, c.uniform(*long), c.uniform(0.35, 0.95)
        rows = []
        for n in range(5):
            t = n / 4.0
            a, r = a0 - math.tau * far * t / lay * 0.9, 0.018 + 0.026 * t ** 1.4 * (0.6 + wide)
            rows.append((end @ Vector((r * math.cos(a), r * math.sin(a), -0.030 + (far + 0.030) * t)), (end.to_3x3() @ Vector((math.cos(a), math.sin(a), 0.0))).normalized(), 1.0 - 0.35 * t))
        out.append(rail_rope.hemp(home, rail_rope.strand(rows, thick, thick * 0.9, rail_rope.ROUND, row, 0.3 * k, True), "strand"))
        for j in range(2):                               # yarns that stand off
            b, reach = a0 + c.uniform(0.6, 2.4) * (1 if j else -1), far * c.uniform(0.5, 1.25)
            line, open_ = [], 0.030 + 0.030 * c.random()
            for n in range(4):
                t = n / 3.0
                r = 0.018 + open_ * t ** 1.3
                line.append((end @ Vector((r * math.cos(b + 0.5 * t), r * math.sin(b + 0.5 * t), -0.020 + (reach + 0.020) * t)), (end.to_3x3() @ Vector((math.cos(b), math.sin(b), 0.0))).normalized(), 1.0 - 0.3 * t))
            out.append(rail_rope.hemp(home, rail_rope.strand(line, 0.0048, 0.0042, rail_rope.SHARP, row, 0.4 * j, True), "yarn"))
    return out


def rope_cut(home, letter, keep=1.0):
    """The rail's rope, cut where it parted. keep 1: the piece that stays on the post at this end; -1: the other. Straight, in the side_beam's axes, without its torn strands."""
    import bmesh
    s = SIGN[letter]
    item = whole(home, "rail_rope", _matrix((0.125, 0.0, RAIL)))
    made = bmesh.new()
    made.from_mesh(item.data)
    bmesh.ops.bisect_plane(made, geom=made.verts[:] + made.edges[:] + made.faces[:], dist=1e-5, plane_co=(0, s * (END - HANGS), 0), plane_no=(0, -s * keep, 0), clear_outer=True)
    bmesh.ops.holes_fill(made, edges=[e for e in made.edges if e.is_boundary], sides=0)
    bmesh.ops.triangulate(made, faces=[f for f in made.faces if len(f.verts) > 3])
    made.to_mesh(item.data)
    made.free()
    return item


def rope_end(letter, keep=1.0):
    """The matrix of its cut end: z along the rope, out of it."""
    s = SIGN[letter] * keep
    return _matrix((0.125, SIGN[letter] * (END - HANGS), RAIL), ((1, 0, 0), (0, 0, -s), (0, s, 0)))


def pieces(home, letter, beam="a"):
    """Everything of one end as it is before it moves: [(part, object, {bone: how much each corner follows it})], in the side_beam's own axes."""
    import bpy
    s = SIGN[letter]
    wood, *irons = loose(whole(home, "side_beam_" + beam))
    out = []
    for item in list(irons):
        if min(v.co.y * s for v in item.data.vertices) < END - 0.20:
            irons.remove(item)
            bpy.data.objects.remove(item, do_unlink=True)
    cut(wood, tear(letter), -s, 0.7 if letter == "b" else 0.0)
    all_of = lambda item, bone: {bone: np.ones(len(item.data.vertices))}
    for item in [wood, *slivers(home, tear(letter), -s, 5, 31 if s < 0 else 33, where=lambda x, z: z > -0.05)]:
        much = lath_shares(letter, spots(item), item.get("lath"))
        out.append(("", item, {"lath": much, "end": 1.0 - much}))
    out += [("", item, all_of(item, "end")) for item in irons]
    post = whole(home, "rail_post_" + letter, _matrix((0.125, s * 2.45, 0.78)))
    if letter == "a":
        out.append(("", post, all_of(post, "post")))
        rope = rope_cut(home, letter)
        out.append(("rope", rope, rope_shares(letter, spots(rope))))
        out += [("rope", item, all_of(item, "rope_%d" % (len(ROPE) - 1))) for item in torn_rope(home, rope_end(letter), 6)]
    else:
        out += [("", item, all_of(item, "end")) for item in broken_post(home, post, 1)]
    return out


def broken_post(home, post, way):
    """The post at b, broken off over the deck: way 1 gives what stays, -1 what goes: [object]."""
    import bpy
    out = []
    for item in loose(post):
        high = np.mean([v.co.z for v in item.data.vertices])
        if len(out) == 0:
            out.append(cut(item, tear("post"), way, 0.9, STUMP()))
        elif (high > BROKEN + 0.02) == (way > 0):
            bpy.data.objects.remove(item, do_unlink=True)
        else:
            out.append(item)
    return out


def build(name, quick):
    import base
    import kit
    letter, parts, cost = name[-1], {}, {}
    home, rest = kit.start(name, reference=False), left(letter=name[-1])
    for part, item, shares in pieces(home, letter):
        cost[item.name.split(".")[0]] = cost.get(item.name.split(".")[0], 0) + sum(len(f.vertices) - 2 for f in item.data.polygons)
        posed(item, shares, rest)
        if item.data.attributes.get("keep") is None:
            item.data.attributes.new("keep", "FLOAT_VECTOR", "CORNER")
        parts.setdefault(part or name, []).append(item)
    print("beam_stub: %s: %d triangles %s" % (name, sum(cost.values()), cost), flush=True)
    for part, items in parts.items():
        base.settle(kit.join(items, part))
    kit.export(name)
    passed = kit.check(name)
    if not quick:
        kit.pictures(name, None)
    return passed


def at_night(section=3):
    """All four ends round the gap of a fallen section of the night pictures (make/look_night.py)."""
    import bpy
    import night
    from mathutils import Matrix
    for x, turn in ((2.375, 0.0), (-2.375, 180.0)):
        turn = turn if section % 2 else 180.0 - turn     # in every other section the beams lie the other way about
        for letter in "ab":
            night.stand(bpy.context.scene.collection, "%s_%s" % (NAME, letter), Matrix.Translation((x, 5.0 * (6 - section) + 2.5, -0.23)) @ Matrix.Rotation(math.radians(turn), 4, "Z"))


if __name__ == "__main__":
    words = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    letters = [w for w in words if w in ("a", "b")] or ["a", "b"]
    good = [build("%s_%s" % (NAME, letter), "quick" in words) for letter in letters]
    sys.exit(0 if all(good) else 1)
