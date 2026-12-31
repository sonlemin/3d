"""ally_face.py: the head of the ally (make/ally_c.py): sixty years, forty of them on the river.

Built on a real sculpted head: "Body Male - Realistic" by Dan Ulrich in Blender Studio's Human Base Meshes 1.4.1 (CC0 in the file's own asset data,
https://download.blender.org/demo/asset-bundles/human-base-meshes/). It is a young, calm, even face. What the years do to it was read off old portraits, and mixed,
so that it is nobody's likeness:
- folds beside nose and mouth, bags, loose cheeks, furrows between the brows: "Figure 3: The face of an old man", 1854-56, CC0, https://www.metmuseum.org/art/collection/search/623026
- the bent nose, the heavy lids, hollow cheeks: "Portrait of an Old Man", CC0, https://www.metmuseum.org/art/collection/search/440840 and .../437055
- the big moustache that hangs over the mouth, cheekbones, squinting eyes: a log driver of Loeten, public domain (Domkirkeodden)

    head(person)     the head on this body as it stands in the base: a Piece with weights, .hair (1 where hair grows) and .middle (between its eyes)
    LINES            the folds as lines, in millimetres from the middle between the eyes: make/ally_wear.py draws ink along some of them
"""
import pathlib
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import base
import clay
import numpy as np
from clay import smooth

SIZE = 1.05                                                       # the drawing's head is a little larger than life
# (x, z) in millimetres, x outward, 0 between the eyes; side: 1 the left, -1 the right, 0 both. deep: of the groove, wide: half its width, full: how far the flesh beside it swells, off: on which side
#            name        side  points                                                       deep  wide  full  ink
LINES = [("fold", 1, ((17, -33), (24, -42), (31, -54), (36, -66), (38, -78), (36, -87)), 3.4, 2.6, 3.0, 1.0),
         ("fold", -1, ((17, -32), (25, -42), (33, -55), (38, -68), (39, -82), (35, -94)), 4.0, 2.7, 3.4, 1.0),
         ("jowl", 1, ((31, -80), (34, -90), (34, -101)), 2.0, 2.2, 1.4, .6), ("jowl", -1, ((30, -82), (33, -94), (31, -106)), 2.4, 2.2, 1.6, .8),
         ("tear", 0, ((15, -8), (20, -15), (28, -20), (38, -20)), 2.0, 2.4, 0.0, .75),
         ("tear2", 0, ((22, -23), (31, -28), (41, -29)), 1.2, 2.2, 0.0, .3),
         ("crow", 0, ((49, 2), (57, 6), (65, 11)), 1.5, 1.5, .5, .8), ("crow", 0, ((49, -3), (59, -4), (68, -4)), 1.7, 1.5, .5, .9), ("crow", 0, ((47, -8), (56, -13), (64, -18)), 1.4, 1.5, .5, .7),
         ("scowl", 1, ((6, 6), (7, 15), (9, 25)), 2.0, 1.8, .8, .9), ("scowl", -1, ((8, 6), (8, 16), (6, 28)), 2.6, 1.9, .9, 1.0), ("root", 0, ((-9, 3), (0, 1), (9, 3)), 1.6, 1.8, 0.0, .5),
         ("brow1", 0, ((-42, 31), (-20, 34), (0, 32), (20, 35), (42, 31)), 1.3, 1.9, .5, .7), ("brow2", 0, ((-38, 41), (-15, 43), (4, 41), (22, 43), (40, 40)), 1.3, 2.0, .5, .5),
         ("cheek", 0, ((50, -36), (52, -48), (51, -60)), 1.8, 2.6, .8, .5), ("cheek", 0, ((58, -40), (60, -52), (57, -66)), 1.3, 2.4, .5, .3),
         ("chin", 0, ((-14, -91), (0, -88), (14, -91)), 1.8, 2.2, .6, .5)]


def real():
    """The head, neck and shoulders of the real base, cut out once: work/bases/studio_head/head.npz, in millimetres from the middle between its eyes."""
    folder = base.HERE / "studio_head"
    file = folder / "head.npz"
    if not file.exists():
        import arms_form
        import bpy
        import shutil
        import urllib.request
        import zipfile
        folder.mkdir(parents=True, exist_ok=True)
        zip_, blend = folder / "bundle.zip", folder / "bundle.blend"
        with urllib.request.urlopen(urllib.request.Request(arms_form.BUNDLE, headers={"User-Agent": "model-reference-fetcher/1.0"}), timeout=300) as got, open(zip_, "wb") as out:
            shutil.copyfileobj(got, out)
        with zipfile.ZipFile(zip_) as pack:
            name = next(n for n in pack.namelist() if n.endswith("human_base_meshes_bundle.blend"))
            with pack.open(name) as got, open(blend, "wb") as out:
                shutil.copyfileobj(got, out)
        names = ["GEO-body_male_realistic", "GEO-body_male_realistic.eye.L", "GEO-body_male_realistic.eye.R"]
        with bpy.data.libraries.load(str(blend), link=False) as (_there, here):
            here.objects = list(names)
        found = {}
        for item, name in zip(here.objects, names):
            bpy.context.scene.collection.objects.link(item)
            for m in item.modifiers:
                if m.type == "MULTIRES":
                    m.levels = 3
        bpy.context.view_layer.update()
        for item, name in zip(here.objects, names):
            mesh = item.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
            mesh.calc_loop_triangles()
            v, f = np.empty(len(mesh.vertices) * 3), np.empty(len(mesh.loop_triangles) * 3, dtype=np.int32)
            mesh.vertices.foreach_get("co", v)
            mesh.loop_triangles.foreach_get("vertices", f)
            world = np.array(item.matrix_world)
            found[name[-1]] = (v.reshape(-1, 3) @ world[:3, :3].T + world[:3, 3], f.reshape(-1, 3))
        for item in here.objects:
            bpy.data.objects.remove(item)
        middle = (found["L"][0].mean(0) + found["R"][0].mean(0)) / 2
        v, f = found["c"]
        f = f[(v[:, 2] > 1.36)[f].all(1)]
        used = np.unique(f)
        new = np.full(len(v), -1)
        new[used] = np.arange(len(used))
        eyes = [[*((found[k][0].min(0) + found[k][0].max(0)) / 2 - middle) * 1000, np.ptp(found[k][0][:, 0]) * 500] for k in "LR"]
        np.savez_compressed(file, v=((v[used] - middle) * 1000).astype(np.float32), f=new[f].astype(np.int32), eyes=np.array(eyes))
        zip_.unlink()
        blend.unlink()
    got = np.load(file)
    return got["v"].astype(float), got["f"], got["eyes"]


def hill(v, at, size):
    """1 at a place, 0 far from it: at (x, y, z), size (x, y, z), millimetres; None in a direction that does not count."""
    far = sum(((v[:, k] - at[k]) / size[k]) ** 2 for k in range(3) if at[k] is not None)
    return np.exp(-far)


def curve(points, many=40):
    p = np.array(points, dtype=float)
    t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    x = np.linspace(0, t[-1], many)
    row = np.stack([np.interp(x, t, p[:, k]) for k in range(p.shape[1])], 1)
    for _k in range(6):
        row[1:-1] = .25 * row[:-2] + .5 * row[1:-1] + .25 * row[2:]
    return row


def along(x, z, line):
    """(metres... millimetres off a line, plus on its outer side; how far along it, 0 to 1), seen from in front."""
    row = curve(line)
    spots, out, at = np.column_stack([x, z]), np.full(len(x), 1e9), np.zeros(len(x))
    for i in range(len(row) - 1):
        a, b = row[i], row[i + 1]
        way = b - a
        t = np.clip((spots - a) @ way / (way @ way), 0, 1)
        off = spots - a - t[:, None] * way
        far = np.linalg.norm(off, axis=1)
        near = far < np.abs(out)
        side = np.sign(-(way[0] * off[:, 1] - way[1] * off[:, 0]))
        out = np.where(near, far * np.where(side == 0, 1, side), out)
        at = np.where(near, (i + t) / (len(row) - 1), at)
    return out, at


def lines(v):
    """For every fold: (its row in LINES, how far off, how far along), for spots in millimetres on the drawn face."""
    for name, side, points, *much in LINES:
        double = min(p[0] for p in points) < 0 or side
        xs = (v[:, 0] * (side or 1),) if double else (v[:, 0], -v[:, 0])
        for x in xs:
            off, at = along(x, v[:, 2], points)
            off = np.where(x < min(p[0] for p in points) - 14, 1e3, off)
            yield name, much, off, at


def aged(v, f, eyes):
    """The face as sixty years have left it. Everything in millimetres; forward is -y."""
    v = v.copy()
    ahead = np.array([0.0, -1.0, 0.0])
    x, y, z = v.T
    ax, s = np.abs(x), np.where(x > 0, 1.0, -1.0)
    face = smooth(75, 45, y)                                      # not the back of the head
    # ---- the bones: a heavy brow, wide cheekbones, a long square jaw
    move = np.zeros_like(v)
    move += ahead * (4.2 * np.exp(-((z - 15) / 8) ** 2 - ((ax - 26) / 20) ** 2) + 2.2 * np.exp(-((z - 13) / 8) ** 2 - (ax / 12) ** 2))[:, None] * face[:, None]
    bone = np.exp(-((ax - 53) / 13) ** 2 - ((z + 24) / 9) ** 2) * face
    move += (np.stack([s * .8, -np.ones_like(x) * .7, .1 * np.ones_like(x)], 1)) * (4.6 * bone)[:, None]
    hollow = np.exp(-((ax - 52) / 13) ** 2 - ((z + 58) / 15) ** 2) * face
    move += (np.stack([-s * .85, np.ones_like(x) * .75, 0 * x], 1)) * (6.0 * hollow)[:, None]
    temple = np.exp(-((ax - 66) / 12) ** 2 - ((z - 24) / 14) ** 2) * face
    move[:, 0] += -s * 3.0 * temple
    jaw = np.exp(-((z + 92) / 14) ** 2) * smooth(30, 52, ax) * smooth(95, 60, y)
    move[:, 0] += s * 4.0 * jaw
    chin = np.exp(-(ax / 20) ** 2 - ((z + 104) / 12) ** 2) * smooth(30, 5, y)
    move += ahead * (5.0 * chin)[:, None]
    move[:, 2] -= 4.5 * smooth(-70, -108, z) * smooth(110, 40, y) * smooth(-150, -115, z)
    # ---- flesh that has gone down: bags, jowls, loose skin under the chin
    bag = np.exp(-((ax - 30) / 12) ** 2 - ((z + 12.5) / 4.2) ** 2) * face
    move += ahead * (2.4 * bag)[:, None]
    jowl = np.exp(-((ax - 43 - 2 * (s < 0)) / 9) ** 2 - ((z + 92) / 11) ** 2) * smooth(70, 30, y)
    move += np.stack([s * .5, -.6 * np.ones_like(x), -.5 * np.ones_like(x)], 1) * (4.0 * jowl)[:, None]
    wattle = np.exp(-(ax / 16) ** 2 - ((z + 128) / 16) ** 2) * smooth(60, 10, y)
    move += ahead * (5.0 * wattle)[:, None]
    cord = np.exp(-((ax - 24 - .22 * (z + 120)) / 5) ** 2) * smooth(-112, -128, z) * smooth(110, 60, y)
    move += np.stack([s * .5, -.8 * np.ones_like(x), 0 * x], 1) * (4.0 * cord)[:, None]
    # ---- the mouth of a man who bites on his teeth: thin lips, drawn in, the left corner lower
    lips = np.exp(-(ax / 30) ** 4 - ((z + 71) / 11) ** 2) * smooth(20, 0, y)
    move[:, 1] += 4.2 * lips
    move[:, 2] += lips * (.35 * (-71 - z)) - 2.0 * np.exp(-((x - 24) / 14) ** 2 - ((z + 72) / 12) ** 2) * face
    # ---- ears grow all one's life
    ear = smooth(72, 80, ax) * smooth(40, 60, y) * smooth(110, 100, y) * smooth(-60, -48, z) * smooth(20, 8, z)
    move[:, 2] += ear * .16 * (z + 18)
    move[:, 0] += s * ear * 3.5
    v = v + move
    # ---- the nose: long, its bridge broken once and healed to the left, broad wings, the tip hangs
    x, y, z = v.T
    nose = smooth(24, 14, np.abs(x)) * smooth(8, 0, z) * smooth(-52, -44, z) * smooth(-8, -16, y)
    ridge = np.exp(-((z + 13) / 7) ** 2) * smooth(16, 5, np.abs(x)) * smooth(-4, -14, y)
    tip = np.exp(-((z + 36) / 9) ** 2) * smooth(26, 10, np.abs(x)) * smooth(-14, -26, y)
    move = np.zeros_like(v)
    move[:, 0] += nose * (4.2 * np.exp(-((z + 14) / 9) ** 2) - 2.2 * np.exp(-((z + 37) / 10) ** 2)) + nose * x * .20 * np.exp(-((z + 36) / 9) ** 2)
    move[:, 1] -= 4.6 * ridge + 3.4 * tip
    move[:, 2] -= 3.8 * tip
    v = v + move
    # ---- heavy lids: the brow's skin hangs over the outer corners, the eyes are narrowed; the right one more
    x, y, z = v.T
    for (ex, ey, ez, r), much, lift in zip(eyes, (.34, .44), (1.2, -.6)):
        near = np.exp(-((x - ex) / 19) ** 2 - ((z - ez) / 9) ** 2) * smooth(16, 4, y - ey)
        up = z > ez
        v[:, 2] = v[:, 2] - near * (z - ez) * np.where(up, much, .16)
        lid = np.exp(-((x - ex * 1.30) / 16) ** 2 - ((z - ez - 9) / 5) ** 2) * smooth(30, 10, y)
        v = v + (np.array([0, -2.6, -3.0]) * lid[:, None])
        v[:, 2] = v[:, 2] + lift * np.exp(-((x - ex) / 22) ** 2 - ((z - 17) / 9) ** 2) * smooth(40, 10, y)
        way = v - (ex, ey, ez)                                    # nothing goes into the eyeball
        far = np.linalg.norm(way, axis=1)
        close = (far < r + .9) & (y < ey + 3) & (far > r - 5)
        v[close] += way[close] / far[close][:, None] * (r + .9 - far[close])[:, None]
    # ---- the folds
    n = clay.normals(clay.Piece(v, f))
    x, y, z = v.T
    warp = 1.2 * np.sin(z * .21 + x * .13) + .7 * np.sin(z * .47 - x * .31 + 1.0)
    out, front = np.zeros(len(v)), smooth(60, 40, y) * smooth(.05, .35, -n[:, 1] + .35 * np.abs(n[:, 0]))
    for name, (deep, wide, full, _ink), off, at in lines(np.column_stack([x + .5 * warp, y, z + .5 * warp])):
        ends = smooth(0, .18, at) * smooth(1.0, .75, at) if name != "fold" else smooth(0, .06, at) * smooth(1.0, .70, at)
        ends = np.where((at <= 0) | (at >= 1), 0, ends)
        out -= deep * ends * np.exp(-np.abs(off / wide) ** 1.6)
        out += full * ends * np.exp(-((off - 2.9 * wide) / (2.4 * wide)) ** 2)
    # ---- skin that is not smooth: small hills, and fine creases across the cheeks and the neck
    from surface import cloud, noise
    out += 1.1 * (cloud(x * .085, y * .085, z * .085, seed=61, octaves=3) - .5) * smooth(80, 40, y)
    out += .55 * (noise(x * .42, y * .42, z * .42, seed=63) - .5) * smooth(80, 40, y)
    out -= 1.3 * np.clip(np.sin((z + 5 * noise(x * .05, y * .05, z * .02, seed=65)) * .35), .55, 1) ** 4 * smooth(-116, -126, z) * smooth(90, 40, y) * .5
    return v + n * (out * front + out * (1 - front) * smooth(-112, -122, z))[:, None]


def wisp(line, thick, seed, strands=5, sides=12):
    """One lock of hair along a line of places (mm), thickest at a third, with the grooves of its strands."""
    row = curve(line, 16)
    t = np.linspace(0, 1, len(row))
    made = _rod(row, np.interp(t, [0, .12, .4, .8, 1], [.55, .9, 1, .62, .10]) * thick, sides, strands, seed)
    return made


def _rod(row, radii, sides, strands, seed):
    import dressed
    made = dressed.rod(row, radii, sides, squash=.62, up=(0.0, -1.0, 0.0))
    many = len(row) * sides
    k = np.repeat(np.arange(len(row)), sides)
    around = np.tile(2 * np.pi * np.arange(sides) / sides, len(row))
    middle = np.repeat(row, sides, 0)
    made.v[:many] = middle + (made.v[:many] - middle) * (1 + .16 * np.cos(strands * around + .2 * k + seed))[:, None]
    return made


def hair(v, f):
    """Moustache, brows, side hair and nape: locks that lie on the face `v` (mm)."""
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromPolygons(v.tolist(), f.tolist())
    rng = np.random.default_rng(7)

    def on_skin(x, z, off, way=(0, 1, 0), start=None):
        spot = start if start is not None else (x, -120, z)
        hit = tree.ray_cast(spot, way)[0]
        return (hit.x - way[0] * off, hit.y - way[1] * off, hit.z - way[2] * off) if hit is not None else None
    made = []

    def lock(points, thick, side_way=None):
        row = [p for p in points if p is not None]
        if len(row) > 2:
            made.append(wisp(row, thick, rng.uniform(0, 6)))
    for s in (1, -1):                                             # the moustache: locks from under the nose out and down over the corners of the mouth
        for k in range(13):
            u = k / 12
            x0, z0 = 1.0 + 15 * u, -53 - 3.5 * u + rng.uniform(-1, 1)
            x1, z1 = 7 + 36 * u ** .85, -80 - 17 * u + rng.uniform(-3, 3) - (3 if s < 0 else 0) * u
            if k < 3:
                x1, z1 = 3 + 5 * k, -78 + rng.uniform(-2, 2)
            line = [on_skin(s * (x0 + (x1 - x0) * t ** .8), z0 + (z1 - z0) * t ** 1.25, 2.6 + 3.6 * np.sin(np.pi * min(1, t * 1.05 + .08)) * (1 - .4 * u)) for t in np.linspace(0, 1, 7)]
            lock(line, 4.4 - 1.0 * u)
        for k in range(30):                                       # the brow: bushy, longest outside, hanging over the lid
            u = min(1.0, max(0.0, k / 29 + rng.uniform(-.03, .03)))
            x0 = 9 + 37 * u
            z0 = 12.0 + 5.5 * np.sin(np.pi * min(1, u * 1.15)) - 3.5 * u ** 2 + (1.8 if s > 0 else -.6) + rng.uniform(-2.4, 2.4)
            line = [on_skin(s * (x0 + (6 + 5 * u) * t), z0 + (6.0 - 11.0 * u) * t + rng.uniform(-.3, .3), .5 + (2.2 + rng.uniform(0, 1.2)) * np.sin(np.pi * (t * .7 + .1))) for t in np.linspace(0, 1, 5)]
            lock(line, 1.5 - .3 * u)
    return made


def side_hair(v, f):
    """Cropped gray hair before and behind the ears and down to the nape, combed downward: as a relief. Returns the skin, and how much of each corner is hair."""
    from surface import cloud, noise
    x, y, z = v.T
    ax = np.abs(x)
    ear = smooth(70, 76, ax) * smooth(46, 56, y) * smooth(112, 104, y) * smooth(18, 10, z)
    ragged = 5 * (noise(y * .3, x * .3, z * .05, seed=71) - .5)
    burn = smooth(38, 42, y + ragged) * smooth(64, 58, y) * smooth(56, 62, ax) * smooth(-40, -34, z + 2 * ragged)
    back = smooth(88, 96, y + .5 * z + ragged) * smooth(-58, -46, z + 2 * ragged)
    over = smooth(44, 50, y) * smooth(6, 12, z)
    much = np.max([burn, back, over], 0) * (1 - ear)
    turn = np.degrees(np.arctan2(x, y - 75))
    comb = noise(turn * .34, z * .035, y * .01, seed=72) * .6 + noise(turn * .95, z * .07, y * .01, seed=73) * .4
    clump = cloud(x * .06, y * .06, z * .05, seed=74, octaves=2)
    n = clay.normals(clay.Piece(v, f))
    return v + n * (much * (1.0 + 4.0 * comb + 3.0 * (clump - .3)))[:, None], much


def head(person):
    """_head(), kept in work/bases/fallen/ as long as this script and the body are the same: it takes two minutes."""
    import hashlib
    told = hashlib.md5(pathlib.Path(__file__).read_bytes() + np.round(person.v, 5).tobytes()).hexdigest()[:12]
    kept = clay.BASES / "fallen" / ("ally_head_%s.npz" % told)
    if not kept.exists():
        made = _head(person)
        kept.parent.mkdir(parents=True, exist_ok=True)
        np.savez(kept, v=made.v, f=made.f, w=made.w, hair=made.hair, middle=made.middle)
        return made
    got = np.load(kept)
    made = clay.Piece(got["v"], got["f"], "dead_skin")
    made.w, made.hair, made.middle = got["w"], got["hair"], got["middle"]
    return made


def _head(person, low=1.500, step=.0011):
    """The whole head on the body as it stands in the base, closed, with the body's own weights. .hair: 1 on hair."""
    import dressed
    v, f, eyes = real()
    v = aged(v, f, eyes)
    locks = hair(v, f)
    middle = (person.joint["l-eye"] + person.joint["r-eye"]) / 2 + (0, -.004, 0)
    place = lambda q: np.asarray(q) * SIZE / 1000 + middle
    v, own = side_hair(v, f)
    kept = v[:, 2] * SIZE / 1000 + middle[2] > low
    furry = place(v[own > .5])
    q = f[kept[f].all(1)]
    skin = dressed.sheet(v, q.tolist(), np.zeros((len(v), 1)))
    skin = dressed.biggest(skin)
    body = person.piece("body")
    pieces = []
    for one in (dressed.close(skin), *[clay.egg(e[:3], (e[3],) * 3, "dead_skin") for e in eyes], *locks):
        one.v = place(one.v)
        pieces.append(one)
    for one in pieces:
        one.w = np.zeros((len(one.v), len(dressed.OWNER)))
    made = dressed.solid(*pieces, step=step, soft=.0006, kind="dead_skin")
    dressed.inherit(made, body, near=4)
    made.w[made.v[:, 2] > middle[2] - .115 * SIZE] = np.eye(len(dressed.OWNER))[list(dressed.OWNER).index("head")]
    from mathutils.kdtree import KDTree
    spots = np.concatenate([p.v for p in pieces[3:]] + [furry])
    tree = KDTree(len(spots))
    for i, p in enumerate(spots):
        tree.insert(p, i)
    tree.balance()
    made.hair = np.array([float(smooth(.0022, .0010, tree.find(p)[2])) for p in made.v])
    made.middle = middle
    return made


if __name__ == "__main__":
    import time
    import dressed
    import kit
    began = time.time()
    import ally_c
    p = dressed.Person(ally_c.SHAPE, ally_c.TALL)
    h = head(p)
    print("face: %d corners, %.0f s" % (len(h.v), time.time() - began))
    at = h.middle
    low, high = at[2] - .17, at[2] + .13
    h.v = h.v - (0, at[1] + .06, 0)
    m = h.middle[2]
    clay.look([h], kit.WORK / "ally" / "face.jpg", tall=1000, wide=800, high=high, low=low, sides=("front", ((.28, -.52, m + .02), (0, 0, m - .03)), ((-.40, -.40, m), (0, 0, m - .03)), "right"))
