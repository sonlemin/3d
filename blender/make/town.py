"""town: home. Twelve warm windows, and round them the shape of a whole small town.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/town.py -- town

What it does in the game: its windows are the score. Twelve are lit at dusk, and the game darkens them one after the other,
in the order of their numbers. So each can be seen whole from the bridge (look_home.py -- seen), and they are counted at a
glance: four houses, three windows in each, one in the gable above two. 01 to 03 are the high house on the left, seen from
the bridge, 04 to 06 the high one on the right, 07 to 09 and 10 to 12 the two near ones between them, which the gate frames.

At night a house is what its windows light. A small warm lamp has to stand before each of them (BEFORE, and `lamps` in
look_home.py); what lies within its reach is built, the rest is only an outline. Four houses, four ways to build them:
- near left: rough stone and plaster below, timbers and plaster in the gable; a door with a step, a bench; where the
  plaster fell off, the stones show;
- near right: upright boards, its upper floor stands out on beam ends, its top is hipped; a shed full of split wood;
- high left: plaster between posts, a gallery with bars before the windows' light, a beam to haul sacks up by;
- high right: lying logs, a wide roof held down by poles and stones, a ladder hung on its wall.
The windows sit deep. Their frames are cut slanting on the inside, so that they shine; the bars before the pane are black.
The eaves stand out far, and their undersides take the light from below.

Round them stand twelve houses where nobody is awake (DARK), as few triangles as their roofs need. No light but the windows
is part of the model, and nothing on it can be read: no sign, no clock, no tower.

Local axes: y looks at the bridge, z 0 is the floor of the near houses, x > 0 is on the left when one looks from the bridge.
"""
import heapq
import math
import pathlib
import random
import sys

import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import kit
import shape

SEED = 7
MOST = 15800                 # triangles; what the houses leave over goes to finer()
BEFORE, REACH = 0.6, 4.5     # the small warm lamp that has to stand before each lit window: how far before it, how far it reaches
SHADE = 0.35                 # so far off, in metres, things shade each other in the finish
OUT, UP = Vector((0.0, 1.0, 0.0)), Vector((0.0, 0.0, 1.0))


def mix(a, b, share):
    return a + (b - a) * share


class Town:
    def __init__(self, name):
        self.collection, self.chance = kit.start(name), random.Random(SEED)
        self.parts, self.windows, self.place = [], [], Matrix()

    def stand(self, x=0.0, y=0.0, z=0.0, turn=0.0, lean=0.0):
        """What is built from here on stands there, turned by `turn` degrees; `lean`: how far it leans to +x, metres for each metre up."""
        crooked = Matrix.Identity(4)
        crooked[0][2] = lean
        self.place = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ crooked

    def add(self, solid, material, grain="x", move=None, keep=True):
        """One piece. Its UVs are made before it is moved, so that they run along its own grain."""
        item = shape.put(self.collection, solid, material, material)
        kit.unwrap(item, grain)
        item.data.transform(self.place if move is None else self.place @ move)
        if keep:
            self.parts.append(item)
        return item

    # ------------------------------------------------------------------------------------- wood

    def timber(self, a, b, wide, thick, material="wood_board", out=OUT, edge=0.0, rough=0.005):
        """A piece of wood from a to b. `wide` across, `thick` along `out`, the way its face looks; `edge`: how far its two
        front arrises are taken off. No corner is quite where it should be."""
        a, b, some = Vector(a), Vector(b), lambda: self.chance.uniform(-rough, rough)
        way = (b - a).normalized()
        out = (Vector(out) - way * way.dot(out)).normalized()
        w, t = wide / 2.0, thick / 2.0
        line = [(-w, -t), (w, -t), (w, t - edge), (w - edge, t), (edge - w, t), (-w, t - edge)] if edge else [(-w, -t), (w, -t), (w, t), (-w, t)]
        rings = [[Vector((x + some(), y + some(), z + some())) for y, z in line] for x in (0.0, (b - a).length)]
        move = Matrix((way, out.cross(way), out)).transposed().to_4x4()
        move.translation = a
        return self.add(shape.solid(rings), material, "x", move)

    def plate(self, points, back, front, material, grain="z", rough=0.004):
        """A flat piece of the wall with the outline `points`, (x, z)."""
        some = lambda: self.chance.uniform(-rough, rough)
        rings = [[Vector((x + some(), y + some(), z + some())) for x, z in points] for y in (back, front)]
        return self.add(shape.solid(rings), material, grain)

    # ------------------------------------------------------------------------------------- houses

    def body(self, x, y, base, eave, ridge, material="town_dark", sag=0.10, hip=None):
        """What is behind boards and shingles. Its gable looks at the bridge. x: the walls and the ridge between them;
        y: front and back; hip: the height at which the gable's top bends back under a small roof of its own."""
        (left, top, right), rings, base = x, [], base - .0011 * (len(self.parts) % 60)  # no two stand on one plane
        for share in (0.0, 0.25 if hip else 0.0001, 0.6, 1.0):
            deep, high = mix(y[0], y[1], share), ridge - sag * 4.0 * share * (1.0 - share)
            low, half = high, 0.02
            if hip and share == 0.0:
                low, half = hip, (ridge - hip) / (ridge - eave)
            rings.append([Vector((left, deep, base)), Vector((left, deep, eave)), Vector((mix(top, left, half), deep, low)), Vector((mix(top, right, half), deep, low)), Vector((right, deep, eave)), Vector((right, deep, base))])
        return self.add(shape.solid(rings if hip else [rings[0]] + rings[2:]), material, "y")

    def slope(self, high, low, courses, split, material="town_roof", lap=0.10, start=None, rough=0.03):
        """Shingles on one slope: courses that lie on each other like scales. high, low: functions, a share of the way back
        to a point of the ridge and of the eave; start(v): where a course begins, v 0 at the ridge."""
        some = self.chance.uniform
        out = (high(1.0) - high(0.0)).cross(low(0.0) - high(0.0)).normalized()
        out = out if out.z > 0.0 else -out
        for k in range(courses):
            v1 = 1.0 - k / courses
            v0 = max(0.0, v1 - 1.0 / courses - lap)
            first = 0.0 if start is None else start((v0 + v1) / 2.0)
            if first > 0.96:
                continue
            step = ((k * 5) % 7 - 3) * 0.006 / (high(1.0) - high(0.0)).length  # so no two ends lie in one plane
            cuts = [first + step] + sorted(mix(first, 1.0, (i + some(-0.3, 0.3)) / split) for i in range(1, split)) + [1.0 + step]
            long = (high(1.0) - high(0.0)).length
            for a, b in zip(cuts, cuts[1:]):
                a, b, down, ring = a + some(0.002, 0.004) / long, b - some(0.002, 0.004) / long, some(-rough, rough) / (high(0) - low(0)).length, []
                for v, bottom, top in ((v0 + some(0.0, 0.01), some(0.0, 0.01), some(0.03, 0.045)), (v1 + down, 0.045 + some(0, 0.02), 0.105 + some(-0.02, 0.025))):
                    ring.append([mix(high(u), low(u), v) + out * lift for u, lift in ((a, bottom), (b, bottom), (b, top), (a, top))])
                self.add(shape.solid(ring), material)

    def roof(self, x, y, eave, ridge, over=(0.28, 0.40, 0.25), courses=6, split=2, sag=0.10, hip=None):
        """Both slopes, and the ridge's boards. over: how far they stand out beyond the walls, the front and the back."""
        left, top, right = x
        front, back = y[0] + over[1], y[1] - over[2]
        droop = lambda u: sag * 4.0 * u * (1.0 - u)
        ridge_at = lambda u: Vector((top, mix(front, back, u), ridge - droop(u) + 0.03))
        start = None
        if hip:
            start = lambda v: max(0.0, (ridge + (eave - ridge) * v - hip) / (ridge - hip)) * 0.25
        for wall in (left, right):
            steep, out = (ridge - eave) / abs(wall - top), math.copysign(over[0], wall - top)
            low_at = lambda u, wall=wall, steep=steep, out=out: Vector((wall + out, mix(front, back, u), eave - steep * abs(out) - droop(u) * 0.4 + 0.03))
            self.slope(ridge_at, low_at, courses, split, start=start)
        if hip:  # the small roof over the gable's cut-off top
            share, back_to = (hip - eave) / (ridge - eave), mix(front, back, .25)
            wide = [mix(wall + math.copysign(over[0] * .4, wall - top), top, share) for wall in (left, right)]
            self.slope(lambda u: Vector((top + mix(-.05, .05, u), back_to, ridge + .03)), lambda u: Vector((mix(*wide, u), front + .04, hip - .02)), 3, 1)
        cuts = [0.0 if not hip else 0.2, 0.5, 1.0]
        for a, b in zip(cuts, cuts[1:]):
            lift = UP * self.chance.uniform(0.05, 0.075)
            ends = ridge_at(a) + lift + OUT * (0.10 if a == 0.0 else 0.0), ridge_at(b) + lift
            self.timber(*ends, 0.24, 0.15, "town_roof", UP, rough=0.02)

    def chimney(self, x, y, base, top, wide=0.6, deep=0.55, rows=3, material="stone_gate"):
        """Stones, a slab on four feet, so that the snow stays out and the smoke comes out."""
        some = self.chance.uniform
        for k in range(rows):
            low, high = mix(base, top, k / rows), mix(base, top, (k + 1) / rows)
            w, d = wide / 2.0 + some(-0.03, 0.03), deep / 2.0 + some(-0.03, 0.03)
            self.add(shape.solid([[Vector((x + a * w + some(-.02, .02), y + b * d, z)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z in (low - .02, high)]), material)
        w, d = wide / 2.0, deep / 2.0
        self.add(shape.prism([(x - w - .06, y - d - .06), (x + w + .08, y - d - .05), (x + w + .06, y + d + .07), (x - w - .07, y + d + .05)], top - .03, top + .07), material)
        for a in (-1, 1):
            self.add(shape.prism([(x + a * w * .7 - .07, y - d * .9), (x + a * w * .7 + .07, y - d * .9), (x + a * w * .7 + .06, y + d * .9), (x + a * w * .7 - .06, y + d * .9)], top + .05, top + .25), material)
        self.add(shape.solid([[Vector((x + a * (w + .12) + some(-.03, .03), y + b * (d + .1), z + a * tilt)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, tilt in ((top + .235, .02), (top + .33, .05))]), material)

    def dormer(self, side, x, y, base, high, top, wide=1.1, deep=1.5):
        """A small gable on the roof's slope to that side (-1 or 1), `x` out from the ridge, looking away from it."""
        walls, stand = (-wide / 2.0, 0.0, wide / 2.0), self.place
        self.place = stand @ Matrix.Translation((side * x, y, 0.0)) @ Matrix.Rotation(math.radians(-90.0 * side), 4, "Z")
        self.body(walls, (0.0, -deep), base, high, top, sag=0.0)
        self.roof(walls, (0.0, -deep), high, top, (0.16, 0.18, 0.0), 2, 1, 0.0)
        self.place = stand

    # ------------------------------------------------------------------------------------- windows

    def window(self, x, z, wide, high, wall, material="wood_beam", bars=(1, 2)):
        """A lit pane, deep in the wall. Its frame is cut slanting, so that the light falls on it."""
        w, h, some = wide / 2.0, high / 2.0, self.chance.uniform
        pane = self.add(shape.prism([(x - w - .012, z - h - .012), (x + w + .012, z - h - .012), (x + w + .012, z + h + .012), (x - w - .012, z + h + .012)], wall - .195, wall - .160, "y"), "window_lit", "x", keep=False)
        self.windows.append(pane)
        if material == "stone_landing":
            self.surround(x, z, w, h, wall)
        else:
            for side in (-1, 1):
                line = [(x + side * (w + a), wall + b) for a, b in ((0, -.212), (0, -.145), (.08, .035), (.185 + some(-.01, .01), .045), (.19, -.212))]
                self.add(shape.prism(line, z - h - .04, z + h + .08), material, "z")
            lip = some(.17, .20)
            self.add(shape.prism([(wall + a, z + b) for a, b in ((-.218, h), (-.145, h), (.04, h + .08), (.065, h + lip), (-.218, h + lip))], x - w - .21, x + w + .21, "x"), material, "x")
            self.add(shape.prism([(wall + a, z - b) for a, b in ((-.224, h), (-.145, h), (.10, h + .04), (.15, h + .085), (.14, h + .17), (-.224, h + .17))], x - w - .24, x + w + .23, "x"), material, "x")
        for k in range(bars[0]):
            at = x + wide * ((k + 1) / (bars[0] + 1) - .5)
            self.timber((at, wall - .125, z - h - .01), (at, wall - .125, z + h + .01), .055, .05, "wood_board", rough=.003)
        for k in range(bars[1]):
            at = z + high * ((k + 1) / (bars[1] + 1) - .5)
            self.timber((x - w - .01, wall - .128, at), (x + w + .01, wall - .128, at), .05, .034, "wood_board", rough=.003)

    def surround(self, x, z, w, h, wall):
        """The same in stone: long and short stones by turns up both sides, one stone over them, one under them."""
        some, material = self.chance.uniform, "stone_landing"
        for side in (-1, 1):
            cuts = [z - h - .05, z - h * some(.36, .44), z + h * some(.18, .28), z + h + .05]
            for k, (low, high) in enumerate(zip(cuts, cuts[1:])):
                far = some(.24, .27) if (k + (side > 0)) % 2 else some(.155, .175)
                line = [(x + side * (w + a), wall + b) for a, b in ((0, -.212 - .002 * k), (0, -.145), (.085 + some(-.01, .01), .03), (far, .035 + some(-.01, .012)), (far, -.212 - .002 * k))]
                self.add(shape.prism(line, low + .004, high - .004), material, "z")
        top = [h, h, h + .085, h + .22, h + .22]
        crack = x + some(-.08, .08)  # it broke long ago
        for left, right in ((x - w - .30, crack - .005), (crack + .005, x + w + .28)):
            self.add(shape.solid([[Vector((at, wall + a, z + b + some(-.008, .008))) for a, b in zip((-.218, -.145, .035, .05, -.218), top)] for at in (left, right)]), material, "x")
        self.add(shape.prism([(wall + a, z - b) for a, b in ((-.224, h), (-.145, h), (.12, h + .045), (.17, h + .09), (.15, h + .19), (-.224, h + .19))], x - w - .25, x + w + .27, "x"), material, "x")

    def shutter(self, x, z, side, high, wide=.36, angle=38.0, wall=0.0, drop=0.0, material="wood_board"):
        """Three boards on two ledges, half open, so that the window lights them. x: its hinges; side: the way it opens."""
        way, face = Vector((side * math.cos(math.radians(angle)), math.sin(math.radians(angle)), 0)), Vector((-side * math.sin(math.radians(angle)), math.cos(math.radians(angle)), 0))
        at, stand = Vector((x, wall + .06, z)), self.place
        self.place = stand @ Matrix.Translation(at + UP * high * .4) @ Matrix.Rotation(math.radians(drop), 4, face) @ Matrix.Translation(-at - UP * high * .4)
        for k in range(3):
            foot = at + way * (wide * (k + .5) / 3.0) - UP * high / 2.0
            self.timber(foot, foot + UP * (high + self.chance.uniform(-.03, .03)), wide / 3.0 - .012, .032, material, face)
        for share in (-.32, .30):
            self.timber(at + way * -.03 + face * .032 + UP * high * share, at + way * (wide - .02) + face * .032 + UP * high * share, .085, .035, "wood_beam", face)
        self.place = stand

    # ------------------------------------------------------------------------------------- walls

    def frame(self, wall, pieces, material="wood_board", thick=.16, edge=.035):
        """Timbers of a wall that looks at the bridge: ((x, z), (x, z), how wide, how far its face stands out)."""
        for (x0, z0), (x1, z1), wide, proud in pieces:
            y = wall + proud - thick / 2.0
            self.timber((x0, y, z0), (x1, y, z1), wide, thick, material, OUT, edge)

    def boards(self, x0, x1, low, high, wall, holes=(), wide=.22, batten=None, hang=0.0, material="town_wall", thick=.05):
        """Upright boards. high: a height, or a function of x (the slope of a roof); holes: (left, right, foot, top), where a
        window's frame stands; hang: their lower ends are cut unevenly."""
        some, roof = self.chance.uniform, high if callable(high) else lambda _x: high
        marks = sorted({x0, x1} | {x for hole in holes for x in hole[:2] if x0 + .03 < x < x1 - .03})
        for left, right in zip(marks, marks[1:]):
            count = max(1, round((right - left) / wide))
            edges = [left] + sorted(mix(left, right, (k + some(-.18, .18)) / count) for k in range(1, count)) + [right]
            for a, b in zip(edges, edges[1:]):
                spans = [(low - some(0.0, hang), None)]
                for l, r, foot, top in holes:
                    if l < (a + b) / 2.0 < r:
                        spans = [(spans[0][0], foot), (top, None)]
                for foot, top in spans:
                    corners = [(a + .004, foot + some(-.3, .3) * hang), (b - .004, foot + some(-.3, .3) * hang), (b - .004, roof(b) if top is None else top), (a + .004, roof(a) if top is None else top)]
                    if min(corners[2][1], corners[3][1]) - foot > .06:
                        self.plate(corners, wall - thick, wall + some(-.014, .014), material)
                        if batten and top is None or batten and foot == spans[0][0]:
                            self.timber((b, wall + .012, foot + .03), (b, wall + .012, min(roof(b), corners[2][1]) - .02), .075, .04, batten)

    def course(self, x0, x1, low, high, front, count, material="stone_gate", deep=.5, rough=.03):
        """A row of lying stones, dry."""
        some = self.chance.uniform
        edges = [x0] + sorted(mix(x0, x1, (k + some(-.28, .28)) / count) for k in range(1, count)) + [x1]
        for a, b in zip(edges, edges[1:]):
            y = front + some(-rough, rough)
            self.add(shape.solid([[Vector((x + some(-rough, rough) * .7, y_ + some(-rough, rough), z + some(-rough, rough) * .6)) for x, y_ in ((a, y - deep), (b, y - deep), (b, y), (a, y))] for z in (low, high)]), material)

    def stack(self, x0, x1, low, high, front, materials=("wood_beam", "town_wall", "wood_beam"), deep=.5):
        """Split wood, its ends toward the bridge. Each is cut off at another slant, so that each takes the light otherwise."""
        some, z = self.chance.uniform, low
        while z < high - .10:
            x, tall = x0 + some(0, .08), some(.16, .20)
            while x < x1 - .12:
                split = self.chance.random() < .7
                wide = min(some(.20, .30) if split else tall * 1.04, x1 - x)
                slant, y = Vector((some(-.5, .5), some(-.5, .5))), front + some(-.09, .05)
                if split:  # a round one, split in four: two flat sides and the bark
                    turn = self.chance.choice((-1, 1))
                    line = [Vector(p) * turn for p in ((-wide * .48, -tall * .46), (wide * .48, -tall * .46), (wide * .30, tall * .20), (-wide * .10, tall * .50))]
                else:
                    line = [Vector((math.cos(math.tau * k / 7) * tall * .52, math.sin(math.tau * k / 7) * tall * .52)) for k in range(7)]
                middle = Vector((x + wide / 2.0, z + tall / 2.0))
                rings = [[Vector((middle.x + p.x, at + (p.dot(slant) if at == y else 0.0), middle.y + p.y)) for p in line] for at in (y, y - deep)]
                self.add(shape.solid(rings), self.chance.choice(materials), "y")
                x += wide * .99
            z += tall * .97

    def logs(self, x0, x1, low, high, wall, holes=(), size=.285, material="town_wall"):
        """A wall of lying logs, hewn on their inner side."""
        some = self.chance.uniform
        for k in range(round((high - low) / size)):
            z, spans = low + k * size, [(x0 - some(.12, .26), x1 + some(.12, .26))]
            for l, r, foot, top in holes:
                if foot < z + size * .75 and top > z + size * .25:
                    spans = [part for a, b in spans for part in ((a, min(b, l)), (max(a, r), b)) if part[1] - part[0] > .05]
            for a, b in spans:
                out, e = some(-.012, .012), size * .27
                line = [(-.16, .003), (-.035, .003), (.062 + out, e), (.062 + out, size - e), (-.035, size - .003), (-.16, size - .003)]
                self.add(shape.solid([[Vector((x, wall + y + some(-.004, .004), z + h + some(-.004, .004))) for y, h in line] for x in (a, b)]), material)

    def joists(self, places, low, wall, out, wide=.15, high=.16, material="wood_beam"):
        """Beam ends under an upper floor that stands out. Their lower edge is cut off, and catches the light from below."""
        for x in places:
            w, o = wide * self.chance.uniform(.43, .57), out + self.chance.uniform(-.03, .03)
            line = [(wall - .12, low), (wall + o - high * .62, low), (wall + o, low + high * .60), (wall + o - .01, low + high), (wall - .12, low + high)]
            self.add(shape.prism(line, x - w, x + w, "x"), material, "y")

    def eaves(self, x, eave, ridge, wall, out, purlins=(0.0, .5, .93), material="wood_beam", soffit=False, upto=0.0):
        """What carries the roof where it stands out over the gable: purlins, boards on the slant before their ends (they
        end `upto` that share of the way below the ridge, where the top is hipped)."""
        left, top, right = x
        for end in (left, right):
            at = lambda v, y, under: Vector((mix(top, end, v), wall + y, mix(ridge, eave, v) - under))
            for v in purlins if end == left else purlins[1:]:
                size = .17 if v else .20
                p = at(v, -.1, .10 + size * .6)
                line = [(p.y, p.z), (wall + out - .22, p.z), (wall + out - .06, p.z + size * .55), (wall + out - .06, p.z + size), (p.y, p.z + size)]
                self.add(shape.prism(line, p.x - size / 2.0, p.x + size / 2.0, "x"), material, "y")
            across = (at(1, 0, 0) - at(0, 0, 0)).cross(OUT)
            self.timber(at(1.16, out - .035, .055), at(upto - .01, out - .035, .055), .21, .05, "wood_board")
            if soffit:
                self.timber(at(1.12, out / 2.0, .035), at(.01, out / 2.0, .035), out + .1, .03, "wood_beam", across if across.z < 0.0 else -across)


def frame_of(x, z, wide, high):
    """The place a window's frame takes in the wall."""
    return x - wide / 2.0 - .13, x + wide / 2.0 + .13, z - high / 2.0 - .14, z + high / 2.0 + .14


# ------------------------------------------------------------------------------------------------ the two near houses

LOW, HIGH = (.70, 1.15), (.66, .98)  # the panes of the near houses, below and in the gable


def near_left(town):
    """The broad one on the left, seen from the bridge: stone and plaster below, posts and braces above, a door, a bench."""
    walls, eave, ridge = (.22, 2.26, 4.30), 2.55, 5.65
    town.stand(lean=.010)
    town.body(walls, (-.22, -5.6), -1.0, 2.6, 5.55)
    town.body((.3, 2.26, 4.22), (0.0, -5.0), 2.3, 2.6, 5.56)
    town.roof(walls, (.22, -5.6), eave, ridge, split=1)
    town.eaves(walls, eave, ridge, .22, .40)
    town.chimney(3.2, -2.6, 3.9, 6.45)
    town.window(1.68, 3.17, *HIGH, .22)
    town.window(2.3, 1.50, *LOW, 0.0, "stone_landing")
    town.window(.9, 1.50, *LOW, 0.0, "stone_landing")
    town.shutter(2.84, 1.52, 1, 1.18, .34, 42.0, drop=-5.0)
    town.course(.12, 4.40, -.08, .30, .085, 8, rough=.022)
    for x0, x1, z0, z1 in ((.21, 2.96, .26, .80), (1.36, 1.84, .70, 2.32), (2.58, 2.98, .70, 2.32), (.20, .60, .70, 2.32), (3.84, 4.26, .26, 2.32), (.2, 3.0, 2.24, 2.32)):
        town.plate([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], -.20, -.035 + .003 * x0, "town_wall", "x", .008)
    for k in range(5):  # the corner's long and short stones
        low, high = mix(.30, 2.30, k / 5.0), mix(.30, 2.30, (k + 1) / 5.0)
        town.plate([(3.98 if k % 2 else 4.10, low + .005), (4.33, low + .005), (4.33, high - .005), (3.99 if k % 2 else 4.09, high - .005)], -.3, .012 + .004 * k, "stone_landing", "x", .008)
    for x, z, w, h in ((0.34, .36, .20, .13), (0.56, .35, .19, .15), (0.77, .37, .22, .11), (0.44, .50, .23, .12), (0.68, .50, .20, .13), (0.58, .64, .22, .10)):  # here the plaster fell
        town.plate([(x - w / 2, z - h / 2), (x + w / 2, z - h / 2 + .01), (x + w / 2 - .01, z + h / 2), (x - w / 2 + .01, z + h / 2 - .01)], -.1, -.004, "stone_gate", "x", .012)
    town.joists((.36, .94, 1.52, 2.10, 2.68, 3.28, 3.72, 4.18), 2.28, 0.0, .27)
    town.frame(.22, [((.10, 2.54), (4.44, 2.54), .20, .035)], edge=.05)
    gable_left(town, walls, eave, ridge)
    door(town, 3.40, .32, .66, 1.68)


def gable_left(town, walls, eave, ridge):
    """The gable of the broad house: plaster between timbers, boards at its top."""
    steep = (ridge - eave) / (walls[2] - walls[1])
    roof = lambda x: ridge - .07 - abs(x - walls[1]) * steep
    town.plate([(.42, 2.60), (1.24, 2.60), (1.24, 3.84), (1.12, 3.76)], .02, .172, "town_wall", "x")
    town.plate([(2.12, 2.60), (4.06, 2.60), (3.27, 3.98), (2.12, 3.98)], .02, .176, "town_wall", "x")
    town.plate([(1.12, 3.72), (2.24, 3.72), (2.24, 4.02), (1.22, 4.02)], .02, .169, "town_wall", "x")
    town.frame(.22, [((.36, 2.62), (2.22, 5.44), .16, .018), ((4.16, 2.62), (2.30, 5.44), .16, .016), ((1.10, 4.04), (3.42, 4.04), .16, .030), ((2.29, 2.62), (2.29, 3.98), .14, .010),
                     ((3.05, 2.62), (3.05, 3.98), .14, .012), ((2.38, 2.70), (2.98, 3.80), .13, .003), ((.64, 2.64), (1.10, 3.38), .12, .006), ((3.62, 2.64), (3.14, 3.50), .12, .005)])
    town.boards(1.28, 3.24, 4.02, roof, .245, wide=.24, hang=.09, material="wood_board", thick=.10)


def door(town, x, z, wide, high):
    """A door of boards in a heavy frame, its threshold high above the snow, a stone before it."""
    w, some = wide / 2.0, town.chance.uniform
    for side in (-1, 1):
        town.timber((x + side * (w + .06), -.06, z - .02), (x + side * (w + .06), -.06, z + high + .05), .13, .20, "wood_beam", OUT, .03)
    head = z + high
    town.plate([(x - w - .16, head + .03), (x - w + .02, head - .02), (x - w * .5, head + .05), (x + w * .5, head + .05), (x + w - .02, head - .02), (x + w + .16, head + .03), (x + w + .14, head + .22), (x - w - .14, head + .24)], -.16, .075, "wood_beam", "x")
    for k in range(4):
        at = x - w + wide * (k + .5) / 4.0
        town.timber((at, -.085, z), (at, -.085, head + .04), wide / 4.0 - .012, .04, "wood_board", rough=.007)
    for share, tilt in ((.20, .01), (.76, -.012)):
        town.timber((x - w + .02, -.050, z + high * share - tilt), (x + w - .02, -.050, z + high * share + tilt), .11, .04, "wood_beam", rough=.006)
    town.timber((x - w + .09, -.028, z + .84), (x - w + .13, -.028, z + .98), .035, .06, "wood_beam")
    town.add(shape.solid([[Vector((x + a + some(-.03, .03), b + some(-.03, .03), h)) for a, b in ((-.58, -.05), (.60, -.05), (.55, .52), (-.50, .58))] for h in (-.1, .15 + some(-.01, .01))]), "stone_landing")


def near_right(town):
    """The narrow one beside it: upright boards, an upper floor that stands out, a small hipped top."""
    walls, eave, ridge, hip = (-3.26, -1.74, -.22), 2.4, 5.40, 4.45
    town.stand(lean=-.014)
    town.body(walls, (-.22, -6.0), -1.0, 2.45, 5.28, hip=hip - .1)
    town.body((-3.18, -1.74, -.30), (0.02, -5.0), 2.2, 2.45, 5.30, hip=hip - .1)
    town.roof(walls, (.22, -6.0), eave, ridge, split=1, hip=hip)
    town.window(-1.6, 3.17, *HIGH, .22)
    town.window(-2.3, 1.50, *LOW, 0.0)
    town.window(-.9, 1.50, *LOW, 0.0)
    town.shutter(-1.44, 1.50, -1, 1.18, .34, 42.0, drop=0.0)
    town.shutter(-2.84, 1.48, -1, 1.18, .36, 35.0, drop=6.0)
    below = [frame_of(-2.3, 1.50, *LOW), frame_of(-.9, 1.50, *LOW)]
    town.boards(-3.20, -.28, .20, 2.30, -.03, below, .21, "wood_board")
    town.frame(0.0, [((-3.38, .15), (-.12, .15), .19, .055), ((-3.18, .22), (-3.18, 2.30), .16, .030), ((-.30, .22), (-.30, 2.30), .16, .028)])
    town.joists((-3.16, -2.62, -2.04, -1.46, -.88, -.32), 2.27, 0.0, .30, .17, .17)
    town.frame(.22, [((-3.40, 2.53), (-.08, 2.53), .19, .045)], edge=.05)
    steep = (ridge - eave) / 1.52
    roof = lambda x: min(ridge - .06 - abs(x + 1.74) * steep, hip + .02)
    town.boards(-3.14, -.34, 2.52, roof, .235, [frame_of(-1.6, 3.17, *HIGH)], .22, "wood_board", .07)
    town.eaves(walls, eave, ridge, .22, .40, (.42, .93), upto=(ridge - hip) / (ridge - eave))
    woodshed(town)


def woodshed(town):
    """A low roof against the narrow house, wood under it as high as one can reach."""
    some = town.chance.uniform
    for x in (-5.0, -4.15):
        town.timber((x, .10, -.7), (x, .10, 1.62 if x < -4.5 else 1.93), .13, .13, "wood_board", OUT, .03)
    town.timber((-5.30, .10, 1.60), (-3.2, .10, 2.29), .14, .12, "wood_board", rough=.01)
    for k in range(4):
        a, b = .42 - k * .42, -.04 - k * .42
        town.add(shape.solid([[Vector((x + some(-.05, .05), y, 2.42 + (x + 3.2) * .33 + lift)) for y, lift in ((a + some(-.03, .03), -.02), (a, .035), (b, .055), (b, -.0))] for x in (-5.45, -3.18)]), "town_roof")
    for x, y in ((-4.9, .15), (-4.1, .22), (-3.6, -.2), (-5.1, -.35)):
        town.add(shape.hewn((x - .13, y - .12, 2.44 + (x + 3.2) * .33), (x + .14, y + .12, 2.63 + (x + 3.2) * .33 + some(-.03, .05)), town.chance, edge=(.03, .06), lean=9, corners=1.0), "stone_gate")
    town.stack(-4.86, -3.34, -.62, 1.52, .04)


def terrace(town):
    """What the near houses stand on, with steps up from the path; a bench, a barrel under the gutter between the roofs."""
    some = town.chance.uniform
    town.stand()
    for x0, x1, count in ((-5.6, -1.05, 6), (1.05, 5.2, 5)):
        town.course(x0, x1, -1.05, -.46, 1.34, count)
        town.course(x0 + .1, x1 - .05, -.48, -.02, 1.26, count + 1, "stone_landing")
    town.add(shape.prism([(-5.5, -.3), (5.1, -.3), (5.1, 1.2), (-5.5, 1.2)], -1.0, -.045), "stone_gate")
    for near, high in ((1.98, -.41), (1.66, -.21), (1.34, -.01)):
        town.add(shape.solid([[Vector((x + some(-.03, .03), y + some(-.02, .02), z + some(-.012, .012))) for x, y in ((-1.02 - some(0, .06), .9), (1.02 + some(0, .06), .9), (1.0, near), (-1.0, near))] for z in (-1.1, high)]), "stone_landing")
    town.timber((1.02, .24, .415), (2.76, .24, .425), .34, .075, "wood_beam", UP, .015, .012)
    for x in (1.24, 2.56):
        town.timber((x, .22, -.05), (x, .22, .40), .10, .26, "wood_board", OUT, .02)
    town.add(shape.lathe([(.20, -.04), (.245, .22), (.255, .42), (.235, .66), (.215, .74), (.17, .74), (.17, .68)], 9, start=.3), "wood_beam", "z", Matrix.Translation((-.02, .36, 0)))
    for z, r in ((.12, .245), (.58, .258)):
        town.add(shape.band(shape.outline(r - .02, r - .02, sides=9), .035, z, z + .06), "wood_board", "x", Matrix.Translation((-.02, .36, 0)))
    town.timber((-.01, -5.0, 2.30), (0.0, .92, 2.12), .20, .17, "wood_beam", UP, .04, .02)


# ------------------------------------------------------------------------------------------------ the two high houses

def high_left(town):
    """The tall one on its terrace: plaster, a gallery under its windows, a beam for hauling at its top."""
    town.stand(7.6, -1.0, 0.0, 9.0)
    walls, eave, ridge = (-1.85, 0.0, 1.85), 10.5, 13.45
    town.body((-2.5, 0, 2.7), (.6, -6.5), -1.2, 4.1, 4.3)
    town.body(walls, (-.22, -5.5), 4.0, 10.55, 13.33)
    town.roof(walls, (0.0, -5.5), eave, ridge, (.35, .75, .3), 6, 1)
    town.eaves(walls, eave, ridge, 0.0, .75, soffit=True)
    panes = ((0.0, 11.60, .8, 1.1), (1.15, 9.3, .9, 1.35), (-1.15, 9.3, .9, 1.35))
    for x, z, wide, high in panes:
        town.window(x, z, wide, high, 0.0)
    for x, side, drop in ((.52, -1, 0.0), (-.52, 1, 3.0)):
        town.shutter(x, 9.32, side, 1.38, .40, 44.0, drop=drop)
    town.chimney(.9, -3.6, 11.0, 13.3)
    town.frame(0.0, [((-1.98, 10.60), (1.98, 10.60), .24, .060), ((-1.76, 7.3), (-1.76, 10.5), .19, .030), ((1.76, 7.3), (1.76, 10.5), .19, .028), ((0, 7.3), (0, 10.5), .18, .020),
                     ((-1.70, 8.36), (1.70, 8.36), .15, .012), ((-1.66, 7.50), (-.98, 8.30), .15, .004), ((1.66, 7.50), (.98, 8.30), .15, .006), ((-.10, 7.50), (-.62, 8.30), .15, .005), ((.10, 7.50), (.62, 8.30), .15, .003),
                     ((-1.66, 10.72), (-.08, 13.2), .17, .016), ((1.66, 10.72), (.08, 13.2), .17, .018), ((-1.05, 12.50), (1.05, 12.50), .15, .030)])
    town.plate([(-1.8, 7.3), (1.8, 7.3), (1.8, 8.50), (-1.8, 8.50)], -.20, -.050, "town_wall", "x", .01)
    town.plate([(-1.8, 10.0), (1.8, 10.0), (1.8, 10.62), (-1.8, 10.62)], -.245, -.052, "town_wall", "x", .006)
    for x0, x1 in ((-1.80, -1.615), (-.72, .72), (1.615, 1.80)):
        town.plate([(x0, 8.4), (x1, 8.4), (x1, 10.42), (x0, 10.42)], -.232, -.046, "town_wall", "x", .006)
    town.plate([(-1.68, 10.6), (1.68, 10.6), (.74, 12.18), (.52, 12.18), (.52, 11.0), (-.52, 11.0), (-.52, 12.18), (-.74, 12.18)], -.20, -.044, "town_wall", "x", .006)
    town.boards(-.72, .72, 12.46, lambda x: ridge - .1 - abs(x) * 1.595, .03, wide=.24, hang=.07, material="wood_board", thick=.12)
    town.timber((0, -.3, 12.80), (0, 1.02, 12.86), .15, .17, "wood_beam", UP, .02)
    gallery(town, -2.3, 1.95, 7.30, .92, ((-2.2, 9.95), (-.12, 10.6), (1.85, 10.45)))


def gallery(town, x0, x1, floor, out, posts):
    """A wooden walk before the wall. Its bars stand black before the light."""
    town.timber((x0, out / 2.0, floor), (x1, out / 2.0, floor), out, .07, "wood_board", UP, 0.0, .01)
    town.timber((x0 - .05, out - .06, floor - .10), (x1 + .05, out - .06, floor - .10), .16, .13, "wood_board", OUT, .03, .01)
    town.timber((x0 - .06, out - .07, floor + .88), (x1 + .06, out - .07, floor + .90), .12, .09, "wood_beam", UP, .02, .01)
    count = round((x1 - x0) / .235)
    for k in range(count):
        x = mix(x0 + .08, x1 - .08, k / (count - 1))
        if min(abs(x - post) for post, _top in posts) > .10:
            town.timber((x, out - .07, floor), (x, out - .07, floor + .87), .115, .035, "wood_board", rough=.012)
    for x, top in posts:
        town.timber((x, out - .07, floor - .3), (x, out - .07, top), .13, .13, "wood_board", OUT, .025)
        town.timber((x, -.05, floor - .85), (x, out - .10, floor - .16), .095, .11, "wood_board", Vector((0, 1, -1)), .02)


def high_right(town):
    """The broad one, of logs, under a wide roof that stones hold down."""
    town.stand(-8.5, -1.5, 0.0, -12.0)
    walls, eave, ridge = (-2.55, 0.0, 2.55), 10.45, 12.95
    town.body((-2.9, 0, 3.0), (.6, -6.8), -1.2, 3.6, 3.8)
    town.body(walls, (-.22, -6.4), 3.5, 10.5, 12.86)
    town.roof(walls, (0.0, -6.4), eave, ridge, (.70, .85, .3), 6, 1)
    town.eaves(walls, eave, ridge, 0.0, .85, (0.0, .36, .70, 1.0), soffit=True)
    panes = ((0.0, 11.5, .8, 1.0), (1.15, 9.4, .9, 1.35), (-1.15, 9.4, .9, 1.35))
    for x, z, wide, high in panes:
        town.window(x, z, wide, high, 0.0, "wood_beam")
    for x, side, drop in ((1.79, 1, 0.0), (-1.79, -1, -4.0)):
        town.shutter(x, 9.42, side, 1.38, .44, 38.0, drop=drop)
    holes = [frame_of(*pane) for pane in panes]
    town.logs(-2.55, 2.55, 7.32, 10.46, 0.0, holes[1:])
    town.boards(-2.35, 2.35, 10.44, lambda x: ridge - .09 - abs(x) * (ridge - eave) / 2.55, .05, holes[:1], .25, None, .06, "town_wall", .10)
    town.frame(0.0, [((-2.72, 10.46), (2.72, 10.46), .22, .13)], edge=.05)
    town.joists((-2.45, -1.25, 0.0, 1.25, 2.45), 7.02, 0.0, .34, .24, .27)
    town.chimney(1.5, -3.2, 10.6, 13.2, .8, .7)
    steep = (ridge - eave) / 2.55
    for side in (-1, 1):
        for x in (.75, 1.65, 2.60):  # poles along the roof, and what lies against them
            z = ridge - x * steep + .20
            town.timber((side * x, .90, z), (side * x, -6.3, z), .11, .11, "wood_board", UP, .02, .015)
            for y in (.55, -1.1, -3.4):
                size, y = town.chance.uniform(.26, .38), y + town.chance.uniform(-.3, .3)
                town.add(shape.solid([[Vector((side * (x - .22) + a * size * w + town.chance.uniform(-.04, .04), y + b * size * w, z + .16 + h)) for a, b in ((-1, -.8), (.7, -1), (1, .8), (-.6, 1))] for h, w in ((-.22, .55), (.0, .60), (.12, .34))]), "stone_gate")
    for z in (7.98, 8.30):
        town.timber((-1.7, .11, z), (1.5, .11, z + .01), .07, .06, "wood_beam", OUT, 0.0, .01)
    for k in range(9):
        town.timber((-1.55 + k * .36, .11, 7.95), (-1.55 + k * .36, .11, 8.33), .045, .045, "wood_beam")
    town.dormer(-1, 1.9, -2.4, 10.6, 11.75, 12.35)


# The houses where nobody is awake: where the middle of the gable stands, its turn, half its width, how deep, base, eave,
# ridge, hip, then where chimneys stand (x, y, top) and dormers (side, x, y, base, eave, ridge): on the slopes toward the
# middle, for one on an outer slope is hidden behind its own gable.
DARK = [
    ((8.0, .7, 5), 1.45, 2.4, -1.2, 2.5, 5.0, None, [], []),                      # the front row, beside the lit ones
    ((-8.6, .1, -86), 1.30, 3.6, -1.2, 2.3, 4.3, None, [(.3, -2.7, 5.2)], []),
    ((12.9, -1.2, 9), 1.6, 4.2, -1.2, 3.1, 6.3, 5.6, [(.7, -1.6, 6.5)], [(-1, 1.10, -1.9, 3.6, 4.85, 5.50)]),
    ((-14.6, -.8, -8), 1.6, 4.0, -1.2, 3.4, 6.6, None, [(.6, -1.5, 7.0)], [(1, 1.05, -2.8, 4.0, 5.25, 5.90)]),
    ((.8, -7.0, 90), 2.5, 6.4, -1.0, 5.5, 9.1, None, [(.7, -5.2, 10.4)], [(1, 1.75, -1.35, 6.2, 7.55, 8.20), (1, 1.80, -3.25, 6.2, 7.50, 8.10)]),  # behind them, up the slope
    ((5.0, -3.8, -4), 1.25, 4.0, -1.0, 4.9, 7.6, None, [(-.5, -2.2, 8.3)], []),
    ((-4.6, -4.4, 5), 1.35, 4.8, -1.0, 5.2, 8.2, 7.2, [], []),
    ((17.2, -6.4, -86), 1.9, 3.6, -2.0, 5.0, 7.5, None, [(-.5, -2.6, 8.7)], []),
    ((-13.6, -7.4, -5), 1.7, 5.0, -2.0, 7.2, 10.5, None, [(-.8, -2.0, 11.2)], [(1, 1.15, -1.6, 7.8, 9.05, 9.75)]),
    ((13.4, -9.6, 5), 1.7, 4.6, -2.0, 8.4, 12.0, 11.0, [(.9, -1.8, 12.3)], [(-1, 1.10, -2.6, 9.2, 10.5, 11.15)]),
    ((-6.2, -10.8, -80), 1.9, 4.0, -2.0, 8.6, 11.6, None, [(.5, -2.9, 12.8)], []),
    ((3.0, -11.4, -3), 1.4, 4.2, -2.0, 8.3, 11.6, 10.6, [], []),
]


def dark(town, place, half, deep, base, eave, ridge, hip, chimneys, dormers):
    town.stand(place[0], place[1], 0.0, place[2])
    walls, sag = (-half, town.chance.uniform(-.15, .15), half), town.chance.uniform(.10, .30)
    town.body(walls, (0.0, -deep), base, eave, ridge, sag=sag, hip=hip)
    town.roof(walls, (0.0, -deep), eave, ridge, (.35, .30, .30), 4, 2 if abs(place[2]) > 45 else 1, sag, hip)
    for x, y, top in chimneys:
        town.chimney(x, y, eave + .5, top, .62, .56, 2)
    for dormer in dormers:
        town.dormer(*dormer)


class Shade:
    """How much of the windows' light falls on a point of the houses, and how open the point lies."""

    def __init__(self, items, lamps):
        points, faces = [], []
        for item in items:
            faces += [[len(points) + k for k in face.vertices] for face in item.data.polygons]
            points += [item.matrix_basis @ v.co for v in item.data.vertices]
        self.tree, self.lamps, self.known, self.ways = BVHTree.FromPolygons(points, faces), [Vector(p) for p in lamps], {}, []
        for k in range(16):  # evenly over half a ball, more of them near its top
            up, turn = math.sqrt(1.0 - (k + .5) / 16.0), k * 2.39996
            self.ways.append(Vector((math.cos(turn) * math.sqrt(1.0 - up * up), math.sin(turn) * math.sqrt(1.0 - up * up), up)))

    def light(self, place, normal):
        total = 0.0
        for lamp in self.lamps:
            way = lamp - place
            far = max(way.length, .05)
            if far < REACH:
                total += max(way.dot(normal) / far, 0.0) * (1.0 - (far / REACH) ** 4) ** 2 / far
        return total

    def open(self, place, normal):
        key = tuple(round(v, 3) for v in place) + tuple(round(v, 2) for v in normal)
        if key not in self.known:
            turn = normal.to_track_quat("Z", "Y")
            shut = sum(self.tree.ray_cast(place + normal * .004, turn @ way, SHADE)[0] is not None for way in self.ways)
            self.known[key] = 1.0 - shut / len(self.ways)
        return self.known[key]

    def wrong(self, face, a, b):
        """How wrong the shade is between the points a and b of a face, if only these two know it: times the light there."""
        n = face.normal
        lit = [self.light(a.lerp(b, t), n) for t in (.25, .5, .75)]
        if max(lit) < .04:
            return 0.0
        start, end = self.open(a, n), self.open(b, n)
        return max(light * abs(self.open(a.lerp(b, t), n) - mix(start, end, t)) for light, t in zip(lit, (.25, .5, .75)))


def finer(item, panes, lamps, most):
    """Cuts edges in two where the shade between their ends would be most wrong, up to `most` triangles. The finish keeps the
    shade on the points of the model (tools/dress.py): a plastered panel with points only behind its beams would be dark all
    over. No form changes."""
    net = bmesh.new()
    net.from_mesh(item.data)
    net.normal_update()
    shade, heap, count, eye = Shade([item] + panes, lamps), [], 0, Vector((0.0, 22.0, 1.6))

    def weigh(edge):
        nonlocal count
        (a, b), wrong = [v.co for v in edge.verts], 0.0
        long = (a - b).length
        if long > .12 and len(edge.link_faces) == 2 and min(face.calc_area() for face in edge.link_faces) > .004 * long:
            for face in edge.link_faces:
                facing = face.normal.dot((eye - a).normalized())  # only what one at the gate can see
                if facing > .02:
                    wrong += facing * face.calc_area() * shade.wrong(face, a, b)
        if wrong > .0002:
            count += 1
            heapq.heappush(heap, (-wrong, count, long, edge))

    for edge in net.edges:
        weigh(edge)
    whole = len(net.faces)
    while heap and whole < most:
        _wrong, _count, long, edge = heapq.heappop(heap)
        if not edge.is_valid or abs(edge.calc_length() - long) > 1e-6:
            continue  # it was cut before
        faces = list(edge.link_faces)
        normals = [face.normal.copy() for face in faces]
        ends = [next(v for v in face.verts if v not in edge.verts) for face in faces]
        _half, point = bmesh.utils.edge_split(edge, edge.verts[0], .5)
        for face, end, normal in zip(faces, ends, normals):
            other, _loop = bmesh.utils.face_split(face, point, end)
            face.normal = other.normal = normal
        whole += 2
        for made in point.link_edges:
            weigh(made)
    print("finer: %d triangles, %d edges could still be cut, the worst %.4f" % (whole, len(heap), -heap[0][0] if heap else 0.0))
    net.to_mesh(item.data)
    net.free()


def build(name="town"):
    town = Town(name)
    high_left(town)
    high_right(town)
    near_left(town)
    near_right(town)
    terrace(town)
    for house in DARK:
        dark(town, *house)
    whole, lamps = kit.join(town.parts, name), []
    for number, pane in enumerate(town.windows):
        pane.name = pane.data.name = "window_%02d" % (number + 1)
        low, high = kit._bounds([pane])
        middle = Vector((low + high) / 2.0)
        lamps.append((middle.x, high[1] + BEFORE, middle.z))
        pane.data.transform(Matrix.Translation(-middle))
        pane.location = middle
    finer(whole, town.windows, lamps, MOST - 12 * len(town.windows))
    return whole


if __name__ == "__main__":
    if "--" not in sys.argv:
        sys.argv.append("--")  # else kit.pictures draws in a second Blender
    build()
    sys.exit(0 if kit.finish("town") else 1)
