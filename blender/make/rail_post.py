"""rail_post_a and rail_post_b: the posts that carry the rail rope, one just inside each end of a section on both sides. Two real round poles of a real pier, whole,
from their foot to their top: "Modular Wooden Pier" by Rico Cilliers (Poly Haven, CC0, https://polyhaven.com/a/modular_wooden_pier), at four tenths of their size.

    uv run --no-project --with numpy --with pillow python <folder>/make/boards.py get                  the photographs, once; it calls wood() of this script too
    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/rail_post.py -- rail_post_a rail_post_b

What it does in the game: it holds the rope at hip height, hooks and climbing bodies hang on it, and when the rope is gone it still has to say "a rope was here".
How it is held: below the deck its inner half sits in the outer face of the side beam, an iron bolt goes through both and is drawn up over a plate.

How it holds the rope: the rope lies in a saddle it has worn itself, deepest where it bends down over the two edges.
  a, the straight one: behind the rope half of the pole goes on up as a wall toward the abyss, and an iron strap, nailed on toward the deck, goes over the rope into
     that wall. Without a rope it stands there as an empty eye. Below the saddle five turns of cord bind the pole, or it would split down from the saddle.
  b, the crooked one: the half toward the abyss leans in as an ear, so that a pull from outside presses the rope into the wood; a peg across keeps it down. Round
     its neck a clove hitch (Ashley 1178) of older line is left over, its ends cut: there somebody made something fast once.

What old mooring posts and rail posts have: wood polished pale where hands hold it and dark with grease where the rope lies; the rope's own lay printed into the
saddle; bands that ropes have worn round it lower down; long cracks from drying; a wet, dark foot; rust that runs down from the iron.

Local axes: -x looks at the deck, +x at the abyss, z 0 is 0.55 m above the deck. Both work turned half round as well.
"""
import math
import pathlib
import random
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import boards
import numpy as np

FOOT, DECK, TOP = -0.93, -0.55, 0.55
ROPE, THICK = 0.45, 0.040        # the rope's middle, and half its thickness
BOLT, PEG = -0.688, -0.838       # the bolt through post and beam, and a wooden peg below it
SIZE, DENSE = 2048, 1250         # texels to a side, to a metre
WOOD = "#5f554a"                 # its mean, near wood_beam's
PATCH = (0.36, 0.18)             # metres: the piece of the picture that the saddle shows
LETTERS = {  # pole of the pier, where round it its photograph is cut open (degrees), how thick, which end is up, turned by, how much of its own bow stays; cracks: (angle in degrees, from, to, how wide); bands worn by ropes: (z, angle, how far round, how deep)
    "a": {"pole": (boards.S1, 50), "open": 312.0, "thick": 0.0935, "over": False, "turn": 40.0, "bow": 0.35, "lean": 0.0045, "more": 0.110, "up": 0.018, "cracks": [(196, -0.46, 0.33, 0.0085), (52, -0.80, 0.10, 0.0060), (128, -0.10, 0.36, 0.0045), (262, -0.88, -0.30, 0.0055)],
          "knots": [(-0.335, 205, 0.017, "pine", False), (0.02, 118, 0.013, "bud", True), (-0.62, 20, 0.015, "ringed", False)], "bands": [(0.095, 90, 75, 0.0035), (0.135, 80, 60, 0.0028)]},
    "b": {"pole": (boards.S1, 53), "open": 345.0, "thick": 0.0955, "over": True, "turn": 210.0, "bow": 0.80, "lean": 0.0030, "more": 0.070, "up": 0.0, "cracks": [(160, -0.24, 0.37, 0.0080), (300, -0.65, 0.14, 0.0060), (215, -0.85, -0.30, 0.0060), (80, 0.02, 0.33, 0.0045)],
          "knots": [(-0.16, 188, 0.016, "ringed", True), (-0.47, 140, 0.013, "pine", False), (0.12, 330, 0.014, "twin", False)], "bands": [(-0.02, 270, 80, 0.0036)]},
}


# ------------------------------------------------------------------------------------------------ the poles, as numbers
def grain(letter):
    """How the grain winds round the pole: x is the height, y the way round, 0 opposite to the line where the photograph is cut open."""
    about = LETTERS[letter]
    round_ = math.pi * about["thick"]
    knots = [(z, ((a - about["open"]) % 360.0 - 180.0) / 360.0 * round_, r) for z, a, r, *_which in about["knots"]]
    return boards.Grain(ord(letter) + 5, 2 * max(-FOOT, TOP) + 0.1, round_, knots, ((0.034, 0.62), (0.014, 0.40), (0.006, 0.30)))


def combed(piece, letter):
    """Moves the UVs of a drawn pole so that the photograph and the ink lines swing round it as its grain does."""
    runs, sides = grain(letter), np.flatnonzero(np.abs(piece.normals[:, :, 2]).max(1) < 0.6)
    uv, spots = piece.uv[sides], piece.spots[piece.corners[sides]]
    across = 0 if np.ptp(uv[..., 1]) > np.ptp(uv[..., 0]) else 1
    t = uv[..., across]
    low, size = t.min(), np.ptp(t)
    half = (t - low) / size - 0.5                                 # -0.5 and 0.5 are the two sides of the cut
    turned = (np.degrees(np.arctan2(spots[..., 1], spots[..., 0])) - LETTERS[letter]["open"]) % 360.0 - 180.0
    way = 1.0 if (half * turned * (np.abs(half) < 0.4)).sum() > 0 else -1.0
    piece.uv[sides, :, across] = low + size * (0.5 + way * runs.to(spots[..., 2], way * half * runs.wide) / runs.wide)
    return piece


def plan():
    """{letter: Piece}, the saddle's patches and the sheet: everything that plain Python and Blender must agree on."""
    sheet = boards.Sheet("bridge_post", SIZE, DENSE, "poles")
    made, patches = {}, {}
    for letter, about in LETTERS.items():
        piece = boards.pieces()[about["pole"]].copy().middle()
        piece.bend(boards.straight(piece, 2, about["bow"])).middle()
        if about["over"]:
            piece.turn(np.diag([1.0, -1.0, -1.0]))
        a = math.radians(about["turn"])
        piece.turn(np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.0]]))
        size = piece.size()
        much = about["thick"] / max(size[:2])
        tall = (TOP - FOOT + about["more"]) / size[2]
        lean = about["lean"]
        piece.bend(lambda p: p * np.array([much, much, tall])).middle()
        piece.bend(lambda p: np.stack([p[:, 0] + lean * (1.0 + p[:, 2] / 0.74) / 2, p[:, 1], p[:, 2] + (TOP + FOOT) / 2 + about["up"]], 1))
        zoom = DENSE / (8192 / 5.2277 / much)
        for faces in boards.charts(piece):
            way = boards.looks(piece, faces)
            if abs(way[2]) > 0.8:
                sheet.lay(piece, faces, zoom, (letter, "top" if way[2] > 0 else "foot"))
                continue
            spots, uv = piece.spots[piece.corners[faces]], piece.uv[faces]             # its bark side: what lies across the picture is the way round
            across = 0 if np.ptp(uv[..., 1]) > np.ptp(uv[..., 0]) else 1
            t = uv[..., across]
            turn = np.arctan2(spots[..., 1] - spots[..., 1].mean(), spots[..., 0] - spots[..., 0].mean())
            best = max(((abs(np.exp(1j * (turn - s * math.tau * t / np.ptp(t))).mean()), s) for s in (1, -1)))[1]
            run = best * math.tau * t / np.ptp(t)
            run = run + np.angle(np.exp(1j * (turn - run)).mean())
            sheet.lay(piece, faces, zoom, (letter, "side"), np.stack([run, np.zeros_like(run), spots[..., 2]], -1))
            low, high = uv.reshape(-1, 2).min(0), uv.reshape(-1, 2).max(0)
        wide = np.array(PATCH) * DENSE / zoom / 8192
        corner = (low + high) / 2 - wide / 2
        flat = np.array([[0, 0], [1, 0], [1, 1], [0, 1]], dtype=float)
        flat_piece = boards.Piece(np.c_[flat * PATCH, np.zeros(4)], np.array([[0, 1, 2], [0, 2, 3]]), np.tile([0.0, 0.0, 1.0], (2, 3, 1)), (corner + flat * wide)[np.array([[0, 1, 2], [0, 2, 3]])], np.array(["poles"] * 2))
        sheet.lay(flat_piece, np.arange(2), zoom, (letter, "saddle"))
        made[letter], patches[letter] = piece, flat_piece
    return made, patches, sheet.settle()


# ------------------------------------------------------------------------------------------------ its photographs
def brush(part):
    """One part of the pier's photographs in our colours, with what the rope, hands, water and iron did to it."""
    from surface import linear
    letter, side = part.tag
    about, seed, noise = LETTERS[letter], ord(letter), boards.noise
    light, there = part.light, part.there
    wanted = np.float32([linear(np.float32(int(WOOD[k:k + 2], 16) / 255.0)) for k in (1, 3, 5)])
    bright = np.maximum(light.mean(-1), 1e-4)
    dull, way = part.arm.copy(), part.normal
    hue = light / bright[..., None]
    hue = np.clip(hue / np.median(hue[there > 0], 0), [0.95, 0.95, 0.84], [1.10, 1.04, 1.03])
    if side in ("top", "foot"):
        x, y = part.x, part.y
        r = np.hypot(x, y)
        tone = bright / bright[there > 0].mean() * (0.62 + 6.0 * np.clip(r, 0, 0.05)) * (0.80 + 0.30 * np.cos(math.tau * r / 0.0045 + 2.0 * noise(x * 40, y * 40, seed)))
        a = np.arctan2(y, x)
        for turn, wide in ((0.4, 0.09), (2.2, 0.07), (-1.7, 0.08)):
            off = np.abs((a - turn + math.pi) % math.tau - math.pi)
            tone = tone * (1.0 - 0.85 * np.clip(1.3 - off / (wide * np.clip(1.0 - r / 0.045, 0, 1) + 1e-4), 0, 1))
        return np.clip(wanted * (0.75 if side == "foot" else 1.0) * tone[..., None], 0, 0.8), way, dull
    if side == "saddle":                                          # end grain, greasy and smooth, with the rope's lay in it
        s, y = part.x, part.y - PATCH[1] / 2
        tone = 0.80 + 0.45 * (noise(s * 60, y * 420, seed) - 0.5) + 0.25 * (noise(s * 300, y * 40, seed + 1) - 0.5)
        lies = np.exp(-(y / 0.055) ** 4)
        print_ = np.cos(math.tau * (y / 0.100 + s / 0.084))
        tone = tone * (1.0 - 0.34 * lies) * (1.0 + 0.16 * print_)
        dull[..., 1] = 0.85 - 0.33 * lies
        return np.clip(wanted * np.float32([1.0, 0.94, 0.82]) * tone[..., None], 0, 0.8), boards.carved(np.float32([0.5, 0.5, 1.0]) + 0 * way, 0.0011 * print_ + 0.0006 * noise(s * 60, y * 420, seed), part.dense), dull
    a, z, runs = part.x, part.z, grain(letter)                    # round it (radians, 0 looks at the abyss, 180 degrees at the deck), and up
    seen = a[there > 0]
    middle, thick = (seen.min() + seen.max()) / 2, about["thick"] / 2
    flat_y = (a - middle) * thick
    y = runs.back(z, flat_y)                                      # the sheet lies combed; this is how far round it comes to lie
    a = middle + y / thick
    run = np.sign(a[0, -1] - a[0, 0]), np.sign(z[-1, 0] - z[0, 0])
    tone, way = boards.calm(bright, there, part.zoom * 1.2, way)
    for (z0, y0, radius), (_z, _a, _r, name, turned_) in zip(runs.knots, about["knots"]):      # where a branch was
        got, along, across_, show = boards.knot(name, z - z0, y - y0, radius, turned_)
        near = (show > 0.01) & (show < 0.5)
        if near.sum() < 50:                                       # it lies on another piece of the photograph
            continue
        beside = np.median(tone[near])
        tone = tone * (1 - show) + show * beside * np.clip(got, 0.03, 1.5) ** 1.2
        bent = np.stack([-across_ * run[0], -along * run[1], np.ones_like(along)], -1)
        way = way * (1 - show[..., None]) + (bent / np.linalg.norm(bent, axis=-1, keepdims=True) * 0.5 + 0.5) * show[..., None]
    tone = np.where(tone > 1.0, 1.0 + 0.7 * (1.0 - np.exp(-(tone - 1.0) * 1.3)), tone)
    turned = lambda degrees: np.abs((a - math.radians(degrees) + math.pi) % math.tau - math.pi)
    high = 0.0026 * np.clip(boards.soft(tone - boards.soft(tone, max(2, int(0.012 * part.dense))), 2), -0.35, 0.25)      # what is dark lies deep
    held = np.exp(-((z - 0.16) / 0.20) ** 2) * np.exp(-(turned(180) / 1.35) ** 4) * (0.7 + 0.6 * noise(a * 2, z * 9, seed))      # hands
    tone = tone * (1.0 + 0.22 * held)
    dull[..., 1] = dull[..., 1] * (1.0 - 0.22 * held)
    tone = tone * (1.0 - 0.36 * np.exp(-((z - ROPE + 0.005) / 0.055) ** 2) * (0.7 + 0.6 * noise(a * 3, z * 20, seed + 1)))      # grease where the rope lies
    for z0, at, wide, deep in about["bands"]:                      # a band that another rope has worn
        far = np.clip(1.0 - (np.degrees(turned(at)) / wide) ** 4, 0, 1)
        shape_ = np.exp(-(np.abs(z - z0 - 0.004 * np.sin(a * 2)) / 0.011) ** 3) * far
        high -= deep * shape_
        tone = tone * (1.0 - 0.30 * shape_) * (1.0 + 0.30 * np.exp(-((np.abs(z - z0) - 0.015) / 0.0035) ** 2) * far)
        dull[..., 1] = dull[..., 1] * (1.0 - 0.3 * shape_)
    for at, low, top, wide in about["cracks"]:                     # drying
        share = np.clip((z - low) / (top - low), 0, 1)
        half = wide / 2 * np.sqrt(np.clip(4 * share * (1 - share), 0, 1)) * (0.6 + 0.8 * noise(z * 22, z * 0, seed + 3))
        half = half * np.clip(np.abs(noise(z * 9.0, z * 0, seed + 8) - 0.47) * 14.0, 0.10, 1.0)      # nearly shut here and there
        wander = 0.55 * (noise(z * 5.5, z * 0, seed + 4) - 0.5) + 0.12 * (noise(z * 27, z * 0, seed + 5) - 0.5)
        off = ((a - math.radians(at) - wander - 0.25 * (z - low) + math.pi) % math.tau - math.pi) * about["thick"] / 2
        gap = np.clip((half - np.abs(off)) / 0.0010 + 0.5, 0, 1) * (half > 0.0003)
        high -= 0.010 * gap
        tone = tone * (1.0 - 0.94 * gap) * (1.0 + 0.25 * np.exp(-((off - half - 0.002) / 0.002) ** 2) * (half > 0.0005)) * (1.0 - 0.30 * np.exp(-(off / (0.007 + half)) ** 2) * (half > 0.0005))
    damp = np.clip((DECK + 0.07 - z + 0.05 * (noise(a * 2.5, z * 0, seed + 6) - 0.5)) / 0.10, 0, 1)
    tone = tone * (1.0 - 0.24 * damp)
    for side_ in (0, 180):                                        # rust from the bolts
        run = np.exp(-(turned(side_) * about["thick"] / 2 / 0.014) ** 2) * np.clip((BOLT + 0.015 - z) / 0.02, 0, 1) * np.exp(-np.maximum(BOLT - z, 0) / 0.07)
        tone = tone * (1.0 - 0.45 * run)
    colour = wanted * (0.45 + 0.55 * hue) * tone[..., None]
    dull[..., 2] = 0.0
    return np.clip(colour, 0.0, 0.8), boards.carved(way, high, part.dense), dull


def wood():
    """work/bases/bridge_post/. Plain Python; boards.py get calls it."""
    _made, _patches, sheet = plan()
    sheet.paint(brush)


# ------------------------------------------------------------------------------------------------ the models
def trough(stations, patch, metres):
    """What the rope has worn out of the head, as a solid to cut with: sections (x, z) at places along y; its UVs lie in the saddle's patch."""
    import bmesh
    made = bmesh.new()
    layer = made.loops.layers.uv.new("UVMap")
    made.loops.layers.float_vector.new("keep")                    # empty: shaded as its creases say
    (u0, v0), (u1, v1) = patch.uv[0][0] * metres, patch.uv[0][2] * metres
    rings, runs = [], []
    for y, line in stations:
        rings.append([made.verts.new((x, y, z)) for x, z in line])
        far = [0.0]
        for p, q in zip(line, line[1:] + line[:1]):
            far.append(far[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
        runs.append(far)
    uv = lambda n, i: (u0 + (u1 - u0) * min(runs[n][i] / PATCH[0], 1.0), v0 + (v1 - v0) * (stations[n][0] + PATCH[1] / 2) / PATCH[1])
    count = len(rings[0])
    for n in range(len(rings) - 1):
        for i in range(count):
            j = (i + 1) % count
            face = made.faces.new((rings[n][i], rings[n][j], rings[n + 1][j], rings[n + 1][i]))
            for loop, at in zip(face.loops, (uv(n, i), uv(n, i + 1), uv(n + 1, i + 1), uv(n + 1, i))):
                loop[layer].uv = at
    for ring in (rings[0], rings[-1]):
        for loop in made.faces.new(ring).loops:
            loop[layer].uv = (u0, v0)
    bmesh.ops.triangulate(made, faces=made.faces)
    bmesh.ops.recalc_face_normals(made, faces=made.faces)
    return made


def rail_post(name):
    import base
    import bpy
    import kit
    import shape
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from rail_rope import ROUND, hemp, strand, whipping
    letter = name[-1]
    about = LETTERS[letter]
    chance = random.Random(letter)
    collection = kit.start(name, reference=False)
    made, patches, sheet = plan()
    piece = boards.loft(made[letter], [FOOT, -.72, -.49, -.26, -.03, .18, .345, .580 if letter == "a" else TOP], 12)
    piece = combed(piece, letter)
    post = boards.dressed(collection, "post", piece, [(sheet, np.arange(len(piece.corners)), "")])
    tree = BVHTree.FromObject(post, bpy.context.evaluated_depsgraph_get())

    def surface(z, a):
        """How far the pole's side lies from its middle at this height and angle: (its middle there, the distance)."""
        way = Vector((math.cos(a), math.sin(a), 0.0))
        middle = Vector((0.0, 0.0, z))
        hit = tree.ray_cast(middle + way * 0.2, -way)
        return middle, (hit[0] - middle).length if hit[0] else 0.045

    def cut(solid, what):
        mesh = bpy.data.meshes.new(what)
        solid.to_mesh(mesh)
        solid.free()
        mesh.materials.append(post.data.materials[0])
        tool = bpy.data.objects.new(what, mesh)
        collection.objects.link(tool)
        kit.cut(post, tool)

    low, sunk = ROPE - THICK, .007                                 # the rope lies a little sunk in on the crown; from there the wood falls away to both edges
    if letter == "a":                                             # a cradle: the lip toward the deck worn low, a wall behind the rope
        def line(drop, wide):
            return [(-.08, .440 - drop * .7), (-.052, .435 - drop * .7), (-.037, .429 - drop * .7), (-.020 - wide, low - drop), (.018 + wide, low - drop), (.030 + wide, .433 - drop * .5), (.034 + wide, .472), (.038, .60), (-.08, .60)]
        cut(trough([(-.075, line(.040, .003)), (-.013, line(-sunk, 0)), (.015, line(-sunk, 0)), (.075, line(.036, .002))], patches[letter], sheet.metres), "saddle")
    else:                                                         # a notch open to the deck; the ear leans in over the rope
        def line(drop, back):
            return [(-.08, .447 - drop * .6), (-.047, .443 - drop * .6), (-.035, .437 - drop * .6), (-.019, low - drop), (.017, low - drop + .002), (.027 + back, .437 - drop * .3), (.026 + back, .478), (.006, .565), (-.08, .565)]
        cut(trough([(-.075, line(.040, .005)), (-.011, line(-sunk, 0)), (.017, line(-sunk, 0)), (.075, line(.034, .005))], patches[letter], sheet.metres), "notch")
    if letter == "a":                                             # the wall's end was sawn off aslant: it sheds the rain
        boards.cut(post, (.046, 0, .546), (.50, .16, 1))
    keep = post.data.attributes["keep"].data                      # what the rope has worn has hard edges
    for face in post.data.polygons:
        for loop in face.loop_indices:
            if keep[loop].vector.length < 0.5:
                keep[loop].vector = face.normal
    parts = [post]

    side = lambda z, a, off=0.0: (lambda m, r: m + Vector((math.cos(a), math.sin(a), 0)) * (r + off))(*surface(z, a))
    # the bolt through post and beam: its plate toward the abyss, its bare end in the beam (or the other way round, when the post is turned)
    meets = boards.skin(post)
    parts.append(boards.drive(boards.bolt(collection, "bolt", 5, 0.030, 0.042, 30), meets, (0.3, 0, BOLT), (-1, 0, 0), 8.0, 0.0005))
    parts.append(boards.drive(boards.nail(collection, "bolt's end", 9, 0.026, 16), meets, (-0.3, 0, BOLT), (1, 0, 0), 20.0, 0.0010))
    if letter == "a":                                             # over the rope: a strap, bent round it
        foot, foot2 = side(.362, math.pi), side(.405, math.pi)
        arch = [(.0530 * math.cos(math.radians(w)), ROPE + .0530 * math.sin(math.radians(w))) for w in (192, 160, 128, 96, 66, 44)]
        back = [(.0450, .4790)]
        path, rings = [Vector((x, 0.0, z)) for x, z in [(foot.x + .0010, .362), (foot2.x + .0002, .405)] + arch + back], []
        for n, place in enumerate(path):
            way = (path[min(n + 1, len(path) - 1)] - path[max(n - 1, 0)]).normalized()
            out = Vector((-way.z, 0.0, way.x))
            y = .003 * (2.0 * n / (len(path) - 1) - 1.0)
            rings.append([place + Vector((0.0, y + s * .0125, 0.0)) + out * (h * .0040) for s, h in ((-1, 0), (-1, 1), (1, 1), (1, 0))])
        parts.append(boards.iron(collection, shape.solid(rings), "strap", 3))
        parts.append(boards.place(boards.nail(collection, "nail", 4, 0.017, 16), Vector((foot.x - .0040, 0.0, .376)), (0, -90, 0)))
        inner = 0.045
        around = lambda t, r, a: side(t, a, r - inner)
        parts.append(hemp(collection, whipping(around, inner, .305, 5, .0125, chance, sides=8, thick=.0100, most=.0545, slant=.0040, row="line"), "cord"))
        kit.crisp(parts[-1], 60.0)
    else:                                                         # across, from the deck's side into the ear, a little downhill toward the deck; and an old clove hitch
        rings = []
        for x, y, z, r in ((.0555, .009, .5150, .0125), (-.034, .006, .5080, .0160), (-.0540, .005, .5065, .0140)):
            rings.append([Vector((x, y + math.cos(math.tau * k / 6 + 1.05) * r * w, z + math.sin(math.tau * k / 6 + 1.05) * r * w)) for k, w in enumerate((1.0, .92, 1.05, .97, 1.03, .94))])
        parts.append(_wooden(collection, shape.solid(rings), "peg", patches[letter], sheet, post))
        one, two, line = .205, .226, []
        at = lambda a, z, off, size=1.0: line.append((side(z, a, off), Vector((math.cos(a), math.sin(a), 0.0)), size))
        front = math.radians(205.0)
        at(front - .30, one - .085, .0040, .8), at(front - .22, one - .040, .0050), at(front - .02, one - .008, .0060)
        for k in range(7):
            at(front + .45 + k * (math.tau - .95) / 6, one, .0035)
        at(front + math.tau - .16, one + .006, .0085), at(front + math.tau + .10, (one + two) / 2 + .001, .0125), at(front + math.tau + .38, two - .004, .0085)
        for k in range(7):
            at(front + math.tau + .75 + k * (math.tau - 1.25) / 6, two, .0035)
        at(front + 2 * math.tau - .16, two + .008, .0030), at(front + 2 * math.tau + .14, two + .012, .0050), at(front + 2 * math.tau + .30, two - .020, .0110), at(front + 2 * math.tau + .36, two - .062, .0065, .75)
        parts.append(hemp(collection, strand(line, .0082, .0074, ((-0.9, -0.55), (-0.5, 0.75), (0.5, 0.75), (0.9, -0.55)), row="line"), "clove hitch"))
        kit.crisp(parts[-1], 60.0)
    for item in parts:                                            # what has no shading of its own keeps its creases
        if "keep" not in item.data.attributes:
            normals = [tuple(c.vector) for c in item.data.corner_normals]
            item.data.attributes.new("keep", "FLOAT_VECTOR", "CORNER").data.foreach_set("vector", [v for n in normals for v in n])
    print("rail_post: triangles", ", ".join("%s %d" % (i.name.split(".")[0], sum(len(p.vertices) - 2 for p in i.data.polygons)) for i in parts))
    whole = kit.join(parts, name)
    base.settle(whole)
    return kit.finish(name) if "--quick" not in sys.argv else kit.export(name) and kit.check(name)


def _wooden(collection, made, name, patch, sheet, post):
    """A small thing cut out of the same wood: its UVs lie in the saddle's patch."""
    import bmesh
    bmesh.ops.triangulate(made, faces=made.faces)
    bmesh.ops.recalc_face_normals(made, faces=made.faces)
    layer = made.loops.layers.uv.get("UVMap") or made.loops.layers.uv.new("UVMap")
    corner = patch.uv[0][0] * sheet.metres
    for face in made.faces:
        for loop, uv in zip(face.loops, boards.onto(np.array([[l.vert.co for l in face.loops]], dtype=float))[0]):
            loop[layer].uv = (corner[0] + (uv[0] * 0.8 + 0.10) % 0.30, corner[1] + 0.02 + (uv[1] % 0.10))
    item = boards._solid(collection, made, name, "pole", 1.0)
    item.data.materials[0] = post.data.materials[0]
    return item


if __name__ == "__main__" and sys.argv[1:] == ["wood"]:
    wood()
elif __name__ == "__main__" and "--" in sys.argv:
    good = [rail_post(word) for word in sys.argv[sys.argv.index("--") + 1:] if word.startswith("rail_post")]
    sys.exit(0 if all(good) else 1)
