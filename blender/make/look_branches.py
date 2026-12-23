"""look_branches.py: three bent branches that carry the lanterns, one for each section of the bridge. A stand-in for the living scene
(make/night.py) until the lantern pole is picked: idea B of make/look_pole.py, three times different, so that six in a row do not look
copied. The hook is where the contract has it: 2.3 m over the middle of the section.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/look_branches.py

Writes work/branch_a.glb, branch_b.glb and branch_c.glb. The origin is the foot on the side beam's top; the arm reaches to -x.
"""
import math
import pathlib
import random
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import bpy
import kit
import shape
from mathutils import Matrix, Vector

FOOT = Vector((2.375, 0.0, -0.08))                                 # in the bridge's metres, from the middle of a section

BRANCHES = {
    # way: (x, y, z, half its thickness), from the foot to the tip. stubs: (how far along, 0 to 1; which side in degrees; how long)
    "branch_a": {"seed": 4,
        "way": [(2.385, 0, -.09, .058), (2.400, 0, .45, .057), (2.432, .02, 1.05, .055), (2.375, -.015, 1.62, .055), (2.145, .02, 2.14, .053), (1.665, -.02, 2.50, .046),
                (1.105, .03, 2.60, .040), (.585, -.02, 2.66, .034), (.145, 0, 2.58, .029), (-.02, 0, 2.44, .023)],
        "forks": [[(2.150, .02, 2.12, .034), (2.300, .045, 2.30, .031), (2.372, .06, 2.47, .027)], [(1.120, .03, 2.60, .024), (1.030, .05, 2.71, .020), (.965, .065, 2.84, .016)]],
        "stubs": [(.17, 200, .020), (.30, 60, .034), (.45, 250, .024), (.71, 95, .030), (.84, 10, .018)]},
    "branch_b": {"seed": 9,                                         # a straighter one, that needed a strut
        "way": [(2.385, 0, -.09, .056), (2.372, .01, .50, .055), (2.405, -.02, 1.10, .053), (2.410, 0, 1.72, .052), (2.330, .025, 2.22, .050), (2.030, .01, 2.545, .046),
                (1.500, -.03, 2.62, .040), (.900, .02, 2.575, .035), (.350, .015, 2.60, .029), (.075, 0, 2.52, .025), (-.02, 0, 2.43, .021)],
        "forks": [[(2.300, .02, 2.26, .030), (2.375, -.01, 2.46, .028), (2.352, -.045, 2.68, .024), (2.392, -.05, 2.86, .019)]],
        "strut": [(2.452, .062, 1.18, .030), (2.150, .068, 1.68, .031), (1.800, .058, 2.13, .029), (1.330, .040, 2.665, .025)],
        "ties": [(.300, 2.6), (.690, 3.2)],
        "stubs": [(.12, 40, .030), (.38, 230, .028), (.60, 120, .022), (.78, 300, .026)]},
    "branch_c": {"seed": 15,                                        # it forks at the height of a chest; one half was cut off
        "way": [(2.385, 0, -.09, .062), (2.415, -.01, .40, .061), (2.380, .02, .90, .060), (2.330, .01, 1.36, .056), (2.115, -.02, 1.86, .050), (1.735, .01, 2.24, .046),
                (1.225, .03, 2.50, .041), (.700, -.01, 2.62, .035), (.240, .01, 2.63, .029), (.035, 0, 2.54, .025), (-.02, 0, 2.43, .021)],
        "forks": [[(2.345, .01, 1.28, .046), (2.420, .03, 1.62, .043), (2.440, .02, 1.98, .040), (2.410, -.01, 2.22, .037)], [(.705, -.01, 2.62, .022), (.600, -.05, 2.72, .018), (.560, -.09, 2.83, .014)]],
        "stubs": [(.20, 330, .026), (.33, 170, .036), (.56, 80, .024), (.68, 240, .030), (.90, 60, .016)]},
}


def limb(points, chance, sides=8, step=0.13, tip=0.0):
    """A branch without its bark: eight flats that wander, a swelling here and there. `points`: (x, y, z, half its thickness)."""
    path = [Vector(p) for p in shape.smooth([p[:3] for p in points], step)]
    frames, whole = shape._frames(path, False)
    run, marks = 0.0, [0.0]
    for a, b in zip(points, points[1:]):
        run += (Vector(b[:3]) - Vector(a[:3])).length
        marks.append(run)
    thick = lambda t: next((points[k][3] + (points[k + 1][3] - points[k][3]) * (t - marks[k] / run) / max(1e-6, (marks[k + 1] - marks[k]) / run)
                            for k in range(len(marks) - 1) if t <= marks[k + 1] / run + 1e-9), points[-1][3])
    ways = [math.tau * (k + chance.uniform(-.16, .16)) / sides for k in range(sides)]
    phase, slow = [chance.uniform(0, math.tau) for _k in range(sides)], [chance.uniform(2.2, 5.0) for _k in range(sides)]
    rings, runs = [], []
    for place, right, up, far in frames:
        r = thick(far / whole) * (1.0 + 0.11 * math.sin(far * 7.0 + phase[0]) * math.sin(far * 2.3 + phase[1]))
        rings.append([place + (right * math.cos(a + far * .22) + up * math.sin(a + far * .22)) * r * (1.0 + 0.12 * math.sin(far * w + p)) for a, p, w in zip(ways, phase, slow)])
        runs.append(far)
    if tip:                                                        # the last cut: one blow of the axe, aslant
        way = (path[-1] - path[-2]).normalized()
        rings[-1] = [p + way * tip * (p - path[-1]).normalized().dot(frames[-1][1]) * (p - path[-1]).length for p in rings[-1]]
    return rings, runs


def put(home, rings, runs, material, crease):
    """The solid of `rings` with its grain along it: u is metres from the foot, v metres round it."""
    made = shape.solid(rings)
    item = shape.put(home, made, "piece", material)
    mesh, spots = item.data, {}
    for ring, far in zip(rings, runs):
        round_ = 0.0
        for k, p in enumerate(ring):
            spots[tuple(round(c, 5) for c in p)] = (far, round_, k)
            round_ += (ring[(k + 1) % len(ring)] - p).length
    layer = mesh.uv_layers.new(name="UVMap")
    girth = [sum((ring[(k + 1) % len(ring)] - ring[k]).length for k in range(len(ring))) for ring in rings]
    for face in mesh.polygons:
        found = [spots[tuple(round(c, 5) for c in mesh.vertices[mesh.loops[l].vertex_index].co)] for l in face.loop_indices]
        over = max(f[2] for f in found) - min(f[2] for f in found) > len(rings[0]) // 2
        lid = max(f[0] for f in found) - min(f[0] for f in found) < 1e-4
        for l, (far, turn, k) in zip(face.loop_indices, found):
            p = mesh.vertices[mesh.loops[l].vertex_index].co
            layer.data[l].uv = (p.z * .7 + p.x * .7, p.y) if lid else (far, turn + (girth[0] if over and k < len(rings[0]) // 2 else 0.0))
    kit.crisp(item, crease)
    return item


def build(name):
    about = BRANCHES[name]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    home, chance, parts = bpy.context.scene.collection, random.Random(about["seed"]), []
    here = lambda line: [(x - FOOT.x, y - FOOT.y, z - FOOT.z, r) for x, y, z, r in line]
    trunk, runs = limb(here(about["way"]), chance)
    parts.append(put(home, trunk, runs, "wood_beam", 26.0))
    for line in about["forks"]:
        parts.append(put(home, *limb(here(line), chance, 7, 0.10, tip=0.75), "wood_beam", 26.0))
    middle = lambda share: (lambda k: (sum(trunk[k], Vector()) / len(trunk[k]), trunk[k], (sum(trunk[min(k + 1, len(trunk) - 1)], Vector()) - sum(trunk[max(k - 1, 0)], Vector())).normalized()))(
        int(round(share * (len(trunk) - 1))))
    for share, side, long in about["stubs"]:                       # where its twigs were: cut off short, never the same way
        spot, ring, way = middle(share)
        out = Matrix.Rotation(math.radians(side), 3, way) @ way.orthogonal().normalized()
        thick = (ring[0] - spot).length
        lean = (out + way * chance.uniform(.15, .55)).normalized()
        end = spot + lean * (thick + long)
        r = thick * chance.uniform(.36, .52)
        line = [(*(spot + lean * thick * .55), r * 1.5), (*(spot + lean * thick * 1.02), r * 1.12), (*end, r)]
        parts.append(put(home, *limb(line, chance, 6, 0.04, tip=chance.uniform(.3, .8)), "wood_beam", 26.0))
    if "strut" in about:
        parts.append(put(home, *limb(here(about["strut"]), chance, 7, 0.16, tip=.5), "wood_beam", 26.0))
        for share, turns in about["ties"]:                         # a few turns of rope hold it
            spot, ring, way = middle(share)
            thick = (ring[0] - spot).length
            tie = shape.wind(thick * 1.02 + .012, thick * 1.02 + .045, .011, turns, corner=.03, step=.055)
            move = Matrix.Translation(spot + Vector((0, .035, 0))) @ way.to_track_quat("Z", "Y").to_matrix().to_4x4()
            item = shape.put(home, shape.tube([move @ p for p in tie], .011, 5), "tie", "rope")
            kit.crisp(item, 60.0), kit.unwrap(item, "z")
            parts.append(item)
    eye = Vector((-0.045, 0.004, 2.375)) - FOOT                     # the loop the lantern's hook goes into
    ring = [eye + Vector((.034 * math.sin(a), 0, .075 * math.cos(a))) for a in (math.tau * i / 14 for i in range(14))]
    parts.append(shape.put(home, shape.tube(ring, .009, 6, closed=True), "loop", "rope"))
    spot, tip = trunk[-3], trunk[-1]
    way = (sum(tip, Vector()) - sum(spot, Vector())).normalized()
    centre, thick = sum(trunk[-2], Vector()) / len(trunk[-2]), (trunk[-2][0] - sum(trunk[-2], Vector()) / len(trunk[-2])).length
    tie = shape.wind(thick, thick, .008, 3.4, corner=.012, step=.02)
    move = Matrix.Translation(centre - way * .025) @ way.to_track_quat("Z", "Y").to_matrix().to_4x4()
    parts.append(shape.put(home, shape.tube([move @ p for p in tie], .008, 6), "tie", "rope"))
    for item in parts[-2:]:
        kit.crisp(item, 60.0), kit.unwrap(item, "z")
    r = about["way"][0][3]
    for z in (.10, .15):                                           # its foot is shod where it stands on the beam
        item = shape.put(home, shape.band(shape.outline(r + .003, r + .003, sides=8), .006, -.017, .017), "band", "iron", Matrix.Translation((.010, 0, z)))
        kit.crisp(item, 30.0), kit.unwrap(item, "z")
        parts.append(item)
    whole = kit.join(parts, name)
    bpy.ops.object.select_all(action="DESELECT")
    whole.select_set(True)
    kit.WORK.mkdir(parents=True, exist_ok=True)
    out = kit.WORK / (name + ".glb")
    bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", use_selection=True, export_yup=True, export_texcoords=True, export_normals=True, export_materials="EXPORT")
    low, high = kit._bounds([whole])
    print("built: %s, %d triangles, %s to %s" % (out, sum(len(p.vertices) - 2 for p in whole.data.polygons), [round(v, 3) for v in low], [round(v, 3) for v in high]))


if __name__ == "__main__":
    for word in BRANCHES:
        build(word)
