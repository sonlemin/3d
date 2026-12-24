"""real_branches.py: three lantern poles of real dead trees (Poly Haven, CC0), bent into shape. Stand-ins for branch_a, b, c of make/look_branches.py.

    python3 <folder>/tools/base.py get dry_branches_medium_01:2k dead_quiver_trunk:2k dead_tree_trunk:2k dead_tree_trunk_02:2k
    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/real_branches.py -- [real_branch_a ...]

Writes work/real_branch_a.glb, _b, _c. The origin is the foot on the side beam's top; the arm reaches to -x; the loop for the lantern
hangs where the contract has it, its lowest point at (-2.375, 0, 2.38).

real_branch_a  one limb that grew crooked: it stands on its broken butt, bends over and carries alone. Its twigs broke off long ago.
real_branch_b  a young trunk with a fork on top. In the fork lies a long branch, bound to the trunk in two places.
real_branch_c  a split log. Its arm is a branch with all its twigs, and a brace under it, bound in three places.

What wants to tip a pole inward is the lantern on its long arm. So what holds it is on the outside: an iron strap runs down the trunk, over
the beam's top and down its outer face, spiked there; two bands press the trunk to it. Between the planks there is a slot 12 cm wide: below
the deck's top the foot is hewn to that. The photographs keep the bark; only the pale trunk is darkened, or it would outshine the planks.
"""
import json
import math
import pathlib
import random
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import base
import bmesh
import bpy
import kit
import numpy as np
import photo
import shape
from mathutils import Vector

DECK = 0.08                                                     # the planks' top over the foot
TIP = (-2.395, 0.0, 2.520)                                      # where the branch passes over the loop


def darker(name, much, gray):
    """A second set of the same photographs, darker and with less colour: work/bases/<name>_night/."""
    folder, files = base.HERE / (name + "_night"), base.photographs(name)
    if (folder / "photographs.json").exists():
        return
    (folder / "textures").mkdir(parents=True, exist_ok=True)
    seen = photo.read(files["colour"])[::-1]
    light = np.where(seen <= 0.04045, seen / 12.92, ((seen + 0.055) / 1.055) ** 2.4)
    mean = light.mean(-1, keepdims=True)
    light = (mean + (light - mean) * (1.0 - gray)) * much
    out = np.where(light <= 0.0031308, light * 12.92, 1.055 * np.maximum(light, 1e-9) ** (1 / 2.4) - 0.055)
    high, wide = out.shape[:2]
    image = bpy.data.images.new("darker", wide, high, alpha=False)
    image.colorspace_settings.name = "Non-Color"
    image.pixels.foreach_set(np.dstack([out, np.ones((high, wide))]).astype(np.float32).ravel())
    image.filepath_raw, image.file_format = str(folder / "textures" / "colour.png"), "PNG"
    image.save()
    bpy.data.images.remove(image)
    up = lambda file: "../%s/%s" % (name, file.relative_to(base.HERE / name))
    (folder / "photographs.json").write_text(json.dumps({name + "_night": {"colour": "textures/colour.png", **{k: up(f) for k, f in files.items() if k != "colour"}}}))


class Way:
    """A soft line through some points, with two directions across it that turn as little as they can."""

    def __init__(self, points):
        path = shape.smooth([Vector(p) for p in points], 0.03)
        frames, self.long = shape._frames(path, False)
        self.at = np.array([f[3] for f in frames])
        self.spot, self.right, self.up = (np.array([list(f[k]) for f in frames]) for k in (0, 1, 2))
        self.run = np.gradient(self.spot, self.at, axis=0)

    def __call__(self, s, a, b):
        """The place `s` metres along, `a` and `b` metres across."""
        inside = np.clip(s, 0.0, self.long)
        pick = lambda table: np.stack([np.interp(inside, self.at, table[:, k]) for k in range(3)], 1)
        run = pick(self.run)
        run /= np.maximum(np.linalg.norm(run, axis=1, keepdims=True), 1e-9)
        return pick(self.spot) + run * (s - inside)[:, None] + pick(self.right) * a[:, None] + pick(self.up) * b[:, None]


def limb(home, model, which, stuff, way, girth, triangles, flip=False, crook=0.6, roll=0.0, span=(0.0, 1.0), keep=(1.0, 1.0)):
    """A real branch laid along `way`. `span`: the part of it that is used, from its butt; `girth`: [(how far along, how much of its own
    thickness)]; `crook`: how much of its own crookedness is kept; `roll`: turned round itself, degrees; `keep`: leave the ends as they are (0) or cut them (1)."""
    before = set(bpy.data.objects)
    file = base.HERE / model / (model + ".gltf")
    bpy.ops.import_scene.gltf(filepath=str(file))
    new = [o for o in bpy.data.objects if o not in before]
    item = next(o for o in new if o.type == "MESH" and (which is None or o.name.startswith(which)))
    item.data.transform(item.matrix_world)
    item.matrix_world.identity()
    if "custom_normal" in item.data.attributes:
        item.data.attributes.remove(item.data.attributes["custom_normal"])
    welded = bmesh.new()                                        # a .gltf is cut open along the seams of its picture: closed again, or thinning tears it
    welded.from_mesh(item.data)
    bmesh.ops.remove_doubles(welded, verts=welded.verts, dist=1e-5)
    welded.to_mesh(item.data)
    welded.free()
    many = sum(len(p.vertices) - 2 for p in item.data.polygons)
    p = np.empty(len(item.data.vertices) * 3)
    item.data.vertices.foreach_get("co", p)
    p = p.reshape(-1, 3)
    axis = int(np.argmax(p.max(0) - p.min(0)))
    rest = [(axis + 1) % 3, (axis + 2) % 3]
    low, high = p[:, axis].min(), p[:, axis].max()
    far = lambda q: (lambda t: 1.0 - t if flip else t)((q[:, axis] - low) / (high - low))
    # its middle line: the median in 48 slices, made soft
    t, marks = far(p), (np.arange(48) + 0.5) / 48
    mid = np.array([np.median(p[(t >= m - 1.5 / 48) & (t <= m + 1.5 / 48)][:, rest], axis=0) if ((t >= m - 1.5 / 48) & (t <= m + 1.5 / 48)).sum() > 3 else [np.nan] * 2 for m in marks])
    for k in range(2):
        good = ~np.isnan(mid[:, k])
        mid[:, k] = np.interp(marks, marks[good], mid[good, k])
        for _n in range(4):
            mid[1:-1, k] = (mid[:-2, k] + 2.0 * mid[1:-1, k] + mid[2:, k]) / 4.0
    share = np.mean((t > span[0]) & (t < span[1]))
    fewer = item.modifiers.new("fewer", "DECIMATE")
    fewer.ratio = min(1.0, triangles / max(share, 0.05) / many)
    seen = bpy.context.evaluated_depsgraph_get()
    mesh = bpy.data.meshes.new_from_object(item.evaluated_get(seen), preserve_all_data_layers=True, depsgraph=seen)
    for old in new:
        bpy.data.objects.remove(old)
    q = np.empty(len(mesh.vertices) * 3)
    mesh.vertices.foreach_get("co", q)
    q = q.reshape(-1, 3)
    t = far(q)
    c = np.stack([np.interp(t, marks, mid[:, k]) for k in range(2)], 1)
    ends = np.array([[np.interp(e, marks, mid[:, k]) for k in range(2)] for e in span])
    part = (t - span[0]) / (span[1] - span[0])
    line = ends[0] + (ends[1] - ends[0]) * np.clip(part, 0, 1)[:, None]
    long = way.long / ((span[1] - span[0]) * (high - low))      # how much longer it becomes
    thick = np.interp(part, *zip(*girth))[:, None]
    bend = np.clip(np.minimum(part, 1.0 - part) / 0.08, 0.0, 1.0)[:, None]
    d = (q[:, rest] - c) * thick + (c - line) * crook * bend * long ** 0.5
    turn = math.radians(roll)
    a, b = d[:, 0] * math.cos(turn) - d[:, 1] * math.sin(turn), d[:, 0] * math.sin(turn) + d[:, 1] * math.cos(turn)
    if flip:
        b = -b                                                  # turned end for end, not mirrored
    q = way(part * way.long, a, b)
    mesh.vertices.foreach_set("co", q.astype(np.float32).ravel())
    # what stands out over its two ends is cut off
    made = bmesh.new()
    made.from_mesh(mesh)
    bmesh.ops.remove_doubles(made, verts=made.verts, dist=1e-4)
    layer = made.loops.layers.uv[0]
    for s, sign, do in ((0.0, -1.0, keep[0]), (way.long, 1.0, keep[1])):
        if not do:
            continue
        spot = Vector(way(np.array([s]), np.zeros(1), np.zeros(1))[0])
        ahead = (Vector(way(np.array([min(s + 0.02, way.long)]), np.zeros(1), np.zeros(1))[0]) - Vector(way(np.array([max(s - 0.02, 0.0)]), np.zeros(1), np.zeros(1))[0])).normalized()
        near = [f for f in made.faces if min((v.co - spot).length for v in f.verts) < 0.6]
        geom = set(near) | {e for f in near for e in f.edges} | {v for f in near for v in f.verts}
        bmesh.ops.bisect_plane(made, geom=list(geom), dist=1e-5, plane_co=spot, plane_no=ahead * sign, clear_outer=True)
    # loose scraps, then lids
    pieces, seen_ = [], set()
    for v in made.verts:
        if v in seen_:
            continue
        piece, open_ = [], [v]
        seen_.add(v)
        while open_:
            w = open_.pop()
            piece.append(w)
            for e in w.link_edges:
                o = e.other_vert(w)
                if o not in seen_:
                    seen_.add(o)
                    open_.append(o)
        pieces.append(piece)
    pieces.sort(key=len, reverse=True)
    bmesh.ops.delete(made, geom=[v for piece in pieces[1:] for v in piece], context="VERTS")
    edges = [e for e in made.edges if e.is_boundary]
    if edges:
        for face in bmesh.ops.holes_fill(made, edges=edges, sides=0)["faces"]:
            for loop in face.loops:
                other = next((l for l in loop.vert.link_loops if l.face is not face and l[layer].uv.length > 0), None)
                if other is not None:
                    loop[layer].uv = other[layer].uv
    bmesh.ops.triangulate(made, faces=[f for f in made.faces if len(f.verts) > 3])
    bmesh.ops.recalc_face_normals(made, faces=made.faces)
    fresh = bpy.data.meshes.new(stuff)
    made.to_mesh(fresh)
    made.free()
    fresh.uv_layers[0].name = "UVMap"
    fresh.materials.clear()
    skin = kit.material(stuff)
    fresh.materials.append(skin)
    fresh.polygons.foreach_set("material_index", [0] * len(fresh.polygons))
    fresh.calc_loop_triangles()
    uv = np.empty(len(fresh.loops) * 2)
    fresh.uv_layers[0].data.foreach_get("uv", uv)
    uv, corners = uv.reshape(-1, 2), np.array([t.loops[:] for t in fresh.loop_triangles])
    one, two = uv[corners[:, 1]] - uv[corners[:, 0]], uv[corners[:, 2]] - uv[corners[:, 0]]
    flat = np.abs(one[:, 0] * two[:, 1] - one[:, 1] * two[:, 0]).sum() / 2.0
    skin["metres"] = math.sqrt(sum(t.area for t in fresh.loop_triangles) / flat)
    fresh.uv_layers[0].data.foreach_set("uv", (uv * skin["metres"]).ravel())
    made_ = bpy.data.objects.new(stuff, fresh)
    home.objects.link(made_)
    kit.crisp(made_, 62.0)
    print("limb: %s: %d triangles, %.2f m long (it grew %.2f m), its photographs cover %.2f m" % (stuff, len(corners), way.long, (span[1] - span[0]) * (high - low), skin["metres"]))
    return made_


def corners_of(items):
    out = []
    for item in items:
        q = np.empty(len(item.data.vertices) * 3)
        item.data.vertices.foreach_get("co", q)
        e = np.array([ed.vertices[:] for ed in item.data.edges])
        q = q.reshape(-1, 3)
        out += [q, (q[e[:, 0]] + q[e[:, 1]]) / 2.0, q[e[:, 0]] * 0.75 + q[e[:, 1]] * 0.25, q[e[:, 0]] * 0.25 + q[e[:, 1]] * 0.75]       # the middles of the edges too: few corners lie in a thin slice
    return np.concatenate(out)


def hull(flat):
    """The rubber band round some points of a plane."""
    points = sorted(set(map(tuple, flat.round(5))))
    cross = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    half = []
    for order in (points, points[::-1]):
        side = []
        for q in order:
            while len(side) > 1 and cross(side[-2], side[-1], q) <= 0:
                side.pop()
            side.append(q)
        half.append(side[:-1])
    return np.array(half[0] + half[1])


def round_it(cloud, middle, way, levels, count, slab=0.028, near=0.30):
    """For each level along `way`: `count` places on a band drawn tight round everything that is there, the way out at each, and how far
    the straight pieces between them would cut into the wood. And a function that makes places in the room of them."""
    way = Vector(way).normalized()
    a = way.orthogonal().normalized()
    b = way.cross(a)
    a, b, axis, middle = np.array(a), np.array(b), np.array(way), np.array(middle)
    rel = cloud - middle
    high, flat = rel @ axis, np.stack([rel @ a, rel @ b], 1)
    out = []
    for level in levels:
        ring = hull(flat[(np.abs(high - level) < slab) & (np.linalg.norm(flat, axis=1) < near)])
        core = (ring.min(0) + ring.max(0)) / 2.0
        closed = np.vstack([ring, ring[:1]])
        run = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(closed, axis=0), axis=1))])
        dense = np.linspace(0.0, run[-1], 721)[:-1]
        places = np.stack([np.interp(dense, run, closed[:, k]) for k in (0, 1)], 1)
        first = int(np.argmin(np.abs(np.arctan2(*(places - core).T[::-1]))))        # every ring begins on the same side
        chosen = places[(first + np.round(np.arange(count) * 720 / count).astype(int)) % 720]
        ahead = np.roll(chosen, -1, 0) - np.roll(chosen, 1, 0)
        outward = np.stack([ahead[:, 1], -ahead[:, 0]], 1) / np.linalg.norm(ahead, axis=1, keepdims=True)
        side = np.roll(chosen, -1, 0) - chosen
        square = np.stack([side[:, 1], -side[:, 0]], 1) / np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-9)
        cut = max(0.0, float((((ring[:, None] - chosen[None]) * square[None]).sum(-1)).max()))
        out.append([(q, n, cut) for q, n in zip(chosen, outward)])
    place = lambda level, one, more: Vector(middle + axis * level + a * (one[0][0] + one[1][0] * (more + one[2])) + b * (one[0][1] + one[1][1] * (more + one[2])))
    return out, place


def pinch(home, items, middle, way, outer, high, thick):
    """Where two limbs stand apart in one lashing: turns laid across it between them, that pull it tight. Nothing where they touch."""
    from hook import skin
    way, middle, spots = Vector(way).normalized(), Vector(middle), []
    for item in items:
        near = [q for q in (Vector(v) for v in corners_of([item])) if abs((q - middle).dot(way)) < 0.05 and (q - middle).length < 0.25]
        if len(near) > 5:
            spots.append((sum(near, Vector()) / len(near), near))
    if len(spots) != 2:
        return []
    d = spots[1][0] - spots[0][0]
    d = (d - way * d.dot(way)).normalized()
    low, up = max((q - middle).dot(d) for q in spots[0][1]), min((q - middle).dot(d) for q in spots[1][1])
    if up - low < 0.040:
        return []
    turns, step, e = max(2, min(3, int((up - low) / (thick * 1.9)))), thick * 1.9, way.cross(d)
    across, here = [], (low + up) / 2.0
    for k, q in enumerate(outer):
        r = outer[(k + 1) % len(outer)]
        a, b = (q - middle).dot(d) - here, (r - middle).dot(d) - here
        if (a < 0) != (b < 0):
            across.append(((q + (r - q) * (a / (a - b))) - middle).dot(e))
    rings, runs = [], []
    for k in range(turns * 2 + 1):
        fat, at = thick * (1.0 if k % 2 else 0.25), here + (k / 2.0 - turns / 2.0) * step
        e0, e1, h, c = min(across) - fat * 0.8, max(across) + fat * 0.8, high / 2.0 + fat * 0.9, thick * 1.1
        rings.append([middle + d * at + e * x + way * z for x, z in ((e1, h - c), (e1, c - h), (e1 - c, -h), (e0 + c, -h), (e0, c - h), (e0, h - c), (e0 + c, h), (e1 - c, h))])
        runs.append(k * step / 2.0)
    girth = sum((rings[1][(i + 1) % 8] - rings[1][i]).length for i in range(8))
    return [skin(home, rings, runs, girth, 0.3, kit.material("rope"), "pinch", crease=62.0)]


def wound(home, items, middle, way, turns, thick, chance, count=10, tails=1, hollow=True):
    """Rope wound tight round everything of `items` that passes here: one skin with a ridge for each turn, open between the limbs."""
    from hook import skin
    pitch, cloud = thick * 1.9, corners_of(items)
    levels = [(k / 2.0 - turns / 2.0) * pitch for k in range(turns * 2 + 1)]
    rows, place = round_it(cloud, middle, way, levels, count)
    rings = []
    for k, (level, row) in enumerate(zip(levels, rows)):
        ridge = k % 2 == 1
        if ridge or k == 0:
            tilt, lie, fat = chance.uniform(0.0, 0.22) * pitch, chance.uniform(0, math.tau), chance.uniform(0.86, 1.10)
        rings.append([place(level + tilt * math.sin(i * math.tau / count + lie), one, thick * fat if ridge else thick * 0.22) for i, one in enumerate(row)])
    girth = sum((rings[1][(i + 1) % count] - rings[1][i]).length for i in range(count))
    if hollow:
        ridge, high = rings[turns // 2 * 2 + 1 if turns // 2 * 2 + 1 < len(rings) else 1], levels[-1] - levels[0]
        rings += [[place(levels[k] - way_in, one, -0.8 * thick) for one in rows[k]] for k, way_in in ((len(levels) - 1, 0.003), (0, -0.003))]
        made = [skin(home, rings, levels + [levels[-1] + 0.02, levels[-1] + 0.02 + high, levels[-1] + 0.04 + high], girth, 0.0, kit.material("rope"), "wound", closed=True, crease=62.0)]
        made += pinch(home, items, middle, way, ridge, high, thick)
    else:
        made = [skin(home, rings, levels, girth, 0.0, kit.material("rope"), "wound", crease=62.0)]
    for _n in range(tails):                                     # the end, tucked under and hanging a hand's breadth
        i, k = chance.randrange(count), 1
        foot = rings[k][i]
        out = (foot - Vector(middle)).normalized()
        path = [foot - out * thick * 0.6, foot + out * thick * 0.5 + Vector((0, 0, -0.012)), foot + out * thick * 0.55 + Vector((0.004, 0.003, -0.055)), foot + out * thick * 0.4 + Vector((-0.004, 0.004, -0.115 - chance.uniform(0, 0.05)))]
        end = shape.put(home, shape.rope(shape.smooth(path, 0.022), thick * 0.62, strands=2, points=1), "tail", "rope")
        kit.crisp(end, 62.0), kit.unwrap(end, "z")
        made.append(end)
    return made


def band(home, items, middle, way, high, thick, count=12):
    """An iron band that hugs what it holds."""
    from hook import skin
    levels = [-high / 2, -high / 2, high / 2, high / 2]
    rows, place = round_it(corners_of(items), middle, way, levels, count)
    rings = [[place(level, one, more) for one in row] for level, row, more in zip(levels, rows, (-0.012, thick, thick, -0.012))]
    girth = sum((rings[1][(i + 1) % count] - rings[1][i]).length for i in range(count))
    return skin(home, rings, [0.0, 0.012, 0.012 + high, 0.024 + high], girth, 0.0, base.use("old_iron", 0.5), "band", crease=30.0)


def foot(home, trunk, chance):
    """What holds the pole: the hewn foot in its slot, the strap down the beam's outer face, two bands."""
    q = np.empty(len(trunk.data.vertices) * 3)
    trunk.data.vertices.foreach_get("co", q)
    q = q.reshape(-1, 3)
    free = np.clip((q[:, 2] - DECK) / 0.10, 0.0, 1.0)            # above the deck it may be as thick as it likes
    room = 0.050 + 0.10 * free
    q[:, 1] = np.clip(q[:, 1], -room, room)
    q[:, 0] = np.where(q[:, 2] < DECK + 0.02, np.clip(q[:, 0], -0.100, 0.085), q[:, 0])
    trunk.data.vertices.foreach_set("co", q.astype(np.float32).ravel())
    trunk.data.update()
    kit.crisp(trunk, 62.0)
    cloud = corners_of([trunk])
    side = lambda z: float(np.quantile(cloud[(np.abs(cloud[:, 2] - z) < 0.035) & (np.abs(cloud[:, 1]) < 0.030)][:, 0], 0.80)) + 0.0030      # let into the bark a little
    path = [(side(0.44), 0, 0.455), (side(0.30), 0, 0.30), (side(0.16), 0, 0.16), (side(0.05), 0, 0.050), (side(0.03) + 0.006, 0, 0.0075), (0.118, 0, 0.0060), (0.1295, 0, -0.004), (0.1295, 0, -0.130), (0.1290, 0, -0.255)]
    strap = shape.put(home, shape.tube(path, (0.0300, 0.0050), 4), "strap", base.use("old_iron", 0.5).name)
    kit.crisp(strap, 30.0), kit.unwrap(strap, "z")
    parts = [strap]
    for x, z, way in ((0.1295, -0.075, (1, 0, 0)), (0.1295, -0.205, (1, 0, 0)), (side(0.235), 0.235, (1, 0, 0.1))):              # spikes, their heads beaten flat
        head = shape.Face((x + 0.002, chance.uniform(-0.004, 0.004), z), out=way, along=(0, 0, 1)).cone(0, 0, 0.0105, 0.0070, 0.0045, -0.0055, sides=6, turn=chance.uniform(0, 1))
        item = shape.put(home, head, "spike", "scan_old_iron")
        kit.crisp(item, 30.0), kit.unwrap(item, "z")
        parts.append(item)
    for z in (0.150, 0.385):
        slab = cloud[np.abs(cloud[:, 2] - z) < 0.04]
        middle = (slab[:, 0].mean(), slab[:, 1].mean(), z + chance.uniform(-0.01, 0.01))
        parts.append(band(home, [trunk, strap], middle, (chance.uniform(-0.05, 0.05), chance.uniform(-0.04, 0.04), 1.0), 0.030, 0.0055))
    return parts


def loop(home, arm, chance):
    """The loop the lantern hangs in, and the cord that keeps it from sliding: its lowest point at (-2.375, 0, 2.38) or so."""
    eye = Vector((-2.4200, 0.004, 2.455))
    ring = [eye + Vector((0.034 * math.sin(a), 0.0, 0.075 * math.cos(a))) for a in (math.tau * i / 14 for i in range(14))]
    made = shape.put(home, shape.tube(ring, 0.009, 5, closed=True), "loop", "rope")
    kit.crisp(made, 60.0), kit.unwrap(made, "z")
    cloud = corners_of([arm])
    at = lambda x: cloud[np.abs(cloud[:, 0] - x) < 0.03].mean(0)
    here = at(-2.385)
    return [made] + wound(home, [arm], here, at(-2.35) - at(-2.42), 3, 0.0085, chance, count=10, tails=1, hollow=False)


def close_to(limbs, spot, reach=0.12):
    """The middle of what passes near `spot`."""
    cloud = corners_of(limbs)
    near = cloud[np.linalg.norm(cloud - np.array(spot), axis=1) < reach]
    return near.mean(0)


def pole_a(home, chance):
    way = Way([(-0.010, 0, 0.0), (0.012, 0.004, 0.40), (0.034, 0.022, 0.86), (-0.036, 0.030, 1.24), (-0.030, -0.012, 1.66), (-0.190, -0.040, 2.02), (-0.330, -0.020, 2.34), (-0.720, 0.040, 2.500), (-1.060, 0.034, 2.700), (-1.500, -0.030, 2.650),
               (-1.880, -0.026, 2.690), (-2.200, 0.006, 2.580), (-2.460, 0.000, 2.480)])
    trunk = limb(home, "dead_tree_trunk_02", None, "scan_dead_tree_trunk_02", way, [(0.0, 0.330), (0.30, 0.300), (0.55, 0.270), (0.78, 0.205), (1.0, 0.125)], 2050, flip=True, crook=0.10, roll=-40.0, span=(0.03, 0.97))
    return [trunk], trunk, trunk, []


def pole_b(home, chance):
    darker("dead_quiver_trunk", 0.42, 0.45)
    trunk = limb(home, "dead_quiver_trunk", None, "scan_dead_quiver_trunk_night", Way([(-0.012, 0, 0.0), (0.012, 0.0, 0.55), (0.022, -0.006, 1.10), (0.004, 0.004, 1.65), (-0.010, 0.0, 2.20)]),
                 [(0.0, 0.62), (0.12, 0.60), (0.5, 0.66), (0.80, 0.62), (0.92, 0.80), (1.0, 0.98)], 700, crook=1.0, roll=20.0, span=(0.02, 1.0), keep=(1.0, 0.0))
    arm = limb(home, "dry_branches_medium_01", "dry_branches_medium_01_b", "scan_dry_branches_medium_01", Way([(0.040, 0.092, 1.05), (0.030, 0.086, 1.55), (-0.010, 0.040, 2.05), (-0.140, 0.010, 2.340), (-0.360, -0.030, 2.450), (-0.700, -0.030, 2.680), (-1.250, 0.020, 2.690), (-1.620, 0.030, 2.600), (-2.050, 0.000, 2.640), (-2.450, 0.0, 2.500)]),
               [(0.0, 1.75), (0.4, 1.65), (0.75, 1.25), (1.0, 0.95)], 650, flip=True, crook=0.45, roll=60.0, span=(0.02, 0.985))
    ties = [((0.03, 0.045, 1.28), (0, 0, 1), 6, 0.0125), ((0.0, 0.05, 1.86), (-0.03, -0.06, 1), 5, 0.0125)]
    return [trunk, arm], trunk, arm, ties


def pole_c(home, chance):
    trunk = limb(home, "dead_tree_trunk", None, "scan_dead_tree_trunk", Way([(-0.010, 0, 0.0), (0.006, 0.004, 0.60), (0.014, -0.004, 1.25), (0.0, 0.004, 1.90), (0.012, 0.0, 2.52)]),
                 [(0.0, 0.60), (0.5, 0.56), (0.9, 0.55), (1.0, 0.75)], 470, flip=True, crook=1.1, roll=0.0, span=(0.03, 1.0), keep=(1.0, 0.0))
    arm = limb(home, "dry_branches_medium_01", "dry_branches_medium_01_a", "scan_dry_branches_medium_01", Way([(0.060, -0.098, 1.78), (0.010, -0.096, 2.08), (-0.150, -0.070, 2.36), (-0.480, -0.020, 2.500), (-0.780, 0.010, 2.660), (-1.150, 0.010, 2.620), (-1.700, 0.010, 2.660), (-2.200, 0.004, 2.570), (-2.440, 0.0, 2.500)]),
               [(0.0, 1.30), (0.35, 1.25), (0.7, 1.05), (1.0, 0.95)], 520, crook=0.55, roll=100.0, span=(0.02, 0.80))
    brace = limb(home, "dry_branches_medium_01", "dry_branches_medium_01_c", "scan_dry_branches_medium_01__brace", Way([(-0.030, 0.084, 1.02), (-0.100, 0.084, 1.26), (-0.440, 0.082, 1.80), (-0.760, 0.078, 2.28), (-0.990, 0.066, 2.520), (-1.260, 0.062, 2.660)]),
                 [(0.0, 0.85), (0.5, 0.85), (1.0, 0.72)], 205, crook=0.45, roll=0.0, span=(0.02, 0.98))
    ties = [((-0.01, -0.05, 2.02), (0.0, 0, 1), 5, 0.0120), ((-0.05, 0.04, 1.17), (-0.18, 0, 1), 5, 0.0115), ((-1.120, 0.035, 2.61), (1, 0, -0.15), 4, 0.0110)]
    return [trunk, arm, brace], trunk, arm, ties


POLES = {"real_branch_a": (pole_a, 5), "real_branch_b": (pole_b, 9), "real_branch_c": (pole_c, 16)}


def whole(name, home):
    """One pole as one mesh in the collection `home`."""
    import hook
    if not (base.HERE / "old_iron" / "photographs.json").exists():
        hook.iron()
    make, seed = POLES[name]
    chance = random.Random(seed)
    limbs, trunk, arm, ties = make(home, chance)
    parts = foot(home, trunk, chance)
    for k, (spot, way, turns, thick) in enumerate(ties):
        parts += wound(home, limbs, close_to(limbs, spot), way, turns, thick, chance, tails=1 if k == 0 else 0)
    if name == "real_branch_b":                                 # the arm cracked across its bark once: cord wound round the crack
        parts += wound(home, [arm], close_to([arm], (-0.022, 0.040, 2.050)), (-0.35, -0.12, 1), 4, 0.0065, chance, count=8, tails=0, hollow=False)
    parts += loop(home, arm, chance)
    count = {}
    for item in limbs + parts:
        key = item.name.split(".")[0]
        count[key] = count.get(key, 0) + sum(len(p.vertices) - 2 for p in item.data.polygons)
    print("parts:", count)
    return kit.join(limbs + parts, name)


def build(name):
    """The stand-in of the pictures: work/<name>.glb. The game's own three are written by make/lantern_pole.py."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    made = whole(name, bpy.context.scene.collection)
    bpy.ops.object.select_all(action="DESELECT")
    made.select_set(True)
    kit.WORK.mkdir(parents=True, exist_ok=True)
    out = kit.WORK / (name + ".glb")
    bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", use_selection=True, export_yup=True, export_texcoords=True, export_normals=True, export_materials="EXPORT", export_extras=True)
    low, high = kit._bounds([made])
    print("built: %s, %d triangles, %s to %s" % (out.name, sum(len(p.vertices) - 2 for p in made.data.polygons), [round(v, 3) for v in low], [round(v, 3) for v in high]))


if __name__ == "__main__":
    for word in [w for w in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []) if w in POLES] or POLES:
        build(word)
