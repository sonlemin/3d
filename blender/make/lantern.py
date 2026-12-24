"""The warden's lantern, built on a real one: "Wooden Lantern 01" by Poly Haven (CC0), with what the game needs put into it.

    python3 blender/tools/base.py get wooden_lantern_01:2k
    blender --background --factory-startup --python-exit-code 1 --python blender/make/lantern.py -- lantern

Kept from the real one: its boards, posts and pegs, the door with the ring, the bent wire, the tin hood, and its photographs.
The door turns on its two pegs, as the real one does: the part `door`, its origin on the line of the pegs, -95 degrees about z is open. Through it the
flask's spout reaches the filler cap (CAP), which stands just behind it.
Made after the pierced tin lanterns in museums (18th and 19th century): a tin sleeve that stands up out of the roof while the
lantern burns. Let down (0.090 m along z) it stands before the flame, and the light comes only through the punched holes.
Where the candle stood: a glass tank with a tin lid and a burner. A dark core fills the tank, so that the oil is seen as a
band whose height is the oil that is left, also from above.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import base
import kit
import shape
from mathutils import Matrix

PEGS = (-0.0624, 0.0438)         # the line that the door turns about, and how far it goes
OPEN = -95.0
CAP = (-0.030, 0.014)            # the filler cap on the tank's lid, just inside the door
SHUT = -0.090                    # how far the sleeve slides along z
WIDE = 0.70                      # the real one is 22 cm wide
LINE = [(-0.013, -0.3600), (0.003, -0.3515), (0.028, -0.3335), (0.056, -0.3175), (0.295, -0.1915), (0.325, -0.1755), (0.346, -0.1585), (0.372, -0.1375), (0.45, -0.080), (0.5205, 0.0)]
OUTSIDE, INSIDE = (0.454, 0.632, 0.251, 0.330), (0.245, 0.426, 0.251, 0.330)      # the hood's tin in the photograph: u from, to, v from, to
SPREAD = 0.95                    # metres the photographs cover where they are laid on the sleeve
WALL = 0.0485                    # half as wide as the sleeve
FLAME = [(0.0, 0.0), (0.0052, 0.0016), (0.0094, 0.0060), (0.0118, 0.0125), (0.0124, 0.0190), (0.0113, 0.0275), (0.0091, 0.0370), (0.0064, 0.0475), (0.0038, 0.0585), (0.0016, 0.0680), (0.0, 0.0740)]
ROSE = -0.2195                   # the middle of the punched rose, in the shut sleeve


def form(p):
    """The real lantern's size turned into ours: narrower, its windows lower, its wire higher."""
    q = p * WIDE
    q[:, 2] = base.line(p[:, 2], *zip(*LINE))
    return q


def turned(degrees):
    return Matrix.Rotation(math.radians(degrees), 4, "Z")


def tin(item, side=0):
    """Lays the tin of the real hood on a flat piece: every side its own part of it, or it turned over."""
    material = base.use("wooden_lantern_01__tin", SPREAD)
    low_u, high_u, low_v, high_v = OUTSIDE if side % 2 == 0 else INSIDE
    mesh = item.data
    layer = mesh.uv_layers[0] if mesh.uv_layers else mesh.uv_layers.new(name="UVMap")
    for face in mesh.polygons:
        facing = max(range(3), key=lambda i: abs(face.normal[i]))
        rest = [i for i in range(3) if i != facing]
        spots = [mesh.vertices[mesh.loops[loop].vertex_index].co for loop in face.loop_indices]
        for loop, spot in zip(face.loop_indices, spots):
            up, across = spot[rest[1]], spot[rest[0]]
            if rest[1] == 2:
                up = up + 0.2205                              # the middle of the sleeve
            a, b = up / SPREAD, across / SPREAD
            a, b = (-a if side in (2, 3) else a), (-b if side in (1, 2) else b)
            middle = ((low_u + high_u) / 2, (low_v + high_v) / 2)
            u = min(max(middle[0] + a, low_u), high_u)
            v = min(max(middle[1] + b, low_v), high_v)
            layer.data[loop].uv = (u * SPREAD, v * SPREAD)
    mesh.materials.clear()
    mesh.materials.append(material)
    for face in mesh.polygons:
        face.material_index = 0
    return item


def bump(collection, long, wide, high, move, name="hole", material="lantern_iron"):
    """The burr that a chisel leaves when it is driven through tin from within: a low roof."""
    import bmesh
    made = bmesh.new()
    a, b = long / 2, wide / 2
    foot = [made.verts.new(p) for p in ((-a, 0.0004, 0), (0, 0.0004, -b), (a, 0.0004, 0), (0, 0.0004, b))]
    ridge = [made.verts.new(p) for p in ((-a * 0.55, -high, 0), (a * 0.55, -high, 0))] if long > wide * 1.6 else [made.verts.new((0, -high, 0))]
    if len(ridge) == 2:
        faces = [(foot[0], foot[1], ridge[0]), (foot[1], ridge[1], ridge[0]), (foot[1], foot[2], ridge[1]), (foot[2], foot[3], ridge[1]), (foot[3], ridge[0], ridge[1]), (foot[3], foot[0], ridge[0])]
    else:
        faces = [(foot[k], foot[(k + 1) % 4], ridge[0]) for k in range(4)]
    for face in faces:
        made.faces.new(face)
    made.faces.new(foot[::-1])
    return shape.put(collection, made, name, material, move)


def holes():
    """Where the sleeve is punched, on one wall: (x, z, how far it is turned, long). z in the shut sleeve."""
    found = []
    for k in range(12):                                         # the rose: twelve cuts, a ring of round holes, an outer ring
        a = math.tau * k / 12
        found.append((0.0125 * math.cos(a), ROSE + 0.0125 * math.sin(a), math.degrees(a), 0.0090))
    for k in range(18):
        a = math.tau * (k + 0.5) / 18
        found.append((0.0225 * math.cos(a), ROSE + 0.0225 * math.sin(a), 0.0, 0.0026))
    for k in range(20):
        a = math.tau * k / 20
        found.append((0.0305 * math.cos(a), ROSE + 0.0305 * math.sin(a), math.degrees(a) + 90, 0.0062))
    found.append((0.0, ROSE, 0.0, 0.0034))
    for x in (-1, 1):                                           # corners
        for z in (-1, 1):
            for k in range(3):
                found.append((x * (0.0385 - 0.0055 * (k == 1)), ROSE + z * (0.0330 - 0.0055 * (k == 2)), 0.0, 0.0026))
    for row, z in enumerate((-0.2610, -0.2700, -0.1745)):       # rows below, seen when it is shut, and above, seen when it burns
        for k in range(9):
            x = (k - 4) * 0.0096
            found.append((x, z, 90.0 if row != 1 else 45.0 * (-1) ** k, 0.0056 if row != 1 else 0.0062))
    return found


def lantern(name):
    collection = kit.start(name, reference=False)
    import random
    chance = random.Random(5)
    got = base.bring(collection, "wooden_lantern_01", form=form)
    body, door, wire = got["wooden_lantern_01"], got["wooden_lantern_01_door"], got["wooden_lantern_01_handle"]
    for item in (body, door):                                   # its blackened panes, the candle and what held it
        base.drop(item, lambda low, high, stuff: stuff.endswith("_glass"))
    inner = 0.056 * WIDE
    base.drop(body, lambda low, high, stuff: max(abs(low[0]), abs(high[0]), abs(low[1]), abs(high[1])) < inner and high[2] < -0.190)
    hood = base.split(body, lambda low, high, stuff: low[2] > -0.160 and max(abs(low[0]), high[0]) < 0.0530, "hood")
    eyes = base.split(body, lambda low, high, stuff: low[2] > -0.160 and min(abs(low[0]), abs(high[0])) > 0.0530 and max(abs(low[1]), abs(high[1])) < 0.008, "eyes")
    for item in (body, door):                                   # the door to the left, where no arm hides it when the lantern is filled
        item.data.transform(turned(270))
        for spot in item.data.attributes["keep"].data:
            spot.vector = turned(270).to_3x3() @ spot.vector
    low, high = (f(v.co.z for v in door.data.vertices if abs(v.co.y) > 0.048) for f in (min, max))       # its frame, without the pegs
    over = Matrix.Translation((0, 0, low + high)) @ Matrix.Rotation(math.pi, 4, "X")      # turned over: its pegs come to the back, its ring to the front, where the eye sees it
    door.data.transform(over)
    for spot in door.data.attributes["keep"].data:
        spot.vector = over.to_3x3() @ spot.vector
    # the hood goes up onto the sleeve, its open ends to the front
    lift = Matrix.Translation((0, 0, -0.1585 + 0.0020)) @ Matrix.Diagonal((0.98, 0.98, 0.80, 1.0)) @ Matrix.Translation((0, 0, 0.1585))
    hood.data.transform(lift)
    # panes, tank, oil, burner
    out = shape.outline
    panes, leaf = [], []
    for turn in (0, 90, 180, 270):                              # no pane sits quite straight in its groove
        half = 0.0300 if turn == 270 else 0.0515
        (leaf if turn == 270 else panes).append(shape.put(collection, shape.prism(out(half, 0.0008), -0.3185, -0.1905), "pane", "glass", turned(turn) @ Matrix.Translation((0, -0.0592, 0)) @ turned(1.2 if turn % 180 else 1.5)))
    glass = kit.join(panes + [shape.put(collection, shape.band(out(0.0440, 0.0440, 0.006), 0.0016, -0.3204, -0.2829), "tank", "glass")], "glass")
    oil = shape.put(collection, shape.prism(out(0.0430, 0.0430, 0.0055), 0.0, 0.0340), "oil", "oil")
    oil.location.z = -0.3180
    own = [tin(shape.put(collection, shape.prism(out(0.0340, 0.0340, 0.004), -0.3300, -0.2825), "core", "lantern_iron"), 1)]
    own.append(tin(shape.put(collection, shape.prism(out(0.0452, 0.0452, 0.0076), -0.3345, -0.3176), "tray", "lantern_iron"), 1))
    own.append(tin(shape.put(collection, shape.prism(out(0.0460, 0.0460, 0.006), -0.2835, -0.2805), "lid", "lantern_iron"), 0))
    for profile, sides, where in (([(0.0165, -0.2815), (0.0155, -0.2785), (0.0095, -0.2770), (0.0085, -0.2735), (0.0052, -0.2718)], 12, (0, 0)),
                                  ([(0.0062, -0.2815), (0.0062, -0.2775), (0.0052, -0.2762)], 9, CAP)):       # burner and filler cap
        made = shape.put(collection, shape.lathe(profile, sides), "burner", "lantern_iron", Matrix.Translation((*where, 0)))
        kit.crisp(made, 40.0)
        own.append(tin(made, 0))
    # where the sleeve goes through the roof: a folded collar, nailed down
    own.append(tin(shape.put(collection, shape.band(out(0.0560, 0.0560, 0.002), 0.0062, -0.1592, -0.1572), "collar", "lantern_iron"), 2))
    own.append(tin(shape.put(collection, shape.band(out(0.0516, 0.0516, 0.0030), 0.0016, -0.1580, -0.1535), "collar lip", "lantern_iron"), 3))
    for x in (-1, 1):
        for y in (-1, 1):
            nail = shape.put(collection, shape.lathe([(0.0019, -0.1575), (0.0017, -0.1564), (0.0008, -0.1558)], 7), "nail", "lantern_iron", Matrix.Translation((x * 0.0532, y * 0.0300, 0)))
            kit.crisp(nail, 40.0)
            own.append(tin(nail, 0))
    whole = kit.join([body, wire, eyes] + own, name)
    base.settle(whole)
    kit.unwrap(leaf[0])
    door = kit.join([door] + leaf, "door")
    base.settle(door)
    door.data.transform(Matrix.Translation((-PEGS[0], -PEGS[1], 0)))
    door.location = (*PEGS, 0)
    # the sleeve: four walls of thin tin, not quite flat, a folded top; everything built shut, then pushed up
    sleeve, glow = [], []
    for side in range(4):
        turn = turned(90 * side)
        import bmesh
        wall = bmesh.new()
        nx, nz = 6, 8
        rows = [[], []]
        for layer, deep in enumerate((0.0, 0.0011)):
            for j in range(nz + 1):
                z = -0.2802 + (0.2802 - 0.1572) * j / nz
                for i in range(nx + 1):
                    x = -WALL + 2 * WALL * i / nx
                    inside = 0 < i < nx and 0 < j < nz
                    dent = chance.uniform(-0.0011, 0.0007) if inside and layer == 0 else 0.0
                    rows[layer].append(wall.verts.new((x * (1 - deep / WALL), -WALL + deep + dent, z)))
        at = lambda layer, i, j: rows[layer][j * (nx + 1) + i]
        for j in range(nz):
            for i in range(nx):
                wall.faces.new((at(0, i, j), at(0, i + 1, j), at(0, i + 1, j + 1), at(0, i, j + 1)))
                wall.faces.new((at(1, i, j), at(1, i, j + 1), at(1, i + 1, j + 1), at(1, i + 1, j)))
        for i in range(nx):
            wall.faces.new((at(0, i, 0), at(1, i, 0), at(1, i + 1, 0), at(0, i + 1, 0)))
            wall.faces.new((at(0, i, nz), at(0, i + 1, nz), at(1, i + 1, nz), at(1, i, nz)))         # its ends stay open: the next wall closes them
        made = shape.put(collection, wall, "wall", "lantern_iron")
        kit.crisp(made, 30.0)
        tin(made, side)
        made.data.transform(turn)
        sleeve.append(made)
        for x, z, angle, long in holes():
            place = turn @ Matrix.Translation((x + chance.uniform(-0.0004, 0.0004), -WALL - 0.0003, z + chance.uniform(-0.0004, 0.0004))) @ Matrix.Rotation(math.radians(-angle), 4, "Y")
            one = bump(collection, long, 0.0030, 0.0010, place)
            sleeve.append(tin(one, side))
            glow.append(bump(collection, max(long - 0.0008, 0.0024), 0.0017, 0.0007, place @ Matrix.Translation((0, -0.0010, 0)), "light", "seam_glow"))
    for z, wide, thick in ((-0.2802, 0.0496, 0.0032), (-0.1619, 0.0499, 0.0029)):         # a wire is rolled into its hem
        sleeve.append(tin(shape.put(collection, shape.band(out(wide, wide, 0.0032), 0.0022, z, z + thick), "hem", "lantern_iron"), 2))
    sleeve.append(tin(shape.put(collection, shape.prism(out(0.0520, 0.0520, 0.003), -0.1583 + 0.0006, -0.1560), "top", "lantern_iron"), 0))
    corner = [shape.put(collection, shape.lathe([(0.0016, -0.2790), (0.0016, -0.1580)], 6), "seam", "lantern_iron", turned(90 * k) @ Matrix.Translation((WALL, -WALL, 0))) for k in range(4)]
    for k, one in enumerate(corner):
        kit.crisp(one, 60.0)
        sleeve.append(tin(one, k))
    shutter = kit.join(sleeve + [hood], "shutter")
    base.settle(shutter)
    shutter.data.transform(Matrix.Translation((0, 0, -SHUT)))
    seams = kit.join(glow, "seams")
    burning = shape.put(collection, shape.lathe(FLAME, 14), "flame", "flame")
    burning.location.z = -0.2725
    kit.crisp(burning, 80.0)
    for item in (glass, oil, seams, burning):
        kit.unwrap(item)
    return kit.finish(name) if "--quick" not in sys.argv else kit.export(name) and kit.check(name)


if __name__ == "__main__":
    good = [lantern(word) for word in sys.argv[sys.argv.index("--") + 1:] if word.startswith("lantern")]
    sys.exit(0 if all(good) else 1)
