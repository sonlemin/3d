"""gate_d: the gate of make/gate.py once more, every stone of it broken from a real rock, and with what people left on it.

    python3 <folder>/tools/base.py get moon_rock_02:1k moon_rock_05:1k moon_rock_06:1k rock_07:1k large_castle_door:2k
    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/gate_real.py -- gate_d

The plan is the old one: posts laid by turns of one stone, two beside and two behind each other; an arch flat in the middle and round at
the sides, which hides none of the town's windows; the lamp on its oak arm through the keystone. What is new:

- A stone is no cut block any more. rock() takes a scanned rock (Poly Haven, CC0), turns it, blows it up until it more than fills its place, and
  presses it flat where a neighbour lies: flat beds and joints, and between them the rock's own broken edges and hollows.
- Such stones do not close. So there is old mortar behind them, a hand's breadth deep in the joints (core), in the posts and all round the arch.
- The two carts' tracks: the course at the height of the hubs is ground back, the guard stones lean, one arch stone slipped and is held by wedges.
- On the pins the doors hung on: one long hinge of a real old door is still there, folded back against the wall; on the broken one hangs a coil
  of spare rope. An iron ring for animals.

The opening of 5.0 x 3.2 m stays empty, and nothing stands higher than before. Local axes: y looks at the bridge, z 0 is the ground.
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
from gate import HALF, LAMP, POST, SPRING, TIGHT, TURN, UP, WIDE, dressed, ring
from mathutils import Matrix, Vector

ROCKS = ("moon_rock_02", "rock_07", "moon_rock_05", "moon_rock_06")
FINE = {"near": 185, "mid": 138, "far": 84}                    # how many triangles are left of a rock: in front, in the arch, at the back
ROCKY = {"block", "impost", "arch stone", "keystone", "springer", "filling", "slab", "boulder", "guard stone"}
END = WIDE * TURN + TIGHT * (math.pi / 2.0 - TURN)              # how far along its lower edge the arch reaches, from its crown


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
            if called in ("boulder", "slab", "guard stone"):
                foot = n[2] < -0.8
                if foot or called == "guard stone" and n[1] < -0.5:
                    d += 0.0 if foot and called == "guard stone" else 0.065 if called == "boulder" else 0.024      # sinks into what it lies on or leans against
                else:
                    d, swell = d - 0.014, 0.020
            elif n[1] > 0.6 and c[1] > 0.15:
                d, swell = (d - 0.004, 0.010) if hinge else (d - 0.016, 0.046)       # the side the bridge looks at: the rock as it broke
            elif n[1] < -0.6 and c[1] < -0.15:
                d, swell = d - 0.016, 0.014
            elif r is not None:
                along = n[0] * r.x + n[2] * r.y
                if along < -0.7:
                    d, swell = d - 0.024, 0.022                                     # the opening stays empty
                elif along > 0.7:
                    d, swell = d - 0.024, 0.055                                     # the arch's back: uneven, as it was laid
            elif abs(n[0]) > 0.6 and n[0] * side < 0 and abs(c[0]) < 2.58:
                d, swell = d - 0.024, 0.022
                if called == "block" and abs(middle[2] - 0.762) < 0.20:
                    d -= 0.024                                                      # here the hubs of the carts ran along
            elif abs(n[0]) > 0.6 and n[0] * side > 0 and abs(c[0]) > 3.02:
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
        if called == "boulder":
            centre = centre + own @ np.array([0.0, 0.0, -0.035])
        hinge = called == "block" and middle[1] > -0.1 and (abs(middle[0]) < 2.80 and any(abs(middle[2] - z) < 0.20 for z in (0.48, 1.88)) or middle[0] < -2.70 and abs(middle[2] - 1.13) < 0.20)      # iron is let into these
        loose, walls = called in ("boulder", "guard stone", "slab"), self.walls(planes, middle, called, hinge)
        level = "far" if called == "block" and middle[1] < -0.02 else "near" if called in ("block", "guard stone") else "mid"
        for attempt in range(48):
            levels, size = self.raw[(self.used + attempt) % (2 if loose else len(self.raw))]       # the first two are lumps, the others wedges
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
            p = np.sign(p) * np.abs(p) ** (0.88 if loose and called != "slab" else 0.76)
            fill = (1.08 if loose and called != "slab" else 1.36 if hinge else 1.24) + 0.03 * (attempt % 12)
            p = (p * half * fill + centre) @ own
            for n, d, swell in walls:
                if swell:
                    over = np.maximum(p @ n - d, 0.0)
                    p = p - (over - swell * (1.0 - np.exp(-over / swell)))[:, None] * n
            for _pass in range(6):
                for n, d, swell in walls:
                    p = p - np.maximum(p @ n - d - swell, 0.0)[:, None] * n
                p[:, 2] = np.minimum(p[:, 2], 3.688)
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
            if good and fold < 1e-4 and share > (0.42 if loose else 0.52 if called == "impost" else 0.62) and len(kit.islands(made)) == 1:
                made.to_mesh(item.data)
                self.report.append((called, len(made.faces), round(share, 2), attempt))
                made.free()
                self.used += 1 + attempt
                item.data.update()
                kit.crisp(item, 38.0)
                return
            made.free()
        self.report.append((called, "kept as it was cut"))
        self.used += 1

    # ------------------------------------------------------------------------------------------------ the mortar
    def core(self):
        for side in (1, -1):
            x = sorted((side * (HALF + .082), side * (HALF + POST - .066)))
            self.add(shape.prism([(x[0], -.232), (x[1], -.232), (x[1], .226), (x[0], .226)], .02, SPRING + .02), "mortar")
            x = sorted((side * 2.52, side * 3.030))
            self.add(shape.prism([(x[0], -.200), (x[1], -.200), (x[1], .182), (x[0], .182)], 2.60 if side > 0 else 2.61, 3.25), "mortar")
        rings, many = [], 20
        for k in range(many + 1):
            s = (2.0 * k / many - 1.0) * (END - .01)
            low, high = ring(s, .072), ring(s, .305)
            rings.append([Vector((p.x, y, p.y)) for p, y in ((low, -.205), (high, -.205), (high, .186), (low, .186))])
        self.add(shape.solid(rings), "mortar")

    # ------------------------------------------------------------------------------------------------ the arch's first stones
    def springer(self, side):
        """Where the arch leaves the post: two wedges, and rubble that fills the corner behind them."""
        low, high = old.JOINTS[side][-1]
        middle, some = (low + END) / 2.0 + self.chance.uniform(-.02, .02), self.chance.uniform
        for a, b, a_, b_ in ((low, middle, high, middle - .01), (middle, END, middle - .01, END)):
            line = [ring(side * (a - .001), .010), ring(side * (a * .5 + b * .5), .006), ring(side * (b + .001), .010), ring(side * b_, .375 + some(-.02, .03)), ring(side * a_, .380 + some(-.02, .02))]
            self.add(dressed(line, -.258, some(.240, .268), self.chance), "springer")
        outer, top = side * (HALF + POST), ring(side * high, .395)
        a, b = ring(side * END, .280), ring(side * middle, .288)
        self.add(dressed([(a.x, SPRING + .004), (outer, SPRING + .004), (outer, b.y + .004), (b.x, b.y - .016)], -.252, .250, self.chance), "filling")
        self.add(dressed([(b.x, b.y - .012), (outer, b.y + .008), (outer, top.y - .02), (top.x - side * .02, top.y)], -.246, .232, self.chance), "filling")
        return top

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
        from hook import skin
        some, thick = self.chance.uniform, .0118

        def rope(path, sides, closed):
            """A rope along `path`, with a picture that runs along it."""
            path, rings, runs, run = [Vector(q) for q in path], [], [], 0.0
            many = len(path)
            for k, q in enumerate(path):
                ahead = (path[(k + 1) % many] - path[k - 1]) if closed else path[min(k + 1, many - 1)] - path[max(k - 1, 0)]
                side = ahead.cross(Vector((0.0, 1.0, 0.0)) if abs(ahead.normalized().y) < .7 else UP).normalized()
                out = side.cross(ahead).normalized()
                rings.append([q + (side * math.cos(math.tau * i / sides) + out * math.sin(math.tau * i / sides)) * thick * (.92 + .16 * ((k * 7) % 5) / 4.0) for i in range(sides)])
                runs.append(run)
                run += (path[(k + 1) % many] - q).length
            runs.append(run)
            item = skin(self.collection, rings, runs if closed else runs[:-1], math.tau * thick, 0.0, kit.material("rope"), "coil", closed=closed, turned=True, crease=110.0)
            self.parts.append(item)
        for k in range(6):
            wide, long, y, lean, path = some(.092, .128), some(.385, .465), .334 + .019 * (k % 3), some(-.018, .022), []
            for n in range(11):
                a = math.tau * n / 11
                t = (1.0 - math.cos(a)) / 2.0                   # 0 over the pin, 1 at the bottom; the neck is at 0.29
                path.append((x + wide * math.sin(a) * (.68 + .47 * t) * (1.0 - .42 * math.exp(-((t - .29) / .12) ** 2)) + lean * t + some(-.004, .004), y + .007 * math.sin(2.0 * a + k) + .018 * t, z + .007 * (k // 3) - long * t))
            rope(path, 5, True)
        for k, low in enumerate((.110, .134)):
            rope([(x + .002 + .070 * math.cos(a), .355 + .044 * math.sin(a), z - low - .007 * math.cos(a + 2.0 * k)) for a in (math.tau * n / 8 for n in range(8))], 4, True)
        rope([(x + .030, .398, z - .128), (x + .050, .414, z - .190), (x + .044, .412, z - .290), (x + .028, .404, z - .400), (x + .036, .398, z - .500), (x + .048, .394, z - .590)], 5, False)


def volume(item):
    made = bmesh.new()
    made.from_mesh(item.data)
    out = made.calc_volume()
    made.free()
    return out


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
        top = gate.springer(side)
        gate.arch(side)
        gate.shoulder(side, top)
    gate.keystone()
    gate.wedges()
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
    build()
    sys.exit(0 if (kit.finish("gate_d") if "--quick" not in sys.argv else kit.export("gate_d") and kit.check("gate_d")) else 1)
