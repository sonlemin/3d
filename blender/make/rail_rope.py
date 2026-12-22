"""rail_rope: the hand rope of one section and one side.

    blender --background --factory-startup --python-exit-code 1 --python blender/make/rail_rope.py -- rail_rope

What it does in the game: it marks the deck's edge at hip height, the dead hang their hooks on it, and it shakes when
one of them cries below it. So it has to be seen, and seen as a rope, from 4 m away by one lantern. How it is held: it
lies in the worn saddles of its section's two posts, and each post's strap or peg keeps it there (rail_post). Nothing of
the rope itself goes round a post, for the game still moves it as one stiff piece. So each end is made fast in itself:
turned back, bound with cord in front of the post, and shut in an iron cap where it lies on the post. One sees where a
section's rope begins and ends, also when the next one is gone.

Three strands in one skin: smooth over each strand's back, a hard edge only down in the groove between two, so that ink
gets one line for each groove and none across a strand. A rope that is dead straight and evenly laid looks like a pipe,
so the lay is tighter here and slacker there, and each strand stands out a little more or less along its way. One mark:
a short splice, where the rope parted once and somebody married the two ends. Each strand of the one end goes over one
strand of the other and under the next, against the lay, twice to either side; its cut end still sticks out.

Both ends are the same: at y -2.5 and 2.5 the rope runs level through (0, 0). So any rope meets any other one there, also
when one of them is turned round.
Its u is the metres from the end at y -2.5, 0 to 5, at every corner: the game can bend it by that (GAME.md).
gap_rope.py and hook_line.py take skin(), meet(), measure(), wave(), ease() and near() from here.
"""
import math
import pathlib
import random
import sys

import bmesh
from mathutils import Matrix, Vector

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
import kit
import shape

LONG = 5.0           # metres
THICK = 0.040        # from the axis to a strand's back
LAY = 0.30           # one full turn of a strand
STEP = 0.0427        # between two points along a strand
BACK = ((-34.0, 0.84), (0.0, 1.0), (34.0, 0.84))  # a strand's back, across: degrees aside, share of its height
GROOVE = 0.48        # the same share for the bottom of the groove between two
HAND = -1.0          # -1: laid to the right, like most real rope and like shape.rope(); 1: to the left
SPLICE = 1.55        # where its middle is, metres from the end at y -2.5
CAP = [(.0452, .0030), (.0466, .0060), (.0458, .0560), (.0452, .0840), (.0492, .0880), (.0494, .0960), (.0440, .0990)]  # (radius, metres from the end)
BOUND, TURNS, CORD = .158, 5, .0185  # the binding: its middle (metres from the end), how often round, metres a turn
FLAT = ((-1.0, -0.55), (-0.55, 0.5), (0.55, 0.5), (1.0, -0.55))  # sections for bar()
ROUND = ((-0.95, 0.3), (0.0, 1.0), (0.95, 0.3), (0.6, -0.8), (-0.6, -0.8))


def wave(chance, longs, size):
    """An uneven run of numbers along a rope: a few slow waves, `longs` metres long, together at most `size`."""
    parts = [(math.tau / one, chance.uniform(0.0, math.tau)) for one in longs]
    return lambda t: size * sum(math.sin(pace * t + start) for pace, start in parts) / len(parts)


def ease(t, long, over=0.40):
    """0 at both ends and 1 more than `over` metres away from them, without a kink."""
    share = min(1.0, max(0.0, min(t, long - t) / over))
    return share * share * (3.0 - 2.0 * share)


def near(t, middle, half):
    """1 at `middle`, gone about two times `half` away from it."""
    return math.exp(-((t - middle) / half) ** 2)


def skin(place, long, turned, stands, step=STEP, strands=3, back=BACK, groove=GROOVE, hollow=0.012):
    """A laid rope as one closed skin. `place(t, r, a)`: the point t metres along it, r from its axis and a radians
    round it. `turned(t)`: how far the strands have gone round there. `stands(k, t)`: how far strand k stands out, and
    by how much it has slipped aside. The grooves need only half as many points as the backs. The two cut ends are
    drawn in by `hollow` in their middle, so that they show their strands."""
    lines = [(-math.pi / strands, groove, 2)] + [(math.radians(off), share, 1) for off, share in back]
    made, rows = bmesh.new(), []
    many = 2 * round(long / step / 2.0)
    for k in range(strands):
        for off, share, every in lines:
            row = []
            for j in range(0, many + 1, every):
                t = long * j / many
                r, slip = stands(k, t)
                if every == 2:
                    other = stands((k - 1) % strands, t)
                    r, slip = (r + other[0]) / 2.0, (slip + other[1]) / 2.0
                row.append(made.verts.new(place(t, r * share, turned(t) + math.tau * k / strands + off + slip)))
            rows.append(row)
    for n, a in enumerate(rows):  # a strip between each two rows, always across the shorter way
        b, i, j = rows[(n + 1) % len(rows)], 0, 0
        while i < len(a) - 1 or j < len(b) - 1:
            if j == len(b) - 1 or (i < len(a) - 1 and (a[i + 1].co - b[j].co).length <= (a[i].co - b[j + 1].co).length):
                made.faces.new((a[i], a[i + 1], b[j]))
                i += 1
            else:
                made.faces.new((a[i], b[j + 1], b[j]))
                j += 1
    for face in made.faces:
        face.smooth = True
    for k in range(strands):
        for one, two in zip(rows[len(lines) * k], rows[len(lines) * k][1:]):
            made.edges.get((one, two)).smooth = False
    for end, t in ((0, hollow), (-1, long - hollow)):
        middle = made.verts.new(place(t, 0.0, 0.0))
        for n, row in enumerate(rows):
            one, two = row[end], rows[(n + 1) % len(rows)][end]
            made.faces.new((one, two, middle))
            made.edges.get((one, two)).smooth = False
    return made


def meet(item, axis):
    """Gives the two ends of a skin the shading they would have if the rope ran on, the same at both: else a line shows
    where one piece ends and the next begins. `axis`: 1 for a rope along y, 2 along z."""
    mesh, others = item.data, [i for i in range(3) if i != axis]
    shades = [corner.vector.copy() for corner in mesh.corner_normals]
    levels = min(v.co[axis] for v in mesh.vertices), max(v.co[axis] for v in mesh.vertices)
    ends = ({}, {})  # for both, by point: [(its normal, the corners that have it)]; one on a back, two down in a groove
    for face in mesh.polygons:
        for loop in face.loop_indices if face.use_smooth else ():
            spot = mesh.loops[loop].vertex_index
            for end, level in zip(ends, levels):
                if abs(mesh.vertices[spot].co[axis] - level) < 1e-5:
                    same = [loops for shade, loops in end.setdefault(spot, []) if shade.dot(shades[loop]) > 0.9999]
                    if same:
                        same[0].append(loop)
                    else:
                        end[spot].append((shades[loop].copy(), [loop]))

    def across(spot):
        return Vector([mesh.vertices[spot].co[i] for i in others])

    for spot, kinds in ends[0].items():
        twin = min(ends[1], key=lambda other: (across(other) - across(spot)).length)
        for shade, loops in kinds:
            other, there = max(ends[1][twin], key=lambda kind: kind[0].dot(shade))
            for loop in loops + there:
                shades[loop] = (shade + other).normalized()
    mesh.normals_split_custom_set(shades)


def measure(item, axis):
    """u of every corner: its metres from the rope's low end. kit.unwrap() leaves out the faces that look along the rope
    (cut ends, the ends of strands): there its u runs across, and a rope bent by u would tear."""
    kit.unwrap(item, grain="xyz"[axis])
    mesh, low = item.data, round(min(v.co[axis] for v in item.data.vertices), 1)
    for corner, uv in zip(mesh.loops, mesh.uv_layers[0].data):
        uv.uv = (mesh.vertices[corner.vertex_index].co[axis] - low, uv.uv[1])


def bar(place, turns, wide, high, sides=FLAT):
    """A piece of a strand on the rope's back. `turns`: (metres along, r from the axis, radians round, how thick there),
    end to end; `wide` and `high`: half its width and half its height; `sides`: its section, in those."""
    middle, rings = [place(t, r, a) for t, r, a, _size in turns], []
    for n, (t, r, a, size) in enumerate(turns):
        out = (place(t, r + 0.01, a) - middle[n]).normalized()
        way = (middle[min(n + 1, len(turns) - 1)] - middle[max(n - 1, 0)]).normalized()
        side = way.cross(out).normalized()
        out = side.cross(way)
        rings.append([middle[n] + side * (x * wide * size) + out * (z * high * size) for x, z in sides])
    return shape.solid(rings)


def build(name):
    chance = random.Random(12)
    collection = kit.start(name)
    pace, slip = wave(chance, (2.3, 1.45, 0.92), 0.85), [wave(chance, (1.7, 1.1), math.radians(7.0)) for _k in range(3)]
    proud = [wave(chance, (1.9, 0.83), 0.075) for _k in range(3)]
    aside, sink = wave(chance, (2.9, 1.3), 0.003), wave(chance, (2.1, 1.2), 0.002)

    def turned(t):
        return math.radians(90.0) + HAND * (math.tau * t / LAY + pace(t) * ease(t, LONG))

    def stands(k, t):
        calm = ease(t, LONG)
        return THICK * (1.0 + proud[k](t) * calm * (1.0 - near(t, SPLICE, 0.22))), slip[k](t) * calm

    def place(t, r, a):
        calm = ease(t, LONG, 1.0)
        return Vector((aside(t) * calm + r * math.cos(a), (t - LONG / 2.0) * 0.996, (sink(t) - 0.003) * calm + r * math.sin(a)))  # it ends inside its caps

    rope = shape.put(collection, skin(place, LONG, turned, stands), name, "rope")
    meet(rope, 1)
    parts = [rope]

    def add(piece, what):
        parts.append(shape.put(collection, piece, what, "rope"))
        kit.crisp(parts[-1], 75.0)

    for side in (-1, 1):  # the splice: two tucks to either side, three strands each, the outer ones thinner
        for off, size in ((0.048, 1.0), (0.142, 0.86)):
            for k in range(3):
                t = SPLICE + side * off + chance.uniform(-0.007, 0.007)
                half, base, lean = 0.047 * size, turned(t) + math.tau * k / 3.0, HAND * math.radians(17.0)
                add(bar(place, [(t + half * s, r, base - lean * s, thick) for s, r, thick in ((-1.0, 0.024, 0.7), (-0.42, 0.0385, 1.0), (0.42, 0.0385, 1.0), (1.0, 0.024, 0.7))],
                        0.0205 * size, 0.0115 * size), "tuck")
        for k in range(3):  # the cut ends: they come up out of a groove behind the last tuck and lie on the rope
            t = SPLICE + side * (0.196 + chance.uniform(-0.012, 0.012))
            base = turned(t) + math.tau * (k + 0.5) / 3.0
            long, lean = 0.044 + chance.uniform(-0.010, 0.008), side * HAND * chance.uniform(0.15, 0.40)
            add(bar(place, [(t, 0.026, base, 0.9), (t + side * long * 0.45, 0.0375, base + lean * 0.5, 1.0), (t + side * long, 0.0415, base + lean, 0.80)],
                    0.0110, 0.0062, ROUND), "end")

    for end, way in ((0.0, 1.0), (LONG, -1.0)):  # made fast: the binding, the turned-back end under it, the cap
        rings, inner = [], THICK * 0.985
        for n in range(2 * TURNS + 1):
            r = inner * 0.86 if n in (0, 2 * TURNS) else inner + (chance.uniform(0.0068, 0.0080) if n % 2 else 0.0010)
            t = end + way * (BOUND + CORD * (n / 2.0 - TURNS / 2.0)) + (chance.uniform(-0.0012, 0.0012) if n % 2 else 0.0)
            rings.append([place(t + 0.0045 * math.cos(math.tau * i / 9.0 + 0.6), min(r, 0.0485), math.tau * i / 9.0) for i in range(9)])
        add(shape.solid(rings), "cord")
        kit.crisp(parts[-1], 45.0)
        base = math.radians(150.0 if way > 0.0 else 30.0)  # toward the deck and a little up: there one sees it
        add(bar(place, [(end + way * s, r, base + 0.10 * way * n, thick) for n, (s, r, thick) in enumerate(((.200, .034, .9), (.236, .0400, 1.0), (.288, .0425, 1.05), (.322, .0420, .8)))], 0.0150, 0.0070, ROUND), "tail")
        turn = Matrix.Translation((0.0, -way * LONG / 2.0, 0.0)) @ Matrix.Rotation(math.radians(-90.0 * way), 4, "X")
        parts.append(shape.put(collection, shape.lathe(CAP, 10, start=0.5), "cap", "iron", turn))
        kit.crisp(parts[-1], 40.0)

    kit.join(parts, name)
    measure(rope, 1)
    return kit.finish(name)


if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    good = [build(name) for name in names or ["rail_rope"]]
    sys.exit(0 if all(good) else 1)
