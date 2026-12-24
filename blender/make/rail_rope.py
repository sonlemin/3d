"""rail_rope: the hand rope of one section and one side, three strands laid to the right, in the photographs of a real rope: the one of
"Modular Wooden Pier" by Rico Cilliers (Poly Haven, CC0, https://polyhaven.com/a/modular_wooden_pier).

    uv run --no-project --with numpy --with pillow python <folder>/make/boards.py get           the photographs, once; it calls fibre() of this script too
    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/rail_rope.py -- rail_rope

What it does in the game: it marks the deck's edge at hip height, the dead hang their hooks on it, and it shakes when
one of them cries below it. So it has to be seen, and seen as a rope, from 4 m away by one lantern. How it is held: it
lies in the worn saddles of its section's two posts, and each post's strap or peg keeps it there (rail_post). Nothing of
the rope itself goes round a post, for the game still moves it as one stiff piece. So each end is made fast in itself, as
real ropes are: its strands are tucked back into it (back splice, Ashley 2813), bound with tarred cord turn against turn
(common whipping, Ashley 3443), and shut in an iron cap, like the ends of old hand ropes, where it lies on the post.

What old hemp has and a drawn screw lacks: each strand is a bundle of yarns that run nearly straight along the rope and only
follow the lay; the lay is tighter here and slacker there, and one strand stands out over the others for a while; the rope keeps
the bends of the coil it once lay in; yarns break where it rubs and stand off as fluff, and there it is flat, dark and greasy;
wherever the light comes from the side one sees hairs. All that is here: the big things in the form, the small ones in fibre().
One mark: a short splice (Ashley 2635), where the rope parted once and somebody married the two ends. Each strand of the one end
goes over one strand of the other and under the next, against the lay, twice to either side; its cut end still sticks out.

Both ends are the same: at y -2.5 and 2.5 the rope runs level through (0, 0). So any rope meets any other one there, also
when one of them is turned round.
Its u is the metres from the end at y -2.5, 0 to 5, at every corner of the rope: the game can bend it by that (GAME.md).
gap_rope.py and hook_line.py take skin(), meet(), measure(), wave(), ease() and near() from here.
"""
import math
import pathlib
import random
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
try:
    import bmesh
    from mathutils import Matrix, Vector
    import kit
    import shape
except ImportError:                                               # plain Python: only fibre() is wanted
    bmesh = None

LONG = 5.0           # metres
THICK = 0.040        # from the axis to a strand's back
LAY = 0.30           # one full turn of a strand
STEP = 0.0490        # between two points along a strand
BACK = ((-34.0, 0.84), (0.0, 1.0), (34.0, 0.84))  # a strand's back, across: degrees aside, share of its height
GROOVE = 0.48        # the same share for the bottom of the groove between two
HAND = -1.0          # -1: laid to the right, like most real rope and like shape.rope(); 1: to the left
SPLICE = 1.55        # where its middle is, metres from the end at y -2.5
CHAFE = (3.42, 1)    # where a strand is rubbed half through, and which one
CAP = [(.0448, .0025), (.0462, .0055), (.0452, .0560), (.0448, .0820), (.0484, .0860), (.0486, .0950), (.0436, .0985)]  # (radius, metres from the end)
BOUND, TURNS, CORD = .152, 7, .0112  # the whipping: its middle (metres from the end), how often round, metres a turn
FLAT = ((-1.0, -0.55), (-0.55, 0.5), (0.55, 0.5), (1.0, -0.55))  # sections for strand()
ROUND = ((-0.95, 0.3), (0.0, 1.0), (0.95, 0.3), (0.6, -0.8), (-0.6, -0.8))
SHARP = ((-0.9, -0.5), (0.0, 1.0), (0.9, -0.5))

# the photograph fibre() paints, work/bases/bridge_rope: u in metres along the rope, v in metres round it, from (low, once round, one lay)
METRES, SIZE = 5.5, 4096
ROWS = {"rail_rope": (0.050, 0.2513, 0.30), "gap_rope": (0.400, 0.2293, 0.36), "strand": (0.710, 0.0640, 0.30), "cord": (0.830, 0.0300, 0.034), "line": (0.900, 0.0300, 0.034)}
RIM = 0.045                                                       # so far each row goes on beyond once round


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


def skin(place, long, turned, stands, step=STEP, strands=3, back=BACK, groove=GROOVE, hollow=0.012, row=None):
    """A laid rope as one closed skin. `place(t, r, a)`: the point t metres along it, r from its axis and a radians
    round it. `turned(t)`: how far the strands have gone round there. `stands(k, t)`: how far strand k stands out, and
    by how much it has slipped aside. The grooves need only half as many points as the backs. The two cut ends are
    drawn in by `hollow` in their middle, so that they show their strands. With `row` (rail_rope, gap_rope) every corner gets
    its UV in fibre()'s photograph: the strands of the picture lie on the strands of the form, however uneven they are laid."""
    lines = [(-math.pi / strands, groove, 2)] + [(math.radians(off), share, 1) for off, share in back]
    made, rows, seen = bmesh.new(), [], {}
    many = 2 * round(long / step / 2.0)
    for k in range(strands):
        for off, share, every in lines:
            line = []
            for j in range(0, many + 1, every):
                t = long * j / many
                r, slip = stands(k, t)
                if every == 2:
                    other = stands((k - 1) % strands, t)
                    r, slip = (r + other[0]) / 2.0, (slip + other[1]) / 2.0
                line.append(made.verts.new(place(t, r * share, turned(t) + math.tau * k / strands + off + slip)))
                seen[line[-1]] = (t, k / strands + off / math.tau)
            rows.append(line)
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
        seen[middle] = (t, 0.5)
        for n, line in enumerate(rows):
            one, two = line[end], rows[(n + 1) % len(rows)][end]
            made.faces.new((one, two, middle))
            made.edges.get((one, two)).smooth = False
    if row:
        low, round_, lay = ROWS[row]
        layer = made.loops.layers.uv.new("UVMap")
        for face in made.faces:
            spots = [seen[v] for v in face.verts]
            around = [0.25 + HAND * t / lay + share for t, share in spots]
            around = [a - round(a - around[0]) if n else a for n, a in enumerate(around)]      # the shorter way round
            back_ = math.floor(sum(around) / len(around))
            for loop, (t, _share), a in zip(face.loops, spots, around):
                loop[layer].uv = (t, low + round_ * (a - back_))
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


def broken(name):
    """Where yarns have parted: (metres along, strand, degrees aside from its back, how long the end is, how far it stands off, 1 or -1: which way it points)."""
    chance = random.Random(name)
    if name == "rail_rope":
        spots = [CHAFE[0] + chance.uniform(-0.13, 0.13) for _k in range(6)] + [SPLICE + s * chance.uniform(0.20, 0.30) for s in (-1, 1)]
        spots += [chance.uniform(0.35, 4.65) for _k in range(10)]
    else:
        spots = [2.74 + 0.15 + chance.gauss(0.0, 0.75) for _k in range(16)]
    made = []
    for n, t in enumerate(spots):
        k = CHAFE[1] if name == "rail_rope" and n < 6 else chance.randrange(3)
        made.append((t, k, chance.uniform(-26.0, 26.0), chance.uniform(0.030, 0.062), chance.uniform(0.005, 0.0095), chance.choice((-1, 1))))
    return made


# ------------------------------------------------------------------------------------------------ its photographs (plain Python, outside Blender)
def fibre():
    """work/bases/bridge_rope/: the pier's rope unrolled as long as ours are, no piece of it twice, with the wear of this bridge in it."""
    import boards
    import numpy as np
    from PIL import Image, ImageDraw
    from surface import display, linear
    Image.MAX_IMAGE_PIXELS = None
    dense = SIZE / METRES
    seen = {}
    for part in ("diff", "nor_gl", "arm"):
        whole = Image.open(boards.PIER / "fine" / ("modular_wooden_pier_planks_%s_8k.jpg" % part)).convert("RGB").crop((boards.STRIP[0], 0, boards.STRIP[1], 8192))
        seen[part] = np.asarray(whole, dtype=np.float32)[::-1].transpose(1, 0, 2) / 255.0      # [round, along], 20 lays long; turned over its corner it is a mirror's rope: turned back below
    # colours: the strand that was painted darker is lifted, or a rope looks like a barber's pole
    light = np.maximum(linear(seen["diff"]).astype(np.float32).mean(-1), 1e-4)
    strand_ = np.maximum(boards.soft(light, 26), 1e-4)
    tone = light * (np.median(strand_) / strand_) ** 0.72
    hue = linear(seen["diff"]).astype(np.float32) / light[..., None]
    way = seen["nor_gl"] * 2.0 - 1.0
    deep = np.maximum(way[..., 2], 0.25)
    layers = np.stack([tone / tone.mean(), way[..., 1] / deep, -way[..., 0] / deep, hue[..., 0], hue[..., 1], hue[..., 2], seen["arm"][..., 1]], -1)
    layers = np.clip(layers, -3.0, 6.0)

    def fitted(tall, wide):                                       # the whole strip as large as it is needed, so that nothing glitters
        return np.stack([np.asarray(Image.fromarray(layers[..., c], "F").resize((wide, tall), Image.LANCZOS)) for c in range(layers.shape[-1])], -1)

    def taken(strip, around, along):                              # around: once round is 1, along: in lays
        tall, wide = strip.shape[:2]
        y, x = (around % 1.0) * tall - 0.5, (along % 20.0) / 20.0 * wide - 0.5
        y0, x0 = np.floor(y).astype(int), np.floor(x).astype(int)
        fy, fx = (y - y0)[..., None].astype(np.float32), (x - x0)[..., None].astype(np.float32)
        at = lambda i, j: strip[i % tall, j % wide]
        return (at(y0, x0) * (1 - fx) + at(y0, x0 + 1) * fx) * (1 - fy) + (at(y0 + 1, x0) * (1 - fx) + at(y0 + 1, x0 + 1) * fx) * fy

    made = {kind: np.zeros((SIZE, SIZE, 3), dtype=np.float32) for kind in ("colour", "normal", "arm")}
    done = np.zeros((SIZE, SIZE), dtype=bool)
    noise = boards.noise
    # 1.42 below: the black between strands and yarns takes that much light from a rope that has to stay pale, it is a warning sign in the game
    code = lambda text: np.float32([linear(np.float32(int(text[k:k + 2], 16) / 255.0)) for k in (1, 3, 5)])

    def lay_down(row, picture, height, colour, rough, from_, rim):
        """One row of the sheet: tone, slopes and hue of the photograph, `height` of our own on top, `colour`: its mean there."""
        slope = [picture[..., 1], picture[..., 2]]
        down, right = np.gradient(height, 1.0 / dense)
        x, y = np.clip(slope[0] - right, -1.7, 1.7), np.clip(slope[1] - down, -1.7, 1.7)
        size = np.sqrt(x * x + y * y + 1.0)
        own = picture[..., 3:6]
        own = own / np.median(own.reshape(-1, 3), 0)
        first = int(round((from_ - rim) * dense))
        there = np.s_[first:first + picture.shape[0]]
        made["colour"][there] = np.clip(colour * (0.5 + 0.5 * np.clip(own, 0.85, 1.12)) * picture[..., :1], 0.0, 0.85)
        made["normal"][there] = np.stack([x / size, y / size, 1.0 / size], -1) * 0.5 + 0.5
        made["arm"][there] = np.stack([np.ones_like(rough), np.clip(rough, 0, 1), np.zeros_like(rough)], -1)
        done[there] = True

    def flat(picture, phase, keep_light, keep_form):
        """Takes out what all lays have alike: the strands' roundness is in the form already."""
        slot = np.floor((phase / 3.0 % 1.0) * 144).astype(int) % 144      # each of the three by itself: one of them is darker and lies deeper
        count = np.maximum(np.bincount(slot.ravel(), minlength=144), 1)
        for c in (1, 2):
            mean = np.bincount(slot.ravel(), picture[..., c].ravel(), 144) / count
            picture[..., c] -= (1.0 - keep_form) * mean[slot]
        mean = np.bincount(slot.ravel(), picture[..., 0].ravel(), 144) / count
        picture[..., 0] /= np.maximum(mean[slot], 0.2) ** (1.0 - keep_light)
        groove = np.exp(-(1.0 + np.cos(math.tau * phase)) / 0.26)
        picture[..., 0] = (1.0 + (picture[..., 0] - 1.0) * 1.25) * (1.0 - 0.72 * groove)
        return picture

    def hairs(shape_, lines, seed, slant, long):
        """Fluff: fine short hairs, most of them nearly along the yarns, some across."""
        chance = random.Random(seed)
        sheet = Image.new("L", (shape_[1] * 2, shape_[0] * 2), 0)
        draw = ImageDraw.Draw(sheet)
        for _k in range(lines):
            x, y, a = chance.uniform(0, shape_[1] * 2), chance.uniform(0, shape_[0] * 2), slant + chance.gauss(0.0, 0.55)
            size, bend = chance.uniform(0.35, 1.0) * long * 2, chance.uniform(-0.5, 0.5)
            points = [(x, y)]
            for s in (0.5, 1.0):
                points.append((points[-1][0] + size * 0.5 * math.cos(a + bend * s), points[-1][1] + size * 0.5 * math.sin(a + bend * s)))
            draw.line(points, fill=chance.randrange(90, 230), width=1)
        return np.asarray(sheet.resize((shape_[1], shape_[0]), Image.BOX), dtype=np.float32) / 255.0

    def yarns(u, v, which, seed, wide=0.0100, lean=0.20):
        """The yarns a strand is made of, side by side, each with its own twist, thickness and age: (how bright, how high in metres)."""
        q = (v * math.cos(lean) - u * math.sin(lean) + 0.0030 * (noise(u * 5.0, v * 9.0 + which * 3.1, seed) - 0.5) + 0.0016 * (noise(u * 21.0, v * 30.0, seed + 1) - 0.5)) / wide + which * 0.37
        number = np.floor(q)
        part = q - number
        back = np.sqrt(np.clip(1.0 - (2.0 * part - 1.0) ** 2, 0.0, 1.0))
        own = noise(number * 7.31 + 0.5, which * 5.17 + 0.5, seed + 2)                          # one yarn is paler, another darker, from end to end
        spun = 0.5 + 0.5 * np.cos(math.tau * (u / 0.0125 + part * 0.9 + own * 3.0))
        thin = noise(u * 16.0, number * 3.7, seed + 3)
        bright = (0.12 + 1.04 * back ** 0.95) * (0.84 + 0.32 * own) * (0.95 + 0.10 * spun) * (0.88 + 0.24 * thin)
        return bright, 0.0027 * back * (0.80 + 0.40 * thin) + 0.0003 * spun * back

    for name, first in (("rail_rope", 0.4694), ("gap_rope", 3.9694)):
        low, once, lay = ROWS[name]
        tall = int(round((once + 2 * RIM) * dense))
        v, u = np.meshgrid((np.arange(tall) + 0.5) / dense - RIM, (np.arange(SIZE) + 0.5) / dense, indexing="ij")
        around, along = v / once, u / lay + first                  # `first` turns the photograph's one seam down on the rail rope, up on the gap rope
        strip = fitted(int(round(once * dense)), int(round(20 * lay * dense)))
        picture = taken(strip, -(around - first - 0.0306 - 0.25), along)
        phase = 3.0 * (around + u / lay - 0.25)                    # a whole number on each strand's back
        crown, which = np.cos(math.tau * phase), np.round(phase).astype(int) % 3
        picture = flat(picture, phase, 0.30, 0.15)
        u_ = u % METRES
        up = np.cos(math.tau * (around - 0.25))                   # 1 on top, -1 below
        rubbed = np.zeros_like(u)
        if name == "rail_rope":
            for spot, wide, much in ((0.42, 0.20, 0.7), (1.02, 0.14, 0.5), (2.35, 0.30, 0.8), (2.95, 0.12, 0.6), (3.42, 0.24, 0.9), (4.25, 0.17, 0.6), (4.62, 0.13, 0.8)):
                rubbed += much * np.exp(-((u - spot) / wide) ** 2) * (0.55 + 0.45 * up)
            ends = np.exp(-np.minimum(u, 5.0 - u).clip(0) / 0.13)
            worn, torn = np.exp(-((u - CHAFE[0]) / 0.115) ** 2) * (which == CHAFE[1]), 0.0
        else:
            middle = 2.74 + 0.15
            rubbed = 1.05 * np.exp(-((u - middle) / 1.15) ** 2) * (0.72 + 0.28 * noise(u * 5.0, around * 3.0, 4))      # every hand has gone here
            ends = np.zeros_like(u)
            worn = np.exp(-((u - middle - 0.05) / 0.16) ** 2) * (which == 2)
        rubbed = np.clip(rubbed, 0, 1)
        tone_ = picture[..., 0]
        spun, high = yarns(u, v, which, 60 if name == "rail_rope" else 70)      # the pier's rope is thin: enlarged, its yarns are a blur; they are drawn again
        tone_ = (1.0 + (tone_ - 1.0) * 0.50) * (1.0 + (spun - 1.0) * (1.0 - 0.35 * rubbed))
        picture[..., 1:3] *= 0.40
        high = high * (1.0 - 0.45 * rubbed)
        tone_ = tone_ * (1.0 - 0.30 * rubbed * (0.45 + 0.55 * crown)) * (1.0 - 0.13 * (1.0 - up) / 2)                  # greasy and dark where it rubs, darker below
        tone_ = 1.0 + (tone_ - 1.0) * (1.0 - 0.30 * rubbed)
        tone_ = tone_ * (0.87 + 0.26 * noise(u * 1.7, around * 2.0, 11)) * (0.93 + 0.14 * noise(u * 7.0, around * 3.0, 12))
        # a strand rubbed half through: pale torn yarns on its back, a dark edge where they start
        torn = np.clip(worn * 1.5 - 0.35, 0, 1) * np.clip(crown + 0.35, 0, 1)
        tone_ = tone_ * (1.0 - 0.35 * np.clip(worn * (1 - np.clip(crown + 0.4, 0, 1)), 0, 1)) * (1.0 + torn * (0.55 * (noise(u * 46.0, v * 620.0, 21) - 0.42)))
        high -= 0.0022 * torn * noise(u * 40.0, v * 520.0, 22)
        for t, k, aside, long, _off, turn in broken(name):         # and single yarns: a dark gap, its two ends pale beside it
            spot = 0.25 - t / lay + k / 3.0 + aside / 360.0
            gone = (around - spot + 0.5) % 1.0 - 0.5
            a, b = (u - t), gone * once
            lean = -0.32                                          # a yarn follows the lay, but less steeply than the strand
            s, w = a * math.cos(lean) + b * math.sin(lean), -a * math.sin(lean) + b * math.cos(lean)
            gap = np.exp(-(s / 0.016) ** 2 - (w / 0.0034) ** 2)
            tail = np.exp(-((np.abs(s) - 0.028) / 0.016) ** 2 - ((w - 0.003 * np.sign(s)) / 0.0030) ** 2)
            tone_ = tone_ * (1.0 - 0.72 * gap) * (1.0 + 0.45 * tail)
            high += 0.0016 * tail - 0.0030 * gap
        fluff = hairs(u.shape, 2000, name, -0.25, 13) * (0.55 + 0.45 * noise(u * 2.3, around * 2.0, 31))
        tone_ = tone_ * (1.0 - 0.16 * fluff) + 0.46 * fluff * (1.0 - 0.55 * rubbed)
        high += 0.0007 * fluff
        picture[..., 0] = np.clip(tone_, 0.05, 2.4)
        colour = 1.42 * code("#a8987a") * (1.0 - 0.10 * rubbed[..., None] * np.float32([0.0, 0.25, 1.0]))
        if name == "rail_rope":                                   # rust has run out of the iron caps
            rust = np.clip(ends * (0.75 + 0.7 * noise(u * 22.0, around * 6.0, 41)), 0, 0.85)[..., None]
            colour = colour * (1.0 - rust) + code("#7a563a") * rust
        lay_down(name, picture, high, colour, 0.92 - 0.22 * rubbed, low, RIM)

    # a strand by itself, along u: yarns side by side, for tucks, tails and knots
    low, wide, lay = ROWS["strand"]
    rim = 0.012
    tall = int(round((wide + 2 * rim) * dense))
    v, u = np.meshgrid((np.arange(tall) + 0.5) / dense - rim - wide / 2, (np.arange(SIZE) + 0.5) / dense, indexing="ij")
    once = ROWS["rail_rope"][1]
    lean = math.atan2(once, lay)
    strip = fitted(int(round(once * dense)), int(round(20 * lay * dense)))
    along, around = (u * math.cos(lean) + v * math.sin(lean)) / lay, (-u * math.sin(lean) + v * math.cos(lean)) / once
    picture = taken(strip, -(around - 0.0306), along)
    phase = 3.0 * (around + along)
    picture = flat(picture, phase, 0.30, 0.25)
    side = np.clip(np.abs(v) / (wide / 2), 0, 1.2)
    spun, high = yarns(u, v, np.zeros_like(u), 80, lean=0.10)
    picture[..., 0] = (1.0 + (picture[..., 0] - 1.0) * 0.5) * spun
    picture[..., 1:3] *= 0.40
    fluff = hairs(u.shape, 600, "strand", 0.0, 13)
    picture[..., 0] = np.clip(picture[..., 0] * (1.08 - 0.30 * side ** 3) + 0.38 * fluff, 0.05, 2.4)
    lay_down("strand", picture, high + 0.0006 * fluff, 1.42 * code("#ab9b7b"), np.full_like(u, 0.93), low + wide / 2 - wide / 2, rim)

    # thin cord, laid like the big rope: tarred for the rope's own whippings, pale for lashings on dark wood
    rim = 0.012
    for row, code_, rough in (("cord", "#7f6c50", 0.86), ("line", "#a59472", 0.93)):
        low, once, lay = ROWS[row]
        tall = int(round((once + 2 * rim) * dense))
        v, u = np.meshgrid((np.arange(tall) + 0.5) / dense - rim, (np.arange(SIZE) + 0.5) / dense, indexing="ij")
        strip = fitted(int(round(once * dense)), int(round(20 * lay * dense)))
        around, along = v / once, u / lay
        picture = taken(strip, -(around - 0.0306 - 0.25), along)
        phase = 3.0 * (around + along - 0.25)
        picture[..., 0] = np.clip((picture[..., 0] - 1.0) * 1.35 + 1.0, 0.12, 2.0) * (0.80 + 0.28 * np.cos(math.tau * phase)) * (0.86 + 0.28 * noise(u * 9.0, v * 0, 51))
        fluff = hairs(u.shape, 700, "cord", 0.0, 9)
        picture[..., 0] += 0.35 * fluff
        lay_down(row, picture, 0.0010 * np.cos(math.tau * phase), code(code_), np.full_like(u, rough), low, rim)

    for kind in made:
        made[kind][~done] = made[kind][done].mean(0)
    folder = boards.HERE / "bridge_rope"
    (folder / "textures").mkdir(parents=True, exist_ok=True)
    for kind, picture in made.items():
        picture = display(np.clip(picture, 0, 1)) if kind == "colour" else picture
        new = folder / "textures" / ("_new_%s.png" % kind)
        Image.fromarray((np.clip(picture[::-1], 0, 1) * 255.0 + 0.5).astype(np.uint8)).save(new)      # row 0 was v = 0
        new.replace(folder / "textures" / (kind + ".png"))
    boards.note(folder, "bridge_rope")
    print("rail_rope: work/bases/bridge_rope, %d texels to a side, %.0f texels to a metre" % (SIZE, dense))


# ------------------------------------------------------------------------------------------------ pieces of rope besides the rope itself
def hemp(collection, made, name):
    """A bmesh with UVs of ours as an object of that rope."""
    import base
    import bpy
    mesh = bpy.data.meshes.new(name)
    bmesh.ops.recalc_face_normals(made, faces=made.faces)
    made.to_mesh(mesh)
    made.free()
    mesh.materials.append(base.use("bridge_rope", METRES))
    item = bpy.data.objects.new(name, mesh)
    collection.objects.link(item)
    return item


def strand(points, wide, high, sides=ROUND, row="strand", start=0.0, tip=False, closed=False, twist=0.0):
    """A strand, a yarn or a cord along `points` [(place, which way is out, how thick there)], half as wide as `wide` and half as high as `high`; `tip`: it ends in a point.
    `closed`: a ring. u runs along it from `start`, v once round it."""
    made = bmesh.new()
    layer = made.loops.layers.uv.new("UVMap")
    low, across, _lay = ROWS[row]
    count, rings, runs = len(points), [], [start]
    edge = [0.0]
    for (x, z), (x2, z2) in zip(sides, sides[1:] + sides[:1]):
        edge.append(edge[-1] + math.hypot((x2 - x) * wide, (z2 - z) * high))
    for n, (place, out, size) in enumerate(points):
        before, after = points[(n - 1) % count][0] if closed or n else place, points[(n + 1) % count][0] if closed or n < count - 1 else place
        along = (after - before).normalized()
        side = along.cross(out).normalized()
        out = side.cross(along)
        turn = twist * n
        spun = [(x * math.cos(turn) - z * math.sin(turn), x * math.sin(turn) + z * math.cos(turn)) for x, z in sides]
        rings.append([made.verts.new(place + side * (x * wide * size) + out * (z * high * size)) for x, z in spun] if not (tip and n == count - 1) else [made.verts.new(place)])
        runs.append(runs[-1] + (points[(n + 1) % count][0] - place).length)
    v = lambda i: low + across * edge[i] / edge[-1]
    for n in range(count if closed else count - 1):
        a, b = rings[n], rings[(n + 1) % count]
        for i in range(len(sides)):
            j = (i + 1) % len(sides)
            corners = [(a[i], runs[n], i), (a[j], runs[n], i + 1), (b[j], runs[n + 1], i + 1), (b[i], runs[n + 1], i)] if len(b) > 1 else [(a[i], runs[n], i), (a[j], runs[n], i + 1), (b[0], runs[n + 1], i + 0.5)]
            face = made.faces.new([c[0] for c in corners][::-1])
            for loop in face.loops:
                _vert, run, at = next(c for c in corners if c[0] is loop.vert)
                loop[layer].uv = (run, v(int(at)) if at == int(at) else (v(int(at)) + v(int(at) + 1)) / 2)
    if not closed:
        for ring, run, last in ((rings[0], runs[0], False), (rings[-1], runs[count - 1], True)):
            if len(ring) > 1:
                face = made.faces.new(ring if last is False else ring[::-1])
                for loop in face.loops:
                    x, z = sides[ring.index(loop.vert)]
                    loop[layer].uv = (run + 0.4 * wide * z, low + across * (0.5 + 0.3 * x))
    bmesh.ops.triangulate(made, faces=made.faces)
    bmesh.ops.recalc_face_normals(made, faces=made.faces)
    return made


def whipping(place, inner, middle, turns, pitch, chance, sides=9, thick=0.0085, most=1.0, slant=0.0045, row="cord"):
    """Cord bound turn against turn round a rope, a post or whatever `place(t, r, a)` goes round. `inner`: how far from the axis it lies on it."""
    made = bmesh.new()
    layer = made.loops.layers.uv.new("UVMap")
    low, across, _lay = ROWS[row]
    rings = []
    for n in range(2 * turns + 1):
        r = inner * 0.86 if n in (0, 2 * turns) else inner + (thick * chance.uniform(0.86, 1.05) if n % 2 else thick * 0.22)
        t = middle + pitch * (n / 2.0 - turns / 2.0) + (chance.uniform(-0.10, 0.10) * pitch if n % 2 else 0.0)
        rings.append([made.verts.new(place(t + slant * math.cos(math.tau * i / sides + 0.6), min(r, most), math.tau * i / sides)) for i in range(sides)])
    once = math.tau * (inner + thick / 2)
    for n, (a, b) in enumerate(zip(rings, rings[1:])):
        for i in range(sides):
            j = (i + 1) % sides
            face = made.faces.new((a[i], a[j], b[j], b[i]))
            for loop, (x, y) in zip(face.loops, ((i, 0), (i + 1, 0), (i + 1, 1), (i, 1))):
                loop[layer].uv = ((n // 2 * 0.37 + x / sides) * once, low + across * (0.02 + 0.24 * (n % 2 + y)))
    for ring in (rings[0], rings[-1]):
        face = made.faces.new(ring)
        for loop in face.loops:
            i = ring.index(loop.vert)
            loop[layer].uv = (0.01 * math.cos(math.tau * i / sides), low + across * (0.5 + 0.3 * math.sin(math.tau * i / sides)))
    bmesh.ops.triangulate(made, faces=made.faces)
    bmesh.ops.recalc_face_normals(made, faces=made.faces)
    return made


def loose(collection, name, place, turned, stands):
    """The broken yarns of broken(): each a thin end that has sprung out of the rope and points along it."""
    items = []
    for t, k, aside, long, off, way in broken(name):
        base = turned(t) + math.tau * k / 3.0 + math.radians(aside)
        r = stands(k, t)[0] * (0.90 if abs(aside) < 15 else 0.80)
        line = []
        for share, high, thick in ((-0.12, -0.004, 1.0), (0.45, 0.55, 0.9), (1.0, 1.0, 0.0)):
            s, h = t + way * long * share, r + (off * high if high > 0 else high)
            a = base + HAND * way * share * long * 5.0
            spot = place(s, h, a)
            line.append((spot, (place(s, h + 0.01, a) - spot).normalized(), thick))
        items.append(hemp(collection, strand(line, 0.0029, 0.0024, SHARP, start=t, tip=True), "yarn"))
        kit.crisp(items[-1], 80.0)
    return items


def ironed(collection, made, name, number, turn, crease=40.0):
    """Rusty iron that is round: smooth but for its edges."""
    import boards
    item = boards.iron(collection, made, name, number, turn)
    item.data.attributes.remove(item.data.attributes["keep"])
    kit.crisp(item, crease)
    return item


# ------------------------------------------------------------------------------------------------ the rope
def build(name):
    chance = random.Random(12)
    collection = kit.start(name, reference=False)
    pace, slip = wave(chance, (2.3, 1.45, 0.92), 1.15), [wave(chance, (1.7, 1.1), math.radians(8.0)) for _k in range(3)]
    proud = [wave(chance, (1.9, 0.83, 0.47), 0.105) for _k in range(3)]
    aside, sink = wave(chance, (2.6, 1.25, 0.8), 0.0052), wave(chance, (2.1, 1.1, 0.7), 0.0036)      # the bends of its old coil

    def turned(t):
        return math.radians(90.0) + HAND * (math.tau * t / LAY + pace(t) * ease(t, LONG))

    def stands(k, t):
        calm = ease(t, LONG)
        r = THICK * (1.0 + proud[k](t) * calm * (1.0 - near(t, SPLICE, 0.22)))
        r *= 1.0 - 0.13 * near(t, CHAFE[0], 0.10) * (k == CHAFE[1]) - 0.07 * near(t, 2.35, 0.22) - 0.05 * near(t, 4.62, 0.10)      # rubbed flat
        return min(r, 0.0428), slip[k](t) * calm

    def place(t, r, a):
        calm = ease(t, LONG, 1.0)
        return Vector((aside(t) * calm + r * math.cos(a), t - LONG / 2.0, (sink(t) - 0.0035) * calm + r * math.sin(a)))

    inside = 0.010                                                # it ends inside its caps
    body = lambda t, r, a: place(inside + t * (LONG - 2 * inside) / LONG, r, a)
    rope = hemp(collection, skin(body, LONG, turned, stands, back=((-34.0, 0.82), (0.0, 1.0), (34.0, 0.82)), groove=0.42, row=name), name)
    for loop, uv in zip(rope.data.loops, rope.data.uv_layers[0].data):
        uv.uv = (rope.data.vertices[loop.vertex_index].co.y + LONG / 2.0, uv.uv[1])
    meet(rope, 1)
    parts = [rope]

    def add(made, what, crease=75.0):
        parts.append(hemp(collection, made, what))
        kit.crisp(parts[-1], crease)

    def lie(turns, wide, high, sides):
        """A piece of a strand on the rope's back. `turns`: (metres along, r from the axis, radians round, how thick there)."""
        line = [(place(t, r, a), (place(t, r + 0.01, a) - place(t, r, a)).normalized(), size) for t, r, a, size in turns]
        return strand(line, wide, high, sides, start=turns[0][0])

    for side in (-1, 1):  # the splice: two tucks to either side, three strands each, the outer ones thinner
        for off, size in ((0.048, 1.0), (0.142, 0.86)):
            for k in range(3):
                t = SPLICE + side * off + chance.uniform(-0.009, 0.009)
                half, base, lean = 0.047 * size, turned(t) + math.tau * k / 3.0, HAND * math.radians(17.0)
                add(lie([(t + half * s, r, base - lean * s, thick) for s, r, thick in ((-1.0, 0.024, 0.7), (-0.42, 0.0385, 1.0), (0.42, 0.0385, 1.0), (1.0, 0.024, 0.7))],
                        0.0205 * size, 0.0115 * size, FLAT), "tuck")
        for k in range(3):  # the cut ends: they come up out of a groove behind the last tuck and lie on the rope
            t = SPLICE + side * (0.196 + chance.uniform(-0.012, 0.012))
            base = turned(t) + math.tau * (k + 0.5) / 3.0
            long, lean = 0.044 + chance.uniform(-0.010, 0.008), side * HAND * chance.uniform(0.15, 0.40)
            add(lie([(t, 0.021, base, 0.9), (t + side * long * 0.45, 0.0375, base + lean * 0.5, 1.0), (t + side * long, 0.0415, base + lean, 0.80)], 0.0110, 0.0062, ROUND), "end")

    for end, way in ((0.0, 1.0), (LONG, -1.0)):  # made fast: the whipping, the strand's end that was tucked back under it, the cap
        add(whipping(place, THICK * 0.975, end + way * BOUND, TURNS, CORD, chance, most=0.0492, thick=0.0078), "cord", 60.0)
        base = math.radians(150.0 if way > 0.0 else 30.0)  # toward the deck and a little up: there one sees it
        add(lie([(end + way * s, r, base + 0.10 * way * n, thick) for n, (s, r, thick) in enumerate(((.196, .034, .9), (.232, .0400, 1.0), (.280, .0420, 1.0), (.300, .0415, .75)))], 0.0135, 0.0080, ROUND), "tail")
        for n in range(4):                                        # it has come apart into its yarns
            a, long = base + 0.10 * way * 3 + (n - 1.5) * 0.17, chance.uniform(0.030, 0.052)
            line = [(end + way * (.294 + long * s), r, a + (n - 1.5) * 0.12 * s, 1.0 - s) for s, r in ((0.0, .0405), (0.5, .0440 + 0.0012 * (n % 2)), (1.0, .0438 + 0.0030 * (n % 2)))]
            spots = [(place(t, r, x), (place(t, r + 0.01, x) - place(t, r, x)).normalized(), max(size, 0.55)) for t, r, x, size in line]
            add(strand(spots, 0.0036, 0.0030, SHARP, start=line[0][0], tip=True), "yarn end", 80.0)
        turn = Matrix.Translation((0.0, -way * LONG / 2.0, 0.0)) @ Matrix.Rotation(math.radians(-90.0 * way), 4, "X")
        parts.append(ironed(collection, shape.lathe(CAP, 10, start=0.5), "cap", 1 if way > 0 else 2, turn))
    parts += loose(collection, name, place, turned, stands)

    kit.join(parts, name)
    return kit.finish(name) if "--quick" not in sys.argv else kit.export(name) and kit.check(name)


if __name__ == "__main__" and sys.argv[1:] == ["fibre"]:
    fibre()
elif __name__ == "__main__" and "--" in sys.argv:
    good = [build(name) for name in sys.argv[sys.argv.index("--") + 1:] if not name.startswith("--")]
    sys.exit(0 if all(good) else 1)
