"""plank: the boards of the deck. Every letter is another real board of a real pier: "Modular Wooden Pier" by Rico Cilliers (Poly Haven, CC0,
https://polyhaven.com/a/modular_wooden_pier), about twice as large as it was there, with its own outline, bow, cracks and grain. The knots in them are photographed
ones too: weathered barn boards by Rob Tuytel (Poly Haven, CC0, https://polyhaven.com/a/brown_planks_09 and https://polyhaven.com/a/planks_brown_10).

    python3 <folder>/tools/base.py get modular_wooden_pier:2k
    uv run --no-project --with numpy --with pillow python <folder>/make/boards.py get                 the photographs, once; it calls wood() of this script too
    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/plank.py -- plank_a plank_b plank_c

What old decks have, and a clean slab has not:
    the grain swings, crowds and parts round the knots; never does it run along a ruler. The ink lines follow it, because the UVs do (boards.Grain).
    the ends were never sawn square, and split first: open splits run in along the grain, and here and there the strip between two of them has broken off, often the
    one that had lost its nail. Long cracks go on where a split ends.
    knots stand a little proud: they are harder than the wood that was trodden away round them.
    the middle is trodden hollow and pale, while the ends keep their dirt; long edges are chipped, and rubbed round where people walk.
    two spikes at each end over the beam, beaten in deeper than the wood; round each a black streak along the grain, where the iron has stained it.

The rules of the bridge: 5.0 x 0.5 x 0.08 m and nothing outside of that (or a slot is no clean black line); long sides dark, or the far deck is one gray sheet.
Letters d, e and f are the second boards of a, b and c. The painter cannot give a photograph another grain ("plank_a:2" of tools/dress.py gives the same picture
again), so another plank has to be another board: twenty sides of real boards lie in the pier's photographs, LETTERS uses six of them.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import boards
import numpy as np

LONG, WIDE, THICK = 5.0, 0.5, 0.08
# board: which one of the pier; half: turned half round; pale: how bright; nails, gone: x, y (the beam's middle is at x 2.375), gone: only its hole is left
# knots: x, y, radius, which photograph (boards.KNOTS), turned half round
# splits: open cracks from an end inwards: end (-1, 1), across the board (as the grain counts it), how long, how wide at the end
# broken: strips that are gone: end, from, to (as the grain counts it), how far back
# checks: closed cracks, painted: x from, to, across the board (as the grain counts it), half as wide
# chips: along a long edge: x of the middle, side, half as long, how deep
LETTERS = {
    "a": {"board": 1, "half": False, "pale": 1.05, "nails": [(-2.385, 0.142), (-2.352, -0.151), (2.355, 0.112), (2.394, -0.139)], "gone": [],
          "knots": [(-1.42, 0.085, 0.030, "cracked", False), (0.52, -0.095, 0.027, "black", False), (1.62, 0.045, 0.020, "tight", True)],
          "splits": [(-1, 0.030, 0.52, 0.013), (-1, -0.205, 0.26, 0.008), (1, 0.080, 0.33, 0.008)], "broken": [(1, 0.172, 0.260, 0.17)],
          "checks": [(0.95, 2.30, -0.070, 0.0034), (-1.05, 0.40, 0.150, 0.0024), (-2.0, -0.9, -0.110, 0.0020)],
          "chips": [(-0.75, 1, 0.24, 0.017), (1.20, -1, 0.16, 0.015), (-1.75, -1, 0.10, 0.011)]},
    "b": {"board": 4, "half": False, "pale": 0.92, "nails": [(-2.350, -0.128), (2.371, 0.149), (2.346, -0.155)], "gone": [],
          "knots": [(-0.62, -0.090, 0.036, "eye", False), (1.05, 0.110, 0.026, "slanted", False), (-1.62, 0.120, 0.020, "bud", False)],
          "splits": [(1, 0.020, 0.66, 0.015), (1, -0.085, 0.24, 0.007), (-1, -0.060, 0.30, 0.008)], "broken": [(-1, 0.085, 0.260, 0.24)],
          "checks": [(-2.26, -0.95, 0.045, 0.0036), (0.10, 1.75, 0.012, 0.0026), (-0.2, 0.7, -0.17, 0.0020)],
          "chips": [(0.35, 1, 0.30, 0.018), (1.72, -1, 0.13, 0.014), (-1.20, -1, 0.20, 0.012)]},
    "c": {"board": 8, "half": False, "pale": 1.03, "nails": [(-2.361, 0.137), (-2.352, -0.128), (2.383, 0.152)], "gone": [],
          "knots": [(-1.02, -0.050, 0.028, "pine", False), (0.34, 0.118, 0.024, "small", False), (1.40, -0.105, 0.032, "soft", False)],
          "splits": [(-1, -0.020, 0.40, 0.011), (-1, 0.068, 0.19, 0.006), (1, 0.040, 0.58, 0.013), (1, -0.090, 0.42, 0.006)], "broken": [(1, -0.260, -0.105, 0.225)],
          "checks": [(-0.55, 1.15, 0.030, 0.0032), (-2.05, -0.85, -0.022, 0.0026), (1.0, 1.9, 0.175, 0.0020)],
          "chips": [(-0.40, -1, 0.27, 0.019), (0.95, 1, 0.12, 0.013), (-1.60, 1, 0.18, 0.011)]},
    "d": {"board": 6, "half": False, "pale": 0.95, "nails": [(-2.374, 0.131), (2.352, 0.147), (2.388, -0.126)], "gone": [(-2.345, -0.149)],
          "knots": [(-0.22, 0.045, 0.034, "star", False), (1.66, -0.075, 0.025, "ringed", False), (-1.72, 0.125, 0.020, "black", True)],
          "splits": [(-1, 0.045, 0.46, 0.012), (-1, -0.065, 0.25, 0.007), (1, 0.010, 0.31, 0.009), (1, 0.205, 0.52, 0.008)], "broken": [],
          "checks": [(-1.95, -0.75, 0.040, 0.0030), (0.25, 2.12, -0.010, 0.0030), (-1.3, 0.1, -0.150, 0.0022)],
          "chips": [(0.70, -1, 0.22, 0.018), (-1.10, 1, 0.15, 0.015), (1.95, 1, 0.11, 0.010)]},
    "e": {"board": 2, "half": True, "pale": 1.08, "nails": [(-2.366, 0.150), (-2.390, -0.134), (2.357, 0.139), (2.381, -0.150)], "gone": [],
          "knots": [(-1.18, 0.105, 0.026, "tight", False), (0.18, -0.120, 0.030, "cracked", True), (1.28, 0.030, 0.027, "twin", False)],
          "splits": [(-1, -0.015, 0.72, 0.014), (1, -0.050, 0.40, 0.011), (1, 0.085, 0.24, 0.007)], "broken": [(1, -0.260, -0.198, 0.33)],
          "checks": [(-1.75, -0.35, -0.020, 0.0034), (0.35, 2.05, -0.052, 0.0026), (-0.6, 0.5, 0.17, 0.0020)],
          "chips": [(-0.15, 1, 0.19, 0.016), (0.85, -1, 0.31, 0.017), (-1.65, -1, 0.12, 0.013)]},
    "f": {"board": 7, "half": False, "pale": 0.97, "nails": [(-2.352, 0.108), (-2.340, -0.150), (2.391, 0.136)], "gone": [(2.360, -0.141)],
          "knots": [(-0.78, 0.010, 0.032, "slanted", True), (0.92, 0.120, 0.023, "pine", True), (1.86, -0.060, 0.029, "eye", True)],
          "splits": [(-1, 0.030, 0.35, 0.010), (-1, -0.095, 0.57, 0.013), (1, 0.060, 0.26, 0.007), (1, -0.035, 0.50, 0.011)], "broken": [(-1, 0.178, 0.260, 0.20)],
          "checks": [(-1.95, -0.10, -0.100, 0.0032), (0.15, 1.95, -0.035, 0.0028), (-0.3, 0.6, 0.165, 0.0022)],
          "chips": [(0.20, -1, 0.17, 0.016), (-1.45, 1, 0.26, 0.017), (1.40, 1, 0.13, 0.012)]},
}
DENSE = 790                      # texels to a metre: as fine as the photographs are; and so the longest board still fits into a texture of 4096
DECK, SIDE = "#a69a86", "#4a4139"      # what the scene's light was set by: the mean of the trodden side, of the dark long sides
noise = boards.noise


# ------------------------------------------------------------------------------------------------ the boards, as numbers
HOLES = {"b": [(1.794, 0.111)], "c": [(-1.729, -0.106), (1.791, 0.095)]}      # where a nail of the pier has fallen out of its board and left a hole


def grain(letter):
    return boards.Grain(ord(letter), LONG, WIDE, [k[:3] for k in LETTERS[letter]["knots"]])


def tread(p):
    """Trodden: hollow in the middle, its long edges rubbed round there."""
    q, much = p.copy(), np.exp(-(p[:, 0] / 0.85) ** 2) * (p[:, 2] > 0)
    q[:, 2] -= 0.007 * much * (0.55 + 0.45 * np.cos(math.pi * p[:, 1] / WIDE))
    q[:, 1] -= np.sign(p[:, 1]) * 0.007 * much * (np.abs(p[:, 1]) > 0.8 * WIDE / 2)
    return q


def plan():
    """{letter: Piece}, {letter: {top, under, long, end: faces}}, and the two sheets that their photographs are laid together in. Everything that plain Python and
    Blender must agree on."""
    top, side = boards.Sheet("bridge_plank", 4096, DENSE), boards.Sheet("bridge_plank_side", 2048, DENSE / 2)
    made, parts = {}, {}
    for letter, about in LETTERS.items():
        piece = boards.pieces()[boards.BOARDS[about["board"]]].copy().middle()
        if about["half"]:
            piece.turn(np.diag([-1.0, -1.0, 1.0]))
        piece.bend(boards.level(piece, 0.15)).middle()
        size = np.array([LONG, WIDE, THICK]) / piece.size()
        piece.bend(lambda p: p * size).bend(tread)
        parts[letter] = {"top": [], "under": [], "long": [], "end": []}
        for faces in boards.charts(piece):
            _x, y, up = boards.looks(piece, faces)
            kind = "top" if up > 0.8 else "under" if up < -0.8 else "long" if abs(y) > 0.75 else "end"
            (top if kind == "top" else side).lay(piece, faces, 1.0 if kind == "top" else 0.5, (letter, kind))
            parts[letter][kind].append(faces)
        made[letter] = piece
    return made, parts, top.settle(), side.settle()


def bent(letter, k, x):
    """How the split number k winds: how far off its line it runs at x (as the grain counts it)."""
    x = np.asarray(x, dtype=float)
    return 0.013 * (2 * noise(x * 5.3, x * 0 + 3.7 * k, ord(letter) + 71) - 1) + 0.005 * (2 * noise(x * 13.0, x * 0 + 1.9 * k, ord(letter) + 72) - 1)


# ------------------------------------------------------------------------------------------------ their photographs
def crack(x, w, one, seed, off=None):
    """A closed crack along the grain (0 to 1): x and w are the columns and the rows of the sheet, in metres. It wanders, swells and breaks off, and goes on beside it."""
    a, b, across, half = one
    cols, rows = np.flatnonzero((x > a) & (x < b)), np.flatnonzero(np.abs(w - across) < 0.032)
    if len(cols) < 3 or len(rows) < 3:
        return None
    at = x[cols]
    step = np.floor((at - a) / 0.42 + 0.6 * noise(at * 1.3, at * 0, seed + 5))
    path = across + 0.009 * (2 * noise(at * 1.9, at * 0, seed) - 1) + 0.0022 * (2 * noise(at * 15.0, at * 0, seed + 1) - 1) + 0.0045 * (step % 2 - 0.5)
    if off is not None:                                           # it goes on where a split ends, in the same line
        path = across + off(at)
    much = np.clip(np.minimum(at - a, b - at) / 0.16, 0.02, 1.0) ** 0.7 * (0.45 + 0.85 * noise(at * 6.5, at * 0, seed + 2))
    much = much * np.clip(np.abs(noise(at * 2.6, at * 0, seed + 3) - 0.36) * 11.0, 0.12, 1.0)
    return np.ix_(rows, cols), np.clip((half * much - np.abs(w[rows][:, None] - path)) / 0.0016 + 0.5, 0.0, 1.0)


def brush(part):
    """One part of the pier's photographs in our colours."""
    from surface import linear
    letter, kind = part.tag
    about = LETTERS[letter]
    x, y, light, there = part.x, part.y, part.light, part.there
    seed = ord(letter)
    code = SIDE if kind == "long" else DECK
    wanted = np.float32([linear(np.float32(int(code[k:k + 2], 16) / 255.0)) for k in (1, 3, 5)])
    bright = np.maximum(light.mean(-1), 1e-4)
    way, dull = part.normal, part.arm.copy()
    if kind == "end":
        tone = bright / bright[there > 0].mean()
    else:
        iron = boards.nails(part.arm[..., 1], part.zoom)          # the pier's own nails lie where no beam of ours does
        for a, b in HOLES.get(letter, ()) if kind == "top" else ():
            iron = np.maximum(iron, np.clip((0.036 - np.hypot(x - a, y - b)) / 0.008, 0, 1))
        bright, way, light, dull = boards.covered((bright, way, light, dull), iron)
        tone, way = boards.calm(bright, there, part.zoom, way)
    hue = light / np.maximum(light.mean(-1), 1e-4)[..., None]
    hue = np.clip(hue / np.median(hue[there > 0], 0), [0.96, 0.96, 0.86], [1.07, 1.04, 1.04])      # some rust and some damp may stay, no blue iron, no moss
    tone = np.where(tone > 1.0, 1.0 + 0.62 * (1.0 - np.exp(-(tone - 1.0) * 1.25)), tone)      # nothing whiter than a rubbed edge
    high = np.zeros_like(tone)
    if kind == "top":
        w, y = y, grain(letter).back(x, y)                        # the sheet lies combed; y is where it comes to lie on the board
        cols, rows = x[len(x) // 2], w[:, w.shape[1] // 2]
        run = -1.0 if cols[-1] < cols[0] else 1.0, -1.0 if rows[-1] < rows[0] else 1.0
        for a, b, radius, name, turned in about["knots"]:         # a real knot with the grain round it, out of another photograph
            near = np.s_[:, max(0, np.searchsorted(run[0] * cols, run[0] * a - 5 * radius)):np.searchsorted(run[0] * cols, run[0] * a + 5 * radius)]
            got, along, across, show = boards.knot(name, x[near] - a, y[near] - b, radius, turned)
            beside = np.median(tone[near][(show > 0.01) & (show < 0.5)])
            tone[near] = tone[near] * (1 - show) + show * beside * np.clip(got, 0.03, 1.5) ** 1.25
            flat = np.stack([-along * run[0], -across * run[1], np.ones_like(along)], -1)
            flat = flat / np.linalg.norm(flat, axis=-1, keepdims=True) * 0.5 + 0.5
            way[near] = way[near] * (1 - show[..., None]) + flat * show[..., None]
        rough = tone - boards.soft(tone, max(2, int(0.020 * part.dense)))      # soft wood is worn out of the grain: what is dark lies deep
        high += 0.0032 * np.clip(boards.soft(rough, 2), -0.35, 0.25)
        walk = np.exp(-(x / 0.95) ** 2) * (0.75 + 0.5 * noise(x * 3.1, y * 9.0, seed))
        tone = tone * (1.0 + 0.13 * walk) * (1.0 - 0.16 * np.clip((np.abs(x) - 1.9) / 0.6, 0, 1))
        dull[..., 1] = dull[..., 1] * (1.0 - 0.16 * walk)
        dirt = np.clip(noise(x * 1.5, y * 6.0, seed + 11) * 1.7 - 0.95, 0, 1) * (0.55 + 0.9 * noise(x * 9.0, y * 60.0, seed + 12))
        tone = tone * (1.0 - 0.30 * dirt)                         # where it stays damp
        few = np.random.default_rng(seed)
        fine = [(a, a + few.uniform(0.10, 0.45), few.uniform(-0.225, 0.225), few.uniform(0.0008, 0.0015)) for a in few.uniform(-2.4, 2.2, 26)]
        far = [((-2.5 if end < 0 else 2.5 - deep - 0.5), (-2.5 + deep + 0.5 if end < 0 else 2.5), across, 0.0030) for end, across, deep, _wide in about["splits"]]
        for k, one in enumerate(about["checks"] + far + fine):    # cracks: long ones, those that go on from a split, and fine ones
            of_split = k - len(about["checks"])
            got = crack(cols, rows, one, seed * 31 + 7 * k, (lambda at, n=of_split: bent(letter, n, at)) if 0 <= of_split < len(far) else None)
            if got is not None:
                here, open_ = got
                tone[here] = tone[here] * (1.0 - (0.96 if one[3] > 0.0016 else 0.75) * open_)
                high[here] -= (0.0060 if one[3] > 0.0016 else 0.0020) * open_
        for k, (a, b) in enumerate(about["nails"] + about["gone"]):      # iron stains wood black, along the grain
            r = noise(x * 9.0 + 7 * k, y * 70.0, seed + k)
            far_ = np.abs(x - a) / (0.070 + 0.11 * noise(y * 90.0, y * 0 + k, seed + 3)) + ((y - b) / 0.017) ** 2
            tone = tone * (1.0 - 0.62 * np.exp(-far_ * (0.8 + 0.6 * r)))
            round_ = np.hypot(x - a, y - b)
            tone = tone * (1.0 - 0.55 * np.exp(-(round_ / 0.021) ** 4))                            # the wood it was driven into
            high -= 0.0022 * np.exp(-(round_ / 0.026) ** 4)
            if (a, b) in about["gone"]:
                hole = np.clip((0.0095 - round_) / 0.003, 0, 1)
                tone, high = tone * (1.0 - 0.93 * hole), high - 0.012 * hole
        tone = tone * about["pale"]
    elif kind == "under":                                          # never trodden, never dry
        tone = tone * 0.74 * (0.86 + 0.28 * noise(x * 1.3, y * 5.0, seed + 9))
    elif kind == "end":
        tone = tone * 0.70
    colour = wanted * (0.45 + 0.55 * hue) * tone[..., None]
    dull[..., 2] = 0.0
    return np.clip(colour, 0.0, 0.80), boards.carved(way, high, part.dense), dull


def wood():
    """work/bases/bridge_plank/ and bridge_plank_side/. Plain Python; boards.py get calls it."""
    _made, _parts, top, side = plan()
    top.paint(brush)
    side.paint(brush)


# ------------------------------------------------------------------------------------------------ the models
def dark_sides(item):
    """For planks of another make (look_trapdoor.py): the long sides get the dark wood."""
    import kit
    item.data.materials.append(kit.material("wood_beam"))
    for face in item.data.polygons:
        if abs(face.normal.y) > 0.7:
            face.material_index = len(item.data.materials) - 1


def tools(collection, letter, runs, meets):
    """What the years have cut out of a board: splits, strips that broke off, chips on its long edges. All closed solids, as boards.wedge makes them."""
    import bmesh
    import bpy
    about, seed = LETTERS[letter], ord(letter)
    for k, (end, across, long, wide) in enumerate(about["splits"]):
        rows = []
        for t in (-0.06, 0.10, 0.27, 0.44, 0.62, 0.81, 1.0):
            x = end * (LONG / 2 - t * long)
            w = across + float(bent(letter, k, x))
            y, half = float(runs.back(np.float64(x), np.float64(w))), max(0.0006, wide / 2 * (1 - max(t, 0)) ** 0.75)
            rows.append((x, y - half, y + half, -0.06 if t < 0.6 else -0.012 if t < 0.9 else 0.012, 0.06))
        yield boards.wedge(collection, rows if end < 0 else rows[::-1], "split")
    for k, (end, one, two, back) in enumerate(about["broken"]):
        shape, line = bmesh.new(), []
        for j in range(5):                                        # it broke across the grain, in steps
            t = j / 4.0
            x = end * (LONG / 2 - back * (1.0 + 0.55 * (2 * float(noise(np.float64(j * 1.7), np.float64(k), seed + 40)) - 1)))
            line.append((x, (float(runs.back(np.float64(x), np.float64(one))) if one > -0.25 else -0.27) * (1 - t) + (float(runs.back(np.float64(x), np.float64(two))) if two < 0.25 else 0.27) * t))
        line += [(end * (LONG / 2 + 0.05), line[-1][1]), (end * (LONG / 2 + 0.05), line[0][1])]
        rows = [[shape.verts.new((x + 0.010 * end * (z > 0) * (0.3 + 0.7 * (j % 2)), y, z)) for j, (x, y) in enumerate(line)] for z in (-0.06, 0.06)]
        shape.faces.new(rows[0])
        shape.faces.new(rows[1][::-1])
        for j in range(len(line)):
            shape.faces.new((rows[0][j], rows[0][(j + 1) % len(line)], rows[1][(j + 1) % len(line)], rows[1][j]))
        bmesh.ops.triangulate(shape, faces=shape.faces)
        bmesh.ops.recalc_face_normals(shape, faces=shape.faces)
        for face in shape.faces:
            face.material_index = 1
        mesh = bpy.data.meshes.new("broken")
        shape.to_mesh(mesh)
        shape.free()
        tool = bpy.data.objects.new("broken", mesh)
        collection.objects.link(tool)
        yield tool
    for k, (middle, side, half, deep) in enumerate(about["chips"]):
        shape = bmesh.new()
        rows, far = [], 0.02
        for t, much in ((-1.0, 0.0), (-0.45, 0.75), (0.10, 1.0), (0.62, 0.55), (1.0, 0.0)):
            x, much = middle + half * t, much * deep * (0.75 + 0.5 * float(noise(np.float64(t * 3.1), np.float64(k), seed + 60)))
            edge = meets((x, side * 0.4, 0.012), (0, -side, 0))[0].y      # where the board's edge lies there: no board is straight
            rows.append((x, edge, edge - side * (much + 0.003), 0.030 - 0.045 * min(1.0, much / 0.016)))
        ends = [shape.verts.new((x, edge + side * 0.004, 0.05)) for x, edge, _y, _low in (rows[0], rows[-1])]
        rings = [[shape.verts.new(p) for p in ((x, y - side * 0.004, 0.06), (x, edge + side * 0.0005, low), (x, edge + side * far, low), (x, edge + side * far, 0.06))] for x, edge, y, low in rows[1:-1]]
        for one, two in zip(rings, rings[1:]):
            for j in range(4):
                shape.faces.new((one[j], one[(j + 1) % 4], two[(j + 1) % 4], two[j]))
        for tip, ring in zip(ends, (rings[0], rings[-1])):
            for j in range(4):
                if tip is not None:
                    shape.faces.new((tip, ring[j], ring[(j + 1) % 4]))
        bmesh.ops.triangulate(shape, faces=shape.faces)
        bmesh.ops.recalc_face_normals(shape, faces=shape.faces)
        for face in shape.faces:                                  # dark as the long sides: a pale chip would break the black line between two planks
            face.material_index = 1
        mesh = bpy.data.meshes.new("chip")
        shape.to_mesh(mesh)
        shape.free()
        tool = bpy.data.objects.new("chip", mesh)
        collection.objects.link(tool)
        yield tool


def flat(piece, faces, metres, axes):
    """The flat map from place to photograph on these faces: seen(a, b)."""
    spots, seen = piece.spots[piece.corners[faces]].reshape(-1, 3), piece.uv[faces].reshape(-1, 2) * metres
    form = np.linalg.lstsq(np.c_[spots[:, axes], np.ones(len(spots))], seen, rcond=None)[0]
    low, high = spots.min(0), spots.max(0)
    return lambda a, b: tuple(np.array([min(max(a, low[axes[0]]), high[axes[0]]), min(max(b, low[axes[1]]), high[axes[1]]), 1.0]) @ form)


def plank(name):
    import base
    import kit
    letter = name[-1]
    about = LETTERS[letter]
    collection = kit.start(name, reference=False)
    made, parts, top, side = plan()
    piece, part, runs = made[letter], parts[letter], grain(letter)
    rest = np.concatenate(part["under"] + part["long"] + part["end"])
    board = boards.dressed(collection, "board", piece, [(top, np.concatenate(part["top"]), ""), (side, rest, "")])
    whole = boards.eased(board)
    for tool in tools(collection, letter, runs, boards.skin(board)):
        tool.data.materials.append(board.data.materials[0])
        tool.data.materials.append(board.data.materials[1])
        kit.cut(board, tool, 0.12)
    for end in (-1, 1):                                           # the longest corner has broken off: the next one reaches as far
        far = max(end * v.co.x for v in board.data.vertices)
        for v in board.data.vertices:
            if end * v.co.x > 2.41 and far > 2.42:
                v.co.x = end * (2.41 + (end * v.co.x - 2.41) * (LONG / 2 - 2.41) / (far - 2.41))
    combed = flat(piece, np.concatenate(part["top"]), top.metres, [0, 1])
    above = lambda x, y: combed(x, float(runs.to(np.float64(x), np.float64(np.clip(y, -WIDE / 2, WIDE / 2)))))
    whole_length = next(f for f in part["long"] if np.ptp(piece.spots[piece.corners[f]][..., 0]) > 3.0)      # not the wall of a split: board b has one that is listed first
    below, beside = flat(piece, np.concatenate(part["under"]), side.metres, [0, 1]), flat(piece, whole_length, side.metres, [0, 2])
    mesh = board.data
    keep, layer = mesh.attributes["keep"].data, mesh.uv_layers[0].data
    for face in mesh.polygons:
        if keep[face.loop_start].vector.length < 0.5:             # where something was cut out of it
            for loop in face.loop_indices:
                x, y, z = mesh.vertices[mesh.loops[loop].vertex_index].co
                keep[loop].vector = 0.9 * face.normal             # a mark, until the end
                layer[loop].uv = above(x, y - 0.6 * (0.04 - z) * np.sign(y)) if face.material_index == 0 else beside(x, z)
    boards.eased(board, 2.5)
    old = lambda face: board.data.attributes["keep"].data[face.loop_start].vector.length > 0.95
    upper = [f.index for f in board.data.polygons if f.material_index == 0 and f.normal.z > 0.3 and old(f)]
    chance = np.random.default_rng(ord(letter))
    points = [(a + chance.uniform(-0.08, 0.08), b + chance.uniform(-0.025, 0.025), 0.0) for a in np.linspace(-2.2, 2.2, 10) for b in (-0.13, 0.0, 0.13)]
    points = [p for p in points if all(math.hypot((p[0] - k[0]) / 1.6, p[1] - k[1]) > 2.6 * k[2] for k in about["knots"])]
    for a, b, r, *_which in about["knots"]:
        points.append((a, b, 0.0034))
        points += [(a + 1.25 * r * math.cos(t), b + 0.95 * r * math.sin(t), 0.0026) for t in np.linspace(0, math.tau, 7, endpoint=False)]
        points += [(a + (2.0 * r + 0.05) * math.cos(t), b + 2.2 * r * math.sin(t), -0.0008) for t in np.linspace(0.4, math.tau + 0.4, 7, endpoint=False)]
    boards.refill(board, upper, points, above, 1, whole)
    faces = [f.index for f in board.data.polygons if f.material_index == 1 and f.normal.z < -0.85 and old(f)]
    boards.refill(board, faces, [(a, b, 0.0) for a in (-1.9, -0.95, 0.0, 0.95, 1.9) for b in (-0.09, 0.09)], below, -1, whole)
    for loop in board.data.attributes["keep"].data:
        loop.vector = loop.vector.normalized()
    items = [board]
    spots = piece.spots
    for k, (x, y) in enumerate(about["nails"]):
        near = spots[(np.hypot(spots[:, 0] - x, spots[:, 1] - y) < 0.35) & (spots[:, 2] > 0.02)]
        height = min(THICK / 2, np.median(near[:, 2]) if len(near) else THICK / 2)
        items.append(boards.place(boards.nail(collection, "nail", (3 * k + ord(letter)) % len(boards.NAILS), 0.034, 28), (x, y, height - 0.0015), (2.0 - k, 3.0 * k - 4.0, 40.0 * k)))
    print("plank: board %d triangles, nails %d" % tuple(sum(len(p.vertices) - 2 for i in some for p in i.data.polygons) for some in (items[:1], items[1:])))
    made = kit.join(items, name)
    base.settle(made)
    return kit.finish(name) if "--quick" not in sys.argv else kit.export(name) and kit.check(name)


if __name__ == "__main__" and sys.argv[1:] == ["wood"]:
    wood()
elif __name__ == "__main__" and "--" in sys.argv:
    good = [plank(word) for word in sys.argv[sys.argv.index("--") + 1:] if word.startswith("plank")]
    sys.exit(0 if all(good) else 1)
