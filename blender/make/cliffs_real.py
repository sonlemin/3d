"""cliff_town_d and cliff_far_d: the mountain the town stands on, and the needle under the far pier, with the relief of a real cliff (Poly Haven, CC0).

    python3 tools/base.py get namaqualand_cliff_02:1k
    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/cliffs_real.py -- cliff_town_d cliff_far_d

What they do in the game is told in cliff_town.py and cliff_far.py, and their masses are kept: the outlines before the fog, the nose that carries
the pier, the clefts, the needle with its neck. Only their faces were bare. `namaqualand_cliff_02` is a real wall of rock, 20 m wide, taken from the air:
its height over its own plane is measured here every 4 cm (Relief) and pressed into the faces of the masses, at its true size: real blocks, ledges
and cracks, finest where the gate's lamp reaches and coarser with every metre.
Tried first and given up: the scans set up as they are. `mountainside` is all small spikes and made bushes of the two rocks beside the gate,
and a scan is a skin with a rim: the walls hung there like curtains.
The path behind the gate is laid from the same eleven real slabs as the paving in front of it (make/landing.py), half as big again, in four courses.
What else people built (foot, parapet) and the level ground of the yard are the old scripts' own.
"""
import math
import pathlib
import random
import sys
import time

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import base
import bmesh
import bpy
import cliff_far as far
import cliff_town as cliff
import kit
import masonry
import numpy as np
import shape
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from real_things import fewer

COMMON = {"package": "7_around", "sizes": "a proposal of this pack: keep to it so that things fit, and say so if it hinders a good form", "fit": "inside", "tolerance": 0.2, "groups": 0, "closed": False}
ENTRIES = {
    "cliff_town_d": {**COMMON, "origin": "deck level, on the bridge's middle line, at the landing's bridge end (y 0)", "box": [[-26, -30, -32], [26, 3, 8]], "triangles": 30000,
                     "materials": ["stone_dark", "stone_path"], "game": {"eye": [0, 9], "at": [0, -4, 0.2], "places": [[0, 0, 0, 0]]}},
    "cliff_far_d": {**COMMON, "origin": "deck level, on the bridge's middle line, at the far pier's bridge side (y 30 in the world)", "box": [[-8, -2, -32], [8, 11, -1.9]], "triangles": 10000,
                    "materials": ["stone_dark"], "game": {"eye": [2.2, 27], "at": [1.5, 31, -3], "places": [[0, 30, 0, 0]]}},
}
SCAN = "namaqualand_cliff_02"
START = time.time()
LAMP = Vector((0.0, -2.5, 0.0))


def load(name):
    """A scan as (corners, faces), its middle at 0. Sewn together first: the file is cut open along the seams of its texture, and thinning would widen them."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(base.HERE / name / (name + ".gltf")))
    solid = bmesh.new()
    for item in set(bpy.data.objects) - before:
        if item.type == "MESH":
            item.data.transform(item.matrix_world)
            solid.from_mesh(item.data)
        bpy.data.objects.remove(item, do_unlink=True)
    long = max(max(v.co[k] for v in solid.verts) - min(v.co[k] for v in solid.verts) for k in range(3))
    bmesh.ops.remove_doubles(solid, verts=solid.verts, dist=long * 2e-5)
    solid.normal_update()
    points = np.array([v.co for v in solid.verts], dtype=np.float32)
    solid.verts.index_update()
    faces = [[v.index for v in f.verts] for f in solid.faces]
    face = sum((f.normal * f.calc_area() for f in solid.faces), Vector()).normalized()
    solid.free()
    return points - (points.min(0) + points.max(0)) / 2, faces, face


class Relief:
    """How far a real wall of rock stands out of its own plane, every STEP metres; read outside its rim it runs back again."""
    STEP = 0.04
    WIDE = (0.0, 0.06, 0.12, 0.22, 0.36)

    def __init__(self, name, wide, high, soft):
        kept = kit.WORK / ("relief_%s_%g_%g_%g.npy" % (name, wide, high, soft))
        if kept.exists():
            self.soften(np.load(kept))
            return
        points, faces, out = load(name)
        right = Vector((0, 0, 1)).cross(out).normalized()
        up = out.cross(right)
        tree, step = BVHTree.FromPolygons(points.tolist(), faces), self.STEP
        grid = np.full((int(high / step), int(wide / step)), np.nan)
        for i in range(grid.shape[0]):
            for j in range(grid.shape[1]):
                hit = tree.ray_cast(right * ((j + .5) * step - wide / 2) + up * ((i + .5) * step - high / 2) + out * 20.0, -out)[0]
                if hit is not None:
                    grid[i, j] = hit.dot(out)
        gone = np.isnan(grid)
        grid[gone] = np.nanmedian(grid)
        low = grid
        reach = int(2.5 * soft / step)
        bell = np.exp(-0.5 * (np.arange(-reach, reach + 1) * step / soft) ** 2)
        bell /= bell.sum()
        for axis in (0, 1):                                      # what is wider than a few metres is the masses' own business
            low = np.apply_along_axis(lambda row: np.convolve(np.pad(row, reach, mode="reflect") if len(row) > reach else np.pad(row, reach, mode="edge"), bell, mode="valid"), axis, low)
        self.high = np.where(gone, 0.0, 0.7 * np.tanh((grid - low) / 0.7)) + np.random.default_rng(5).uniform(-.006, .006, grid.shape)      # never quite flat: thinning folds what is flat
        np.save(kept, self.high)
        self.soften(self.high)
        print("relief: %s, %d x %d, %.0f %% missing, a tenth lower than %.2f m, a tenth higher than %.2f m" % (name, *self.high.shape, gone.mean() * 100, *np.quantile(self.high, (.1, .9))))

    def soften(self, high):
        """The same wall, less and less sharp: a coarse mesh that reads the sharp one gets nothing but spikes."""
        self.high, self.soft = high, [high]
        for wide in self.WIDE[1:]:
            reach = int(2.5 * wide / self.STEP)
            bell = np.exp(-0.5 * (np.arange(-reach, reach + 1) * self.STEP / wide) ** 2)
            for axis in (0, 1):
                high = np.apply_along_axis(lambda row: np.convolve(np.pad(row, reach, mode="reflect"), bell / bell.sum(), mode="valid"), axis, high)
            self.soft.append(high * (1.0 + .5 * wide))

    def at(self, u, v, apart):
        """`apart`: how far from each other the mesh's points are there."""
        rows, columns = self.high.shape
        back = lambda k, n: np.abs((k + n) % (2 * n) - n).clip(0, n - 1).astype(int)
        row, column = back(np.floor(v / self.STEP), rows), back(np.floor(u / self.STEP), columns)
        level = np.interp(.42 * apart, self.WIDE, range(len(self.WIDE)))
        low, share = np.floor(level).astype(int).clip(0, len(self.WIDE) - 2), level - np.floor(level).clip(0, len(self.WIDE) - 2)
        all_ = np.stack(self.soft)
        return all_[low, row, column] * (1 - share) + all_[low + 1, row, column] * share


def coarse(place):
    """How long an edge may be there: short where the lamp reaches."""
    return 0.15 + 0.024 * max(0.0, (place - LAMP).length - 4.0)


def seen(pieces, others, eyes):
    """For each piece its faces that an eye sees, or nearly; the rest lies in a crack or in the mountain."""
    points, faces = [], []
    for stone in pieces + others:
        start = len(points)
        stone.verts.index_update()
        points += [v.co.copy() for v in stone.verts]
        faces += [[start + v.index for v in f.verts] for f in stone.faces]
    tree, chance = BVHTree.FromPolygons(points, faces), random.Random(3)

    def open_(f):
        a, b, c = (v.co for v in f.verts)
        middle = (a + b + c) / 3
        spots = [middle] + [v.co.lerp(middle, .12) for v in f.verts]
        for _k in range(min(14, int(f.calc_area() / .35))):
            s, r = chance.random() ** .5, chance.random()
            spots.append(a * (1 - s) + b * (s * (1 - r)) + c * (s * r))
        return any((eye - spot).dot(f.normal) > 0 and tree.ray_cast(spot + f.normal * .006, (eye - spot).normalized())[0] is None for spot in spots for eye in eyes)

    return [[f for f in stone.faces if open_(f)] for stone in pieces]


CREST = 1.8                                                      # how much larger than life the relief is read for the skyline


def crest(spots, relief, apart):
    """The skyline of the two rocks beside the gate: before the fog only that is seen of them, and what the masses give is planes, so straight lines of three
    and five metres. The same real wall, read larger (rock looks alike at every size), lifts and lowers all that stands more than a man's height over the
    ground, and pushes it aside. One shift for each place, whichever piece it belongs to: nothing opens between the pieces."""
    x, y, z = spots.T
    share = np.clip((z - 1.1) / 2.2, 0.0, 1.0)
    share = share * share * (3.0 - 2.0 * share)
    along, across = x * .92 + y * .39, y * .92 - x * .39
    read = lambda a, b, finer=1.0: relief.at(a / CREST, b / CREST, apart * finer / CREST) * CREST
    lift = read(along, across + 31.0) + .45 * read(along * 2.3 + 11.0, across * 2.3 + 5.0, 2.3)      # read closer, so smoothed wider: single points became needles
    lift = .9 * np.tanh(lift / .9)
    side = read(z * 1.2 + 3.0, along * .8 + 17.0)
    return spots + np.stack([.55 * side * share, .35 * side * share, .85 * lift * share], 1)


def blunt(solid, spots, most=0.13, rounds=14):
    """A sharp corner that the relief has pulled up stands against the sky like a needle: no point stays more than `most` over the middle of those round it."""
    solid.verts.index_update()
    a, b = np.array([(e.verts[0].index, e.verts[1].index) for e in solid.edges]).T
    many = np.maximum(np.bincount(np.concatenate([a, b]), minlength=len(spots)), 1)
    for _round in range(rounds):
        z = spots[:, 2]
        middle = (np.bincount(a, z[b], len(spots)) + np.bincount(b, z[a], len(spots))) / many
        spots[:, 2] = np.minimum(z, middle + most)
    return spots


def carve(collection, key, stones, relief, chance, level=False, box=None):
    """The pieces of one mass, cut fine and with the real wall's relief in their faces. level: the ground, which stays as it is."""
    solid = bmesh.new()
    thin = solid.verts.layers.float.new("thin")
    for stone, faces in stones:
        size, fresh = min(cliff.span(stone, look) for look in (cliff.FACE, cliff.SIDE, cliff.BED)), {}
        for f in faces:
            for v in f.verts:
                if v not in fresh:
                    fresh[v] = solid.verts.new(v.co)
                    fresh[v][thin] = size
            solid.faces.new([fresh[v] for v in f.verts])
    if not solid.faces:
        solid.free()
        return None
    for _round in range(0 if level else 9):
        long = [e for e in solid.edges if e.calc_length() > 1.05 * coarse((e.verts[0].co + e.verts[1].co) / 2)]
        if not long:
            break
        bmesh.ops.subdivide_edges(solid, edges=long, cuts=1)
        bmesh.ops.triangulate(solid, faces=[f for f in solid.faces if len(f.verts) > 3])
        solid.normal_update()
    solid.normal_update()
    spots, ways = np.array([v.co for v in solid.verts]), np.array([v.normal for v in solid.verts])
    much = np.clip(np.array([v[thin] for v in solid.verts]) / 2.4, .12, 1.0) * (0.0 if level else 1.0)
    weight = np.abs(ways) ** 4
    weight /= weight.sum(1, keepdims=True)
    dip, high = math.radians(-11.0), 0.0
    apart = np.array([coarse(v.co) for v in solid.verts])
    for k, (a, b) in enumerate(((1, 2), (0, 2), (0, 1))):         # the relief lies on a face as it hung on its own wall, dipping as the beds of this mountain do
        u, v = spots[:, a] + chance.uniform(-20, 20), spots[:, b] + chance.uniform(-20, 20)
        high = high + weight[:, k] * relief.at(u * math.cos(dip) + v * math.sin(dip), v * math.cos(dip) - u * math.sin(dip), apart) * (.45 if k == 2 else 1.0)
    moved = spots + ways * (high * much)[:, None]
    if key in cliff.PASS:
        moved = blunt(solid, crest(moved, relief, apart))
    if box and not level:
        moved = box(moved)
    for v, p in zip(solid.verts, moved):
        v.co = p
    mesh = bpy.data.meshes.new(key)
    solid.to_mesh(mesh)
    solid.free()
    mesh.materials.append(kit.material("stone_dark"))
    item = bpy.data.objects.new(key, mesh)
    collection.objects.link(item)
    return item


def mend(item):
    """What the thinning folded: drawn together, or taken off when that does not help."""
    unfold(item)
    item.data.validate()
    for _round in range(30):
        corners = np.array([[item.data.vertices[k].co[:] for k in p.vertices] for p in item.data.polygons])
        area, place = kit._folded(corners)
        if place is None:
            break
        near = int(np.linalg.norm(corners.mean(1) - place, axis=1).argmin())
        solid = bmesh.new()
        solid.from_mesh(item.data)
        solid.faces.ensure_lookup_table()
        bmesh.ops.delete(solid, geom=[solid.faces[near]], context="FACES")
        solid.to_mesh(item.data)
        solid.free()
    kit.crisp(item, 36.0)


def unfold(item):
    """What the thinning folded back on itself is drawn together; what still lies so afterwards goes."""
    solid = bmesh.new()
    solid.from_mesh(item.data)
    for round_ in range(12):
        solid.normal_update()
        bad = [e for e in solid.edges if len(e.link_faces) == 2 and (not e.is_contiguous or e.link_faces[0].normal.dot(e.link_faces[1].normal) < -0.90)]
        if not bad:
            break
        faces = {min(e.link_faces, key=lambda f: f.calc_area()) for e in bad}
        if round_ < 7:
            taken, edges = set(), []
            for f in faces:
                e = min(f.edges, key=lambda e: e.calc_length())
                if not taken & set(e.verts):
                    taken |= set(e.verts)
                    edges.append(e)
            bmesh.ops.collapse(solid, edges=edges)
            bmesh.ops.dissolve_degenerate(solid, edges=solid.edges, dist=1e-4)
            bmesh.ops.triangulate(solid, faces=solid.faces)
        else:
            bmesh.ops.delete(solid, geom=list(faces), context="FACES")
    solid.to_mesh(item.data)
    solid.free()


# what gets more triangles than its size asks for, and what gets fewer
MORE = [("nose", 1.25), ("stair 1", 1.2), ("pillars", 1.2), ("left tooth", 1.2), ("left corner", 1.1), ("left", 1.6), ("right", 1.6), ("back", .28), ("3", .6), ("2", .85), ("collar back", .7), ("stem", .8)]


def finish(name, collection, masses, stones, eyes, budget, box=None, ground=()):
    """masses: {key: pieces}. `budget`: triangles for all the rock together."""
    relief = Relief(SCAN, 16.4, 5.6, 1.7)
    cliff.apart(stones + list(ground))
    if ground:
        masses["ground"] = []
    for item in ground:
        solid = bmesh.new()
        solid.from_mesh(item.data)
        bmesh.ops.triangulate(solid, faces=solid.faces)
        masses["ground"].append(solid)
        bpy.data.objects.remove(item, do_unlink=True)
    others = []
    for item in stones:
        solid = bmesh.new()
        solid.from_mesh(item.data)
        bmesh.ops.triangulate(solid, faces=solid.faces)
        others.append(solid)
    pieces = [(key, piece) for key, some in masses.items() for piece in some]
    faces = seen([p for _k, p in pieces], others, eyes)
    print("seen: %d of %d faces, %d pieces (%.0f s)" % (sum(map(len, faces)), sum(len(p.faces) for _k, p in pieces), len(pieces), time.time() - START))
    rocks, fine = {}, {}
    for key in masses:
        made = carve(collection, key, [(p, some) for (k, p), some in zip(pieces, faces) if k == key and some], relief, random.Random(key), key.startswith("ground"), box)
        if made:
            rocks[key], fine[key] = made, len(made.data.polygons)
    level = sum(n for key, n in fine.items() if key.startswith("ground"))
    print("fine: %d triangles, %d of them the ground (%.0f s)" % (sum(fine.values()), level, time.time() - START))
    weight = {key: next((w for word, w in MORE if key.startswith(word)), 1.0) for key in rocks if not key.startswith("ground")}
    share = (budget - level) / sum(fine[key] * w for key, w in weight.items())
    for key, item in rocks.items():
        if key in weight:
            fewer(item, max(12, int(fine[key] * weight[key] * share)))
            mend(item)
        else:
            kit.crisp(item, 36.0)
        print("rock: %-22s %6d fine, %5d left  (%.0f s)" % (key, fine[key], len(item.data.polygons), time.time() - START))
    rocks = list(rocks.values())
    print("rock: %d triangles in all; stones: %d" % (sum(len(r.data.polygons) for r in rocks), sum(len(p.vertices) - 2 for s in stones for p in s.data.polygons)))
    whole = kit.join(rocks + stones, name)
    mesh = whole.data
    laid, uv = [f.index for f in mesh.polygons if mesh.materials[f.material_index].name == "stone_path"], np.zeros(len(mesh.loops) * 2, dtype=np.float32)
    if laid:
        mesh.uv_layers[0].data.foreach_get("uv", uv)
    kit.unwrap(whole, grain="x")
    for f in laid:                                               # these lie on their own place in the photograph
        for loop in mesh.polygons[f].loop_indices:
            mesh.uv_layers[0].data[loop].uv = uv[2 * loop:2 * loop + 2]
    return whole


# The path from the gate to the houses, in the real slabs of make/landing.py, 1.5 times as big as they are: courses from the left to the right as one goes to the
# houses, the big ones in the middle, where the feet go. Each course: its slabs over and over ("-": turned half round), and how far before the gate it begins.
PAVED, COURSES = 1.5, [(("c2", "c1-", "c2-", "c1"), 0.9), (("e2", "e1-", "e2-", "e1"), 0.2), (("b1", "b2", "b1-", "b2-"), 0.7), (("d3", "d1-", "d2", "d3-", "d1", "d2-"), 0.3)]


def path(collection, chance):
    """The slabs of the path as objects of the material "stone_path", each with its place on the photograph (in metres of the landing's: tools/sheet.py lays it so big)."""
    import landing
    some = chance.uniform
    line = [Vector(p) for p in shape.smooth([(x, y, 0.0) for x, y in cliff.PATH], 0.25)]
    runs = [0.0]
    for a, b in zip(line, line[1:]):
        runs.append(runs[-1] + (b - a).length)

    def there(s, t):
        """The place s metres along the path, t metres to the right of its middle, and which way it goes there."""
        k = max(0, min(len(line) - 2, sum(r <= s for r in runs) - 1))
        way = (line[k + 1] - line[k]).normalized()
        spot = line[k] + way * (s - runs[k])
        return np.array([spot.x - way.y * -t, spot.y + way.x * -t]), np.array([way.x, way.y])
    big = landing.SIDE * PAVED
    broad = {row: max(np.ptp(np.array(landing.STONES[w[:2]])[:, 1]) for w in words) * big for row, (words, _s) in enumerate(COURSES)}
    left, made = -0.5 * (sum(broad.values()) + 0.02 * (len(COURSES) - 1)), []
    for row, (words, before) in enumerate(COURSES):
        s, k = -before, 0
        while s < runs[-1] - 0.3:
            word = words[k % len(words)]
            k += 1
            p = np.array(landing.STONES[word[:2]])
            middle, half = 0.5 * (p.min(0) + p.max(0)), 0.5 * np.ptp(p[:, 0]) * big
            turn = -1.0 if word.endswith("-") else 1.0
            (x, y), way = there(s + half, left + broad[row] / 2 + some(-0.03, 0.03))
            s += 2 * half + some(0.012, 0.035)
            a = math.radians(some(-1.4, 1.4))
            way = np.array([way[0] * math.cos(a) - way[1] * math.sin(a), way[0] * math.sin(a) + way[1] * math.cos(a)])
            side = np.array([-way[1], way[0]])                   # the photograph's right goes along the path, its top to the left
            q = (p - middle) * big * turn
            spots = np.array([x, y]) + q[:, :1] * way + q[:, 1:] * side
            if spots[:, 1].max() > -4.02:                        # the first ones are cut where the pier's back stands
                spots = landing.cut(spots, (-9.0, -40.0, 9.0, -4.02))
            if len(spots) < 3 or np.ptp(spots[:, 1]) < 0.12:
                continue
            spots = landing.merged(spots, 0.05 if y > -9.0 else 0.13 if y > -14.0 else 0.24)
            if len(spots) < 4:
                continue
            worn = max(0.0, 1.0 - abs(left + broad[row] / 2) / 0.8)
            soil = cliff.ground(y) if y > -14.1 else max(cliff.ground(y), -0.468 + 0.0140 * (y + 21.7))      # behind there the ground is one plane, a little higher
            top = soil + 0.045 + (0.06 if y > -4.75 else 0.0) - 0.016 * worn + some(-0.008, 0.010)
            lean = np.array([some(-0.011, 0.011), some(-0.011, 0.011)])
            count = len(spots)
            inward = []
            for i in range(count):
                run = spots[(i + 1) % count] - spots[i]
                inward.append(np.array([-run[1], run[0]]) / max(np.hypot(*run), 1e-9))
            rim = []
            for i in range(count):
                n = inward[i - 1] + inward[i]
                n = n / max(np.hypot(*n), 1e-9)
                rim.append(spots[i] + n * some(0.012, 0.024) / max(0.55, float(n @ inward[i])))
            solid = bmesh.new()
            layer = solid.loops.layers.uv.new("UVMap")
            height = lambda c: top + float((c - np.array([x, y])) @ lean)
            photo = lambda c: (np.array([(c - np.array([x, y])) @ way, (c - np.array([x, y])) @ side]) * turn / big + middle) * landing.WIDE
            rings = [[solid.verts.new((*c, height(c))) for c in rim], [solid.verts.new((*c, height(c) - some(0.012, 0.022))) for c in spots], [solid.verts.new((*c, height(c) - 0.14)) for c in spots]]
            face = solid.faces.new(rings[0])
            for loop in face.loops:
                loop[layer].uv = photo(np.array(loop.vert.co[:2]))
            for upper, lower in zip(rings, rings[1:]):
                for i in range(count):
                    j = (i + 1) % count
                    face = solid.faces.new((upper[j], upper[i], lower[i], lower[j]))
                    for loop in face.loops:                      # a side shows the stone just behind its edge
                        c = np.array(loop.vert.co[:2])
                        loop[layer].uv = photo(c + inward[i] * (0.0 if upper is rings[0] else 0.02 + (0.12 if loop.vert in lower else 0.0)))
            bmesh.ops.triangulate(solid, faces=solid.faces)
            mesh = bpy.data.meshes.new("flag")
            solid.to_mesh(mesh)
            solid.free()
            mesh.materials.append(kit.material("stone_path"))
            kit_item = bpy.data.objects.new("flag", mesh)
            collection.objects.link(kit_item)
            kit.crisp(kit_item, 30.0)
            made.append(kit_item)
        left += broad[row] + 0.02
    print("path: %d slabs, %d triangles" % (len(made), sum(len(o.data.polygons) for o in made)))
    return made


def broken_up(table, luck, size, much=1.0, back=False):
    """The old masses in pieces, but larger ones than of old: the relief brings the small cracks."""
    out = {}
    for key, (plan, low, high, lean, head, kind, large) in table.items():
        chance = luck(key)
        whole = cliff.mass(plan, low, high, lean, head)
        some = [whole] if back else cliff.crack(whole, chance, lambda place: large * much * (1.7 if key == "nose" else 1.0) * size(place), kind)
        out[key] = [cliff.chipped(piece, chance) for piece in some]
        for piece in out[key]:
            if min(v.co.z for v in piece.verts) < -31.9:
                cliff.off(piece, -cliff.Z, Vector((0.0, 0.0, -31.8)))
                cliff.done(piece)
    return out


def town(name):
    collection = kit.start(name, reference=False)
    stones = []
    luck = lambda key: random.Random("%d %s" % (cliff.SEED, key))
    add = lambda made, material="stone_dark", move=None: stones.append(shape.put(collection, made, "rock", material, move))
    masses = broken_up({**cliff.WALL, **cliff.PASS, **cliff.TEETH}, luck, cliff.fine, MUCH)
    masses.update(broken_up(cliff.BACK, luck, cliff.fine, back=True))
    ground = []
    for key, (plan, large) in cliff.CRUST.items():               # the yard's level ground, as it was; beyond the parapet it ends a little behind the rock's own edge
        plan = [(x, y - (.6 if abs(x) > 8.0 and y > -10.0 else 0.0)) for x, y in plan]
        chance = luck("crust " + key)
        whole = cliff.mass(plan, -1.2 - 0.05 * len(plan), 0.5, 0.0, (0, 0))
        flat = key != "back"
        for piece in (cliff.crack(whole, chance, lambda place: large, (1.0, 9.0, 1.0), 0.01, 16.0, 0.0) if flat else [whole]):
            here = cliff.centre(piece)
            level = Vector((here.x, here.y, cliff.ground(here.y) + (chance.uniform(-0.03, 0.01) if flat else .08)))
            cliff.off(piece, cliff.slope(chance.uniform(-0.5, 0.5), 0.8 + chance.uniform(-0.5, 0.5)) if flat else cliff.slope(0, .8), level)
            ground.append(shape.put(collection, cliff.chipped(piece, chance, 2, 0.12) if flat else cliff.done(piece), "rock", "stone_dark"))
    add(cliff.broken([((0, 1, 0), (0, -10.5, 0)), ((0, -1, 0), (0, -24.6, 0)), ((-1, 0, 0), (-24.2, 0, 0)), ((1, 0, 0), (24.2, 0, 0)), ((0, 0, 1), (0, -14, -1.6)), ((0, 0, -1), (0, 0, -31.0))]))
    for one in cliff.FOOT:
        for stone, move in cliff.course(luck, *one):
            add(stone, "stone_dark", move)
    add(masonry.core((-3.6, -4.6, -3.5), (3.6, -0.85, -2.03)))
    add(masonry.core((11.9, -7.0, -6.0), (12.6, -4.4, -3.0)))    # behind a crack left of the gate: under a bright sky the flat wall far behind it shone through
    for key, (line, heights) in cliff.PARAPET.items():
        for stone, move in cliff.parapet(luck("parapet " + key), line, heights):
            add(stone, "stone_dark", move)
    for stone, move in cliff.fallen(luck("fallen")):
        add(stone, "stone_dark", move)
    stones += path(collection, luck("path"))
    return finish(name, collection, masses, stones, cliff.EYES + [Vector((x, y, 1.6)) for x in (-2, 2) for y in (-3.4, 3, 12)], 29700 - 3150, town_box, ground)


def town_box(p):
    """Nothing beyond the model's box, and nothing of the nose before the pier's foot."""
    p[:, 0] = p[:, 0].clip(-25.9, 25.9)
    p[:, 1] = p[:, 1].clip(-29.9, 2.9)
    p[:, 2] = np.minimum(p[:, 2], 7.9)
    under = (np.abs(p[:, 0]) < 5.2) & (p[:, 2] > -9.0) & (p[:, 1] > -.45)
    p[under, 1] = -.45 - .25 * np.abs(np.sin(p[under, 0] * 5.1 + p[under, 2] * 3.7))
    return p


def needle(name):
    collection = kit.start(name, reference=False)
    luck = lambda key: random.Random("%d %s" % (far.SEED, key))
    stones = [shape.put(collection, cliff.done(cliff.mass(plan, low, high, lean, (0, 0))), "stone", "stone_dark") for plan, low, high, lean in far.CORES]
    round_ = Matrix.Rotation(math.pi, 4, "Z")
    for one in far.FOOT:
        for stone, move in cliff.course(luck, *one, back=-4.0 - (one[1] - 3.6) * 0.8, most=0.045):
            stones.append(shape.put(collection, stone, "stone", "stone_dark", round_ @ move))
    stones.append(shape.put(collection, masonry.core((-3.35, 0.45, -7.6), (3.35, 4.2, -2.02)), "stone", "stone_dark"))
    global LAMP
    LAMP = Vector((0.0, 1.0, -4.0))
    return finish(name, collection, broken_up(far.NEEDLE, luck, lambda place: 1.0, 1.25), stones, far.EYES, 7050)


MUCH = 1.45


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    good = True
    for name in sys.argv[sys.argv.index("--") + 1:] or list(ENTRIES):
        kit.SPEC["assets"].setdefault(name, ENTRIES[name])
        (town if name == "cliff_town_d" else needle)(name)
        good = kit.export(name) and kit.check(name) and good
    sys.exit(0 if good else 1)
