"""refs.py: real pictures to build after. Downloads many of them, lays them out on numbered sheets, and puts six-sided sheets side by side.

    uv run --no-project --with pillow python tools/refs.py get hook "grappling hook" "grapnel iron" "bale hook"
              up to 260 pictures into work/refs/hook/001.jpg ..., and index.json: from where each one is, by which search, with which licence
    ... tools/refs.py sheet hook                       all of them on numbered sheets: work/refs/hook_1.jpg ... Look at these first, then open the ten best
    ... tools/refs.py pair <out.jpg> "Real: a grapnel=<sheet.png>" "Ours=<sheet.png>"       sheets of tools/six.py side by side, with the names of the sides
    ... tools/refs.py pair <out.jpg> "Real ones=photos:hook/033,037,045,032,055,059" "Ours=<sheet.png>"       the same with six of the downloaded pictures

Only CC0 and public domain, from Wikimedia Commons, Openverse, the Met in New York and the Cleveland Museum of Art, through the doors they
keep open for programs. The pictures are for looking: they stay in work/, which is not in the repository. What goes into a model comes
from tools/base.py and tools/photo.py and gets a line in CREDITS.md.

What the first 1,100 pictures taught: search for the thing and its material or its trade ("shingling hatchet", "forged grapnel"), four to
eight searches for each subject; expect that half of what comes is something else. Commons answers slowly and refuses who asks too fast.
"""
import concurrent.futures
import hashlib
import io
import json
import pathlib
import re
import sys
import time
import urllib.parse
import urllib.request

from PIL import Image, ImageDraw, ImageFont, ImageOps

Image.MAX_IMAGE_PIXELS = 80_000_000
HERE = pathlib.Path(__file__).resolve().parent.parent / "work" / "refs"
HEAD = {"User-Agent": "model-reference-fetcher/1.0 (one-time picture search)"}


def get(url, raw=False, tries=3):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=HEAD), timeout=45) as answer:
                data = answer.read(30_000_000)
            return data if raw else json.loads(data)
        except Exception:                                       # a source that is busy is asked again, then left out
            if k == tries - 1:
                return None
            time.sleep(2 + 4 * k)


def commons(words):
    found = get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({
        "action": "query", "format": "json", "generator": "search", "gsrsearch": "filetype:bitmap " + words, "gsrnamespace": 6, "gsrlimit": 40, "prop": "imageinfo",
        "iiprop": "url|extmetadata|size", "iiurlwidth": 1280, "iiextmetadatafilter": "LicenseShortName"})) or {}
    for page in sorted((found.get("query", {}).get("pages") or {}).values(), key=lambda p: p.get("index", 99)):
        image = (page.get("imageinfo") or [{}])[0]
        licence = image.get("extmetadata", {}).get("LicenseShortName", {}).get("value", "")
        if re.search(r"\bcc0\b|public domain|\bpd\b|no restrictions", licence, re.I) and image.get("width", 0) >= 600:
            yield image.get("thumburl") or image["url"], page["title"][5:90], image.get("descriptionurl"), licence, "commons"


def openverse(words):
    for one in (get("https://api.openverse.org/v1/images/?" + urllib.parse.urlencode({"title": words, "license": "cc0,pdm", "page_size": 20})) or {}).get("results", []):
        if (one.get("width") or 0) >= 500:
            yield one["url"], (one.get("title") or "")[:90], one.get("foreign_landing_url"), one["license"], "openverse " + one.get("source", "")


def met(words):
    there = "https://collectionapi.metmuseum.org/public/collection/"
    for number in ((get(there + "v1.1/search?" + urllib.parse.urlencode({"hasImages": "true", "q": words})) or {}).get("objectIDs") or [])[:7]:
        one = get(there + "v1/objects/%d" % number, tries=1) or {}
        if one.get("isPublicDomain"):
            more = [a.replace("/original/", "/web-large/") for a in (one.get("additionalImages") or [])[:3]]
            for url in filter(None, [one.get("primaryImageSmall"), *more]):             # museums show a thing from several sides
                yield url, (one.get("title") or "")[:90], one.get("objectURL"), "CC0", "the Met"


def cleveland(words):
    for one in (get("https://openaccess-api.clevelandart.org/api/artworks/?" + urllib.parse.urlencode({"q": words, "has_image": 1, "cc0": 1, "limit": 8})) or {}).get("data", []):
        for image in [one.get("images")] + (one.get("alternate_images") or [])[:3]:
            url = ((image or {}).get("web") or {}).get("url")
            if url:
                yield url, (one.get("title") or "")[:90], one.get("url"), "CC0", "Cleveland Museum of Art"


def fetch(subject, searches):
    folder, found, seen = HERE / subject, [], set()
    folder.mkdir(parents=True, exist_ok=True)
    for words in searches:
        for source in (commons, openverse, met, cleveland):
            for url, *about in source(words):
                if url not in seen:
                    seen.add(url)
                    found.append((words, url, *about))
    index, marks = [], set()

    def take(row):
        try:
            image = Image.open(io.BytesIO(get(row[1], raw=True, tries=2))).convert("RGB")
        except Exception:                                       # not a picture, or gone
            return None
        image.thumbnail((1200, 1200), Image.LANCZOS)
        return row, image
    with concurrent.futures.ThreadPoolExecutor(5) as pool:
        for row, image in filter(None, pool.map(take, found[:260])):
            mark = hashlib.md5(image.resize((12, 12)).convert("L").tobytes()).hexdigest()
            if mark in marks:                                   # the same picture from two sources
                continue
            marks.add(mark)
            name = "%03d.jpg" % (len(index) + 1)
            image.save(folder / name, quality=88)
            index.append(dict(zip(("file", "search", "title", "page", "licence", "from"), (name, row[0], *row[2:]))))
    (folder / "index.json").write_text(json.dumps(index, indent=1, ensure_ascii=False), encoding="utf-8")
    print("refs: %s: %d found, %d kept in %s" % (subject, len(found), len(index), folder))


def sheet(subject, wide=250, tall=210, across=9, down=7):
    files = sorted((HERE / subject).glob("*.jpg"))
    for start in range(0, len(files), across * down):
        part = files[start:start + across * down]
        page = Image.new("RGB", (wide * across, tall * -(-len(part) // across)), (24, 24, 28))
        pen = ImageDraw.Draw(page)
        for k, file in enumerate(part):
            image = Image.open(file).convert("RGB")
            image.thumbnail((wide - 4, tall - 4))
            x, y = k % across * wide, k // across * tall
            page.paste(image, (x + (wide - image.width) // 2, y + (tall - image.height) // 2))
            pen.rectangle((x + 2, y + 2, x + 40, y + 24), fill=(0, 0, 0))
            pen.text((x + 4, y + 2), file.stem, fill=(255, 230, 90), font=ImageFont.load_default(size=20))
        out = HERE / ("%s_%d.jpg" % (subject, start // (across * down) + 1))
        page.save(out, quality=82)
        print("refs: %s, %d pictures" % (out, len(part)))


def photos(word, side=400):
    """Six (or three) downloaded pictures in the places of the six sides: "hook/033,037,045,032,055,059"."""
    subject, numbers = word.split("/")
    names = numbers.split(",")
    page = Image.new("RGB", (3 * side, -(-len(names) // 3) * side), (24, 26, 30))
    for k, name in enumerate(names):
        page.paste(ImageOps.fit(Image.open(HERE / subject / (name + ".jpg")).convert("RGB"), (side - 2, side - 2), Image.LANCZOS), (k % 3 * side + 1, k // 3 * side + 1))
    return page


def pair(out, *named):
    tiles = []
    for word in named:
        title, file = word.split("=", 1)
        drawn = photos(file[7:]) if file.startswith("photos:") else Image.open(file).convert("RGB")
        wide, tall = drawn.size
        tile = Image.new("RGB", (wide, tall + 44), (24, 26, 30))
        tile.paste(drawn, (0, 44))
        pen = ImageDraw.Draw(tile)
        pen.text((12, 8), title, font=ImageFont.load_default(size=24), fill=(255, 220, 150))
        for k, side in enumerate(() if file.startswith("photos:") else ("front", "right", "back", "left", "top", "bottom")):
            pen.text((k % 3 * wide // 3 + 10, 44 + k // 3 * tall // 2 + 8), side, font=ImageFont.load_default(size=17), fill=(235, 235, 235))
        tiles.append(tile)
    across = 2 if len(tiles) > 1 else 1
    wide, tall = tiles[0].size
    page = Image.new("RGB", (across * (wide + 10) - 10, -(-len(tiles) // across) * (tall + 10) - 10), (70, 74, 80))
    for k, tile in enumerate(tiles):
        page.paste(tile, (k % across * (wide + 10), k // across * (tall + 10)))
    page.save(out, quality=90)
    print("refs: %s, %d x %d" % (out, *page.size))


if __name__ == "__main__":
    what, *rest = sys.argv[1:] or [""]
    if what == "get" and len(rest) > 1:
        fetch(rest[0], rest[1:])
    elif what == "sheet" and rest:
        [sheet(subject) for subject in rest]
    elif what == "pair" and len(rest) > 1:
        pair(*rest)
    else:
        sys.exit(__doc__)
