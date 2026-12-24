"""see_clip.py: clips of any model that has a rig, as plain gray pictures from a fixed place, a row for each clip. For whoever works on a move that is no figure's.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/tools/see_clip.py -- <file.blend or model> <picture.png> clip:0,1.2,1.4,2.6 [clip:...]
        eye=x,y,z at=x,y,z [size=320x240] [angle=60] [ground=0]      seconds, not pictures; ground: a floor at that height, with a hole of the size hole=x0,y0,x1,y1
"""
import pathlib
import sys

P = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(P / "tools"), str(P / "make")]
import math

import bpy
import kit
import numpy as np

file, out, *words = sys.argv[sys.argv.index("--") + 1:]
opt = dict(w.split("=", 1) for w in words if "=" in w)
clips = [w.split(":") for w in words if ":" in w and "=" not in w]
numbers = lambda text: tuple(float(v) for v in text.split(","))
stage = kit.Stage()
path = pathlib.Path(file) if file.endswith(".blend") else P / "work" / (file + ".blend")
with bpy.data.libraries.load(str(path)) as (src, dst):
    dst.objects = [o for o in src.objects if not o.startswith(("GUIDE", "REF_"))]
    dst.actions = list(src.actions)
model = [o for o in dst.objects if o is not None and o.type in ("MESH", "ARMATURE")]
for o in model:
    stage.scene.collection.objects.link(o)
rig = next(o for o in model if o.type == "ARMATURE")
if "ground" in opt:
    z = float(opt["ground"])
    x0, y0, x1, y1 = numbers(opt.get("hole", "0,0,0,0"))
    for low, high in (((-4, -4), (x0, 4)), ((x1, -4), (4, 4)), ((x0, y1), (x1, 4)), ((x0, -4), (x1, y0))):
        stage.scene.collection.objects.link(kit._box("ground", (*low, z - 0.02), (*high, z)))
wide, high = (int(v) for v in opt.get("size", "320x240").split("x"))
rows = []
for name, times in clips:
    act = bpy.data.actions[name]
    rig.animation_data_create()
    rig.animation_data.action = act
    if act.slots:
        rig.animation_data.action_slot = act.slots[0]
    row = []
    for t in numbers(times):
        stage.scene.frame_set(int(round(t * kit.FPS)))
        stage.look(numbers(opt["eye"]), numbers(opt["at"]), math.radians(float(opt.get("angle", 60))))
        b = stage.buffers(wide, high)
        row.append(kit._smaller(kit._clay(b, stage.eye, b["colour"] * 2.4 + 0.02), 2))
    rows.append(np.concatenate(row, axis=1))
broad = max(r.shape[1] for r in rows)
kit._save(np.concatenate([np.pad(r, ((0, 4), (0, broad - r.shape[1]), (0, 0))) for r in rows]), pathlib.Path(out))
print("see_clip:", out)
