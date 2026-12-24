"""side_beam: the two bearers under the plank ends, real squared timbers of a real pier: "Modular Wooden Pier" by Rico Cilliers (Poly Haven, CC0,
https://polyhaven.com/a/modular_wooden_pier), 2.2 times as long as they were there.

    uv run --no-project --with numpy --with pillow python <folder>/make/boards.py get                  the photographs, once; it calls wood() of this script too
    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/side_beam.py -- side_beam_a side_beam_b

What old hewn timbers have: the shallow scoops of the broad axe one behind the other, and between them the nicks of the felling axe that went before it; corners
that still show the round of the tree or are knocked off; one long crack from drying that wanders along the grain, and small ones at the ends; iron bands round the
ends, so that they do not split further; bolts drawn up over square plates; and on top, where planks lay, paler and drier wood with nail holes and their black
stains, while the wood in the slots between them is weathered dark.

What it does in the game: it carries the plank ends, and when planks are gone it is the ledge that people and the dead edge along. All four ends are alike, square
and flush, so any beam fits any other. Each is locked to the next one by half a bow-tie key in its deck side: the other half sits in the neighbour, nothing goes
across the joint, and a section falls alone.

Local axes: -x looks at the middle of the deck and +x at the abyss, on both sides of the bridge (the game turns the left row half round).
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import boards
import numpy as np

LONG, WIDE, HIGH = 5.0, 0.25, 0.30
SEATS = [-2.1875 + 0.625 * k for k in range(8)]      # the middles of the eight planks
DENSE = 716                      # texels to a metre: as fine as the photographs are
WOOD = "#574d43"                 # the mean of wood_beam, by which the scene's light was set
LETTERS = {  # timber of the pier, upside down, seed; the long crack on the deck's side: (y, z, how wide); bolts through it: (y, z); a band round it: y
    "a": {"timber": 0, "over": False, "seed": 3, "crack": [(-1.95, 0.062, 0.0), (-1.55, 0.050, 0.006), (-1.0, 0.018, 0.011), (-0.35, -0.012, 0.013), (0.25, -0.030, 0.009), (0.80, -0.052, 0.005), (1.15, -0.060, 0.0)],
          "bolts": [(-0.70, 0.045), (0.42, 0.020)], "bands": []},
    "b": {"timber": 5, "over": False, "seed": 8, "crack": [(-0.35, -0.070, 0.0), (0.10, -0.052, 0.005), (0.70, -0.020, 0.010), (1.25, 0.012, 0.012), (1.75, 0.040, 0.008), (2.10, 0.058, 0.0)],
          "bolts": [(-1.45, 0.010)], "bands": [0.98]},
}
END = 0.052                      # the iron band round an end: how far its middle lies from it
KEY = 0.115                      # how long half a key is


# ------------------------------------------------------------------------------------------------ the timbers, as numbers
def plan():
    """{letter: Piece}, its faces and the sheet: everything that plain Python and Blender must agree on."""
    sheet = boards.Sheet("bridge_beam", 4096, DENSE)
    made = {}
    for letter, about in LETTERS.items():
        piece = boards.pieces()[boards.TIMBERS[about["timber"]]].copy().middle()
        piece.bend(boards.straight(piece, 0, 0.0)).middle()
        piece.turn(np.array([[0.0, -1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 1.0]]))
        if about["over"]:
            piece.turn(np.diag([-1.0, 1.0, -1.0]))
        size = np.array([WIDE, LONG + 0.11, HIGH]) / piece.size()           # a little longer: its ends are sawn square
        piece.bend(lambda p: p * size)
        for faces in boards.charts(piece):
            x, y, z = boards.looks(piece, faces)
            side = "end" if abs(y) > 0.75 else ("top" if z > 0 else "under") if abs(z) > abs(x) else ("deck" if x < 0 else "outer")
            sheet.lay(piece, faces, 1.0, (letter, side))
        made[letter] = piece
    return made, sheet.settle()


# ------------------------------------------------------------------------------------------------ its photographs
def along(points, y):
    """Where the crack runs at y, and how wide it is there."""
    t = np.array(points)
    return np.interp(y, t[:, 0], t[:, 1]), np.interp(y, t[:, 0], t[:, 2], left=0.0, right=0.0)


def brush(part):
    """One part of the pier's photographs in our colours, with what the axe, the drying and the planks did to it."""
    from surface import linear
    letter, side = part.tag
    x, y, z, light, there = part.x, part.y, part.z, part.light, part.there
    about = LETTERS[letter]
    seed, noise = about["seed"], boards.noise
    wanted = 1.13 * np.float32([linear(np.float32(int(WOOD[k:k + 2], 16) / 255.0)) for k in (1, 3, 5)])      # the stains and holes below take the rest
    bright = np.maximum(light.mean(-1), 1e-4)
    way = part.normal
    if side == "end":
        tone = bright / bright[there > 0].mean()
    else:
        tone, way = boards.calm(bright, there, part.zoom, way)
    hue = light / bright[..., None]
    hue = np.clip(hue / np.median(hue[there > 0], 0), [0.96, 0.96, 0.84], [1.10, 1.05, 1.04])
    tone = np.where(tone > 1.0, 1.0 + (tone - 1.0) * 0.8, tone)
    high = np.zeros_like(tone)
    dull = part.arm.copy()
    if side == "end":                                             # the rings of the tree, dark at the heart, cracks from there outward
        a, r = np.arctan2(z + 0.02, x - 0.015), np.hypot(x - 0.015, z + 0.02)
        ring = 0.5 + 0.5 * np.sin(math.tau * (r / 0.0085 + 0.9 * noise(x * 12, z * 12, seed)))
        tone = tone * (0.72 + 0.30 * ring) * (0.75 + 1.6 * np.clip(r, 0, 0.15))
        for k, (turn, long, wide) in enumerate(((0.7, 0.13, 0.05), (2.5, 0.10, 0.035), (-1.9, 0.12, 0.045), (-0.5, 0.07, 0.03))):
            off = np.abs((a - turn - 0.12 * (noise(r * 30, r * 0 + k, seed) - 0.5) + math.pi) % math.tau - math.pi)
            tone = tone * (1.0 - 0.9 * np.clip(1.4 - off / (wide * np.clip(1.0 - r / long, 0.0, 1.0) + 1e-4), 0, 1) * (r > 0.006))
        return np.clip(wanted * 0.85 * (0.5 + 0.5 * hue) * tone[..., None], 0, 0.8), part.normal, dull
    across = x if side in ("top", "under") else z                  # and along is y
    face = {"top": 0, "under": 1, "deck": 2, "outer": 3}[side]
    # the broad axe: scoops one behind the other, in two rows, slanting
    slant = 0.35 * (1 if face % 2 else -1)
    s = y + across * slant
    row = np.floor((across + 0.021 * np.sin(y * 1.9 + face)) / 0.135 + 0.5)
    long = 0.235
    cell = s / long + 0.37 * row + 0.55 * noise(s * 1.6, row * 3.7, seed + face)
    share = cell - np.floor(cell)
    chance = noise(np.floor(cell) * 7.31 + 0.5, row * 5.17 + 0.5, seed + 20 + face)
    keen = 0.45 if side == "top" else 1.0                          # feet have smoothed the top
    high -= keen * (0.0016 + 0.0030 * chance) * (1.0 - (2.0 * share - 1.0) ** 2)
    tone = tone * (1.0 + keen * (0.20 * (chance - 0.5) - 0.16 * np.exp(-(np.minimum(share, 1 - share) / 0.030) ** 2)))
    # the felling axe: a nick now and then, deeper than the broad axe went
    if side in ("deck", "outer", "top"):
        rng = np.random.default_rng(seed * 100 + face)
        for _k in range(9 if side != "top" else 4):
            y0, turn, up = rng.uniform(-2.3, 2.3), rng.uniform(0.12, 0.42) * rng.choice((-1, 1)), rng.uniform(-0.08, 0.10)
            size = rng.uniform(0.045, 0.085)
            run = (y - y0) * math.cos(turn) + (across - up) * math.sin(turn)
            over = -(y - y0) * math.sin(turn) + (across - up) * math.cos(turn)
            much = np.clip(1.0 - (np.abs(over) / size) ** 3, 0, 1)
            cut_ = np.where(run > 0, np.exp(-np.maximum(run, 0) / 0.0028), np.exp(np.minimum(run, 0) / 0.014)) * much
            high -= 0.0045 * cut_
            tone = tone * (1.0 - 0.55 * cut_)
    # the long crack
    if side == "deck" or side == "outer" and letter == "b":
        points = about["crack"] if side == "deck" else [(-1.9, -0.03, 0.0), (-1.4, -0.015, 0.006), (-0.8, 0.012, 0.007), (-0.3, 0.02, 0.0)]
        middle, wide = along(points, y)
        wander = 0.010 * (noise(y * 6.0, y * 0, seed + 41) - 0.5) + 0.004 * (noise(y * 23.0, y * 0, seed + 42) - 0.5)
        off = across - middle - wander
        half = wide / 2 * (0.55 + 0.9 * noise(y * 9.0, y * 0, seed + 43))
        gap = np.clip((half - np.abs(off)) / 0.0016 + 0.5, 0, 1) * (wide > 0.0006)
        high -= 0.016 * gap
        tone = tone * (1.0 - 0.95 * gap) * (1.0 + 0.22 * np.exp(-((off - half - 0.003) / 0.003) ** 2) * (wide > 0.001)) * (1.0 - 0.28 * np.exp(-(off / (0.010 + wide)) ** 2) * (wide > 0.001))
    # where planks lay
    if side == "top":
        nearest = np.min([np.abs(y + 0.012 * (noise(across * 20, y * 0 + k, seed) - 0.5) - seat) for k, seat in enumerate(SEATS)], 0)
        lay = np.clip((0.252 - nearest) / 0.012 + 0.5, 0, 1)
        tone = tone * (0.80 + 0.34 * lay) * (1.0 - 0.38 * np.exp(-((nearest - 0.258) / 0.010) ** 2))      # dirt gathered along the plank's edge
        high -= 0.0022 * (1.0 - lay)                              # and rain has eaten the wood beside it
        rng = np.random.default_rng(seed)
        for seat in SEATS:
            for sign in (-1, 1):
                a, b = 0.0 + rng.uniform(-0.022, 0.022), seat + sign * rng.uniform(0.126, 0.152)
                r = np.hypot(x - a, y - b)
                far = np.abs(y - b) / 0.075 + ((x - a) / 0.013) ** 2
                tone = tone * (1.0 - 0.55 * np.exp(-far)) * (1.0 - 0.92 * np.clip((0.0085 - r) / 0.0025, 0, 1))
                high -= 0.010 * np.clip((0.0085 - r) / 0.0025, 0, 1)
        dull[..., 1] = dull[..., 1] * (0.90 + 0.10 * lay)
    if side == "under":
        tone = tone * 0.80
    for y0 in [-LONG / 2 + END, LONG / 2 - END] + about["bands"]:        # rust runs down beside the iron
        near = np.exp(-(np.maximum(np.abs(y - y0) - 0.022, 0.0) / 0.020))
        tone = tone * (1.0 - 0.38 * near * (0.6 + 0.8 * noise(across * 60, y * 9, seed + 60)))
    for y0, z0 in about["bolts"]:
        if side in ("deck", "outer"):
            under = np.exp(-(np.abs(y - y0) / 0.030) ** 2) * np.clip((z0 + 0.03 - z) / 0.02, 0, 1) * np.exp(-np.maximum(z0 - z, 0) / 0.09)
            tone = tone * (1.0 - 0.45 * under)
    colour = wanted * (0.45 + 0.55 * hue) * tone[..., None]
    dull[..., 2] = 0.0
    return np.clip(colour, 0.0, 0.80), boards.carved(way, high, part.dense), dull


def wood():
    """work/bases/bridge_beam/. Plain Python; boards.py get calls it."""
    _made, sheet = plan()
    sheet.paint(brush)


# ------------------------------------------------------------------------------------------------ the models
def band(collection, piece, y, wide=0.044, thick=0.0045, number=0):
    """A flat iron band driven round the beam while it was hot: it follows the timber's own corners."""
    import bmesh
    ring = boards.girth(piece, 1, y, wide, 10)
    middle = np.mean(ring, 0)
    outward = []
    for k in range(len(ring)):                                    # each corner moves out along the middle of its two sides
        a, b, c = (np.array(ring[(k + d) % len(ring)]) for d in (-1, 0, 1))
        n = [np.array([q[1] - p[1], p[0] - q[0]]) / max(np.hypot(*(q - p)), 1e-9) for p, q in ((a, b), (b, c))]
        way = n[0] + n[1]
        outward.append(way / max(way @ n[0], 0.3))
    shape = bmesh.new()
    rows = []
    for grow, at in ((-0.005, y - wide / 2), (thick, y - wide / 2), (thick, y + wide / 2), (-0.005, y + wide / 2)):
        rows.append([shape.verts.new((p[0] + o[0] * grow, at, p[1] + o[1] * grow)) for p, o in zip(ring, outward)])
    for k in range(4):
        a, b = rows[k], rows[(k + 1) % 4]
        for i in range(len(ring)):
            shape.faces.new((a[i], a[(i + 1) % len(ring)], b[(i + 1) % len(ring)], b[i]))
    return boards.iron(collection, shape, "band", number)


def key(end, meets):
    """Half a bow-tie key of oak in the deck side, narrow at the joint, wide in the wood, held by the iron band and one spike."""
    import bmesh
    y = end * LONG / 2
    deep = lambda y_, z_: meets((-0.3, min(max(y_, 0.003 - LONG / 2), LONG / 2 - 0.003), z_), (1, 0, 0))[0].x
    shape = bmesh.new()
    rings = []
    for out, shrink in ((0.030, 0.0), (-0.0020, 0.0), (-0.0042, 0.0035)):
        rings.append([shape.verts.new((deep(y - end * a, -0.030 + b) + out, y - end * a, -0.030 + b)) for a, b in ((0.0 + 0.0005, -0.024 + shrink), (KEY - shrink, -0.052 + shrink), (KEY - shrink, 0.052 - shrink), (0.0005, 0.024 - shrink))])
    shape.faces.new(rings[0])
    shape.faces.new(rings[-1][::-1])
    for a, b in zip(rings, rings[1:]):
        for k in range(4):
            shape.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
    return shape


def side_beam(name):
    import base
    import bmesh
    import kit
    letter = name[-1]
    about = LETTERS[letter]
    collection = kit.start(name, reference=False)
    made, sheet = plan()
    piece = made[letter]
    beam = boards.dressed(collection, "beam", piece, [(sheet, np.arange(len(piece.corners)), "")])
    for end in (-1, 1):
        boards.cut(beam, (0, end * LONG / 2, 0), (0, end, 0))
    meets = boards.skin(beam)
    top = max((f for f in boards.charts(piece) if boards.looks(piece, f)[2] > 0.6), key=len)
    spots, seen = piece.spots[piece.corners[top]].reshape(-1, 3), piece.uv[top].reshape(-1, 2)
    to_uv = np.linalg.lstsq(np.c_[spots[:, :2], np.ones(len(spots))], seen, rcond=None)[0] * sheet.metres      # the keys are cut out of paler wood: as it is where a plank lay
    items = [beam]
    for k, y in enumerate([-LONG / 2 + END, LONG / 2 - END] + about["bands"]):
        items.append(band(collection, piece, y, number=k))
    for k, (y, z) in enumerate(about["bolts"]):
        for side in (-1, 1):
            items.append(boards.drive(boards.bolt(collection, "bolt", k + 3 * (side > 0), 0.040, 0.082, 36), meets, (side * 0.3, y, z), (-side, 0, 0), 8.0 + 11.0 * k, -0.0032))
    for end in (-1, 1):
        shape = key(end, meets)
        bmesh.ops.triangulate(shape, faces=shape.faces)
        bmesh.ops.recalc_face_normals(shape, faces=shape.faces)
        layer = shape.loops.layers.uv.new("UVMap")
        for face in shape.faces:
            for loop in face.loops:
                loop[layer].uv = np.array([(loop.vert.co.z + 0.030 + loop.vert.co.x + WIDE / 2) * 0.8, SEATS[3 + (end > 0)] + 0.06 * end + loop.vert.co.y - end * (LONG - KEY) / 2, 1.0]) @ to_uv
        items.append(boards._solid(collection, shape, "key", "beam", 2.0))
        items[-1].data.materials[0] = beam.data.materials[0]
        items.append(boards.drive(boards.nail(collection, "spike", 5 + end, 0.026, 24), meets, (-0.3, end * (LONG / 2 - 0.092), -0.030), (1, 0, 0), 15.0 * end, 0.0028))
        # the end of the bolt that carries the rail post outside: it goes through the band
        items.append(boards.drive(boards.nail(collection, "post bolt", 8 + end, 0.030, 24), meets, (-0.3, end * (LONG / 2 - END), 0.092), (1, 0, 0), 25.0, 0.0050))
    whole = kit.join(items, name)
    base.settle(whole)
    return kit.finish(name) if "--quick" not in sys.argv else kit.export(name) and kit.check(name)


if __name__ == "__main__" and sys.argv[1:] == ["wood"]:
    wood()
elif __name__ == "__main__" and "--" in sys.argv:
    good = [side_beam(word) for word in sys.argv[sys.argv.index("--") + 1:] if word.startswith("side_beam")]
    sys.exit(0 if all(good) else 1)
