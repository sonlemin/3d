"""landing: the paving behind the gate, the one safe place.

    blender --background --factory-startup --python-exit-code 1 --python blender/make/landing.py -- landing

What it does in the game: the warden sets out from here and comes back here, by the gate's lamp. How it is held
together: eighteen slabs lie side by side, none tied to another. Below their rims they run into each other a little, so
every joint is a real groove. What feet did to it is in the forms alone, 1 cm high in all. A trodden way winds from the
gate to the bridge, 8 mm deep; in it the joints are worn nearly flush, and where everyone steps off onto the first plank
the edge is trodden round. On one side of a slab the wear has a rim, on the other it runs out. What nobody treads on
still stands high. Slab f has cracked; l, q and i have settled.

It lies on the pier's top, which must be between -1 mm and 0: then every surface lies above it, and only in the joints
that nobody treads on, 1 cm down, the dark stone shows as a line. (The gray pier ends at 0, town_pier's bed at -0.5 mm.)
"""
import pathlib
import random
import sys

import bmesh
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import kit
import masonry
import shape

SEED = 4
HIGH, TROD = (0.0086, 0.0099), 0.0014  # the surface, where nobody treads and where all do
JOINT, WORN = -0.0035, 0.0004          # the bottom of the joints there
# From above, the bridge at the top, the gate at the bottom.
PLAN = """
aaaaaabbbbbbccccdddd
aaaaaabbbbbbccccdddd
aaaaaabbbbbbccccdddd
aaaaaabbbbbbcccceeee
fffffffgggggcccceeee
fffffffggggghhhheeee
fffffffggggghhhheeee
iiiijjjggggghhhheeee
iiiijjjkkkkkklllllmm
iiiijjjkkkkkklllllmm
iiiijjjkkkkkklllllmm
iiiijjjkkkkkknnnnnnn
oooooopppppppnnnnnnn
oooooopppppppnnnnnnn
oooooopppppppqqqqrrr
oooooopppppppqqqqrrr
"""
# The trodden way from the gate to the bridge: y, the x of its middle, half its width.
WAY = [(-2.2, 0.16, 0.47), (-1.1, 0.02, 0.42), (-0.2, -0.13, 0.40), (0.6, -0.16, 0.37), (1.3, -0.27, 0.35), (2.2, -0.16, 0.33)]
CRACK = ("f", 0.60, [(0.05, 0.36), (-0.02, 0.66)], 0.54)  # slab, where it starts above, two turns, where it ends below
SETTLED = {"l": 0.0048, "q": 0.0060, "i": 0.0055}  # the height of their surface


def between(points, y, k):
    """The k-th value at y of a line through points sorted by their first value."""
    for a, b in zip(points, points[1:]):
        if y <= b[0] or b is points[-1]:
            return a[k] + (b[k] - a[k]) * (y - a[0]) / (b[0] - a[0])


def inward(corners, off):
    """A polygon (counter-clockwise) with each side moved inward by its own share of `off`."""
    out, count = [], len(corners)
    for i in range(count):
        a, b, c = corners[i - 1], corners[i], corners[(i + 1) % count]
        u, v = (b - a).normalized(), (c - b).normalized()
        p, q = a + Vector((-u.y, u.x)) * off[i - 1], b + Vector((-v.y, v.x)) * off[i]
        cross = u.x * v.y - u.y * v.x
        out.append(q if abs(cross) < 0.02 else p + u * (((q.x - p.x) * v.y - (q.y - p.y) * v.x) / cross))
    return out


class Slab:
    """One slab. corners: counter-clockwise; kinds: what each side is: joint, crack, edge, or lip (toward the bridge).
    count: its number, by which its foot and its outer sides keep out of its neighbours' planes."""

    def __init__(self, corners, kinds, chance, high, count):
        self.corners, self.kinds, self.chance, self.high, some = corners, kinds, chance, high, chance.uniform
        self.back, self.bottom = 0.0008 + 0.0005 * (count * 7 % 11), -0.0415 - 0.0004 * count
        self.over = 0.0012 + self.back  # so far its foot reaches over the middle of the joint, under its neighbour
        self.trod = TROD + 0.0001 * (count * 5 % 7 - 3)
        low, top = min(p.y for p in corners), max(p.y for p in corners)
        self.way = []  # (y, left outside, left inside, right inside, right outside): each slab has worn in its own way
        soft = chance.choice((0, 1))
        for y in (low - 0.1, low + (top - low) * some(0.35, 0.65), top + 0.1):
            x, half = between(WAY, y, 1), between(WAY, y, 2)
            left, right = x - half + some(-0.045, 0.045), x + half + some(-0.045, 0.045)
            runs = [some(0.070, 0.140) if side == soft else some(0.011, 0.017) for side in (0, 1)]
            self.way.append((y, left - runs[0], left, right, right + runs[1]))

    def wear(self, p):
        """0 where nobody treads, 1 on the trodden way."""
        lo, li, ri, ro = (between(self.way, p.y, k) for k in (1, 2, 3, 4))
        return max(0.0, min(1.0, (p.x - lo) / (li - lo), (ro - p.x) / (ro - ri)))

    def surface(self, p):
        return self.high + (self.trod - self.high) * self.wear(p)

    def floor(self, p):
        """The bottom of a joint near p: the same for both its slabs, but at least a hair under this one's surface."""
        aside = abs(p.x - between(WAY, p.y, 1)) - between(WAY, p.y, 2)
        return min(JOINT + (WORN - JOINT) * max(0.0, min(1.0, 1.0 - aside / 0.10)), self.surface(p) - 0.0008)

    def loops(self):
        """The slab's foot, as (point, height), and the rim of its surface."""
        some, foot, rim, count = self.chance.uniform, [], [], len(self.corners)
        wide = [{"joint": some(0.011, 0.016), "crack": 0.006}.get(kind, self.back + 0.010) for kind in self.kinds]
        outer = inward(self.corners, [{"joint": -self.over, "crack": -0.001}.get(kind, self.back) for kind in self.kinds])
        inner = inward(self.corners, wide)
        for i, kind in enumerate(self.kinds):
            a, b, c, d = outer[i], outer[(i + 1) % count], inner[i], inner[(i + 1) % count]
            long, way = (d - c).length, (d - c).normalized()
            into = Vector((-way.y, way.x))
            open_side = kind in ("edge", "lip")
            low = lambda p, more=0.0: -0.021 if open_side else self.floor(p) - (self.surface(p) - self.floor(p)) * self.over / (wide[i] + more)
            worn = lambda share: self.wear(c.lerp(d, share))
            broken = lambda: way * min(some(0.012, 0.075), 0.2 * long)  # every corner is broken a little, but not at a crack
            foot.append((a, low(c)))
            rim.append(c if "crack" in (kind, self.kinds[i - 1]) else c + broken())
            spots = []  # (share, how far the foot stands back, how much deeper it lies, how far the rim stands back)
            if kind == "lip":  # the edge toward the bridge, trodden round
                round_off = lambda share: sum(worn(share + step) for step in (-0.05, 0.0, 0.05)) / 3.0
                for share in [k / 9.0 for k in range(1, 9)]:
                    if max(round_off(share + step) for step in (-1 / 9.0, 0.0, 1 / 9.0)) > 0.0:
                        spots.append((share, 0.030 * round_off(share), 0.015 * round_off(share), some(0.060, 0.078) * round_off(share)))
            elif kind != "crack" and long > 0.3:  # no side is quite straight, and here and there a piece is off it
                parts = 3 + int(long > 1.0)
                spots = [((k + some(-0.28, 0.28)) / parts, 0.0, 0.0, some(0.018, 0.050) if some(0.0, 1.0) < 0.35 else some(-0.003, 0.005)) for k in range(1, parts)]
            if not open_side:  # where the way crosses a joint, its bottom goes down
                spots += [(k / 60.0, 0.0, 0.0, None) for k in range(1, 60) if (worn(k / 60.0) > 0.0) != (worn((k + 1) / 60.0) > 0.0) or (worn(k / 60.0) < 1.0) != (worn((k - 1) / 60.0) < 1.0)]
            for share, back, deeper, rim_back in sorted(spots, key=lambda spot: spot[0]):
                foot.append((a.lerp(b, share) + into * back, low(c.lerp(d, share), rim_back or 0.0) - deeper))
                if rim_back is not None:
                    rim.append(c.lerp(d, share) + into * rim_back)
            if "crack" not in (kind, self.kinds[(i + 1) % count]):
                rim.append(d - broken())
        return foot, rim

    def solid(self):
        foot, rim = self.loops()
        points, edges = [p for p, _low in foot] + rim, [(len(foot) + i, len(foot) + (i + 1) % len(rim)) for i in range(len(rim))]
        for k in (1, 2, 3, 4):
            edges += [(len(points) + i, len(points) + i + 1) for i in range(len(self.way) - 1)]
            points += [Vector((spot[k], spot[0])) for spot in self.way]
        flat, _edges, faces, _verts, _lines, mine = delaunay_2d_cdt(points, edges, [list(range(len(foot)))], 1, 1e-5)
        slab = bmesh.new()
        made = [slab.verts.new((p.x, p.y, self.height(p, foot))) for p in flat]
        for face, of in zip(faces, mine):
            if of:  # the way's lines run on beyond the slab; what lies there is not its own
                slab.faces.new([made[i] for i in face])
        for v in [v for v in slab.verts if not v.link_faces]:
            slab.verts.remove(v)
        # By hand, not by extrude_edge_only: that one gives the sides in another order each time the script runs.
        after = {e.link_loops[0].vert: e.link_loops[0].link_loop_next.vert for e in slab.edges if e.is_boundary}
        round_it = [next(iter(after))]
        while after[round_it[-1]] is not round_it[0]:
            round_it.append(after[round_it[-1]])
        under = [slab.verts.new((v.co.x, v.co.y, self.bottom)) for v in round_it]
        for i in range(len(under)):
            slab.faces.new((round_it[i], round_it[i - 1], under[i - 1], under[i]))
        slab.faces.new(under[::-1])
        bmesh.ops.triangulate(slab, faces=slab.faces)
        bmesh.ops.recalc_face_normals(slab, faces=slab.faces)
        return slab

    def height(self, p, foot):
        for (a, low_a), (b, low_b) in zip(foot, foot[1:] + foot[:1]):
            along = max(0.0, min(1.0, (p - a).dot(b - a) / max((b - a).length_squared, 1e-12)))
            if (a.lerp(b, along) - p).length < 2e-5:
                return low_a + (low_b - low_a) * along
        return self.surface(p)


def slabs():
    """Every slab as (name, solid)."""
    chance = lambda key: random.Random("%d %s" % (SEED, key))
    plan = masonry.Wall(PLAN, [-2.5 + 0.25 * k for k in range(21)], [2.0 - 0.25 * k for k in range(17)], ((0, 0, 0), (1, 0, 0), (0, 0, 1)), chance("plan"), sway=0.075, heave=0.055)
    for count, (name, place) in enumerate(plan.stones.items()):
        r0, r1, c0, c1 = place
        a, b, c, d = (plan.corner(*at).to_2d() for at in ((r1, c0), (r1, c1), (r0, c1), (r0, c0)))
        kinds = [("lip" if side == "up" else "edge") if side in plan.bare(*place) else "joint" for side in ("down", "right", "up", "left")]
        high = SETTLED.get(name) or chance(name).uniform(*HIGH)
        if name == CRACK[0]:
            start, end = d.lerp(c, CRACK[1]), a.lerp(b, CRACK[3])
            above, below = (start.lerp(end, down) + (b - a).normalized() * aside for aside, down in CRACK[2])
            yield name + " left", Slab([a, end, below, above, start, d], [kinds[0], "crack", "crack", "crack", kinds[2], kinds[3]], chance(name), high, count).solid()
            yield name + " right", Slab([end, b, c, start, above, below], kinds[:3] + ["crack"] * 3, chance(name), high - 0.0015, len(plan.stones)).solid()
        else:
            yield name, Slab([a, b, c, d], kinds, chance(name), high, count).solid()


def build(name):
    collection = kit.start(name, reference=False)
    parts = [shape.put(collection, solid, "slab", "stone_landing") for _name, solid in slabs()]
    parts.append(shape.put(collection, masonry.core((-2.485, -1.985, -0.0495), (2.485, 1.965, -0.0200)), "bed", "stone_landing"))
    whole = kit.join(parts, name)
    kit.unwrap(whole, grain="x")
    return whole


if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    good = True
    for name in names or ["landing"]:
        build(name)
        good = kit.finish(name) and good
    sys.exit(0 if good else 1)
