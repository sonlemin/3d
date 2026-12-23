"""Finds what the living scene (make/night.py, make/film.py) needs and does not have, or has from an older model, and makes it.

    uv run --no-project --with numpy --with pillow python tools/fresh.py              says what is missing or old, and does nothing
    ... tools/fresh.py do                                                              makes it. From nothing: about 40 Blenders, half an hour or more
    ... tools/fresh.py do grappler plank_a_1                                           only these, old or not (after a change in tools/surface.py)

Nothing of this lies in the repository, because it can all be made again: stand-ins (work/<name>.glb), sheets that repeat, models with their
surface on (work/dressed/), and the same textures half as fine (work/dressed/half/). Blender is called as "blender"; if yours is somewhere
else, set BLENDER to its whole path. One model at a time takes up to 3 GB of memory; JOBS=2 dresses two at once.
"""
import concurrent.futures
import os
import pathlib
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent.parent
OUT, WORK, DRESSED = HERE / "out", HERE / "work", HERE / "work" / "dressed"
STAND_INS = {"make/look_branches.py": ["branch_a", "branch_b", "branch_c"], "make/look_hand.py": ["warden_hand"]}
SHEETS = ["slate", "stone_dark", "stone_gate", "stone_landing", "town_dark", "town_roof", "town_wall", "wood_beam", "wood_board", "wood_deck"]
MODELS = ["plank_a_1", "plank_a_3", "plank_b_1", "plank_b_2", "plank_c_1", "plank_c_2", "rail_post_a", "rail_post_b", "rail_rope", "gap_rope",
          "side_beam_a", "side_beam_b", "name_timber", "landing", "tally_board", "chalk_stroke_a", "chalk_stroke_b", "chalk_stroke_c", "gate",
          "lantern_a", "hook_b", "hook_line", "branch_a", "branch_b", "branch_c", "warden_hand", "grappler", "diver", "hatchling",
          "far_pier", "town_pier", "cliff_town", "cliff_far", "old_bridge", "ridge", "town", "town_yard"]


def source(name):
    """The model that a dressed one comes from: plank_a_1 is plank_a with grain 1."""
    base = name[:-2] if name[-2:-1] == "_" and name[-1].isdigit() else name
    return (WORK if any(base in made for made in STAND_INS.values()) else OUT) / (base + ".glb")


def old(path, than=None):
    return not path.exists() or (than is not None and than.exists() and path.stat().st_mtime < than.stat().st_mtime)


def blender(script, *words):
    program = os.environ.get("BLENDER") or shutil.which("blender")
    if not program:
        sys.exit("fresh: no Blender found; set BLENDER to its whole path")
    done = subprocess.run([program, "--background", "--factory-startup", "--python-exit-code", "1", "--python", str(HERE / script), "--", *words],
                          capture_output=True, text=True)
    return done.stdout + done.stderr


def make(label, files, work):
    """Runs one step. What counts is whether its files are there and new: Blender sometimes falls over when all is saved already."""
    before = {f: f.stat().st_mtime if f.exists() else 0.0 for f in files}
    said = work()
    good = all(f.exists() and f.stat().st_mtime > before[f] for f in files)
    print("fresh: %s: %s" % (label, "made" if good else "FAILED\n" + "\n".join(said.splitlines()[-12:])), flush=True)
    return good


def main(words):
    act, names = words[:1] == ["do"], [w.replace(":", "_") for w in words[1:]]
    unknown = [n for n in names if n not in MODELS]
    if unknown or (words and not act):
        sys.exit("fresh: I do not know: %s" % " ".join(unknown or words))
    scripts = [s for s, made in STAND_INS.items() if any(old(WORK / (n + ".glb"), HERE / s) for n in made if not names or n in names)]
    sheets = [] if names else [s for s in SHEETS if old(DRESSED / ("sheet_%s_colour.jpg" % s))]
    made_new = [n for s in scripts for n in STAND_INS[s]]
    models = names or [n for n in MODELS if n in made_new or old(DRESSED / (n + ".glb"), source(n))]
    import half
    halves = lambda: [n for n in MODELS if not n.startswith(half.WHOLE) and (DRESSED / (n + "_colour.png")).exists()
                      and old(DRESSED / "half" / (n + "_colour.png"), DRESSED / (n + "_colour.png"))]
    for label, found in (("stand-ins", scripts), ("sheets", sheets), ("models without their surface", models), ("textures to halve", halves())):
        print("fresh: %s: %s" % (label, " ".join(found) or "all there"))
    if not act:
        return True
    good = [make(s, [WORK / (n + ".glb") for n in STAND_INS[s]], lambda s=s: blender(s)) for s in scripts]
    DRESSED.mkdir(parents=True, exist_ok=True)
    if sheets:
        run = lambda: subprocess.run([sys.executable, str(HERE / "tools" / "sheet.py"), *sheets], capture_output=True, text=True)
        good.append(make("sheets", [DRESSED / ("sheet_%s_colour.jpg" % s) for s in sheets], lambda: (lambda d: d.stdout + d.stderr)(run())))
    lost = [n for n in models if not source(n).exists()]
    for name in lost:
        print("fresh: %s: there is no %s" % (name, source(name).relative_to(HERE)))
    asked = lambda n: n[:-2] + ":" + n[-1] if source(n).stem != n else n
    with concurrent.futures.ThreadPoolExecutor(int(os.environ.get("JOBS", "1"))) as pool:
        good += pool.map(lambda n: make(n, [DRESSED / (n + ".glb")], lambda: blender("tools/dress.py", asked(n))), [n for n in models if n not in lost])
    for name in halves():
        for end in ("_colour.png", "_normal.png", "_rough.png"):
            half.halve(DRESSED / (name + end))
        print("fresh: %s: halved" % name)
    return all(good) and not lost


if __name__ == "__main__":
    sys.exit(0 if main(sys.argv[1:]) else 1)
