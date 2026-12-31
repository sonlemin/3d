"""dressed.py: a living person on a real human body, in clothes that hang as cloth hangs. What the ideas for the ally have in common (make/ally_a.py ...).

    man = Person({"caucasian-male-old": 1.0, "universal-male-old-maxmuscle-averageweight": 0.4}, tall=1.76)
    boots = man.wear("toigo_ankle_boots_male")                  # clothes of MakeHuman's packs, laid on this body

The body is MakeHuman's base mesh with its shapes for age, sex and build, and its own skin weights; the clothes it wears come from the packs of
its community or are cut from the body itself. All of that is CC0 1.0:
    https://github.com/makehumancommunity/mpfb2 (LICENSE.md, section C)          https://static.makehumancommunity.org/assets/assetpacks.html
What is missing is fetched on the first run into work/bases/.
"""
import gzip
import io
import json
import math
import pathlib
import sys
import urllib.request
import zipfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
import clay
import figure
import numpy as np
from clay import Piece, smooth
from mathutils import Vector

DATA = "https://raw.githubusercontent.com/makehumancommunity/mpfb2/master/src/mpfb/data/"
PACK = "https://files.makehumancommunity.org/asset_packs/{0}/{0}_cc0.zip"
PACKS = {"shoes01": ("toigo_ankle_boots_male", "culturalibre_male_boots"), "pants01": ("toigo_wool_pants",), "shirts01": ("toigo_fisherman_sweater",), "hats01": ("aethelraed_unraed_cloche_hat",),
         "suits01": ("toigo_male_double-breasted_suit", "toigo_male_suit_tie_and_jacket"), "skirts01": ("toigo_long_full_skirt",),
         "makehuman_system_assets": ("male_worksuit01", "male_casualsuit01", "male_casualsuit03", "male_casualsuit06", "male_elegantsuit01", "fedora01", "fedora_cocked", "shoes01", "shoes03", "shoes05")}
HUMAN, CLOTHES = clay.BASES / "human", clay.BASES / "clothes"
OWNER = {  # our bones, and what of the base's own skin weights belongs to them
    "hips": ("pelvis",), "spine": ("spine_01", "spine_02"), "chest": ("spine_03", "clavicle_l", "clavicle_r"), "head": ("neck_01", "head"),
    **{b + s: tuple(n + e for n in names) for s, e in ((".L", "_l"), (".R", "_r")) for b, names in (
        ("arm", ("upperarm",)), ("forearm", ("lowerarm",)), ("hand", ("hand", "thumb_01", "thumb_02", "thumb_03")),
        ("fingers", tuple("%s_0%d" % (f, k) for f in ("index", "middle", "ring", "pinky") for k in (1, 2, 3))), ("thigh", ("thigh",)), ("shin", ("calf",)), ("foot", ("foot", "ball")))}}


def fetch(url, file):
    if not file.exists():
        file.parent.mkdir(parents=True, exist_ok=True)
        print("dressed: fetching", url)
        file.write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "model-reference-fetcher/1.0"}), timeout=600).read())
    return file


def garment(name):
    """(corners, faces, how each corner hangs on the base, the three scales) of one piece of clothing."""
    folder = CLOTHES / name
    if not list(folder.glob("*.mhclo")):
        pack = next(p for p, names in PACKS.items() if name in names)
        whole = zipfile.ZipFile(fetch(PACK.format(pack), CLOTHES / (pack + ".zip")))
        folder.mkdir(parents=True, exist_ok=True)
        for item in whole.infolist():
            parts = item.filename.split("/")
            if len(parts) == 3 and parts[:2] == ["clothes", name] and parts[2].endswith((".obj", ".mhclo")):
                (folder / pathlib.PurePosixPath(parts[2]).name).write_bytes(whole.read(item))
    rows, scales, reading = [], [], False
    for line in next(folder.glob("*.mhclo")).read_text(errors="replace").splitlines():
        words = line.split()
        if not words or words[0].startswith("#"):
            continue
        if words[0] in ("x_scale", "y_scale", "z_scale"):
            scales.append((words[0][0], int(words[1]), int(words[2]), float(words[3])))
        elif words[0] == "verts":
            reading = True
        elif reading and words[0].lstrip("-").isdigit():
            rows.append([float(w) for w in words[:9]] if len(words) >= 9 else [float(words[0]), 0, 0, 1, 0, 0, 0, 0, 0])
        elif reading:
            reading = False
    corners, faces = [], []
    for line in next(folder.glob("*.obj")).read_text(errors="replace").splitlines():
        if line.startswith("v "):
            corners.append([float(x) for x in line.split()[1:4]])
        elif line.startswith("f "):
            faces.append([int(x.split("/")[0]) - 1 for x in line.split()[1:]])
    return np.array(corners), faces, np.array(rows)[:len(corners)], scales


def triangles(faces):
    return np.array([(f[0], f[k], f[k + 1]) for f in faces for k in range(1, len(f) - 1)], dtype=np.int32)


class Person:
    def __init__(self, shapes, tall):
        file = fetch(DATA + "3dobjs/base.obj", HUMAN / "base.obj")
        corners, groups, group = [], {}, ""
        for line in file.read_text().splitlines():
            word, _space, rest = line.partition(" ")
            if word == "v":
                corners.append([float(x) for x in rest.split()[:3]])
            elif word in ("g", "o"):
                group = rest.strip()
            elif word == "f":
                groups.setdefault(group, []).append([int(x.split("/")[0]) - 1 for x in rest.split()])
        v = np.array(corners)
        for name, much in shapes.items():
            where = "height/" if name.endswith("height") else "proportions/" if name.endswith("proportions") else ""
            for line in gzip.decompress(fetch(DATA + "targets/macrodetails/%s%s.target.gz" % (where, name), HUMAN / "targets" / (name + ".target.gz")).read_bytes()).decode().splitlines():
                words = line.split()
                if len(words) == 4 and not words[0].startswith("#"):
                    v[int(words[0])] += much * np.array([float(x) for x in words[1:]])
        self.raw, self.groups = v, groups
        used = np.unique([i for f in groups["body"] for i in f])
        self.size = tall / (v[used, 1].max() - v[used, 1].min())
        self.low = v[used, 1].min()
        self.v = self.ours(v)
        self.joint = {n[6:]: self.v[np.unique([i for f in rows for i in f])].mean(0) for n, rows in groups.items() if n.startswith("joint-")}
        self.given = given = json.loads(fetch(DATA + "rigs/standard/weights.game_engine.json", HUMAN / "weights.game_engine.json").read_text())["weights"]
        self.names = list(OWNER)
        self.w = np.zeros((len(v), len(self.names)))
        for k, name in enumerate(self.names):
            for own in OWNER[name]:
                for i, much in given[own]:
                    self.w[int(i), k] += much
        self.w /= np.maximum(self.w.sum(1, keepdims=True), 1e-9)
        body = np.zeros(len(v), dtype=bool)
        body[used] = True
        self.is_body = body

    def ours(self, v):
        """From the base's axes (dm, y up, it looks along +z) to ours: metres, z up, facing -y."""
        return np.stack([v[..., 0], -v[..., 2], v[..., 1] - self.low], -1) * self.size

    def bind(self, low, high, times=40):
        """The front of the trunk as a stiff bodice holds it: even, and straight across the middle. Before clothes are laid on it."""
        v = self.v.copy()
        a = np.array([(f[k], f[(k + 1) % len(f)]) for f in self.groups["body"] for k in range(len(f))])
        a = np.concatenate([a, a[:, ::-1]])
        count = np.maximum(np.bincount(a[:, 0], minlength=len(v)), 1)[:, None]
        arms = self.w[:, [list(OWNER).index(b) for s in (".L", ".R") for b in ARMS[s]]].sum(1)
        much = smooth(low - 0.03, low + 0.02, v[:, 2]) * smooth(high + 0.03, high - 0.02, v[:, 2]) * smooth(0.0, -0.045, v[:, 1]) * smooth(0.30, 0.08, arms) * self.is_body

        def evened(v, times):
            for _k in range(times):
                mean = np.stack([np.bincount(a[:, 0], weights=v[a[:, 1], i], minlength=len(v)) for i in range(3)], 1) / count
                v = v + (mean - v) * (much * 0.6)[:, None]
            return v
        v = evened(v, times)
        trunk, new, middle = self.is_body & (arms < 0.3), v.copy(), np.array([0.0, -0.03])
        for i in np.flatnonzero(much > 0.01):
            near = v[trunk & (np.abs(v[:, 2] - v[i, 2]) < 0.012)][:, :2]
            way = v[i, :2] - middle
            far = np.linalg.norm(way)
            new[i, :2] = v[i, :2] + way / far * max(0.0, _to_hull(_hull(near) - middle, way / far) - far) * much[i]
        off = (evened(new, 6) - self.v) / self.size
        self.v = self.v + off * self.size
        self.raw = self.raw + np.stack([off[:, 0], off[:, 2], -off[:, 1]], 1)
        return self

    def piece(self, *groups, kind="dead_skin"):
        """Parts of the base as triangles, with their weights: "body", "helper-l-eye" ..."""
        f = triangles([q for g in groups for q in self.groups[g]])
        used = np.unique(f)
        new = np.full(len(self.v), -1)
        new[used] = np.arange(len(used))
        made = Piece(self.v[used], new[f], kind)
        made.w, made.q = self.w[used], [[int(new[i]) for i in q] for g in groups for q in self.groups[g]]
        return made

    def palm(self, side=".L"):
        """The hand as it is in the base: (wrist, the way to its knuckles, the way its palm looks, the way from the little finger to the index)."""
        s = "l" if side == ".L" else "r"
        wrist, row = self.joint[s + "-hand"], [self.joint["%s-finger-%d-1" % (s, k)] for k in (2, 3, 4, 5)]
        ahead = np.mean(row, 0) - wrist
        ahead /= np.linalg.norm(ahead)
        across = row[0] - row[3]
        across -= ahead * (across @ ahead)
        across /= np.linalg.norm(across)
        return wrist, ahead, np.cross(ahead, across) * (1.0 if s == "l" else -1.0), across

    def fingers(self, side, curl, thumb=(0, 0, 0), over=0.0, spread=0.0):
        """Bends the fingers of one hand by its real skin weights. `curl`: the three joints of the four fingers in degrees (or a row of three for each, from the
        index on); `thumb`: its three joints; `over`: how far the whole thumb swings across the palm."""
        s, flip = ("l", 1.0) if side == ".L" else ("r", -1.0)
        _wrist, ahead, palm, across = self.palm(side)
        v = self.v.copy()

        def turned(points, about, axis, degrees):
            a = math.radians(degrees)
            p = points - about
            return about + p * math.cos(a) + np.cross(axis, p) * math.sin(a) + axis * (p @ axis)[:, None] * (1 - math.cos(a))
        rows = [curl] * 4 if np.isscalar(curl[0]) else curl
        for k, name in enumerate(("thumb", "index", "middle", "ring", "pinky")):
            joint = [self.joint["%s-finger-%d-%d" % (s, k + 1, i)].copy() for i in (1, 2, 3, 4)]
            share = []
            for i in (1, 2, 3):                                  # how much of a corner goes with this joint and all beyond it
                own = np.zeros(len(v))
                for i2 in range(i, 4):
                    for c, much in self.given["%s_0%d_%s" % (name, i2, s)]:
                        own[int(c)] += much
                share.append(np.clip(own, 0.0, 1.0))
            for i in range(3):
                if k == 0:                                       # the thumb: first across the palm, then it closes
                    way = joint[i + 1] - joint[i]
                    way /= np.linalg.norm(way)
                    shut = np.cross(way, -across if i == 0 else ahead)
                    turns = ([(ahead * flip, over)] if i == 0 else []) + [(shut / np.linalg.norm(shut), thumb[i])]
                else:
                    turns = [(np.cross(ahead, palm), rows[k - 1][i])]
                    if i == 0 and spread:
                        turns.insert(0, (palm * flip, spread * (2.5 - k)))
                for axis, much in turns:
                    moved = turned(v, joint[i], axis, much)
                    v = v + (moved - v) * share[i][:, None]
                    for i2 in range(i + 1, 4):
                        joint[i2] = turned(joint[i2][None], joint[i], axis, much)[0]
        self.v = v
        return self

    def grip(self, side=".L", ahead=0.012, deep=0.030):
        """Where the middle of a stick lies in the closed hand, in the base's own pose."""
        s = "l" if side == ".L" else "r"
        _wrist, way, palm, _across = self.palm(side)
        return np.mean([self.joint["%s-finger-%d-1" % (s, k)] for k in (2, 3, 4, 5)], 0) + way * ahead + palm * deep

    def wear(self, name, kind="dead_cloth"):
        """A piece of clothing on this body, as it was made for it: with quads in .q, and the weights of the skin under it in .w."""
        _own, faces, rows, scales = garment(name)
        at = rows[:, :3].astype(int)
        size = {axis: abs(self.raw[a, "xyz".index(axis)] - self.raw[b, "xyz".index(axis)]) / s for axis, a, b, s in scales}
        off = rows[:, 6:9] * [size.get(k, 1.0) for k in "xyz"]
        v = sum(self.raw[at[:, k]] * rows[:, 3 + k:4 + k] for k in range(3)) + off
        made = Piece(self.ours(v), triangles(faces), kind)
        made.q = faces
        w = sum(self.w[at[:, k]] * np.maximum(rows[:, 3 + k:4 + k], 0.0) for k in range(3))
        made.w = w / np.maximum(w.sum(1, keepdims=True), 1e-9)
        return made

    def joints(self):
        """The places of tools/figure.py's joints in this body as it stands in the base: arms half out."""
        j = self.joint
        top = self.v[self.is_body][:, 2].max()
        g = {"hips": j["pelvis"], "waist": j["spine-3"], "chest": j["spine-2"], "neck": j["neck"], "crown": np.array([0.0, j["head"][1], top]) if "head" in j else np.array([0.0, j["neck"][1], top]),
             "shoulder": j["l-shoulder"], "elbow": j["l-elbow"], "wrist": j["l-hand"], "knuckles": j["l-finger-3-1"], "fingers": j["l-finger-3-4"],
             "hip": j["l-upper-leg"], "knee": j["l-knee"], "ankle": j["l-ankle"], "toes": j["l-foot-2"]}
        return {k: tuple(float(x) for x in p) for k, p in g.items()}


# ------------------------------------------------------------------------------------------------ patterns: pieces of cloth with quads, before they hang
def island(piece, number=0):
    """One of the loose parts of a garment, the biggest first, with its quads and weights."""
    root = np.arange(len(piece.v))
    e = np.concatenate([piece.f[:, [0, 1]], piece.f[:, [1, 2]]])
    while True:
        low, new = np.minimum(root[e[:, 0]], root[e[:, 1]]), root.copy()
        np.minimum.at(new, e[:, 0], low)
        np.minimum.at(new, e[:, 1], low)
        new = new[new]
        if (new == root).all():
            break
        root = new
    names, count = np.unique(root, return_counts=True)
    return keep(piece, root == names[np.argsort(-count, kind="stable")[number]])


def keep(piece, corners):
    """Only the faces all of whose corners are marked."""
    q = [f for f in piece.q if all(corners[i] for i in f)]
    used = np.unique([i for f in q for i in f])
    new = np.full(len(piece.v), -1)
    new[used] = np.arange(len(used))
    q = [[int(new[i]) for i in f] for f in q]
    made = Piece(piece.v[used], triangles(q), int(piece.k[0]))
    made.q, made.w = q, piece.w[used]
    return made


def sheet(v, q, w, kind="dead_cloth"):
    made = Piece(v, triangles(q), kind)
    made.q, made.w = q, np.asarray(w)
    return made


def rims(piece):
    """The open edges of a piece of cloth, each as a row of corners in the faces' own direction, the longest first."""
    seen = {}
    for f in piece.q:
        for k in range(len(f)):
            seen[(f[k], f[(k + 1) % len(f)])] = True
    after = {a: b for a, b in seen if (b, a) not in seen}
    rows = []
    while after:
        start = next(iter(after))
        row = [start]
        while row[-1] in after:
            row.append(after.pop(row[-1]))
            if row[-1] == start:
                break
        rows.append(row)
    return sorted(rows, key=len, reverse=True)


def finer(piece, times=1):
    """Each quad becomes four."""
    for _k in range(times):
        v, w, q, middle = [piece.v], [piece.w], [], {}
        count = len(piece.v)

        def between(a, b):
            nonlocal count
            key = (min(a, b), max(a, b))
            if key not in middle:
                middle[key] = count
                v.append((piece.v[a] + piece.v[b])[None] / 2)
                w.append((piece.w[a] + piece.w[b])[None] / 2)
                count += 1
            return middle[key]
        for f in piece.q:
            v.append(piece.v[f].mean(0)[None])
            w.append(piece.w[f].mean(0)[None])
            centre = count
            count += 1
            n = len(f)
            for k in range(n):
                q.append([f[k], between(f[k], f[(k + 1) % n]), centre, between(f[k - 1], f[k])])
        piece = sheet(np.concatenate(v), q, np.concatenate(w), int(piece.k[0]))
    return piece


def rounder(piece, levels=2):
    """The surface of Catmull and Clark: each face becomes four, and the whole goes round as the makers of these meshes meant it. The weights with it."""
    x, w = np.concatenate([piece.v, piece.w], 1), piece.v.shape[1]
    size = np.array([len(f) for f in piece.q])
    corner = np.concatenate([np.asarray(f, dtype=np.int64) for f in piece.q])
    for _k in range(levels):
        first = np.concatenate([[0], np.cumsum(size)[:-1]])
        face = np.repeat(np.arange(len(size)), size)
        place = np.arange(len(corner)) - first[face]
        ahead = corner[first[face] + (place + 1) % size[face]]
        n, m = len(x), len(size)
        middle = np.zeros((m, x.shape[1]))
        np.add.at(middle, face, x[corner])
        middle /= size[:, None]
        keys, edge = np.unique(np.minimum(corner, ahead) * n + np.maximum(corner, ahead), return_inverse=True)
        a, b = keys // n, keys % n
        half = (x[a] + x[b]) / 2
        near, count = np.zeros_like(half), np.bincount(edge, minlength=len(keys))
        np.add.at(near, edge, middle[face])
        inner = count == 2
        spot = np.where(inner[:, None], half / 2 + near / 4, half)
        many = np.maximum(np.bincount(corner, minlength=n), 1)[:, None]
        round_, side, beside = np.zeros_like(x), np.zeros_like(x), np.zeros_like(x)
        np.add.at(round_, corner, middle[face])
        ends = np.zeros(n)
        for u, v in ((a, b), (b, a)):
            np.add.at(side, u, half)
            np.add.at(beside, u[~inner], x[v[~inner]])
            np.add.at(ends, u[~inner], 1)
        lines = np.maximum(np.bincount(np.concatenate([a, b]), minlength=n), 1)[:, None]
        new = (round_ / many + 2 * side / lines + (many - 3) * x) / many
        rim = ends == 2
        new[rim] = 0.75 * x[rim] + 0.125 * beside[rim]
        new[ends > 2] = x[ends > 2]
        back = edge[first[face] + (place - 1) % size[face]]
        x = np.concatenate([new, spot, middle])
        corner = np.column_stack([corner, n + edge, n + len(keys) + face, n + back]).ravel()
        size = np.full(len(corner) // 4, 4)
    q = corner.reshape(-1, 4)
    made = Piece(x[:, :w], np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]).astype(np.int32), int(piece.k[0]))
    made.q, made.w = q.tolist(), x[:, w:]
    return made


def lengthen(piece, rim, low, step=0.02, flare=0.12, level=0.7, bone="hips"):
    """Goes on with the cloth below one of its rims down to the height `low`: `flare` metres wider there, `level`: how even the new hem is, 0 to 1."""
    row = np.array(rim[:-1] if rim[0] == rim[-1] else rim)
    ring, closed = piece.v[row], rim[0] == rim[-1]
    middle = np.array([(ring[:, k].min() + ring[:, k].max()) / 2 for k in (0, 1)])
    many = max(2, int(round((ring[:, 2].mean() - low) / step)))
    v, w, q, last, at = [piece.v], [piece.w], [list(f) for f in piece.q], row, len(piece.v)
    own = np.zeros(piece.w.shape[1])
    own[list(OWNER).index(bone)] = 1.0
    goal = low + (1.0 - level) * (ring[:, 2] - ring[:, 2].mean())
    for k in range(1, many + 1):
        t = k / many
        out = ring[:, :2] - middle
        new = np.column_stack([middle + out * (1.0 + flare * t / np.linalg.norm(out, axis=1).mean()), ring[:, 2] * (1 - t) + goal * t])
        v.append(new)
        w.append(piece.w[row] * (1 - min(1.0, 2 * t)) + own * min(1.0, 2 * t))
        now = at + np.arange(len(row))
        for i in range(len(row) - (0 if closed else 1)):
            j = (i + 1) % len(row)
            q.append([int(last[j]), int(last[i]), int(now[i]), int(now[j])])
        last, at = now, at + len(row)
    return sheet(np.concatenate(v), q, np.concatenate(w), int(piece.k[0]))


def longer(piece, rim, way, far, rows=3, flare=0.0):
    """Goes on with a sleeve beyond its open edge: `far` metres along `way`, there cut square and `flare` metres wider."""
    row, way = np.array(rim[:-1] if rim[0] == rim[-1] else rim), np.asarray(way, dtype=float) / np.linalg.norm(way)
    ring = piece.v[row]
    middle = ring.mean(0)
    lying = (ring - middle) @ way
    out = ring - middle - np.outer(lying, way)
    out /= np.linalg.norm(out, axis=1, keepdims=True)
    v, w, q, last, at, n = [piece.v], [piece.w], [list(f) for f in piece.q], row, len(piece.v), len(row)
    for k in range(1, rows + 1):
        t = k / rows
        v.append(ring - np.outer(lying * t, way) + way * far * t + out * flare * t)
        w.append(piece.w[row])
        now = at + np.arange(n)
        q += [[int(last[(i + 1) % n]), int(last[i]), int(now[i]), int(now[(i + 1) % n])] for i in range(n)]
        last, at = now, at + n
    return sheet(np.concatenate(v), q, np.concatenate(w), int(piece.k[0]))


def ways(piece):
    return clay.normals(piece)


def even(piece, much, times=20, hems=0):
    """Smooths a cloth where `much` (0 to 1 for each corner) says so, only in and out, not along itself: pocket flaps, the step of an old hem.
    `hems`: its open edges are evened too, each along itself, so many times."""
    a = np.array([(f[k], f[(k + 1) % len(f)]) for f in piece.q for k in range(len(f))])
    a = np.concatenate([a, a[:, ::-1]])
    count = np.maximum(np.bincount(a[:, 0], minlength=len(piece.v)), 1)[:, None]
    much, v, edges = np.asarray(much, dtype=float).copy(), piece.v.copy(), rims(piece)
    for r in edges:
        much[r] = 0.0
    for k in range(times):
        n = clay.normals(sheet(v, piece.q, piece.w)) if k % 4 == 0 else n
        mean = np.stack([np.bincount(a[:, 0], weights=v[a[:, 1], i], minlength=len(v)) for i in range(3)], 1) / count
        v = v + n * (((mean - v) * n).sum(1) * much * 0.6)[:, None]
    for r in edges if hems else ():
        ring = np.array(r[:-1] if r[0] == r[-1] else r)
        for _k in range(hems):
            v[ring] = 0.25 * np.roll(v[ring], 1, 0) + 0.5 * v[ring] + 0.25 * np.roll(v[ring], -1, 0)
    return sheet(v, piece.q, piece.w, int(piece.k[0]))


def calm(piece, times=3, strength=0.5):
    """After the fall: takes the points out of a cloth, its hems with it, and leaves the folds."""
    a = np.array([(f[k], f[(k + 1) % len(f)]) for f in piece.q for k in range(len(f))])
    rim = np.zeros(len(piece.v), dtype=bool)
    for r in rims(piece):
        rim[r] = True
    a = np.concatenate([a, a[:, ::-1]])
    a = a[~(rim[a[:, 0]] & ~rim[a[:, 1]])]                       # a hem is evened along itself only
    count = np.maximum(np.bincount(a[:, 0], minlength=len(piece.v)), 1)[:, None]
    v = piece.v.copy()
    for k in range(times * 2):                                   # in and out again, so that nothing shrinks
        mean = np.stack([np.bincount(a[:, 0], weights=v[a[:, 1], i], minlength=len(v)) for i in range(3)], 1) / count
        v = v + (mean - v) * (strength if k % 2 == 0 else -strength * 1.04)
    return sheet(v, piece.q, piece.w, int(piece.k[0]))


def thick(piece, deep):
    """A cloth as a closed skin `deep` metres thick."""
    n, m = clay.normals(piece), len(piece.v)
    q = [list(f) for f in piece.q] + [[i + m for i in reversed(f)] for f in piece.q]
    for r in rims(piece):
        q += [[r[k + 1], r[k], r[k] + m, r[k + 1] + m] for k in range(len(r) - 1)]
    return sheet(np.concatenate([piece.v + n * deep / 2, piece.v - n * deep / 2]), q, np.concatenate([piece.w, piece.w]), int(piece.k[0]))


def skirt(profile, columns, rows, pleats, deep, seed=1, drop=None, bone="hips"):
    """Gathered cloth round the body, before it falls. `profile`: from the top on, (its share of the way 0 to 1, height, middle (x, y), half sizes (x, y));
    `pleats`: how many folds, `deep(u)`: how deep they are; `drop(u, angle)`: so much lower, metres."""
    rng = np.random.default_rng(seed)
    a = 2 * np.pi * np.arange(columns) / columns
    u = np.linspace(0, 1, rows)
    at = [p[0] for p in profile]
    line = lambda k, i=None: _calm(at, [p[k] if i is None else p[k][i] for p in profile], u)
    z, mx, my, hx, hy = line(1), line(2, 0), line(2, 1), line(3, 0), line(3, 1)
    phase = pleats * a + sum(rng.uniform(0.25, 0.7) * np.sin(j * a + rng.uniform(0, 6.3)) for j in (2, 3, 5))
    high = 1.0 + sum(rng.uniform(0.1, 0.22) * np.sin(j * a + rng.uniform(0, 6.3)) for j in (3, 4, 7))
    v = []
    for k in range(rows):
        wave = np.sin(phase + 0.5 * np.sin(3 * a + 5 * u[k])) * high * deep(u[k])
        down = drop(u[k], a) if drop else np.zeros(columns)
        v.append(np.column_stack([mx[k] + (hx[k] + wave) * np.cos(a), my[k] + (hy[k] + wave) * np.sin(a), z[k] - down * np.ones(columns)]))
    q = [[j * columns + k, (j + 1) * columns + k, (j + 1) * columns + (k + 1) % columns, j * columns + (k + 1) % columns] for j in range(rows - 1) for k in range(columns)]
    v = np.concatenate(v)
    made = on(sheet(v, q, np.zeros((len(v), len(OWNER)))), bone)
    made.row = np.repeat(np.arange(rows), columns)
    if _volume(made) < 0:
        made.q = [f[::-1] for f in made.q]
        made.f = triangles(made.q)
    return made


def _calm(x, y, at):
    """A soft line past a few places."""
    fine = np.linspace(x[0], x[-1], 201)
    line = np.interp(fine, x, y)
    for _k in range(60):
        line[1:-1] = 0.25 * line[:-2] + 0.5 * line[1:-1] + 0.25 * line[2:]
    return np.interp(at, fine, line)


def roll(piece, rim, tall=0.040, thick=0.012, waves=0.0, seed=0.0):
    """The rolled-up end of a sleeve: a soft ring along one open edge, closed."""
    row = np.array(rim[:-1] if rim[0] == rim[-1] else rim)
    ring = piece.v[row]
    for _k in range(3):
        ring = 0.25 * np.roll(ring, 1, 0) + 0.5 * ring + 0.25 * np.roll(ring, -1, 0)
    middle = ring.mean(0)
    axis = np.linalg.svd(ring - middle)[2][2]
    inner = np.delete(piece.v, row, 0)
    axis *= np.sign((inner[np.argsort(np.linalg.norm(inner - middle, axis=1))[:60]].mean(0) - middle) @ axis)      # back up the sleeve
    out = ring - middle
    out -= np.outer(out @ axis, axis)
    out /= np.linalg.norm(out, axis=1, keepdims=True)
    t = 2 * np.pi * np.arange(12) / 12
    n, a = len(ring), 2 * np.pi * np.arange(len(ring)) / len(ring)
    fold = 1 + waves * (np.sin(3 * a + seed) + 0.6 * np.sin(7 * a + 2 * seed))
    v = np.stack([ring + out * ((thick * (0.35 + 0.75 * np.cos(w))) * fold)[:, None] + np.outer(tall * (0.35 + 0.5 * np.sin(w) + 0.05 * np.sin(2 * a + seed)), axis) for w in t], 1).reshape(-1, 3)
    q = [[i * 12 + j, i * 12 + (j + 1) % 12, (i + 1) % n * 12 + (j + 1) % 12, (i + 1) % n * 12 + j] for i in range(n) for j in range(12)]
    made = sheet(v, q, np.repeat(piece.w[row], 12, 0))
    if _volume(made) < 0:
        made.q = [f[::-1] for f in made.q]
        made.f = triangles(made.q)
    return made


def kerchief(head, stand, person, tail=0.24, wide=0.115, loose=0.016):
    """A headcloth before it falls: over the hair from the brow to the nape, knotted there; its point hangs down behind. `head`: what it lies on, in the pose.
    Returns (the cloth, its pins)."""
    from mathutils.bvhtree import BVHTree
    turn, place, rest = np.array(stand.turn["head"]), np.array(stand.place["head"]), stand.head["head"]
    base = lambda v: (np.asarray(v) - place) @ turn + rest
    pose_ = lambda v: (np.asarray(v) - rest) @ turn.T + place
    v = base(head.v)
    tree = BVHTree.FromPolygons(v.tolist(), head.f.tolist())
    eye = person.joint["l-eye"]
    middle = np.array([0.0, eye[1] + 0.090, eye[2] + 0.030])
    top = np.array([0.0, 0.35, 0.94])
    n, rows = 72, 15
    a = 2 * np.pi * np.arange(n) / n                              # 0: the brow, 90 degrees: over its left ear, 180: the nape
    z = np.interp(a, np.radians([0, 40, 75, 110, 150, 180, 210, 250, 285, 320, 360]), eye[2] + np.array([.050, .040, .012, -.022, -.050, -.058, -.050, -.022, .012, .040, .050]))
    edge = np.column_stack([np.sin(a), -np.cos(a), np.zeros(n)]) * 0.10
    edge[:, 2] = z - middle[2]
    edge /= np.linalg.norm(edge, axis=1, keepdims=True)
    top /= np.linalg.norm(top)
    spots = []
    for j in range(rows):
        u = j / (rows - 1) * 0.97
        way = edge * (1 - u) + top * u
        way /= np.linalg.norm(way, axis=1, keepdims=True)
        for w in way:
            hit = tree.ray_cast(tuple(middle + w * 0.4), tuple(-w), 0.4)
            far = 0.4 - hit[3] if hit[0] is not None else 0.10
            spots.append(middle + w * (far + 0.006 + (loose if j else 0.0) * np.sin(np.pi * min(1.0, u * 1.6 + 0.12))))
    q = [[j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k] for j in range(rows - 1) for k in range(n)]
    count = len(spots)
    spots.append(np.mean(spots[-n:], 0) + top * 0.002)
    q += [[(rows - 1) * n + k, (rows - 1) * n + (k + 1) % n, count] for k in range(n)]
    pins = np.zeros(count + 1)
    pins[:n] = 1.0
    pins[n:2 * n] = 0.4
    knot = spots[n // 2].copy()
    sheets = [(np.array(spots), q, pins)]
    if not tail:
        return on(sheet(pose_(np.array(spots)), q, np.zeros((len(spots), len(OWNER)))), "head"), pins, pose_(knot)
    cols, down = 17, 20                                          # the point of the cloth: from over the knot down between the shoulders
    flap, own = [], []
    for j in range(down):
        t = j / (down - 1)
        for k in range(cols):
            s = 2 * k / (cols - 1) - 1
            flap.append(knot + (s * wide * (0.55 + 0.45 * np.sin(np.pi * min(1, t * 1.6 + 0.2))) * (1 - 0.86 * t ** 1.5), 0.016 + 0.030 * t + 0.010 * np.cos(s * 7) * (0.3 + t) - 0.030 * s * s * (1 - t), 0.030 - tail * t))
            own.append(1.0 if j < 2 else 0.0)
    base_ = count + 1
    q2 = [[base_ + j * cols + k, base_ + (j + 1) * cols + k, base_ + (j + 1) * cols + k + 1, base_ + j * cols + k + 1] for j in range(down - 1) for k in range(cols - 1)]
    v = pose_(np.concatenate([sheets[0][0], flap]))
    made = on(sheet(v, q + q2, np.zeros((len(v), len(OWNER)))), "head")
    return made, np.concatenate([pins, own]), pose_(knot)


def lathe(profile, sides=48, wide=(1.0, 1.0)):
    """A sheet turned round z: `profile` runs from the middle outwards, (radius, height)."""
    t = 2 * np.pi * np.arange(sides) / sides
    v, q = [np.array([[0.0, 0.0, profile[0][1]]])], []
    for r, z in profile[1:]:
        v.append(np.column_stack([r * wide[0] * np.cos(t), r * wide[1] * np.sin(t), np.full(sides, z)]))
    q += [[0, 1 + k, 1 + (k + 1) % sides] for k in range(sides)]
    for j in range(len(profile) - 2):
        a, b = 1 + j * sides, 1 + (j + 1) * sides
        q += [[a + k, b + k, b + (k + 1) % sides, a + (k + 1) % sides] for k in range(sides)]
    v = np.concatenate(v)
    return sheet(v, q, np.zeros((len(v), len(OWNER))))


def curve(points, many):
    """A smooth line through a few points: (n, 2 or 3) -> (many, ...)."""
    p = np.asarray(points, dtype=float)
    p = np.concatenate([[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]])
    t = np.linspace(0, len(p) - 3, many)
    k = np.minimum(t.astype(int), len(p) - 4)
    u = (t - k)[:, None]
    a, b, c, d = p[k], p[k + 1], p[k + 2], p[k + 3]
    return 0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3)


def sling(under, high, low, radius, strands, many=72, seed=1, breadth=1.0, bow=0.085, loose=0.45):
    """The lines of turns of rope round a body, taut from the place `high` to the place `low`: each strand lies on the outermost points of the clothes in its own slanting
    plane, as rope does. `strands`: for each (its place beside the middle one, in rope widths; how far it hangs down beyond `low`, metres)."""
    rng = np.random.default_rng(seed)
    high, low = np.asarray(high, dtype=float), np.asarray(low, dtype=float)
    up = (high - low) / np.linalg.norm(high - low)
    out = np.array([0.0, -1.0, 0.0])
    out -= up * (out @ up)
    out /= np.linalg.norm(out)
    side, middle, made = np.cross(up, out), (high + low) / 2, []
    points = np.concatenate([p.v for p in under])
    for place, slack in strands:
        off = place * 2 * radius * breadth
        near = points[np.abs((points - middle) @ side - off) < 0.012] - middle
        flat = np.column_stack([near @ up, near @ out])
        a = np.linspace(0, 2 * np.pi, 24, endpoint=False)        # rope does not bend sharply: its low end goes round
        flat = np.concatenate([flat[flat[:, 0] > (low - middle) @ up - 0.02], np.column_stack([(low - middle) @ up + bow * np.cos(a), (low - middle) @ out + bow * np.sin(a)])])
        ring = _hull(flat)
        centre = ring.mean(0)
        t = np.linspace(0, 2 * np.pi, many, endpoint=False)
        rays = np.column_stack([np.cos(t), np.sin(t)])
        r = np.array([_to_hull(ring - centre, w) for w in rays])
        for _k in range(2):
            r = 0.25 * np.roll(r, 1) + 0.5 * r + 0.25 * np.roll(r, -1)
        r = r + radius * 1.05
        flat = centre + rays * r[:, None]
        flat[:, 0] -= slack * smooth(0.1, -1.0, np.cos(t)) ** 1.5
        wave = sum(rng.uniform(-1, 1) * np.cos(j * t + rng.uniform(0, 6.3)) / j for j in (2, 3, 5))
        row = middle + flat[:, :1] * up + flat[:, 1:] * out + side * (off + wave * radius * loose)[:, None]
        made.append(row)
    return made


def clear(row, pieces, radius, closed=True, times=5):
    """Moves the points of a rope that lie in the clothes out of them, and evens it again."""
    from mathutils.bvhtree import BVHTree
    trees = [BVHTree.FromPolygons(p.v.tolist(), p.f.tolist()) for p in pieces]
    row = np.array(row, dtype=float)
    for k in range(times):
        for i, p in enumerate(row):
            for tree in trees:
                spot, normal, _f, _d = tree.find_nearest(tuple(row[i]), 0.08)
                if spot is not None:
                    n = np.array(normal)
                    far = (row[i] - np.array(spot)) @ n
                    if far < radius:
                        row[i] = row[i] + n * (radius - far)
        if k < times - 1:
            for _k in range(2):
                new = 0.25 * np.roll(row, 1, 0) + 0.5 * row + 0.25 * np.roll(row, -1, 0)
                if not closed:
                    new[0], new[-1] = row[0], row[-1]
                row = new
    return row


def _hull(p):
    p = p[np.lexsort((p[:, 1], p[:, 0]))]

    def half(rows):
        out = []
        for q in rows:
            while len(out) > 1 and (out[-1][0] - out[-2][0]) * (q[1] - out[-2][1]) - (out[-1][1] - out[-2][1]) * (q[0] - out[-2][0]) <= 0:
                out.pop()
            out.append(q)
        return out
    return np.array(half(p)[:-1] + half(p[::-1])[:-1])


def _to_hull(ring, way):
    """How far it is from the middle of a hull to its edge."""
    a, b = ring, np.roll(ring, -1, 0)
    n = np.column_stack([b[:, 1] - a[:, 1], a[:, 0] - b[:, 0]])
    down = n @ way
    good = down > 1e-9
    return float(np.min((n[good] * a[good]).sum(1) / down[good]))


def slit(piece, top, wide=0.012, x=0.0, front=True):
    """Opens a skirt in front from the height `top` down: the faces of the middle column go."""
    middle = np.array([piece.v[f].mean(0) for f in piece.q])
    y0 = np.median(piece.v[:, 1])
    out = (np.abs(middle[:, 0] - x) < wide) & (middle[:, 2] < top) & ((middle[:, 1] < y0) if front else (middle[:, 1] > y0))
    q = [f for f, o in zip(piece.q, out) if not o]
    used = np.unique([i for f in q for i in f])
    new = np.full(len(piece.v), -1)
    new[used] = np.arange(len(used))
    return sheet(piece.v[used], [[int(new[i]) for i in f] for f in q], piece.w[used], int(piece.k[0]))


def share(piece, *bones):
    """How much of each corner hangs on these bones."""
    return piece.w[:, [list(OWNER).index(b) for b in bones]].sum(1)


def biggest(piece):
    return island(piece, 0)


def along(person, piece, first, second, side=".L"):
    """How far each corner of a garment lies along a limb of the base: 0 at its first joint, 1 at its second."""
    s = "l-" if side == ".L" else "r-"
    a, b = person.joint[s + first], person.joint[s + second]
    return (piece.v - a) @ (b - a) / ((b - a) @ (b - a))


ARMS = {s: ("arm" + s, "forearm" + s, "hand" + s, "fingers" + s) for s in (".L", ".R")}


def cuffs(person, piece, begin=0.80, end=0.93):
    """Pins for the ends of two sleeves: they go with the wrist, else a sleeve slides over a bent elbow."""
    out = np.zeros(len(piece.v))
    for s in (".L", ".R"):
        out = np.maximum(out, smooth(begin, end, along(person, piece, "elbow", "hand", s)) * (share(piece, *ARMS[s]) > 0.5))
    return out


# ------------------------------------------------------------------------------------------------ on the stand: into the pose, and the cloth falls
class Stand:
    """A person who goes from the base's pose into its own, and what it wears comes along: clothes that are stiff by their weights, cloth by
    Blender's own cloth simulation (Fitting.drape), so that its folds lie where elbows, belts and gravity put them."""

    def __init__(self, person, pose, more=()):
        import bpy
        self.person, self.pose = person, pose
        self.home = bpy.data.collections.new("stand")
        bpy.context.scene.collection.children.link(self.home)
        self.first = person.joints()
        self.rig = figure.skeleton(self.home, self.first, more)
        self.rig.name = "stand"
        self.poser = figure.Poser(self.rig)
        self.turn, self.place = self.poser.solve(pose)
        self.head = {n: np.array(self.poser.head[n]) for n in self.turn}

    def joints(self):
        """tools/figure.py's joints in the new pose, each side with its own."""
        out, p = {}, {k: tuple(np.round(np.array(v), 5)) for k, v in self.place.items()}
        out.update({"hips": p["hips"], "waist": p["spine"], "chest": p["chest"], "neck": p["head"]})
        out["crown"] = self.spot("head", self.first["crown"])
        for side in ("", ".R"):
            s = side or ".L"
            flip = np.array([1.0, 1.0, 1.0]) if s == ".L" else np.array([-1.0, 1.0, 1.0])
            for joint, bone in (("shoulder", "arm"), ("elbow", "forearm"), ("wrist", "hand"), ("knuckles", "fingers"), ("hip", "thigh"), ("knee", "shin"), ("ankle", "foot")):
                out[joint + side] = p[bone + s]
            out["fingers" + side] = self.spot("fingers" + s, np.array(self.first["fingers"]) * flip)
            out["toes" + side] = self.spot("foot" + s, np.array(self.first["toes"]) * flip)
        return out

    def spot(self, bone, place):
        """Where a place that belongs to a bone has gone."""
        return tuple(np.round(np.array(self.turn[bone]) @ (np.asarray(place, dtype=float) - self.head[bone]) + np.array(self.place[bone]), 5))

    def posed(self, piece, names=None):
        """A piece with weights in .w, moved into the pose."""
        names, v = names or self.person.names, np.zeros_like(piece.v)
        for k, name in enumerate(names):
            much = piece.w[:, k:k + 1]
            if much.any():
                v += much * ((piece.v - self.head[name]) @ np.array(self.turn[name]).T + np.array(self.place[name]))
        made = piece.copy()
        made.v, made.w = v, piece.w
        if hasattr(piece, "q"):
            made.q = piece.q
        return made

    def _object(self, piece, name, quads=True):
        import bpy
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(piece.v.tolist(), [], piece.q if quads and hasattr(piece, "q") else piece.f.tolist())
        mesh.update()
        thing = bpy.data.objects.new(name, mesh)
        self.home.objects.link(thing)
        for k, bone in enumerate(self.person.names):
            much = np.round(piece.w[:, k], 2)
            if much.any():
                group = thing.vertex_groups.new(name=bone)
                for share in np.unique(much[much > 0]):
                    group.add(np.flatnonzero(much == share).tolist(), float(share), "REPLACE")
        thing.modifiers.new("rig", "ARMATURE").object = self.rig
        return thing

    def drape(self, piece, pins, rest=None, over=(), hold=8, move=36, calm=30, thick=0.004, stiff=20.0, bend=1.0, heavy=0.35, quality=8, own=False, wind=None, name="cloth", body=True):
        """Lets a piece of cloth (with quads and weights) fall while the person moves into the pose. `pins`: for each corner 0 (free) to 1 (it goes with the
        bones); `rest`: its corners as it was cut, where that is wider than it lies now; `over`: what else it falls over (pieces with weights);
        `hold`, `move`, `calm`: frames before, in and after the movement; `own`: it also keeps off itself. Returns the cloth in the pose."""
        import time
        import bpy
        import hashlib
        told = repr((sorted(self.pose.items()), body, hold, move, calm, thick, stiff, bend, heavy, quality, own, wind)).encode()
        for a in (self.person.v, piece.v, np.concatenate([np.array(f) for f in piece.q]), pins, rest if rest is not None else np.zeros(1), *[o.v for o in over]):
            told += hashlib.md5(np.round(np.asarray(a, dtype=np.float64), 5).tobytes()).digest()
        kept = clay.BASES / "fallen" / ("%s_%s.npz" % (name, hashlib.md5(told).hexdigest()[:12]))
        if kept.exists():                                        # the same cloth on the same body has fallen before
            made = piece.copy()
            made.v, made.w, made.q = np.load(kept)["v"], piece.w, piece.q
            return made
        scene, began = bpy.context.scene, time.time()
        self.rig.animation_data_clear()
        last = hold + move + calm
        for frame in range(1, last + 1):
            t = float(smooth(hold, hold + move, frame)) if move else 0.0
            now = figure.between({0.0: {}, 1.0: self.pose}, t) if 0.0 < t < 1.0 else ({} if t <= 0.0 else self.pose)
            self.poser.key(self._pins(now, t), frame)
        solid = []
        for k, one in enumerate((*((self.person.piece("body"),) if body else ()), *over)):
            thing = self._object(one, "under%d" % k, quads=False)
            thing.modifiers.new("Collision", "COLLISION")
            thing.collision.thickness_outer, thing.collision.thickness_inner = thick, 0.02
            thing.collision.cloth_friction, thing.collision.damping = 12.0, 0.3
            solid.append(thing)
        cloth = self._object(piece, name)
        held = cloth.vertex_groups.new(name="held")
        pins = np.round(np.clip(pins, 0.0, 1.0), 2)
        for share in np.unique(pins[pins > 0]):
            held.add(np.flatnonzero(pins == share).tolist(), float(share), "REPLACE")
        if rest is not None:
            cloth.shape_key_add(name="Basis")
            cut = cloth.shape_key_add(name="cut")
            cut.data.foreach_set("co", np.asarray(rest, dtype=np.float32).ravel())
            cut.value = 0.0
        step = cloth.modifiers.new("cloth", "CLOTH")
        s, c = step.settings, step.collision_settings
        s.quality, s.mass, s.air_damping = quality, heavy, 2.0
        s.tension_stiffness = s.compression_stiffness = stiff
        s.shear_stiffness, s.bending_stiffness = stiff * 0.5, bend
        s.tension_damping = s.compression_damping = 10.0
        s.shear_damping, s.bending_damping = 8.0, 1.0
        s.vertex_group_mass, s.pin_stiffness = "held", 1.0
        if rest is not None:
            s.rest_shape_key = cloth.data.shape_keys.key_blocks["cut"]
        c.use_collision, c.distance_min, c.collision_quality, c.friction = True, thick, 4, 8.0
        c.use_self_collision, c.self_distance_min, c.self_friction = own, thick, 6.0
        step.point_cache.frame_start, step.point_cache.frame_end = 1, last
        scene.frame_start, scene.frame_end, scene.render.fps = 1, last, 30
        if wind:
            blow = bpy.data.objects.new("wind", None)
            self.home.objects.link(blow)
            blow.field.type, blow.field.strength = "WIND", wind[0]
            blow.rotation_euler = Vector(wind[1]).to_track_quat("Z", "Y").to_euler()
        for frame in range(1, last + 1):
            scene.frame_set(frame)
        seen = cloth.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        v = np.empty(len(seen.vertices) * 3, dtype=np.float32)
        seen.vertices.foreach_get("co", v)
        made = piece.copy()
        made.v, made.w, made.q = v.reshape(-1, 3).astype(float), piece.w, piece.q
        for thing in (*solid, cloth):
            bpy.data.objects.remove(thing)
        self.rig.animation_data_clear()
        kept.parent.mkdir(parents=True, exist_ok=True)
        np.savez(kept, v=made.v)
        print("dressed: %s: %d corners fell in %d frames, %.0f s" % (name, len(piece.v), last, time.time() - began), flush=True)
        return made

    def settle(self, piece, pins, over, rest=None, calm=60, **more):
        """The same, when the person stands in the pose already and `over` lies there as it is: a scarf on a coat."""
        kept = self.pose, self.first
        still = [self._still(o) for o in over]
        try:
            return self.drape(piece, pins, rest, still, hold=0, move=0, calm=calm, body=False, **more)
        finally:
            self.pose, self.first = kept

    def _still(self, piece):
        """A piece of the pose, for drape(): it does not move."""
        made = Piece(piece.v, piece.f, int(piece.k[0]))
        made.w, made.still = np.zeros((len(piece.v), len(OWNER))), True
        return made

    def _pins(self, pose, share):
        """Between two poses a pin counts by its share: figure.between() writes "hold ..."; the first pose has none."""
        out = dict(pose)
        if 0.0 < share < 1.0:
            for key in pose:
                if key.startswith("pin "):
                    out["hold " + key[4:]] = share
        return out


# ------------------------------------------------------------------------------------------------ from cloth to closed skins
def cap(piece, rim, deep=0.0, wall=0.0):
    """Closes one open edge. `deep`: the lid lies so far inside, `wall` metres in from the edge: a hem one sees is as thick as cloth, and dark within."""
    row = np.array(rim[:-1] if rim[0] == rim[-1] else rim)
    ring, own = piece.v[row], piece.w[row]
    middle = ring.mean(0)
    v, w, q, last, at = [piece.v], [piece.w], [list(f) for f in piece.q], row, len(piece.v)
    n = len(row)
    if deep:
        inner = _inward(piece, row)                              # back along the cloth
        aside = middle - ring
        aside /= np.maximum(np.linalg.norm(aside, axis=1, keepdims=True), 1e-9)
        for far, off in ((0.0, wall), (deep, wall)):
            v.append(ring + aside * off + inner * far)
            w.append(own)
            now = at + np.arange(n)
            q += [[int(last[(i + 1) % n]), int(last[i]), int(now[i]), int(now[(i + 1) % n])] for i in range(n)]
            last, at = now, at + n
        middle = v[-1].mean(0)
    v.append(middle[None])
    w.append(own.mean(0)[None])
    q += [[int(last[(i + 1) % n]), int(last[i]), at] for i in range(n)]
    return sheet(np.concatenate(v), q, np.concatenate(w), int(piece.k[0]))


def _inward(piece, row):
    """For each corner of a rim the way back into the cloth."""
    inside = np.ones(len(piece.v), dtype=bool)
    inside[row] = False
    way, spot = np.zeros((len(row), 3)), {int(i): k for k, i in enumerate(row)}
    for f in piece.q:
        for i in f:
            if i in spot:
                for j in f:
                    if inside[j]:
                        way[spot[i]] += piece.v[j] - piece.v[i]
    for _k in range(4):
        way = 0.25 * np.roll(way, 1, 0) + 0.5 * way + 0.25 * np.roll(way, -1, 0)
    return way / np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-9)


def close(piece, deep=0.0, wall=0.012, at=None):
    """Closes every open edge; the lowest one (or the one nearest to the place `at`) as a hem: `deep` inside there is a lid, the cloth is `wall` thick."""
    rows = rims(piece)
    if rows and deep:
        far = [piece.v[r][:, 2].mean() if at is None else np.linalg.norm(piece.v[r].mean(0) - at) for r in rows]
        hem = int(np.argmin(far))
    for k, r in enumerate(rows):
        piece = cap(piece, r, deep if deep and k == hem else 0.0, wall)
    return piece


def coat_parts(coat, stand, step=0.004, deep=0.010, plug=(0.95, 1.46), seam=0.5, dive=0.006, rounds=2, cuffs=True):
    """An open garment with sleeves as closed skins of their own: (its trunk, {side: sleeve}). The trunk is a cloth `deep` metres thick, inside and outside, and filled
    by the body between the heights `plug`. At the seam of the sleeve each dives under the other, so the line where they meet is even."""
    coat = rounder(coat, rounds) if rounds else coat
    n, both = ways(coat), share(coat, *ARMS[".L"], *ARMS[".R"])
    one = keep(sheet(coat.v - n * (dive * smooth(seam - 0.06, seam + 0.12, both))[:, None], coat.q, coat.w), both < seam + 0.14)
    body = rounder(stand.person.piece("body"), 1)
    chest = stand.posed(body)
    chest = biggest(keep(chest, (share(body, *ARMS[".L"], *ARMS[".R"]) < 0.4) & (share(body, "head") < 0.9) & (chest.v[:, 2] > plug[0]) & (chest.v[:, 2] < plug[1])))
    trunk = solid(thick(biggest(one), deep), close(chest), step=step, out=(0.0, deep * 0.72))
    sleeves = {}
    for s in (".L", ".R"):
        own = share(coat, *ARMS[s])
        one = keep(sheet(coat.v - n * (dive * smooth(seam + 0.06, seam - 0.12, own))[:, None] + n * deep / 2, coat.q, coat.w), own > seam - 0.16)
        sleeves[s] = solid(close(biggest(one), 0.014 if cuffs else 0.0, 0.007, at=np.array(stand.place["hand" + s])), step=0.003)
    return trunk, sleeves


def outside(piece, inner=0.0):
    """For Dressed.shell(fine=...): 1 for what looks away from the body, `inner` for the lining."""
    axis = piece.v[:, :2].mean(0)
    n = clay.normals(piece)
    way = piece.v[:, :2] - axis
    far = (n[:, :2] * way).sum(1) / np.maximum(np.linalg.norm(way, axis=1), 1e-6)
    much = np.where((far < -0.25) & (piece.v[:, 2] < piece.v[:, 2].min() + 0.6 * np.ptp(piece.v[:, 2])), inner, 1.0)
    return lambda _points: much


def head_part(stand, low=0.55, step=0.0025):
    """Head and neck with the eyes in it, closed. `low`: what hangs on the head by less than that belongs to the trunk."""
    p = stand.person
    body = rounder(stand.posed(p.piece("body")), 1)
    head = biggest(keep(body, share(body, "head") > low))
    eyes = [clay_closed(stand.posed(p.piece(g))) for g in ("helper-l-eye", "helper-r-eye")]
    return solid(close(rounder(head, 1)), *eyes, step=step, kind="dead_skin")


def clay_closed(piece):
    return close(piece) if rims(piece) else piece


def hand_part(stand, side, up=0.45, step=0.0022):
    """One hand with the forearm, closed; `up`: from that share of the forearm on (0 at the elbow), so that its cut lies in the sleeve."""
    p = stand.person
    base = p.piece("body")
    t = along(p, base, "elbow", "hand", side)
    own = share(base, *ARMS[side]) > 0.6
    made = stand.posed(base)
    return solid(close(rounder(biggest(keep(made, own & (t > up))), 2)), step=step, kind="dead_skin")


def boot_parts(stand, boots, step=0.003, fill=0.0, shin=None):
    """{side: one boot}, closed. `fill`: up to that height the leg fills it: for boots that have an inside of their own.
    `shin`: (from, to): between these heights the leg stands in the boot and up into the trousers, or one sees daylight between hem and boot."""
    made, out = stand.posed(boots), {}
    body = stand.posed(stand.person.piece("body")) if fill or shin else None
    for k in (0, 1):
        one = close(rounder(island(made, k), 1))
        if _volume(one) < 0:                                     # some makers turn the leather inside out
            one = sheet(one.v, [f[::-1] for f in one.q], one.w, int(one.k[0]))
        side = ".L" if share(one, "foot.L", "shin.L").mean() > 0.5 else ".R"
        if fill:
            leg = keep(body, (share(body, "shin" + side, "foot" + side) > 0.5) & (body.v[:, 2] < fill))
            made_ = solid(one, close(rounder(biggest(leg), 1)), step=step, out=(0.0035 + 0.007, 0.009 + 0.007), soft=0.004)      # their leather is thinner than the grid: so much on each side of it
            out[side] = solid(made_, step=step, out=-0.007)      # out and back again: the narrow gap behind a turned-down top is filled, or its two skins fold into each other when thinned out
        elif shin:
            leg = keep(body, (share(body, "shin" + side, "foot" + side) > 0.5) & (body.v[:, 2] > shin[0]) & (body.v[:, 2] < shin[1]))
            out[side] = solid(one, close(rounder(biggest(leg), 1)), step=step, out=(0.0, -0.003))      # a little thinner, so that it stays inside the leather
        else:
            out[side] = solid(one, step=step)
    return out


class Field:
    """Numbers on a grid, `step` metres apart: below 0 is inside. (The same as in make/hatchling_d.py.)"""

    def __init__(self, low, high, step):
        import openvdb                                           # comes with Blender
        self.vdb, self.low, self.step = openvdb, np.array(low, dtype=float), step
        self.count = np.ceil((np.array(high) - low) / step).astype(int) + 1
        self.place = openvdb.createLinearTransform([[step, 0, 0, 0], [0, step, 0, 0], [0, 0, step, 0], [*self.low, 1]])

    def of(self, piece, reach=0.03):
        """How far each spot lies outside a closed piece, in metres, up to `reach`. What lies inside, and folds that went through each other, count as inside."""
        grid = self.vdb.FloatGrid.createLevelSetFromPolygons(piece.v.astype(np.float32), triangles=piece.f.astype(np.uint32), transform=self.place, halfWidth=reach / self.step)
        out = np.empty(tuple(self.count), dtype=np.float32)
        grid.copyToArray(out)
        return out

    def skin(self, values, kind="dead_cloth"):
        values = np.clip(values, -3 * self.step, 3 * self.step).astype(np.float32)
        for k in range(3):
            for end in (0, -1):
                values[tuple(end if i == k else slice(None) for i in range(3))] = self.step
        grid = self.vdb.FloatGrid(3 * self.step)
        grid.transform = self.place
        grid.copyFromArray(values)
        points, three, four = grid.convertToPolygons(isovalue=0.0, adaptivity=0.0)
        made = Piece(points, np.concatenate([three, four[:, [0, 1, 2]], four[:, [0, 2, 3]]]).astype(np.int32), kind)
        c = made.v[made.f]
        if np.einsum("ij,ij->i", c[:, 0], np.cross(c[:, 1], c[:, 2])).sum() < 0:
            made.f = made.f[:, ::-1].copy()
        return made


def solid(*pieces, step=0.005, out=0.0, soft=0.0, less=(), kind=None):
    """One closed skin round closed pieces, evenly meshed. `out`: so much thicker (a number, or one for each piece); `soft`: metres over which two pieces run
    into each other; `less`: closed pieces that are cut out of it. It keeps in .w the weights of what it was made of."""
    outs = [out] * len(pieces) if np.isscalar(out) else list(out)
    pad = max(outs) + 4 * step
    low, high = np.min([p.v.min(0) for p in pieces], 0) - pad, np.max([p.v.max(0) for p in pieces], 0) + pad
    field = Field(low, high, step)
    whole = None
    for p, o in zip(pieces, outs):
        d = field.of(p, max(0.02, 4 * step)) - o
        if whole is None:
            whole = d
        elif soft:
            h = np.clip(0.5 + 0.5 * (whole - d) / soft, 0.0, 1.0)
            whole = whole * (1 - h) + d * h - soft * h * (1 - h)
        else:
            whole = np.minimum(whole, d)
    for p in less:
        whole = np.maximum(whole, -field.of(p, max(0.02, 4 * step)))
    made = field.skin(whole, KIND[kind] if kind in KIND else pieces[0].k[0]).largest()
    inherit(made, *pieces)
    return made


KIND = {k: i for i, k in enumerate(clay.KINDS)}


def inherit(piece, *sources, near=4):
    """Gives each corner the weights of the nearest corners of what it was made of."""
    from mathutils.kdtree import KDTree
    spots, own = np.concatenate([s.v for s in sources]), np.concatenate([s.w for s in sources])
    tree = KDTree(len(spots))
    for i, p in enumerate(spots):
        tree.insert(p, i)
    tree.balance()
    piece.w = np.zeros((len(piece.v), own.shape[1]))
    for i, p in enumerate(piece.v):
        found = tree.find_n(p, near)
        share = np.array([1.0 / max(d, 1e-4) for _c, _i, d in found])
        piece.w[i] = (own[[k for _c, k, _d in found]] * share[:, None]).sum(0) / share.sum()
    return piece


def on(piece, bone):
    """A stiff thing that hangs on one bone alone."""
    piece.w = np.zeros((len(piece.v), len(OWNER)))
    piece.w[:, list(OWNER).index(bone)] = 1.0
    if not hasattr(piece, "q"):
        piece.q = [list(map(int, f)) for f in piece.f]
    return piece


def creases(person, before, after, side, deep=0.006, wide=0.55, count=7):
    """The folds of a sleeve round a bent elbow. `before`: the garment on the base (it tells where on the arm a corner sits), `after`: the same in the pose."""
    s = "l-" if side == ".L" else "r-"
    a, b, c = (person.joint[s + k] for k in ("shoulder", "elbow", "hand"))
    own = share(before, *ARMS[side]) > 0.5
    v = before.v
    up, down = (v - b) @ (a - b) / np.linalg.norm(a - b), (v - b) @ (c - b) / np.linalg.norm(c - b)
    t = np.where(down > 0, down, -np.maximum(up, 0.0))           # metres past the elbow
    way = (c - a) / np.linalg.norm(c - a)
    front = np.array([0.0, -1.0, 0.0]) - way * -way[1]
    front /= np.linalg.norm(front)
    other = np.cross(way, front)
    off = v - (b + t[:, None] * way)
    turn = np.arctan2(off @ other, off @ front)                  # 0 on the inside of the elbow
    run = t / 0.16 * count * (1.0 - 0.45 * np.abs(turn) / np.pi) + 0.35 * np.sin(2 * turn + 1.0) + 0.12 * np.sin(5 * turn)
    ridge = 1.0 - 1.8 * np.abs(np.sin(np.pi * 0.5 * run)) ** 0.8
    much = np.exp(-(t / 0.085) ** 2) * (1.0 - wide * np.abs(turn) / np.pi) * own
    made = sheet(after.v, after.q, after.w, int(after.k[0]))
    made = ease(made, np.exp(-(t / 0.05) ** 2) * own, 8)          # skin weights leave a corner at a bent elbow
    made.v = made.v + clay.normals(made) * (deep * ridge * much)[:, None]
    return ease(made, much, 1)


def ease(piece, much, times):
    """Plain evening out, where `much` says so."""
    a = np.array([(f[k], f[(k + 1) % len(f)]) for f in piece.q for k in range(len(f))])
    a = np.concatenate([a, a[:, ::-1]])
    count = np.maximum(np.bincount(a[:, 0], minlength=len(piece.v)), 1)[:, None]
    v = piece.v
    for _k in range(times):
        mean = np.stack([np.bincount(a[:, 0], weights=v[a[:, 1], i], minlength=len(v)) for i in range(3)], 1) / count
        v = v + (mean - v) * np.asarray(much)[:, None] * 0.6
    return sheet(v, piece.q, piece.w, int(piece.k[0]))


def hairy(head, stand, beard=0.0, hair=0.009, lip=0.006, nape=0.05, long=0.0, seed=3.0, tufts=0.0):
    """Hair and beard as a relief on a fine head: `beard`: how far it stands off the chin, `hair`: off the back of the head, `lip`: a moustache, `nape`: how far
    below the ears the hair goes, `long`: more of it there. (Metres.) `tufts`: a moustache with hanging ends, 1: as large as in the photograph of a log driver."""
    p, turn = stand.person, np.array(stand.turn["head"])
    v = (head.v - np.array(stand.place["head"])) @ turn + stand.head["head"]           # as in the base, looking along -y
    eye = p.joint["l-eye"]
    body = p.v[p.is_body]
    front = body[(np.abs(body[:, 0]) < 0.012) & (body[:, 1] < eye[1] + 0.02)]
    nose = front[np.argmin(front[:, 1] + 10 * (np.abs(front[:, 2] - eye[2] + 0.03) > 0.03))]
    chin = front[(front[:, 2] < nose[2] - 0.05) & (front[:, 2] > nose[2] - 0.095)]
    chin = chin[np.argmin(chin[:, 1])]
    mouth = np.array([0.0, chin[1], (nose[2] - 0.012) * 0.52 + chin[2] * 0.48])
    ear = eye[1] + 0.085                                         # the ears lie so far behind the eyes
    x, y, z = np.abs(v[:, 0]), v[:, 1], v[:, 2]
    top = mouth[2] + 0.012 + 0.035 * smooth(0.03, 0.075, x)       # its upper edge rises to the ears
    jaw = smooth(top + 0.006, top - 0.008, z) * smooth(ear + 0.012, ear - 0.012, y) * smooth(chin[2] - 0.050, chin[2] - 0.022, z + 0.35 * np.maximum(y - chin[1], 0))
    lips = np.exp(-(x / 0.019) ** 4 - ((z - mouth[2]) / 0.0055) ** 2) * (0.0 if beard else 1.0)
    a = np.arctan2(v[:, 0], -(v[:, 1] - ear))
    streak = 1 - 1.6 * np.abs(np.sin(34 * a + 2.2 * np.sin(38 * z + seed) + 1.1 * np.sin(83 * z)))
    n = clay.normals(Piece(v, head.f))
    out = np.zeros_like(v)
    if beard:
        near = smooth(0.085, 0.0, np.hypot(x, z - chin[2]))
        out += (n * 0.45 + np.array([0.0, -0.45, -0.75])) * (jaw * (1 - lips) * (0.007 + beard * near ** 1.3) * (1 + (0.05 + 0.13 * smooth(0.012, 0.045, x)) * streak))[:, None]
    if lip:
        above = np.exp(-((z - mouth[2] - 0.006 + 0.30 * np.maximum(x - 0.010, 0)) / 0.0115) ** 2) * smooth(0.042, 0.026, x) * smooth(nose[1] + 0.05, nose[1] + 0.03, y)
        out += np.array([0.0, -0.75, -0.45]) * (above * lip)[:, None]
    if hair:
        low = eye[2] - nape
        back = smooth(ear + 0.004, ear + 0.022, y + 0.25 * np.maximum(z - eye[2], 0)) * smooth(low, low + 0.022, z) * smooth(eye[2] + 0.042, eye[2] + 0.026, z)
        out += (n + np.array([0.0, 0.0, -0.5 * (long > 0)])) * (back * (hair + long * smooth(low + 0.05, low, z)) * (1 + 0.22 * streak))[:, None]
    made = Piece(head.v + out @ turn.T, head.f, head.k)
    made.w = head.w
    made.hair = np.clip(np.max([jaw * (1 - lips) if beard else 0 * x, back if hair else 0 * x, 1.6 * above if lip else 0 * x], 0), 0.0, 1.0)
    if tufts:                                                    # a moustache that hangs over the corners of the mouth: two tapering tufts
        lip_y, more = nose[1] + 0.020, []
        for side in (1, -1):
            line = curve([(side * -0.001, lip_y, mouth[2] + 0.0135), (side * 0.012, lip_y + 0.0005, mouth[2] + 0.0115), (side * 0.024, lip_y + 0.008, mouth[2] + 0.004), (side * 0.033, lip_y + 0.017, mouth[2] - 0.008), (side * 0.037, lip_y + 0.023, mouth[2] - 0.021)], 14)
            tuft = rod(line, np.interp(np.linspace(0, 1, 14), [0, 0.25, 0.6, 1], [0.0072, 0.0085, 0.0070, 0.0016]) * tufts, 14)
            k = np.repeat(np.arange(14), 14)
            around = np.tile(2 * np.pi * np.arange(14) / 14, 14)
            tuft.v[:196] = np.repeat(line, 14, 0) + (tuft.v[:196] - np.repeat(line, 14, 0)) * (1 + 0.10 * np.cos(5 * around + 0.5 * k))[:, None]
            tuft.v = (tuft.v - stand.head["head"]) @ turn.T + np.array(stand.place["head"])
            more.append(on(tuft, "head"))
        out = solid(made, *more, step=0.0022, soft=0.0025, kind="dead_skin")
        out.hair = nearest(out.v, np.concatenate([made.v, *[m.v for m in more]]), np.concatenate([made.hair, *[np.ones(len(m.v)) for m in more]]))
        return out
    out = solid(made, step=0.0025, kind="dead_skin")
    out.hair = nearest(out.v, made.v, made.hair)
    return out


def carried(spots, others, values, near=4):
    """For each spot the values of the others round it, mixed."""
    from mathutils.kdtree import KDTree
    tree = KDTree(len(others))
    for i, p in enumerate(others):
        tree.insert(p, i)
    tree.balance()
    values, out = np.asarray(values, dtype=float).reshape(len(others), -1), []
    for p in spots:
        got = tree.find_n(p, near)
        much = np.array([1.0 / (d + 1e-5) for _co, _i, d in got])
        out.append((values[[i for _co, i, _d in got]] * much[:, None]).sum(0) / much.sum())
    return np.array(out)


def neckcloth(p, s, coat, back=.012, front=-.062, tall=.034, tails=(.105, .085), seed=1.0, skin=None):
    """A small square of cloth, rolled and tied round the neck, its knot in front, two short ends. It lies on the skin and on the shirt `coat`, higher behind (`back`) than
    in front (`front`; metres from the joint of the neck). Returns one skin."""
    neck = np.array(s.place["head"])
    body = s.posed(p.piece("body"))
    body = biggest(keep(body, body.v[:, 2] > 1.2))
    under = [body if skin is None else skin, coat]
    points = np.concatenate([rounder(q, 1).v if hasattr(q, "q") else q.v for q in under])
    a, b = neck + (0, .070, back), neck + (0, -.095, front)       # it lies in a plane through these two
    y = (a - b) / np.linalg.norm(a - b)
    x = np.array([1.0, 0.0, 0.0])
    up, middle = np.cross(x, y), (a + b) / 2
    flat = np.stack([(points - middle) @ x, (points - middle) @ y, (points - middle) @ up], 1)
    n, rows = 96, 11
    t = 2 * np.pi * np.arange(n) / n
    turn, far = np.arctan2(flat[:, 1], flat[:, 0]), np.hypot(flat[:, 0], flat[:, 1])

    def reach(h):                                                 # how far the skin or the shirt comes out at this height, in every direction
        some = (np.abs(flat[:, 2] - h) < .006) & (far < .094)
        r = np.array([np.max(far[some & (np.abs((turn - w + np.pi) % (2 * np.pi) - np.pi) < .11)], initial=.055) for w in t])
        for _k in range(3 if skin is None else 14):
            r = np.maximum(r, .25 * np.roll(r, 1) + .5 * r + .25 * np.roll(r, -1))
        return r
    v = []
    for u in np.linspace(0, 1, rows):
        wide = tall * (.80 + .45 * smooth(-.2, -.9, np.sin(t)))   # broader in front
        h = wide * (.5 - u)
        r = np.maximum(reach(float(h.mean())), .5 * (reach(.012) + reach(-.012)))
        r = r + .003 + .0085 * np.sin(np.pi * u) ** .7 + .0030 * np.sin(5 * t + 9 * u + seed) * np.sin(np.pi * u) + .0022 * np.sin(11 * t - 14 * u)
        v.append(middle + np.outer(r * np.cos(t), x) + np.outer(r * np.sin(t), y) + np.outer(h + .004 * np.sin(2 * t + 1), up))
    q = [[j * n + k, (j + 1) * n + k, (j + 1) * n + (k + 1) % n, j * n + (k + 1) % n] for j in range(rows - 1) for k in range(n)]
    v = np.concatenate(v)
    from mathutils.bvhtree import BVHTree
    trees = [BVHTree.FromPolygons(k.v.tolist(), k.f.tolist()) for k in under]
    for i, spot in enumerate(v):                                  # nowhere in the shoulders
        for tree in trees:
            near, out, _f, _d = tree.find_nearest(tuple(v[i]), .08)
            if near is not None:
                v[i] = v[i] + np.array(out) * max(0.0, .0035 - float((v[i] - np.array(near)) @ np.array(out)))
    ring = sheet(v, q, np.zeros((len(v), len(OWNER))))
    if skin is not None:                                          # a face with every fold in it makes lumps
        ring = calm(ring, 4)
        v = ring.v
    if (ways(ring) * (ring.v - middle)).sum() < 0:
        ring = sheet(ring.v, [f[::-1] for f in ring.q], ring.w)
    front_ = v.reshape(rows, n, 3)[rows // 2, int(np.argmin(np.abs(t - 1.5 * np.pi)))]
    knot = front_ + (.004, -.006, -.004)
    parts = [on(thick(ring, .010), "chest"), on(clay.egg(knot, (.017, .013, .015), "dead_cloth"), "chest")]
    for side, long in zip((1, -1), tails):
        path = np.linspace(0, 1, 7)
        row = knot + np.stack([side * (.006 + .034 * path ** .8), -.003 - .004 * path, -.006 - long * path], 1)
        row = clear(row, under, .0065, closed=False, times=8)
        parts.append(on(rod(row, [.007, .011, .015, .018, .020, .020, .016], 10, squash=.34, up=(0.0, -1.0, 0.0)), "chest"))
    return on(solid(*parts, step=.0026, soft=.002), "chest")


def nearest(spots, others, values):
    """For each spot the value of the nearest of the others."""
    from mathutils.kdtree import KDTree
    tree = KDTree(len(others))
    for i, p in enumerate(others):
        tree.insert(p, i)
    tree.balance()
    return values[[tree.find(p)[1] for p in spots]]


def welt(coat, trunk, sleeve, side, radius=0.0105, many=26, seam=0.5, over=0.0035):
    """The seam of an armhole as a flat roll round the shoulder, `over` metres higher than the cloth: it covers the ragged line where the skins of trunk and sleeve meet."""
    own = share(coat, *ARMS[side])
    a = np.array([(f[k], f[(k + 1) % len(f)]) for f in coat.q for k in range(len(f))])
    a = a[(own[a[:, 0]] < seam) & (own[a[:, 1]] >= seam)]
    t = ((seam - own[a[:, 0]]) / (own[a[:, 1]] - own[a[:, 0]]))[:, None]
    points = coat.v[a[:, 0]] * (1 - t) + coat.v[a[:, 1]] * t
    c = points.mean(0)
    x, y, _z = np.linalg.svd(points - c, full_matrices=False)[2]
    angle = np.arctan2((points - c) @ y, (points - c) @ x)
    wanted = np.linspace(-np.pi, np.pi, 4 * many, endpoint=False)
    near = np.abs((angle[None] - wanted[:, None] + np.pi) % (2 * np.pi) - np.pi)
    much = np.exp(-(near / 0.17) ** 2) + 1e-9
    row = (much[..., None] * points[None]).sum(1) / much.sum(1, keepdims=True)
    row = clear(row, [trunk, sleeve], over - radius, times=6)[::4]
    return inherit(loop(row, radius, 5), trunk, sleeve, near=8)


def facts(name, **new):
    """Numbers of the pose that the clips need (work/bases/<name>/pose.json): written when the body is built, read when a clip is tried on it."""
    file = clay.BASES / name / "pose.json"
    if new:
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(json.dumps({k: np.asarray(v, dtype=float).round(6).tolist() for k, v in new.items()}))
    return {k: np.array(v) for k, v in json.loads(file.read_text()).items()}


def hold(stand, side):
    """For facts(): how the hand lies at rest: three rows, the way of its fingers, of its palm, and from the little finger to the index."""
    _wrist, way, palm, across = stand.person.palm(side)
    return np.stack([way, palm, across]) @ np.array(stand.turn["hand" + side]).T


def turning(rest, fingers, palm):
    """The turn of a hand, for Acts ("turn hand.R"), from how it lies at rest (hold) to: its fingers point there, its palm looks there."""
    f = np.asarray(fingers, dtype=float) / np.linalg.norm(fingers)
    p = np.asarray(palm, dtype=float) - f * (np.asarray(palm, dtype=float) @ f)
    p /= np.linalg.norm(p)
    side = np.sign(np.cross(rest[0], rest[1]) @ rest[2])
    new = np.stack([f, p, side * np.cross(f, p)], 1) @ np.asarray(rest)
    from mathutils import Matrix
    axis, angle = Matrix(new.tolist()).to_quaternion().to_axis_angle()
    return tuple(np.array(axis) * math.degrees(angle))


# ------------------------------------------------------------------------------------------------ things: sticks, ropes, hands that hold them
def band(stand, under, height, tall=0.022, deep=0.0055, bone="hips", reach=0.22, buckle=None):
    """A band round the waist, taut over the clothes `under`: `height`: where its middle lies in front of the spine, `tall`: half its height, `buckle`: degrees
    round the body (270 is in front) where a plain square one sits."""
    c, lean = np.array(stand.place["spine"]), np.array(stand.turn[bone]) @ np.array([0.0, 0.0, 1.0])
    spot = np.array([c[0], c[1], height])
    points = np.concatenate([q.v for q in under])
    near = points[(np.abs((points - spot) @ lean) < tall * 0.6) & (np.abs(points[:, 0] - c[0]) < reach)]
    x = np.cross([0, 1.0, 0], lean)
    x /= np.linalg.norm(x)
    y = np.cross(lean, x)
    ring = _hull(np.column_stack([(near - spot) @ x, (near - spot) @ y]))
    middle, n = ring.mean(0), 96
    a = 2 * np.pi * np.arange(n) / n
    r = np.array([_to_hull(ring - middle, np.array([np.cos(w), np.sin(w)])) for w in a]) + deep * 0.5
    row = spot + np.outer(middle[0] + r * np.cos(a), x) + np.outer(middle[1] + r * np.sin(a), y)
    out = np.outer(np.cos(a), x) + np.outer(np.sin(a), y)
    side = [(0.0, -tall), (deep, -tall * 0.9), (deep, tall * 0.9), (0.0, tall), (-deep, tall * 0.9), (-deep, -tall * 0.9)]
    m = len(side)
    v = np.stack([row + out * o + lean * h for o, h in side], 1).reshape(-1, 3)
    q = [[i * m + j, i * m + (j + 1) % m, (i + 1) % n * m + (j + 1) % m, (i + 1) % n * m + j] for i in range(n) for j in range(m)]
    strap = on(sheet(v, q, np.zeros((len(v), len(OWNER)))), bone)
    if _volume(strap) < 0:
        strap.q = [f[::-1] for f in strap.q]
        strap.f = triangles(strap.q)
    if buckle is None:
        return solid(strap, step=0.0028)
    k = int(np.argmin(np.abs(np.degrees(a) - buckle)))
    at, along_ = row[k] + out[k] * (deep + 0.0025), np.cross(lean, out[k])
    frame = [at + along_ * i + lean * j for i, j in ((-0.026, -tall * 1.25), (0.026, -tall * 1.25), (0.026, tall * 1.25), (-0.026, tall * 1.25))]
    fine = np.concatenate([np.linspace(frame[i], frame[(i + 1) % 4], 6, endpoint=False) for i in range(4)])
    return solid(strap, on(rod(np.concatenate([fine, fine[:2]]), 0.0042, 6), bone), step=0.0025)


def rod(points, radii, sides=10, turn=0.0, squash=1.0, up=(0.0, 0.0, 1.0)):
    """A closed bar along a row of points, each with its radius."""
    points, radii = np.asarray(points, dtype=float), np.broadcast_to(np.asarray(radii, dtype=float), (len(points),))
    way = np.gradient(points, axis=0)
    way /= np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-12)
    a = np.asarray(up, dtype=float)
    if abs(way[0] @ a) > 0.9:
        a = np.array([1.0, 0.0, 0.0])
    rows = []
    for p, w, r in zip(points, way, radii):
        a = a - w * (a @ w)
        a /= np.linalg.norm(a)
        b = np.cross(w, a)
        t = 2 * np.pi * np.arange(sides) / sides + turn
        rows.append(p + r * (np.cos(t)[:, None] * a * squash + np.sin(t)[:, None] * b))
    v = np.concatenate(rows + [points[:1], points[-1:]])
    n, q = len(points), []
    for k in range(n - 1):
        q += [[k * sides + i, k * sides + (i + 1) % sides, (k + 1) * sides + (i + 1) % sides, (k + 1) * sides + i] for i in range(sides)]
    q += [[(i + 1) % sides, i, n * sides] for i in range(sides)] + [[(n - 1) * sides + i, (n - 1) * sides + (i + 1) % sides, n * sides + 1] for i in range(sides)]
    made = sheet(v, q, np.zeros((len(v), len(OWNER))), "dead_cloth")
    if _volume(made) < 0:
        made.q = [f[::-1] for f in made.q]
        made.f = triangles(made.q)
    return made


def _volume(piece):
    c = piece.v[piece.f]
    return float(np.einsum("ij,ij->i", c[:, 0], np.cross(c[:, 1], c[:, 2])).sum() / 6.0)


def loop(points, radius, sides=6):
    """A closed ring of rope along a closed row of points."""
    points = np.asarray(points, dtype=float)
    n = len(points)
    way = np.roll(points, -1, 0) - np.roll(points, 1, 0)
    way /= np.linalg.norm(way, axis=1, keepdims=True)
    normal = np.linalg.svd(points - points.mean(0))[2][2]
    rows = []
    for p, w in zip(points, way):
        a = normal - w * (normal @ w)
        a /= np.linalg.norm(a)
        b = np.cross(w, a)
        t = 2 * np.pi * np.arange(sides) / sides
        rows.append(p + radius * (np.cos(t)[:, None] * a + np.sin(t)[:, None] * b))
    q = [[k * sides + i, k * sides + (i + 1) % sides, (k + 1) % n * sides + (i + 1) % sides, (k + 1) % n * sides + i] for k in range(n) for i in range(sides)]
    made = sheet(np.concatenate(rows), q, np.zeros((n * sides, len(OWNER))), "dead_cloth")
    if _volume(made) < 0:
        made.q = [f[::-1] for f in made.q]
        made.f = triangles(made.q)
    return made


def laid(points, radius, pitch=0.075, sides=12, closed=True, step=0.006):
    """Rope of three strands along a row of points: the fine skin of it (its few triangles are made from that)."""
    points = np.asarray(points, dtype=float)
    if closed:
        points = np.concatenate([points, points[:1]])
    long = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))])
    many = max(8, int(long[-1] / step))
    at = np.linspace(0, long[-1], many, endpoint=not closed)
    row = np.column_stack([np.interp(at, long, points[:, k]) for k in range(3)])
    if not closed:
        return _laid(rod(row, radius, sides), row, at, radius, pitch, sides, False)
    return _laid(loop(row, radius, sides), row, at, radius, pitch, sides, True)


def _laid(made, row, at, radius, pitch, sides, closed):
    n = len(row)
    t = 2 * np.pi * np.arange(sides) / sides
    turn = np.repeat(2 * np.pi * at / pitch, sides) + np.tile(t, n)
    ring = np.repeat(row, sides, 0)
    v = made.v.copy()
    v[:n * sides] = ring + (v[:n * sides] - ring) * (0.80 + 0.26 * np.abs(np.cos(1.5 * turn)) ** 0.7)[:, None]
    return sheet(v, made.q, made.w, "dead_cloth")


def bound(points, radius, across, turns=5, thick=0.004, sides=6):
    """A thin cord wound round a bundle: `points`: the middles of the strands at that place, `radius`: of each, `across`: the way the bundle runs there."""
    points, across = np.asarray(points, dtype=float), np.asarray(across, dtype=float) / np.linalg.norm(across)
    middle = points.mean(0)
    a = points[-1] - points[0]
    a -= across * (a @ across)
    a /= np.linalg.norm(a)
    b = np.cross(across, a)
    flat = np.column_stack([(points - middle) @ a, (points - middle) @ b])
    round_ = np.linspace(0, 2 * np.pi, 16, endpoint=False)
    hull = _hull(np.concatenate([flat + (radius + thick * 0.8) * np.array([np.cos(w), np.sin(w)]) for w in round_]))
    centre = hull.mean(0)
    t = np.linspace(0, 2 * np.pi * turns, 26 * turns)
    r = np.array([_to_hull(hull - centre, np.array([np.cos(w), np.sin(w)])) for w in t])
    row = middle + np.outer(centre[0] + r * np.cos(t), a) + np.outer(centre[1] + r * np.sin(t), b) + np.outer((t / (2 * np.pi) - turns / 2) * thick * 1.9, across)
    return rod(row, thick, sides)


def holding(person, side, spot, up, toward, ahead=-0.020, deep=0.032):
    """The two lines of a pose that let a closed hand hold a stick: ("pin hand.L", place of the wrist), ("face hand.L", its turn). `spot`: a place on the stick,
    `up`: the way the stick runs, out of the thumb's side of the fist; `toward`: about the way from the wrist to the knuckles."""
    wrist, way, palm, across = person.palm(side)
    a = np.asarray(up, dtype=float) / np.linalg.norm(up)
    f = np.asarray(toward, dtype=float) - a * (np.asarray(toward, dtype=float) @ a)
    f /= np.linalg.norm(f)
    p = np.cross(f, a) * (1.0 if side == ".L" else -1.0)
    turn = np.stack([f, a, p], 1) @ np.stack([way, across, palm], 1).T
    return tuple(np.asarray(spot) - turn @ (person.grip(side, ahead, deep) - wrist)), angles(turn, side)


def facing(person, side, fingers, palm):
    """The line "face hand.L" for an open hand: where its fingers point, where its palm looks."""
    _wrist, way, own, across = person.palm(side)
    f = np.asarray(fingers, dtype=float) / np.linalg.norm(fingers)
    p = np.asarray(palm, dtype=float) - f * (np.asarray(palm, dtype=float) @ f)
    p /= np.linalg.norm(p)
    a = np.cross(p, f) * (1.0 if side == ".L" else -1.0)
    return angles(np.stack([f, a, p], 1) @ np.stack([way, across, own], 1).T, side)


def angles(turn, side):
    """A turn as (forward, out, twist) of tools/figure.py, for a limb that hangs down."""
    from mathutils import Matrix
    e, right = Matrix(np.asarray(turn).tolist()).to_euler("XYZ"), 1.0 if side == ".L" else -1.0
    return (-math.degrees(e.x), -right * math.degrees(e.y), right * math.degrees(e.z))


# ------------------------------------------------------------------------------------------------ the figure: shells on bones
import kit  # noqa: E402
import moves  # noqa: E402
import robed  # noqa: E402


class Dressed(robed.Robed):
    """robed.Robed for the living: the shells bring their weights with them (.w, from the real skin under the cloth), and all of it has one sheet of photographs (make/ally_wear.py)."""

    def __init__(self, name, stand, *hems, tool=None, sleeves=(".R",), extra=(), open_=()):
        """`tool`: (its two ends, in the pose): a thing in the left hand with a bone of its own. `sleeves`: at these shoulders a bone more, "sleeve", that turns half as
        far as the arm: without it a raised arm closes its armhole to a knot, as every skin does between two bones that lie far apart.
        `extra`: further bones (name, start, end, parent), in the pose; `open_`: on these sides the four fingers keep their own bone, so that the fist can open."""
        joints = {k: v for k, v in stand.joints().items() if not k.startswith("knuckles")}
        more = [("tool", tuple(tool[0]), tuple(np.asarray(tool[0]) + (np.asarray(tool[1]) - tool[0]) * 0.25), "hand.L")] if tool is not None else []
        for side in sleeves:
            a, b = (np.array(stand.place[bone + side]) for bone in ("arm", "forearm"))
            more.append(("sleeve" + side, tuple(a), tuple(a + (b - a) * 0.35), "chest"))
        more += list(extra)
        self.sleeves, self.open_, self.dense_of = sleeves, open_, {}
        super().__init__(name, joints, {}, *hems, more=more)
        self.given, self.stand, self.labels, self.never = list(OWNER), stand, [], ()

    def shell(self, piece, triangles, fine=None, hems=False, pale=None, rounds=2, bone=None, cloth=None, dim=None, look=None, mark=None, share=None, dense=1.0):
        """`look`: its name among the looks of the script (make/ally_wear.py); `mark`: a number for each corner of the clay, 0 to 1, that the look wants to know; `share(points, names, weight)`: a last word on the weights, gives (names, weight); `dense`: so many times as many texels; `bone`: all of it hangs on this one; `hems`: its lower part hangs on the chains; `cloth(points)`: how much of a corner may hang on them, 0 to 1."""
        def hang(points, names, weight, few):
            if bone:
                return [bone], np.ones((len(points), 1))
            made = Piece(points, few.f)
            inherit(made, piece, near=3)
            names, rows = [], []
            for k, name in enumerate(self.given):
                own = name if name[-2:] in self.open_ else name.replace("fingers", "hand")
                if own in names:
                    rows[names.index(own)] = rows[names.index(own)] + made.w[:, k]
                else:
                    names.append(own)
                    rows.append(made.w[:, k].copy())
            weight = np.stack(rows, 1)
            weight /= np.maximum(weight.sum(1, keepdims=True), 1e-9)
            if hems:
                for chain in self.hems:
                    much, parts_ = chain.weights(points)
                    if cloth is not None:
                        much = much * np.clip(cloth(points), 0.0, 1.0)
                    legs = sum(weight[:, names.index(b + s)] for b in ("arm", "forearm", "hand") for s in (".L", ".R"))
                    much = much * (1.0 - legs)
                    weight = np.concatenate([weight * (1.0 - much)[:, None], parts_.reshape(len(points), -1) * much[:, None]], 1)
                    names = names + [chain.bone(k, j) for k in range(chain.count) for j in range(chain.parts)]
            for side in self.sleeves:                            # what lies between chest and arm hangs on the bone between them
                a, b = names.index("chest"), names.index("arm" + side)
                half = np.minimum(weight[:, a], weight[:, b])
                weight[:, a], weight[:, b] = weight[:, a] - half, weight[:, b] - half
                weight, names = np.column_stack([weight, 2.0 * half]), names + ["sleeve" + side]
            if share is not None:
                names, weight = share(points, names, weight)
            keep_ = weight.max(0) > 0.0
            return [n for n, k in zip(names, keep_) if k], weight[:, keep_]
        self.dense_of[len(self.labels)] = dense
        self.labels.append(look)
        pale = pale or (lambda q: np.zeros(len(q)) if mark is None else mark)
        return super().shell(piece, triangles, fine=fine, bones=("hips",), hang=hang, pale=pale, rounds=0 if bone else rounds, dim=dim)

    def _few(self, s):
        """As in robed.Robed, but the skins are evenly meshed already."""
        fine = None if s.fine is None else np.clip(s.fine(s.high.v), 0.0, 1.0)
        tries = []
        for less in (0, 12, 26, 42, -14, -28, 60, 84):
            few = clay.unfold(clay.unfold(clay.fewer(s.high, s.triangles - less, fine).largest()))
            way = clay.faces(few)
            a, b = clay.pairs(few)
            tries.append((int(((way[a] * way[b]).sum(1) < -0.985).sum()), less, few))
            if tries[-1][0] == 0:
                break
        folds, _less, few = min(tries, key=lambda t: t[:2])
        if folds:
            print("dressed: %s: %d slivers folded over in a shell of %d" % (self.name, folds, s.triangles))
        return few

    def _carry(self, whole, **more):
        import bpy
        shell, uv = whole.data.attributes["shell"].data, whole.data.uv_layers[0].data
        for face in whole.data.polygons:                         # a face, a hand: more texels
            much = self.dense_of.get(shell[face.index].value, 1.0)
            if much != 1.0:
                for loop in face.loop_indices:
                    uv[loop].uv = uv[loop].uv * much
        bpy.ops.object.select_all(action="DESELECT")             # the pieces of the sheet closer together: three times as many texels for the same cloth
        whole.select_set(True)
        bpy.context.view_layer.objects.active = whole
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.select_all(action="SELECT")
        bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="FRACTION", margin=0.0025, shape_method="CONCAVE")
        bpy.ops.object.mode_set(mode="OBJECT")
        super()._carry(whole, **more)
        self.shell_of = np.empty(len(whole.data.polygons), dtype=np.int32)
        whole.data.attributes["shell"].data.foreach_get("value", self.shell_of)

    def body(self, folds=True, looks=None):
        """`looks`: {name: function} of make/ally_wear.py. Without folds (quick) it stays bare clay."""
        import ally_wear
        whole = super().body(folds=folds)
        if folds:
            ally_wear.facts(self.name, whole, self.shell_of, self.shells, self.stand, self.given, self.labels)
            try:
                ally_wear.paint(self.name, looks or self.looks, never=self.never)
            except Exception as wrong:                           # four minutes of clay are not thrown away for a mistake in a colour: mend it, then "-- paint"
                import traceback
                traceback.print_exc()
                print("wear: NOT PAINTED: %s: %s" % (self.name, wrong))
        whole.data.materials.clear()
        whole.data.materials.append(ally_wear.material(self.name) if folds else kit.material("ally_dark"))
        whole.data.polygons.foreach_set("material_index", np.zeros(len(whole.data.polygons), dtype=np.int32))
        whole.data.update()
        return whole


# ------------------------------------------------------------------------------------------------ the clips: always out of the pose in which the body was built
class Acts:
    """Clips of a figure whose rest pose is the pose it stands in. An empty pose is exactly that; a pose only says what is different:

        "at": (x, y, z)                    the hips move, in metres
        "spine": (forward, out, twist)     a bone turns, as in tools/figure.py
        "reach hand.R": (x, y, z)          the wrist lies so far from its place at rest (feet and hands stay where they are if nothing is said)
        "elbow.R": (x, y, z), "knee.L"     the way that joint points; as at rest if nothing is said
        "turn hand.R": (x, y, z)           the hand turns in the world, about this axis, by so many degrees as it is long (dressed.turning)
        "with hand.R": (share, 0, 0)       so much the hand goes along with the body (`rides`): 1 hangs on it, 0 holds on to the world

    `tool(second)`: where the thing in the left hand is: (its end that is the bone's head, the way to its other end, how far the hand has slid along it, a turn about itself)."""
    LIMBS = {"hand": ("arm", "forearm", "hand"), "foot": ("thigh", "shin", "foot")}
    JOINT = {"hand": "elbow", "foot": "knee"}

    def __init__(self, rig, *hems, hangs=(1.0, 1.0), rides=("chest", "chest")):
        """`hangs`: how much the left and the right hand go along with the body when nothing is said; `rides`: with which bone of it."""
        self.rides = dict(zip((".L", ".R"), rides))
        self.twist = {".L": 0.0, ".R": 0.0}
        self.rig, self.hems, self.poser, self.shapes, self.poses, self.solved = rig, hems, figure.Poser(rig), {}, {}, {}
        self.names = [b.name for b in self.poser.bones]
        self.head = {n: np.array(self.poser.head[n]) for n in self.names}
        self.hangs = dict(zip((".L", ".R"), hangs))
        self.bend = {}
        for kind, (a, b, c) in self.LIMBS.items():
            for s in (".L", ".R"):
                line = self.head[c + s] - self.head[a + s]
                line /= np.linalg.norm(line)
                out = self.head[b + s] - self.head[a + s]
                self.bend[kind + s] = out - line * (out @ line)

    @staticmethod
    def _axes(way, toward):
        x = way / np.linalg.norm(way)
        z = np.cross(x, toward)
        z /= np.linalg.norm(z)
        return np.stack([x, np.cross(z, x), z], 1)

    def solve(self, pose, tool=None):
        turn, place = {}, {}
        for name in self.names:
            up = self.poser.parent[name]
            own = np.array(figure._turn(pose.get(name, (0.0, 0.0, 0.0)), name, self.poser._down(name)))
            if up is None:
                turn[name], place[name] = own, self.head[name] + np.array(pose.get("at", (0.0, 0.0, 0.0)))
            else:
                turn[name] = turn[up] @ own
                place[name] = place[up] + turn[up] @ (self.head[name] - self.head[up])
        held = None
        if tool is not None:
            held = self._held(tool)
        for kind, (first, second, last) in self.LIMBS.items():
            for s in (".L", ".R"):
                a, b, c = first + s, second + s, last + s
                rest = self.head[c]
                if kind == "hand":
                    share = pose.get("with hand" + s, (self.hangs[s], 0, 0))[0]
                    ride = self.rides[s]
                    along = place[ride] + turn[ride] @ (rest - self.head[ride])
                    goal = rest + (along - rest) * share
                else:
                    goal = rest
                goal = goal + np.array(pose.get("reach " + kind + s, (0.0, 0.0, 0.0)))
                over = _about(pose.get("turn " + kind + s, (0.0, 0.0, 0.0)))
                if kind == "hand":
                    from mathutils import Matrix, Quaternion
                    carried = Quaternion().slerp(Matrix(turn[ride].tolist()).to_quaternion(), share)
                    over = over @ np.array(carried.to_matrix())
                if held is not None and c == "hand.L":
                    goal, over = held
                upper, lower = np.linalg.norm(self.head[b] - self.head[a]), np.linalg.norm(self.head[c] - self.head[b])
                way = goal - place[a]
                far = np.clip(np.linalg.norm(way), abs(upper - lower) * 1.01 + 1e-6, (upper + lower) * 0.9995)
                way = way / np.linalg.norm(way)
                key = self.JOINT[kind] + s
                if key in pose:
                    toward = np.array(pose[key], dtype=float)
                else:                                            # as at rest, carried along by the limb's own line
                    from mathutils import Vector as V
                    then = self.head[c] - self.head[a]
                    toward = np.array(V(then).rotation_difference(V(way)).to_matrix()) @ self.bend[kind + s]
                toward = toward - way * (toward @ way)
                toward /= np.linalg.norm(toward)
                cosine = np.clip((upper ** 2 + far ** 2 - lower ** 2) / (2 * upper * far), -1.0, 1.0)
                middle = place[a] + way * upper * cosine + toward * upper * math.sqrt(max(0.0, 1.0 - cosine ** 2))
                end = place[a] + way * far
                rest_side, now_side = self.bend[kind + s], toward
                for bone, r0, r1, n0, n1 in ((a, self.head[a], self.head[b], place[a], middle), (b, self.head[b], self.head[c], middle, end)):
                    z0 = np.cross(self.head[c] - self.head[a], rest_side)
                    z1 = np.cross(way, now_side)
                    x0, x1 = (r1 - r0) / np.linalg.norm(r1 - r0), (n1 - n0) / np.linalg.norm(n1 - n0)
                    z0, z1 = z0 / np.linalg.norm(z0), z1 / np.linalg.norm(z1)
                    turn[bone] = np.stack([x1, np.cross(z1, x1), z1], 1) @ np.stack([x0, np.cross(z0, x0), z0], 1).T
                place[b], place[c] = middle, end
                if kind == "hand":                               # half of what the hand turns about the forearm, the forearm turns too
                    axis = (end - middle) / np.linalg.norm(end - middle)
                    more = over @ turn[b].T
                    vector = np.array([more[2, 1] - more[1, 2], more[0, 2] - more[2, 0], more[1, 0] - more[0, 1]])
                    angle = math.atan2(vector @ axis, np.trace(more) - axis @ more @ axis)
                    self.twist[s] = math.degrees(angle)                # how far the wrist is turned about the forearm: no hand does more than about 150, and past 180 it tips over
                    c_, s_ = math.cos(angle * 0.5), math.sin(angle * 0.5)
                    k = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
                    turn[b] = (np.eye(3) + s_ * k + (1 - c_) * k @ k) @ turn[b]
                turn[c] = over if kind == "hand" else over @ np.eye(3)
        for name in self.names:                                  # what hangs on a hand
            up = self.poser.parent[name]
            if up in ("hand.L", "hand.R"):
                turn[name], place[name] = turn[up].copy(), place[up] + turn[up] @ (self.head[name] - self.head[up])
        if tool is not None:
            end, way = np.asarray(tool[0], dtype=float), np.asarray(tool[1], dtype=float)
            turn["tool"], place["tool"] = self._lean(way, tool[3] if len(tool) > 3 else 0.0), end
        return {n: _matrix(t) for n, t in turn.items()}, {n: Vector(p) for n, p in place.items()}

    def where(self, pose, bone, spot, tool=None):
        """Where a place that belongs to a bone at rest is in a pose."""
        turn, place = self.solve(pose, tool if tool is not None else self.still_tool(pose))
        return np.array(place[bone]) + np.array(turn[bone]) @ (np.asarray(spot, dtype=float) - self.head[bone])

    def roll(self, pose, end, way, slid=0.0):
        """By how many degrees the tool must turn about itself, so that the left fist on it lies in line with the arm that holds it."""
        def bad(about):
            tool = (end, way, slid, about)
            turn, place = self.solve(pose, tool)
            arm, rest = np.array(place["hand.L"] - place["forearm.L"]), self.head["hand.L"] - self.head["forearm.L"]
            return -float((np.array(turn["hand.L"]) @ rest) @ arm / np.linalg.norm(arm) / np.linalg.norm(rest))
        return min(range(-180, 181, 5), key=lambda a: bad(a) + 0.0004 * abs(a))

    def _lean(self, way, about=0.0):
        """The turn that lays the tool from its place at rest along `way`, and `about` degrees round itself."""
        from mathutils import Matrix
        rest = np.array(self.poser.tail["tool"]) - self.head["tool"]
        made = np.array(Vector(rest).rotation_difference(Vector(way)).to_matrix())
        if about:
            made = np.array(Matrix.Rotation(math.radians(about), 3, Vector(way).normalized())) @ made
        return made

    def _held(self, tool):
        """Where the left hand goes with the tool: (its wrist, its turn)."""
        end, way, slid, about = (*tool, 0.0, 0.0)[:4]
        turn = self._lean(way, about)
        way = np.asarray(way, dtype=float) / np.linalg.norm(way)
        return np.asarray(end) + turn @ (self.head["hand.L"] - self.head["tool"]) + way * slid, turn

    def play(self, name, seconds, lines, tool=None, late=None, air=(0.0, 0.0, 0.0), after=None, before=None, extra=None):
        """`lines`: {"spine": [(second, (forward, out, twist)), ...]}: before its first key and after its last a line is at rest. `tool(second)`: see above.
        `extra(second)`: a pose laid over it."""
        import bpy  # noqa: F401
        loop, n = name.endswith("-loop"), round(seconds * kit.FPS) + 1
        rows, tools = [], []
        for f in range(n):
            now, row = f / kit.FPS, {}
            for key, keys in lines.items():
                zero = None if key.startswith(("elbow", "knee")) else ((self.hangs[key[-2:]], 0, 0) if key.startswith("with ") else (0.0, 0.0, 0.0))
                keys = [(float(s), v) for s, v in keys]
                if zero is not None and not loop:
                    keys = ([(0.0, zero)] if keys[0][0] > 0 else []) + keys + ([(seconds, zero)] if keys[-1][0] < seconds else [])
                if zero is None:                                 # a direction: from the rest's own and back to it
                    kind = ("hand" if key.startswith("elbow") else "foot") + key[-2:]
                    own = tuple(self.bend[kind] / np.linalg.norm(self.bend[kind]))
                    keys = [(s, tuple(np.asarray(v, dtype=float) / np.linalg.norm(v)) if v is not None else own) for s, v in keys]
                    keys = ([(0.0, own)] if keys[0][0] > 0 else []) + keys + ([(seconds, own)] if keys[-1][0] < seconds else [])
                row[key] = tuple(figure._eased([s for s, _v in keys], [v[i] for _s, v in keys], now - (late or {}).get(key, 0.0) * _bell(now, seconds), loop and len(keys) > 2) for i in range(3))
            for key, value in (extra(now) if extra else {}).items():
                row[key] = tuple(a + b for a, b in zip(row.get(key, (0.0, 0.0, 0.0)), value))
            rows.append(row)
            tools.append(tool(now) if tool else self.still_tool(row))
        solved = [self.solve(p, t) for p, t in zip(rows, tools)]
        for turn, place in solved:
            for side in (".L", ".R"):
                if "sleeve" + side in self.rig.data.bones:
                    turn["sleeve" + side] = _matrix(turn["chest"]).to_quaternion().slerp(_matrix(turn["arm" + side]).to_quaternion(), 0.5).to_matrix()
                    place["sleeve" + side] = place["arm" + side]
        for k, cloth in enumerate(self.hems):
            begin = self.shapes[after][k][1] if after else None
            end = self.shapes[before][k][0] if before else None
            self.shapes.setdefault(name, []).append(cloth.swing(self.poser, solved, loop, air, begin, end))
        action = figure._action(self.rig, name)
        for frame, (pose, (turn, place)) in enumerate(zip(rows, solved)):
            self.poser.write(turn, {"at": pose.get("at", (0.0, 0.0, 0.0))}, frame)
            if "tool" in turn:
                bone, up = self.rig.pose.bones["tool"], "hand.L"
                here = place[up] + turn[up] @ (self.poser.head["tool"] - self.poser.head[up])
                bone.location = (turn[up] @ self.poser.rest["tool"]).inverted() @ (place["tool"] - here)
                bone.keyframe_insert("location", frame=frame)
        self.poses[name], self.solved[name] = rows, solved
        return action

    def still_tool(self, _row):
        """The thing in the hand as it is at rest."""
        if "tool" not in self.head:
            return None
        return (self.head["tool"], np.array(self.poser.tail["tool"]) - self.head["tool"], 0.0, 0.0)


PLACE = (1.80, -2.15, -165.0)                                    # where the ally stands in the game's world, and how it is turned: beside the slate, nothing hides it, the lit gate behind it
SLATE = (2.817, -1.366, -115.0)                                  # the fourth stroke on the slate, and how the board is turned (assets.json, "tally_board")


def on_slate(low=1.26, high=1.74):
    """Where one stroke begins and ends, in the ally's own frame. Is the ally moved, only PLACE changes (and the hand's place in the clip `chalk`)."""
    a = math.radians(PLACE[2])
    x, y = SLATE[0] - PLACE[0], SLATE[1] - PLACE[1]
    spot = (math.cos(a) * x + math.sin(a) * y, -math.sin(a) * x + math.cos(a) * y)
    return np.array([*spot, high]), np.array([*spot, low])


def _slate_out():
    """The way the front of the slate looks, in the ally's own frame."""
    a = math.radians(SLATE[2] - PLACE[2])
    return np.array([math.sin(a), -math.cos(a), 0.0])


SLATE_OUT = _slate_out()


def swing(chalk, other, wrist, stroke, there, times=(0.0, 0.60, 0.62, 0.88, 0.90, 1.50), bow=0.45, lift=0.08, raised=0.03, slide=(0.0, 0.0), about=0.0):
    """tool(second) for Acts.play: a long thing that stands on the ground turns up to the slate, its end `chalk` draws one stroke, and it goes back the same way.
    chalk, other: its two ends at rest. wrist: the hand at rest. stroke: where the line begins and ends. there: where the hand is then. times: off, there, the stroke's
    begin and end, off, back. bow: so far it goes round the front of the board (metres), `lift` and `raised`: so much higher go its end and the hand on the way.
    slide: how far the hand may slip along it. It turns evenly: nowhere is an end of it as quick as a blow."""
    chalk, other, stroke, there = (np.asarray(x, dtype=float) for x in (chalk, other, stroke, there))
    axis = (other - chalk) / np.linalg.norm(other - chalk)
    rest = float((np.asarray(wrist) - chalk) @ axis)
    hand, off, reach, begin, end, leave, back = chalk + axis * rest, *times

    def even(now, a, b, p=0.28):                                 # speeds up, goes steadily, slows down
        x = float(np.clip((now - a) / (b - a), 0, 1))
        return (x * x / (2 * p) if x < p else (1 - p - (1 - x) ** 2 / (2 * p) if x > 1 - p else x - p / 2)) / (1 - p)

    def tool(now):
        if now <= off or now >= back:
            return chalk, other - chalk, 0.0, 0.0
        if begin <= now <= end:
            k = float(smooth(begin, end, now))
            tip, at, u = stroke[0] + (stroke[1] - stroke[0]) * k, there[0] + (there[1] - there[0]) * k, 1.0
        else:
            late = now > end
            u = 1 - even(now, leave, back) if late else even(now, off, reach)
            goal, to = stroke[int(late)], there[int(late)]
            one, two = -axis, (goal - to) / np.linalg.norm(goal - to)
            wide = np.arccos(np.clip(one @ two, -1, 1))
            way, far = (np.sin((1 - u) * wide) * one + np.sin(u * wide) * two) / np.sin(wide), rest + (np.linalg.norm(goal - to) - rest) * u
            at = hand + (to - hand) * u + np.array([0, 0, raised]) * np.sin(np.pi * u)
            tip = at + way * far + (SLATE_OUT * bow + (0, 0, lift)) * np.sin(np.pi * u)
            tip = at + (tip - at) / np.linalg.norm(tip - at) * far
        return tip, at - tip, float(np.clip(np.linalg.norm(at - tip) - rest, *slide)), about * u
    return tool


def _about(axis):
    from mathutils import Matrix
    angle = float(np.linalg.norm(axis))
    return np.array(Matrix.Rotation(math.radians(angle), 3, Vector(axis).normalized())) if angle > 1e-9 else np.eye(3)


def _matrix(a):
    from mathutils import Matrix
    return Matrix(np.asarray(a).tolist())


def _bell(now, seconds, ease=0.3):
    """A delay that is nothing at both ends, so that clips still join."""
    return float(smooth(0.0, ease, now) * smooth(0.0, ease, seconds - now))
