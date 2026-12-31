# Keyboard: player name and passwords

The game has two on-screen keyboards: the name entry (`Main_Menu` class `Menu_Name`, 5 letters) and the password entry
(`Main_Walk` class `Rpg_Password`, 8 letters). The English build has 8 and 13. Everything is in `tools/keyboard.py`;
`python -X utf8 tools/keyboard.py` checks that the patches still fit the original code.

## How it works
- A typed letter is a code: page*105 + row*15 + column. The scripts store codes; code 22 is "empty".
- `System/mojitrans.bin` (one 420-byte string) turns a code into text, two bytes each. The native methods `transMoji`
  (5 codes, `0x0203FE74`) and `transMoji8` (8, `0x0203FF8C`) read it, drop trailing blanks and give `NG` for nothing.
- `data/moji.ebp` and `Main_Menu/moji.ebp` hold a 12x12 glyph for each code, 21 per row.
- `writeSyujinkou` (`0x02044294..0x020444C4`) copies glyphs into the 64x16 name plate (status, party, skills screens).
- `m_GD_PlayerName` is the text (put in for `%NAME%`), `m_GD_PlayerNameCode` the codes. Saves keep only the codes: four
  in the slot's word 1 and the fifth alone in word 2 (`Menu_SaveLoad` disp_slot, loadData, saveData).
- `System` class `GameData` starts with the name デンゲキ; the encyclopedia replaces that word in `CharacterList` with
  the player's name (I11362, I42461 and M00880 must stay the same word: Dengeki).

## English build
- Letters are one byte (half width). Page 1 is ABC order, page 2 QWERTY; both have all letters. `< > % \` are left out:
  the message box reads them as codes.
- Names: 8 letters, 10 px apart on the entry screen, 7 px on the plate. Eight 8 px cells fill the 64 px plate, and the
  party panel's frame hides its first three columns, so the glyph copy loop is replaced by a per-pixel one.
- A script class is patched in the build even when its `.ifb` has no text rows (`keyboard.MEMBERS`; `PersonParamSub`
  in `Main_System` has none). `insert_check.py` fails on a class that was left unpatched.
- Passwords: 13 letters. `transMoji8` writes the first letter of each word as a capital and the rest small, so any case
  matches. The map scripts compare with `Meioutei`, `Asura Machina`/`Asuramachina`, `Belial Doll`/`Belialdoll`.
- Saves: codes 6-8 plus one go into the three spare bytes of word 2. Zero there means a save from the Japanese game:
  its name becomes "Dengeki" instead of random letters. Everything else in the save is unchanged.

## Script bytecode
`tools/ifb_asm.py PACK CLASS [METHOD]` lists a script class, `--check` proves that all classes without a `switch`
(opcode 82) re-assemble byte for byte, and `Patch` edits one with jumps re-aimed. The interpreter is in ITCM at
`0x01FFB9D4`; operands are in the tool's `OPERANDS`.
