"""look_hand.py: the warden's right hand closed round the ring of the lantern, and its sleeve. A stand-in for the pictures and films of
the bridge as the warden sees it (make/night.py), until the arms are picked and made (packages/5_warden.md). It is not in assets.json.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/look_hand.py

Writes work/warden_hand.glb. The origin is the top of the ring; x right, y ahead, z up, as the warden sees it. The ring's hoop has to run
along TURN degrees: turn the lantern by that much.
"""
import math
import pathlib
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "tools"), str(pathlib.Path(__file__).resolve().parent)]
import bpy
import kit
import look_dead as clay
import numpy as np
from look_dead import unit, v3

TURN = 17.0
SIZE = 0.190
ELBOW = v3((0.125, -0.34, -0.27))                                  # from the wrist


def axes():
    along = unit((-0.28, 0.95, 0.06))
    back = v3((0.10, -0.06, 1.0))
    back = unit(back - along * (back @ along))
    across = unit(np.cross(back, along))
    return along, back, across if across[0] < 0.0 else -across           # toward the thumb, which is on the left


def fist(s=SIZE):
    """The hand: its fingers go over the hoop, down before it and back under it."""
    along, back, across = axes()
    bar = v3((0.0, 0.0, -0.0042))
    knuckles = bar + along * 0.015 + back * 0.025
    wrist = knuckles - along * 0.44 * s
    stuff = clay.Clay((-0.13, -0.24, -0.10), (0.13, 0.09, 0.09), 0.0024)
    way = unit(ELBOW)
    stuff.limb([wrist + way * 0.100, wrist + way * 0.050, wrist + way * 0.012 - along * 0.004], [(0.0270, 0.0230), (0.0260, 0.0215), (0.0250, 0.0190)], side=across, step=0.015)
    stuff.limb([wrist + along * (k * s) for k in (-0.08, 0.08, 0.30, 0.45)], [(0.130 * s, 0.100 * s), (0.165 * s, 0.105 * s), (0.215 * s, 0.092 * s), (0.212 * s, 0.070 * s)],
               soft=0.012, side=across, step=0.012, facets=(0, 55, 125, 180, 235, 305), sharp=12)
    for k, (off, long, one, two, three) in enumerate(((0.158, 0.46, 74, 92, 50), (0.054, 0.51, 80, 90, 46), (-0.051, 0.48, 84, 90, 44), (-0.150, 0.39, 88, 88, 42))):
        spot, angle, r = knuckles + across * off * s - along * (0.010 * abs(k - 1)) * s * 2.0, 0.0, 0.056 * s * (1.0 if k < 3 else 0.88)
        path = [spot - along * 0.07 * s, spot]
        stuff.blob(spot + back * 0.022 * s, (0.060 * s, 0.062 * s, 0.050 * s), soft=0.010)       # its knuckle
        for share, turn in zip((0.44, 0.31, 0.25), (one, two, three)):
            angle += math.radians(turn)
            spot = spot + (along * math.cos(angle) - back * math.sin(angle)) * long * share * s
            path.append(spot)
        stuff.limb(path, [r, r * 1.06, r * 1.0, r * 0.93, r * 0.66], soft=0.004, side=across, step=0.008)
    root = wrist + along * 0.09 * s + across * 0.125 * s
    joint = root + along * 0.19 * s + across * 0.115 * s - back * 0.10 * s
    middle = knuckles + across * 0.205 * s - back * 0.215 * s - along * 0.03 * s
    tip = knuckles + across * 0.060 * s - back * 0.300 * s + along * 0.02 * s
    stuff.limb([root, joint, middle, tip], [0.082 * s, 0.074 * s, 0.064 * s, 0.044 * s], soft=0.008, side=back, step=0.010)
    for off in (0.104, 0.0, -0.100):                                                          # the hollows between the fingers' roots
        a = knuckles + across * off * s + back * 0.074 * s
        stuff.limb([a - along * 0.16 * s, a - along * 0.02 * s, a + along * 0.09 * s - back * 0.03 * s], [0.003, 0.0055, 0.006], soft=0.006, cut=True, step=0.008)
    return stuff, wrist


def sleeve(wrist):
    """A coat's sleeve with its cuff turned back, pushed into folds toward the elbow."""
    along, back, across = axes()
    elbow = wrist + ELBOW
    way = unit(wrist - elbow)
    end = wrist - way * 0.046
    stuff = clay.Clay(np.minimum(elbow, wrist) - 0.075, np.maximum(elbow, wrist) + 0.075, 0.0031)
    side = unit(np.cross((0.0, 0.0, 1.0), way))
    stuff.limb([elbow, elbow + way * 0.17, end - way * 0.05, end + way * 0.012], [(0.062, 0.058), (0.053, 0.050), (0.0455, 0.0425), (0.0440, 0.0410)], side=side, step=0.02,
               facets=clay.SLEEVE, sharp=9)
    chance = np.random.default_rng(4)
    up = unit(np.cross(way, side))
    for k, (far, lean, high) in enumerate(((0.072, 0.010, 0.0062), (0.094, -0.012, 0.0080), (0.119, 0.014, 0.0090), (0.150, -0.010, 0.0095), (0.190, 0.018, 0.0100))):
        middle, wide = end - way * far, 0.0440 + 0.060 * far * 0.95
        first = chance.uniform(0.0, 6.28)
        ring = [middle + (side * math.cos(first + t) + up * math.sin(first + t)) * (wide - 0.003) + way * lean * math.sin(t * 0.5 + 0.4) for t in np.linspace(0.0, 4.6 + 0.8 * (k % 2), 15)]
        stuff.limb(ring, [high * min(1.0, 0.35 + 2.6 * min(t, 1.0 - t)) for t in np.linspace(0.0, 1.0, 15)], soft=0.011, step=0.012)
    cuff = stuff.twin()
    cuff.limb([end - way * 0.047, end + way * 0.030], [(0.0525, 0.0495), (0.0555, 0.0525)], side=side, step=0.02, facets=clay.SLEEVE, sharp=10)
    cuff.flat(end - way * 0.040, -way, around=end, reach=0.2)
    cuff.flat(end + way * 0.018, way, around=end, reach=0.2)
    stuff.add(cuff)
    stuff.flat(elbow + way * 0.03, -way, around=elbow, reach=0.3)
    hollow = [end - way * 0.012, end + way * 0.05]
    stuff.limb(hollow, [(0.0350, 0.0320), (0.0390, 0.0360)], side=side, step=0.02, cut=True)
    return stuff


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    home = bpy.context.scene.collection
    stuff, wrist = fist()
    hand = stuff.skin(home, "warden_skin", 3600, crease=46.0, smooth=2)
    arm = sleeve(wrist).skin(home, "warden_cloth", 2600, crease=36.0, smooth=1)
    whole = kit.join([hand, arm], "warden_hand")
    kit.unwrap(whole, "y")
    bpy.ops.object.select_all(action="DESELECT")
    whole.select_set(True)
    kit.WORK.mkdir(parents=True, exist_ok=True)
    out = kit.WORK / "warden_hand.glb"
    bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", use_selection=True, export_yup=True, export_texcoords=True, export_normals=True, export_materials="EXPORT")
    low, high = kit._bounds([whole])
    print("built: %s, %d triangles, %s to %s" % (out, sum(len(p.vertices) - 2 for p in whole.data.polygons), [round(v, 3) for v in low], [round(v, 3) for v in high]))


if __name__ == "__main__":
    build()
