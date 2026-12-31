"""Rebuild the game from a verified dump. The first build target is identity."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import hashlib
from pathlib import Path
import time

import ndspy.rom

import check_rom
import ndsrom
from pack import pack_archive, unpack_archive
import text_formats as formats


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "rom/dengeki.nds"
OUTPUT = ROOT / "build/dengeki_en.nds"
EXPECTED = Counter(archives=579, entries=12820, ifb=234, moji=597, battle=2)


def compare(label, before, after):
    if before != after:
        offset = next((i for i, (a, b) in enumerate(zip(before, after)) if a != b),
                      min(len(before), len(after)))
        raise ValueError(f"{label} differs at {offset:#x} (sizes {len(before)} and {len(after)})")


def rebuild_archive(job):
    index, path, original = job
    entries = unpack_archive(original)
    totals = Counter(archives=1, entries=len(entries))
    for i, (name, data) in enumerate(entries):
        if name.endswith(".ifb"):
            new = formats.write_ifb(formats.read_ifb(data))
            totals["ifb"] += 1
        elif name.endswith(".bin") and data.startswith(b"MOJI"):
            new = formats.write_moji(formats.read_moji(data))
            totals["moji"] += 1
        elif path == "data/btl_uni_ini.pack" and name in ("Item.str", "name.str"):
            new = formats.write_battle(formats.read_battle(data))
            totals["battle"] += 1
        else:
            continue
        compare(f"{path}::{name}", data, new)
        entries[i] = name, new
    rebuilt = pack_archive(entries)
    compare(path, original, rebuilt)
    return index, rebuilt, totals


def identity(jobs=4):
    check_rom.check()
    original = SOURCE.read_bytes()
    rom = ndspy.rom.NintendoDSRom(original)
    tasks = []
    for i, file in enumerate(rom.files):
        path = rom.filenames.filenameOf(i)
        if path.endswith(".pack"):
            tasks.append((i, path, bytes(file)))
    # Start the largest jobs first to spread the graphics packs over the workers.
    tasks.sort(key=lambda task: len(task[2]), reverse=True)
    counts = Counter()
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        for i, rebuilt, totals in pool.map(rebuild_archive, tasks):
            rom.files[i] = rebuilt
            counts.update(totals)
    if counts != EXPECTED:
        raise ValueError(f"unexpected rebuild coverage: {counts} vs {EXPECTED}")
    print("Rebuilt", ", ".join(f"{n} {k}" for k, n in counts.items()))
    image = ndsrom.save(rom, original)
    compare("ROM", original, image)
    return image


def english_values():
    """({id: the bytes the build stores}, rows still Japanese). The reader needs English pages."""
    from english import rows
    from entext import NOVEL, encode, group
    values, left = {}, 0
    for row in rows():
        box = group(row) if row["kind"] != "data" else None
        if not box:
            continue
        if row["en"]:
            values[row["id"]] = encode(row, row["en"], box)
        elif box == NOVEL:
            values[row["id"]] = b"(not translated yet)"
        left += not row["en"] and box != "debug"
    return values, left


def english():
    """script/*.tsv into the retail cart. Rows with no English yet stay Japanese."""
    from english import insert
    values, left = english_values()
    print(f"{len(values)} English rows, {left} still Japanese")
    return insert(values, horizontal=True, pictures=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--identity", action="store_true",
                        help="unpack and repack the Japanese game instead, requiring exact equality")
    parser.add_argument("--jobs", type=int, default=4, help="parallel pack workers")
    args = parser.parse_args()
    start = time.monotonic()
    image = identity(args.jobs) if args.identity else english()
    output = ROOT / "build/identity.nds" if args.identity else OUTPUT
    output.parent.mkdir(exist_ok=True)
    output.write_bytes(image)
    if not args.identity:
        import qa_export
        qa_export.export_all()
    print(f"{output.relative_to(ROOT)} {'identical, ' if args.identity else ''}{len(image)} bytes, "
          f"SHA-1 {hashlib.sha1(image).hexdigest()} ({time.monotonic()-start:.1f}s)")


if __name__ == "__main__":
    main()
