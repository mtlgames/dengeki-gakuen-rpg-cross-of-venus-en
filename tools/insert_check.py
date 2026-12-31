"""Phase 7's one command: the English build is made of the checked text and pictures and touches nothing else.

    python -X utf8 tools/insert_check.py

1. tools/check.py: tests and batches.py lint (every line fits its box, control codes and glossary);
2. tools/translation_check.py: story verdicts, every picture and video redrawn, names in pictures;
3. tools/build.py: the script and the redrawn graphics go back into the cart;
4. the built cart against the dump (a byte diff can't be used: packs change size and move). Only what a script row, a
   picture recipe or a patch owns may differ, and each of those must be there:
   arm9: the patched places and the appended English strings; script classes: the rows' strings, and the bytecode of the
   classes keyboard.py patches; other pack members: rows, recipes and mojitrans.bin; files: fonts, pictures, videos;
5. docs/polish.md has no open line.
"""
from collections import defaultdict
from pathlib import Path
from struct import pack, unpack_from
import subprocess
import sys

import ndspy.rom

from build import OUTPUT, ROOT, SOURCE, english_values
from english import banner, rows
from pack import unpack_archive
import keyboard
import text_formats as fmt

PY = [sys.executable, "-X", "utf8"]
# header fields compared elsewhere (arm9, iconBanner, files, filenames) or rewritten with the header (pad088)
FIELDS = {"arm9", "iconBanner", "pad088", "files", "filenames"}
BASE = keyboard.BASE
RESIDENT = 0x020F8760  # where the English strings of the arm9 load
NOVEL_LOOP = (0x43D08, 0x43FC4)  # the short story reader's glyph loop (tools/novel.asm)
AUTOLOAD, ARENA = 0xBA0, 0x5D58  # crt0's autoload directory pointers; the OS arena's low end


def arm_stray(old, new, strings):
    """strings: [(offset of the pointer in arm9, the English it must point to)]."""
    import keystone
    ks = keystone.Ks(keystone.KS_ARCH_ARM, keystone.KS_MODE_ARM)
    word = lambda data, at: unpack_from("<I", data, at)[0]
    split = word(old, AUTOLOAD) - BASE  # the payload goes in before the autoload directory, which a new entry ends
    size = len(new) - len(old) - 12
    if size < 0 or new[split+size:-12] != old[split:] or new[-12:] != pack("<III", RESIDENT, size, 0):
        return ["arm9: the appended strings or the autoload directory"]
    bad = []
    payload = new[split:split+size]
    for at, text in strings:
        pos = word(new, at) - RESIDENT
        if not 0 <= pos < size or payload[pos:pos+len(text)+1] != text + b"\0":
            bad.append(f"arm9 {at:#x}: the pointer does not lead to its English string")
    if (word(new, AUTOLOAD), word(new, AUTOLOAD + 4)) != (BASE + split + size, BASE + len(new)):
        bad.append("arm9: autoload directory pointers")
    if word(new, ARENA) != RESIDENT + size:
        bad.append("arm9: the arena does not start after the strings")
    owned = [(AUTOLOAD, AUTOLOAD + 8), (ARENA, ARENA + 4), NOVEL_LOOP] + [(at, at + 4) for at, _ in strings]
    for at, _, text in keyboard.WORDS:
        owned.append((at - BASE, at - BASE + 4))
        if new[at-BASE:at-BASE+4] != bytes(ks.asm(text, at)[0]):
            bad.append(f"arm9 {at:#x}: not {text}")
    start, end, _, loop = keyboard.PLATE
    owned.append((start - BASE, end - BASE))
    if new[start-BASE:end-BASE] != bytes(ks.asm(loop, start)[0]):
        bad.append(f"arm9 {start:#x}: not the name plate's loop")
    for start, load, end, _ in keyboard.LOOPS:
        owned += [(start - BASE, start - BASE + 4), (load + 4 - BASE, end - BASE)]
    rest = bytearray(new[:split])
    for a, b in owned:
        if new[a:b] == old[a:b]:
            bad.append(f"arm9 {a + BASE:#x}: not written")
        rest[a:b] = old[a:b]
    if stray_at := [i for i in range(split) if rest[i] != old[i]]:
        bad.append(f"arm9: {len(stray_at)} bytes outside the patches, the first at {stray_at[0] + BASE:#x}")
    return bad


def member_stray(label, name, old, new, edits, recipe):
    """What is wrong with one pack member. edits: {(class, slot) or slot: English} from its script rows."""
    if name == "mojitrans.bin":
        return [] if new == fmt.write_moji([keyboard.table()]) else [f"{label}: not the keyboard's letters"]
    classes = fmt.read_ifb(old) if name.endswith(".ifb") else []
    if not edits and not any(c.name.decode("cp932") in keyboard.SCRIPTS for c in classes):
        if recipe:
            return [] if old != new else [f"{label}: not redrawn"]
        return [] if old == new else [f"{label}: changed with no script row, recipe or patch"]
    if name.endswith(".ifb"):
        fresh = fmt.read_ifb(new)
        if [(c.name, len(c.strings)) for c in classes] != [(c.name, len(c.strings)) for c in fresh]:
            return [f"{label}: classes or string counts"]
        bad = []
        for i, (a, b) in enumerate(zip(classes, fresh)):
            cls = a.name.decode("cp932")
            if cls in keyboard.SCRIPTS and a.code == b.code:
                bad.append(f"{label} {cls}: not patched")
            elif cls not in keyboard.SCRIPTS and a.code != b.code:
                bad.append(f"{label} {cls}: bytecode changed")
            bad += [f"{label} {cls} string {j}: not what its row says" for j, (x, y) in
                    enumerate(zip(a.strings, b.strings)) if y != edits.get((i, j), x)]
        return bad
    if old.startswith(b"MOJI"):
        want = fmt.write_moji([edits.get(i, x) for i, x in enumerate(fmt.read_moji(old))])
    else:
        want = fmt.write_battle([(k, edits.get(i, x)) for i, (k, x) in enumerate(fmt.read_battle(old))])
    return [] if new == want else [f"{label}: not what its rows say"]


def stray(source=SOURCE, built=OUTPUT):
    """What differs between the two carts and may not, or should differ and does not."""
    from redraw import recipes
    import warp
    a, b = (ndspy.rom.NintendoDSRom(Path(p).read_bytes()) for p in (source, built))
    bad = [f"header field {key}" for key in vars(a) if key not in FIELDS and getattr(a, key) != getattr(b, key)]
    if str(a.filenames) != str(b.filenames) or len(a.files) != len(b.files):
        return bad + ["the file table's names or count"], {}

    values, _ = english_values()
    members, strings, title = defaultdict(dict), [], []
    for row in rows():
        if row["id"] not in values:
            continue
        value = values[row["id"]]
        if row["pack"]:
            slot = int(row["slot"])
            key = (int(row["owner"].split(":")[0]), slot) if row["id"][0] == "I" else slot
            members[row["pack"], row["member"]][key] = value
        elif row["member"] == "arm9.bin":
            strings.append((int(row["ref"], 0) - BASE, value))
        else:
            title.append((row, value))
    bad += arm_stray(bytes(a.arm9), bytes(b.arm9), strings)
    if bytes(b.iconBanner) != bytes(banner(a.iconBanner, title)):
        bad.append("the title on the console's menu")

    pictures, redrawn = defaultdict(set), {"data/font15_1.bin", "data/newfont.bin", "data/opening.mods"}
    redrawn |= {f"data/warp{v}.mods" for v in warp.table()}
    for stem, name in recipes():
        if stem == "data":
            redrawn.add("data/" + name)
        else:
            pictures[stem].add(name)

    wanted = defaultdict(set)
    for stem, name in [*members, *keyboard.MEMBERS]:
        wanted[stem].add(name)
    for stem, names in pictures.items():
        wanted[stem] |= names
    changed = defaultdict(int)
    for i, (old, new) in enumerate(zip(a.files, b.files)):
        path = a.filenames.filenameOf(i) or f"file {i}"
        if not path.endswith(".pack"):
            changed["files"] += old != new
            if (old != new) != (path in redrawn):
                bad.append(f"{path}: {'not redrawn' if old == new else 'changed with no recipe'}")
            continue
        stem = path.removeprefix("data/").removesuffix(".pack")
        if old == new and stem not in wanted:
            continue
        changed["files"] += old != new
        before, after = unpack_archive(bytes(old)), unpack_archive(bytes(new))
        if [n for n, _ in before] != [n for n, _ in after]:
            bad.append(f"{path}: member names or count")
            continue
        for (name, x), (_, y) in zip(before, after):
            changed[Path(name).suffix] += x != y
            bad += member_stray(f"{path}::{name}", name, x, y, members.get((stem, name), {}), name in pictures[stem])
        if missing := wanted.pop(stem, set()) - {n for n, _ in before}:
            bad.append(f"{path}: no members {sorted(missing)}")
    wanted = {stem for stem in wanted if a.filenames.idOf(f"data/{stem}.pack") is None}
    bad += [f"data/{stem}.pack is not in the cart" for stem in sorted(wanted)]
    return bad, {kind: n for kind, n in changed.items() if n}


def main():
    for tool in ("check.py", "translation_check.py", "build.py"):
        if subprocess.call(PY + [str(ROOT / "tools" / tool)], cwd=ROOT, stdin=subprocess.DEVNULL):
            print(f"insert check FAILED: {tool}")
            return 1
    bad, changed = stray()
    print("changed:", ", ".join(f"{n} {kind}" for kind, n in sorted(changed.items())))
    if bad:
        print("insert check FAILED: written outside the allowed places, or missing", *bad[:40], sep="\n  ")
        print(f"  {len(bad)} findings")
        return 1
    polish = (ROOT / "docs/polish.md").read_text("utf8").splitlines()
    if left := [line for line in polish if line.lstrip().startswith("- [ ]")]:
        print("insert check FAILED: open lines in docs/polish.md", *left, sep="\n  ")
        return 1
    print("insert check ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
