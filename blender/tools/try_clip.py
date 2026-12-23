"""try_clip.py: tries a clip on a finished body without building the body again, and says what goes through what. For whoever works on a move.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/tools/try_clip.py -- <model> <clip> <picture.png>
        [count=8 | frames=0,12,24] [ways=left,front,back,right,three,other,behind,above,under,eye] [size=260] [row=8]
        [at=x,y,z] [tall=2.5]     look at that place, that many metres high (else: the whole move)
        [line=1]                  draws the line of a hook at x 0, y .49
        [fast=6]                  names the points that move faster than that, m/s: a jump in a clip shows here

It takes the body from work/<model>.blend and the clips from clips(rig, only) in make/<model>.py. The boxes of the clip's "with" in
assets.json are drawn in blue; a point more than 2 cm inside one is told with the bone it hangs on.
"""
import sys, pathlib, importlib, time
P = pathlib.Path(__file__).resolve().parent.parent; sys.path[:0] = [str(P / "tools"), str(P / "make")]
import kit, bpy, numpy as np
name, clip, out, *more = sys.argv[sys.argv.index("--") + 1:]
opt = dict(m.split("=", 1) for m in more)
WAY = {"front": (0, -1, .08), "left": (1, 0, .08), "right": (-1, 0, .08), "back": (0, 1, .08), "above": (0, -.2, 1), "three": (-.8, -1, .35), "other": (.8, -1, .35), "behind": (.7, 1, .2), "under": (-.5, -1, -.6), "eye": (0, -1, .45)}
stage = kit.Stage()
with bpy.data.libraries.load(str(P / "work" / (name + ".blend"))) as (src, dst):
    dst.objects = [o for o in src.objects if not o.startswith(("GUIDE", "REF_"))]
model = [o for o in dst.objects if o is not None and o.type in ("MESH", "ARMATURE")]
for o in model:
    stage.scene.collection.objects.link(o)
rig = next(o for o in model if o.type == "ARMATURE"); body = next(o for o in model if o.type == "MESH" and o.parent == rig)
t0 = time.time(); maker = importlib.import_module(name); m = maker.clips(rig, (clip,)); print("clips %.1f s" % (time.time() - t0))
act = bpy.data.actions[clip]; rig.animation_data.action = act
if act.slots: rig.animation_data.action_slot = act.slots[0]
about = kit.spec(name)["animations"].get(clip, {}); boxes = about.get("with", []); last = round(about.get("seconds", 1) * kit.FPS)
if "line" in opt: stage.scene.collection.objects.link(kit._box("with", (-.012, .478, -2.6), (.012, .502, 1.0)))
for b in boxes: stage.scene.collection.objects.link(kit._box("with", *b))
frames = [int(f) for f in opt["frames"].split(",")] if "frames" in opt else [int(round(f)) for f in np.linspace(0, last, int(opt.get("count", 8)))]
groups = {g.index: g.name for g in body.vertex_groups}
own = np.array([max(((g.weight, g.group) for g in v.groups), default=(0, 0))[1] for v in body.data.vertices])
def points(f):
    stage.scene.frame_set(f); e = body.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    c = np.empty(len(e.vertices) * 3); e.vertices.foreach_get("co", c); c = c.reshape(-1, 3)
    w = np.array(body.matrix_world); return c @ w[:3, :3].T + w[:3, 3]
through, before, jumps = {}, None, []
lows, highs = np.full(3, 9.), np.full(3, -9.)
for f in range(last + 1):
    c = points(f); lows, highs = np.minimum(lows, c.min(0)), np.maximum(highs, c.max(0))
    for k, (lo, hi) in enumerate(boxes):
        deep = np.minimum(c - np.array(lo), np.array(hi) - c).min(1)
        bad = deep > .02
        if bad.any():
            names, many = np.unique(own[bad], return_counts=True)
            through.setdefault(k, []).append((f, float(deep.max()), {groups[n]: int(q) for n, q in zip(names, many)}))
    if before is not None:
        d = np.linalg.norm(c - before, axis=1); jumps.append(float(d.max())); quick = groups[own[int(d.argmax())]]
        if d.max() * kit.FPS > float(opt.get("fast", 6)): print("  frame %d: %s moves at %.1f m/s" % (f, quick, d.max() * kit.FPS))
    before = c
print("size", lows.round(2), highs.round(2), "fastest point %.1f m/s at frame %d" % (max(jumps) * kit.FPS, int(np.argmax(jumps)) + 1))
for k, rows in through.items():
    whole = {}
    for _f, _d, parts in rows:
        for n, q in parts.items(): whole[n] = max(whole.get(n, 0), q)
    print("through box %d: frames %d to %d (%d of them), deepest %.3f m; %s" % (k, rows[0][0], rows[-1][0], len(rows), max(r[1] for r in rows), dict(sorted(whole.items(), key=lambda x: -x[1])[:7])))
ways = opt.get("ways", "left,three").split(","); size = int(opt.get("size", 260))
mid = np.array([float(x) for x in opt["at"].split(",")]) if "at" in opt else (lows + highs) / 2
tall = float(opt.get("tall", max(highs - lows) * 1.05)); rows = []; per = int(opt.get("row", 8))
for w in ways:
    d = np.array(WAY[w], float); d /= np.linalg.norm(d); row = []
    for f in frames:
        stage.scene.frame_set(f); stage.look(tuple(mid + d * 9), tuple(mid), flat_height=tall)
        b = stage.buffers(size, size, kinds=("colour", "normal", "place")); im = kit._clay(b, stage.eye, b["colour"] * 2.4 + .02)
        for x in boxes:
            inside = ((b["place"] > np.array(x[0]) - 2e-3) & (b["place"] < np.array(x[1]) + 2e-3)).all(-1) & b["hit"]
            im = np.where(inside[..., None], kit._clay(b, stage.eye) * np.array([.35, .55, 1.0]), im)
        row.append(kit._smaller(im, 2))
    while len(row) % per: row.append(np.zeros_like(row[0]))
    rows += [np.concatenate(row[i:i + per], axis=1) for i in range(0, len(row), per)]
kit._save(np.concatenate(rows), pathlib.Path(out)); print("frames", frames)
