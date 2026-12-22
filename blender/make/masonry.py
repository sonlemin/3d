"""masonry.py: the dry-laid stone that far_pier and town_pier share, so that both look built by one hand.

A wall is a drawing in letters: each letter one stone, a right-angled patch of cells, long ones over the joints of the
course below. Then the cells' corners are pushed about (beds sag, joints lean), so that nothing stays on the grid.
Every stone is one closed solid, split off by flat planes only and wider behind than in front: its sides run into its
neighbours' some 8 cm in. So a joint is a real V-shaped groove, 2 to 4 cm wide, and never shows what lies behind.

A lantern under the eye lights a wall squarely, and two planes that lean 20 degrees to either side then look the same.
So a face speaks by a few steep strokes at its rim (40 to 60 degrees), and no two neighbours have them on the same side.

Places in a wall: s to the right as one looks at it, t up, h out of the wall, toward the one who looks.
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

import kit
import shape

S, T, H = Vector((1.0, 0.0, 0.0)), Vector((0.0, 1.0, 0.0)), Vector((0.0, 0.0, 1.0))
CORE = 0.19      # the core lies this deep behind the faces
DEEPEST = 0.095  # no stroke takes more off a rim
MOST = 0.055     # so far a face may stand out of its wall


def read(drawing):
    """The stones of a drawing: {name: (top row, bottom row, left column, right column)}, the last ones left out. The
    name is the letter, and from its second stone on a number: h, h2, h3, as one reads."""
    rows, seen, out, count = drawing.split(), set(), {}, {}
    for r, row in enumerate(rows):
        for c, letter in enumerate(row):
            if letter == "." or (r, c) in seen:
                continue
            right, low = c, r
            while right < len(row) and row[right] == letter and (r, right) not in seen:
                right += 1
            while low < len(rows) and rows[low][c:right] == letter * (right - c):
                low += 1
            seen |= {(i, j) for i in range(r, low) for j in range(c, right)}
            count[letter] = count.get(letter, 0) + 1
            out[letter if count[letter] == 1 else letter + str(count[letter])] = (r, low, c, right)
    return out


def split_off(planes, reach=6.0):
    """The solid inside all `planes`, each (the way it looks, a point of it): one stroke, one flat side. A stroke that
    would take off less than 3 mm is left out."""
    stone = bmesh.new()
    bmesh.ops.create_cube(stone, size=2.0 * reach)
    for look, point in planes:
        look, point = Vector(look).normalized(), Vector(point)
        if max(v.co.dot(look) for v in stone.verts) - point.dot(look) < 0.003:
            continue
        found = bmesh.ops.bisect_plane(stone, geom=stone.verts[:] + stone.edges[:] + stone.faces[:], dist=1e-6, plane_co=point, plane_no=look, clear_outer=True)
        rim = [e for e in found["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        if rim:
            bmesh.ops.edgeloop_fill(stone, edges=rim)
    bmesh.ops.remove_doubles(stone, verts=stone.verts, dist=0.004)
    bmesh.ops.dissolve_degenerate(stone, edges=stone.edges, dist=0.001)
    bmesh.ops.triangulate(stone, faces=stone.faces)
    bmesh.ops.recalc_face_normals(stone, faces=stone.faces)
    return stone


class Side:
    """One face of a stone to dress: `middle` a point of it, u and v along it, `out` away from the stone."""

    def __init__(self, middle, u, v, out, wide, high):
        self.middle, self.u, self.v, self.out, self.wide, self.high = Vector(middle), u, v, out, wide, high

    def dress(self, level, lean, strokes, most=MOST):
        """The planes of this face. `level`: metres out; `lean`: degrees its main plane looks toward u and v; strokes:
        (toward, bite, steep): what lies `toward` (degrees: 0 right, 90 up, 180 left, 270 down) comes off, `bite`
        metres wide at the rim, `steep` degrees off the wall. Nothing stands further out than `most`."""
        a, b = (math.tan(math.radians(d)) for d in lean)
        level = min(level, most - abs(a) * self.wide / 2.0 - abs(b) * self.high / 2.0)
        planes = [(self.out + self.u * a + self.v * b, self.middle + self.out * level)]
        for toward, bite, steep in strokes:
            c, s = math.cos(math.radians(toward)), math.sin(math.radians(toward))
            bite = min(bite, DEEPEST / math.tan(math.radians(steep)))
            way, far = self.u * c + self.v * s, abs(c) * self.wide / 2.0 + abs(s) * self.high / 2.0 - bite
            planes.append((self.out * math.cos(math.radians(steep)) + way * math.sin(math.radians(steep)), self.middle + way * far + self.out * (level - far * (c * a + s * b))))
        return planes


class Wall:
    """One side of a pier. `drawing`: rows from the top. `across`, `up`: where the cells' borders lie, s from the left
    and t from the top. `place`: (origin, right, out). sag(s, t) lets the beds hang, belly(s, t) lets the face bow.
    `pins`: {(row, column): (left, right, high)}, the corners of cells where a small stone is wedged into the joint.
    `hold`: {(row, column): (s, t)}, corners that stay where they are told; None leaves one of the two free."""

    def __init__(self, drawing, across, up, place, chance, sag=None, belly=None, pins=None, hold=None, sway=0.085, heave=0.028):
        self.rows, self.stones, self.pins, self.hold = drawing.split(), read(drawing), pins or {}, hold or {}
        self.belly = belly or (lambda s, t: 0.0)
        origin, right, out = (Vector(p) for p in place)
        self.frame = Matrix.Translation(origin) @ Matrix((right, out.cross(right), out)).transposed().to_4x4()
        rows, cols = range(len(up)), range(len(across))
        self.s = [[across[c] + (chance.uniform(-sway, sway) if 0 < c < len(across) - 1 else 0.0) for c in cols] for _r in rows]
        self.t = [[up[r] + (chance.uniform(-heave, heave) if 0 < r < len(up) - 1 else 0.0) + (sag(across[c], up[r]) if sag else 0.0) for c in cols] for r in rows]
        self.straighten()

    def straighten(self):
        """A stone's side is straight: where the corners of its neighbours meet it half way, they move onto it."""
        for _pass in range(40):
            for (r, c), (s, t) in self.hold.items():
                self.s[r][c] = self.s[r][c] if s is None else s
                self.t[r][c] = self.t[r][c] if t is None else t
            for r0, r1, c0, c1 in self.stones.values():
                for c in (c0, c1):
                    for r in range(r0 + 1, r1):
                        self.s[r][c] += 0.7 * (self.s[r0][c] + (self.s[r1][c] - self.s[r0][c]) * (r - r0) / (r1 - r0) - self.s[r][c])
                for r in (r0, r1):
                    for c in range(c0 + 1, c1):
                        share = (self.s[r][c] - self.s[r][c0]) / (self.s[r][c1] - self.s[r][c0])
                        self.t[r][c] += 0.7 * (self.t[r][c0] + (self.t[r][c1] - self.t[r][c0]) * share - self.t[r][c])

    def corner(self, r, c):
        return Vector((self.s[r][c], self.t[r][c], 0.0))

    def cell(self, r, c):
        return self.rows[r][c] if 0 <= r < len(self.rows) and 0 <= c < len(self.rows[0]) else ""

    def bare(self, r0, r1, c0, c1):
        """The sides of a stone where the drawing has no neighbour for it."""
        beyond = {"left": [(r, c0 - 1) for r in range(r0, r1)], "right": [(r, c1) for r in range(r0, r1)],
                  "up": [(r0 - 1, c) for c in range(c0, c1)], "down": [(r1, c) for c in range(c0, c1)]}
        return [side for side, cells in beyond.items() if all(self.cell(r, c) in ("", ".") for r, c in cells)]

    def middle(self, r0, r1, c0, c1):
        """(the middle of a stone's place, its width, its height)."""
        a, b, c, d = (self.corner(r, c) for r in (r0, r1) for c in (c0, c1))
        return (a + b + c + d) / 4.0, ((b - a).length + (d - c).length) / 2.0, ((c - a).length + (d - b).length) / 2.0

    def joints(self, place, chance, groove=(0.013, 0.022), widen=(0.13, 0.22), fall=(0.004, 0.022)):
        """The planes of a stone's beds and joints: [(side, look, point)]. Half a groove back from the border line and
        clear of every neighbour, wider behind. A long side is two strokes, not one: it falls back toward its ends."""
        r0, r1, c0, c1 = place
        lines = {"left": [(r, c0) for r in range(r0, r1 + 1)], "right": [(r, c1) for r in range(r0, r1 + 1)],
                 "up": [(r0, c) for c in range(c0, c1 + 1)], "down": [(r1, c) for c in range(c0, c1 + 1)]}
        outward, out = {"left": -S, "right": S, "up": T, "down": -T}, []
        for side, spots in lines.items():
            spots = [self.corner(r, c) for r, c in spots]
            way, long = (spots[-1] - spots[0]).normalized(), (spots[-1] - spots[0]).length
            look = (outward[side] - way * outward[side].dot(way)).normalized()
            point = spots[0] + look * (min(p.dot(look) for p in spots) - spots[0].dot(look) - chance.uniform(*groove)) + way * long * chance.uniform(0.3, 0.7)
            point += H * self.belly(point.x, point.y)
            more = H * chance.uniform(*widen)
            if long > 0.45:
                for turn in (-1.0, 1.0):
                    out.append((side, look + more + way * turn * 2.0 * chance.uniform(*fall) / long, point))
            else:
                out.append((side, look + more + way * chance.uniform(-0.05, 0.05), point))
        for r, c, right, up in ((r0, c0, -1, 1), (r0, c1, 1, 1), (r1, c0, -1, -1), (r1, c1, 1, -1)):
            if (r, c) in self.pins and self.wedged(r, c)[2] not in self.around(r0, r1, c0, c1, r, c):
                left_of, right_of, high = self.pins[(r, c)]
                base, off, _through = self.wedged(r, c)
                inward = Vector((-right, -up, 0.0))
                long = left_of if inward.dot(base) < 0.0 else right_of
                a, b = base * math.copysign(long, inward.dot(base)), off * high
                look = Vector((a.y - b.y, b.x - a.x, 0.0)).normalized()
                look = -look if look.dot(inward) > 0.0 else look
                out.append(("pin", look + H * 0.22, self.corner(r, c) + a + H * self.belly(self.s[r][c], self.t[r][c])))
        return out

    def around(self, r0, r1, c0, c1, r, c):
        """The cells of this stone that touch the corner (r, c)."""
        return {(i, j) for i in (r - 1, r) for j in (c - 1, c) if r0 <= i < r1 and c0 <= j < c1}

    def wedged(self, r, c):
        """Where three stones meet: (the way the straight side runs, the way off it into the joint, a cell beyond it)."""
        if self.cell(r - 1, c - 1) == self.cell(r - 1, c):
            return S, -T, (r - 1, c)
        if self.cell(r, c - 1) == self.cell(r, c):
            return S, T, (r, c)
        if self.cell(r - 1, c - 1) == self.cell(r, c - 1):
            return T, S, (r, c - 1)
        return T, -S, (r, c)

    def pin(self, spot, chance):
        """The small stone wedged into the joint at the corner `spot` of `pins`, a little behind the faces round it."""
        left_of, right_of, high = self.pins[spot]
        (base, off, _cell), here = self.wedged(*spot), self.corner(*spot)
        here += H * self.belly(here.x, here.y)
        planes = [(-off + H * 0.1, here + off * 0.010), (off + base * chance.uniform(-0.25, 0.25) + H * 0.1, here + off * high * chance.uniform(0.62, 0.78)), (-H, Vector((0.0, 0.0, -CORE - 0.03)))]
        for long, sign in ((left_of, -1.0), (right_of, 1.0)):
            planes.append((base * sign * high + off * long + H * 0.1 * high, here + base * sign * (long - 0.022)))
        face = Side(here + off * high * 0.4, S, T, H, left_of + right_of, high)
        return split_off(planes + face.dress(chance.uniform(-0.035, -0.012), (chance.uniform(-14, 14), chance.uniform(-14, 14)), [(chance.uniform(0, 360), 0.03, 36.0)]))


def strokes(chance, wide, high):
    """How a stone of this size is dressed when nobody says otherwise: (level, lean, [(toward, bite, steep), ...])."""
    pick, some = chance.choice, chance.uniform
    lean = [math.copysign(min(some(3.0, 8.0), math.degrees(math.atan(0.05 / size))), some(-1.0, 1.0)) for size in (wide, high)]
    turn = math.degrees(math.atan2(high, wide))
    corners = [turn, 180.0 - turn, 180.0 + turn, 360.0 - turn]
    chance.shuffle(corners)
    corner = lambda k, bite: (corners[k] + some(-14.0, 14.0), some(*bite), some(44.0, 58.0))
    sides = [0.0, 90.0, 180.0, 270.0]
    chance.shuffle(sides)
    rim = lambda toward: (toward + some(-6.0, 6.0), some(0.05, 0.085), some(42.0, 54.0))
    slope = lambda toward: (toward + some(-24.0, 24.0), some(0.13, 0.20), some(22.0, 30.0))
    if wide > 2.4 * high:
        up = pick((90.0, 270.0))
        kind = pick(("ridge", "rim", "broken"))
        if kind == "ridge":  # split along the grain: a ridge from end to end
            lean[1] = math.copysign(some(4.0, 9.0), 1.0 if up == 270.0 else -1.0)
            made = [(up + some(-5.0, 5.0), some(0.36, 0.54) * high, some(25.0, 32.0)), corner(0, (0.05, 0.08))]
        elif kind == "rim":
            made = [rim(up), slope(pick((0.0, 180.0))), corner(0, (0.04, 0.07))]
        else:
            made = [corner(0, (0.08, 0.13)), corner(1, (0.05, 0.08)), rim(pick((0.0, 180.0)))]
    elif wide > 0.6 or high > 0.45:
        kind = pick(("slope", "hip", "rims"))
        if kind == "slope":
            made = [slope(sides[0]), rim(sides[1]), corner(0, (0.05, 0.10))]
        elif kind == "hip":
            first = some(0.0, 360.0)
            made = [(first, some(0.18, 0.26), some(20.0, 26.0)), (first + some(100.0, 140.0), some(0.16, 0.24), some(22.0, 28.0)), corner(0, (0.04, 0.08))]
        else:
            made = [rim(sides[0]), rim(sides[1]), corner(0, (0.08, 0.14)), corner(1, (0.04, 0.07))]
    else:
        made = [slope(some(0.0, 360.0)), corner(0, (0.04, 0.07))]
    return some(-0.022, 0.040), lean, made


class View:
    """One face of a stone that can be seen: in which `wall`, and its `place` there (rows and columns). `turns`: the sides
    where it goes round a corner, into another view. `ends`: {side: where}, the sides that lie open. `dressed`: (level,
    lean, strokes), else as chance has it; `most`: how far it may stand out."""

    def __init__(self, wall, place, dressed=None, turns=(), ends=None, most=MOST):
        self.wall, self.place, self.dressed, self.turns, self.ends, self.most = wall, place, dressed, turns, ends or {}, most

    def planes(self, chance):
        middle, wide, high = self.wall.middle(*self.place)
        out = [(look, point) for side, look, point in self.wall.joints(self.place, chance) if side not in self.turns and side not in self.ends]
        for side, where in self.ends.items():
            look = {"left": -S, "right": S, "up": T, "down": -T}[side]
            across = T if side in ("left", "right") else S
            out.append((look + across * chance.uniform(-0.025, 0.025), Vector((where if look.x else middle.x, where if look.y else middle.y, 0.0))))
        level, lean, made = self.dressed or strokes(chance, wide, high)
        step, bow = 0.1, self.wall.belly
        here = bow(middle.x, middle.y)
        lean = [d - math.degrees(math.atan((bow(middle.x + step * i, middle.y + step * j) - here) / step)) for d, i, j in ((lean[0], 1, 0), (lean[1], 0, 1))]
        return out + Side(middle, S, T, H, wide, high).dress(level + here, lean, made, self.most)


def block(views, chance, deep=CORE):
    """A stone from all its views, in the places of the first one's wall. If there is only one, it ends in the core,
    each a little deeper than the next, so that no two lie in one plane."""
    home, planes = views[0].wall.frame.inverted(), []
    for view in views:
        over = home @ view.wall.frame
        turn = over.to_3x3()
        planes += [(turn @ look, over @ point) for look, point in view.planes(chance)]
    if len(views) == 1:
        planes.append((-H + S * chance.uniform(-0.03, 0.03) + T * chance.uniform(-0.03, 0.03), H * -(deep + chance.uniform(0.05, 0.12))))
    return split_off(planes)


def feel(stone, spot):
    """Where the face of a stone that still lies in the wall's own places is, straight behind (s, t), and its look."""
    hit, place, look, _face = stone.ray_cast(Vector((spot.x, spot.y, 0.5)), -H)
    if not hit:
        raise RuntimeError("no stone at %s" % [round(c, 2) for c in spot])
    return place, look


def chip(stone, wall, name, side, share, wide, into, deep, lean=0.0):
    """Breaks a flake off the rim of such a stone: at `share` of its `side` (clockwise) a steep step, `deep` at the rim
    and gone `into` the face, from where the scar runs out over `wide` metres (under 0: the other way round)."""
    r0, r1, c0, c1 = wall.stones[name]
    a, b = {"up": ((r0, c0), (r0, c1)), "right": ((r0, c1), (r1, c1)), "down": ((r1, c1), (r1, c0)), "left": ((r1, c0), (r0, c0))}[side]
    a, b = wall.corner(*a), wall.corner(*b)
    along = (b - a).normalized() * math.copysign(1.0, wide)
    outward = H.cross((b - a).normalized())
    place, look = feel(stone, a.lerp(b, share) + along * abs(wide) * 0.3 - outward * (0.02 + into * 0.6))
    rim = a.lerp(b, share) - outward * 0.02
    rim.z = place.z - ((rim.x - place.x) * look.x + (rim.y - place.y) * look.y) / look.z  # the main plane, run on to the rim
    face = shape.Face(rim, out=look, along=along)
    slope = deep / into * (1.0 if face.across.dot(outward) > 0.0 else -1.0)
    kit.cut(stone, shape.put(stone.users_collection[0], face.scoop([(-0.5 * deep, -0.002), (0.0, deep), (0.62 * abs(wide), 0.72 * deep), (abs(wide), -0.002)], lean, slope, into + 0.03), "chip", stone.data.materials[0].name))


def score(stone, wall, name, share, run, deep, lean=0.0):
    """A layer split off across the whole stone, as the axe left it on the beams: a step of 45 degrees at `share` of its
    length, from where the scar runs out over `run` metres (under 0: to the left)."""
    middle, wide, _high = wall.middle(*wall.stones[name])
    place, look = feel(stone, middle + S * wide * (share - 0.5))
    face = shape.Face(place, out=look, along=S * math.copysign(1.0, run))
    kit.cut(stone, shape.put(stone.users_collection[0], face.scoop([(-deep, -0.002), (0.0, deep), (abs(run), -0.002)], lean, 0.0, 0.6), "score", stone.data.materials[0].name))


def core(low, high):
    """What holds the stones: a plain box, seen by nobody."""
    return shape.prism([(low[0], low[1]), (high[0], low[1]), (high[0], high[1]), (low[0], high[1])], low[2], high[2])
