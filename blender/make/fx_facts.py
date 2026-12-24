"""fx_facts.py: writes out/fx/fx.json, what the game has to know about each effect, from what make/fx.py noted (work/fx/<name>.json) and the numbers below.

    python3 make/fx_facts.py
"""
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent.parent
OUT, WORK = HERE / "out" / "fx", HERE / "work" / "fx"

STONE = [1.0, 0.86, 0.68]       # the pier's stone (work/scanned), by its brightest part: dust of a stone is no whiter than the stone

READ = {
    "axes": "metres; x to the warden's right, looking to the far pier, y along the bridge to the far pier, z up. In Godot: (x, z, -y).",
    "thick": "one channel: the share of what lies behind that a spot hides, 0 to 255, straight (not multiplied into the light)",
    "light_a": "how much light reaches a spot from the picture's right (R), left (G), above (B)",
    "light_b": "from its below (R), from the front, the side of the eye (G), from behind (B)",
    "move": "how the smoke moves between two pictures: R to the right, G up, 128 is still, 255 is `move` metres a second; B how deep in the cloud its middle lies (0 front, 255 back). "
            "Only the high setting reads it: the shader slides picture k forward and picture k+1 back while it blends them",
    "mist": "0.0215, 0.0222, 0.0240 linear: MIST of tools/ink.py with half of its blue",
    "import": "all of them are data: no sRGB, no VRAM compression that mixes channels (Lossless, or BPTC), mipmaps on, repeat off (fog_noise: repeat on)",
    "second": "a picture's number is floor(second * fps * pace), left to right, top row first; effects that loop have no seam between the last and the first",
}

GAME = {
    "swirl": {
        "use": "a Diver has picked this section: over it for the 8 s before it lands",
        "stands": "overhead", "cards": [{"up": 4.40, "size": 1.0, "second": 0.0, "pace": 1.0, "turned": 0.0}, {"up": 4.05, "size": 0.60, "second": 2.7, "pace": 1.3, "turned": 2.0}],
        "bowl": 0.30, "heaves": 0.26, "heaves_at": 0.6,
        "shape": "metres a spot of the card lies over its middle: width * q * (bowl + heaves * (cos(a - heaves_at) + cos(2 a + 1) / 2)), q: (distance / width) squared, 0.32 at most, a: the angle in the card from its x to its y; so an arm hangs lower than its neighbour, and from the side one sees it go round",
        "white": 0.19, "even": 2.8, "reach": 1.4, "soft": 0.35,
        "turning": "the card itself turns by `turns` rounds a second times its `pace`, from +x to +y (clockwise for one who looks up at it); the pictures add what is torn off and drawn in",
        "comes": 1.0, "goes": 0.5, "low": {"cards": 1, "move": False, "texture": 1024},
        "everywhere": {"glow": 0.045},
    },
    "dust_fall": {
        "use": "a nest sobs in a pier: out of the joints, for as long as the nest is there",
        "stands": "upright", "cards": [{"second": 0.0, "pace": 1.0, "mirror": False}, {"second": 1.75, "pace": 1.08, "mirror": True, "much": 0.80}],
        "white": 0.16, "even": 0.8, "tint": STONE, "reach": 1.0, "soft": 0.05,
        "places": {"far pier": {"foot": [0.0, 29.89, 0.0], "high": 1.70, "at": [-0.68, 0.69], "sizes": [1.0, 0.86], "pace": 1.38, "faces": [0, -1, 0]}, "town's gate": {"foot": [0.0, -3.38, 0.0], "high": 3.35, "at": [-0.60, 0.85], "sizes": [1.0, 0.95], "pace": 1.0, "faces": [0, 1, 0]}},
        "pace_and_size": "a fall that is k times as high must play 1 / sqrt(k) times as fast: a stone falls as it falls",
        "sobs": {"amount": [0.38, 0.46, 0.55, 0.64, 0.74, 0.86, 1.0], "between": 0.55, "comes": 0.25, "goes": 1.6,
                 "words": "with each of the seven sobs `amount` jumps to this value within `comes` seconds and sinks to `between` times it within `goes` seconds"},
        "grains": {"many": 60, "size": 0.004, "from": "the upper edge of each card, shared out among them, `within` metres to each side", "within": 0.09, "speed": [0.0, -0.4], "falls": 9.81, "for": 0.9},
        "comes": 0.25, "goes": 1.6, "low": {"cards": 1, "move": False, "grains": 0, "texture": 1024}, "everywhere": {"glow": 0.10},
    },
    "dust_burst": {
        "use": "a nest bursts, a section breaks off, a trapdoor falls: once",
        "stands": "upright", "cards": [{"up": 0.0, "size": 1.0, "second": 0.0, "pace": 1.0}],
        "white": 0.70, "even": 1.0, "sharp": 1.0, "tint": STONE, "reach": 1.0, "soft": 0.05,
        "sizes": {"nest": 1.0, "slab": 0.8, "section": 1.5, "trapdoor": 1.2}, "under": {"nest": 1.2, "slab": 0.0, "section": 1.2, "trapdoor": 1.2}, "nearest": 0.42,
        "hole": {"at": ["section", "trapdoor"], "hem": 0.7, "falls": 1.7, "late": 0.5, "words": "where the floor itself goes: the lowest `hem` of the cloud is torn away, and it sinks after the wood, `falls` metres a second after about `late` seconds"},
        "comes": 0.0, "goes": 0.0, "low": {"cards": 1, "move": False, "texture": 1024},
        "words": "the window is drawn for an eye 1.6 m up and 2.6 m from the break. It stands upright and turns to the eye about the upright, its lower edge `under` * size metres under the spot that breaks (the floor, "
                 "or below the deck when the deck itself goes), and `before` * size metres nearer to the eye than that spot, but never more than `nearest` of the way to it. "
                 "The whole of it is over after pictures / fps seconds; a cloud k times as wide plays 1 / sqrt(k) times as fast. `sharp`: the six sides are weighed by |way| ^ sharp (2 for all the others): so the side of the lamp shows",
    },
    "smoke": {
        "use": "over the chimneys of the houses behind the gate; when a house goes dark its smoke goes too",
        "stands": "upright", "cards": [{"up": 0.0, "size": 1.0, "second": 0.0, "pace": 1.0}],
        "white": 0.20, "even": 2.2, "reach": 1.4, "soft": 0.30, "comes": 4.0, "goes": 6.0, "low": {"cards": 1, "move": False, "texture": 1024},
        "words": "`foot` is the middle of the chimney's mouth in the picture: put that spot there. Another `second` for each chimney",
    },
    "fog_card": {
        "use": "the weak card's fog, in place of the volume: banks beside and under the bridge, never nearer than 2 m to the eye",
        "stands": "to the eye", "banks": 4, "each": 8, "white": 0.12, "even": 1.1, "reach": 1.4, "soft": 0.8, "near": [2.0, 4.0],
        "words": "each row of the sheet is one bank with 8 pictures that lead into each other (loop inside the row); bank b, picture k: number 8 b + k",
        "drift": 0.25, "many": 10, "comes": 5.0, "goes": 5.0, "low": {"many": 6, "move": False, "texture": 1024},
    },
    "fog_noise": {
        "use": "the strong card's real fog: Godot's FogVolume with fx_fog.gdshader", "metres_a_tile": 7.0,
        "layers": "64 layers of 64 x 64 in 8 x 8, left to right, top row first; the layer is the height. Loads as a Texture3D (import as 3D, 8 x 8 slices) or as fx.gd does it",
        "drift": [0.22, 0.0, 0.07], "low": "not used: fog_card instead",
    },
}


CUES = {
    "words": "The setting \"Cues everywhere\", for players who cannot hear: each sign lights up faintly by itself, and lights nothing else. All light here is linear and without colour "
             "(0.93, 0.95, 1.0 times it): the dead's side of the palette, no warm light. Nothing goes up and down more often than three times a second.",
    "signs": {"swirl": "effects.swirl.everywhere", "falling dust": "effects.dust_fall.everywhere", "a rope that shakes": "thing", "planks that bow or rattle": "thing",
              "a footfall": "footfall", "the lantern that leans, shut": "halo"},
    "thing": {"shader": "cue_glow.gdshader", "how": "material_overlay on the thing itself, for as long as it is a sign", "glow": 0.16, "grain": 0.55, "wide": 2.0, "every": 3.0,
              "comes": 0.5, "goes": 0.8},
    "footfall": {"file": "footfall.png", "metres": [1.6, 0.8], "comes": 0.12, "goes": 0.80, "rolls": 0.16, "glow": 0.30, "even": [0.10, 0.50], "far": [6.0, 14.0],
                 "sizes": {"grappler": 1.0, "diver": 0.85, "hatchling": 0.6}, "strong": {"grappler": 1.0, "diver": 0.9, "hatchling": 0.8},
                 "words": "R how much a spot lights up, G how much later than the heel, times `rolls` seconds, B the ink of a real plank there. The picture lies along the plank and points where "
                          "the step goes. Left and right foot by turns, 12 cm beside the line of the walk. The weak card may lay the picture itself on the plank: R times B"},
    "seams": {"model": "lantern.glb, part seams", "glow": [0.8, 0.336, 0.08], "how": "unshaded, always there while the shutter is down, with the setting and without it; too fine to be made out from 3 m or more: `halo` does that"},
    "halo": {"shader": "cue_halo.gdshader", "glow": 0.16, "wide": 0.30, "moved": 0.13, "square": 0.70, "before": 0.12, "least": 1.5, "under": 0.22, "comes": 0.5, "goes": 0.8, "turns": 0.4,
             "words": "only with the setting, while a shut lantern leans toward a cry. `wide` metres across to a tenth of its light, its middle `moved` metres toward the cry, `under` metres under the ring the lantern hangs on; nearer than `least` metres to the eye it gets smaller. Pale like the other signs, though the seams are warm"},
}


def main():
    effects = {}
    for name, game in GAME.items():
        noted = WORK / (name + ".json")
        if not noted.exists():
            print("facts: %s is not made yet" % name)
            continue
        files = {w: "%s_%s.png" % (name, w) for w in ("thick", "light_a", "light_b", "move")} if name != "fog_noise" else {"volume": "fog_noise.png"}
        effects[name] = {"files": files, **json.loads(noted.read_text()), **game}
    whole = {"read": READ, "effects": effects, "cues_everywhere": CUES}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "fx.json").write_text(json.dumps(whole, indent=1) + "\n")
    print("facts: %s" % ", ".join(effects))


if __name__ == "__main__":
    main()
