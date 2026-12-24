"""gate: the arch between the bridge and the town, the goal of all the dead and the first thing a new player sees.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/gate.py -- gate

What it does in the game: it frames the town, and its lamp, which can never be shut or moved, lights the landing and
section 6. How it is held: by weight alone, like the two piers of the bridge. Each post is laid of single stones, by
turns one that goes right through and two beside or behind each other, so that no joint stands over another. On the
impost lies the springer, one stone as wide as the post: its slanting bed takes the push of the arch and sends it down.
The slabs and boulders on the shoulders press on it, so that the push does not topple the posts.

The arch is flat in the middle and round at the sides, the way cart gates are, so that a loaded cart passes under it. It
hides none of the town's windows from anywhere on the bridge; a plain round arch did (look_home.py -- seen).

What time did to it: the hubs of carts ground a furrow into both posts, their wheels the guard stones at the foot, their
loads broke the arch's lower edge. One stone of the arch has slipped; two oak wedges hold it. Its doors are long gone:
their iron hooks are left on the bridge's side, one of them broken off, and the holes for the bar in the posts' inner
sides. (The leaves lay against the stone from the bridge's side: who pushed from there pushed them shut.)

The lamp hangs 0.3 m before the stone and lights the front at a very low angle: a face that leans 5 degrees more toward it
is twice as bright. So no two neighbours lean the same way. A hole stays bright inside, for no light here throws a shadow;
the bar's holes are cut with a roof that slopes down to their back, and that roof is what one sees, and it is dark.

Local axes: y looks at the bridge, z 0 is the ground, the opening goes from x -2.5 to 2.5.
"""
import math
import pathlib
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import kit
import shape
from masonry import split_off

SEED = 11
HALF, POST, DEEP = 2.5, 0.6, 0.3           # half the opening; how wide a post is; from its middle to its front
SPRING, CROWN, TIGHT = 2.30, 3.25, 0.60    # where the arch begins, its highest point, the radius of its round sides
WIDE = ((HALF - TIGHT) ** 2 + (CROWN - SPRING) ** 2 - TIGHT ** 2) / (2.0 * (CROWN - SPRING - TIGHT))  # the radius of its flat middle
TURN = math.atan((HALF - TIGHT) / (WIDE - CROWN + SPRING))  # where the one goes over into the other
LAMP = Vector((0.0, 0.6, 3.0))
OUT, UP = Vector((0.0, 1.0, 0.0)), Vector((0.0, 0.0, 1.0))

# The posts, one course after the other from the ground: its height, then how it is laid. "one": a stone that goes right
# through; "beside", w: two next to each other, the one at the opening w wide; "behind", d: two, the front one d deep.
COURSES = {
    1: [(.37, "one"), (.24, "beside", .24), (.30, "behind", .37), (.20, "beside", .39), (.34, "one"), (.23, "behind", .25), (.38, "beside", .33)],
    -1: [(.31, "beside", .40), (.35, "one"), (.21, "behind", .22), (.32, "beside", .22), (.25, "behind", .38), (.36, "one"), (.26, "beside", .35)],
}
# Where the joints of the arch run, from the keystone to the springer: metres from the crown, below and above.
JOINTS = {1: [(.190, .285), (.590, .625), (.950, .955), (1.370, 1.390), (1.730, 1.715), (2.130, 2.120), (2.500, 2.500)],
          -1: [(.190, .285), (.545, .600), (.985, 1.010), (1.330, 1.325), (1.775, 1.790), (2.105, 2.090), (2.520, 2.520)]}
SLIPPED = (-1, 2)  # the arch's stone that came down a little: which side, the how manieth from the keystone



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


def ring(s, out=0.0):
    """The place (x, z) on the arch `s` metres from its crown, along its lower edge, and `out` metres above that edge."""
    side, s = math.copysign(1.0, s), abs(s)
    if s <= WIDE * TURN:
        (x, z), radius, angle = (0.0, CROWN - WIDE), WIDE, s / WIDE
    else:
        (x, z), radius, angle = (HALF - TIGHT, SPRING), TIGHT, TURN + (s - WIDE * TURN) / TIGHT
    return Vector((side * (x + (radius + out) * math.sin(angle)), z + (radius + out) * math.cos(angle)))


def struck(stone, blows):
    """A solid after some flat blows: each (the way the new face looks, how far it goes in from the outermost point)."""
    bmesh.ops.dissolve_limit(stone, angle_limit=math.radians(0.2), verts=stone.verts, edges=stone.edges)
    for look, deep in blows:
        look = Vector(look).normalized()
        point = look * (max(v.co.dot(look) for v in stone.verts) - deep)
        found = bmesh.ops.bisect_plane(stone, geom=stone.verts[:] + stone.edges[:] + stone.faces[:], dist=1e-5, plane_co=point, plane_no=look, clear_outer=True)
        rim = [e for e in found["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        if rim:
            bmesh.ops.edgeloop_fill(stone, edges=rim)
    bmesh.ops.dissolve_degenerate(stone, edges=stone.edges, dist=0.001)
    stone.normal_update()
    bmesh.ops.triangulate(stone, faces=stone.faces)
    bmesh.ops.recalc_face_normals(stone, faces=stone.faces)
    return stone


def cut_stone(planes, blows=()):
    """The convex stone inside all `planes`, each (the way it looks, a point of it), after some flat blows."""
    raw = split_off(planes)
    ways = [Vector(look).normalized() for look, _deep in blows]
    planes = planes + [(look, look * (max(v.co.dot(look) for v in raw.verts) - deep)) for look, (_look, deep) in zip(ways, blows)]
    raw.free()
    return split_off(planes)


def outline(line):
    """(x, z) points as one sees them from the bridge, all the same way round."""
    line = [Vector(p) for p in line]
    return line if sum(a.x * b.y - b.x * a.y for a, b in zip(line, line[1:] + line[:1])) > 0.0 else line[::-1]


def dressed(line, back, front, chance, blows=(), bite=(0.008, 0.030), tilt=0.07):
    """A stone with a convex outline. Its front leans its own way, and each of its edges is broken by another width; the
    back, which nobody sees, is plain."""
    line = outline(line)
    middle, lean = sum(line, Vector((0.0, 0.0))) / len(line), Vector((chance.uniform(-tilt, tilt), chance.uniform(-tilt, tilt)))
    back += chance.uniform(-.018, .018)
    planes = [(-OUT, (0, back, 0)), ((-lean.x, 1.0, -lean.y), (middle.x, front, middle.y))]
    for a, b in zip(line, line[1:] + line[:1]):
        away = Vector((b.y - a.y, 0.0, a.x - b.x)).normalized()
        planes.append((away, (a.x, 0, a.y)))
        rim = Vector((a.x, 0, a.y)) - away * chance.uniform(*bite)
        rim.y = front + (Vector((rim.x, rim.z)) - middle).dot(lean)
        planes.append((away + OUT * chance.uniform(.7, 1.3), rim))
    return cut_stone(planes, list(blows))


def hollow(line, back, front, bite):
    """The same for a stone with a hollow side: every edge broken by `bite`."""
    line = outline(line)
    rim = inward(line, [bite] * len(line))
    return shape.solid([[Vector((p.x, y, p.y)) for p in ring_] for ring_, y in ((line, back), (line, front - bite), (rim, front))])


class Gate:
    def __init__(self, name):
        self.collection, self.chance = kit.start(name), random.Random(SEED)
        self.parts, self.lamp, self.count = [], [], 0

    def add(self, solid, called, material="stone_gate", grain="x", to=None, move=None):
        item = shape.put(self.collection, solid, called, material)
        kit.unwrap(item, grain)
        if move is not None:
            item.data.transform(move)
        (self.parts if to is None else to).append(item)
        return item

    def carve(self, tool, stones, most=0.3):
        """Cuts what `tool()` makes out of each of the stones it reaches."""
        for stone in stones:
            low, high = kit._bounds([stone])
            cutter = shape.put(self.collection, tool(), "tool", "stone_gate", Matrix.Translation(Vector((math.copysign(.0013, low[0]), .0009, .0003)) * (stones.index(stone) % 7)))
            near, far = kit._bounds([cutter])
            if not ((low < far - 0.004).all() and (high > near + 0.004).all()):
                bpy.data.objects.remove(cutter, do_unlink=True)
                continue
            try:
                kit.cut(stone, cutter, most)
            except RuntimeError as trouble:  # it only passes by this one
                if "took 0.0 %" not in str(trouble) and "took -0.0 %" not in str(trouble):
                    raise

    # ---------------------------------------------------------------------------------------- the posts

    def block(self, side, across, along, up, foot=False):
        """A stone of a post: `across` metres from the opening, `along` y, `up` z. The lamp hangs high, so a joint is dark
        only where it looks down: each stone is undercut at its lower edge and keeps its upper one."""
        some, sign, luck = self.chance.uniform, lambda: self.chance.choice((-1.0, 1.0)), self.chance.random
        self.count += 1
        lap, fifth = lambda: .0015 + .0005 * (self.count * 5 % 13), .0005 * (self.count % 8)  # hidden sides reach into the neighbour, never two in one plane
        inner, front, outer = across[0] == 0.0, along[1] == DEEP, across[1] == POST
        a, b = across[0] + (some(.020, .036) if inner else -lap()), across[1] - (.006 + .0013 * (self.count * 3 % 17) if outer else -lap())
        c, d = along[0] + (.0012 * (self.count * 7 % 17) if along[0] == -DEEP else -lap()), along[1] - (some(.008, .034) if front else -lap())
        x, into = sorted((side * (HALF + a), side * (HALF + b))), Vector((-side, 0.0, 0.0))
        faces = [into] * inner + [OUT] * front + [-into] * outer
        blows = [(way + way.cross(UP) * some(-.05, .05) + UP * some(-.045, .045), 0.0) for way in faces]
        blows += [(way * some(.50, .66) - UP * .8, some(.020, .038)) for way in faces]
        blows += [(way * .7 + UP * some(.5, .9), some(.004, .013)) for way in faces]
        if inner and front:  # the corner, and low down what every wheel did to it
            blows.append((into + OUT * some(.8, 1.2), some(.050, .080) if foot else some(.008, .032)))
        if front:
            blows.append((OUT - into, some(.010, .030)))
            blows += [(OUT + into, .008)] * (not inner)
        if inner and along[0] != -DEEP:
            blows.append((into * .7 - OUT * .7, some(.014, .026)))
        for way in faces:  # a corner gone, now and then two
            blows += [(way + way.cross(UP) * sign() * some(.35, .75) + UP * sign() * some(.3, .7), some(.028, .062)) for _k in range(2) if luck() < .55]
        low, high = (x[0], c, up[0] - lap() if up[0] else fifth), (x[1], d, up[1] + lap())
        planes = [(-axis, low) for axis in Matrix.Identity(3)] + [(axis, high) for axis in Matrix.Identity(3)]
        return self.add(cut_stone(planes, blows), "block")

    def post(self, side):
        z, stones = 0.0, []
        for high, way, *cut in COURSES[side]:
            up = (z, z + high)
            if way == "one":
                stones.append(self.block(side, (0.0, POST), (-DEEP, DEEP), up, z < .9))
            elif way == "beside":
                stones += [self.block(side, across, (-DEEP, DEEP), up, z < .9) for across in ((0.0, cut[0]), (cut[0], POST))]
            else:
                stones += [self.block(side, (0.0, POST), along, up, z < .9) for along in ((-DEEP, DEEP - cut[0]), (DEEP - cut[0], DEEP))]
            z += high
        x = sorted((side * (HALF + .055), side * (HALF + POST - .055)))
        for low, high in ((.03, 1.10), (1.40, z + .03)):  # no light through the joints
            self.add(shape.prism([(x[0], -.24), (x[1], -.24), (x[1], .235), (x[0], .235)], low, high), "core")
        self.wear(side, stones)
        x = sorted((side * HALF, side * (HALF + POST)))
        planes = [(way, p) for p, ways in (((x[0], -DEEP, z), ((-1, .02, 0), (.01, -1, 0), (0, 0, -1))), ((x[1], DEEP, SPRING), ((1, .01, 0), (.012 * side, 1, .01), (0, 0, 1)))) for way in ways]
        self.add(cut_stone(planes, [((-side, 0, -1.0), .066), ((0, 1.0, -.9), .058), ((-side, 0, .8), .012), ((0, 1.0, .9), .016), ((-side * .8, 1.0, .5 * side), .034), ((-side, .7, -.6), .075)]), "impost")
        return stones

    def pins(self, side):
        """Small flat stones driven into the joints so that nothing rocks, as in the piers of the bridge."""
        z, some = 0.0, self.chance.uniform
        for k, (high, *_way) in enumerate(COURSES[side]):
            z += high
            for face, at in ((0, some(-.16, .20)), (1, some(.10, .50)))[:2 if k % 2 else 1]:
                wide, tall = some(.035, .065), some(.011, .019)
                if face:  # in the front
                    low, up = (side * (HALF + at) - wide, .20, z - tall), (side * (HALF + at) + wide, some(.284, .296), z + tall)
                else:
                    x = sorted((side * (HALF + some(.006, .014)), side * (HALF + .10)))
                    low, up = (x[0], at - wide, z - tall), (x[1], at + wide, z + tall)
                self.add(shape.hewn(low, up, self.chance, edge=(.004, .010), lean=(5.0, 5.0, 5.0), corners=.6), "pin stone")

    def wear(self, side, stones):
        """What the carts did to a post, and the hole for the bar of its door."""
        hub = shape.Face((side * (HALF + .024), 0, .762), (-side, 0, 0), (0, 0, 1))
        self.carve(lambda: hub.scoop([(-.105, -.001), (-.052, .030), (-.010, .044), (.034, .038), (.082, -.001)], 1.6 * side, .012, .5), stones)
        low, high = (1.155, 1.340) if side > 0 else (1.150, 1.325)
        line = [(side * 2.40, low), (side * 2.775, low), (side * 2.775, low + .03), (side * 2.515, high), (side * 2.40, high)]
        self.carve(lambda: shape.prism(line, .055, .215, "y"), stones, .4)

    def guard(self, side):
        """A stub of stone at the foot that keeps the hubs off the post. It leans back; wheels have worn its inner side."""
        some, rings = self.chance.uniform, []
        for z, wide, deep, back in ((0.0, .222, .192, .0), (.15, .216, .186, .008), (.33, .186, .160, .030), (.47, .140, .118, .062), (.53, .070, .060, .090)):
            turn = [math.tau * (k + some(-.10, .10)) / 9.0 for k in range(9)]
            rings.append([Vector((side * (HALF + .262) + side * back * .5 + wide * math.cos(a) * some(.93, 1.05), .448 - back + deep * math.sin(a) * some(.93, 1.05), z * (1.0 if side > 0 else .90))) for a in turn])
        worn = [((-side, .42, .10), .040), ((-side * .9, .45, .55), .036), ((-side * .3, .9, .9), .050), ((side * .8, .8, .1), .022)]
        self.add(struck(shape.solid(rings), worn), "guard stone")

    # ----------------------------------------------------------------------------------------- the arch

    def springer(self, side):
        """The first stone of the arch, as wide as the post. The next ones lean on its slanting bed."""
        low, high = JOINTS[side][-1]
        end = WIDE * TURN + TIGHT * (math.pi / 2.0 - TURN)
        top, outer = ring(side * high, .395), side * (HALF + POST)
        line = [ring(side * end, .004), ring(side * (low * .45 + end * .55), .006), ring(side * low), top, Vector((outer - side * .006, top.y - .02)), Vector((outer, SPRING - .002))]
        self.add(struck(hollow(line, -.262, .274, .018), [((side * .9, .8, .5), .045), ((side * .05, 1.0, .07), .030), ((-side * .5, 1.0, -.5), .030)]), "springer")
        return top

    def arch(self, side):
        some, joints = self.chance.uniform, JOINTS[side]
        for k, (near, far) in enumerate(zip(joints, joints[1:])):
            slip = .048 if (side, k) == SLIPPED else 0.0
            deep, edge = some(.355, .392), some(-.004, .016) - slip
            a, b, c, d = near[0], far[0], far[1] + .0015, near[1] - .0015
            groove, tip = some(.014, .030), some(-.010, .010)
            line = [ring(side * (a - .0015), edge + groove), ring(side * (a + .8 * groove), edge + tip), ring(side * (b - .7 * groove), edge - tip), ring(side * (b + .0015), edge + groove),
                    ring(side * c, deep - slip + some(-.02, .02)), ring(side * d, deep - slip + some(-.02, .02))]
            blows = [((side * some(-.9, .9), some(1.6, 2.6), self.chance.choice((-1, 1)) * some(.5, 1.0)), some(.016, .040))] if self.chance.random() < .75 and k < len(joints) - 2 else []
            if k in (3, 4, 5):  # what stood out of a load scraped here
                blows.append(((-side * some(.1, .5), .9, -1.0), some(.030, .055)))
            blows += [((side * some(-.35, .35), some(-.5, .3), -1.0), some(.012, .026))] if k % 2 else []
            self.add(dressed(line, -.258, some(.232, .262) - slip * .5, self.chance, blows), "arch stone")

    def keystone(self):
        """The last stone set. It is a real wedge, stands out before the others, and the lamp's arm goes through it."""
        low, high = JOINTS[1][0]
        line = [ring(-low - .002, -.040), ring(low + .002, -.044), ring(high + .002, .435), ring(-high - .002, .447)]
        self.add(dressed(line, -.27, .292, self.chance, [((.8, 1.0, -.7), .035), ((-.9, 1.0, .9), .030)], (.016, .026), .012), "keystone")

    def shoulder(self, side, top):
        """What lies on the springer: filling behind the arch, a slab that sheds the rain, and a boulder's weight."""
        some, outer = self.chance.uniform, HALF + POST
        bed, split = 3.235 if side > 0 else 3.215, some(2.77, 2.83)
        self.add(dressed([(side * 2.30, bed), (side * 2.24, bed - .06), (side * (abs(top.x) + .004), top.y + .004), (side * split, top.y - .002), (side * split, bed)], -.25, .238, self.chance), "filling")
        self.add(dressed([(side * (split + .002), bed), (side * (split + .002), top.y - .004), (side * (outer - .012), top.y - .022), (side * (outer - .02), bed)], -.25, .256, self.chance), "filling")
        x = sorted((side * 2.20, side * outer))
        slab = shape.hewn((x[0], -DEEP, bed - .012), (x[1], DEEP, bed + .125), self.chance, edge=(.012, .035), lean=(3.0, 2.0, 2.2), corners=.6)
        self.add(struck(slab, [((side * .20, .12, 1.0), .030), ((-side * .5, 1.0, .6), .04)]), "slab")
        x, high = sorted((side * 2.50, side * 3.045)), 3.655 if side > 0 else 3.590
        boulder = shape.hewn((x[0], -.25, bed + .085), (x[1], .235, high), self.chance, edge=(.04, .08), lean=(6.0, 5.0, 4.0), corners=1.0)
        self.add(struck(boulder, [((side * .5, .8, .9), .075), ((-side * 1.0, .5, .6), .06), ((side * .9, .3, -.2), .03)]), "boulder")
        if side < 0:  # a smaller one, wedged beside it
            self.add(shape.hewn((-2.46, -.13, bed + .09), (-2.25, .15, bed + .235), self.chance, edge=(.02, .045), lean=(7, 6, 5), corners=1.0), "boulder")

    def wedges(self):
        """Two oak wedges in the joints of the stone that slipped."""
        side, k = SLIPPED
        for (low, high), up, long in ((JOINTS[side][k], .13, .075), (JOINTS[side][k + 1], .19, .060)):
            a, b = ring(side * low), ring(side * high, .38)
            place, way = a.lerp(b, up / .38), (b - a).normalized()
            across = Vector((-way.y, way.x))
            rings = []
            for y, thick, high_ in ((.12, .004, .040), (.255, .017, .046), (.255 + long, .024, .050)):
                rings.append([Vector((place.x + across.x * t * thick + way.x * u * high_, y, place.y + across.y * t * thick + way.y * u * high_)) for t, u in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
            self.add(struck(shape.solid(rings), [((.3, 1.0, .5), .012)]), "wedge", "wood_beam", "y")

    # ------------------------------------------------------------------------------------- iron and wood

    def hook(self, side, z, broken=False, tilt=0.0):
        """What a door hung on: a square bar let into the stone with lead, and an upright pin."""
        x = side * (HALF + .125)
        self.add(shape.Face((x, .290, z), OUT, UP).cone(0, 0, .072, .050, .035, -.012, sides=7, turn=.3 * z), "lead", "iron")
        rings = [(.17, .028, .025), (.300, .027, .024), (.352 if broken else .402, .025, .022)]
        bar = [[Vector((x + a * w, y + (.014 * a - .009 * b if broken and y > .32 else 0.0), z + b * h)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, h in rings]
        self.add(shape.solid(bar), "bar", "iron", "y")
        if not broken:
            pin = shape.lathe([(.026, -.045), (.033, -.032), (.033, .027), (.0245, .035), (.0225, .165), (.0130, .182)], 8)
            self.add(pin, "pin", "iron", "z", move=shape.at(x, .398, z, (0, tilt, 0)))

    def cramp(self, a, b, y):
        """An iron over a joint, from (x, z) to (x, z): a bar with split ends that are let into the stone."""
        a, b = Vector(a), Vector(b)
        way, rings = (b - a).normalized(), []
        side = Vector((-way.y, way.x))
        for share, out, half in ((-.03, -.05, .024), (.0, .014, .032), (.16, .013, .014), (.84, .012, .014), (1.0, .014, .034), (1.03, -.05, .024)):
            p = a.lerp(b, share)
            rings.append([Vector((p.x + side.x * half * s, y + out - t, p.y + side.y * half * s)) for s, t in ((-1, 0), (1, 0), (1, .024), (-1, .024))])
        self.add(shape.solid(rings), "cramp", "iron")

    def tether(self, x, z):
        """A ring on a post, where animals waited until the bridge was free."""
        self.add(shape.Face((x, .285, z), OUT, UP).cone(0, 0, .030, .020, .035, -.034, sides=4, turn=.2), "eye", "iron")
        path = [Vector((x + .078 * math.sin(a), .3065 + .0100 * math.cos(a), z - .070 + .084 * math.cos(a))) for a in (math.tau * k / 14.0 for k in range(14))]
        self.add(shape.tube(path, .0115, 6, closed=True), "tether", "iron")
        kit.crisp(self.parts[-1], 50.0)

    def bracket(self):
        """The lamp's arm: an oak beam right through the keystone, a crooked knee under it, an iron hook through both."""
        line = [(-.295, 3.404), (.31, 3.398), (.655, 3.402), (.742, 3.452), (.738, 3.494), (.62, 3.512), (.30, 3.520), (-.295, 3.526)]
        self.add(struck(shape.prism(line, -.045, .045, "x"), [((1, 0, -1), .012), ((-1, 0, -1), .015), ((1, 0, 1), .010), ((-1, 0, 1), .008)]), "arm", "wood_beam", "y")
        path, rings = [(.275, 3.215), (.335, 3.258), (.420, 3.330), (.500, 3.412)], []
        for k, (y, z) in enumerate(path):
            one, two = path[max(k - 1, 0)], path[min(k + 1, 3)]
            way = Vector((two[0] - one[0], two[1] - one[1])).normalized()
            half, e = (.033, .029, .026, .030)[k], .010
            rings.append([Vector((x, y - way.y * t, z + way.x * t)) for x, t in ((-.028 + e, -half), (.028 - e, -half), (.028, -half + e), (.028, half), (-.028, half), (-.028, -half + e))])
        self.add(shape.solid(rings), "knee", "wood_beam", "y")
        for y, z in ((.448, 3.442), (.345, 3.262)):
            for side in (-1, 1):
                self.add(shape.Face((side * (.045 if z > 3.4 else .028), y, z), (side, 0, 0), UP).cone(0, 0, .0135, .0110, .012, -.0075, sides=6, turn=y), "peg", "wood_beam")
        self.add(shape.band(shape.outline(.0455, .0625, .006), .008, .288, .322, "y"), "collar", "iron", "y", move=Matrix.Translation((0, 0, 3.460)))
        self.add(shape.prism(shape.outline(.030, .030, .007), 3.505, 3.518), "washer", "iron", move=Matrix.Translation((0, LAMP.y, 0)))
        self.add(shape.lathe([(.013, 3.514), (.014, 3.528), (.007, 3.534)], 6), "head", "iron", move=Matrix.Translation((0, LAMP.y, 0)))
        path = shape.smooth([(0, LAMP.y, 3.415), (0, LAMP.y, 3.352), (0, LAMP.y + .022, 3.322), (0, LAMP.y + .020, 3.288), (0, LAMP.y - .004, 3.274), (0, LAMP.y - .026, 3.290), (0, LAMP.y - .030, 3.310)], .020)
        self.add(shape.tube(path, [.0085] * (len(path) - 2) + [.0065, .0035], 6), "hook", "iron", "z")
        kit.crisp(self.parts[-1], 50.0)

    def make_lamp(self):
        """A small house of iron with lit panes of horn, so that it burns as one warm window on every side."""
        low, high, half = 2.838, 3.104, .078
        add = lambda solid, called, material="iron", grain="x", move=None: self.add(solid, called, material, grain, self.lamp, Matrix.Translation((LAMP.x, LAMP.y, 0.0)) @ (move or Matrix()))
        add(shape.prism(shape.outline(half, half), low - .001, high + .004), "panes", "flame", "z")
        add(shape.lathe([(0.0, 2.770), (.014, 2.775), (.019, 2.787), (.012, 2.796), (.034, 2.804), (.046, 2.822), (.046, 2.842)], 8), "cup")
        add(shape.band(shape.outline(.081, .081), .038, 2.814, 2.832), "floor")
        add(shape.band(shape.outline(.082, .082), .021, 2.829, low + .010), "sill")
        for turn in (0, 90):
            add(shape.prism(shape.outline(.094, .0075), 2.8165 + turn * 2e-5, 2.8295 + turn * 2e-5), "strap", move=Matrix.Rotation(math.radians(turn), 4, "Z"))
        add(shape.prism(shape.outline(.104, .104, .008), high - .008, high + .012), "head")
        for a in (-1, 1):
            for b in (-1, 1):
                add(shape.hewn((-.0115, -.0115, low), (.0115, .0115, high), self.chance, edge=(.002, .004), lean=.3), "post", "iron", "z", shape.at(a * .0905, b * .0905))
        for turn in (0, 90, 180, 270):
            side = Matrix.Rotation(math.radians(turn), 4, "Z")
            add(shape.prism([(-.0055, low), (.0055, low), (.0045, high), (-.0045, high)], .074, .090, "y"), "bar", "iron", "z", side)
            z = low + (high - low) * .56 + turn * 8e-6
            add(shape.prism([(-.084, z - .0055), (.084, z - .0045), (.084, z + .0055), (-.084, z + .0045)], .075, .088, "y"), "bar", "iron", "x", side)
        root = math.sqrt(2.0)
        roof = [(.150, 3.108), (.149, 3.116), (.098, 3.150), (.103, 3.146), (.102, 3.153), (.052, 3.186), (.047, 3.186), (.047, 3.206), (.066, 3.203), (.065, 3.210), (.020, 3.232), (.010, 3.246)]
        add(shape.lathe([(r * root, z) for r, z in roof], 4, start=.5), "roof")
        loop = [(.0245 * math.cos(a), 0.0, 3.2625 + .0245 * math.sin(a)) for a in (math.tau * k / 12 for k in range(12))]
        add(shape.tube([Vector(p) for p in loop], .0052, 6, closed=True), "ring")
        kit.crisp(self.lamp[-1], 50.0)
        for z in (2.885, 3.058):  # one side is a door
            add(shape.hewn((-.012, .100, z - .010), (.012, .107, z + .010), self.chance, edge=(.001, .003), lean=1.0), "hinge", move=shape.at(-.0905))
        add(shape.hewn((-.006, .098, 2.955), (.006, .118, 2.970), self.chance, edge=(.001, .003), lean=1.0), "latch", move=shape.at(.0905))


def build(name="gate"):
    gate = Gate(name)
    for side in (1, -1):
        gate.post(side)
        gate.pins(side)
        gate.guard(side)
        top = gate.springer(side)
        gate.arch(side)
        gate.shoulder(side, top)
        gate.cramp((side * 2.86, 2.16), (side * 2.89, 2.44), .284)
        a, b = ring(side * (JOINTS[side][-1][0] + .10), .24), ring(side * (JOINTS[side][-1][0] - .13), .22)
        gate.cramp(a, b, .262)
    gate.keystone()
    gate.wedges()
    for side, z, broken, tilt in ((1, .50, False, 2.0), (1, 1.90, False, -3.0), (-1, .47, False, -14.0), (-1, 1.86, True, 0.0)):
        gate.hook(side, z, broken, tilt)
    gate.tether(-2.915, 1.13)
    gate.bracket()
    gate.make_lamp()
    for item in gate.parts:
        if item.name.startswith("block"):
            shape.tidy(item)
            kit.unwrap(item, "x")
    whole, lamp = kit.join(gate.parts, name), kit.join(gate.lamp, "lamp")
    lamp.data.transform(Matrix.Translation(-LAMP))
    lamp.location = LAMP
    return whole


if __name__ == "__main__":
    if "--" not in sys.argv:
        sys.argv.append("--")  # else kit.pictures draws in a second Blender
    build()
    sys.exit(0 if kit.finish("gate") else 1)
