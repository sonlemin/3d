"""gate_d: the gate between the bridge and the town. A wall with an arch of wedge-cut stones, every stone of it broken from a real rock.

    python3 <folder>/tools/base.py get moon_rock_02:1k moon_rock_05:1k moon_rock_06:1k rock_07:1k large_castle_door:2k
    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/gate_real.py -- gate_d
    <the finish: tools/dress.py -- gate_d>
    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/gate_real.py -- tone      each time after the finish

After real ones: the East Gate of Winchelsea (J. M. W. Turner, Liber Studiorum, plate 67, https://www.metmuseum.org), a low arch in a piece of
rubble wall that goes on above it and beside it; the old bridge of Stirling (https://www.loc.gov/item/2002695059/), where the wall over the arch
rises to the middle; an arch in a farmyard near Swansea, about 1850 (https://clevelandart.org/art/1991.40): long and short stones at the corners.

- The arch is one piece of a circle, 5 m wide, 0.8 m high: all its joints look at one point 4.3 m below the crown. Seventeen wedges, 0.40 to
  0.50 m deep. A flat arch pushes hard to the sides: so each end leans on one big slanting stone, and the wall behind that is 0.95 m wide and goes
  up to the top. Over the arch lie courses of rubble, and on those flat slabs that shed the rain.
- A stone is no cut block. rock() takes a scanned rock (Poly Haven, CC0), blows it up until it more than fills its place, and presses it flat where
  a neighbour lies. Behind the joints there is old mortar.
- The lamp is the first street lantern of Paris that burned oil before a mirror ("Le premier reverbere",
  https://commons.wikimedia.org/wiki/File:T4-_d018_-_Fig._007._%E2%80%94_Le_premier_r%C3%A9verb%C3%A8re.png): eight sides, wide above, a dome, a hoop. The town's
  windows are the score, and nothing else may look like one: so the mirror stands toward the bridge. Five of the eight sides are sheet iron, and
  the iron reaches lower toward the bridge than toward the town (tan OPEN). From the whole bridge one sees dark iron and the light it throws on the
  stone, never the flame.
- tone(): what the lantern's iron keeps in the shade is darker in the stone's own colour, and one pen draws lit and unlit stones.

The opening of 5.0 x 3.2 m stays empty. Local axes: y looks at the bridge, z 0 is the ground.
"""
import math
import pathlib
import random
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import base
import bmesh
import bpy
import gate as old
import kit
import numpy as np
import shape
from gate import HALF, LAMP, OUT, UP, dressed
from mathutils import Matrix, Vector

ROCKS = ("moon_rock_02", "rock_07", "moon_rock_05", "moon_rock_06")
old.POST = POST = 0.95                                         # how wide the wall is beside the opening
SPRING, CROWN = 2.45, 3.25                                      # where the arch begins, its highest point
RADIUS = (HALF ** 2 + (CROWN - SPRING) ** 2) / (2.0 * (CROWN - SPRING))
END = RADIUS * math.asin(HALF / RADIUS)                         # how far along its lower edge the arch reaches, from its crown
OPEN, HANG = 0.51, 2.90                                         # the lantern's lower edge: how steep it is cut, how high it lies at its middle
FINE = {"near": 185, "mid": 138, "far": 84}                    # how many triangles are left of a rock: in front, in the arch, at the back
COURSES = {   # the wall beside the opening, from the ground: how high a course is, and where it is parted, metres from the opening
    1: [(.36, (.58,)), (.25, (.33, .66)), (.34, (.62,)), (.22, (.30, .60)), (.32, (.55,)), (.26, (.36, .70)), (.37, (.60,)), (.18, (.34, .68))],
    -1: [(.30, (.36, .68)), (.36, (.60,)), (.23, (.34, .62)), (.33, (.57,)), (.24, (.31, .66)), (.35, (.63,)), (.27, (.35, .64)), (.22, (.58,))]}
SHADE, KNEE, PALER = 0.55, 1.5, 2.00                               # tone(): how much light is left behind the lantern's iron, where it begins to be held back, how much paler all stone is
BAR = 3.500                                                     # the lamp's arm
FOOT = 2.30                                                     # here the slanting stones lie on it
JOINTS = {1: (.150, .475, .775, 1.110, 1.405, 1.745, 2.050, 2.375, END), -1: (.150, .455, .800, 1.095, 1.435, 1.730, 2.070, 2.365, END)}      # the arch's joints: metres from the crown, along its lower edge
old.COURSES = COURSES
ROCKY = {"block", "impost", "arch stone", "keystone", "springer", "filling", "slab", "guard stone"}


def ring(s, out=0.0):
    """The place (x, z) on the arch `s` metres from its crown, along its lower edge, and `out` metres above that edge."""
    angle = s / RADIUS
    return Vector(((RADIUS + out) * math.sin(angle), CROWN - RADIUS + (RADIUS + out) * math.cos(angle)))


def top(x):
    """How high the wall is under its slabs: a hump over the arch, so that water runs off to both sides, and low beside it: from section 5
    on, one sees the lower windows of the two high houses over it."""
    low, high = 3.225, 3.69 - .076 * x * x
    return (low + high + math.sqrt((high - low) ** 2 + .05 ** 2)) / 2.0


def rocks():
    """The scanned rocks, each as ({fineness: (corners in a box from -1 to 1, triangles)}, its size)."""
    out = []
    for name in ROCKS:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(base.HERE / name / (name + ".gltf")))
        new = [o for o in bpy.data.objects if o not in before]
        item = next(o for o in new if o.type == "MESH")
        made = bmesh.new()
        made.from_mesh(item.data)
        bmesh.ops.remove_doubles(made, verts=made.verts, dist=1e-5)
        made.to_mesh(item.data)
        made.free()
        whole, levels = sum(len(p.vertices) - 2 for p in item.data.polygons), {}
        for level, many in FINE.items():
            fewer = item.modifiers.new("fewer", "DECIMATE")
            fewer.ratio = many / whole
            bpy.context.view_layer.update()
            thin = item.evaluated_get(bpy.context.evaluated_depsgraph_get())
            mesh = thin.to_mesh()
            mesh.calc_loop_triangles()
            spots = np.array([v.co for v in mesh.vertices])
            low, high = spots.min(0), spots.max(0)
            levels[level] = ((spots - (low + high) / 2) / ((high - low) / 2), np.array([t.vertices[:] for t in mesh.loop_triangles]))
            size = high - low
            thin.to_mesh_clear()
            item.modifiers.remove(fewer)
        out.append((levels, size))
        for o in new:
            bpy.data.objects.remove(o)
    return out


def sides(item):
    """The planes a stone lies between: [way out, how far from the origin, middle of that side], each once; and its corners. Hollow sides are left out."""
    mesh = item.data
    mesh.calc_loop_triangles()
    spots = np.array([v.co for v in mesh.vertices])
    found = []
    for t in mesh.loop_triangles:
        n = np.array(t.normal)
        if t.area < 1e-6:
            continue
        d, c = float(n @ spots[t.vertices[0]]), np.array(t.center)
        if (spots @ n - d).max() > 0.003:
            continue
        for one in found:
            if n @ one[0] > 0.9995 and abs(d - one[1]) < 0.002:
                one[2], one[3] = (one[2] * one[3] + c * t.area) / (one[3] + t.area), one[3] + t.area
                break
        else:
            found.append([n, d, c, t.area])
    return [one[:3] for one in found], spots


class Real(old.Gate):
    def __init__(self, name):
        super().__init__(name)
        self.raw, self.luck, self.used = rocks(), random.Random(29), 0
        self.report = []

    def add(self, solid, called, material="stone_gate", grain="x", to=None, move=None):
        item = super().add(solid, called, material, grain, to, move)
        if called in ROCKY and material == "stone_gate":
            self.rock(item, called)
            kit.unwrap(item, grain)
        elif called == "pin stone":
            made = bmesh.new()
            made.from_mesh(item.data)
            bmesh.ops.remove_doubles(made, verts=made.verts, dist=0.016)
            bmesh.ops.delete(made, geom=made.faces[:] + made.edges[:], context="EDGES_FACES")
            hull = bmesh.ops.convex_hull(made, input=made.verts)
            bmesh.ops.delete(made, geom=[v for v in hull["geom_interior"] if isinstance(v, bmesh.types.BMVert)], context="VERTS")
            bmesh.ops.recalc_face_normals(made, faces=made.faces)
            made.to_mesh(item.data)
            made.free()
            kit.crisp(item, 38.0)
            kit.unwrap(item, grain)
        elif material == "iron" and to is None:
            item.data.materials[0] = base.use("old_iron", 0.5)
        return item

    def carve(self, tool, stones, most=0.3):
        """The hubs' furrow is in rock() here, and there is no hole for the bar: a hole through a broken stone looks like a mistake."""

    def walls(self, planes, middle, called, hinge):
        """What every side of a stone may do: (way out, where it begins to be held back, how far it may still swell from there). 0: flat, a joint."""
        side, out, r = 1.0 if middle[0] > 0 else -1.0, [], None
        if called in ("arch stone", "keystone", "springer"):
            here = Vector((middle[0], middle[2]))
            s = min(((k / 150.0 - 1.0) * END for k in range(301)), key=lambda q: (ring(q, .18) - here).length)
            r = (ring(s, .30) - ring(s, 0.0)).normalized()
        for n, d, c in planes:
            swell = 0.0
            if called == "slab":
                d, swell = (d - .004, .004) if n[2] < -.8 else (d - .010, .012)
            elif called == "guard stone":
                foot = n[2] < -0.8
                if foot or n[1] < -0.5:
                    d += 0.0 if foot else 0.024                                     # it leans against the wall
                else:
                    d, swell = d - 0.014, 0.020
            elif n[1] > 0.6 and c[1] > 0.15:
                d, swell = (d - 0.004, 0.010) if hinge else (d - 0.018, 0.030) if called != "block" else (d - 0.016, 0.040)      # the side the bridge looks at: the rock as it broke
            elif n[1] < -0.6 and c[1] < -0.15:
                d, swell = d - 0.016, 0.014
            elif r is not None:
                along = n[0] * r.x + n[2] * r.y
                if along < -0.7:
                    d, swell = d - 0.018, 0.016                                     # the opening stays empty
                elif along > 0.7:
                    d, swell = d - 0.016, 0.020
                else:
                    d -= 0.004                                                      # the bed of a wedge: cut flat, a finger's breadth between two
            elif abs(n[0]) > 0.6 and n[0] * side < 0 and abs(c[0]) < 2.58:
                d, swell = d - 0.024, 0.022
                if called == "block" and abs(middle[2] - 0.762) < 0.20:
                    d -= 0.024                                                      # here the hubs of the carts ran along
            elif abs(n[0]) > 0.6 and n[0] * side > 0 and abs(c[0]) > 3.36:
                d, swell = d - 0.022, 0.018
            out.append((n, d, swell))
        return out

    def rock(self, item, called):
        """Puts a real rock in the place of the cut stone `item`."""
        planes, corners = sides(item)
        middle = (corners.min(0) + corners.max(0)) / 2.0
        # its own axes: y stays, the other two turn until the box round it is smallest
        best = None
        for n, _d, _c in planes:
            if abs(n[1]) > 0.5:
                continue
            a = np.array([n[0], 0.0, n[2]]) / math.hypot(n[0], n[2])
            b = np.array([-a[2], 0.0, a[0]])
            reach = [np.ptp(corners @ a), np.ptp(corners @ b)]
            if best is None or reach[0] * reach[1] < best[0]:
                best = (reach[0] * reach[1], a, b)
        own = np.stack([best[1], np.array([0.0, 1.0, 0.0]), best[2]])
        flat = corners @ own.T
        centre, half = (flat.min(0) + flat.max(0)) / 2.0, np.ptp(flat, axis=0) / 2.0
        whole = volume(item)
        hinge = called == "block" and middle[1] > -0.1 and (abs(middle[0]) < 2.80 and any(abs(middle[2] - z) < 0.20 for z in (0.48, 1.88)) or middle[0] < -2.70 and abs(middle[2] - 1.13) < 0.20)      # iron is let into these
        loose, walls = called == "guard stone", self.walls(planes, middle, called, hinge)
        cut = called in ("arch stone", "keystone", "springer", "slab")            # these were dressed: fuller, their corners sharper
        level = "far" if middle[1] < -0.02 else "mid" if called == "slab" or max(half) < .15 else "near"
        for attempt in range(48):
            levels, size = self.raw[(self.used + attempt) % (2 if loose or cut else len(self.raw))]       # the first two are lumps, the others wedges
            spots, faces = levels[level]
            order = np.argsort(np.argsort(half))                    # its longest side along the place's longest side
            turn = np.zeros((3, 3))
            for mine, theirs in enumerate(np.argsort(size)):
                turn[int(np.where(order == mine)[0][0]), theirs] = self.luck.choice((-1.0, 1.0))
            if np.linalg.det(turn) < 0:
                turn[self.luck.randrange(3)] *= -1.0
            p = spots @ turn.T
            lean = np.array(Matrix.Rotation(math.radians(self.luck.uniform(-14, 14)), 3, Vector([self.luck.uniform(-1, 1) for _k in range(3)]).normalized()))
            p = p @ lean.T
            p = np.sign(p) * np.abs(p) ** (0.88 if loose else 0.52 if cut else 0.66)
            fill = (1.08 if loose else 1.40 if cut else 1.36 if hinge else 1.30) + 0.03 * (attempt % 12)
            p = (p * half * fill + centre) @ own
            for n, d, swell in walls:
                if swell:
                    over = np.maximum(p @ n - d, 0.0)
                    p = p - (over - swell * (1.0 - np.exp(-over / swell)))[:, None] * n
            for _pass in range(6):
                for n, d, swell in walls:
                    p = p - np.maximum(p @ n - d - swell, 0.0)[:, None] * n
                p[:, 2] = np.minimum(p[:, 2], 3.815)
            made = bmesh.new()
            verts = [made.verts.new(q) for q in p]
            for f in faces:
                try:
                    made.faces.new([verts[k] for k in f])
                except ValueError:
                    pass
            bmesh.ops.remove_doubles(made, verts=made.verts, dist=0.006)
            bmesh.ops.dissolve_degenerate(made, edges=made.edges, dist=0.004)
            bmesh.ops.dissolve_limit(made, angle_limit=math.radians(3.0), verts=made.verts, edges=made.edges)
            bmesh.ops.triangulate(made, faces=made.faces)
            bmesh.ops.dissolve_degenerate(made, edges=made.edges, dist=0.003)
            bmesh.ops.recalc_face_normals(made, faces=made.faces)
            good = all(len(e.link_faces) == 2 for e in made.edges) and len(made.faces) > 20 and all(f.calc_area() > 2e-7 for f in made.faces)
            share = made.calc_volume() / whole if good else 0.0
            fold = sum(f.calc_area() for f in made.faces for n, d, swell in walls if f.normal.dot(Vector(n)) < -0.5 and all(abs(v.co.dot(Vector(n)) - d - swell) < max(0.005, 0.6 * swell) for v in f.verts))
            if good and fold < 1e-4 and not doubled(made) and share > (0.42 if loose else 0.76 if cut and called != "slab" else 0.62) and len(kit.islands(made)) == 1:
                made.to_mesh(item.data)
                self.report.append((called, len(made.faces), round(share, 2), attempt))
                made.free()
                self.used += 1 + attempt
                item.data.update()
                kit.crisp(item, 38.0 if loose else 24.0)
                return
            made.free()
        self.report.append((called, "kept as it was cut"))
        self.used += 1

    # ------------------------------------------------------------------------------------------------ the mortar
    def core(self):
        for side in (1, -1):
            x = sorted((side * (HALF + .082), side * (HALF + POST - .066)))
            self.add(shape.prism([(x[0], -.232), (x[1], -.232), (x[1], .226), (x[0], .226)], .02, SPRING - .10), "mortar")
            line = [(side * 2.62, 2.32), (side * 3.36, 2.32), (side * 3.36, top(3.36) - .004), (side * 2.4, top(2.4) - .004), (side * 1.55, top(1.55) - .004), (side * 1.55, ring(1.6, .40).y)]
            self.add(shape.prism([Vector(p) for p in old.outline(line)], -.21, .200, "y"), "mortar")
        rings = []
        for k in range(13):                                                                  # and a bed of it for the slabs over the crown
            x = -1.62 + .27 * k
            low, high = ring(x, .34).y, top(x) - .003
            rings.append([Vector((x, y, z)) for y, z in ((-.200, low), (-.200, high), (.194, high), (.194, low))])
        self.add(shape.solid(rings), "mortar")
        rings, many = [], 20
        for k in range(many + 1):
            s = (2.0 * k / many - 1.0) * (END - .01)
            low, high = ring(s, .060), ring(s, .36)
            rings.append([Vector((p.x, y, p.y)) for p, y in ((low, -.205), (high, -.205), (high, .206), (low, .206))])
        self.add(shape.solid(rings), "mortar")

    # ------------------------------------------------------------------------------------------------ the wall beside the opening
    def post(self, side):
        """Rubble in courses. At the opening a long stone and a short one by turns, each right through the wall, so that they hold the corner."""
        z, some = 0.0, self.chance.uniform
        for k, (high, cuts) in enumerate(COURSES[side]):
            edges = [0.0, *cuts, POST]
            for a, b in zip(edges, edges[1:]):
                up = (z, z + high)
                if b - a > .30 and high > .33 and a > 0.0 and some(0, 1) < .75:                 # two flat ones where the others lay one thick one
                    half = z + high * some(.42, .58)
                    self.block(side, (a, b), (-old.DEEP, old.DEEP), (z, half), False)
                    self.block(side, (a, b), (-old.DEEP, old.DEEP), (half, z + high), False)
                else:
                    self.block(side, (a, b), (-old.DEEP, old.DEEP), up, z < .9)
            z += high

    # ------------------------------------------------------------------------------------------------ the arch
    def springer(self, side):
        """The slanting stone the arch leans on: as wide as three of its wedges, and the wall's whole weight lies behind it."""
        low, high = ring(side * END, .002), ring(side * END, .47)
        outer = side * (HALF + .60)
        self.add(dressed([(side * HALF, FOOT), (outer, FOOT), (outer, high.y), high, low], -.262, .286, self.chance, (), (.006, .016), .02), "springer")
        self.add(dressed([(outer, FOOT), (side * (HALF + POST), FOOT), (side * (HALF + POST), 2.62), (outer, 2.60)], -.25, .262, self.chance), "filling")
        self.add(dressed([(outer, 2.60), (side * (HALF + POST), 2.62), (side * (HALF + POST), high.y - .01), (outer, high.y)], -.25, .254, self.chance), "filling")

    def arch(self, side):
        """Its wedges, from the keystone down. No two are equally wide or deep, and by turns one goes deeper into the wall."""
        some, joints = self.chance.uniform, JOINTS[side]
        for k, (a, b) in enumerate(zip(joints, joints[1:])):
            deep, edge = (.450 if k % 2 else .395) + some(-.012, .012), some(-.002, .010)
            line = [ring(side * a, edge), ring(side * b, edge), ring(side * b, deep), ring(side * a, deep + some(-.012, .012))]
            self.add(dressed(line, -.262, (.262 if k % 2 else .276) + some(-.008, .008), self.chance, (), (.005, .015), .030), "arch stone")

    def keystone(self):
        """The last stone set, a clear wedge: it stands out before the others, below and in front."""
        low, high = JOINTS[1][0], JOINTS[1][0] + .035
        line = [ring(-low, -.035), ring(low, -.035), ring(high, .425), ring(-high, .425)]
        self.add(dressed(line, -.27, .318, self.chance, (), (.008, .018), .01), "keystone")

    def rubble(self, side):
        """What fills the wall over the arch: two courses that end against its back."""
        some, z = self.chance.uniform, ring(END, .47).y
        back = lambda h: math.sqrt((RADIUS + .455) ** 2 - (h - CROWN + RADIUS) ** 2)              # where the arch's back is at this height
        for cuts, low, high in (((3.45, 3.10), z, z + .235), ((3.45, 3.02, 2.55), z + .235, None)):
            marks = [*cuts, None]
            for a, b in zip(marks, marks[1:]):
                roof = (lambda x: top(x) - .002) if high is None else (lambda _x, h=high: h)
                near = back(low) if b is None else b
                if b is None:                                                                # the last one is a wedge that lies on the arch
                    far = back(min(roof(near - .3), top(near) - .03))
                    far = max(far, near - (.42 if high else .72))
                    line = [(a, low), (near, low), (far, min(roof(far), math.sqrt((RADIUS + .455) ** 2 - far * far) + CROWN - RADIUS + .02)), (far, roof(far)), (a, roof(a))]
                    if line[3][1] - line[2][1] < .02:
                        line.pop(2)
                else:
                    line = [(a, low), (b, low), (b, roof(b)), (a, roof(a))]
                self.add(dressed([(side * x, y) for x, y in line], -.25, some(.236, .262), self.chance), "filling")

    def coping(self):
        """Flat slabs on the wall, from both ends to the middle: each lies a little on the one below it and stands out over the wall's face."""
        some = self.chance.uniform
        for side, cuts in ((1, (3.50, 2.93, 2.30, 1.76, 1.10, .56, -.03)), (-1, (3.50, 2.84, 2.36, 1.66, 1.16, .50, .03))):
            for k, (a, b) in enumerate(zip(cuts, cuts[1:])):
                x, thick = sorted((side * a, side * b)), some(.095, .125) if k else .125
                low = [top(a) + .000, top(b) + .012] if side * x[0] == a else [top(b) + .012, top(a) + .000]
                low = [v - .010 + .0011 * (k + 7 * (side > 0)) for v in low]                            # no two lie in one plane
                near, gap = .325 + some(-.018, .012), some(.002, .006)
                rings = [[Vector((x[0] + gap, y, low[0] - .008)), Vector((x[1] - gap, y, low[1] - .008)), Vector((x[1] - gap, y, low[1] + thick)), Vector((x[0] + gap, y, low[0] + thick))] for y in (-.30, near)]
                self.add(shape.solid(rings), "slab")

    # ------------------------------------------------------------------------------------------------ what people left
    def hinge(self, side, z):
        """A strap hinge of the real door, still on its pin and folded back against the wall."""
        door = base.bring(self.collection, "large_castle_door", swap=None)
        left = door["large_castle_door_left"]
        wanted = lambda low, high, stuff: 2.00 < low[2] and high[2] < 2.10 and (high[0] - low[0] > 0.5 or high[2] - low[2] < 0.032 and low[1] < -0.008)
        strap = base.split(left, wanted, "strap hinge")
        for item in door.values():
            bpy.data.objects.remove(item)
        base.drop(strap, lambda low, high, stuff: high[0] - low[0] < 0.2 and not (-0.95 < low[0] < -0.40))
        spots = np.array([v.co for v in strap.data.vertices])
        low, high = spots.min(0), spots.max(0)
        # in the door: its eye at x -1.009, the strap runs to +x, its front looks to -y. Here: the eye on the pin, the front to +y
        x = side * (HALF + .125)
        turn = Matrix.Translation((x, .404, z)) @ Matrix.Rotation(math.radians(9.0 * side), 4, "Y") @ Matrix.Rotation(math.radians(-11.0 * side), 4, "Z")
        q = np.empty_like(spots)
        q[:, 0], q[:, 1], q[:, 2] = side * (spots[:, 0] - low[0] - .023) * .61, -(spots[:, 1] - (low[1] + high[1]) / 2.0) * 1.0, (spots[:, 2] - (low[2] + high[2]) / 2.0) * 1.05
        flip = side > 0                                         # mirrored once: turned inside out
        strap.data.vertices.foreach_set("co", q.astype(np.float32).ravel())
        strap.data.transform(turn)
        if flip:
            strap.data.flip_normals()
        if "keep" in strap.data.attributes:
            strap.data.attributes.remove(strap.data.attributes["keep"])
        strap.data.materials.clear()
        strap.data.materials.append(base.use("old_iron", 0.5))
        strap.data.polygons.foreach_set("material_index", [0] * len(strap.data.polygons))
        kit.crisp(strap, 40.0)
        kit.unwrap(strap, "x")
        self.parts.append(strap)
        print("hinge: %d triangles" % sum(len(p.vertices) - 2 for p in strap.data.polygons))

    def coil(self, x, z):
        """Spare rope, hung over the pin: six turns, two more round their neck, one end hanging down."""
        import boards
        some, thick, number = self.chance.uniform, .0118, iter(range(99))

        def rope(path, step, closed):
            """The bridge's own rope along `path`, round and without corners."""
            self.parts.append(boards.rope(self.collection, "coil", shape.smooth(path, step, closed), 2 * thick, 7, closed=closed, number=next(number) % 4))
        for k in range(6):
            wide, long, y, lean, path = some(.092, .128), some(.385, .465), .334 + .019 * (k % 3), some(-.018, .022), []
            for n in range(11):
                a = math.tau * n / 11
                t = (1.0 - math.cos(a)) / 2.0                   # 0 over the pin, 1 at the bottom; the neck is at 0.29
                path.append((x + wide * math.sin(a) * (.68 + .47 * t) * (1.0 - .42 * math.exp(-((t - .29) / .12) ** 2)) + lean * t + some(-.004, .004), y + .007 * math.sin(2.0 * a + k) + .018 * t, z + .007 * (k // 3) - long * t))
            rope(path, .030, True)
        for k, low in enumerate((.110, .134)):
            rope([(x + .002 + .070 * math.cos(a), .355 + .044 * math.sin(a), z - low - .007 * math.cos(a + 2.0 * k)) for a in (math.tau * n / 8 for n in range(8))], .018, True)
        rope([(x + .030, .398, z - .128), (x + .050, .414, z - .190), (x + .044, .412, z - .290), (x + .028, .404, z - .400), (x + .036, .398, z - .500), (x + .048, .394, z - .590)], .030, False)


    # ------------------------------------------------------------------------------------------------ the lamp
    def bracket(self):
        """A forged bar through the keystone, its end rolled up, a bent stay under it, and a round plate where it leaves the stone."""
        iron = lambda path, r, called: (self.add(shape.tube(shape.smooth(path, .022), r, 7), called, "iron", "y"), kit.crisp(self.parts[-1], 50.0))
        x, y, z = LAMP.x, LAMP.y, BAR
        self.add(shape.solid([[Vector((x + a * w, at, z + b * w)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for at, w in ((-.30, .016), (.30, .016), (y - .02, .0125))]), "bar", "iron", "y")
        iron([(x, y - .05, z), (x, y + .05, z), (x, y + .105, z + .028), (x, y + .108, z + .075), (x, y + .070, z + .095), (x, y + .045, z + .068), (x, y + .062, z + .045)], .0095, "scroll")
        iron([(x, .285, 3.275), (x, .335, 3.300), (x, .365, 3.365), (x, .375, 3.430), (x, .425, 3.480), (x, .50, 3.490)], .0105, "stay")
        self.add(shape.lathe([(0.0, .0), (.052, .0), (.050, .012), (.030, .020), (0.0, .022)], 10), "plate", "iron", move=Matrix.Translation((x, .306, z)) @ Matrix.Rotation(math.radians(-90.0), 4, "X"))
        iron([(x, y, z + .016), (x + .019, y, z), (x + .015, y, z - .022), (x, y, z - .032), (x - .015, y, z - .022), (x - .019, y, z), (x, y, z + .016)], .0055, "loop")

    def make_lamp(self):
        """The lantern: sheet iron toward the bridge, horn toward the town, open below, and its lower edge cut slanting."""
        wide, narrow, head, foot = .212, .128, 3.150, 2.770                                   # to its corners: under the dome, below
        middle = Vector((LAMP.x, LAMP.y, 0.0))
        lean = (wide - narrow) / (head - foot)
        add = lambda solid, called, material="iron", grain="x", move=None: self.add(solid, called, material, grain, self.lamp, Matrix.Translation(middle) @ (move or Matrix()))

        def edge(k, more=0.0, up=None):
            """The corner k of the eight at its lower end (or at the height `up`), `more` metres farther out."""
            a = math.radians(22.5 + 45.0 * k)
            z = up if up is not None else (HANG - OPEN * math.sin(a) * (narrow - lean * foot)) / (1.0 + OPEN * math.sin(a) * lean)
            r = narrow + lean * (z - foot) + more
            return Vector((r * math.cos(a), r * math.sin(a), z))
        for k in range(8):
            toward = math.sin(math.radians(45.0 * (k + 1)))                                  # which way this side looks: 1 the bridge, -1 the town
            glass, thick = toward < -.2, .004
            rings = [[p.lerp(q, .012), q.lerp(p, .012)] for p, q in ((edge(k, d, u), edge(k + 1, d, u)) for u in (None, head) for d in (0.0, -thick))]      # they end inside the corner bars
            low_out, low_in, up_out, up_in = rings
            add(shape.solid([[low_out[0], low_in[0], up_in[0], up_out[0]], [low_out[1], low_in[1], up_in[1], up_out[1]]]), "horn" if glass else "sheet", "flame" if glass else "iron", "z")
            add(shape.tube([edge(k, .002), edge(k, .002, head)], .0075, 5), "corner", "iron", "z")
            if not glass:                                                                    # two seams across each sheet, where it is folded
                for share in (.36, .70):
                    a, b = (edge(j, .001, edge(j).z + (head - edge(j).z) * share) for j in (k, k + 1))
                    add(shape.tube([a, b], .0036, 4), "seam")
        add(shape.tube([edge(k, .004) for k in range(8)], .0085, 6, closed=True), "rim")
        add(shape.tube([edge(k, .006, head) for k in range(8)], .0105, 6, closed=True), "belt")
        for k in (0, 3, 4, 7):                                                               # its four small feet, for the day it is taken down
            p = edge(k)
            out = Vector((p.x, p.y, 0.0)).normalized()
            add(shape.tube([p + out * .002, p + out * .004 - UP * .024, p + out * .018 - UP * .036, p + out * .028 - UP * .030], [.0062, .0055, .005, .004], 5), "foot")
        add(shape.lathe([(0.0, head + .004), (wide - .012, head + .004), (wide - .010, head + .014), (.176, 3.198), (.142, 3.228), (.098, 3.252), (.066, 3.262), (.060, 3.270), (.094, 3.302), (.096, 3.309), (.088, 3.312), (0.0, 3.318)], 16, start=.5), "dome")
        kit.crisp(self.lamp[-1], 32.0)
        hoop = [(-math.cos(t) * (wide + .010), 0.0, head + .002 + math.sin(t) * (BAR - .030 - head)) for t in (math.pi * k / 14.0 for k in range(15))]
        add(shape.tube([Vector(p) for p in hoop], .0078, 7), "hoop", "iron", "x")
        kit.crisp(self.lamp[-1], 50.0)
        for a in (-1, 1):
            add(shape.lathe([(0.0, -.012), (.013, -.010), (.013, .010), (0.0, .012)], 7), "stud", "iron", "z", Matrix.Translation((a * (wide + .010), 0, head)))
        # inside: the mirror between the flame and the bridge, the burner, the flame
        shield = [(-.060, 2.972), (.060, 2.972), (.080, 2.992), (.080, 3.100), (.055, 3.125), (-.055, 3.125), (-.080, 3.100), (-.080, 2.992)]
        add(shape.prism(shield, .030, .034, "y"), "mirror", "iron", "x")
        add(shape.lathe([(0.0, 2.955), (.030, 2.957), (.034, 2.966), (.034, 2.990), (.012, 2.996), (.010, 3.004), (0.0, 3.004)], 10), "burner")
        for a in (-1, 1):
            add(shape.tube([Vector((a * .03, 0, 2.972)), Vector((a * .10, 0, 2.975)), edge(3 if a < 0 else 0, -.004, 2.99) * Vector((1, 0, 0)) + Vector((0, 0, 2.99))], .0045, 5), "arm")
        add(shape.lathe([(0.0, 3.002), (.012, 3.010), (.0155, 3.022), (.011, 3.042), (.004, 3.062), (0.0, 3.070)], 9), "flame", "flame", "z")


def doubled(made):
    """Whether a stone has folds that lie flat on itself."""
    return kit._folded(np.array([[loop.vert.co[:] for loop in three] for three in made.calc_loop_triangles()]))[0] > 1e-5


def volume(item):
    made = bmesh.new()
    made.from_mesh(item.data)
    out = made.calc_volume()
    made.free()
    return out


# ------------------------------------------------------------------------------------------------ after the finish
def tone(name="gate_d", keep=0.45, contrast=0.60):
    """Changes the finished textures (work/scanned/) of the stone, and nothing else on them.

    1. The game's lamp throws no shadow of its own lantern. So the stone that lies behind its iron is painted darker: over the slanting plane of its lower edge.
    2. A stone half a metre from the lamp is forty times as bright as one at the foot: it burned out to a bare photograph, while the wall beside it was all pen
       strokes. Its own colour is darkened by how much light it gets, and its lines get stronger by as much as the light takes from them.
    3. The photograph's patches of colour are calmed, on all stones alike."""
    import shutil

    import dress
    stage = kit.Stage()
    file = kit.DRESSED / (name + ".glb")
    raw, ends = kit.WORK / "toned", (".glb", "_colour.png", "_lines.exr")                        # what the finish wrote, so that this can be done again
    raw.mkdir(exist_ok=True)
    stamp = raw / (name + ".txt")
    done = stamp.exists() and stamp.read_text() == str((kit.DRESSED / (name + "_colour.png")).stat().st_mtime_ns)
    for end in ends:
        here, there = kit.DRESSED / (name + end), raw / (name + end)
        shutil.copy2(*((there, here) if done else (here, there)))
    model = kit._import(file)
    items = [o for o in model if o.type == "MESH" and any(m.name.split(".")[0] == name for m in o.data.materials)]
    material = next(m for o in items for m in o.data.materials if m.name.split(".")[0] == name)
    kept = kit.DRESSED / (name + "_colour.png")
    picture = bpy.data.images.load(str(kept))
    picture.colorspace_settings.name = "Non-Color"
    wide, high = picture.size

    def read(image, bands=slice(0, 3)):
        got = np.empty(image.size[0] * image.size[1] * 4, dtype=np.float32)
        image.pixels.foreach_get(got)
        got = got.reshape(image.size[1], image.size[0], 4)[..., bands].copy()
        bpy.data.images.remove(image)
        return got
    colour = read(picture)
    shiny = bpy.data.images.load(str(kit.DRESSED / (name + "_rough.png")))
    shiny.colorspace_settings.name = "Non-Color"
    metal = read(shiny, 2)
    # where each spot of the picture lies on the gate, and which way it looks
    stage.scene.render.engine, stage.scene.cycles.samples = "CYCLES", 1
    layers = {}
    for kind in ("Position", "Normal"):
        image = bpy.data.images.new(kind, wide, high, alpha=True, float_buffer=True, is_data=True)
        image.generated_color = (0, 0, 0, 0)
        made = bpy.data.materials.new(kind)
        made.use_nodes = True
        nodes, links = made.node_tree.nodes, made.node_tree.links
        nodes.clear()
        space, shine, out, goal = (nodes.new("ShaderNode" + n) for n in ("NewGeometry", "Emission", "OutputMaterial", "TexImage"))
        links.new(space.outputs[kind], shine.inputs["Color"])
        links.new(shine.outputs[0], out.inputs["Surface"])
        goal.image = image
        nodes.active = goal
        # numbers below 0 do not survive as light: moved up by 5
        more = nodes.new("ShaderNodeVectorMath")
        more.inputs[1].default_value = (5.0, 5.0, 5.0)
        links.new(space.outputs[kind], more.inputs[0])
        links.new(more.outputs[0], shine.inputs["Color"])
        before = []
        for o in items:
            o.data.uv_layers.active = o.data.uv_layers[0]
            o.data.uv_layers[0].active_render = True
            before.append([slot.material for slot in o.material_slots])
            for slot in o.material_slots:
                slot.material = made
        bpy.ops.object.select_all(action="DESELECT")
        for o in items:
            o.select_set(True)
        bpy.context.view_layer.objects.active = items[0]
        bpy.ops.object.bake(type="EMIT", margin=4, use_clear=True)
        for o, was in zip(items, before):
            for slot, m in zip(o.material_slots, was):
                slot.material = m
        layers[kind] = read(image)
        layers[kind] -= 5.0
    show = lambda v: np.clip(kit.display(np.maximum(v, 0.0)), 0, 1)
    pen = lambda v, body: 1.16 - 1.42 * np.clip(show(v + 0.02) * (0.62 + 0.42 * show(body)), 0, 1)
    stronger, count, whole, least = np.ones((high, wide), dtype=np.float32), 0, 0.0, 1.0
    bands = [slice(k, k + 256) for k in range(0, high, 256)]
    is_stone = lambda band: (layers["Position"][band][..., 0] > -4.9) & (metal[band] < 0.10) & (np.abs(layers["Position"][band][..., 1]) < 0.345)
    parts = [(is_stone(band), band) for band in bands]
    mean = (sum(kit.linear(colour[band][on]).sum(0, dtype=np.float64) for on, band in parts) / sum(on.sum() for on, _band in parts)).astype(np.float32)
    for on, band in parts:                                       # in bands: a big picture would not fit into memory at once
        spot, way, body = layers["Position"][band], layers["Normal"][band], kit.linear(colour[band]).astype(np.float32)
        to = np.array((LAMP.x, LAMP.y, 2.9), dtype=np.float32) - spot
        far = np.maximum(np.sqrt((to ** 2).sum(-1)), 0.05)
        light = np.clip((to * way).sum(-1) / far, 0, 1) / far * 4.0 * np.clip(1.0 - (far / 8.6) ** 4, 0, 1) ** 2
        over = (spot[..., 2] - (HANG - OPEN * (spot[..., 1] - LAMP.y))) / (0.10 + 0.10 * far)      # over the plane of the lantern's lower edge
        shade = np.clip(over * 0.5 + 0.5, 0, 1)
        shade = 1.0 - (1.0 - SHADE) * shade * shade * (3.0 - 2.0 * shade)
        wanted = light * shade
        wanted = wanted / (1.0 + wanted / KNEE)
        share = np.where(light > 1e-3, wanted / np.maximum(light, 1e-3), 1.0)
        gray = np.maximum(body @ np.array((0.21, 0.72, 0.07), dtype=np.float32), 1e-5)[..., None]
        calm = gray + (body - gray) * keep
        calm = mean.mean() * (np.maximum(calm, 1e-5) / mean.mean()) ** contrast * (mean / mean.mean()) ** 0.5
        new = np.where(on[..., None], calm * np.maximum(share, 0.06)[..., None] * PALER, body)
        stronger[band] = np.where(on, np.clip(np.clip(pen(wanted, gray[..., 0]), .12, .62) / np.maximum(pen(light, new.max(-1)), 0.05), 0.5, 9.0), 1.0)
        colour[band] = show(new)
        count, least = count + on.sum(), min(least, float(share[on].min()) if on.any() else 1.0)
    layers.clear()
    dress.picture(name + "_colour", colour, True)
    lines = bpy.data.images.load(str(kit.DRESSED / (name + "_lines.exr")))
    lines.colorspace_settings.name = "Non-Color"
    exact = read(lines)
    small = stronger[1::2, 1::2][:exact.shape[0], :exact.shape[1]]
    exact[..., 2] *= small
    dress.exact(name + "_lines", exact, stage.scene)
    # the model carries its colour too
    node = next(n for n in material.node_tree.nodes if n.type == "TEX_IMAGE" and any(l.to_socket.name == "Base Color" for l in n.outputs["Color"].links))
    full = np.ones((high, wide, 4), dtype=np.float32)
    full[..., :3] = colour
    fresh = bpy.data.images.new(name + "_colour", wide, high, alpha=False)
    fresh.pixels.foreach_set(full.ravel())
    fresh.pack()
    node.image = fresh
    bpy.ops.object.select_all(action="DESELECT")
    for o in model:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(file), export_format="GLB", use_selection=True, export_yup=True, export_texcoords=True, export_normals=True, export_tangents=False,
                              export_materials="EXPORT", export_image_format="JPEG", export_image_quality=93, export_extras=True)
    stamp.write_text(str((kit.DRESSED / (name + "_colour.png")).stat().st_mtime_ns))
    print("tone: %d spots of stone, their mean colour was %s, light share %.2f to 1, lines up to %.1f times as strong" % (count, mean.round(3), least, small.max()))


def build(name="gate_d"):
    if not (base.HERE / "old_iron" / "photographs.json").exists():
        import hook
        hook.iron()
    gate = Real(name)
    gate.core()
    for side in (1, -1):
        gate.post(side)
        gate.pins(side)
        gate.guard(side)
        gate.springer(side)
        gate.arch(side)
        gate.rubble(side)
    gate.keystone()
    gate.coping()
    for side, z, broken, tilt in ((1, .50, False, 2.0), (1, 1.90, False, -3.0), (-1, .47, False, -14.0), (-1, 1.86, True, 0.0)):
        gate.hook(side, z, broken, tilt)
    gate.hinge(1, 1.90)
    gate.coil(-(HALF + .125), 1.905)
    gate.tether(-2.915, 1.13)
    gate.bracket()
    gate.make_lamp()
    for line in gate.report:
        print("rock:", *line)
    parts = {}
    for item in gate.parts:
        key = item.name.split(".")[0]
        parts[key] = parts.get(key, 0) + sum(len(p.vertices) - 2 for p in item.data.polygons)
    print("parts:", dict(sorted(parts.items(), key=lambda kv: -kv[1])))
    whole, lamp = kit.join(gate.parts, name), kit.join(gate.lamp, "lamp")
    lamp.data.transform(Matrix.Translation(-LAMP))
    lamp.location = LAMP
    return whole


if __name__ == "__main__":
    if "tone" in sys.argv:
        tone()
        sys.exit(0)
    build()
    sys.exit(0 if (kit.finish("gate_d") if "--quick" not in sys.argv else kit.export("gate_d") and kit.check("gate_d")) else 1)
