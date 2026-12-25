"""skies.py: what make/weather.py borrows from the real world: skies, the moon, a bolt of lightning, and sounds. All of it is free to use; none of it
lies in the repository.

    python3 tools/skies.py get                       all that is missing, into work/skies/<name>/ and work/weather_sounds/<name>/
    python3 tools/skies.py get kloppenheim_07        one
    then: uv run --no-project --with pillow --with numpy --with scipy python tools/plates.py        cuts moon and bolt out of their pictures

The skies are "pure skies" of Poly Haven (CC0): photographs of the whole sky, with their true brightness. The moon is the one that Claude Mellan
engraved in 1635 (The Metropolitan Museum of Art, CC0). The bolt was photographed for NOAA, and the sounds were recorded in the national parks of the
USA; works of the US government are in the public domain.
"""
import hashlib
import json
import pathlib
import sys
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent.parent
SKIES = HERE / "work" / "skies"
HEAD = {"User-Agent": "model-reference-fetcher/1.0"}
FINE = "4k"
PURE = {  # what each one is good for
    "belfast_sunset": "dusk: torn clouds lit from below, one bright strip",
    "kloppenheim_07": "a real cloudy night",
    "table_mountain_1": "high torn clouds round a bright disc: the moon's",
    "overcast_soil": "heavy rain clouds",
    "farm_field": "a storm that goes away: dark and light side by side",
    "kloppenheim_06": "dawn: the sun under a layer of clouds",
}
NPS = "https://www.nps.gov/nps-audiovideo/legacy/mp3/"
OTHERS = {  # name: (folder, its files, name, by, licence, page)
    "engraved": ("skies", {"moon_first.jpg": 393278, "moon_last.jpg": 359769, "moon_full.jpg": 393543}, "The Moon in its First Quarter, its Final Quarter, and Full Moon, 1635", "Claude Mellan", "CC0 1.0 (The Metropolitan Museum of Art)",
                 "https://www.metmuseum.org/art/collection/search/393278 , .../359769 , .../393543"),
    "bolt": ("skies", {"noaa.jpg": "https://commons.wikimedia.org/wiki/Special:FilePath/Multiple%20cloud-to-cloud%20and%20cloud-to-ground%20lightning%20strokes%20-%20NOAA.jpg"},
             "Multiple cloud-to-cloud and cloud-to-ground lightning strokes", "NOAA", "public domain", "https://commons.wikimedia.org/wiki/File:Multiple_cloud-to-cloud_and_cloud-to-ground_lightning_strokes_-_NOAA.jpg"),
    "thunder": ("weather_sounds", {"yell-Thunderandbirds140704.mp3": NPS + "imr/avElement/yell-Thunderandbirds140704.mp3"}, "Thunder and birds, Yellowstone", "National Park Service, Jennifer Jerrett", "public domain",
                "https://www.nps.gov/yell/learn/photosmultimedia/sounds-thunder.htm"),
    "thunder2": ("weather_sounds", {"nri-Thunder.mp3": NPS + "nri/avElement/nri-Thunder.mp3"}, "Thunder", "National Park Service, Natural Sounds and Night Skies Division", "public domain",
                 "https://www.nps.gov/subjects/sound/sounds-thunder.htm"),
    "dawn": ("weather_sounds", {"yell-YELLDawnChorus.mp3": NPS + "imr/avElement/yell-YELLDawnChorus.mp3"}, "Dawn chorus, Yellowstone", "National Park Service, Jennifer Jerrett", "public domain",
             "https://www.nps.gov/yell/learn/photosmultimedia/sounds-dawnchorus.htm"),
}


def take(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=HEAD), timeout=300).read()


def get(name):
    home = SKIES / name
    if name in OTHERS:
        folder, files, title, by, licence, page = OTHERS[name]
        home = HERE / "work" / folder / name
        home.mkdir(parents=True, exist_ok=True)
        for file, url in files.items():
            if not (home / file).exists():
                if isinstance(url, int):                          # an object of the museum: it says itself where its picture lies
                    url = json.loads(take("https://collectionapi.metmuseum.org/public/collection/v1/objects/%d" % url))["primaryImage"]
                (home / file).write_bytes(take(url))
        about = {"name": title, "by": by, "licence": licence, "page": page}
    else:
        file = home / (name + ".exr")
        if not file.exists():
            there = json.loads(take("https://api.polyhaven.com/files/%s_puresky" % name))["hdri"][FINE]["exr"]
            data = take(there["url"])
            if hashlib.md5(data).hexdigest() != there["md5"]:
                raise ValueError(name + ": what came is not what was sent")
            home.mkdir(parents=True, exist_ok=True)
            file.write_bytes(data)
        info = json.loads(take("https://api.polyhaven.com/info/%s_puresky" % name))
        about = {"name": info["name"], "by": ", ".join(info["authors"]), "licence": "CC0 1.0", "page": "https://polyhaven.com/a/%s_puresky" % name}
    (home / "photographs.json").write_text(json.dumps(about, indent=1))
    print("%-18s %5.1f MB  %s" % (name, sum(f.stat().st_size for f in home.iterdir()) / 1e6, about["by"]), flush=True)


if __name__ == "__main__":
    if sys.argv[1:2] != ["get"]:
        sys.exit(__doc__)
    for name in sys.argv[2:] or [*PURE, *OTHERS]:
        get(name)
