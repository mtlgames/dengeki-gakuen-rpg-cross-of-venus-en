# Short story reader

The bookshelf's seven short stories (`Main_Gakuen.pack`, `bunsyou1..7.bin`) are read with the DS held sideways, top
screen on the left. The Japanese page runs down the columns from the right; every menu, guide and button of the reader
is drawn for the same grip.

## English pages (verified in the emulator)

- `tools/novel.asm` replaces the glyph loop at `0x02043d08`. Lines run down the screen from y 9 and stack to the left
  from x 232, 14 pixels apart: 29 letters × 16 lines. All 779 pages need 13 lines at most.
- `tools/english.py` `novel()` builds the font: the first 94 cells of `font15_1.bin` (36 bytes each) hold the 6×12
  letters of `newfont.bin` turned a quarter clockwise, 12 wide and 6 high. Palette 11 is ink, 12 is paper.
- A page is one string of the `MOJI` table, lines split by `\n`. No ruby codes.

## Reading order (`tools/reader.py`, script class `Gakuen_Tanpen`)

| What | Japanese | English |
|---|---|---|
| Earlier page of the two | bottom screen (right) | top screen (left) |
| Next pages | D-pad up (left when sideways) | D-pad down (right when sideways) |
| Scroll bar | from y 159 up to 17 | from y 17 down to 159 |

The patch swaps the two page images and their numbers in `main` and turns the slope in `set_scroll_bar`. The menu keys
are unchanged: up opens the menu, down shows the scroll bar, both as seen sideways.

Warps: `novel_reader`, `novel_menu`. `EXTRA='200 -;6 down;60 -'` turns one page.
