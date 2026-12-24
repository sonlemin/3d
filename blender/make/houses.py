"""The four houses of the town where somebody is awake, each built after a real old house that was measured, drawn or
photographed, and the ways they are put together (class Town; town.py and town_yard.py build with it too).

1. shingled(), high on the left: a farmhouse of Nidwalden, hung with small shingles.
   Drawing: "Thalweil bei Stans", E. Gladbach, Der schweizer Holzstyl, second series, 1883, plate 22, and the section of such
   small roofs in the first series, 1868, plate 24: https://archive.org/details/gri_33125016374163, .../gri_33125016374106
   Photographs, R. Zinggeler: Wolfenschiessen, 1930, https://commons.wikimedia.org/wiki/File:CH-NB_Archive_Rudolf_Zinggeler_EAD-ZING-9251.tif;
   the same address with 9432 (Biberegg, 1929, its walls shingled) and 9282 (Oberiberg), both in the canton beside it.
   Not to be guessed: a small roof under every row of windows, on beam ends and a sill, that ends past the corner; a hood over the
   tip of the gable, on two brackets; the roof's flatter foot; boards with a point before the heads of its beams; shutters that
   slide in two rails; a sill on a row of small arches.
2. lying_logs(), high on the right: a house of the Loetschental, dark squared logs under a low wide roof.
   Drawing with measures: "Kippel, 1543 to 1707", the same work, plates 13 and 16. Photographs, R. Zinggeler, before 1936:
   ...EAD-ZING-5760.tif (Blatten), 5731 (Kippel), 5752 (Weissenried); the joints: https://commons.wikimedia.org/wiki/File:Ballenberg_1111_-_Wohnhaus_von_Blatten_VS_-_Nordansicht.jpg
   Not to be guessed: joints that rise and fall by turns, for a log is thicker at its foot; heads of unequal length at the corners,
   and of the inner walls in the middle of the front; every beam of the roof on a stair of longer and longer logs; poles on the
   roof, stones on the poles; a closet of boards that hangs on the side wall.
3. dry_stone(), near on the left: a stone house of the Verzasca valley.
   Photographs, R. Zinggeler: ...EAD-ZING-15716.tif (Brione, 1934), 15709 (Frasco, 1934), 15740 (Bignasco, one valley on); Brione today:
   https://commons.wikimedia.org/wiki/File:Brione,_Verzasca_15.JPG, .../File:Brione,_Verzasca_14.JPG
   Not to be guessed: a roof of slabs that lie flatter than it slopes, so that its edge is a stair; lime laid round each window like a
   frame, iron bars in it; a thin slab over the window, half as long again as it is; the chimney's little house, its slab, and
   the pointed stone on that; the slab roof over the door.
4. skirted(), near on the right: a log house of Vlkolinec in the Carpathians.
   Photographs: https://commons.wikimedia.org/wiki/File:Fatra_2023_P286_Vlkolinec_house_number_9043.jpg, ...P308..._9061.jpg
   Not to be guessed: the roof runs round the front as a skirt of long shingles, and the gable of boards stands back behind it; clay and
   lime over the logs, so that the joints are soft waves; only the uppermost three logs run out at the corner, each longer.

What was changed on them: the places and sizes of the twelve windows are the game's. No name, year or sign was taken over.
The places of the windows, the lamps before them and the houses round them: town.py.
"""
import math
import pathlib
import random
import sys

import bmesh
from mathutils import Matrix, Vector, bvhtree, noise

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import kit
import shape

SEED = 7
OUT, UP = Vector((0.0, 1.0, 0.0)), Vector((0.0, 0.0, 1.0))
# Stones of the wall that was photographed for `town_stone` (Rustic Stone Wall 02, Poly Haven), read off the sheet that lies on the
# walls: four corners each (top, top, foot, foot), along and up, in centimetres of the 2.2 m after which it repeats. Town.photographed
# raises them out of the wall where they are seen in it, so that the light meets a real edge where the photograph shows one.
STONES = """62 121 92 121 94 110 61 110, 41 103 82 104 85 98 40 96, 106 48 141 50 141 37 105 34, 145 45 175 46 176 37 143 36,
    42 47 104 47 104 34 39 34, 178 47 189 47 192 36 176 35, 183 16 215 13 215 3 181 4, -4 11 24 12 24 2 -5 2,
    162 224 216 222 217 214 160 216, -3 221 39 222 36 214 -2 214, 43 206 115 208 115 196 44 198, -6 192 77 193 75 179 -9 180,
    112 165 144 168 143 155 114 153, 161 167 174 167 175 156 159 156, -1 152 32 153 32 141 -4 142, 40 140 79 139 81 127 43 128,
    80 139 95 140 96 128 82 127, 127 136 177 135 177 128 129 126, 57 151 128 153 126 142 57 142, 129 154 166 156 166 145 131 144,
    167 153 218 154 214 141 167 143, 45 57 117 59 116 48 50 48, 15 47 42 50 42 47 13 44, 39 21 109 21 108 12 39 13,
    54 12 105 12 104 6 55 6, 183 23 213 22 211 14 182 16, 109 18 130 19 129 11 111 10, 131 19 143 18 142 11 130 9,
    136 10 171 11 174 4 135 6, 8 118 40 117 39 110 7 111, 201 115 226 116 227 111 203 107, 174 113 200 114 201 105 174 106,
    185 86 217 84 217 79 187 80, 124 76 164 76 163 68 123 68, 98 68 175 68 176 60 92 58, 2 66 54 67 54 56 2 55,
    141 51 185 56 185 48 143 46, 176 213 182 213 182 203 175 201, 134 197 168 198 169 190 135 189, 14 203 42 203 43 198 14 198,
    149 176 185 179 183 172 150 173, 55 179 82 178 84 171 56 169, 69 162 110 165 112 155 70 153, 182 134 225 135 222 127 182 127,
    33 152 53 153 55 143 35 143, 26 177 54 177 54 170 27 170, 84 177 116 178 115 171 85 170, 77 191 83 191 83 179 76 179,
    84 191 125 190 125 181 84 180, 0 134 40 134 41 128 0 128, 9 127 62 127 62 119 9 119, 41 117 60 117 60 110 40 110,
    94 121 129 121 124 113 96 113, 97 139 103 139 104 128 97 128, 104 139 127 138 127 128 104 128, 91 216 121 214 122 208 91 208,
    145 215 165 215 164 208 146 208, 183 211 199 211 199 203 183 203, 169 202 187 202 180 196 169 196,
    170 195 189 195 189 190 169 190, 190 195 205 194 205 186 190 186, 187 184 208 184 209 176 188 176,
    145 171 160 170 159 156 147 156, 185 168 220 167 220 161 184 160, 154 143 177 140 177 135 155 137,
    132 125 157 126 158 118 132 118, 23 102 39 102 38 96 22 96, 90 105 132 106 132 91 88 92, 133 106 161 106 161 91 133 91,
    40 83 76 82 73 77 40 77, 72 76 113 75 111 69 71 70, 28 75 65 75 64 69 28 69, 56 68 74 68 73 59 56 60, 1 49 15 49 13 44 1 44,
    0 43 31 43 31 35 0 36, 81 27 128 29 128 22 81 22, 17 23 37 23 37 18 17 17, 25 12 54 12 53 4 25 5,
    119 56 142 56 140 50 119 51, 191 76 220 77 220 70 191 70, 191 48 218 48 219 42 191 41, 181 29 220 29 220 24 181 24,
    130 30 162 30 161 25 130 25, 180 68 210 68 209 62 180 62"""
STONES = [[int(v) / 100.0 for v in row.split()] for row in STONES.split(",")]


def mix(a, b, share):
    return a + (b - a) * share


def ease(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3.0 - 2.0 * t)


def beside(ring, l, r, foot, head):
    """What is left of a stone (top, top, foot, foot) beside a frame that covers a part of it: the largest piece, or nothing."""
    (a, b), (low, high) = ((min(v), max(v)) for v in zip(*ring))
    if b <= l or a >= r or high <= foot or low >= head:
        return ring
    size, way = max((((l - a) * (high - low), 0), ((b - r) * (high - low), 1), ((foot - low) * (b - a), 2), ((high - head) * (b - a), 3)))
    keep = (lambda x, z: [min(x, l), z], lambda x, z: [max(x, r), z], lambda x, z: [x, min(z, foot)], lambda x, z: [x, max(z, head)])[way]
    return [keep(x, z) for x, z in ring] if size > 0.0 else None


def within(ring, far):
    """The outline of a stone with each side moved in by its own distance; nothing, if a side has no length left."""
    lines, new = [], []
    for (ax, az), (bx, bz), d in zip(ring, ring[1:] + ring[:1], far):
        way = Vector((bx - ax, bz - az)).normalized()
        lines.append((Vector((ax + way.y * d, az - way.x * d)), way))
    for (a, u), (b, v) in zip(lines[-1:] + lines[:-1], lines):
        cross = u.x * v.y - u.y * v.x
        if abs(cross) < .05:
            return None
        new.append(a + u * (((b - a).x * v.y - (b - a).y * v.x) / cross))
    return new if all((q - p).dot(way) > .012 for p, q, (_at, way) in zip(new, new[1:] + new[:1], lines)) else None


def axes(origin, along, up):
    """A slope's own axes: x along its eave, y up the slope, z off it. Seen from outside x must run to the right."""
    along = Vector(along).normalized()
    out = along.cross(Vector(up)).normalized()
    move = Matrix((along, out.cross(along), out)).transposed().to_4x4()
    move.translation = Vector(origin)
    return move


def settled(panes, seed, much=.03):
    """Old walls bulge and old roofs sag: how far each point of a house has gone from where the carpenter set it. Near a window
    nothing has moved: its place is the game's."""
    noise.seed_set(SEED)                                  # else noise_vector() begins somewhere else in every run, by the clock

    def way(p):
        free = min(math.hypot(max(abs(p.x - x) - w / 2.0, 0.0), max(abs(p.z - z) - h / 2.0, 0.0)) for x, z, w, h in panes)
        n = noise.noise_vector(Vector((p.x * .5 + seed, p.y * .25, p.z * .5 - seed)))
        return Vector((n.x, n.y * .7, n.z)) * (much * 2.0 * ease(.25, .95, free))
    return way


class Town:
    def __init__(self, name):
        self.collection, self.chance = kit.start(name), random.Random(SEED)
        self.parts, self.windows, self.place, self.settle = [], [], Matrix(), None

    def stand(self, x=0.0, y=0.0, z=0.0, turn=0.0, lean=0.0):
        """What is built from here on stands there, turned by `turn` degrees; `lean`: how far it leans to +x, metres for each metre up."""
        crooked = Matrix.Identity(4)
        crooked[0][2] = lean
        self.place = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ crooked
        self.settle = None

    def add(self, solid, material, grain="x", move=None, keep=True):
        """One piece. Its UVs are made before it is moved, so that they run along its own grain."""
        item = shape.put(self.collection, solid, material, material)
        kit.unwrap(item, grain)
        if self.settle:
            item.data.transform(Matrix() if move is None else move)
            for v in item.data.vertices:
                v.co += self.settle(v.co)
            move = None
        item.data.transform(self.place if move is None else self.place @ move)
        if keep:
            self.parts.append(item)
        return item

    # ------------------------------------------------------------------------------------- single pieces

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

    def crooked(self, a, b, wide, thick, material="wood_beam", out=OUT, cuts=2, bend=.02, rough=.006):
        """The same, grown crooked: it wavers `bend` to and fro between its ends."""
        a, b, some = Vector(a), Vector(b), lambda much=rough: self.chance.uniform(-much, much)
        way = (b - a).normalized()
        out = (Vector(out) - way * way.dot(out)).normalized()
        w, t, rings = wide / 2.0, thick / 2.0, []
        for k in range(cuts + 2):
            y, z = (some(bend), some(bend)) if 0 < k <= cuts else (0.0, 0.0)
            rings.append([Vector(((b - a).length * k / (cuts + 1.0) + some(), y + p + some(), z + q + some())) for p, q in ((-w, -t), (w, -t), (w, t), (-w, t))])
        move = Matrix((way, out.cross(way), out)).transposed().to_4x4()
        move.translation = a
        return self.add(shape.solid(rings), material, "x", move)

    def plate(self, points, back, front, material, grain="z", rough=0.004):
        """A flat piece of the wall with the outline `points`, (x, z)."""
        some = lambda: self.chance.uniform(-rough, rough)
        rings = [[Vector((x + some(), y + some(), z + some())) for x, z in points] for y in (back, front)]
        return self.add(shape.solid(rings), material, grain)

    def head(self, x, line, wide, material="wood_beam", rough=.006):
        """The end of a beam that stands out of the wall, or a bracket: its outline from the side, (y, z)."""
        some, w = lambda: self.chance.uniform(-rough, rough), wide / 2.0 * self.chance.uniform(.97, 1.03)
        return self.add(shape.solid([[Vector((at, y + some(), z + some())) for y, z in line] for at in (x - w, x + w)]), material, "y")

    def stone(self, a, b, low, high, back, front, material="stone_gate", inset=.014, ragged=.16):
        """One stone that stands out of the wall: its face is smaller than its bed."""
        some = self.chance.uniform
        rag = min(b - a, high - low) * ragged
        ring = lambda y, k: [Vector((x + some(-rag, rag) - s * k, y + some(-.012, .012), z + some(-rag, rag) * .7 - t * k)) for x, z, s, t in ((a, low, -1, -1), (b, low, 1, -1), (b, high, 1, 1), (a, high, -1, 1))]
        return self.add(shape.solid([ring(back, 0.0), ring(front, inset)]), material, "x")

    def photographed(self, wall, x0, x1, z0, z1, free, face, roof, most):
        """The stones of the photograph nearest to the windows, raised out of their wall by a finger's breadth, so that the light finds
        them. No edge is so steep that it would get an ink line (42 degrees): a line round one stone cuts it out of its course. Where
        two lie side by side they meet in one joint. free: (left, right, foot, top) of what has its own frame, the windows first."""
        found, chance = [], random.Random(SEED)
        for _k in range(279):                                                              # so many throws an older kind of stones took: all that
            self.chance.random()                                                           # is built after them stays as it was
        for i in range(int(x0 // 2.2) - 1, int(x1 // 2.2) + 1):
            for j in range(int(z0 // 2.2) - 1, int(z1 // 2.2) + 1):
                for row in STONES:
                    ring = [[min(max(x + 2.2 * i, x0), x1), max(z + 2.2 * j, z0)] for x, z in zip(row[::2], row[1::2])]
                    for frame in free:
                        ring = ring and beside(ring, *frame)
                    if ring:
                        (a, b), (low, high) = ((min(v), max(v)) for v in zip(*ring))
                        if b - a > .14 and high - low > .055 and high < min(roof(a), roof(b)):
                            near = min(math.hypot(max(l - b, a - r, 0.0), max(foot - high, low - head, 0.0)) for l, r, foot, head in free[:3])
                            found.append((near - .3 * (b - a), ring))                      # a long one shows from further off
        rings = [ring for _near, ring in sorted(found)[:most]]
        steps = [[3.8, 2.2, 2.2, 2.2] for _ring in rings]                                  # top, end, foot, begin: how far in for each metre out
        for p, one in zip(rings, steps):
            for q, two in zip(rings, steps):
                tall, long = min(p[1][1] - p[2][1], q[0][1] - q[3][1]), min(p[2][0] - p[3][0], q[1][0] - q[0][0])
                if p is q or tall < .03 or long < .06:
                    continue
                gap = max(abs(q[0][0] - p[1][0]), abs(q[3][0] - p[2][0]))
                if gap < .08 and min(p[1][1], q[0][1]) - max(p[2][1], q[3][1]) > tall * .2:
                    one[1] = two[3] = 3.0
                    for a, b in ((1, 0), (2, 3)) if gap < .035 else ():
                        p[a][0] = q[b][0] = (p[a][0] + q[b][0]) / 2.0
                shared = max(p[3][0], q[0][0]), min(p[2][0], q[1][0])
                foot, top = ((lambda x, a=a, b=b: mix(a[1], b[1], min(max((x - a[0]) / (b[0] - a[0]), 0.0), 1.0))) for a, b in ((p[3], p[2]), (q[0], q[1])))
                gap = abs(foot(sum(shared) / 2.0) - top(sum(shared) / 2.0))
                if shared[1] - shared[0] > .02 and gap < .07:
                    one[2] = 3.0
                    if gap > .03 or shared[1] - shared[0] < long * .5:
                        continue
                    if long == p[2][0] - p[3][0]:                                          # the shorter one gives way
                        p[3][1], p[2][1] = top(p[3][0]), top(p[2][0])
                    else:
                        q[0][1], q[1][1] = foot(q[0][0]), foot(q[1][0])
        inside, plain = self.place.inverted(), self.settle
        tree = bvhtree.BVHTree.FromPolygons([inside @ v.co for v in wall.data.vertices], [tuple(f.vertices) for f in wall.data.polygons])

        def lie(co):                                                                       # on the wall as it has settled; y is how far out of it
            spot = Vector((co.x, face, co.z))
            spot += plain(spot)
            hit = tree.ray_cast(Vector((spot.x, 1.0, spot.z)), -OUT)[0]
            return Vector((spot.x, (hit.y if hit else face) + co.y, spot.z)) - co

        self.settle, sunk = lie, []                                                         # sunk: how deep the back of each lies in the wall. No two that
        for ring, step in zip(rings, steps):                                               # overlap there lie in one plane
            tall = min(ring[0][1] - ring[3][1], ring[1][1] - ring[2][1])
            if tall < .035:
                continue
            box = [f(p[k] for p in ring) for f in (min, max) for k in (0, 1)]
            taken = {deep for deep, other in sunk if all(box[k] < other[k + 2] + .08 and other[k] < box[k + 2] + .08 for k in (0, 1))}
            sunk.append((min(set(range(12)) - taken), box))
            less, out = .0034 * sunk[-1][0], min(chance.uniform(.013, .019), .12 * tall)
            while not (upper := within(ring, [less + out * far for far in step])) and out > .004:
                out *= .8
            if upper:
                deep = -.007 - .0026 * sunk[-1][0]
                self.add(shape.solid([[Vector((x, .002 + h, z)) for x, z in line] for h, line in ((deep, within(ring, [less + deep * far for far in step])), (out, upper))]), "town_stone", "x")
        self.settle = plain

    def boulder(self, x, y, z, long, deep, high, material="stone_gate", sides=6, turn=0.0, near=True):
        """A stone that lies on something: broader below than on top, no two sides alike. near: one looks at it."""
        some, rings = self.chance.uniform, []
        for up, size in ((0.0, .86), (.55, 1.0), (1.0, .62)) if near else ((0.0, 1.0), (1.0, .66)):
            ring = []
            for k in range(sides):
                way, far = math.tau * k / sides + turn, size * some(.82, 1.08)
                ring.append(Vector((x + math.cos(way) * long / 2.0 * far, y + math.sin(way) * deep / 2.0 * far, z + high * (up + some(-.07, .07)))))
            rings.append(ring)
        return self.add(shape.solid(rings), material, "x")

    # ------------------------------------------------------------------------------------- walls and roofs

    def mass(self, line, back, front, material="town_dark"):
        """What is behind everything: the outline (x, z) of the whole house, from its back to its front."""
        return self.add(shape.prism(line, back, front, "y"), material, "y")

    def wall(self, xs, zs, roof, back, holes=(), material="town_stone", front=None):
        """A wall in one piece: a net of lines over its face, cut off under roof(x). holes: (left, right, foot, top, how far back
        its floor lies, how much smaller that is): the niche of a window or a door. front(x, z): how far the face stands out."""
        net, spots = bmesh.new(), {}

        def spot(i, j):
            z = min(zs[j], roof(xs[i]))
            key = (i, round(z, 4))
            if key not in spots:
                spots[key] = net.verts.new((xs[i], front(xs[i], z) if front else 0.0, z))
            return spots[key]

        def inside(i, j):
            return any(l < (xs[i] + xs[i + 1]) / 2.0 < r and foot < (zs[j] + zs[j + 1]) / 2.0 < top for l, r, foot, top, *_rest in holes)

        for i in range(len(xs) - 1):
            for j in range(len(zs) - 1):
                ring = [] if inside(i, j) else [spot(i, j), spot(i + 1, j), spot(i + 1, j + 1), spot(i, j + 1)]
                ring = [v for k, v in enumerate(ring) if v is not ring[k - 1]]
                if len(ring) > 2:
                    net.faces.new(ring)
        for l, r, foot, top, deep, small in holes:
            middle, floor = Vector(((l + r) / 2.0, 0.0, (foot + top) / 2.0)), {}
            rim = [e for e in net.edges if e.is_boundary and all(l - .001 < v.co.x < r + .001 and foot - .001 < v.co.z < top + .001 for v in e.verts)]
            for e in rim:
                for v in e.verts:
                    if v not in floor:
                        floor[v] = net.verts.new((middle.x + (v.co.x - middle.x) * small, deep, middle.z + (v.co.z - middle.z) * small))
                a, b = e.verts
                net.faces.new((a, b, floor[b], floor[a]))
            bmesh.ops.holes_fill(net, edges=list(dict.fromkeys(e for v in floor.values() for e in v.link_edges if e.is_boundary)), sides=0)
        got = bmesh.ops.extrude_edge_only(net, edges=[e for e in net.edges if e.is_boundary])["geom"]
        for v in got:
            if isinstance(v, bmesh.types.BMVert):
                v.co.y = back
        bmesh.ops.holes_fill(net, edges=[e for e in got if isinstance(e, bmesh.types.BMEdge) and e.is_boundary], sides=0)
        rings = []                                                                     # Blender gives the faces back in another order each time:
        for face in net.faces:                                                         # they are laid down once more, sorted, so that every run builds the same
            ring = [tuple(v.co) for v in face.verts]
            start = ring.index(min(ring))
            rings.append(ring[start:] + ring[:start])
        net.free()
        net, spots = bmesh.new(), {}
        for ring in sorted(rings):
            for p in ring:
                if p not in spots:
                    spots[p] = net.verts.new(p)
            net.faces.new([spots[p] for p in ring])
        net.normal_update()
        bmesh.ops.triangulate(net, faces=net.faces)
        bmesh.ops.recalc_face_normals(net, faces=net.faces)
        return self.add(net, material, "x")

    def cover(self, frame, left, right, edges, split=1, thick=.05, lap=.12, material="town_roof", rough=.02, grain="x", loose=.3):
        """Shingles, boards or slabs in courses that lie on each other like scales, on a slope (axes()). left, right: where a
        course begins and ends, numbers or functions of the way up; edges: the lower edge of every course, and the top; split:
        into how many pieces a course is cut, one number or one for each."""
        some = self.chance.uniform
        begin, end = (f if callable(f) else (lambda _t, at=f: at) for f in (left, right))
        for k, (low, high) in enumerate(zip(edges, edges[1:])):
            count, top = split[min(k, len(split) - 1)] if isinstance(split, (tuple, list)) else split, min(high + lap, edges[-1] + .004 * k)
            cuts = [0.0] + sorted((i + some(-.28, .28)) / count for i in range(1, count)) + [1.0]
            shift = some(.3, 1.0) * rough * (-1 if k % 2 else 1)                            # no two courses end in one line
            for a, b in zip(cuts, cuts[1:]):
                down, rise, tilt = some(-rough, rough), some(0.0, loose) * thick, some(-loose, loose) * thick
                rings = []
                for t, under, over in ((low + down, 0.0 if k == 0 else thick * .85, thick * 1.9 + rise), (top, -.004, thick * .8)):
                    x0, x1 = mix(begin(t), end(t), a) + (.004 if a else shift), mix(begin(t), end(t), b) + (-.004 if b < 1.0 else shift)
                    slant = some(-rough, rough) * .5 if t < top else 0.0
                    rings.append([Vector((x0, t - slant, under)), Vector((x1, t + slant, under + tilt * .3)), Vector((x1, t + slant, over + tilt)), Vector((x0, t - slant, over))])
                self.add(shape.solid(rings), material, grain, frame)

    def boards(self, x0, x1, low, high, wall, holes=(), wide=.22, batten=None, hang=0.0, material="wood_board", thick=.05):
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
                        self.plate(corners, wall - thick, wall + some(-.010, .010), material)
                        if batten and top is None and roof(b) - foot > .2 and b < x1 - .05 and not any(abs(b - hole[0]) < .02 for hole in holes):
                            self.timber((b, wall + .014, foot + .02), (b + some(-.01, .01), wall + .014, roof(b) - .03), some(.050, .070), .034, batten, OUT, .016, .002)

    def lying(self, lines, spans, wall, back=-.17, bulge=.012, round_=.02, material="wood_board", mids=1, grain="x"):
        """A wall of lying logs. lines: the joints from below upward, each a function of x; spans(k): from where to where the log
        k reaches: numbers, or functions of the height (under a roof). round_: how deep the joints lie. Behind, a log is only a wedge."""
        some = self.chance.uniform
        for k, (low, high) in enumerate(zip(lines, lines[1:])):
            for a, b in spans(k):
                face, waves, rings = some(-bulge, bulge), [some(-.006, .006) for _k in range(8)], []
                edge = min(round_ * 1.25, .07)
                ends = [f if callable(f) else (lambda _z, at=f: at) for f in (a, b)]
                middle = (low(0.0) + high(0.0)) / 2.0
                long = ends[1](middle) - ends[0](middle)
                count = 2 + (mids if long > 1.4 else 0)
                for i in range(count):
                    share, ring = i / (count - 1.0), []
                    x = mix(ends[0](middle), ends[1](middle), share)
                    z0, z1 = low(x) + .002, high(x) - .002
                    for y, z in ((back, (z0 + z1) / 2.0), (wall - round_, z0), (wall + face, z0 + edge + waves[i]), (wall + face * .6, z1 - edge + waves[i + 3]), (wall - round_, z1)):
                        at = mix(ends[0](z), ends[1](z), share)
                        ring.append(Vector((at, y + (waves[i + 4] if y > back else 0.0), z)))
                    rings.append(ring)
                self.add(shape.solid(rings), material, grain)

    def split_wood(self, x0, x1, low, high, front, materials=("wood_beam", "town_wall", "wood_beam", "town_wall", "wood_board"), deep=.26, size=(.125, .235)):
        """Split wood, its ends toward the bridge: halves, quarters and thin whole ones, as they come. They touch only here and there: between them it is black."""
        some, pick, z = self.chance.uniform, self.chance.random, low
        while z < high - .07:
            x, tall = x0 + some(0, .03), some(.125, .165)
            while x < x1 - .07:
                wide = min(some(*size), x1 + .02 - x)
                kind, turn = pick(), some(-.16, .16)
                if wide < tall * 1.12:                                                                # a whole one
                    line = [(math.cos(math.tau * (k + .3) / 7) * .5, math.sin(math.tau * (k + .3) / 7) * .5) for k in range(7)]
                elif kind < .5:                                                                       # half of one, its flat side up or down
                    side = 1.0 if kind < .3 else -1.0
                    line = [(-.50, -.42 * side), (.50, -.42 * side), (.40, .16 * side), (.06, .47 * side), (-.36, .24 * side)]
                else:                                                                                 # a quarter: two split sides and the round one
                    side = 1.0 if kind < .75 else -1.0
                    line = [(-.48 * side, -.46), (.49 * side, -.44), (.36 * side, .08), (.02, .38), (-.44 * side, .48)]
                line = [Matrix.Rotation(turn, 2) @ Vector((p * (wide - .016), q * (tall - .008))) for p, q in line]
                if sum(a.x * b.y - b.x * a.y for a, b in zip(line, line[1:] + line[:1])) < 0.0:
                    line.reverse()
                slant, y = Vector((some(-.22, .22), some(-.16, .26))), front + some(-.030, .022)      # each is sawn off a little askew
                middle = Vector((x + wide / 2.0, z + tall / 2.0 + some(-.006, .006)))
                rings = [[Vector((middle.x + p.x, at + (p.dot(slant) if at == y else 0.0), middle.y + p.y)) for p in line] for at in (y, y - deep)]
                self.add(shape.solid(rings), self.chance.choice(materials), "y")
                x += wide
            z += tall * .985

    # ------------------------------------------------------------------------------------- windows

    def pane(self, x, z, wide, high, wall):
        """What shines. Its place, size and order are the game's."""
        w, h = wide / 2.0, high / 2.0
        self.windows.append(self.add(shape.prism([(x - w - .012, z - h - .012), (x + w + .012, z - h - .012), (x + w + .012, z + h + .012), (x - w - .012, z + h + .012)], wall - .195, wall - .160, "y"), "window_lit", "x", keep=False))

    def bars(self, x, z, wide, high, wall, upright=(0.0,), across=(-.167, .167), thick=.045, material="wood_board"):
        """The wood between the glass, black before the light. upright, across: their places, as shares of the window."""
        w, h = wide / 2.0, high / 2.0
        for share in upright:
            self.timber((x + wide * share, wall - .125, z - h - .01), (x + wide * share, wall - .125, z + h + .01), thick * 1.15, .05, material, rough=.003)
        for share in across:
            self.timber((x - w - .01, wall - .1235, z + high * share), (x + w + .01, wall - .1235, z + high * share), thick, .034, material, rough=.003)

    def casing(self, x, z, wide, high, wall, side=.10, splay=.05, proud=.035, material="wood_beam", ears=.05, head=None, sill=None):
        """A frame of boards. Its inner edges are cut slanting, so that the light falls on them, its outer ones are planed off, so
        that the pen finds them (tools/ink.py draws a fold of more than 42 degrees). head, sill: their outlines from the
        side, (out from the wall, up from the window's upper edge or down from its lower one)."""
        w, h, some = wide / 2.0, high / 2.0, self.chance.uniform
        head = head or ((-.218, 0.0), (-.145, 0.0), (proud, splay), (proud + .006, splay + side - .018), (proud - .028, splay + side), (-.218, splay + side))
        sill = sill or ((-.224, 0.0), (-.145, 0.0), (proud + .05, .035), (proud + .08, .06), (proud + .07, .12), (-.224, .12))
        for way in (-1, 1):
            far = splay + side + some(-.008, .008)
            line = [(x + way * (w + a), wall + b) for a, b in ((0, -.212), (0, -.145), (splay, proud - .008), (far, proud), (far + .020, proud - .034), (far + .020, -.212))]
            self.add(shape.prism(line, z - h - .05, z + h + splay + .02), material, "z")
        some_x = lambda: some(-.012, .012)
        self.add(shape.solid([[Vector((at, wall + a, z + h + b)) for a, b in head] for at in (x - w - splay - side - ears + some_x(), x + w + splay + side + ears + some_x())]), material, "x")
        self.add(shape.solid([[Vector((at, wall + a, z - h - b)) for a, b in sill] for at in (x - w - splay - side - ears + some_x(), x + w + splay + side + ears + some_x())]), material, "x")

    def leaf(self, a, b, out_a, out_b, low, high, count=3, material="wood_board", ledges=(.17, .80), ledge="wood_beam", drop=0.0):
        """A shutter: upright boards on two ledges, from (x, y) a to b. drop: it hangs askew by so many degrees."""
        a, b = Vector((a, out_a, 0.0)), Vector((b, out_b, 0.0))
        way = (b - a).normalized()
        face = way.cross(UP) if way.cross(UP).y > 0.0 or abs(way.cross(UP).y) < .2 and way.cross(UP).x > 0.0 else -way.cross(UP)
        stand, some, long = self.place, self.chance.uniform, (b - a).length
        hinge = a + UP * mix(low, high, ledges[1])
        self.place = stand @ Matrix.Translation(hinge) @ Matrix.Rotation(math.radians(drop), 4, face) @ Matrix.Translation(-hinge)
        for k in range(count):
            at = a + way * long * (k + .5) / count
            self.timber(at + UP * (low + some(-.015, .015)), at + UP * (high + some(-.015, .015)), long / count - .018, .030, material, face, 0.0, .003)
        for share in ledges:
            z = mix(low, high, share)
            self.timber(a + way * .015 + face * .030 + UP * z, b - way * .015 + face * .030 + UP * (z + some(-.01, .01)), .085, .032, ledge, face)
        self.place = stand


# ------------------------------------------------------------------------------------------------ 1. high left

def shingled(town):
    """Hung with small shingles from top to bottom, so that no log shows; a small roof under each row of windows."""
    some = town.chance.uniform
    panes = ((0.0, 11.60, .8, 1.1), (1.15, 9.3, .9, 1.35), (-1.15, 9.3, .9, 1.35))
    top, kink, foot, half = 13.46, (1.66, 11.86), (3.04, 10.98), 2.30
    town.stand(7.6, -1.0, 0.0, 9.0)
    town.settle = settled(panes, 3.0, .025)
    steep, flat = (top - kink[1]) / kink[0], (kink[1] - foot[1]) / (foot[0] - kink[0])
    deck = lambda x: top - abs(x) * steep if abs(x) <= kink[0] else kink[1] - (abs(x) - kink[0]) * flat
    town.mass([(-2.2, -1.2), (2.2, -1.2), (2.2, deck(2.2) - .10), (1.66, deck(1.66) - .10), (0, top - .12), (-1.66, deck(1.66) - .10), (-2.2, deck(2.2) - .10)], -5.8, -.275)
    niche = [(x - w / 2 - .06, x + w / 2 + .06, z - h / 2 - .06, z + h / 2 + .06, -.235, 1.0) for x, z, w, h in panes]
    town.wall([-half, -1.66, -.64, -.46, 0, .46, .64, 1.66, half], [7.5, 8.565, 10.035, 10.99, 12.21, 12.8, 13.4],
              lambda x: deck(x) - .07, -.26, niche, "town_shingle")

    # windows: light frames in the dark wall, a cornice, a sill that stands on small arches; a rail at three eighths from the top
    cornice = ((-.218, 0.0), (-.145, 0.0), (.035, .05), (.04, .13), (.10, .155), (.115, .19), (.03, .215), (-.218, .20))
    sill = ((-.224, 0.0), (-.145, 0.0), (.09, .03), (.13, .05), (.12, .10), (-.224, .10))
    for number, (x, z, w, h) in enumerate(panes):
        town.pane(x, z, w, h, 0.0)
        town.casing(x, z, w, h, 0.0, .10, .05, .035, "wood_beam", .05, cornice, sill)
        town.bars(x, z, w, h, 0.0, (0.0,), (.125,), .048)
        a, b, low = x - w / 2 - .17, x + w / 2 + .17, z - h / 2 - .095
        arches = [(b, low), (a, low), (a, low - .10)]
        for k in range(4):
            left = mix(a, b, k / 4.0)
            arches += [(left + .03, low - .11), (left + (b - a) * .08, low - .055), (left + (b - a) * .17, low - .055), (left + (b - a) / 4 - .03, low - .11)]
        town.plate(arches[:3] + arches[3:] + [(b, low - .10)], -.05, .045 + .002 * number, "wood_beam", "x", .002)

    # shutters that slide in rails of their own; one is gone, one has jumped out of its groove
    for a, b, z in ((-.555, .20, 10.075), (-.545, .22, 8.545), (-2.24, -1.755, 10.07), (-2.25, -1.75, 8.55), (-1.28, -.56, 12.165), (-1.44, -.56, 11.005)):
        town.timber((a, .035, z), (b, .035, z + some(-.008, .008)), .065, .085, "wood_beam", OUT, .0, .004)
    town.leaf(-.53, -.07, .042, .040, 8.575, 10.05, 3)
    town.leaf(-2.21, -1.77, .038, .042, 8.58, 10.04, 3, drop=2.5)
    town.leaf(-1.12, -.57, .040, .042, 11.03, 12.05, 3)

    small_roof(town, -2.62, 2.64, .84, 10.74, 10.20, (-2.40, -1.62, -.66, .10, .72, 1.62, 2.42))
    small_roof(town, -2.66, 2.60, .88, 8.40, 7.86, (-2.38, -1.60, -.80, .02, .84, 1.64, 2.38))

    # the roof: steep, with a flatter foot; a hood cuts off the tip of its overhang
    front, back, tip, lip = .92, -6.1, 12.70, .98
    at_front = lambda z: front if z < tip else front - (z - tip) / (top - tip) * (front - .10)
    for side in (1, -1):
        for (x0, z0), (x1, z1), edges in ((kink, (0.0, top), (0.0, .47, .92, 1.39, 1.86, 2.33)), (foot, kink, (0.0, .40, .80, 1.21, 1.64))):
            long = math.hypot(x0 - x1, z1 - z0)
            frame, high = axes((side * x0, 0.0, z0), (0, side, 0), (side * (x1 - x0), 0, z1 - z0)), lambda t, z0=z0, z1=z1, long=long: at_front(mix(z0, z1, t / long))
            begin, end = (back, high) if side > 0 else (lambda t, high=high: -high(t), -back)
            town.cover(frame, begin, end, [e * long / edges[-1] for e in edges], 1, .050, .14, "town_roof", .025)
        under = lambda x, y, low: Vector((side * x, y, deck(x) - low))
        for (x0, x1) in ((kink[0] + .02, .74), (foot[0] - .06, kink[0] - .02)):     # what one sees from below: boards, a rafter, the last pair of rafters, the edge
            town.timber(under(x0, .40, .035), under(x1, .40, .035), .98, .024, "wood_board", (-side, 0, -1.2))
            town.timber(under(x0, .26, .10), under(x1, .26, .10), .09, .11, "wood_beam", (-side, 0, -1.2))
            town.timber(under(x0, .73, .115), under(x1, .73, .115), .12, .14, "wood_beam", (-side, 0, -1.2), .02)
            town.timber(under(x0 + .05, .870 + .01 * x1, .09), under(x1, .870 + .01 * x1, .09), .20, .035, "wood_beam", OUT, 0.0, .006)
        for x, drop, reach in ((1.12, .0, .60), (2.18, .0, .66)):                   # a beam's head on a bracket, before it a board with a point
            z = deck(x) - .20
            town.head(side * x, [(-.1, z - .17), (.70, z - .17), (.78, z - .10), (.78, z), (-.1, z)], .16)
            town.head(side * x, [(-.1, z - .74), (.05, z - .72), (.10, z - .52), (.22, z - .40), (.42, z - .33), (reach, z - .24), (reach, z - .165), (-.1, z - .165)], .13)
            town.plate([(side * x - .10, z + .02), (side * x + .10, z + .02), (side * x + .10, z - .34), (side * x + .045, z - .40), (side * x, z - .52), (side * x - .045, z - .40), (side * x - .10, z - .34)], .80, .835, "wood_beam", "z", .003)
    wide, long = .82, math.hypot(lip - .10, top - tip)
    town.cover(axes((wide, lip, tip - .03), (-1, 0, 0), (0, .10 - lip, top - tip + .05)), lambda t: wide * .96 * t / long, lambda t: wide * (2.0 - .96 * t / long), [0.0, .27, .56, .84, long], (6, 4, 3, 1), .040, .10, "town_shingle", .018)
    town.timber((-.80, lip - .10, tip - .085), (.80, lip - .10, tip - .08), .12, .13, "wood_beam", OUT, .02)
    town.plate([(-.70, tip - .13), (.70, tip - .13), (.70, tip - .40), (.56, tip - .42), (.46, tip - .30), (.28, tip - .22), (0, tip - .19), (-.28, tip - .22), (-.46, tip - .30), (-.56, tip - .42), (-.70, tip - .40)], .74, .78, "wood_board", "x", .003)
    for x in (-.60, .61):
        town.head(x, [(-.1, tip - .80), (.03, tip - .80), (.09, tip - .62), (.20, tip - .56), (.34, tip - .50), (.40, tip - .36), (.56, tip - .32), (.82, tip - .24), (.84, tip - .13), (-.1, tip - .13)], .13)
    for a, b in ((.06, -2.6), (-2.55, back)):
        town.timber((0, a, top + .06), (0, b, top + .05), .26, .11, "town_roof", UP, .03, .015)
    chimney(town, 1.165, -3.83, 11.6, 13.28, .62, .58, "town_wall", "boards")


def small_roof(town, x0, x1, out, top, low, joists):
    """The small roof over a row of windows: short rafters lean on the wall and stand on a sill, the sill lies on beam ends."""
    some, long, rise = town.chance.uniform, math.hypot(out, top - low), (top - low) / out
    frame = axes((x1, out, low), (-1, 0, 0), (0, -out, top - low))
    town.cover(frame, 0.0, x1 - x0, [-.02, .26, .55, long + .02], (11, 6, 2), .032, .12, "town_shingle", .020)
    town.timber((x0 + .02, out / 2 + .01, (top + low) / 2 - .038), (x1 - .02, out / 2 + .01, (top + low) / 2 - .038), long - .06, .025, "wood_board", (0, -rise, -1))
    town.crooked((x0 + .10, out - .25, low + .25 * rise - .115), (x1 - .10, out - .25, low + .25 * rise - .115), .13, .14, "wood_beam", OUT, 2, .010)
    for x in joists:
        z = low + .25 * rise - .185 + some(-.01, .01)
        far = out - .12 + some(-.03, .03)
        town.head(x, [(-.12, z - .15), (far - .13, z - .15), (far, z - .05), (far, z), (-.12, z)], .135)


# ------------------------------------------------------------------------------------------------ 2. high right

def lying_logs(town):
    """Black squared logs, light frames, and a wide low roof that poles and stones hold down."""
    some = town.chance.uniform
    panes = ((0.0, 11.5, .8, 1.0), (1.15, 9.4, .9, 1.35), (-1.15, 9.4, .9, 1.35))
    half, top, steep, over = 2.62, 12.95, .445, 3.66
    town.stand(-8.5, -1.5, 0.0, -12.0)
    town.settle = settled(panes, 11.0, .022)
    deck = lambda x: top - abs(x) * steep
    town.mass([(-2.46, 6.3), (2.46, 6.3), (2.46, deck(2.46) - .16), (0, top - .16), (-2.46, deck(2.46) - .16)], -6.4, -.20)
    town.mass([(-2.60, -1.2), (2.58, -1.2), (2.56, 6.6), (-2.56, 6.6)], -6.3, .02, "town_dark")

    # the joints: a log is thicker at its foot, and they lie with their feet by turns to the left and to the right
    heights = (6.50, 6.92, 7.36, 7.74, 8.20, 8.655, 9.00, 9.28, 9.72, 10.145, 10.46, 10.925, 11.24, 11.52, 11.80, 12.075, 12.42, 12.80)
    tilts = [(.012 if k % 2 else -.012) * some(.6, 1.3) if z not in (8.655, 10.145, 10.925, 12.075) else 0.0 for k, z in enumerate(heights)]
    lines = [lambda x, z=z, t=t: z + x * t + .008 * math.sin(x * 1.9 + z * 5.0) * (t != 0.0) for z, t in zip(heights, tilts)]
    roof = lambda side, more=0.0: (lambda z: side * min(half + .02, max(.04, (top - .10 - z) / steep + more)))

    def spans(k):
        low, high = heights[k], heights[k + 1]
        a, b = (-half - some(.09, .19), half + some(.09, .19)) if high < deck(half) - .1 else (roof(-1, .02 * (k % 2)), roof(1, .02 * (k % 2)))
        if 8.6 < low < 10.1:
            return [(a, -1.645), (-.655, .655), (1.645, b)]
        if 10.9 < low < 12.0:
            return [(a, -.445), (.445, b)]
        return [(a, b)]

    town.lying(lines, spans, 0.0, -.18, .010, .036, "wood_board", 1)

    # the ends of the other walls: at the corners one on every log, in the middle pairs over and under the windows
    for side in (-1, 1):
        halves = [(low + high) / 2.0 for low, high in zip(heights[2:13], heights[3:14])]      # they lie half a log higher than those of the front
        for low, high in zip(halves, halves[1:]):
            long = some(.07, .20)
            town.head(side * (half - .075), [(-.1, low + .012), (long, low + .015), (long + some(-.02, .02), high - .015), (-.1, high - .012)], .14, "wood_beam" if some(0, 1) < .3 else "wood_board", .004)
    for x, z, long in ((.02, 10.30, .24), (.0, 10.62, .17), (.03, 8.42, .22), (-.01, 8.08, .16), (-2.08, 10.32, .20), (2.05, 10.30, .22), (1.98, 8.40, .18), (-2.02, 8.40, .20)):
        town.head(x, [(-.1, z - .12), (long - .10, z - .12), (long - .02, z - .05), (long, z + .04), (long - .03, z + .13), (-.1, z + .13)], .15, "wood_beam")

    # windows: narrow light frames, flush with the logs, six panes; a shelf on a bracket under one pair
    for x, z, w, h in panes:
        town.pane(x, z, w, h, 0.0)
        town.casing(x, z, w, h, 0.0, .065, .045, .022, "wood_beam", .030, None, ((-.224, 0.0), (-.145, 0.0), (.05, .03), (.075, .045), (.07, .085), (-.224, .085)))
        town.bars(x, z, w, h, 0.0, (0.0,), (-.167, .167), .036)
    town.timber((.62, .17, 8.40), (1.74, .17, 8.415), .30, .045, "wood_beam", UP, .0, .008)
    for x in (.80, 1.56):
        town.head(x, [(-.05, 8.10), (.05, 8.13), (.10, 8.25), (.26, 8.34), (.27, 8.385), (-.05, 8.385)], .07, "wood_board")
    for x, w in ((.80, .22), (1.10, .17), (1.42, .24)):                              # what stands on it over night: three clay pots
        town.add(shape.lathe([(.055, 0.0), (w * .42, .10), (w * .36, .16)], 6, start=x), "stone_landing", "z", Matrix.Translation((x, .20, 8.43)))
    town.leaf(-1.66, -2.18, .05, .10, 8.74, 10.07, 3, ledges=(.2, .8), drop=-1.5)

    # the roof stands out a metre; each of its beams lies on a stair of logs
    for x, steps in ((0.0, 1), (1.34, 2), (-1.34, 2), (half - .06, 2), (.06 - half, 2)):
        z = deck(x) - .155
        town.head(x, [(-.1, z - .24), (.86, z - .24), (.94, z - .15), (.94, z), (-.1, z)], .19)
        for k in range(steps):
            z, far = z - (.245 if k == 0 else .20), .66 - .24 * k + some(-.02, .02)
            town.head(x, [(-.1, z - .20), (far - .15, z - .20), (far - .04, z - .13), (far, z - .02), (far - .01, z + .01), (-.1, z + .01)], .17 - .02 * k)
    for side in (1, -1):
        frame = axes((side * over, 0.0, deck(over)), (0, side, 0), (-side, 0, steep))
        long = math.hypot(over, over * steep)
        ends = (lambda y0, y1: (y0, y1)) if side > 0 else (lambda y0, y1: (-y1, -y0))
        town.cover(frame, *ends(.04, 1.06), [-.03, .62, 1.26, 1.92, 2.60, 3.28, long + .05], 1, .062, .26, "wood_board", .045, "y", .5)
        town.cover(frame @ Matrix.Translation((0, 0, -.04)), *ends(-6.6, .09), [0.0, 2.0, long + .03], 1, .060, .20, "town_roof", .02)
        under = lambda x, y, low: Vector((side * x, y, deck(x) - low))
        town.timber(under(over - .06, .585, .030), under(.02, .585, .030), .89, .026, "wood_board", (-side * steep, 0, -1))
        for y, thick in ((.82, .10), (.30, .09)):                                      # rafters, hardly squared
            town.crooked(under(over + .06, y, .10), under(.02, y + some(-.04, .04), .10), thick, thick, "wood_beam", (0, 0, -1), 1, .022)
        for number, x in enumerate((.62, 1.86, 3.12)):                                # poles along the roof, and what lies on them
            z = deck(x) + .20
            town.add(shape.tube([Vector((side * x + some(-.05, .05), y, z + some(-.02, .02))) for y in (1.26 + some(-.10, .12), -6.4)], .055, 6), "wood_beam", "y")
            size = some(.38, .52)                                                         # the biggest lie over the edge of the gable
            town.boulder(side * (x - .20 - .06 * number) + some(-.05, .05), .84 + some(-.06, .06), z - .10, size, size * .7, size * .50, "stone_gate", 5, some(0, 1), False)
    chimney(town, 1.5, -3.2, 11.6, 13.2, .74, .66, "stone_gate", "slabs")

    # on the side to the gate a closet of boards hangs on the wall; on the other a gallery
    town.boards(2.70, 3.44, 8.52, lambda x: 10.55 - (x - 2.70) * .42, -.52, wide=.19, hang=.05, material="wood_board")
    town.mass([(2.66, 8.62), (3.40, 8.62), (3.40, 10.18), (2.66, 10.46)], -1.62, -.565, "town_dark")
    town.timber((2.60, -1.05, 10.63), (3.62, -1.05, 10.18), 1.26, .05, "town_roof", UP, .0, .015)
    town.timber((2.60, -.565, 8.55), (3.52, -.565, 8.55), .13, .13, "wood_beam")
    town.timber((2.66, -.62, 7.55), (3.32, -.62, 8.50), .11, .11, "wood_beam")
    for x in (-3.42, -3.40):
        y = -.35 if x < -3.41 else -2.6
        town.timber((x, y, 7.3), (x + .04, y, deck(3.4) - .10), .12, .12, "wood_board")
    for z in (8.52, 9.36):
        town.crooked((-2.55, -.35, z), (-3.62, -.35, z + .02), .10, .09, "wood_beam", OUT, 1, .012)
        town.timber((-3.42, -.2, z), (-3.42, -2.8, z), .10, .09, "wood_board", UP)
    town.timber((-3.00, -.3, 8.46), (-3.00, -2.8, 8.46), .84, .06, "wood_board", UP)


# ------------------------------------------------------------------------------------------------ 3. near left

def dry_stone(town):
    """Stone from the ground to the ridge, and slabs of stone on it; lime round its windows."""
    some = town.chance.uniform
    panes = ((1.68, 3.17, .66, .98), (2.3, 1.50, .70, 1.15), (.9, 1.50, .70, 1.15))
    left, right, ridge, top, steep, face = 5.02, .22, 2.62, 5.12, .72, .18
    town.stand(lean=.010)
    town.settle = settled(panes, 21.0, .035)
    deck = lambda x: top - abs(x - ridge) * steep
    town.mass([(.30, -1.0), (4.94, -1.0), (4.94, deck(4.94) - .16), (ridge, top - .18), (.30, deck(.30) - .16)], -5.4, -.275)
    xs = [right, .48, 1.32, 1.86, 2.04, ridge, 2.74, 3.50, 4.24, 4.64, left]
    zs = [-.20, .30, .86, 1.78, 2.14, 2.65, 3.20, 3.70, 4.30, 5.00]
    holes = [(1.32, 2.04, 2.65, 3.70, -.02, .94), (1.86, 2.74, .86, 2.14, -.235, .86), (.48, 1.32, .86, 2.14, -.235, .90), (3.50, 4.24, -.20, 1.78, -.06, .97)]
    front = town.wall(xs, zs, lambda x: deck(x) - .13, -.26, holes, "town_stone", lambda x, z: face + .022 * noise.noise(Vector((x * 1.3, z * 1.6, 4.0))))

    lime(town, *panes[0], .22, face, (.045, .045), .11)
    lime(town, *panes[1], 0.0, face, (.10, .09), .10)
    lime(town, *panes[2], 0.0, face, (.085, .09), .10)
    for number, (x, z, w, h) in enumerate(panes):
        wall = .22 if number == 0 else 0.0
        town.pane(x, z, w, h, wall)
        a, b, c, d = x - w / 2, x + w / 2, z - h / 2, z + h / 2                      # the sash: four thin strips
        for line in (((a, c), (a, d)), ((b, c), (b, d)), ((a, c), (b, c)), ((a, d), (b, d))):
            (x0, z0), (x1, z1) = line
            town.timber((x0, wall - .135, z0), (x1, wall - .135, z1), .055, .045, "wood_board", rough=.003)
        town.bars(x, z, w, h, wall, (0.0,), (.02,) if number else (.0,), .042)
    for x in (.735, .905, 1.075):                                                      # iron: three rods through two flat bars
        town.timber((x, .115, .90), (x, .115, 2.10), .020, .020, "town_dark", rough=.002)
    for z in (1.26, 1.72):
        town.timber((.50, .118, z), (1.30, .118, z + .004), .034, .016, "town_dark", rough=.002)

    # over each window a thin slab, half as long again; under it a sill, and stones that stand out of the wall round it
    slabs = ((1.68, 3.80, .60, .20), (2.28, 2.235, .72, .21), (.90, 2.245, .60, .19))
    for number, (x, z, reach, out) in enumerate(slabs):
        town.add(shape.solid([[Vector((x + a * reach + some(-.05, .05), y + some(-.02, .02), z + s + some(-.008, .008) - (y - face) * .10)) for a, y in ((-1, face - .1), (1, face - .1), (1, face + out), (.25, face + out + .03), (-1, face + out - .02))] for s in (0.0, .052)]), "wood_beam" if number == 1 else "stone_gate", "x")
    for x, z, reach, out in ((1.68, 2.605, .46, .11), (2.30, .845, .56, .15), (.90, .85, .52, .14)):
        town.add(shape.solid([[Vector((x + a * reach + some(-.03, .03), y + some(-.012, .012), z + s - (y - face) * .12)) for a, y in ((-1, face - .1), (1, face - .1), (1, face + out), (-1, face + out - .015))] for s in (-.065, 0.0)]), "stone_landing", "x")
    frames = [(1.14, 2.22, 2.49, 3.87), (1.70, 2.90, .74, 2.31), (.32, 1.48, .74, 2.31), (3.30, 4.45, -.1, 2.02), (2.76, 3.35, .92, 2.08)]      # windows, door, shutter
    town.photographed(front, .24, 4.55, .04, 4.6, frames, face, lambda x: deck(x) - .20, 60)
    z = -.05
    while z < 3.1:                                                                     # the corner: long and short stones, and gaps between them
        tall = some(.13, .28)
        if some(0, 1) < .8:
            town.stone(left - some(.25, .52), left + some(.0, .05), z, z + tall - .015, face - .3, face + some(.032, .055), "stone_gate", .024, .05)
        z += tall

    door_under_slabs(town, 3.87, face)
    town.leaf(2.78, 3.33, face + .05, face + .13, .94, 2.06, 3, "wood_board", (.18, .78), "wood_beam", 3.0)

    # the roof: slabs that lie flatter than it slopes. Its edge toward the bridge is a stair, two slabs to a step
    step = .335
    for side in (1, -1):
        for k in range(9):
            for layer in range(2):
                x, wide, lay = 2.93 - k * step + some(-.05, .05) - .10 * layer, some(.46, .66), math.radians(24.0 + 3.0 * layer + some(-.6, .6))
                z, thick = top - x * steep - .02 + .085 * layer + some(-.012, .012), some(.045, .075)
                near, deep, wide = face + some(.30, .47) - .05 * layer, some(.50, .75), min(wide, (x + .07) / math.cos(lay))      # past the ridge only by a hand
                rings = []
                for h in (0.0, thick):
                    ring = [(0.0, near + some(-.05, .02)), (wide * .5, near + some(-.02, .05)), (wide, near + some(-.07, .02)), (wide, near - deep + some(-.04, .04)), (0.0, near - deep + some(-.04, .04))]
                    ring = ring if layer else ring[:1] + ring[2:]
                    rings.append([Vector((ridge + side * (x - a * math.cos(lay)) + some(-.012, .012), y, z + a * math.sin(lay) + h)) for a, y in ring])
                if side < 0 and x > 2.72:                                                    # here the neighbour's eave is close
                    continue
                town.add(shape.solid(rings), "stone_gate", "y")
        long = math.hypot(2.84, 2.84 * steep)
        frame = axes((ridge + side * (2.84 if side > 0 else 2.62), 0.0, deck(ridge + (2.84 if side > 0 else 2.62)) - .02), (0, side, 0), (-side, 0, steep))
        town.cover(frame, *((-5.7, .06) if side > 0 else (-.06, 5.7)), [k * (long if side > 0 else long * .92) / 3.0 for k in range(4)], 1, .060, .16, "stone_gate", .03, "x", .5)
        for x in (1.20, 2.22):                                                       # round beams carry it
            town.add(shape.tube([Vector((ridge + side * x, y, deck(ridge + x) - .15)) for y in (-.3, face + .30 + some(-.04, .05))], .085, 7), "wood_beam", "y")
    town.add(shape.tube([Vector((ridge, -.3, top - .17)), Vector((ridge + .02, face + .36, top - .16))], .10, 7), "wood_beam", "y")
    for y, long, turn in ((face + .30, .62, 4.0), (face - .28, .78, -5.0), (-1.2, 1.1, 3.0), (-2.6, 1.7, -2.0), (-4.4, 1.9, 1.0)):      # the ridge: slabs across, the first one tips up
        town.add(shape.solid([[Vector((a * .30 + some(-.03, .03), b * long / 2 + some(-.03, .03), h)) for a, b in ((-1, -1), (1, -1), (1.1, .1), (1, 1), (-1, 1))] for h in (0.0, .065)]), "stone_gate", "y",
                 Matrix.Translation((ridge + some(-.04, .04), y, top + .095 + some(0, .02))) @ Matrix.Rotation(math.radians(turn), 4, "Y"))
    chimney(town, 3.2, -2.6, 4.2, 6.42, .56, .50, "town_wall", "pointed")


def lime(town, x, z, wide, high, wall, face, splay, band):
    """White lime round a window: from the glass out through the niche and a hand's breadth over the stones, its edge drawn by eye."""
    w, h, some, rings = wide / 2.0, high / 2.0, town.chance.uniform, []
    for a, b in ((-1, -1), (-.1, -1), (1, -1), (1, .1), (1, 1), (.15, 1), (-1, 1), (-1, -.05)):
        over, thick, ring = band * some(.75, 1.25), face + some(.018, .026), []
        for share, more, y in ((0, 0.0, wall - .212), (0, 0.0, wall - .148), (1, 0.0, thick), (1, over, thick), (1, over + .018, face - .006), (1, over + .018, face - .06)):
            ring.append(Vector((x + a * (w + (splay[0] * share + more) * (abs(a) == 1)), y, z + b * (h + (splay[1] * share + more) * (abs(b) == 1)))))
        rings.append(ring)
    town.add(shape.solid(rings, closed=True), "stone_landing", "x")


def door_under_slabs(town, x, face):
    """A low door of three old boards in a niche, a timber over it, and two slabs on brackets that keep the rain off."""
    some, w = town.chance.uniform, .345
    for k in range(3):
        at = x - w + 2 * w * (k + .5) / 3.0
        town.timber((at, .005, -.02), (at, .005, 1.76), 2 * w / 3.0 - .020, .04, "wood_board", rough=.005)
    for z, tilt in ((.34, .012), (1.36, -.010)):
        town.timber((x - w + .02, .040, z - tilt), (x + w - .02, .040, z + tilt), .12, .04, "wood_beam", rough=.006)
    town.timber((x - .22, .062, .92), (x - .17, .062, 1.02), .035, .05, "wood_beam")
    town.crooked((x - .60, face - .02, 1.86), (x + .57, face - .02, 1.85), .15, .16, "wood_beam", OUT, 1, .012)
    for side, k in ((-1, 0), (-1, 1), (-1, 2), (1, 0), (1, 1), (1, 2)):
        a = x + side * (.375 if k % 2 else .37)
        b = x + side * (.60 if k % 2 else .52)
        town.stone(min(a, b), max(a, b), .02 + k * .59, .58 + k * .59, face - .2, face + some(.02, .04), "stone_landing" if k == 1 else "stone_gate", .022, .08)
    for at in (x - .50, x + .47):
        town.head(at, [(-.05, 1.98), (.30, 2.03), (.66, 2.10), (.67, 2.17), (-.05, 2.17)], .10, "wood_beam")
    for a, b, y, z in ((x - .74, x + .06, .92, 2.175), (x - .02, x + .72, .98, 2.215), (x - .52, x + .48, .66, 2.265)):
        town.add(shape.solid([[Vector((at + some(-.04, .04), y_ + some(-.05, .05), z + s - (y_ - face) * .10)) for at, y_ in ((a, face - .05), (b, face - .05), (b, y), ((a + b) / 2, y + .05), (a, y))] for s in (0.0, .055)]), "stone_gate", "x")
    town.add(shape.solid([[Vector((x + a + some(-.03, .03), y + some(-.03, .03), z)) for a, y in ((-.62, .05), (.58, .05), (.55, .72), (0.0, .80), (-.56, .70))] for z in (-.16, .085)]), "stone_landing")


# ------------------------------------------------------------------------------------------------ 4. near right

def skirted(town):
    """Logs under clay and lime, a roof that runs round the front like a skirt, a gable of dark boards behind it."""
    some = town.chance.uniform
    panes = ((-1.6, 3.17, .66, .98), (-2.3, 1.50, .70, 1.15), (-.9, 1.50, .70, 1.15))
    left, right, ridge, top, steep = -.24, -4.10, -2.14, 5.30, 1.39
    town.stand(lean=-.014)
    town.settle = settled(panes, 35.0, .028)
    deck = lambda x: top - abs(x - ridge) * steep
    town.mass([(-3.98, -1.0), (-.36, -1.0), (-.36, 2.5), (ridge, top - .16), (-3.98, 2.5)], -6.0, -.21)
    town.mass([(-3.90, 2.3), (-.40, 2.3), (-.44, 2.70), (ridge, top - .24), (-3.84, 2.70)], -1.0, .02)
    town.mass([(-.47, .2), (-.245, .2), (-.25, 2.33), (-.47, 2.33)], -.8, -.045, "town_wall")             # the corner, seen from the steps

    # the log wall. Clay fills the joints, so they are waves; the uppermost three logs run out at the corners and carry the eave
    heights = (.27, .53, .80, 1.07, 1.31, 1.58, 1.82, 2.075, 2.31)
    tilts = [(.010 if k % 2 else -.010) * some(.5, 1.3) for k in range(9)]
    lines = [lambda x, z=z, t=t: z + (x + 2.1) * t + .017 * math.sin(x * 2.3 + z * 7.0) for z, t in zip(heights, tilts)]

    def spans(k):
        long = (.02, .02, .02, .02, .02, .13, .27, .42)[k]
        a, b = right - long, left + min(long, .30)
        return [(a, -2.74), (-1.86, -1.34), (-.46, b)] if .79 < heights[k] < 1.9 else [(a, b)]

    town.lying(lines, spans, 0.0, -.18, .010, .058, "town_wall", 2)
    for k in range(10):                                                                # what it stands on
        a, b = mix(right - .10, left + .06, k / 10.0), mix(right - .10, left + .06, (k + 1) / 10.0)
        town.stone(a, b, -.10, .285 + some(-.02, .02), -.3, .075 + some(-.02, .03), "stone_landing", .022)

    # windows: a flat broad frame of boards that lies on the wall, four panes, the cross high up
    sill = ((-.224, 0.0), (-.145, 0.0), (.05, .02), (.10, .035), (.095, .075), (-.224, .075))
    for number, (x, z, w, h) in enumerate(panes):
        wall = .22 if number == 0 else 0.0
        town.pane(x, z, w, h, wall)
        town.casing(x, z, w, h, wall, .125 if number else .10, .035, .040, "wood_board" if number else "wood_beam", .0 if number else .03, None, sill)
        if number:                                                                     # under the sill lies a fourth board
            town.timber((x - w / 2 - .155, .016, z - h / 2 - .135), (x + w / 2 + .155, .016, z - h / 2 - .13), .12, .05, "wood_board", OUT, .018, .003)
        town.bars(x, z, w, h, wall, (0.0,), (.16,), .046)

    # the skirt: beam ends, boards on them, three courses of long shingles, and in their light the gable behind
    eave, low, foot = .86, 2.185, 2.60
    rise = foot - low
    long = math.hypot(eave - .24, rise)
    town.timber((-4.24, .53, 2.36), (0.0, .53, 2.36), long * .98, .022, "wood_board", (0, -rise, .24 - eave))
    for x in (-3.98, -3.30, -2.86, -1.60, -.36):                                       # beam ends carry it; between the windows there is no room to see them
        town.head(x, [(-.12, 2.235), (.50, 2.235), (.62, 2.255), (.44, 2.37), (-.12, 2.42)], .12, "wood_beam")
    frame = axes((.12, eave, low + .02), (-1, 0, 0), (0, .24 - eave, rise))
    town.cover(frame, lambda t: .30 * t / long, lambda t: 4.48 - .26 * t / long, [0.0, .25, .50, long + .01], (23, 12, 6), .026, .16, "wood_beam", .030, "y", .9)
    town.crooked((-3.98, .275, foot + .010), (-.32, .275, foot + .008), .085, .05, "wood_beam", OUT, 2, .006)
    roof = lambda x: deck(x) - .11
    town.boards(-4.02, -.27, foot - .08, roof, .235, [(-2.035, -1.165, 2.60, 3.77)], .24, "wood_board", .0, "wood_board", .07)

    # the roof
    for side in (1, -1):
        wide, end = 2.26, .46
        long = math.hypot(wide, wide * steep)
        frame = axes((ridge + side * wide, 0.0, top - wide * steep), (0, side, 0), (-side, 0, steep))
        front = lambda t: end + (eave - end) * max(0.0, 1.0 - t / (long * .145))
        begin, finish = (-6.4, front) if side > 0 else (lambda t: -front(t), 6.4)
        town.cover(frame, begin, finish, [0.0, .42, .84, 1.27, 1.70, 2.12, 2.55, 2.98, 3.42, long + .02], 1, .045, .16, "town_roof", .028)
        under = lambda x, y, d: Vector((ridge + side * x, y, deck(ridge + x) - d))
        town.timber(under(1.94, .435, .10), under(.02, .435, .08), .19, .035, "wood_board", OUT, .0, .008)
        town.timber(under(1.92, .30, .05), under(.02, .30, .05), .26, .022, "wood_board", (-side, 0, -.7))
        for x in (.0, 1.02) if side > 0 else (1.02,):
            z = deck(ridge + x) - .13 - .04 * (x > 0)
            town.head(ridge + side * x, [(.1, z - .16), (.36, z - .16), (.41, z - .10), (.41, z), (.1, z)], .14, "wood_beam")
    for a, b in ((.50, -2.9), (-2.85, -6.4)):
        town.timber((ridge, a, top + .055), (ridge, b, top + .02), .24, .10, "town_roof", UP, .03, .015)
    chimney(town, -2.86, -2.2, 3.9, 5.95, .54, .54, "stone_landing", "slabs")

    # split wood under the eave, as high as one can reach, a stake at its end
    town.split_wood(-4.02, -3.00, .30, 1.72, .36, size=(.15, .27))
    town.timber((-2.93, .33, -.05), (-2.96, .20, 1.84), .075, .07, "wood_beam", OUT, .015)
    town.timber((-4.10, .33, -.05), (-4.08, .22, 1.80), .075, .07, "wood_beam", OUT, .015)
    for x in (-3.80, -3.2):
        town.stone(x - .16, x + .16, -.06, .29, -.05, .34, "stone_gate", .01)
    town.timber((-4.10, .24, .285), (-2.92, .25, .285), .30, .05, "wood_board", UP)


# ------------------------------------------------------------------------------------------------ chimneys

def chimney(town, x, y, base, top, wide, deep, material="stone_gate", kind="slabs", near=True):
    """Four ways to keep the snow out and let the smoke go. slabs: a slab on stones. pointed: a little house with a hole on each
    side, a slab, and a stone set on it, so that the wind does not lift it. boards: two boards leaned together, on posts.
    near: a house where somebody is awake."""
    some, w, d = town.chance.uniform, wide / 2.0, deep / 2.0
    square = lambda s, z, much=.02: [Vector((x + a * w * s + some(-much, much), y + b * d * s, z + some(-much, much) * .5)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    cuts = [base, mix(base, top, .5), top] if near else [base, top]
    town.add(shape.solid([square(mix(1.10, 1.0, k / (len(cuts) - 1.0)), z) for k, z in enumerate(cuts)]), material)
    town.add(shape.solid([square(1.24, top - .02), square(1.27, top + .055)]), "stone_gate")
    if kind == "boards":
        for a in (-1, 1):
            town.timber((x + a * w * .75, y, top + .03), (x + a * w * .7, y, top + .22), .09, deep * .9, material, OUT, .0, .01)
            town.timber((x + a * (w + .14), y, top + .17), (x - a * .03, y, top + .40), deep + .26, .04, "wood_board", (a * .45, 0, 1), .0, .012)
        return
    for a in (-1, 1):
        for b in (-1, 1) if near else (0,):                                              # four feet, or two walls
            cx, cy, r, s = x + a * w * .72, y + b * d * .70, .085, .085 if near else d * .9
            town.add(shape.solid([[Vector((cx + p * r + some(-.012, .012), cy + q * s + some(-.012, .012), z)) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z in (top + .03, top + .26)]), material)
    slab = [Vector((x + a * (w + .13) + some(-.04, .04), y + b * (d + .12) + some(-.04, .04), 0.0)) for a, b in (((-1, -1), (.1, -1.06), (1, -1), (1.05, .1), (1, 1), (-.1, 1.05), (-1, 1)) if near else ((-1, -1), (1, -1), (1.05, .2), (1, 1), (-1, 1)))]
    town.add(shape.solid([[p + UP * (top + .225 + s + (p.x - x) * .05) for p in slab] for s in (0.0, .055)]), "stone_gate")
    if kind == "pointed":
        town.add(shape.solid([[Vector((x + a * r + s * .02, y + b * r * .8, top + .28 + s)) for a, b in ((-1, -.8), (.9, -1), (1, .8), (-.7, 1))] for s, r in (((0.0, .10), (.10, .115), (.22, .06), (.30, .022)) if near else ((0.0, .11), (.15, .10), (.30, .03)))]), "stone_landing", "z")
    else:
        town.boulder(x + .06, y + .04, top + .27, .24, .22, .12, "stone_gate", 5, 0.0, False)
