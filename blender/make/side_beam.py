"""side_beam_a and side_beam_b: the hewn bearers under the plank ends.

    blender --background --factory-startup --python-exit-code 1 --python blender/make/side_beam.py -- side_beam_a side_beam_b

What it does in the game: it carries the plank ends, and when planks are gone it is the ledge that people and the
dead edge along. How it is held: each end is dressed to one exact section, butts against the next beam and is locked
to it by half a dovetail key let into the deck's side; one iron spike holds the key, a second goes right through the
beam into the rail post (the post's own box reaches 6 cm into the beam at both ends, so it needs no housing here).

Local axes: -x looks at the middle of the deck and +x at the abyss, on both sides of the bridge (the game turns the
left row half round). Everything is CUT out of one squared log, the way it was made: one cut, one flat plane. The
lantern hangs right under the warden's eye and throws no shadow, so a plane must turn by 20 degrees or more to be
told from its neighbour: the cuts are few, deep and steep on purpose.
"""
import math
import pathlib
import random
import sys

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
import kit

HALF_LONG, HALF_WIDE, HALF_HIGH = 2.5, 0.125, 0.15  # metres: y, x, z
SEATS = [-2.1875 + 0.625 * k for k in range(8)]     # the middles of the eight planks
BEVEL = 0.013       # the least bevel of the two upper edges
LANDING = 0.030     # how much deeper the dressed joint lies than the hewn deck side
JOINT_LOW = 0.022   # how much lower the top is at the joint: all four ends the same, so that any two fit
Y = Vector((0.0, 1.0, 0.0))

VARIANTS = {
    # Every cut by hand. Places along the beam and depths in metres, leans in degrees.
    "side_beam_a": {  # the straight one: chips all along, a drying crack, a piece broken off the abyss's edge
        "seed": 5,
        # between two seats: which side is steep, half width, depth, lean, how much deeper to the abyss for each metre
        "troughs": [(1, .066, .024, 6, .03), (-1, .074, .030, -4, -.03), (1, .056, .020, -8, .05), (1, .070, .028, 3, 0), (-1, .058, .022, 8, -.05), (1, .078, .030, -5, .03), (-1, .062, .024, 4, .02)],
        # what the axe left on the deck's side: where the score is, how far the chip ran, depth, lean, deeper upward
        "scores": [(-1.72, .50, .015, 9, .10), (-1.10, .34, .014, -6, -.09), (-.82, .72, .017, 12, .05), (.34, .52, .013, 4, .11), (1.36, .50, .018, 13, -.06)],
        "edge_in": (45, [(-2.1, 0), (-1.62, .010), (-1.1, .001), (-.45, .015), (.1, .002), (.75, .017), (1.3, .002), (1.8, .010), (2.1, 0)]),
        "edge_out": [(30, [(-2.2, 0), (-1.45, .012), (-.9, .003), (.35, .003), (1.1, .015), (2.2, 0)]), (56, [(-.76, -.004), (-.70, .040), (-.24, .030), (-.10, -.004)])],
        "wane": [],
        "belly": [("mid", [(-2.2, 0), (-1.35, .014), (-.7, .002), (.2, .012), (1.75, .004), (2.2, 0)]), ("mid", [(.52, -.003), (.56, .036), (.98, .024), (1.42, -.003)]),
                  ("low", [(-2.3, 0), (-1.5, .022), (-.95, .003), (.0, .020), (.50, .008), (.60, .034), (1.6, .012), (2.3, 0)]),
                  ("under", [(-2.3, 0), (-1.5, .004), (-.6, .017), (.50, .003), (.62, .021), (1.5, .006), (2.3, 0)])],
        "hollows": [(0, .02, .012, -9), (2, -.03, .013, 8), (5, .02, .012, 10), (7, -.02, .010, -7)],
        "crack": [(-1.98, .035, 0, 0), (-1.70, .028, .014, .024), (-1.30, .010, .021, .036), (-1.02, .020, .017, .034), (-.70, .050, .012, .026), (-.55, .062, 0, 0)],
        # split by a nail: seat, off its middle, across, how far it ran to either side along the grain, width, depth
        "scars": [(4, .13, -.03, .09, -.33, .018, .026), (6, -.12, .02, -.08, .20, .016, .024)],
    },
    "side_beam_b": {  # the crooked one: the round of the tree still in its middle, a chopped-off branch in a swell of the belly
        "seed": 14,
        "troughs": [(-1, .070, .026, -5, .02), (1, .058, .021, 7, -.05), (-1, .076, .030, 3, .03), (-1, .060, .023, -7, 0), (1, .072, .028, 5, .04), (-1, .055, .020, -4, -.04), (1, .068, .027, 8, .02)],
        "scores": [(-1.80, .30, .014, -8, .09), (-1.36, .36, .018, 11, -.07), (1.26, .44, .016, -10, .10), (1.70, .32, .013, 6, -.09)],
        "edge_in": (45, [(-2.1, 0), (-1.7, .012), (-1.2, .002), (1.2, .002), (1.62, .014), (2.1, 0)]),
        "edge_out": [(30, [(-2.2, 0), (-1.6, .003), (-.8, .016), (.2, .003), (1.2, .013), (2.2, 0)])],
        "wane": [(33, [(-1.15, -.004), (-.62, .019), (.18, .029), (.95, -.004)]), (60, [(-1.0, -.004), (-.35, .027), (.45, .023), (1.15, -.004)])],
        "belly": [("mid", [(-2.2, 0), (-1.5, .003), (-.75, .021), (.1, .006), (.97, .027), (1.03, .002), (1.20, 0), (1.27, .025), (1.75, .009), (2.2, 0)]),
                  ("low", [(-2.3, 0), (-1.3, .024), (-.4, .005), (.94, .033), (1.01, .003), (1.17, .002), (1.26, .031), (1.7, .010), (2.3, 0)]),
                  ("under", [(-2.3, 0), (-1.2, .015), (-.2, .002), (.95, .020), (1.04, .001), (1.16, 0), (1.25, .018), (2.3, 0)])],
        "hollows": [(2, .02, .010, -9), (4, -.02, .013, 6), (7, -.03, .011, 9)],
        "crack": [(1.10, .018, 0, 0), (1.30, .030, .015, .030), (1.56, .022, .020, .036), (1.80, .040, .012, .026), (1.96, .036, 0, 0)],
        "scars": [(1, .12, -.02, -.09, .30, .018, .026), (4, -.13, .035, .08, -.22, .016, .024)],
        "knot": (1.112, -.030, .026),  # the branch that made the belly swell there: along, up the belly, radius
    },
}


def solid(rings):
    """A closed solid through rings of equally many points."""
    shape = bmesh.new()
    made = [[shape.verts.new(p) for p in ring] for ring in rings]
    count = len(rings[0])
    for a, b in zip(made, made[1:]):
        for k in range(count):
            shape.faces.new((a[k], b[k], b[(k + 1) % count], a[(k + 1) % count]))
    shape.faces.new(made[0])
    shape.faces.new(list(reversed(made[-1])))
    bmesh.ops.triangulate(shape, faces=shape.faces)
    bmesh.ops.recalc_face_normals(shape, faces=shape.faces)
    return shape


def as_object(shape, name, collection, material):
    mesh = bpy.data.meshes.new(name)
    shape.to_mesh(mesh)
    shape.free()
    made = bpy.data.objects.new(name, mesh)
    mesh.materials.append(kit.material(material))
    collection.objects.link(made)
    return made


class Face:
    """One side of the log to cut into: which way it looks (x, z), and a point (x, z) of it."""

    def __init__(self, x, z, through):
        self.out = Vector((x, 0.0, z)).normalized()
        self.across = Vector((self.out.z, 0.0, -self.out.x))  # top: toward the abyss; the deck's side: up
        self.high = self.out.x * through[0] + self.out.z * through[1]

    def at(self, s, t, deep):
        """The point `s` across, `t` along the beam and `deep` under this face."""
        return self.out * (self.high - deep) + self.across * s + Y * t


SECTION = [(-HALF_WIDE + BEVEL, HALF_HIGH), (HALF_WIDE - BEVEL, HALF_HIGH), (HALF_WIDE, HALF_HIGH - BEVEL), (HALF_WIDE, -.030),  # the squared log ...
           (.096, -.110), (.058, -HALF_HIGH), (-.054, -HALF_HIGH), (-.092, -.108), (-HALF_WIDE, -.020), (-HALF_WIDE, HALF_HIGH - BEVEL)]  # ... its belly left near the round
INNER, TOP = Face(-1, 0, (-HALF_WIDE, 0)), Face(0, 1, (0, HALF_HIGH))
BELLY = {"mid": Face(-.088, -.033, SECTION[8]), "low": Face(-.042, -.038, SECTION[7]), "under": Face(0, -1, (0, -HALF_HIGH))}


def upper_edge(side, angle):
    """The upper edge on the deck's side (-1) or the abyss's (1), its plane `angle` degrees off level."""
    turn = math.radians(angle)
    return Face(side * math.sin(turn), math.cos(turn), (side * (HALF_WIDE - BEVEL * .5), HALF_HIGH - BEVEL * .5))


def scoop(face, profile, lean=0.0, cross=0.0, half=0.32):
    """One cut: a tool whose edge runs through the points `profile` (y, depth) and is drawn across the face.
    `lean`: degrees it stands off square; `cross`: how much deeper it goes for each metre across."""
    slant = math.tan(math.radians(lean))
    rings = []
    for s in (-half, half):
        edge = [face.at(s, t + slant * s, deep + cross * s) for t, deep in profile]
        rings.append(edge + [face.at(s, profile[-1][0] + slant * s, -.12), face.at(s, profile[0][0] + slant * s, -.12)])
    return solid(rings)


def split(face, points):
    """A crack: `points` are (y, across, width, depth); it opens and closes to nothing at its ends."""
    rings = []
    for t, s, wide, deep in points:
        if deep <= 0.0:
            rings.append([face.at(s - .002, t, -.012), face.at(s + .002, t, -.012), face.at(s, t, -.003)])
        else:
            grow = (deep + .012) / deep
            rings.append([face.at(s - wide * .5 * grow, t, -.012), face.at(s + wide * .5 * grow, t, -.012), face.at(s, t, deep)])
    return solid(rings)


def spike(face, t, s, size, high, turn, deep=LANDING):
    """The square head of a hand-made spike: `high` is how far it stands out of a face that lies `deep` in."""
    rings = []
    for radius, level in ((size, deep + .003), (size * .45, deep - high)):
        rings.append([face.at(s + radius * math.cos(a), t + radius * math.sin(a), level) for a in (turn + math.tau * k / 4 for k in range(4))])
    return solid(rings)


def shank(beam, t, s, size, turn, tilt, beside=0.0):
    """What stays of a plank's nail when the plank is levered off: its square shank, snapped off at the wood.
    `beside`: how far across to feel for the wood's surface, for a nail that stands in its own split."""
    hit, place, _normal, _face = beam.ray_cast(TOP.at(s + beside, t, -.05), -TOP.out)
    level = HALF_HIGH - place.z if hit else 0.0
    shape = bmesh.new()
    ring = [shape.verts.new(TOP.at(s + size * math.cos(a), t + size * math.sin(a), level - .002 + tilt * size * math.cos(a - .6))) for a in (turn + math.tau * k / 4 for k in range(4))]
    tip = shape.verts.new(TOP.at(s, t, level + .04))
    shape.faces.new(ring)
    for k in range(4):
        shape.faces.new((ring[k], ring[(k + 1) % 4], tip))
    bmesh.ops.recalc_face_normals(shape, faces=shape.faces)
    return shape


def tidy(item, short=.005, bend=0.6):
    """Melts the scraps that cutting leaves: seams inside a flat plane, and edges too short to see. An edge goes only
    where the skin stays closed and no face beside it turns by more than `bend` degrees."""
    shape = bmesh.new()
    shape.from_mesh(item.data)

    def flatten():
        bmesh.ops.dissolve_limit(shape, angle_limit=math.radians(.4), verts=shape.verts, edges=shape.edges)
        bmesh.ops.triangulate(shape, faces=shape.faces, quad_method="BEAUTY", ngon_method="BEAUTY")
        shape.normal_update()

    def turned(gone, kept):
        worst = 0.0
        for face in gone.link_faces:
            if kept not in face.verts:
                x, y, z = [(kept if v is gone else v).co for v in face.verts]
                way = (y - x).cross(z - x)
                if way.length < 2e-6 or face.calc_area() < 2e-6:
                    return 180.0 if face.calc_area() >= 2e-6 else worst
                worst = max(worst, math.degrees(way.angle(face.normal, math.pi)))
        return worst

    flatten()
    again = True
    while again:
        again = False
        for edge in sorted((e for e in shape.edges if e.calc_length() < short), key=lambda e: e.calc_length()):
            a, b = edge.verts
            if len({e.other_vert(a) for e in a.link_edges} & {e.other_vert(b) for e in b.link_edges}) != 2:
                continue
            gone, kept = min(((a, b), (b, a)), key=lambda pair: turned(*pair))
            if turned(gone, kept) <= bend:
                bmesh.ops.pointmerge(shape, verts=[gone, kept], merge_co=kept.co.copy())
                shape.normal_update()
                again = True
                break
    flatten()
    shape.to_mesh(item.data)
    shape.free()


def build(name):
    about = VARIANTS[name]
    chance = random.Random(about["seed"])
    collection = kit.start(name)
    beam = as_object(solid([[Vector((x, y, z)) for x, z in SECTION] for y in (-HALF_LONG, HALF_LONG)]), name, collection, "wood_beam")

    def cut(shape, what):
        kit.cut(beam, as_object(shape, what, collection, "wood_beam"))

    # hewn: the long planes first, then where the chips came off
    angle, line = about["edge_in"]
    cut(scoop(upper_edge(-1, angle), [(t, d - .0005) for t, d in line]), "edge")
    for angle, line in about["edge_out"]:
        cut(scoop(upper_edge(1, angle), [(t, d - .0005) for t, d in line]), "edge")
    for angle, line in about["wane"]:
        cut(scoop(upper_edge(-1, angle), line), "wane")
    for band, line in about["belly"]:
        cut(scoop(BELLY[band], [(t, d - .0005) for t, d in line]), "belly")
    for y, run, deep, lean, cross in about["scores"]:
        cut(scoop(INNER, [(y - deep * .8, -.001), (y, deep), (y + run, -.001)], lean, cross), "score")

    # the top: eight seats, some a little hollow so that the plank does not rock; a trough between each two
    for seat, off, deep, lean in about["hollows"]:
        middle = SEATS[seat] + off
        cut(scoop(TOP, [(middle - .14, -.0005), (middle, deep), (middle + .11, -.0005)], lean, chance.uniform(-.03, .03)), "hollow")
    for k, (steep, half, deep, lean, cross) in enumerate(about["troughs"]):
        middle = -1.875 + .625 * k
        cut(scoop(TOP, [(middle - half, -.002), (middle + steep * (half - deep * .6), deep), (middle + half, -.002)], lean, cross), "trough")

    # the joints
    shoulders = [2.06 + chance.uniform(-.05, .05) for _end in (-1, 1)]
    for end, shoulder in zip((-1, 1), shoulders):
        points = [(end * 2.43, -.002), (end * (HALF_LONG - .010), JOINT_LOW), (end * 2.55, JOINT_LOW + .060)]
        cut(scoop(TOP, points[::end]), "joint trough")
        points = [(end * (shoulder - .018), -.002), (end * shoulder, LANDING), (end * 2.6, LANDING)]
        cut(scoop(INNER, points[::end], chance.uniform(-9, 9)), "landing")
        points = [(end * (shoulder + .03), -.0005), (end * (shoulder + .09), .0095), (end * 2.6, .0095)]
        cut(scoop(Face(-1, 1, (-HALF_WIDE + LANDING, HALF_HIGH)), points[::end]), "joint bevel")
        points = [(end * (HALF_LONG - .012), LANDING - .0005), (end * 2.55, LANDING + .0615)]
        cut(scoop(INNER, points[::end]), "seam")

    cut(split(TOP, about["crack"]), "crack")
    nails = [(middle + off + chance.uniform(-.02, .02), chance.uniform(-.03, .035)) for middle in SEATS for off in (-.13, .13)]
    torn = []
    for seat, off, across, one, other, wide, deep in about["scars"]:  # levered off, the plank split the wood along its nail
        k = 2 * seat + (off > 0)
        nails[k] = (nails[k][0], across)
        torn.append(nails[k])
        place = nails[k][0]
        points = [(place + one, across - .006, 0, 0), (place, across, wide, deep), (place + other * .5, across + .010, wide * .7, deep * .8), (place + other, across + .004, 0, 0)]
        cut(split(TOP, sorted(points)), "split")
    tidy(beam)

    parts = [beam]
    bpy.context.view_layer.update()
    for t, s in nails:
        parts.append(as_object(shank(beam, t, s, chance.uniform(.017, .021), chance.uniform(0, 1.5), chance.choice((-.10, .10)), .022 if (t, s) in torn else 0.0), "shank", collection, "iron"))
    for end in (-1, 1):  # half a dovetail key: narrow at the joint, wide in the wood, its edges planed off
        long, off = .25 + chance.uniform(-.015, .015), chance.uniform(-.014, .014)
        rings = []
        for x, inset, back in ((-.06, 0.0, .006), (-HALF_WIDE + LANDING - .004, 0.0, 0.0), (-HALF_WIDE + .013, .014, 0.0)):
            rings.append([Vector((x, end * y, z)) for y, z in ((2.5 - back, .058 - inset), (2.5 - back, -.026 + inset), (2.5 - long + off + inset, -.066 + inset), (2.5 - long - off + inset, .100 - inset))])
        parts.append(as_object(solid(rings), "key", collection, "wood_beam"))
        parts.append(as_object(spike(INNER, end * (2.5 - .150), .016 + chance.uniform(-.008, .008), .036, .0125, chance.uniform(.5, 1.0), deep=.013), "key spike", collection, "iron"))
        parts.append(as_object(spike(INNER, end * 2.446, .092, .031, .016, chance.uniform(.4, 1.1)), "post spike", collection, "iron"))
    if "knot" in about:  # a branch chopped off with the axe: an uneven oval along the grain, high at one end, flush at the other
        along, up, radius = about["knot"]
        ring = [(math.cos(a) * r, math.sin(a) * r * 1.7) for a, r in ((.2, .95), (1.0, 1.15), (1.9, .85), (2.9, 1.0), (3.9, 1.12), (4.7, .92), (5.5, 1.08))]
        rings = [[BELLY["mid"].at(up + radius * share * c, along + radius * share * s, deep) for c, s in ring] for share, deep in ((1.30, .006), (1.0, 0.0))]
        rings[1] = [p + BELLY["mid"].out * (.0075 + .0045 * s) for p, (c, s) in zip(rings[1], ring)]
        parts.append(as_object(solid(rings), "knot", collection, "wood_beam"))
    kit.join(parts, name)
    kit.unwrap(beam, grain="y")
    return kit.finish(name)


if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    good = [build(name) for name in names or list(VARIANTS)]
    sys.exit(0 if all(good) else 1)
