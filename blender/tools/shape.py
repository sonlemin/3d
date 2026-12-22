"""shape.py: the forms all models share, so that they look cut by one hand. Read ../BRIEF.md first.

Each function makes one closed solid (a bmesh). put() turns it into an object with a shared material:

    import kit, shape
    chance = random.Random(4)
    collection = kit.start("rail_post_a")
    post = shape.put(collection, shape.hewn((-.05, -.05, -.90), (.05, .05, .55), chance), "post", "wood_beam")
    notch = shape.Face((0, -.05, .45), out=(0, -1, 0), along=(1, 0, 0))
    kit.cut(post, shape.put(collection, notch.scoop([(-.04, 0), (0, .02), (.05, 0)]), "notch", "wood_beam"))

Solids: hewn (a squared piece with uneven planes: timber, stone, slab), log (a long timber with a section you
give), prism (an outline with thickness), band (a wall round an outline: straps, sleeves, frames), lathe (turned
things), cone (pegs, nails, holes), tube (rods, rings, handles along a path), rope (a laid rope along a path).
Paths for tube and rope: smooth, sag, wind. To cut with: Face.scoop, Face.split, Face.cone.
Metres and Blender's axes. `chance` is a random.Random with a seed, so that a model can be built again.
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

import kit


def put(collection, shape, name, material, move=None):
    """The solid `shape` as an object of `collection`. `move`: a matrix, to turn and place it first."""
    if move is not None:
        bmesh.ops.transform(shape, matrix=move, verts=shape.verts)
    bmesh.ops.recalc_face_normals(shape, faces=shape.faces)
    mesh = bpy.data.meshes.new(name)
    shape.to_mesh(mesh)
    shape.free()
    mesh.materials.append(kit.material(material))
    made = bpy.data.objects.new(name, mesh)
    collection.objects.link(made)
    return made


def at(x=0.0, y=0.0, z=0.0, turn=(0.0, 0.0, 0.0)):
    """A matrix for put(): first turned by `turn` degrees about x, y and z, then moved."""
    from mathutils import Euler
    return Matrix.Translation((x, y, z)) @ Euler([math.radians(a) for a in turn]).to_matrix().to_4x4()


def tidy(item, dist=0.0015):
    """Melts the scraps that cutting leaves: seams inside a flat plane, slivers. Call it after the last cut. When
    that would tear the solid open, it tries again more gently, and at worst leaves it as it was."""
    for near in (dist, dist * 0.4, dist * 0.1, 0.0):
        shape = bmesh.new()
        shape.from_mesh(item.data)
        before, pieces = shape.calc_volume(), len(kit.islands(shape))
        if near:
            bmesh.ops.remove_doubles(shape, verts=shape.verts, dist=near)
            bmesh.ops.dissolve_degenerate(shape, edges=shape.edges, dist=near * 0.67)
        bmesh.ops.dissolve_limit(shape, angle_limit=math.radians(0.5), verts=shape.verts, edges=shape.edges)
        bmesh.ops.triangulate(shape, faces=shape.faces, quad_method="BEAUTY", ngon_method="BEAUTY")
        spots, whole = {}, all(f.calc_area() > 1e-9 for f in shape.faces) and abs(shape.calc_volume() - before) < before * 0.005
        for edge in shape.edges:
            key = tuple(sorted(tuple(round(c, 6) for c in v.co) for v in edge.verts))
            spots[key] = spots.get(key, 0) + len(edge.link_faces)
        whole = whole and all(n == 2 for n in spots.values()) and len(kit.islands(shape)) == pieces  # a hole can close over and stay inside
        if whole:
            shape.to_mesh(item.data)
        shape.free()
        if whole:
            return


# ------------------------------------------------------------------------------------------ solids


def solid(rings, closed=False):
    """The solid through `rings`, each a list of equally many points. closed=True: the last ring meets the first
    (a hoop); else both ends get a lid."""
    shape = bmesh.new()
    made = [[shape.verts.new(p) for p in ring] for ring in rings]
    count = len(rings[0])
    for a, b in zip(made, made[1:] + (made[:1] if closed else [])):
        for k in range(count):
            shape.faces.new((a[k], b[k], b[(k + 1) % count], a[(k + 1) % count]))
    if not closed:
        shape.faces.new(made[0])
        shape.faces.new(list(reversed(made[-1])))
    shape.normal_update()  # without it an outline with notches gets a folded lid
    bmesh.ops.triangulate(shape, faces=shape.faces)  # bent faces make a boolean leave fins with no thickness
    bmesh.ops.recalc_face_normals(shape, faces=shape.faces)
    return shape


def _lift(axis):
    """(two numbers of an outline, height along `axis`) as a point: x takes (y, z), y takes (x, z), z takes (x, y)."""
    return {"x": lambda a, b, h: Vector((h, a, b)), "y": lambda a, b, h: Vector((a, h, b)), "z": lambda a, b, h: Vector((a, b, h))}[axis]


def prism(points, low, high, axis="z"):
    """An outline of (a, b) points with thickness, from `low` to `high` along `axis`."""
    lift = _lift(axis)
    return solid([[lift(a, b, h) for a, b in points] for h in (low, high)])


def band(points, thick, low, high, axis="z"):
    """A wall of thickness `thick` round the outline `points` (its inner side), from `low` to `high`: an iron strap,
    a sleeve, a frame. A list for `high` or `low`, one number for each point, makes its edge run up and down."""
    lift, count, rings = _lift(axis), len(points), []
    area = sum(points[k][0] * points[(k + 1) % count][1] - points[(k + 1) % count][0] * points[k][1] for k in range(count))
    side = 1.0 if area > 0.0 else -1.0
    for k in range(count):
        here, before, after = (Vector(points[i % count]) for i in (k, k - 1, k + 1))
        one, two = (here - before).normalized(), (after - here).normalized()
        one, two = Vector((one.y, -one.x)) * side, Vector((two.y, -two.x)) * side
        out = here + (one + two) * (thick / max(0.3, 1.0 + one.dot(two)))
        bottom, top = (v[k] if isinstance(v, (list, tuple)) else v for v in (low, high))
        rings.append([lift(here.x, here.y, bottom), lift(here.x, here.y, top), lift(out.x, out.y, top), lift(out.x, out.y, bottom)])
    return solid(rings, closed=True)


def outline(half_a, half_b, corner=0.0, sides=None):
    """Points for prism and band: a rectangle with cut corners, or with `sides` an ellipse of so many sides."""
    if sides:
        return [(half_a * math.cos(math.tau * (k + 0.5) / sides), half_b * math.sin(math.tau * (k + 0.5) / sides)) for k in range(sides)]
    if corner <= 0.0:
        return [(-half_a, -half_b), (half_a, -half_b), (half_a, half_b), (-half_a, half_b)]
    c, a, b = corner, half_a, half_b
    return [(-a + c, -b), (a - c, -b), (a, -b + c), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c)]


def hewn(low, high, chance, edge=(0.008, 0.02), lean=1.5, corners=0.35):
    """A squared piece inside the box `low` to `high`, as an axe or a chisel leaves it: each side a plane of its own,
    out of square by up to `lean` degrees, the edges broken by flat cuts `edge` wide (each another), some `corners` off.
    `lean`: one number, or three for the sides that face x, y and z. It touches all six sides of its box."""
    low, high = Vector(low), Vector(high)
    size, middle = high - low, (low + high) / 2.0
    shape = bmesh.new()
    bmesh.ops.create_cube(shape, size=1.0)
    for v in shape.verts:
        v.co = Vector(v.co[i] * size[i] for i in range(3)) + middle
    leans = lean if isinstance(lean, (list, tuple)) else (lean, lean, lean)

    def slice_off(point, normal):
        found = bmesh.ops.bisect_plane(shape, geom=shape.verts[:] + shape.edges[:] + shape.faces[:], dist=1e-6, plane_co=point, plane_no=normal, clear_outer=True)
        rim = [e for e in found["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        if rim:
            bmesh.ops.edgeloop_fill(shape, edges=rim)

    ways = [Vector([side if i == axis else 0.0 for i in range(3)]) for axis in range(3) for side in (-1.0, 1.0)]
    planes = []
    for k, way in enumerate(ways):
        axis, most = k // 2, math.tan(math.radians(leans[k // 2]))
        tilt = Vector([0.0 if i == axis else chance.uniform(-1.0, 1.0) * most for i in range(3)])
        normal = (way + tilt).normalized()
        point = Vector([(high if normal[i] > 0.0 else low)[i] for i in range(3)])  # the plane touches the box at this corner
        planes.append(normal)
        if tilt.length > 1e-4:
            slice_off(point, normal)
    for i in range(6):
        for j in range(i + 1, 6):
            if i // 2 == j // 2:
                continue
            normal = (planes[i] * chance.uniform(0.7, 1.4) + planes[j]).normalized()
            reach = max(v.co.dot(normal) for v in shape.verts)
            slice_off(normal * (reach - chance.uniform(*edge) * 0.7), normal)
    for x in (0, 1):
        for y in (2, 3):
            for z in (4, 5):
                if chance.random() < corners:
                    normal = (planes[x] * chance.uniform(0.7, 1.3) + planes[y] * chance.uniform(0.7, 1.3) + planes[z]).normalized()
                    reach = max(v.co.dot(normal) for v in shape.verts)
                    slice_off(normal * (reach - chance.uniform(*edge) * 1.2), normal)
    inner, outer = [Vector(f(v.co[i] for v in shape.verts) for i in range(3)) for f in (min, max)]
    for v in shape.verts:  # the broken edges can leave it short of its box
        v.co = Vector(low[i] + (v.co[i] - inner[i]) * size[i] / (outer[i] - inner[i]) for i in range(3))
    bmesh.ops.triangulate(shape, faces=shape.faces)
    bmesh.ops.recalc_face_normals(shape, faces=shape.faces)
    return shape


def log(section, low, high, axis="y"):
    """A long timber: the outline `section` from `low` to `high`. Hew it afterwards with Face.scoop."""
    return prism(section, low, high, axis)


def lathe(profile, sides=16, stretch=1.0, start=0.0):
    """A turned solid about z. `profile`: (radius, z) from the bottom to the top; a radius of 0 at an end is a point.
    `stretch`: how much wider in y than in x. sides=4, start=0.5: a square roof."""
    shape = bmesh.new()
    ring = [math.tau * (k + start) / sides for k in range(sides)]
    rows = [[shape.verts.new((0.0, 0.0, z))] if r <= 0.0 else [shape.verts.new((r * math.cos(a), r * stretch * math.sin(a), z)) for a in ring] for r, z in profile]
    for a, b in zip(rows, rows[1:]):
        for k in range(sides):
            n = (k + 1) % sides
            if len(a) == 1:
                shape.faces.new((a[0], b[k], b[n]))
            elif len(b) == 1:
                shape.faces.new((a[n], a[k], b[0]))
            else:
                shape.faces.new((a[k], a[n], b[n], b[k]))
    for row in (rows[0], rows[-1]):
        if len(row) > 1:
            shape.faces.new(row)
    bmesh.ops.triangulate(shape, faces=shape.faces)
    bmesh.ops.recalc_face_normals(shape, faces=shape.faces)
    return shape


def cone(foot, tip, high, sides=4, turn=0.0, stretch=1.0):
    """A pyramid or cone without its top, standing on z 0: radius `foot` below, `tip` at `high`. Nails, pegs, holes."""
    return solid([[Vector((r * math.cos(math.tau * (k + 0.5) / sides + turn), r * stretch * math.sin(math.tau * (k + 0.5) / sides + turn), z)) for k in range(sides)]
                  for r, z in ((foot, 0.0), (tip, high))])


# ------------------------------------------------------------------------------- along a path


def smooth(points, step=0.03, closed=False):
    """A smooth path through `points`, with a point about every `step` metres."""
    points = [Vector(p) for p in points]
    count, dense = len(points), []
    pieces = count if closed else count - 1
    for k in range(pieces):
        if closed:
            a, b, c, d = (points[(k + i) % count] for i in (-1, 0, 1, 2))
        else:
            a, b, c, d = points[max(0, k - 1)], points[k], points[k + 1], points[min(count - 1, k + 2)]
        for i in range(24):
            t = i / 24.0
            dense.append(((b * 2.0) + (c - a) * t + (a * 2.0 - b * 5.0 + c * 4.0 - d) * t * t + (b * 3.0 - a - c * 3.0 + d) * t ** 3) / 2.0)
    if not closed:
        dense.append(points[-1])
    run = [0.0]
    whole = dense + dense[:1] if closed else dense
    for a, b in zip(whole, whole[1:]):
        run.append(run[-1] + (b - a).length)
    many = max(3 if closed else 1, round(run[-1] / step))
    out, i = [], 0
    for k in range(many + (0 if closed else 1)):
        want = run[-1] * k / many
        while i < len(run) - 2 and run[i + 1] < want:
            i += 1
        share = (want - run[i]) / max(1e-9, run[i + 1] - run[i])
        out.append(whole[i].lerp(whole[i + 1], min(1.0, max(0.0, share))))
    return out


def sag(start, end, deep, step=0.05):
    """The path of a rope that hangs `deep` metres down in its middle."""
    start, end = Vector(start), Vector(end)
    many = max(4, round((end - start).length / step))
    return [start.lerp(end, k / many) - Vector((0.0, 0.0, deep * 4.0 * (k / many) * (1.0 - k / many))) for k in range(many + 1)]


def wind(half_x, half_y, thick, turns, pitch=None, corner=0.01, step=0.02):
    """The path of a lashing of radius `thick` wound `turns` times up round a post (half sizes half_x, half_y) that
    stands along z. `pitch`: the rise of each turn, by default so that turn lies on turn."""
    a, b = half_x + thick * 0.8, half_y + thick * 0.8  # a little sunk in, so that it touches the post
    ring = [Vector((x, y, 0.0)) for x, y in outline(a, b, corner + thick)]
    pitch = thick * 1.95 if pitch is None else pitch
    lengths = [(ring[(k + 1) % len(ring)] - ring[k]).length for k in range(len(ring))]
    whole, out = sum(lengths), []
    many = max(8, round(whole * turns / step))
    for i in range(many + 1):
        turn = turns * i / many
        left, k = (turn % 1.0) * whole, 0
        while k < len(ring) - 1 and left > lengths[k]:
            left -= lengths[k]
            k += 1
        out.append(ring[k].lerp(ring[(k + 1) % len(ring)], min(1.0, left / lengths[k])) + Vector((0.0, 0.0, pitch * turn)))
    return out


def _frames(path, closed):
    """For each point of a path: how far along it lies, and two directions across it that turn as little as they can."""
    path = [Vector(p) for p in path]
    count = len(path)
    ways = []
    for k in range(count):
        before, after = path[k - 1] if closed or k > 0 else path[k], path[(k + 1) % count] if closed or k < count - 1 else path[k]
        ways.append((after - before).normalized())
    side = ways[0].orthogonal().normalized()
    for axis in ((0.0, 0.0, 1.0), (1.0, 0.0, 0.0)):  # start with a side that lies square to the world, if there is one
        if abs(ways[0].dot(Vector(axis))) < 0.9:
            side = (Vector(axis) - ways[0] * ways[0].dot(Vector(axis))).normalized()
            break
    sides = [side]
    for a, b in zip(ways, ways[1:]):
        side = a.rotation_difference(b) @ side
        sides.append((side - b * side.dot(b)).normalized())
    if closed:
        last = ways[-1].rotation_difference(ways[0]) @ sides[-1]
        off = math.atan2(ways[0].dot(sides[0].cross(last)), sides[0].dot(last))
        sides = [Matrix.Rotation(-off * k / count, 3, ways[k]) @ s for k, s in enumerate(sides)]
    run = [0.0]
    for a, b in zip(path, path[1:]):
        run.append(run[-1] + (b - a).length)
    whole = run[-1] + ((path[0] - path[-1]).length if closed else 0.0)
    return [(p, w.cross(s), s, r) for p, w, s, r in zip(path, ways, sides, run)], whole


def tube(path, radius, sides=10, closed=False):
    """A rod along `path`. `radius`: one number, or for each point a number or a pair (sideways, upward).
    closed=True: a ring. A handle: a path along z with pairs, thicker at its end."""
    frames, _whole = _frames(path, closed)
    rings = []
    for k, (point, right, up, _run) in enumerate(frames):
        size = radius[k] if isinstance(radius, list) else radius
        wide, deep = size if isinstance(size, tuple) else (size, size)
        rings.append([point + right * (wide * math.cos(math.tau * (i + 0.5) / sides)) + up * (deep * math.sin(math.tau * (i + 0.5) / sides)) for i in range(sides)])
    return solid(rings, closed)


def rope(path, radius, lay=None, strands=3, points=2, closed=False):
    """A laid rope along `path`: one skin with a deep groove between its strands, so that ink draws them. `lay`:
    metres for one full turn (7 radii if not given), to the right, like most real rope. The path needs a point every
    eighth of that: use smooth(). `points` on each strand: 2 for most, 3 where the eye comes close. Then call
    kit.crisp(item, 60): smooth backs, hard grooves; without it the facets look like crystal."""
    lay = radius * 7.0 if lay is None else lay
    frames, whole = _frames(path, closed)
    if closed:
        lay = whole / max(1.0, round(whole * strands / lay) / strands)  # so that the strands meet
    profile = []
    for strand in range(strands):
        middle = math.tau * strand / strands
        for j in range(points + 1):  # the groove, then the points on the strand's back
            turn = math.radians(120.0) * (2.0 * j / (points + 1) - 1.0)
            profile.append((radius * 0.5 * (math.cos(middle) + math.cos(middle + turn)), radius * 0.5 * (math.sin(middle) + math.sin(middle + turn))))
    rings = []
    for point, right, up, run in frames:
        c, s = math.cos(math.tau * run / lay), -math.sin(math.tau * run / lay)
        rings.append([point + right * (a * c - b * s) + up * (a * s + b * c) for a, b in profile])
    return solid(rings, closed)


# ------------------------------------------------------------------------------------- cutting


class Face:
    """One flat side to work on. `point`: a point of it; `out`: the way it looks; `along`: its long direction.
    Places on it are (across, along, deep) in metres from `point`; deep is into the stuff, under 0 is above it.
    Give what these return to kit.cut (to take it away) or to put (to add it)."""

    def __init__(self, point, out, along):
        self.point, self.out = Vector(point), Vector(out).normalized()
        self.along = (Vector(along) - self.out * Vector(along).dot(self.out)).normalized()
        self.across = self.along.cross(self.out)

    def at(self, s, t, deep=0.0):
        return self.point + self.across * s + self.along * t - self.out * deep

    def scoop(self, profile, lean=0.0, cross=0.0, half=0.32):
        """One stroke of a wide tool: its edge runs through `profile`, points (along, depth), and is drawn across the
        face, `half` metres to both sides. `lean`: degrees off square; `cross`: how much deeper for each metre across.
        Start and end a little above the face (depth -0.001). A steep side of 20 degrees or more shows by lantern light."""
        slant, rings = math.tan(math.radians(lean)), []
        for s in (-half, half):
            edge = [self.at(s, t + slant * s, deep + cross * s) for t, deep in profile]
            back = min(-0.10, min(deep for _t, deep in profile) + cross * s - 0.02)  # the tool's back stays above its edge
            rings.append(edge + [self.at(s, profile[-1][0] + slant * s, back), self.at(s, profile[0][0] + slant * s, back)])
        return solid(rings)

    def split(self, points):
        """A crack along the face: `points` are (along, across, half width, depth); it closes at both ends."""
        rings = []
        for k, (t, s, half, deep) in enumerate(points):
            if deep <= 0.0 or k in (0, len(points) - 1):
                rings.append([self.at(s - 0.002, t, -0.012), self.at(s + 0.002, t, -0.012), self.at(s, t, -0.003)])
            else:
                grow = (deep + 0.012) / deep
                rings.append([self.at(s - half * grow, t, -0.012), self.at(s + half * grow, t, -0.012), self.at(s, t, deep)])
        return solid(rings)

    def cone(self, s, t, foot, tip, low, high, sides=4, turn=0.0, stretch=1.0):
        """A pyramid without its top, square to the face: radius `foot` at the depth `low`, `tip` at the depth `high`.
        Low 0.03, high -0.01: a nail or a peg that sticks out. As a hole: high above the face, wider there."""
        rings = []
        for radius, deep in ((foot, low), (tip, high)):
            ring = [math.tau * (k + 0.5) / sides + turn for k in range(sides)]
            rings.append([self.at(s + radius * math.cos(a), t + radius * stretch * math.sin(a), deep) for a in ring])
        return solid(rings)
