"""section_break: a section of the bridge that bears no more: it creaks, it groans for two seconds, it falls for good. What it leaves at its neighbours is make/beam_stub.py.

    ../ink/light.sh timeout 400 ../blender-5.2.6/blender --background --factory-startup --python-exit-code 1 --python make/section_break.py              out/section_break.glb with its three clips, and the check
    ... -- quick                          without the nine pictures
    ... -- moves                          only the clips again, into out/ (and work/scanned/) as they lie there
The finish, in three steps: ... -- still      then DRESSED=scanned ... -- paint (4 minutes, 9 GB for a moment)      then ... -- finished
How the fall is reckoned: make/section_fall.py (it runs by itself when its numbers are missing).

After real things: twenty-four stringers of railway bridges that were loaded until they broke (A. N. Talbot, "Tests of Timber Beams", University of Illinois Bulletin 41, 1909, plates 1 to 8, public domain,
https://archive.org/details/testsoftimberbea00talbrich), the six ways in which a beam breaks (S. J. Record, "The Mechanical Properties of Wood", 1914, figure 17, public domain,
https://www.gutenberg.org/ebooks/12299). What they teach: a timber does not give way evenly. It holds, then something in it snaps and it sinks a hand's breadth at once, and holds again; long laths peel off
its underside; the crack runs along the grain at half its height, steps across at one ragged place, and runs along again.

What it is built of: the finished pieces that lie there, the same as on section 3 of the night pictures (make/look_span.py, make/night.py): eight planks, two side beams, four posts, two ropes of the
rail, and the ribs under the planks. Same wood, same marks: nobody sees the change from the whole section to this one. The beams are only cut where they will tear: near the middle, and at their ends.
Below them lies nothing new but the fresh wood in the cracks: `split_wood`, from "Silver Oak Veneer 01", Poly Haven, CC0.

Origin: the section's middle on the deck's level. In sections 2, 4 and 6 it is turned half round, for there the beams lie the other way about.
Parts: plank_1 (far) to plank_8 (town side), beam.L, beam.R, posts, rail.L, rail.R, ribs. The game hides what was gone before.
Bones: all children of `base`, along y, unturned at rest: so whatever lies there can hang on them as it is. `board_1` to `board_8` sit in the middles of plank_1 to plank_8; `pole` where the lantern's pole stands,
`timber` in the middle of the timber with the name.

Clips. All bows are measured in the middle of the section.
  creak-loop (2 s)    5 cm deep. The planks only sink, none tilts: at y (metres from the middle) by 5 cm x cos(36 degrees x y). Wood that works: some millimetres, slowly
  groan (2 s)         from the first picture of the creak to 25 cm. It sinks in jerks: 0.40 s a lath springs off the right beam; 0.97 s a nail of plank 5 lets go and a lath springs off the left beam;
                      1.42 s the right one cracks through half its height; from 1.7 s on it goes. The posts lean in, their heads draw the ropes tight, which tremble
  fall (2 s)          from the last picture of the groan. section_fall.py has the times
"""
import math
import pathlib
import random
import sys

HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(HERE / "tools"), str(HERE / "make")]
import numpy as np
import beam_stub as stub
import section_fall as falls

NAME, FPS = "section_break", 30
SIDES = {"r": (2.375, 0.0, "a"), "l": (-2.375, 180.0, "b")}                            # x, turn and letter of each side beam, as on every other section
PLANKS = ("c", "a", "c", "a", "b", "a", "b", "f")                                      # plank_1 to plank_8 of section 3 at night
LINE = lambda n: 2.1875 - 0.625 * (n - 1)                                              # y of plank_n
LOOSE = (5, (2.346, -0.155))                                                           # the plank whose nail lets go, and that nail
# where each beam breaks through, in its own axes: layers from the top down, how far along (y) each lath reaches
MIDS = {"r": [(0.040, [(0.5, 0.05), (0.5, 0.00)]), (0.046, [(0.35, 0.09), (0.30, -0.04), (0.35, 0.03)]), (0.045, [(0.60, -0.10), (0.40, 0.06)]), (0.040, [(0.30, 0.16), (0.40, 0.30), (0.30, 0.08)]),
              (0.040, [(0.45, 0.46), (0.55, 0.22)]), (0.036, [(0.30, 0.30), (0.35, 0.56), (0.35, 0.40)]), (0.032, [(0.50, 0.66), (0.50, 0.36)]), (0.026, [(0.30, 0.48), (0.30, 0.24), (0.40, 0.58)])],
        "l": [(0.040, [(0.45, 0.42), (0.55, 0.47)]), (0.044, [(0.30, 0.38), (0.35, 0.50), (0.35, 0.43)]), (0.046, [(0.45, 0.55), (0.55, 0.36)]), (0.042, [(0.35, 0.20), (0.30, 0.38), (0.35, 0.12)]),
              (0.040, [(0.55, 0.02), (0.45, 0.24)]), (0.036, [(0.30, 0.14), (0.40, -0.12), (0.30, 0.05)]), (0.032, [(0.45, -0.16), (0.55, 0.10)]), (0.026, [(0.35, 0.04), (0.30, -0.20), (0.35, 0.00)])]}
SEEDS = {"r": 3, "l": 6}
ROLL = 4.0                                               # degrees: how far the beams lean inward at the end of the groan
# planks whose nails give a little in the groan: which one, when, at which end (1: right), how many metres it comes up
LIFTS = ((6, 0.40, 1, 0.014), (3, 0.97, -1, 0.022), (4, 1.42, 1, 0.036), (7, 1.42, -1, 0.024), (2, 1.72, 1, 0.020))
# the laths that spring off the underside: which half, y of the root and of the tip, x from and to, how thick at the tip
SPLITS = {"r": [("a", -0.80, 0.16, -0.150, -0.070, 0.030), ("b", 1.80, 0.86, -0.015, 0.060, 0.026), ("b", 1.50, 0.78, -0.150, -0.085, 0.034)],
          "l": [("b", 1.55, 0.50, -0.150, -0.075, 0.032), ("a", -1.25, -0.32, -0.030, 0.050, 0.026), ("a", -0.95, -0.28, -0.150, -0.090, 0.032)]}
MARKS = {"r": {"a": (-2.245, -1.50, -0.75, -0.05), "b": (2.235, 1.65, 1.05, 0.50)}, "l": {"a": (-2.245, -1.60, -0.95, -0.35), "b": (2.235, 1.50, 0.80, 0.10)}}      # a bone at each, in the beam's axes
GO = (1.02, 1.32, 1.72, 2.17, 2.62, 3.07, 3.52, 3.97, 4.45, 5.00)                      # the rope that goes: metres from the end that stays
HIDE = {"stay": -1.05, "go": -0.55}                                                    # y in the beam where the torn ends of the rope wait: nobody can see into it
WAIT = {"r": "a", "l": "a"}

far_of = lambda side, letter: int((letter == "b") == (side == "r"))                    # 0: the town's end, 1: the far end
letter_of = lambda side, far: "b" if bool(far) == (side == "r") else "a"


# ------------------------------------------------------------------------------------------------ small sums with matrices (numpy, 4 x 4)
def shift(v):
    m = np.eye(4)
    m[:3, 3] = v
    return m


def turn(axis, angle, pivot=(0.0, 0.0, 0.0)):
    """Turned by `angle` (radians) about an axis through `pivot`."""
    a = np.asarray(axis, dtype=float) / np.linalg.norm(axis)
    c, s = math.cos(angle), math.sin(angle)
    k = np.array(((0, -a[2], a[1]), (a[2], 0, -a[0]), (-a[1], a[0], 0)))
    m = np.eye(4)
    m[:3, :3] = c * np.eye(3) + s * k + (1 - c) * np.outer(a, a)
    m[:3, 3] = np.asarray(pivot) - m[:3, :3] @ np.asarray(pivot)
    return m


X, Y, Z = (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)
PLACE = {side: shift((x, 0.0, -0.23)) @ turn(Z, math.radians(t)) for side, (x, t, _l) in SIDES.items()}      # from a beam's axes to the section's
AWAY = {side: np.linalg.inv(m) for side, m in PLACE.items()}
apply = lambda m, p: m[:3, :3] @ np.asarray(p, dtype=float) + m[:3, 3]


def squared(m):
    """The nearest true turn to a mixed one."""
    u, _s, v = np.linalg.svd(m[:3, :3])
    out = m.copy()
    out[:3, :3] = u @ np.diag((1.0, 1.0, np.linalg.det(u @ v))) @ v
    return out


def turned_to(a, b):
    """The smallest turn (3 x 3) from the direction a to b."""
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
    axis, c = np.cross(a, b), float(a @ b)
    s = np.linalg.norm(axis)
    if s < 1e-9:
        return np.eye(3) if c > 0 else turn((1, 0, 0) if abs(a[0]) < 0.9 else (0, 0, 1), math.pi)[:3, :3]
    return turn(axis, math.atan2(s, c))[:3, :3]


def between(a, b, t):
    """From one move to another: places and turns."""
    from trapdoor import to_matrix, to_quat, unit
    p, q = to_quat(a[None, None, :3, :3])[0, 0], to_quat(b[None, None, :3, :3])[0, 0]
    if p @ q < 0:
        q = -q
    out = np.eye(4)
    out[:3, :3] = to_matrix(unit(p + (q - p) * t))
    return out


soft = lambda v: np.clip(v, 0.0, 1.0) ** 2 * (3 - 2 * np.clip(v, 0.0, 1.0))


# ------------------------------------------------------------------------------------------------ the bones
def bones():
    """{name: where it sits, in the section's axes}; `base` first."""
    import ribs
    out = {"base": (0.0, 0.0, 0.0)}
    for n in range(1, 9):
        out["board_%d" % n] = (0.0, LINE(n), -0.04)
    out["nail"] = (LOOSE[1][0], LINE(LOOSE[0]) + LOOSE[1][1], 0.0)
    for side in "rl":
        for letter in "ab":
            tag, s = "%s_%s" % (side, "far" if far_of(side, letter) else "near"), stub.SIGN[letter]
            out["end_" + tag] = apply(PLACE[side], (0.0, s * 2.5, 0.0))
            out["lath_" + tag] = apply(PLACE[side], (0.0, s * 2.35, 0.0))
            out["post_" + tag] = apply(PLACE[side], (0.125, s * 2.45, 0.092 if letter == "a" else stub.BROKEN))
            for k, y in enumerate(MARKS[side][letter]):
                out["beam_%s_%d" % (tag, k)] = apply(PLACE[side], (0.0, y, 0.0))
        for k, (_letter, root, _tip, a, b, _t) in enumerate(SPLITS[side]):
            out["split_%s_%d" % (side, k)] = apply(PLACE[side], ((max(a, -0.125) + b) / 2, root, -0.146))
        for k, u in enumerate(stub.ROPE):
            out["rope_%s_%d" % (side, k)] = apply(PLACE[side], (0.125, u - 2.5, stub.RAIL))
        for k, u in enumerate(GO):
            out["line_%s_%d" % (side, k)] = apply(PLACE[side], (0.125, u - 2.5, stub.RAIL))
        for word, y in HIDE.items():
            out["fray_%s_%s" % (side, word)] = apply(PLACE[side], (0.0, y, 0.0))
    for bone, head in zip(ribs.BONES[1:], ribs.HEADS[1:]):
        out[renamed(bone)] = tuple(head)
    out["pole"], out["timber"] = (2.375, 0.0, -0.08), (0.0, 2.1875, -0.21)
    return {name: np.array(head, dtype=float) for name, head in out.items()}


renamed = lambda bone: bone.replace("pole_", "rib_").replace("rope_", "cord_")


def lain(word):
    """The move, in a beam's axes, that brings a torn end from its rope into the beam: lying along y, so that it does not look out."""
    end = np.array(stub.rope_end("a", 1.0 if word == "stay" else -1.0))
    along = np.eye(4)
    along[:3, :3] = ((1, 0, 0), (0, 0, 1), (0, -1, 0))   # z of the end becomes y
    return shift((0.0, HIDE[word], 0.0)) @ along @ np.linalg.inv(end)


# ------------------------------------------------------------------------------------------------ the pieces
def solid(rings, slot, count):
    """A closed tool of split wood along y from rings of four corners."""
    import bmesh
    import bpy
    made = bmesh.new()
    layer = made.loops.layers.uv.new("UVMap")
    made.loops.layers.float_vector.new("keep")
    rows = [[made.verts.new(p) for p in ring] for ring in rings]
    made.faces.new(rows[0])
    made.faces.new(rows[-1])
    for one, two in zip(rows, rows[1:]):
        for i in range(4):
            made.faces.new((one[i], one[(i + 1) % 4], two[(i + 1) % 4], two[i]))
    bmesh.ops.triangulate(made, faces=made.faces[:])
    bmesh.ops.recalc_face_normals(made, faces=made.faces[:])
    made.normal_update()
    for face in made.faces:
        face.material_index = slot
        for loop in face.loops:
            p = loop.vert.co
            loop[layer].uv = (p.y + 0.37, 0.33 + (p.x if abs(face.normal.z) > abs(face.normal.x) else p.z))
    mesh = bpy.data.meshes.new("lath")
    made.to_mesh(mesh)
    made.free()
    for _k in range(count):
        mesh.materials.append(None)
    item = bpy.data.objects.new("lath", mesh)
    bpy.context.scene.collection.objects.link(item)
    return item


def lath(root, tip, a, b, thick, slot, count, seed):
    """The tool for one lath of the underside: nothing at its root, `thick` at its tip, its end torn off slantwise."""
    c, s, rings = random.Random(seed), 1.0 if tip > root else -1.0, []
    long = abs(tip - root)
    for t, deep in ((0.0, -0.04), (0.05, 0.36), (0.22, 0.62), (0.60, 0.88), (1.0, 1.0)):      # thick soon: a lath that thins out over a foot seems to float
        y, w = root + s * long * t, 0.55 + 0.45 * t
        middle = (a + b) / 2 if a > -0.13 else a
        x0, x1 = (middle + (a - middle) * w, middle + (b - middle) * w) if a > -0.13 else (a, a + (b - a) * w)
        top = -0.150 + thick * deep + c.uniform(-0.0015, 0.0015)
        tear = (0.0, 0.0) if t < 1.0 else (s * c.uniform(-0.07, -0.03), s * c.uniform(0.0, 0.03))
        rings.append([(x0, y + tear[0], -0.175), (x1, y + tear[1], -0.175), (x1, y + tear[1] + (0.02 * s if t == 1.0 else 0.0), top), (x0, y + tear[0], top)])
    return solid(rings, slot, count)


def near(y, marks):
    """How much each place follows each of a row of bones that lie at `marks` (rising or falling)."""
    marks, y = np.asarray(marks, dtype=float), np.asarray(y, dtype=float)
    s = 1.0 if marks[-1] > marks[0] else -1.0
    return [np.interp(np.clip(y * s, min(marks * s), max(marks * s)), marks * s, np.eye(len(marks))[k]) for k in range(len(marks))]


def pieces(home):
    """All pieces at rest, in the section's axes: [(part, object, {bone: how much each corner follows it})]."""
    import bpy
    import kit
    import real_traps
    import ribs
    from mathutils import Matrix, Vector
    out, hair = [], 2.5e-4                               # what will part lies a quarter of a millimetre apart already, along the beam: else both sides of a crack count as one piece folded on itself
    apart = lambda item, *way: stub.moved(item, Matrix.Translation([hair * k for k in way]))
    every = lambda item, bone: {bone: np.ones(len(item.data.vertices))}
    # planks
    for n, letter in enumerate(PLANKS, 1):
        item = stub.whole(home, "plank_" + letter, Matrix.Translation((0.0, LINE(n), -0.04)) @ Matrix.Rotation(math.radians(180.0 * ((n - 1) % 2)), 4, "Z"))
        if n != LOOSE[0]:
            out.append(("plank_%d" % n, item, every(item, "board_%d" % n)))
            continue
        m, spot = real_traps.Made(5, home), np.array((LOOSE[1][0], LINE(n) + LOOSE[1][1]))
        for k, one in enumerate(stub.loose(item)):       # its nail has a shank, which nobody sees yet
            p = stub.spots(one)
            head = k > 0 and np.hypot(*(p[:, :2].mean(0) - spot)) < 0.03 and p[:, 2].min() > -0.03
            out.append(("plank_%d" % n, one, every(one, "nail" if head else "board_%d" % n)))
        shank = [(spot[0], spot[1], -0.004), (spot[0] + 0.002, spot[1], -0.060), (spot[0] + 0.007, spot[1] + 0.004, -0.135)]
        half = 0.0050
        item = m.sweep(shank, [(-half, -half), (half, -half), (half, half), (-half, half)], "iron", taper=[1.0, 0.85, 0.3], crease=30.0)
        out.append(("plank_%d" % n, item, every(item, "nail")))
    # beams, posts, rails
    for side, (_x, _t, beam) in SIDES.items():
        part, rail, put = "beam." + ("R" if side == "r" else "L"), "rail." + ("R" if side == "r" else "L"), []
        for letter in "ab":
            tag = "%s_%s" % (side, "far" if far_of(side, letter) else "near")
            for word, item, shares in stub.pieces(home, letter, beam):
                kind = item.name.split(".")[0]
                if letter == "b":
                    apart(item, 0, 3, 0)
                if kind in ("strand", "yarn"):
                    stub.moved(item, Matrix(lain("stay").tolist()))
                    put.append((rail, item, every(item, "fray_%s_stay" % side)))
                    continue
                where = rail if word == "rope" else "posts" if kind.startswith("rail_post") else part
                put.append((where, item, {("rope_%s_%s" % (side, bone[5:]) if bone.startswith("rope_") else "%s_%s" % (bone, tag)): much for bone, much in shares.items()}))
        wood, *irons = stub.loose(stub.whole(home, "side_beam_" + beam))
        stub.cut(wood, stub.tear("a"), -1, 0.0)
        stub.cut(wood, stub.tear("b"), 1, 0.7)
        other, middle = stub.copied(wood), stub.Tear(SEEDS[side], MIDS[side], taper=(0.05, 0.13), slant=0.045)
        halves = {"a": stub.cut(wood, middle, 1, 0.31), "b": stub.cut(other, middle, -1, 0.31)}
        for k, (letter, root, tip, a, b, thick) in enumerate(SPLITS[side]):
            slot = stub.fresh(halves[letter])
            tool = lath(root, tip, a, b, thick, slot, len(halves[letter].data.materials), 10 * k + ord(side))
            piece = stub.carved(stub.copied(halves[letter]), stub.copied(tool), "INTERSECT")
            stub.carved(halves[letter], tool)
            piece.name = "lath"
            apart(piece, -1 if a < -0.13 else 0, 1 if letter == "a" else 2, -1)
            put.append((part, piece, every(piece, "split_%s_%d" % (side, k))))
        for letter, item in halves.items():
            tag = "%s_%s" % (side, "far" if far_of(side, letter) else "near")
            apart(item, 0, 1 if letter == "a" else 2, 0)
            along = lambda one, tag=tag, letter=letter: dict(zip(["beam_%s_%d" % (tag, k) for k in range(4)], near(stub.spots(one)[:, 1], MARKS[side][letter])))
            put.append((part, item, along(item)))
            way = 1 if letter == "a" else -1
            put += [(part, one, every(one, "beam_%s_3" % tag)) for one in stub.slivers(home, middle, way, 5, 50 + ord(side) + way, (0.08, 0.24), (0.010, 0.024))]
            for iron in list(irons):
                p = stub.spots(iron)
                if p[:, 1].min() < -2.30 or p[:, 1].max() > 2.30:
                    irons.remove(iron)                   # these hold the ends that stay
                    bpy.data.objects.remove(iron, do_unlink=True)
                    continue
                spot = p.mean(0)
                wood_ = {one: (Vector(spot) - halves[one].closest_point_on_mesh(Vector(spot))[1]).length for one in halves}
                if min(wood_, key=wood_.get) == letter:      # it goes with the wood it sits on
                    irons.remove(iron)
                    apart(iron, 0, 1 if letter == "a" else 2, 0)
                    if np.ptp(p[:, 0]) > 0.2:            # a band round the beam lies so close on it that the check calls it one plane: a millimetre and a half wider
                        stub.moved(iron, Matrix.Translation(spot) @ Matrix.Diagonal((1.012, 1.0, 1.012, 1.0)) @ Matrix.Translation(-spot))
                    share = near([spot[1]], MARKS[side][letter])
                    put.append((part, iron, {"beam_%s_%d" % (tag, k): np.full(len(p), share[k][0]) for k in range(4)}))
        assert not irons, "a bolt belongs to neither half"
        tag = "%s_%s" % (side, "far" if far_of(side, "b") else "near")
        for item in stub.broken_post(home, stub.whole(home, "rail_post_b", Matrix.Translation((0.125, 2.45, 0.78))), -1):
            apart(item, 0, 3, 1)
            put.append(("posts", item, every(item, "post_" + tag)))
        rope = stub.rope_cut(home, "a", -1.0)
        apart(rope, 0, 1, 0)
        put.append((rail, rope, dict(zip(["line_%s_%d" % (side, k) for k in range(len(GO))], near(stub.spots(rope)[:, 1] + 2.5, GO)))))
        for item in stub.torn_rope(home, stub.rope_end("a", -1.0), 8):
            stub.moved(item, Matrix(lain("go").tolist()))
            put.append((rail, item, every(item, "fray_%s_go" % side)))
        for word, item, shares in put:
            stub.moved(item, Matrix(PLACE[side].tolist()))
            out.append((word, item, shares))
    # the ribs
    for item, by in ribs.pieces(home):
        many = len(item.data.vertices)
        if isinstance(by, str):
            if by == "base":                             # hooks and their nails are pulled out with the rope
                p = stub.spots(item).mean(0)
                by = "rope_%s_%s" % ("r" if p[0] > 0 else "l", "far" if p[1] > 0 else "near")
            shares = every(item, renamed(by))
        else:
            sides, shares = many // len(by), {}
            for k, ring in enumerate(by):
                for bone, much in ring:
                    shares.setdefault(renamed(bone), np.zeros(many))[k * sides:(k + 1) * sides] = much
        out.append(("ribs", item, shares))
    return out


# ------------------------------------------------------------------------------------------------ how it moves
def bow(y, deep, kink):
    y = np.asarray(y, dtype=float)
    return deep * ((1.0 - kink) * np.cos(np.pi * y / 5.0) + kink * (1.0 - np.abs(y) / 2.5))


def slope(y, deep, kink):
    """dz/dy of the sunken deck."""
    return float(deep * ((1.0 - kink) * np.pi / 5.0 * np.sin(np.pi * y / 5.0) + kink * np.sign(y) / 2.5))


JERKS = ((0.0, 0.050), (0.30, 0.061), (0.40, 0.066), (0.465, 0.091), (0.55, 0.087), (0.88, 0.104), (0.97, 0.109), (1.035, 0.139), (1.13, 0.134), (1.34, 0.150), (1.42, 0.156), (1.485, 0.183), (1.57, 0.179),
         (1.72, 0.191), (1.87, 0.2115), (2.0, 0.250))


def depth(t):
    """How deep the middle hangs in the groan: it holds, snaps, holds again."""
    times, deep = np.array([a for a, _b in JERKS]), np.array([b for _a, b in JERKS])
    way = np.diff(deep) / np.diff(times)
    m = np.zeros(len(times))
    for k in range(1, len(times) - 1):
        m[k] = 0.0 if way[k - 1] * way[k] <= 0 else 2 * way[k - 1] * way[k] / (way[k - 1] + way[k])
    m[0], m[-1] = way[0], falls.SPEED
    k = min(max(int(np.searchsorted(times, t, side="right")) - 1, 0), len(times) - 2)
    h = times[k + 1] - times[k]
    s = (t - times[k]) / h
    return float((2 * s ** 3 - 3 * s * s + 1) * deep[k] + (s ** 3 - 2 * s * s + s) * h * m[k] + (3 * s * s - 2 * s ** 3) * deep[k + 1] + (s ** 3 - s * s) * h * m[k + 1])


def after(t, when, first, last, dies=0.09, beats=5.0):
    """From `first` to `last` at `when`, with a spring that swings out."""
    if t < when:
        return first
    s = t - when
    return last + (first - last) * math.exp(-s / dies) * math.cos(math.tau * beats * s)


class Deck:
    """All bones of the section in one state. deep, kink: the bow; tilt: how far the planks lie down on it (0: they only sink)."""

    def __init__(self, deep, kink, tilt, laths=None, nail=0.0, tremble=(0.0, 0.0), play=None, lift=None):
        self.heads, self.moves = bones(), {}
        w = self.moves
        play = play or {}
        for n in range(1, 9):
            y = LINE(n)
            w["board_%d" % n] = shift((0.0, 0.0, -float(bow(y, deep, kink)) + play.get(n, 0.0))) @ turn(X, math.atan(slope(y, deep, kink)) * tilt, (0.0, y, -0.04))
        for n, (s, high) in (lift or {}).items():        # one end comes up from its beam
            w["board_%d" % n] = w["board_%d" % n] @ turn(Y, -s * high / 4.75, (-2.375 * s, LINE(n), -0.04))
        if nail:                                         # its end springs up, the nail with it and further
            y = LINE(LOOSE[0])
            up = turn(Y, -0.050 * nail / 4.75, (-2.375, y, -0.04))
            w["board_%d" % LOOSE[0]] = w["board_%d" % LOOSE[0]] @ up
            w["nail"] = w["board_%d" % LOOSE[0]] @ shift((0.004 * nail, 0.0, 0.042 * nail)) @ turn((0.8, 0.6, 0.0), 0.20 * nail, self.heads["nail"])
        else:
            w["nail"] = w["board_%d" % LOOSE[0]]
        self.at = {}
        for side in "rl":
            tight = tremble["rl".index(side)]
            for letter in "ab":
                s, far = stub.SIGN[letter], far_of(side, letter)
                tag = "%s_%s" % (side, "far" if far else "near")
                e = 1.0 if far else -1.0
                fall_ = float(bow(e * 2.245, deep, kink))
                end = turn(X, e * math.atan(fall_ / 0.255), self.heads["end_" + tag]) @ turn(Y, self.roll(side, deep), self.heads["end_" + tag])
                w["end_" + tag] = w["lath_" + tag] = end
                lean = np.array(stub.leaning("a", 0.16 * max(0.0, deep - 0.05) / 0.20)) if letter == "a" else np.eye(4)
                w["post_" + tag] = end @ PLACE[side] @ lean @ AWAY[side]
                for k, y in enumerate(MARKS[side][letter]):
                    p = apply(PLACE[side], (0.0, y, 0.0))
                    w["beam_%s_%d" % (tag, k)] = shift((0.0, 0.0, -float(bow(p[1], deep, kink)))) @ turn(X, math.atan(slope(p[1], deep, kink)), p) @ turn(Y, self.roll(side, deep), p)
            for k, (letter, root, tip, _a, _b, _t) in enumerate(SPLITS[side]):
                w["split_%s_%d" % (side, k)] = self.along(side, letter, root) @ self.sprung(side, k, (laths or {}).get((side, k), 0.0))
            for word, y in HIDE.items():
                w["fray_%s_%s" % (side, word)] = self.along(side, WAIT[side], y)
            # the rope: from the neighbour over the heads of both posts to the other neighbour, straight as a rod
            line = [apply(PLACE[side], (0.125, -2.5, stub.RAIL))]
            for letter in "ab":
                tag = "%s_%s" % (side, "far" if far_of(side, letter) else "near")
                line.append(apply(w["post_" + tag] @ PLACE[side], stub.SADDLE(letter)) - (0.0, 0.0, 0.004))
            line.append(apply(PLACE[side], (0.125, 2.5, stub.RAIL)))
            line, s = np.array(line), 1.0 if side == "r" else -1.0
            for row, marks in (("rope", stub.ROPE), ("line", GO)):
                for k, u in enumerate(marks):
                    head = self.heads["%s_%s_%d" % (row, side, k)]
                    p = np.array([np.interp(head[1] * s, line[:, 1] * s, line[:, i]) for i in range(3)])
                    p += np.array((0.35, 0.0, 1.0)) * tight * math.sin(math.pi * u / 5.0)
                    w["%s_%s_%d" % (row, side, k)] = shift(p - head)
        # the ribs lie under the planks and go down with them
        import ribs
        sunk = [float(bow(LINE(8 - k), deep, kink)) - play.get(8 - k, 0.0) for k in range(ribs.COUNT)]
        for k in range(ribs.COUNT):
            w["rib_%d" % k] = shift((0.0, 0.0, -sunk[k]))
        for side in "lr":
            low = [float(bow(2.28, deep, kink)), *sunk, float(bow(2.28, deep, kink))]
            w["cord_%s_near" % side], w["cord_%s_far" % side] = shift((0, 0, -low[0])), shift((0, 0, -low[-1]))
            for k in range(ribs.COUNT):
                w["cord_%s_%d" % (side, k)] = shift((0.0, 0.0, -(low[k + 1] + low[k + 2]) / 2))
        w["pole"] = self.along("r", "a", 0.0)
        w["timber"] = shift((0.0, 0.0, -float(bow(2.1875, deep, kink))))
        w["base"] = np.eye(4)

    @staticmethod
    def roll(side, deep):
        """The planks draw the beams' upper edges inward, and with them the posts."""
        return math.radians(-ROLL * max(0.0, deep - 0.05) / 0.20) * (1 if side == "r" else -1)

    def along(self, side, letter, y):
        """The move of the beam at the place y (in its own axes), between two of its bones."""
        tag = "%s_%s" % (side, "far" if far_of(side, letter) else "near")
        share = near([y], MARKS[side][letter])
        return squared(sum(share[k][0] * self.moves["beam_%s_%d" % (tag, k)] for k in range(4)))

    def sprung(self, side, k, degrees):
        """A lath that stands off its beam by so much, about its root; a little to the side as well."""
        _letter, root, tip, a, _b, _t = SPLITS[side][k]
        s, head = (1.0 if tip > root else -1.0) * (1.0 if side == "r" else -1.0), self.heads["split_%s_%d" % (side, k)]
        out = turn(X, -s * math.radians(degrees), head)
        inward = (1.0 if a < -0.13 else 0.15) * (1.0 if side == "r" else -1.0)
        return out @ turn(Z, s * inward * math.radians(0.55 * degrees), head)


PLAY = {n: random.Random(70 + n).uniform(0, math.tau) for n in range(0, 12)}


def creak(t):
    """The state in the creak: a slow swell of the bow, and each plank a little for itself. Comes round after 2 s."""
    a = math.pi * t                                      # once round in 2 s
    play = {n: 0.0016 * (math.sin(a + PLAY[n]) - 0.45 * math.sin(2 * a + PLAY[n + 3]) if n < 9 else 0.0) for n in range(1, 9)}
    first = {n: 0.0016 * (math.sin(PLAY[n]) - 0.45 * math.sin(PLAY[n + 3])) for n in range(1, 9)}
    play = {n: play[n] - first[n] for n in play}         # it begins level
    laths = {("r", 0): 0.5 - 0.5 * math.cos(a), ("l", 0): 0.35 - 0.35 * math.cos(2 * a)}
    return Deck(0.05 + 0.0065 * math.sin(a) + 0.0022 * math.sin(2 * a), 0.0, 0.0, laths, 0.0, (0.0035 * math.sin(a), 0.0030 * math.sin(2 * a)), play)


def springing(t):
    """How far each lath of the undersides stands off, degrees."""
    more = lambda start, long: soft((t - start) / long)
    return {("r", 0): after(t, 0.40, 0.0, 5.0) + 4.0 * more(0.5, 1.5), ("r", 1): after(t, 1.42, 0.0, 4.5) + 3.0 * more(1.5, 0.5), ("r", 2): after(t, 1.42, 0.0, 8.0) + 3.0 * more(1.5, 0.5),
            ("l", 0): after(t, 0.97, 0.0, 5.5) + 3.5 * more(1.0, 1.0), ("l", 1): after(t, 1.80, 0.0, 4.0), ("l", 2): after(t, 1.42, 0.0, 3.5) + 3.0 * more(1.5, 0.5)}


def groan(t):
    hit = lambda when, high: high * math.exp(-(t - when) / 0.16) * math.sin(math.tau * 4.0 * (t - when)) if t >= when else 0.0
    nail = 0.0 if t < 0.97 else after(t, 0.97, 0.0, 0.80, 0.07, 4.0) + 0.20 * soft((t - 1.2) / 0.8)
    tight = tuple(hit(0.40, a) + hit(0.97, b) + hit(1.42, c) for a, b, c in ((0.010, 0.006, 0.012), (0.005, 0.011, 0.007)))
    return Deck(depth(t), 0.55 * soft((t - 0.3) / 1.7), soft(t / 0.9), springing(t), nail, tight, None, {n: (s, after(t, when, 0.0, high, 0.08, 4.0)) for n, when, s, high in LIFTS})


def path_of(nodes, us, every_):
    """Places and directions at the lengths `us` along a line through nodes that lie `every_` metres apart (rounded off)."""
    n = len(nodes)
    ends = np.vstack([2 * nodes[0] - nodes[1], nodes, 2 * nodes[-1] - nodes[-2]])

    def at(u):
        k = min(max(int(np.searchsorted(every_, u, side="right")) - 1, 0), n - 2)
        s = (u - every_[k]) / max(every_[k + 1] - every_[k], 1e-6)
        a, b, c, d = ends[k], ends[k + 1], ends[k + 2], ends[k + 3]
        if s > 1.0 or s < 0.0:
            return b + (c - b) * s
        return 0.5 * (2 * b + (c - a) * s + (2 * a - 5 * b + 4 * c - d) * s * s + (3 * b - a - 3 * c + d) * s ** 3)
    p = np.array([at(u) for u in us])
    way = np.array([at(u + 0.03) - at(u - 0.03) for u in us])
    return p, way / np.linalg.norm(way, axis=1, keepdims=True)


class Fall:
    """The last clip: what section_fall.py reckoned, put on the state in which the groan ends."""

    def __init__(self):
        if not falls.FILE.exists() or falls.FILE.stat().st_mtime < pathlib.Path(falls.__file__).stat().st_mtime:
            import subprocess
            subprocess.run(["uv", "run", "-q", "--no-project", "--with", "numpy", "--with", "mujoco", "python", str(pathlib.Path(falls.__file__))], check=True)
        self.log = dict(np.load(falls.FILE))
        self.when = {key[5:]: float(v) for key, v in self.log.items() if key.startswith("when_")}
        self.first = groan(2.0)
        self.kept = {}                                   # how the ropes were turned in the picture before

    def body(self, name, f):
        """The move of a body since the fall began."""
        def at(k):
            row = self.log[name][k]
            m = np.eye(4)
            m[:3, :3], m[:3, 3] = falls.turned(row[3:] / np.linalg.norm(row[3:])), row[:3]
            return m
        return at(f) @ np.linalg.inv(at(0))

    def angle(self, side, far, f):
        """How far a half hangs down, degrees."""
        m = self.body("half_%s%d" % (side, far), f)
        return math.degrees(abs(math.atan2(m[2, 1], m[1, 1]))) if m[1, 1] > 0 or abs(m[2, 1]) > 0.3 else 180.0

    def state(self, f):
        t, first, heads = f / FPS, self.first, self.first.heads
        w = {name: m.copy() for name, m in first.moves.items()}
        for n in range(1, 9):
            w["board_%d" % n] = self.body("plank_%d" % (8 - n), f) @ first.moves["board_%d" % n]
        w["nail"] = w["board_%d" % LOOSE[0]] @ np.linalg.inv(first.moves["board_%d" % LOOSE[0]]) @ first.moves["nail"]
        deck = lambda y: (-float(bow(y, 0.25, 0.55)), math.atan(slope(y, 0.25, 0.55)))
        for side in "rl":
            broke = falls.BREAKS[side]
            for letter in "ab":
                far = far_of(side, letter)
                tag, e = "%s_%s" % (side, "far" if far else "near"), 1.0 if far else -1.0
                go, off = self.body("half_%s%d" % (side, far), f), self.when["joint_%s%d_0" % (side, far)]
                # the half springs straight once the beam is through
                marks = [apply(PLACE[side], (0.0, y, 0.0))[1] for y in MARKS[side][letter]]
                (z0, a0), (z3, _a3) = deck(marks[0]), deck(marks[-1])
                straight = after(t, broke, 0.0, 1.0, 0.07, 6.0)
                for k, y in enumerate(marks):
                    z, a = deck(y)
                    flat, lean = z0 + (z3 - z0) * (y - marks[0]) / (marks[-1] - marks[0]), math.atan((z3 - z0) / (marks[-1] - marks[0]))
                    w["beam_%s_%d" % (tag, k)] = go @ shift((0.0, 0.0, z + (flat - z) * straight)) @ turn(X, a + (lean - a) * straight, (SIDES[side][0], y, -0.23)) @ turn(Y, Deck.roll(side, 0.25) * (1 - straight), (SIDES[side][0], y, -0.23))
                # the end that stays: pulled down until the half tears off, then it springs back
                down = math.degrees(math.atan(float(bow(e * 2.245, 0.25, 0.55)) / 0.255))
                pulled = down + 3.0 * soft((t - broke) / max(off - broke, 0.1))
                much = after(t, off, pulled, 0.0, 0.11, 4.5)
                w["end_" + tag] = turn(X, e * math.radians(much), heads["end_" + tag]) @ turn(Y, Deck.roll(side, 0.25) * max(0.0, much / down), heads["end_" + tag])
                # its laths go down with the half as far as they reach
                at_off = min(46.0, 0.8 * self.angle(side, far, min(f, int(off * FPS))))
                hang = after(t, off, at_off, stub.DROOP, 0.13, 4.0)
                w["lath_" + tag] = w["end_" + tag] @ PLACE[side] @ np.array(stub.droop(letter, hang)) @ AWAY[side]
                if letter == "a":
                    tears = self.when["whole_rope_" + side]
                    kick = 0.55 * math.exp(-(t - tears) / 0.16) * math.sin(math.tau * 3.0 * (t - tears)) if t > tears else 0.0
                    lean = 0.16 + (1.0 - 0.16) * soft(t / 0.7) + 0.35 * math.sin(math.pi * np.clip(t / tears, 0, 1)) - kick
                    w["post_" + tag] = w["end_" + tag] @ PLACE[side] @ np.array(stub.leaning("a", lean)) @ AWAY[side]
                else:
                    snap = self.when["post_" + side]
                    if t < snap:
                        self.kept["post", side] = w["end_" + tag]
                        w["post_" + tag] = w["end_" + tag]
                    else:
                        w["post_" + tag] = self.body("post_" + side, f) @ self.kept["post", side]
            state = Deck.__new__(Deck)
            state.heads, state.moves = heads, w
            for k, (letter, root, _tip, _a, _b, _t) in enumerate(SPLITS[side]):
                begun = float(springing(2.0)[side, k])
                goal = begun + (13.0, 8.0, 11.0)[k]
                w["split_%s_%d" % (side, k)] = state.along(side, letter, root) @ state.sprung(side, k, after(t, broke + 0.03 * k, begun, goal, 0.30, 2.0))
            self.ropes(side, f, w)
        # the ribs: a ladder that has lost its hold
        import ribs
        gone = {k: self.body("rib_%d" % k, f) @ first.moves["rib_%d" % k] for k in range(ribs.COUNT)}
        for k, m in gone.items():
            w["rib_%d" % k] = m
        for s, side in ((-1.0, "l"), (1.0, "r")):
            spots = [self.log["hook_%s0" % side][f][:3] - self.log["hook_%s0" % side][0][:3] + apply(first.moves["cord_%s_near" % side], heads["cord_%s_near" % side])]
            for k in range(ribs.COUNT):
                spots.append(apply(gone[k], next(p for p, bone in ribs.LINES[0 if s < 0 else 1] if bone == "pole_%d" % k)))
            spots.append(self.log["hook_%s1" % side][f][:3] - self.log["hook_%s1" % side][0][:3] + apply(first.moves["cord_%s_far" % side], heads["cord_%s_far" % side]))
            rest = [heads["cord_%s_near" % side], *[next(p for p, bone in ribs.LINES[0 if s < 0 else 1] if bone == "pole_%d" % k) for k in range(ribs.COUNT)], heads["cord_%s_far" % side]]
            for k in range(ribs.COUNT + 2):
                name = "cord_%s_%s" % (side, "near" if k == 0 else "far" if k == ribs.COUNT + 1 else k - 1)
                a, b = (0, 1) if k == 0 else (k, k + 1) if k <= ribs.COUNT else (k - 1, k)
                long, now = np.linalg.norm(rest[b] - rest[a]), spots[b] - spots[a]
                p = spots[k] if k in (0, ribs.COUNT + 1) else (spots[a] + spots[b]) / 2 + np.array((0.03 * s, 0.0, 0.6)) * math.sqrt(max(0.0, long ** 2 - now @ now)) / 2      # slack: it stays behind, higher
                self.lay(w, name, p, now if np.linalg.norm(now) > 0.08 else rest[b] - rest[a], np.array((0.0, 1.0, 0.0)))
        w["pole"] = self.body("pole", f) @ first.moves["pole"]
        w["timber"] = self.body("timber", f) @ first.moves["timber"]
        return w

    def lay(self, w, name, p, way, rest):
        """A piece of rope at p along `way`, turned as little as can be since the picture before. It comes gently out of the straight line in which the groan leaves it."""
        way = way / np.linalg.norm(way)
        rest = rest / np.linalg.norm(rest)
        k = self.kept.get(("age", name), 0)
        self.kept["age", name] = k + 1
        way = rest + (way - rest) * float(soft(k / 5.0))
        way = way / np.linalg.norm(way)
        m, was = self.kept.get(name, (np.eye(3), rest))
        m = turned_to(was, way) @ m
        self.kept[name] = (m, way)
        out = np.eye(4)
        out[:3, :3] = m
        w[name] = shift(p) @ out @ shift(-self.first.heads[name])

    def ropes(self, side, f, w):
        """Both pieces of a rail's rope: over the leaning post and down; and the one that goes."""
        t, first, heads, s = f / FPS, self.first, self.first.heads, 1.0 if side == "r" else -1.0
        tears = self.when["whole_rope_" + side]

        def nodes(word, k):
            many = 5 if word == "stay" else 18
            rows = [self.log["rope_%s_%s_%d" % (side, word, n)][k] for n in range(many)]
            step = np.array((0.0, (falls.RAIL[side][1] - falls.RAIL[side][0] * falls.SADDLE) / 5 if word == "stay" else (-falls.RAIL[side][0] * 2.45 - falls.RAIL[side][1]) / 18, 0.0))
            return np.array([r[:3] for r in rows] + [rows[-1][:3] + falls.turned(rows[-1][3:]) @ step]).astype(float)
        saddle = lambda moves, letter: apply(moves["post_%s_%s" % (side, "far" if far_of(side, letter) else "near")] @ PLACE[side], stub.SADDLE(letter))
        rest = np.array((0.0, s, 0.0))
        # what stays
        line = nodes("stay", f)
        head, border = saddle(w, "a"), heads["rope_%s_0" % side]
        line = np.vstack([border, line - line[0] + head])
        long = np.r_[0.0, np.linalg.norm(head - border), np.linalg.norm(head - border) + np.arange(1, 6) * 0.158]
        p, way = path_of(line, stub.ROPE, long)
        goal = stub.left("a")
        calm = float(soft((t - 1.0) / 0.95))
        for k in range(len(stub.ROPE)):
            name = "rope_%s_%d" % (side, k)
            if f == 0:
                self.kept["off", name] = apply(first.moves[name], heads[name]) - p[k]
            self.lay(w, name, p[k] + self.kept["off", name] * math.exp(-t / 0.10), way[k], rest)
            if calm > 0:
                end = PLACE[side] @ np.array(goal["rope_%d" % k]) @ AWAY[side]
                spot = apply(w[name], heads[name]) * (1 - calm) + apply(end, heads[name]) * calm
                out = between(w[name], end, calm)
                w[name] = shift(spot) @ out @ shift(-heads[name])
        # what goes: until it tears it begins where the other ends
        line = nodes("go", f)
        line = np.vstack([line, line[-1] + (line[-1] - line[-2]) / np.linalg.norm(line[-1] - line[-2]) * 0.05])
        long = np.r_[1.02 + np.arange(19) * 3.93 / 18, 5.0]
        p, way = path_of(line, GO, long)
        last, one = "rope_%s_%d" % (side, len(stub.ROPE) - 1), 1.0
        if t < tears:
            self.kept["step", side] = apply(w[last], heads[last]) - p[0]
        else:
            one = math.exp(-(t - tears) / 0.12)
        for k in range(len(GO)):
            name, near_ = "line_%s_%d" % (side, k), (1.0 - (GO[k] - GO[0]) / (GO[-1] - GO[0])) ** 1.5
            if f == 0:
                self.kept["off", name] = apply(first.moves[name], heads[name]) - p[k] - self.kept["step", side] * near_
            self.lay(w, name, p[k] + self.kept["step", side] * near_ * one + self.kept["off", name] * math.exp(-t / 0.10), way[k], rest)
        # the torn ends come out of the beam at once when it parts
        state = Deck.__new__(Deck)
        state.heads, state.moves = heads, w
        for word, bone in (("stay", "rope_%s_%d" % (side, len(stub.ROPE) - 1)), ("go", "line_%s_0" % side)):
            hidden = state.along(side, WAIT[side], HIDE[word])
            shown = w[bone] @ PLACE[side] @ np.linalg.inv(lain(word)) @ AWAY[side]
            self.kept["fray", side, word, f] = (hidden, shown)
            w["fray_%s_%s" % (side, word)] = shown if t >= tears else hidden


def clips():
    """{clip: the keys of every bone}, as trapdoor.put_moves() wants them."""
    import ribs
    from trapdoor import to_quat
    heads = bones()
    names, out = list(heads), {}
    fall = Fall()
    for clip, states in (("creak-loop", [creak(f / FPS).moves for f in range(61)]), ("groan", [groan(f / FPS).moves for f in range(61)]), ("fall", [fall.state(f) for f in range(61)])):
        w = np.array([[one[name] for name in names] for one in states])
        turns, spots = w[..., :3, :3], np.einsum("fbij,bj->fbi", w[..., :3, :3], np.array([heads[n] for n in names])) + w[..., :3, 3]
        q = to_quat(turns)
        for f in range(1, len(q)):                       # the short way round
            q[f] *= np.where((q[f] * q[f - 1]).sum(-1, keepdims=True) < 0, -1.0, 1.0)
        out[clip] = ribs.keys(q, spots, 2.5e-4)
        if clip == "fall":
            for side in "rl":
                at = fall.when["whole_rope_" + side] * FPS
                for word in HIDE:                        # it appears within a thousandth of a second, not on the way from one picture to the next
                    b, f = names.index("fray_%s_%s" % (side, word)), int(math.ceil(at))
                    two = [fall.kept["fray", side, word, k] for k in (f - 1, f)]
                    mix = lambda i: (lambda a, b_, s: (to_quat(squared(a + (b_ - a) * s)[None, None, :3, :3])[0, 0], apply(a + (b_ - a) * s, heads[names[b]])))(two[0][i], two[1][i], at - (f - 1))
                    pictures = np.array([*range(f), at - 0.015, at + 0.015, *range(f, 61)], dtype=float)
                    (qa, pa), (qb, pb) = mix(0), mix(1)
                    turned_ = np.vstack([q[:f, b], qa, qb, q[f:, b]])
                    for k in range(1, len(turned_)):
                        if turned_[k] @ turned_[k - 1] < 0:
                            turned_[k:] *= -1
                    out[clip][b] = (pictures, turned_, pictures, np.vstack([spots[:f, b], pa, pb, spots[f:, b]]))
    return out


def rigged(home, items):
    import ribs
    heads = bones()
    return ribs.rigged(home, list(heads), np.array(list(heads.values())), items)


def build(quick):
    import base
    import bpy
    import kit
    import trapdoor
    home = kit.start(NAME, reference=False)
    parts, cost = {}, {}
    for part, item, shares in pieces(home):
        cost[part] = cost.get(part, 0) + sum(len(f.vertices) - 2 for f in item.data.polygons)
        item.vertex_groups.clear()
        for bone, much in shares.items():
            group = None
            for value in np.unique(much):
                if value > 1e-4:
                    group = group or item.vertex_groups.new(name=bone)
                    group.add(np.flatnonzero(much == value).tolist(), float(value), "REPLACE")
        if item.data.attributes.get("keep") is None:
            item.data.attributes.new("keep", "FLOAT_VECTOR", "CORNER")
        parts.setdefault(part, []).append(item)
    print("section_break: %d triangles, %d bones: %s" % (sum(cost.values()), len(bones()), cost), flush=True)
    whole = []
    for part, items in parts.items():
        whole.append(kit.join(items, part))
        base.settle(whole[-1])
    rig = rigged(home, whole)
    path = kit.export(NAME)
    moves = clips()
    trapdoor.put_moves(path, moves)
    trapdoor.act(rig, moves)
    bpy.ops.wm.save_as_mainfile(filepath=str(kit.WORK / (NAME + ".blend")), copy=True)
    passed = kit.check(NAME)
    if not quick:
        kit.pictures(NAME, None)
    return passed


# ------------------------------------------------------------------------------------------------ the finish
def group_of(bone):
    """What is painted together, each apart from the others: what touches only at rest must not shade, and the torn faces must lie open."""
    for start in ("beam_", "end_", "lath_"):
        if bone.startswith(start):
            _w, side, where, *_rest = bone.split("_")
            return ("half" if start == "beam_" else "stub") + side + where
    if bone.startswith(("rib_", "cord_")):
        return "ribs"
    if bone.startswith(("rope_", "line_")):
        return "_".join(bone.split("_")[:2])
    return bone


def corners():
    """What out/section_break.glb is made of, in one fixed order: (doc, binary, [(part, material, {what: its rows}, faces, number of its first corner)], all rows together)."""
    from trapdoor import opened, rows
    doc, binary = opened(HERE / "out" / (NAME + ".glb"))
    found, first = [], 0
    for node in doc["nodes"]:
        for one in doc["meshes"][node["mesh"]]["primitives"] if "mesh" in node else ():
            table = {key: rows(doc, binary, number) for key, number in one["attributes"].items()}
            found.append((node["name"], one["material"], table, rows(doc, binary, one["indices"]).reshape(-1, 3).astype(np.int64), first))
            first += len(table["POSITION"])
    whole = {key: np.concatenate([one[2][key] for one in found]) for key in ("POSITION", "NORMAL", "TEXCOORD_0", "JOINTS_0", "WEIGHTS_0")}
    return doc, binary, found, whole


def alike(doc, found, whole):
    """The same board lies there twice and three times, and left and right have the same posts and ropes: each is painted once. For every corner the number of the one it takes its picture from."""
    place = whole["POSITION"].astype(float).copy()       # up is y in such a file: x, y, z here are x, z, -y of the section
    turn_ = whole["NORMAL"].astype(float).copy()
    names, kind = np.concatenate([[one[0]] * len(one[2]["POSITION"]) for one in found]), np.concatenate([[one[1]] * len(one[2]["POSITION"]) for one in found])
    for n in range(1, 9):
        mine = names == "plank_%d" % n
        s = -1.0 if (n - 1) % 2 else 1.0
        place[mine] = (place[mine] + (0.0, 0.04, LINE(n))) * (s, 1.0, s)
        turn_[mine] *= (s, 1.0, s)
    left_ = (whole["POSITION"][:, 0] < 0) & np.isin(names, ("posts", "rail.L", "rail_L"))
    place[left_] *= (-1.0, 1.0, -1.0)
    turn_[left_] *= (-1.0, 1.0, -1.0)
    row = np.c_[place, whole["TEXCOORD_0"] * 0.5, turn_ * 0.002]
    sets, take = [], np.arange(len(row))
    for letter in dict.fromkeys(PLANKS):
        first, *others = [n for n, l in enumerate(PLANKS, 1) if l == letter]
        sets += [(names == "plank_%d" % first, names == "plank_%d" % n) for n in others]
    right = (whole["POSITION"][:, 0] > 0) & np.isin(names, ("posts", "rail.R", "rail_R"))
    sets.append((right, left_))
    for one, two in sets:
        for k in np.unique(kind[two]):
            a, b = np.flatnonzero(one & (kind == k)), np.flatnonzero(two & (kind == k))
            for some in np.array_split(b, max(1, len(b) // 400)) if len(a) else ():
                off = np.linalg.norm(row[some, None] - row[a][None], axis=2)
                best = off.argmin(1)
                good = off[np.arange(len(some)), best] < 6e-4
                take[some[good]] = take[a[best[good]]]
    return take


def still():
    """work/section_break_a.glb, for tools/dress.py: one object that does not move, each thing in it once, each corner with its number."""
    from trapdoor import Written
    doc, _binary, found, whole = corners()
    take = alike(doc, found, whole)
    names = [doc["nodes"][j]["name"] for j in doc["skins"][0]["joints"]]
    groups = list(dict.fromkeys(group_of(name) for name in names))
    mine = np.array([groups.index(group_of(name)) for name in names])[whole["JOINTS_0"][np.arange(len(take)), whole["WEIGHTS_0"].argmax(1)]]
    points = whole["POSITION"].copy()
    points[:, 1] -= 3.0 * mine                           # up is y
    new, parts, faces_ = Written(), {}, 0
    for _name, material, table, faces, first in found:
        faces = faces + first
        faces = faces[(take[faces] == faces).any(1)]     # what has not been painted yet
        faces_ += len(faces)
        if len(faces):
            parts.setdefault(material, []).append(faces)
    primitives = []
    for material, faces in parts.items():
        used, at = np.unique(np.concatenate(faces), return_inverse=True)
        marks = np.stack([used % 4096, used // 4096], -1) / np.float32(4096.0)
        primitives.append({"attributes": {"POSITION": new.rows(points[used].astype(np.float32), True), "NORMAL": new.rows(whole["NORMAL"][used]), "TEXCOORD_0": new.rows(whole["TEXCOORD_0"][used]),
                                          "TEXCOORD_1": new.rows(marks.astype(np.float32))}, "material": material, "indices": new.rows(at.reshape(-1).astype(np.uint32))})
    new.save(HERE / "work" / (NAME + "_a.glb"), {"asset": doc["asset"], "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"name": NAME + "_a", "mesh": 0}],
                                                 "meshes": [{"name": NAME + "_a", "primitives": primitives}], "materials": doc["materials"]})
    print("section_break: work/%s_a.glb: %d of %d faces, %d things apart" % (NAME, faces_, sum(len(one[3]) for one in found), len(groups)), flush=True)


def paint():
    """The finish of section_break_a, in Blender: tools/dress.py, which keeps every photograph that it has read. Ten woods and ropes lie in this one model, half a gigabyte each, and a machine with 16 GB
    ran out of memory; so here only the last two are kept. The same pictures come out."""
    import functools
    import photo
    for name, thing in list(vars(photo).items()):
        if hasattr(thing, "cache_info"):
            setattr(photo, name, functools.lru_cache(maxsize=2)(thing.__wrapped__))
    import dress
    dress.dress(NAME + "_a")


def finished():
    """work/scanned/section_break.glb from the finish of section_break_a: each corner gets back its place, its part, its bones; then the clips. The textures get the model's name."""
    import os
    from trapdoor import DRESSED, Written, opened, put_moves, rows
    doc, binary, found, whole = corners()
    take = alike(doc, found, whole)
    painted, colours = opened(DRESSED / (NAME + "_a.glb"))
    seen, alone = {}, {}                                 # {the three corners, the least first: their places in the picture}, {one corner: its places}
    for node in painted["nodes"]:
        for one in painted["meshes"][node["mesh"]]["primitives"] if "mesh" in node else ():
            uv, marks = (rows(painted, colours, one["attributes"][key]) for key in ("TEXCOORD_0", "TEXCOORD_1"))
            number = np.rint(marks[:, 0] * 4096.0).astype(int) + 4096 * np.rint(marks[:, 1] * 4096.0).astype(int)
            for face in rows(painted, colours, one["indices"]).reshape(-1, 3).astype(int):
                ids = number[face]
                k = int(ids.argmin())
                seen[tuple(np.roll(ids, -k))] = np.roll(uv[face], -k, axis=0)
                for i, p in zip(ids, uv[face]):
                    alone.setdefault(int(i), set()).add((float(p[0]), float(p[1])))
    new, made, lost = Written(), {}, 0
    names = list(dict.fromkeys(one[0] for one in found))
    for name, _material, _table, faces, first in found:
        for face in faces + first:
            spot = None
            for ids in (face, take[face]):
                k = int(np.argmin(ids))
                spot = seen.get(tuple(int(i) for i in np.roll(ids, -k)))
                if spot is not None:
                    spot = np.roll(spot, k, axis=0)
                    break
            if spot is None and all(len(alone.get(int(i), ())) == 1 for i in take[face]):       # a flat piece (two heads of nails) that its twin cuts into other triangles
                spot = np.array([next(iter(alone[int(i)])) for i in take[face]], dtype=np.float32)
            if spot is None:
                lost += 1
                spot = np.zeros((3, 2), dtype=np.float32)
            made.setdefault(name, []).extend((int(i), float(p[0]), float(p[1])) for i, p in zip(face, spot))
    assert lost == 0, "%d faces have no picture" % lost
    meshes, count = [], 0
    for name in names:
        table = {}
        index = np.array([table.setdefault(row, len(table)) for row in made[name]])
        keys = np.array(list(table))
        from_, uv = keys[:, 0].astype(int), keys[:, 1:].astype(np.float32)
        count += len(index) // 3
        meshes.append({"name": name, "primitives": [{"attributes": {"POSITION": new.rows(whole["POSITION"][from_], True), "NORMAL": new.rows(whole["NORMAL"][from_]), "TEXCOORD_0": new.rows(uv),
                                                                    "TEXCOORD_1": new.rows(whole["TEXCOORD_0"][from_]), "JOINTS_0": new.rows(whole["JOINTS_0"][from_]), "WEIGHTS_0": new.rows(whole["WEIGHTS_0"][from_])},
                                                     "indices": new.rows(index.astype(np.uint16 if len(keys) < 65535 else np.uint32)), "material": 0}]})
    skins = [{**skin, "inverseBindMatrices": new.rows(rows(doc, binary, skin["inverseBindMatrices"]))} for skin in doc["skins"]]
    nodes = [{**node, "mesh": names.index(node["name"])} if "mesh" in node else node for node in doc["nodes"]]
    own = next(one["material"] for mesh in painted["meshes"] for one in mesh["primitives"])
    images = [{**{key: v for key, v in image.items() if key != "bufferView"}, "name": image["name"].replace(NAME + "_a", NAME),
               "bufferView": new.raw(colours[painted["bufferViews"][image["bufferView"]].get("byteOffset", 0):][:painted["bufferViews"][image["bufferView"]]["byteLength"]])} for image in painted["images"]]
    path, ready = DRESSED / (NAME + ".glb"), HERE / "work" / "section" / (NAME + ".glb")
    new.save(ready, {"asset": doc["asset"], "scene": doc.get("scene", 0), "scenes": doc["scenes"], "nodes": nodes, "skins": skins, "meshes": meshes, "materials": [{**painted["materials"][own], "name": NAME}],
                     "textures": painted["textures"], "samplers": painted.get("samplers", []), "images": images, **({"extensionsUsed": painted["extensionsUsed"]} if "extensionsUsed" in painted else {})})
    told()
    put_moves(ready, clips())
    os.replace(ready, path)
    for folder in (DRESSED, DRESSED / "half"):
        for ending in ("_colour.png", "_normal.png", "_rough.png", "_lines.exr"):
            if (folder / (NAME + "_a" + ending)).exists():
                os.replace(folder / (NAME + "_a" + ending), folder / (NAME + ending))
    print("section_break: %s: %d faces, %d pictures" % (path, count, len(images)), flush=True)


def told():
    """The helpers of make/trapdoor.py work for these bones."""
    import trapdoor
    heads = bones()
    trapdoor.BONES, trapdoor.HEADS = list(heads), np.array(list(heads.values()))


MOMENTS = (("groan", 1.99), ("fall", 0.25), ("fall", 0.60), ("fall", 1.10), ("fall", 0.60))      # of the night pictures; the last from the edge


def at_night(clip, second, section=3, lit=False):
    """The section in one moment, in a night picture (make/look_night.py) in which this section counts as fallen: with the lantern's pole and the timber with the name on their bones.
    `lit`: the section still stands there and a burning lantern hangs on its pole ("hung" in the row): what stands is taken away, the pole takes lantern and light down with it."""
    import bpy
    import look_span
    import night
    from mathutils import Matrix
    home, y = bpy.context.scene.collection, look_span.base(section) + 2.5
    for item in [o for o in bpy.data.objects if o.name.startswith("gap_rope") and abs(o.matrix_world.translation.y - y) < 0.1]:
        bpy.data.objects.remove(item)
    poles = []
    if lit:
        bpy.context.view_layer.update()
        for item in [o for o in bpy.data.objects if o.type == "MESH" and o.parent is None]:
            x, along, z = item.matrix_world.translation
            if abs(x) < 2.6 and abs(along - y) < 2.5 and -0.5 < z < 1.2:
                if item.name.startswith("lantern_pole"):
                    poles.append((item, item.matrix_world.copy()))
                else:
                    bpy.data.objects.remove(item)
        if not poles:
            raise SystemExit("no pole with a lantern on section %d" % section)
    one = night.Figure(home, NAME, pale=False)
    one.root.location = (0.0, y, 0.0)
    one.hold(clip, second)
    states = {"creak-loop": lambda: creak(second).moves, "groan": lambda: groan(second).moves}
    fall = Fall() if clip == "fall" else None
    moves = [fall.state(f) for f in range(int(round(second * FPS)) + 1)][-1] if fall else states[clip]()
    for name, bone, spot in ((night.POLES.get(section), "pole", (2.375, 0.0, -0.08)), ("name_timber", "timber", (0.0, 2.1875, -0.21))):
        if poles and bone == "pole":
            for item, at in poles:
                item.matrix_world = Matrix.Translation((0.0, y, 0.0)) @ Matrix(moves[bone].tolist()) @ Matrix.Translation((0.0, -y, 0.0)) @ at
        elif name and night.made(name):
            night.stand(home, name, Matrix.Translation((0.0, y, 0.0)) @ Matrix(moves[bone].tolist()) @ Matrix.Translation(spot))
    return one


if __name__ == "__main__":
    words = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "moves" in words:
        from trapdoor import put_moves
        told()
        made = clips()
        for folder in ("out", "work/scanned"):
            if (HERE / folder / (NAME + ".glb")).exists():
                put_moves(HERE / folder / (NAME + ".glb"), made)
    elif "still" in words:
        still()
    elif "paint" in words:
        paint()
    elif "finished" in words:
        finished()
    else:
        sys.exit(0 if build("quick" in words) else 1)
