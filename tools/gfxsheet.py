"""Export game pictures as PNGs, or as one labelled contact sheet.

    python -X utf8 tools/gfxsheet.py REGEX --out DIR [--rom ROM]          one PNG per frame, DIR/<pack>/<name>.f<n>.png
    python -X utf8 tools/gfxsheet.py REGEX --sheet FILE [--first] [--zoom N] [--width PX] [--rom ROM]
REGEX matches `<pack>/<file>` (Main_Menu/mn10_01on.iba). --first shows only each picture's first frame.
"""
import argparse
import mmap
from pathlib import Path
import re
import struct

import ndspy.fnt
from PIL import Image, ImageDraw

from build import SOURCE
from gfx import load
from pack import unpack_archive


def cart_files(rom=SOURCE):
    """(path, function that reads the file) of every named file, in cart order. ndspy would load all 128 MB, several
    times over in the parallel checks."""
    with open(rom, "rb") as file, mmap.mmap(file.fileno(), 0, access=mmap.ACCESS_READ) as cart:
        fnt, fnt_size, fat, fat_size = struct.unpack_from("<4I", cart, 0x40)
        names = ndspy.fnt.load(cart[fnt:fnt+fnt_size])
        for i in range(fat_size // 8):
            start, end = struct.unpack_from("<2I", cart, fat + 8*i)
            if path := names.filenameOf(i):
                yield path, lambda: cart[start:end]


def pictures(regex, rom=SOURCE):
    """(pack, file, Picture) of every match, in cart order."""
    rx = re.compile(regex)
    # "Main_Menu/..." only needs the packs whose name ends in the part before the slash.
    packs = rx
    if re.fullmatch(r"\^?[\w.|()*]+/.*", regex):
        try:
            packs = re.compile(f"({regex.split('/')[0].lstrip('^')})$")
        except re.error:  # the first slash is inside a group
            pass
    for path, read in cart_files(rom):
        name = path.removeprefix("data/")
        if path.endswith(".pack"):
            pack = name[:-5]
            if packs is not rx and not packs.search(pack):
                continue
            for file, data in unpack_archive(read()):
                if file.endswith((".iba", ".bpg", ".ebp")) and rx.search(f"{pack}/{file}"):
                    yield pack, file, load(file, data)
        elif name.endswith(".ebp") and rx.search(f"data/{name}"):
            yield "data", name, load(name, read())


def sheet(items, width, zoom):
    pad, x, y, row, places = 14, 0, 0, 0, []
    for label, image in items:
        w, h = max(image.width*zoom, 6*len(label)) + 6, image.height*zoom + pad
        if x and x + w > width:
            x, y, row = 0, y + row, 0
        places.append((x, y))
        x, row = x + w, max(row, h + 2)
    out = Image.new("RGB", (width, y + row), (70, 90, 140))
    draw = ImageDraw.Draw(out)
    for (label, image), (x, y) in zip(items, places):
        draw.text((x, y), label, fill="yellow")
        big = image.resize((image.width*zoom, image.height*zoom), Image.NEAREST)
        out.paste(big, (x, y + pad - 2), big)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("regex")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--sheet", type=Path)
    ap.add_argument("--rom", default=SOURCE)
    ap.add_argument("--first", action="store_true")
    ap.add_argument("--zoom", type=int, default=1)
    ap.add_argument("--width", type=int, default=1560)
    args = ap.parse_args()
    items = []
    for pack, file, picture in pictures(args.regex, args.rom):
        for i in range(1 if args.first else len(picture.frames)):
            image = Image.fromarray(picture.rgba(i), "RGBA")
            items.append((f"{pack}/{file}.f{i}", image))
            if args.out:
                path = args.out / pack / f"{file}.f{i}.png"
                path.parent.mkdir(parents=True, exist_ok=True)
                image.save(path)
    if args.sheet:
        args.sheet.parent.mkdir(parents=True, exist_ok=True)
        done = sheet([(label.split("/")[1], im) for label, im in items], args.width, args.zoom)
        done.save(args.sheet)
        print(args.sheet, done.size)
    print(len(items), "frames")


if __name__ == "__main__":
    main()
