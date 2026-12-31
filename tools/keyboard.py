"""The English keyboard: its letters, 8-letter player names and 13-letter passwords (docs/re/keyboard.md).

    python -X utf8 tools/keyboard.py      checks the tables and that every patch still fits the original code

A typed letter is a code, page*105 + row*15 + column. The scripts keep the codes, `mojitrans.bin` turns them into text,
`moji.ebp` holds a 12x12 glyph for each (21 per row). Code 22 is the space the game puts in empty places.
gfx/keyboard.tsv letters the pictures from the same PAGES.
"""
from struct import pack_into, unpack_from
import sys

from ifb_asm import END, NAMES, Op, Patch, push, read, simple, write
import reader

PAGES = (("ABCDEFG HIJKLMN",
          "OPQRSTU VWXYZ  ",
          "abcdefg hijklmn",
          "opqrstu vwxyz  ",
          "1234567890     ",
          ".,'-!?&:;()/+=*",
          "#@~\"_$^[]{}|`  "),
         ("QWERTYUIOP .,'-",
          "ASDFGHJKL  !?&:",
          "ZXCVBNM    ;()/",
          "qwertyuiop +=*#",
          "asdfghjkl  @~\"_",
          "zxcvbnm    $^[]",
          "1234567890 {}|`"))
LETTERS = "".join("".join(page) for page in PAGES)
BLANK = 22
NAME, PASSWORD = 8, 13
PITCH = 10  # pixels from one typed letter to the next
DEFAULT = "Dengeki"


def table():
    """mojitrans.bin's text: two bytes a letter, read at twice the code."""
    if len(LETTERS) != 210 or LETTERS[BLANK] != " " or any(c in LETTERS for c in "<>%\\"):
        raise ValueError("keyboard layout")
    return b"".join(c.encode("ascii") + b" " for c in LETTERS)


def var(n):
    return Op(0x21 + n) if n < 9 else Op(0x2A, [n])


def same(op):
    return Op(op.code, list(op.args))


def ops(*parts):
    """Numbers are pushed; strings are instruction names; Ops go in as they are."""
    return [push(x) if isinstance(x, int) else simple(x) if isinstance(x, str) else x for x in parts]


def name_entry(m):
    p = Patch(m)
    last = NAME - 1
    p.number(0x93, 5, NAME)
    p.repeat(0xAA, 0xAF, 0xAD, range(5, NAME))
    left = 128 - NAME*PITCH//2
    for at in (0x21E, 0x278, 0x13F9):
        p.number(at, 98, left)
    for at in (0x27C, 0x13FD):
        p.number(at, 12, PITCH)
    for at in (0x262, 0x270, 0x65F, 0x971, 0xC98, 0xE29):
        p.number(at, 5, NAME)
    for at in (0x471, 0x5BD, 0xA83, 0xBBF, 0xDBC, 0xF5E):
        p.number(at, 4, last)
    for start, call in ((0x8F5, 0x8FA), (0xC1C, 0xC21)):
        p.repeat(start, start + 3, start + 1, range(5, NAME))
        p.argc(call, 5, NAME)


def password_entry(m):
    p = Patch(m)
    last = PASSWORD - 1
    p.number(0xB3, 8, PASSWORD)
    p.repeat(0xD9, 0xDE, 0xDC, range(8, PASSWORD))
    left = 128 - PASSWORD*PITCH//2
    p.number(0x24D, 82, left)
    for at in (0x2A7, 0x13DF):
        p.number(at, 98, left + 16)  # the script takes 16 off
    for at in (0x2AB, 0x13E3):
        p.number(at, 12, PITCH)
    for at in (0x291, 0x29F, 0x686, 0xE0F):
        p.number(at, 8, PASSWORD)
    for at in (0x498, 0x5E4, 0xBCB, 0xDA2):
        p.number(at, 7, last)
    for at in (0x7F9, 0xA8D, 0xF44):  # the original left the name entry's 4 here
        p.number(at, 4, last)
    for start, call in ((0x918, 0x91D), (0xC31, 0xC36)):
        p.repeat(start, start + 3, start + 1, range(8, PASSWORD))
        p.argc(call, 8, PASSWORD)
    # Open on the first page (katakana was the second).
    p.number(0x1F7, 1, 0)
    p.number(0x277, 1, 0)


def plate(first, call):
    """The name drawn into a picture: three more codes for writeSyujinkou."""
    def patch(m):
        p = Patch(m)
        p.repeat(first, first + 6, first + 4, range(5, NAME))
        p.argc(call, 6, NAME + 1)
    return patch


# Saves keep the first four codes in one word and gave the fifth a word of its own. Codes 6-8 go into that word's three
# spare bytes, plus one, so that a save from the Japanese game (zeros there) is known and gets the default name.

def save_game(m):
    p = Patch(m)
    codes = p.span(0x5E, 0x62)  # load gameData, getfield m_GD_PlayerNameCode
    out = []
    for k in range(5, NAME):
        out += [same(op) for op in codes] + ops(k, "getitem", 1, "+", 8*(k - 4), "<<", "|")
    p.insert(0x64, out)


def spare(word, k):
    return ops(var(word), 8*(k - 4), ">>", 255, "&", 1, "-")


def load_game(m):
    p = Patch(m)
    codes = p.span(0x219, 0x21D)
    array = lambda: [same(op) for op in codes]
    out = []
    for k in range(5, NAME):
        out += spare(5, k) + array() + ops(k, "setitem")
    out += ops(var(5), 8, ">>", 0, "==", Op(0x0D, [0], p.at[0x21F]), "jump unless")
    for k in range(NAME):
        out += ops(LETTERS.index(DEFAULT.ljust(NAME)[k])) + array() + ops(k, "setitem")
    p.insert(0x21F, out)
    p.cut(0x22B, 0x233)
    p.insert(0x233, [op for k in range(NAME) for op in array() + ops(k, "getitem")])
    p.argc(0x235, 5, NAME)


def slot(m):
    p = Patch(m)
    reader = p.at[0xFD]
    new = [var(n) for n in (5, 6, 7, 8, 9)] + [op for k in range(5, NAME) for op in spare(2, k)]
    p.cut(0xF7, 0xFD)
    p.insert(0xFD, ops(var(2), 8, ">>", 0, "==", Op(0x0D, [0], new[0]), "jump unless",
                       *(LETTERS.index(c) for c in DEFAULT.ljust(NAME)), Op(0x0D, [0], reader), "jump") + new)
    p.argc(0xFF, 5, NAME)


def game_data(m):
    p = Patch(m)
    p.number(0xA5, 5, NAME)


SCRIPTS = {
    "Menu_Name": {"main": name_entry},
    "Rpg_Password": {"main": password_entry},
    "Menu_SaveLoad": {"disp_slot": slot, "loadData": load_game, "saveData": save_game},
    "Menu_Status": {"main": plate(0xC0, 0xD3)},
    "Menu_Waza": {"main": plate(0xB2, 0xC6)},
    "PersonParamSub": {"PersonParamSub": plate(0x119, 0x12D)},
    "GameData": {"GameData": game_data},
    "Gakuen_Tanpen": reader.METHODS,
}
# The pack members that hold those classes. The build rewrites each one, with or without text rows in it.
MEMBERS = tuple((stem, "script.ifb") for stem in ("Main_Gakuen", "Main_Menu", "Main_System", "Main_Walk", "System"))


def patch_class(cls):
    """Patch one script class in place. True if it was one of ours."""
    todo = dict(SCRIPTS.get(cls.name.decode("cp932"), {}))
    if not todo:
        return False
    parents, fields, methods = read(cls.code)
    for m in methods:
        patch = todo.pop(cls.strings[m.name].decode("cp932"), None)
        if patch:
            patch(m)
    if todo:
        raise ValueError(f"{cls.name}: no methods {list(todo)}")
    cls.code = write(parents, fields, methods)
    return True


# transMoji and transMoji8: r0 table, r4 arguments (8 bytes each, value second), r1 text buffer. After either, the
# original takes the text from the buffer; an empty one becomes NG, which the scripts refuse.
NAME_LOOP = """
    mvn r7, #0
    mov r3, #0
next:
    ldr r2, [r4, #4]
    add r4, r4, #8
    add r2, r0, r2, lsl #1
    ldrb r2, [r2, #0xc]
    strb r2, [r1, r3]
    cmp r2, #0x20
    movhi r7, r3
    add r3, r3, #1
    cmp r3, #8
    blt next
"""
# Passwords match in any case: the first letter of each word goes to a capital, the others to small letters.
PASSWORD_LOOP = """
    mvn r7, #0
    mov r3, #0
    mov r8, #0x20
next:
    ldr r2, [r4, #4]
    add r4, r4, #8
    add r2, r0, r2, lsl #1
    ldrb r2, [r2, #0xc]
    orr r12, r2, #0x20
    sub lr, r12, #0x61
    cmp lr, #26
    bhs store
    cmp r8, #0x20
    movne r2, r12
    biceq r2, r12, #0x20
store:
    strb r2, [r1, r3]
    mov r8, r2
    cmp r2, #0x20
    movhi r7, r3
    add r3, r3, #1
    cmp r3, #13
    blt next
"""
FINISH = """
    adds r7, r7, #1
    mov r2, #0
    strb r2, [r1, r7]
    moveq r2, #0x4e
    strbeq r2, [r1]
    moveq r2, #0x47
    strbeq r2, [r1, #1]
    moveq r2, #0
    strbeq r2, [r1, #2]
    b #0x{:x}
"""
# writeSyujinkou's copy of one glyph into the plate (64x16, 4bpp, rows of 32 bytes), 7 pixels wide at pixel r4: eight
# 8-pixel cells would fill the plate, and the panel's frame hides its first three columns. r2 = the glyph's first row,
# r7 = its column in moji.ebp, r0 = the plate's row, r3 = 0. A clear pixel becomes colour 1, the plate's background.
PLATE_LOOP = """
    mov r8, r0
row:
    add sb, r2, r3
    add sb, r7, sb, lsl #7
    add sl, r8, r3, lsl #5
    mov r1, #0
pixel:
    ldrb fp, [sb, r1, lsr #1]
    tst r1, #1
    movne fp, fp, lsr #4
    ands fp, fp, #0xf
    moveq fp, #1
    add ip, r4, r1
    ldrb lr, [sl, ip, lsr #1]
    tst ip, #1
    andeq lr, lr, #0xf0
    orreq lr, lr, fp
    andne lr, lr, #0x0f
    orrne lr, lr, fp, lsl #4
    strb lr, [sl, ip, lsr #1]
    add r1, r1, #1
    cmp r1, #7
    blt pixel
    add r3, r3, #1
    cmp r3, #12
    blt row
"""
# (first instruction, end, original first word, code)
PLATE = (0x02044444, 0x020444A4, 0xE0808004, PLATE_LOOP)
# (address, original word, new instruction). The first three raise the argument counts the natives are registered with;
# the rest is writeSyujinkou: 8 letters of 7 pixels instead of 5 of 12, counted by the byte.
WORDS = [
    (0x0203D134, 0xE3A03005, "mov r3, #8"),
    (0x0203D160, 0xE1A03001, "mov r3, #13"),
    (0x0203A448, 0xE3A03006, "mov r3, #9"),
    (0x02044370, 0xE3A0200C, "mov r2, #7"),
    (0x02044374, 0xE591102C, "ldr r1, [r1, #0x44]"),
    (0x0204437C, 0xE0811FA1, "mov r0, r0"),
    (0x02044380, 0xE1A010C1, "mov r0, r0"),
    (0x02044388, 0xE3510005, "cmp r1, #8"),
    (0x0204438C, 0xC3A01005, "movgt r1, #8"),
    (0x020444B4, 0xE2844006, "add r4, r4, #7"),  # now the letter's pixel, not its byte
]
BASE = 0x02000000
# (first free instruction, literal load of the buffer to keep, end of the room, text loop)
LOOPS = [(0x0203FE7C, 0x0203FE80, 0x0203FF30, NAME_LOOP), (0x0203FF94, 0x0203FF98, 0x02040048, PASSWORD_LOOP)]


def patch_arm(arm):
    import keystone
    ks = keystone.Ks(keystone.KS_ARCH_ARM, keystone.KS_MODE_ARM)
    asm = lambda text, at: bytes(ks.asm(text, at)[0])
    for at, old, new in WORDS:
        if unpack_from("<I", arm, at - BASE)[0] != old:
            raise ValueError(f"{at:#x} is {unpack_from('<I', arm, at - BASE)[0]:#x}")
        arm[at-BASE:at-BASE+4] = asm(new, at)
    start, end, old, loop = PLATE
    code = asm(loop, start)
    if unpack_from("<I", arm, start - BASE)[0] != old or len(code) != end - start:
        raise ValueError(f"name plate loop moved from {start:#x}, or does not fit")
    arm[start-BASE:end-BASE] = code
    for start, load, end, loop in LOOPS:
        if unpack_from("<II", arm, start - BASE)[0] != 0xE3A03000 or unpack_from("<I", arm, load - BASE)[0] >> 12 != 0xE59F1:
            raise ValueError(f"transMoji moved from {start:#x}")
        code = asm(loop + FINISH.format(end), load + 4)
        if load + 4 + len(code) > end:
            raise ValueError("text loop too long")
        pack_into("<I", arm, start - BASE, 0xE1A00000)
        arm[load+4-BASE:load+4-BASE+len(code)] = code


def main():
    from ndspy.rom import NintendoDSRom
    from build import SOURCE
    from pack import unpack_archive
    import text_formats as fmt
    table()
    rom = NintendoDSRom(SOURCE.read_bytes())
    patch_arm(bytearray(rom.arm9))
    seen = []
    for stem, member in MEMBERS:
        for name, block in unpack_archive(rom.getFileByName(f"data/{stem}.pack")):
            for cls in fmt.read_ifb(block) if name == member else ():
                if patch_class(cls):
                    read(cls.code)
                    seen.append(cls.name.decode())
    if sorted(seen) != sorted(SCRIPTS):
        raise ValueError(f"patched {seen}")
    print(f"keyboard: {len(set(LETTERS))-1} letters, {len(seen)} scripts and {len(WORDS)+len(LOOPS)+1} code places fit")


if __name__ == "__main__":
    sys.exit(main())
