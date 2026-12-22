"""chalk_stroke, letters a to c: one stroke on the slate for one wave that is over.

    blender --background --factory-startup --python-exit-code 1 --python blender/make/chalk_stroke.py -- chalk_stroke_a

What it does in the game: the ally chalks one when the toll ends. Four stand upright, the fifth lies across them, turned
by 60 degrees and 1.3 times as long, then comes one more. They are counted from the landing (a stroke is 13 pixels wide
there) and from the middle of section 5 (3 pixels): so each is one upright without a gap, blunt at both ends.
How it came about: one hand and one flat stump of chalk, drawn down. Its edge is held askew, so a stroke begins, skips
and stops along the same slant; and it is worn hollow, so pressed it writes its whole width, and lightly held only its
two corners write. The hand comes in from the upper right, so every stroke leans the same way.

Local axes: front is -y, z up, x to the reader's right. The game sets the origin 1 cm before the slate: the stroke's back
lies 3 mm inside the slate, so that no two faces share a plane.
"""
import pathlib
import sys

import bmesh
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
import kit
import shape

SLATE, BACK = 0.010, 0.013  # metres: where the slate's front is, and the stroke's back
LEAN = 0.0025  # by so much the front's outline is smaller than the back's

# outline: (x, z) from the upper right corner over the left side down and up again. thick: how high the chalk lies on
# the slate at the upper and at the lower end; metres.
VARIANTS = {
    # pressed at once and hard, then let go: at the end only the two corners write, and the right one lifts first
    "chalk_stroke_a": {
        "outline": [(.028, .300), (-.022, .272), (-.0265, .236), (-.028, .128), (-.0215, .112), (-.027, .092), (-.030, -.040), (-.0305, -.190), (-.027, -.301), (-.013, -.293), (-.0125, -.200), (-.0105, -.084), (-.001, -.079),
                    (.0015, -.215), (.0125, -.209), (.0185, -.110), (.022, -.040), (.0255, .060), (.0195, .076), (.0265, .088), (.029, .200), (.0325, .262)],
        "thick": (.0132, .009),
    },
    # pressed at both ends; between them it slid: the hollow left the slate bare, then the right corner lifted too
    "chalk_stroke_b": {
        "outline": [(.030, .300), (-.019, .273), (-.0245, .238), (-.0255, .140), (-.0275, .020), (-.0225, .004), (-.028, -.016), (-.0295, -.150), (-.0285, -.250), (-.022, -.301), (.017, -.279), (.0215, -.240), (.0205, -.176), (.0145, -.164),
                    (.0215, -.146), (.0220, -.084), (-.0085, -.101), (-.0070, .098), (.0080, .107), (.0095, -.006), (.0220, .002), (.0250, .070), (.0280, .160), (.032, .250)],
        "thick": (.0128, .0128),
    },
    # begun too lightly with one corner, pressed more and more, one skip, and ground in where it stopped
    "chalk_stroke_c": {
        "outline": [(.020, .301), (-.006, .286), (-.0095, .200), (-.0225, .1925), (-.027, .110), (-.0205, .094), (-.0275, .078), (-.0285, .010), (-.032, -.150), (-.0335, -.262), (-.027, -.301), (.022, -.273), (.0275, -.246),
                    (.0265, -.170), (.0205, -.044), (-.008, -.060), (-.009, -.036), (.0215, -.018), (.0235, .090), (.0245, .200), (.0225, .262)],
        "thick": (.011, .0135),
    },
}


def smaller(points, by):
    """The outline drawn in by `by` metres on every side; a sharp corner goes in by at most twice as much."""
    points, out = [Vector(p) for p in points], []
    around = sum(p.x * q.y - q.x * p.y for p, q in zip(points, points[1:] + points[:1]))
    for k, p in enumerate(points):
        ways = [(p - points[k - 1]).normalized(), (points[(k + 1) % len(points)] - p).normalized()]
        one, two = (Vector((-w.y, w.x)) * (1 if around > 0 else -1) for w in ways)
        middle = (one + two).normalized()
        out.append(p + middle * min(by / max(middle.dot(one), .1), 2 * by))
    return out


def plate(outline, high, low):
    """The chalk as one flat piece with this outline, its edges leaning in. Not made with shape.solid: that folds the
    lids of an outline with notches (it cuts them into triangles before they have normals)."""
    made, count = bmesh.new(), len(outline)
    back = [made.verts.new((x, BACK, z)) for x, z in outline]
    front = [made.verts.new((x, SLATE - low - (high - low) * (z + .3) / .6, z)) for x, z in smaller(outline, LEAN)]
    for k in range(count):
        made.faces.new((back[k], front[k], front[k - 1], back[k - 1]))
    for lid in (back, front):
        for corners in tessellate_polygon([[Vector((v.co.x, v.co.z, 0)) for v in lid]]):
            made.faces.new([lid[k] for k in corners])
    return made


def build(name):
    about, collection = VARIANTS[name], kit.start(name)
    stroke = shape.put(collection, plate(about["outline"], *about["thick"]), name, "chalk")
    kit.unwrap(stroke, grain="z")
    return kit.finish(name)


if __name__ == "__main__":
    if "--" not in sys.argv:
        sys.argv.append("--")  # else kit.pictures draws in a second Blender
    words = sys.argv[sys.argv.index("--") + 1:]
    sys.exit(0 if all([build(word) for word in words or VARIANTS]) else 1)
