"""The Grappler built on real things, able to move: coat and sleeves of the mourner 1940.129, the hood of 1958.66 (Cleveland Museum of Art, CC0), hands and
legs of MakeHuman's base body (CC0). Its bones and its eight clips are those of make/grappler.py.

    blender --background --factory-startup --python-exit-code 1 --python <folder>/make/grappler_d.py -- grappler_d
    ... -- grappler_d walk-loop haul     draws only the strips of these clips        ... -- quick     body and weights only, for tools/try_clip.py

Its rest pose is the statue's own, bent forward 41 degrees, but with straight legs side by side and the arms 26 degrees out, so that the sleeves hang free.
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "make")]
import clay
import drapery
import farewell
import figure
import grappler as first
import kit
import mourners
import moves
import numpy as np
import robed
from clay import Piece, smooth
from dead_body import made

NAME = "grappler_d"
UP, SIZE = 0.14, 4.0                                             # how far the statue's body is lifted, so that it has whole legs; metres of ours for one of the statue
JOINTS = {
    "hips": (0, .150, .845), "waist": (0, .125, .985), "chest": (0, -.010, 1.165), "neck": (0, -.165, 1.340), "crown": (0, -.415, 1.210),
    "shoulder": (.245, -.100, 1.215), "elbow": (.3935, -.0805, .927), "wrist": (.5275, -.117, .644), "knuckles": (.580, -.135, .530), "fingers": (.628, -.157, .408),
    "hip": (.105, .125, .835), "knee": (.115, .102, .450), "ankle": (.118, .115, .075), "toes": (.135, -.075, .0)}
THICK = {"hips": .20, "spine": .19, "chest": .19, "head": .13, "arm": .10, "forearm": .09}
SKIRT = moves.Hems([(.84, (.000, .179), (.186, .235)), (.66, (-.008, .211), (.237, .197)), (.48, (-.004, .208), (.262, .197))], count=6, first=300.0, stiff=1.0)      # a chain before each leg; `-- measure` says where the cloth is
MOUTH = 0.185                                                    # the sleeve's mouth lies that far past the elbow


def _spot(column, row):
    """A place on the picture of the unrolled statue (probe: 4 dots for a degree, 960 rows from 0.10 to 0.345 m) as (direction, height)."""
    return column / 4 - 180, 0.345 - row / 960 * 0.245


def cloth():
    """The coat of 1940.129 without what the statue holds before it: its two arms with hands and book, and the board on its back, are covered with folds of
    1940.128 and 1958.67. The edges of the areas run along the statue's own folds."""
    own, back, front = (drapery.unroll(clay.statue(n)) for n in ("1940_129", "1940_128", "1958_67"))
    low = 0.080
    panel = drapery.area([_spot(1165, 95), _spot(1500, 112), _spot(1520, 180), _spot(1510, 330), _spot(1470, 500), _spot(1455, 590), (183, low), (138.75, low),
                          _spot(1290, 700), _spot(1290, 480), _spot(1285, 350), _spot(1240, 180)])
    left = drapery.area([_spot(945, 142), _spot(1085, 145), _spot(1100, 200), _spot(1125, 360), _spot(1152, 540), _spot(1166, 640), _spot(1166, 760), _spot(1152, 900), (107, low), (51.25, low),
                         _spot(935, 940), _spot(960, 790), _spot(950, 700), _spot(925, 560), _spot(920, 340)])
    right = drapery.area([_spot(240, 150), _spot(330, 142), _spot(335, 250), _spot(400, 400), _spot(495, 540), _spot(500, 624), _spot(450, 642), _spot(470, 760), _spot(490, 860), _spot(510, 950), (-50.5, low), (-142.5, low),
                          _spot(160, 780), _spot(185, 600), _spot(205, 480), _spot(225, 380)])
    return drapery.mend(clay.statue("1940_129"), own, [
        (panel, back, lambda angle, z: (angle, z), dict(strength=1.25)),
        (left, back, lambda angle, z: (-angle - 62, z), dict(strength=1.25)),
        (right, front, lambda angle, z: (angle + 100, 0.066 + 0.75 * (z - low)), dict(strength=1.25))])[0]


def coat():
    """(the coat with hood and neck as one skin, the hood alone, the coat alone, spots in the hood's opening, the neck)"""
    body = cloth()
    body.cut((0, 0, 0.350), (0, 0, 1), deep=0.006).largest()
    x, y, z = body.v.T
    slim = 1.0 - 0.27 * smooth(0.12, 0.17, z) * (1 - smooth(0.300, 0.322, z))
    body.v[:, 0] = x * slim                                      # it is as wide as the statue's arms were; ours hang beside it
    drapery.hem(body, 0.108).largest()
    mourners.rags(body, 0.108, 0.175, 0.038)
    neck = Piece([[0.004, 0.014, 0.338]], np.zeros((0, 3), dtype=int))
    for p in (body, neck):
        p.bend("X", 41, 0.125, 0.235, (0, 0.004, 0.170)).move(0, 0.0555, 0).grow(SIZE).move(-.018, 0, UP)
    robed.room(body, JOINTS)
    hood, dark, lips = mourners.deep_hood(), mourners.dark_neck(), mourners.mouth()
    low = 1.0 - 0.40 * smooth(0.010, -0.004, hood.v[:, 2])        # its cut edge stays inside the collar
    hood.v[:, 0], hood.v[:, 1] = hood.v[:, 0] * low, hood.v[:, 1] * low
    for p in (hood, dark, lips):
        p.grow(1.16, 1.02, 1.12).grow(SIZE).turn("X", 20).turn("Z", 4).move(*neck.v[0])
    lean = np.array([0.0, -np.sin(np.radians(20.0)), np.cos(np.radians(20.0))])
    behind = robed.nape(neck.v[0], lean, (.245, .205, .175, .150, .125, .100, .080, .060, .040, .000, -.040), (.046, .050, .051, .055, .061, .071, .086, .102, .117, .142, .148))
    rear = np.array([0.0, np.cos(np.radians(20.0)), np.sin(np.radians(20.0))])
    fill = [clay.egg(neck.v[0] + lean * h + rear * b + (.011, 0, 0), size, "dead_cloth") for h, b, size in ((.140, .064, (.009, .014, .034)), (.088, .098, (.009, .012, .014)))]
    return clay.one_skin(body, hood, dark, behind, *fill), clay.one_skin(hood, behind), body, lips, neck.v[0]


def open_sleeve(inner=0.50):
    """mourners.sleeve() with a mouth one can look into: the cloth has an edge there, and it is torn."""
    p = clay.statue("1940_129")
    cloth = dict(close="dead_cloth")
    p.cut((0.0625, 0, 0), (-1, 0, 0), **cloth).cut((0, 0.0225, 0), (0, 1, 0), **cloth).cut((0, 0, 0.312), (0, 0, 1), **cloth).cut((0, 0, 0.2065), (0, 0, -1), **cloth).largest()
    p.move(-0.0635, 0.010, -0.306)
    other = p.copy().mirror().grow(inner, 0.93, 1.05).move(0.0006, 0.0035, 0.0010)
    both = clay.outside(clay.one_skin(p, other).move(-0.0110, 0, 0), 0.0011)
    behind = smooth(0.021, 0.028, both.v[:, 1])                  # the statue shows no back of the sleeve: there it is cut flat, so it gets soft folds of its own
    clay.ease(both, 25, behind)
    way = both.v[:, 0] * 250.0 + 55.0 * both.v[:, 2] + 1.6 * np.sin(both.v[:, 0] * 120.0 + 1.0) + 0.9 * np.sin(both.v[:, 2] * 45.0)
    both.v[:, 1] += behind * (0.0036 + 0.0016 * np.sin(both.v[:, 0] * 90.0 + 2.0)) * (1.0 - 1.7 * np.abs(np.sin(0.5 * way)) ** 0.8)
    drapery.hem(both, -0.0950, wall=0.0022, deep=0.020).largest()
    mourners.rags(both, -0.0950, -0.070, 0.010, seed=2.0)
    t = np.clip((both.v[:, 2] + 0.042) / 0.050, 0.0, 1.0)
    both.v[:, :2] *= np.sqrt(1.0 - 0.95 * t ** 2)[:, None]
    return both


def arm():
    """The left sleeve and the left hand, the arm 26 degrees out."""
    s, w = np.array(JOINTS["shoulder"]), np.array(JOINTS["wrist"])
    way, fore = (w - s) / np.linalg.norm(w - s), w - np.array(JOINTS["elbow"])
    sleeve = open_sleeve().grow(SIZE * 1.05, SIZE * 0.95, SIZE * 1.28).turn("Z", 6)
    clay.aim(sleeve, way, (-1.0, 0.0, 0.0)).move(*(s + (0.0, 0.0, 0.035)))
    paw = clay.hand(curl=(12, 20, 16), thumb=(8, 16, 14), long=1.26, thin=0.88, spread=3.0, arm=0.92).grow(1.30)
    clay.aim(paw, fore / np.linalg.norm(fore), (-.92, 0.0, -.39)).move(*w)
    return sleeve, paw


def leg():
    p = clay.leg(above=0.36, lean=0.0)
    thin = 1.0 - 0.34 * smooth(0.50, 0.72, p.v[:, 2])            # under the coat nobody sees how thin a thigh is, but everybody one that comes through
    p.v[:, 0], p.v[:, 1] = p.v[:, 0] * thin, p.v[:, 1] * thin + 0.012 * (1.0 - thin) / 0.34
    return p.turn("Z", 6).move(JOINTS["ankle"][0], JOINTS["ankle"][1], 0.0)


def build():
    whole, hood, body, _lips, neck = coat()
    if "measure" in sys.argv:
        for ring in robed.rings(whole, (.90, .84, .75, .66, .58, .50, .46), 1.0):
            print("ring", ring)
        for z in (.9, 1.0, 1.1, 1.2, 1.3, 1.4):
            q = whole.v[np.abs(whole.v[:, 2] - z) < .012]
            print("at", z, q.min(0).round(3), q.max(0).round(3))
        print("neck", neck.round(3), "low", whole.v.min(0).round(3), "high", whole.v.max(0).round(3))
        sys.exit(0)
    w = robed.Robed(NAME, JOINTS, THICK, SKIRT, more=robed.cuffs(JOINTS, MOUTH))
    lean = np.array([0.0, -np.sin(np.radians(20.0)), np.cos(np.radians(20.0))])

    def hang(points, names, weight, few):
        """The hood goes with the head, all of it above the collar; the coat's shoulders go a little with the arms."""
        own = robed.nearest(points, hood, body) == 0
        share = own * smooth(-0.03, 0.07, (points - neck) @ lean)
        names, weight = robed.thighs(weight, names, points, JOINTS, .90, most=0.85)
        for side, flip in ((".L", 1.0), (".R", -1.0)):
            weight = robed.limb(weight, names, points, np.array(JOINTS["shoulder"]) * (flip, 1, 1), "arm" + side, 0.22, 0.55, up=(0.3 * flip, 0, 1.0))
        names = names + ["head"]
        weight = np.concatenate([weight * (1.0 - share)[:, None], share[:, None]], 1)
        return names, weight

    def bends(v):
        """Round the neck."""
        return 1.0 - smooth(0.10, 0.24, np.linalg.norm(v - neck, axis=1))

    def pale(v):
        z, cloud = v[:, 2] / 1.74, mourners.noise(v, 0.16, 3)
        return 0.5 + 0.20 * smooth(0.62, 0.92, z + 0.2 * (cloud - 0.5)) - 0.16 * (1 - smooth(0.36, 0.64, z + 0.2 * (cloud - 0.5)))

    w.shell(whole, 3480, voxel=0.0065, fine=lambda v: smooth(1.00, 1.30, v[:, 2]) * (1.0 - 0.6 * smooth(0.0, 0.25, v[:, 1])), hems=True, hang=hang, pale=pale, rounds=bends)
    sleeve, paw = arm()
    shin = leg()
    for side in (".L", ".R"):
        w.shell(sleeve, 725, voxel=0.0065, bones=("arm" + side, "forearm" + side), soft=0.05, pale=pale, hang=robed.in_cuff(JOINTS, side, MOUTH))
        w.shell(paw, 610, bones=("forearm" + side, "hand" + side, "fingers" + side), soft=0.012, rounds=1)
        w.shell(shin, 410, bones=("thigh" + side, "shin" + side, "foot" + side), soft=0.03, rounds=1, dim=lambda v: smooth(0.57, 0.66, v[:, 2]))
        sleeve, paw, shin = (p.copy().mirror() for p in (sleeve, paw, shin))
        sleeve.v[:, 0] += 0.045 * smooth(0.98, 1.24, sleeve.v[:, 2])     # the statue's right shoulder is the narrower one: its sleeve goes in further
    return w


class Climbs(robed.Moves):
    """The first model's climb, for a thicker hand with hanging fingers and a longer foot: on the planks the palms lie higher, the fingers open, the toes of
    the foot that kneels come up, and each hand is lifted off before it swings away."""

    def hand(self, side, spot, point, back, deep=0.10, off=0.035):
        on = abs(spot[2] - .012) < 1e-6                          # grappler.on_deck()
        return super().hand(side, (spot[0], spot[1], spot[2] + .009 * on), point, back, deep, off)

    def play(self, name, seconds, lines, **more):
        if name == "haul":
            for s in (".L", ".R"):
                lines["fingers" + s] = [(t, (a, b + 7 * (b in (4, 14)), c)) for t, (a, b, c) in lines["fingers" + s]]
                t, spot = [k for k in lines["pin hand" + s] if k[1] is not None][-1]
                lines["pin hand" + s].insert(-1, (t + .19, (spot[0], spot[1] + .015, spot[2] + .075)))
            lines["face foot.L"] = [(t, (a + 17 * (4.5 < t < 5.5), b, c)) for t, (a, b, c) in lines["face foot.L"]]
        return super().play(name, seconds, lines, **more)


def clips(rig, only=()):
    figure.like(rig, first.JOINTS)
    return made(Climbs(rig, SKIRT), {**first.CLIPS, **farewell.GRAPPLER}, only)


if __name__ == "__main__":
    robed.main(NAME, build, clips)
