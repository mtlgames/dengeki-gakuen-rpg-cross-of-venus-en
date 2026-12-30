"""The short story reader for a book that reads left to right (script class Gakuen_Tanpen, Main_Gakuen.pack).

The DS is held sideways: the top screen is the left page. The Japanese book starts on the right (bottom) page and goes
on to the left. Pages, page numbers, turning keys and the scroll bar are swapped here; keyboard.py applies it.
"""
from ifb_asm import Patch

# keys as the scripts number them: up on the D-pad, which is left on the sideways DS, and down
UP, DOWN = 2, 3
TRACK = 142


def pages(m):
    p = Patch(m)
    # v9 is the later page and v10 the earlier one
    top, bottom = p.at[0x469], p.at[0x477]
    if (top.code, top.args, bottom.code, bottom.args) != (0x4B, [9], 0x4B, [10]):
        raise ValueError("no page images where expected")
    top.args, bottom.args = [10], [9]
    for left, right in ((0x573, 0x586), (0x706, 0x719), (0x7E9, 0x7FC)):
        p.number(left, 2, 1)
        p.number(right, 1, 2)
    p.number(0x63E, UP, DOWN)
    p.number(0x729, DOWN, UP)


def scroll_bar(m):
    p = Patch(m)
    for slope, start in ((0x15, 0x1C), (0x24, 0x2B)):
        p.number(slope, -TRACK, TRACK)
    for at, old in ((0x1C, 159), (0x2B, 155), (0x36, 159), (0x3D, 155)):
        p.number(at, old, old - TRACK)


METHODS = {"main": pages, "set_scroll_bar": scroll_bar}
