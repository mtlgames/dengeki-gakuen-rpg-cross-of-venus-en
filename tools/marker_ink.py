"""Verify actual letters in the cold-boot marker shots against the built ROM font."""
from functools import lru_cache
import shutil
import sys

from ndspy.rom import NintendoDSRom
from skill import SCRIPTS
from marker_tour import ASCII, ROM, WORK

sys.path.append(SCRIPTS)
from sheet import read_png


@lru_cache(maxsize=16)
def masks(path):
    w, h, stride, scan = read_png(str(path))
    if (w, h) != (256, 384):
        raise ValueError(path)
    # Red is at full strength in the white and gold glyphs. Black text on
    # cream panels (including the dimmed book list) has zero red.
    tables = [bytes(int(i == ink) for i in range(256)) for ink in (0, 255)]
    if str(path).endswith("ending.png"):
        tables.append(bytes(int(i > 127) for i in range(256)))
    return [[row[::stride].translate(table) for row in scan] for table in tables]


def upright(scan):
    """A shot of the story reader as the player sees it, with the DS held sideways."""
    return [bytes(row[x] for row in scan) for x in range(255, -1, -1)]


def locate(font, path, text, turned=False):
    columns = []
    for c in text:
        at = 0 if c == " " else (ord(c) + 0x213)*18
        bits = int.from_bytes(font[at:at+9], "little")
        columns.extend((bits >> (12*x)) & 4095 for x in range(6))
    lines = [bytes((col >> y) & 1 for col in columns) for y in range(12)]
    key = max(range(12), key=lambda i: sum(lines[i]))
    for scan in masks(path):
        if turned:
            scan = upright(scan)
        for y in range(len(scan)-11):
            x = scan[y+key].find(lines[key])
            while x >= 0:
                if all(scan[y+i].startswith(line, x) for i,line in enumerate(lines)):
                    return x,y
                x = scan[y+key].find(lines[key], x+1)
    return None


def battle_shots(font):
    # Combat timing varies with the random seed. Select by visible text.
    for route, targets in [
        ("victory", {"attack": ["[B00353]"]}),
        ("drop", {"levelup": ["[A00006]", "[A00013]"],
                  "player": ["[I42462]"], "loot": ["[B00217]", "[A00016]"]}),
    ]:
        for path in sorted((WORK / route).glob("f*.png")):
            for name, labels in list(targets.items()):
                if all(locate(font, path, text) for text in labels):
                    shutil.copyfile(path, WORK / (name + ".png"))
                    del targets[name]
            if not targets:
                break
        if targets:
            raise ValueError(f"missing {route} shots: {targets}")


def check(boxes):
    font = NintendoDSRom.fromFile(ROM).getFileByName("data/newfont.bin")
    battle_shots(font)
    missing = []
    for line in boxes.read_text("utf8").splitlines()[1:]:
        group, _, _, shot, note = line.split("\t")
        code = note.split()[1]
        label = f"[{code}]" if len(code) == 6 else code
        if not locate(font, shot, label, group == "novel"):
            missing.append(group + " " + label)
    for i in range(0, 96, 32):
        if not locate(font, WORK / "probes/m0001_ascii.png", ASCII[i:i+32]):
            missing.append(f"ASCII row {i//32 + 1}")
    if missing:
        raise ValueError("missing marker ink: " + ", ".join(missing))
    print("Marker IDs and ASCII matched the game font in the emulator shots.")
