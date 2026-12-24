"""store_files.py: from the big pictures of make/store.py to the files a shop page and the engine ask for, in store/.

    uv run -q --no-project --with pillow python tools/store_files.py ["The name of the game"]

icon.png (512), icon.ico (16 to 256, for a Windows program), cover.jpg (630 x 500, what itch.io asks for), cover_large.jpg (twice as large), cover_name.jpg
(with the name on it), banner.jpg. The letters are those of the game: Cormorant Garamond (SIL Open Font License), game/fonts/.
"""
import pathlib
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = pathlib.Path(__file__).resolve().parent.parent
FROM, TO = HERE / "work" / "store", HERE / "store"
NAME = "The Mourning Watch"                                      # a working title: say another one, and the cover is written again
WARM = (221, 214, 200)                                           # `ink-bright` of the game's screens


def font(size):
    told = HERE / "work" / "font.txt"                            # where the game's font is, if this pack does not stand beside the game
    file = pathlib.Path(told.read_text().strip()) if told.exists() else HERE.parent / "game" / "fonts" / "cormorant_garamond.ttf"
    letters = ImageFont.truetype(str(file), size)
    try:
        letters.set_variation_by_axes([600])
    except OSError:
        pass
    return letters


def named(picture, name):
    """The name stands high up in the dark, with a soft black shade behind it, so that no roof cuts through a letter."""
    wide, high = picture.size
    size = round(high * 0.125)
    while font(size).getlength(name) > wide * 0.84:
        size -= 2
    letters = font(size)
    at = (wide / 2, high * 0.125)
    shade = Image.new("L", picture.size, 0)
    ImageDraw.Draw(shade).text(at, name, fill=255, font=letters, anchor="mm", stroke_width=round(size * 0.10))
    shade = shade.filter(ImageFilter.GaussianBlur(size * 0.22)).point(lambda v: min(255, int(v * 1.5)))
    picture = Image.composite(Image.new("RGB", picture.size, (4, 4, 4)), picture, shade.point(lambda v: int(v * 0.8)))
    ImageDraw.Draw(picture).text(at, name, fill=WARM, font=letters, anchor="mm")
    return picture


def main(name):
    TO.mkdir(exist_ok=True)
    small = lambda image, size: image.resize(size, Image.LANCZOS)
    if (FROM / "icon.png").exists():
        icon = Image.open(FROM / "icon.png").convert("RGB")
        small(icon, (512, 512)).save(TO / "icon.png", optimize=True)
        near = icon.crop((252, 440, 792, 980))                   # small as a finger nail one sees only the glass with the flame
        sizes = {n: small(near if n <= 48 else icon, (n, n)) for n in (16, 24, 32, 48, 64, 128, 256)}
        sizes[256].save(TO / "icon.ico", sizes=[(n, n) for n in sizes], append_images=[sizes[n] for n in sizes if n != 256])
    if (FROM / "cover.png").exists():
        cover = Image.open(FROM / "cover.png").convert("RGB")
        cover.save(TO / "cover_large.jpg", quality=92, subsampling=0)
        small(cover, (630, 500)).save(TO / "cover.jpg", quality=93, subsampling=0)
        named(cover, name).save(TO / "cover_name.jpg", quality=92, subsampling=0)
    if (FROM / "banner.png").exists():
        Image.open(FROM / "banner.png").convert("RGB").save(TO / "banner.jpg", quality=90, subsampling=0)
    for file in sorted(TO.iterdir()):
        print("%-18s %6.0f kB" % (file.name, file.stat().st_size / 1000))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else NAME)
