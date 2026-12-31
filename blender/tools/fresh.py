"""Finds what the living scene (make/night.py, make/film.py) needs and does not have, or has from an older model, and makes it.

    uv run --no-project --with numpy --with pillow python tools/fresh.py              says what is missing or old, and does nothing
    ... tools/fresh.py do                                                              makes it. From nothing: 0.3 GB to download, about 50 Blenders, an hour or more
    ... tools/fresh.py do grappler plank_a                                             only these, old or not (after a change in tools/surface.py)
    uv run --no-project --with numpy --with pillow --with scipy python tools/fresh.py do skies      what make/weather.py needs on top: photographed skies, moon, bolt, sounds (0.5 GB)

Nothing of this lies in the repository, because it can all be had again: the real models and photographs of Poly Haven and others (work/bases/,
work/photos/), stand-ins (work/<name>.glb), sheets that repeat, models with their surface on (work/scanned/), and the same textures half as fine
(work/scanned/half/). Blender is called as "blender"; if yours is somewhere else, set BLENDER to its whole path. One model at a time takes up to
5 GB of memory; JOBS=2 dresses two at once.
"""
import concurrent.futures
import json
import os
import pathlib
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent.parent
OUT, WORK, DRESSED = HERE / "out", HERE / "work", HERE / "work" / os.environ.get("DRESSED", "scanned")
BASES = {  # the real things that are built on, and how fine their photographs are (tools/base.py)
    "2k": "cross_pein_hammer dead_quiver_trunk dead_tree_trunk dead_tree_trunk_02 dry_branches_medium_01 large_castle_door modular_wooden_pier wooden_axe_03 wooden_barrels_01 "
          "wooden_hammer_01 wooden_lantern_01",
    "1k": "crowbar_01 moon_rock_02 moon_rock_05 moon_rock_06 namaqualand_cliff_02 picke_dirty_01 rock_07 rusted_spade_01 spinning_wheel_01 "
          "wooden_axe wooden_bucket_01 wooden_bucket_02 wooden_crate_01 wooden_ladder wooden_stool_01",
    "": "xr_hand mourner_1958_66 mourner_1958_67 mourner_1940_128 mourner_1940_129 mourner_1946_82",
}
PIER = ["pier_deck", "pier_beam", "pier_pole", "pier_rope", "bridge_plank", "bridge_plank_side", "bridge_beam", "bridge_post", "bridge_rope"]      # what make/boards.py paints from the old pier
FLOOR = {"landing_slab": "make/landing.py", "tally_slate": "make/tally_board.py"}      # photographs that one model's own script makes from a real thing
CROWD = ["grappler_e", "grappler_f", "diver_e", "hatchling_e", "hatchling_f", "hatchling_g"]      # more of the dead in other clothes; they borrow the clips of the letter d
SCRIPTS = {  # what must be built here first, because the repository does not have it, or because its surface needs a file that only the script writes
    "make/hook.py": (["hook"], ["out/hook.glb", "work/bases/hook_iron/photographs.json", "work/bases/old_iron/photographs.json"]),
    "make/lantern_pole.py": (["lantern_pole_a", "lantern_pole_b", "lantern_pole_c"], ["out/lantern_pole_a.glb", "out/lantern_pole_b.glb", "out/lantern_pole_c.glb", "work/bases/dead_quiver_trunk_night/photographs.json"]),
    "make/real_hand.py": ([], ["work/real_hand.glb", "work/bases/coat_wool/photographs.json"]),
    "make/grappler_d.py": (["folds"], ["work/bases/grappler_d/folds.npz"]),
    "make/diver_d.py": (["folds"], ["work/bases/diver_d/folds.npz"]),
    "make/hatchling_d.py": (["folds"], ["work/bases/hatchling_d/folds.npz"]),
    "make/crowd.py": ([" / ".join(n + " folds" for n in CROWD)], ["work/bases/%s/folds.npz" % n for n in CROWD]),      # one figure a run; they stand on the three above
    "make/strike_head.py": (["photographs"], ["work/bases/strike_ash/photographs.json", "work/bases/strike_wool/photographs.json"]),      # the pale struck head and its red wool
    "make/trapdoor.py": (["tar"], ["work/bases/%s/photographs.json" % n for n in ("pier_tarred", "pier_limed", "rope_tarred")]),
    "make/look_bell.py": (["bronze", "oak", "sally"], ["work/bases/bell_%s/photographs.json" % n for n in ("bronze", "oak", "sally")]),
    "make/look_wedge.py": (["wood"], ["work/bases/split_wood/photographs.json"]),
    "make/look_arms.py": (["skin:c"], ["work/bases/arms_%s_c/photographs.json" % what for what in ("skin", "worn")]),
    "make/ally_c.py": (["ally", "/", "paint"], ["out/ally.glb", "work/bases/ally_worn_c/photographs.json"]),      # two runs: build, then paint
}
SHEETS = ["slate", "stone_dark", "stone_gate", "stone_landing", "town_dark", "town_roof", "town_wall", "wood_beam", "wood_board", "wood_deck"]
SHEETS += ["stone_break", "stone_path", "stone_pier", "town_shingle", "town_stone"]
MODELS = ["plank_a", "plank_b", "plank_c", "plank_d", "plank_e", "plank_f", "rail_post_a", "rail_post_b", "rail_rope", "gap_rope",
          "side_beam_a", "side_beam_b", "name_timber", "landing", "landing_things", "tally_board", "chalk_stroke_a", "chalk_stroke_b", "chalk_stroke_c", "gate_d",
          "lantern", "hammer", "hook", "hook_line", "lantern_pole_a", "lantern_pole_b", "lantern_pole_c", "real_hand", "grappler_d", "diver_d", "hatchling_d",
          "far_pier", "far_crest", "town_pier", "cliff_town_d", "cliff_far_d", "old_bridge", "ridge", "town", "town_yard_d", "yard_things",
          "trapdoor", "swing_beam", "practice_pin"]
MODELS += ["bell", "oil_flask", "wedge", "nest_crack", "nest_slab", "ally", "arms"]      # picked on 2026-12-24
MODELS += ["ribs", "beam_stub_a", "beam_stub_b", "section_break", "name_timber_1", *CROWD]      # built because they were missing, the night after
IDEAS = ["%s_%s" % (n, l) for n, letters in (("bell", "bc"), ("oil_flask", "ac"), ("nest_crack", "ab"), ("wedge", "ab"), ("ally", "ab"), ("arms", "ab")) for l in letters]      # the others that were drawn: only made when they are asked for by name
IDEA_SCRIPTS = {  # the same as SCRIPTS, for the ideas
    "make/look_arms.py": (["skin:a", "skin:b", "skin:c"], ["work/bases/arms_%s_%s/photographs.json" % (what, l) for l in "abc" for what in ("skin", "worn")]),
    **{"make/ally_%s.py" % l: (["ally_" + l, "/", "paint"], ["out/ally_%s.glb" % l, "work/bases/ally_worn_%s/photographs.json" % l]) for l in "ab"},
}


def source(name):
    """The model that a dressed one comes from: grappler_1 is the grappler with grain 1."""
    base = name[:-2] if name[-2:-1] == "_" and name[-1].isdigit() and not name.startswith("name_timber") else name
    return (WORK if any("work/%s.glb" % base in files for _words, files in SCRIPTS.values()) else OUT) / (base + ".glb")


def old(path, than=None):
    return not path.exists() or (than is not None and than.exists() and path.stat().st_mtime < than.stat().st_mtime)


def run(program, *words):
    done = subprocess.run([program, *words], capture_output=True, text=True)
    return done.stdout + done.stderr


def blender(script, *words):
    program = os.environ.get("BLENDER") or shutil.which("blender")
    if not program:
        sys.exit("fresh: no Blender found; set BLENDER to its whole path")
    return run(program, "--background", "--factory-startup", "--python-exit-code", "1", "--python", str(HERE / script), "--", *words)


def make(label, files, work, change=True):
    """Runs one step. What counts is whether its files are there and new: Blender sometimes falls over when all is saved already."""
    before = {f: f.stat().st_mtime if f.exists() else 0.0 for f in files}
    said = work()
    good = all(f.exists() and (f.stat().st_mtime > before[f] or not change) for f in files)
    print("fresh: %s: %s" % (label, "made" if good else "FAILED\n" + "\n".join(said.splitlines()[-12:])), flush=True)
    return good


def script(name):
    """Runs a script of make/ with its words; a "/" among them parts one run from the next."""
    return "".join(blender(name, *words.split()) for words in " ".join(SCRIPTS[name][0]).split(" / "))


def dress(name):
    """The surface of one model. The trapdoor has ten parts that move: it is dressed as one still thing and taken apart again (make/trapdoor.py)."""
    if name.startswith("arms"):                                                  # out/ holds them with their clips, and with those the painting takes more memory than there is:
        letter = name[-1] if name != "arms" else "c"                             # so built without, painted, built with again, and the finished ones get theirs last
        said = blender("make/look_arms.py", letter) + blender("tools/dress.py", name) + blender("make/look_arms.py", letter, "clips")
        return said + blender("make/look_arms.py", "clips:" + letter)            # new arms need a new patch for the ink: make/arm_ink.py patch, then fit
    if name == "gate_d":                                                         # its stone is toned to the lamp after every finish
        return blender("tools/dress.py", name) + blender("make/gate_real.py", "tone")
    if name == "section_break":                                                  # four thousand texels wide: it paints itself, with one photograph in memory at a time
        script = "make/section_break.py"
        return blender(script, "still") + blender(script, "paint") + run(sys.executable, str(HERE / "tools" / "half.py"), "section_break_a") + blender(script, "finished")
    if name.startswith("name_timber_"):                                          # a carved name (make/letters.py)
        return blender("make/letters.py", "finish", name[-1])
    if name != "trapdoor":
        return blender("tools/dress.py", name[:-2] + ":" + name[-1] if source(name).stem != name else name)
    script = str(HERE / "make" / "trapdoor.py")
    return run(sys.executable, script, "--", "still") + blender("tools/dress.py", "trapdoor_a") + run(sys.executable, script, "--", "finished")


def skies(act):
    """The skies are asked for by name, because only make/weather.py needs them and they are large."""
    sys.path.insert(0, str(HERE / "tools"))
    import skies as sky
    lost = [n for n in [*sky.PURE, *sky.OTHERS] if not any((WORK / where / n / "photographs.json").exists() for where in ("skies", "weather_sounds"))]
    plates = [WORK / "skies" / "plates" / (n + ".png") for n in ("moon_full_small", "moon_first_small", "moon_last_small", "bolt")]
    cut = [p for p in plates if not p.exists()]
    print("fresh: skies: %s" % (" ".join(lost + [p.stem for p in cut]) or "all there"))
    if not act:
        return True
    good = [make("the sky " + n, [WORK / (sky.OTHERS[n][0] if n in sky.OTHERS else "skies") / n / "photographs.json"], lambda n=n: run(sys.executable, str(HERE / "tools" / "skies.py"), "get", n)) for n in lost]
    if cut:
        good.append(make("moon and bolt", plates, lambda: run(sys.executable, str(HERE / "tools" / "plates.py"))))
    return all(good)


def main(words):
    if words[-1:] == ["skies"]:
        if words not in (["skies"], ["do", "skies"]):
            sys.exit("fresh: ask for the skies alone: fresh.py do skies")
        return skies(words[0] == "do")
    act, names = words[:1] == ["do"], [w.replace(":", "_") for w in words[1:]]
    unknown = [n for n in names if n not in MODELS + IDEAS]
    if any(n in IDEAS for n in names):
        SCRIPTS.update(IDEA_SCRIPTS)
    if unknown or (words and not act):
        sys.exit("fresh: I do not know: %s" % " ".join(unknown or words))
    sys.path.insert(0, str(HERE / "tools"))
    import half
    import photo
    photos = [p for p in photo.wanted() if not (WORK / "photos" / p / "colour.jpg").exists()]
    bases = [name + (":" + size if size else "") for size, all_ in BASES.items() for name in all_.split() if not (WORK / "bases" / name / "photographs.json").exists()]
    needed = set(names)                                                           # the models, and what their surfaces take from make/: scan_old_iron is work/bases/old_iron
    assets = json.loads((HERE / "assets.json").read_text())["assets"]
    for n in names:
        needed |= {m[5:] for m in (assets.get(n) or assets.get(n[:-2]) or {}).get("materials", []) if m.startswith("scan_") and not (m[-2] == n[-2] == "_" and m[-1] != n[-1])} | ({"old_iron"} if n.startswith("real_branch") else set())
    wood = [n for n in PIER if (not names or n in needed) and not (WORK / "bases" / n / "photographs.json").exists()]
    floor = [n for n in FLOOR if (not names or n in needed) and not (WORK / "bases" / n / "photographs.json").exists()]
    scripts = [s for s, (_words, files) in SCRIPTS.items() if any(old(HERE / f, HERE / s) for f in files if not names or {pathlib.Path(f).stem, pathlib.Path(f).parent.name} & needed)]
    sheets = [] if names else [s for s in SHEETS if old(DRESSED / ("sheet_%s_colour.jpg" % s))]
    made_new = [n for s in scripts for f in SCRIPTS[s][1] for n in (pathlib.Path(f).stem, pathlib.Path(f).parent.name)]      # work/real_hand.glb, work/bases/diver_d/folds.npz
    models = names or [n for n in MODELS if n in made_new or old(DRESSED / (n + ".glb"), source(n))]
    halves = lambda: [n for n in MODELS if not n.startswith(half.WHOLE) and (DRESSED / (n + "_colour.png")).exists()
                      and old(DRESSED / "half" / (n + "_colour.png"), DRESSED / (n + "_colour.png"))]
    for label, found in (("photographs", photos), ("real models", bases), ("the bridge's wood and rope", wood), ("the stone of the paving and of the slate", floor), ("scripts to run", scripts), ("sheets", sheets), ("models without their surface", models), ("textures to halve", halves())):
        print("fresh: %s: %s" % (label, " ".join(found) or "all there"))
    if not act:
        return True
    good = []
    if photos:
        good.append(make("photographs", [WORK / "photos" / p / "colour.jpg" for p in photos], lambda: run(sys.executable, str(HERE / "tools" / "photo.py"), "get")))
    if bases:
        good.append(make("real models", [WORK / "bases" / b.split(":")[0] / "photographs.json" for b in bases], lambda: run(sys.executable, str(HERE / "tools" / "base.py"), "get", *bases)))
    if wood:
        good.append(make("the bridge's wood and rope", [WORK / "bases" / n / "photographs.json" for n in wood], lambda: run(sys.executable, str(HERE / "make" / "boards.py"), "get")))
    good += [make(n, [WORK / "bases" / n / "photographs.json"], lambda n=n: run(sys.executable, str(HERE / FLOOR[n]), "get")) for n in floor]
    good += [make(s, [HERE / f for f in SCRIPTS[s][1]], lambda s=s: script(s), change=False) for s in scripts]
    DRESSED.mkdir(parents=True, exist_ok=True)
    if sheets:
        good.append(make("sheets", [DRESSED / ("sheet_%s_colour.jpg" % s) for s in sheets], lambda: run(sys.executable, str(HERE / "tools" / "sheet.py"), *sheets)))
    lost = [n for n in models if not source(n).exists()]
    for name in lost:
        print("fresh: %s: there is no %s" % (name, source(name).relative_to(HERE)))
    with concurrent.futures.ThreadPoolExecutor(int(os.environ.get("JOBS", "1"))) as pool:
        good += pool.map(lambda n: make(n, [DRESSED / (n + ".glb")], lambda: dress(n)), [n for n in models if n not in lost])
    for name in halves():
        for end in ("_colour.png", "_normal.png", "_rough.png"):
            half.halve(DRESSED / (name + end))
        print("fresh: %s: halved" % name)
    return all(good) and not lost


if __name__ == "__main__":
    sys.exit(0 if main(sys.argv[1:]) else 1)
