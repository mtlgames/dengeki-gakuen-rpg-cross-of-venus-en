# Text Engine, Encoding, Fonts, and Pointers

All findings below are **verified** from ARM9 disassembly, full-ROM parsing across all 579 `.pack` files, and live boot screenshots (`work/qa/smoke/final.png`, `work/qa/boot2/sheet.png`).

## 1. Text Encoding (**verified**)
- **Primary encoding:** Standard **Shift-JIS (CP932)** for Japanese characters, plus **1-byte ASCII (`0x20..0x7E`)** natively supported by `NSC_Message`.
- **No custom glyph permutation** for dialogue/UI/encyclopedia/novel text: standard CP932 decodes every `.ifb`, `MOJI` `.bin`, `.str`, and ARM9 `.rodata` string cleanly.
- **Confirmed on-screen string:** `data/Chapter_Ep01.pack::script.ifb` offset `0xd3` (`<SE0>私の名前は　春日井キズナ`) matches `work/qa/smoke/final.png` character-for-character.

## 2. All Text Storage Formats & Ranges (**verified**)

Every byte of Japanese text in the ROM lives in one of **4 locations**:

### A. `.ifb` Compiled Script Constant Pools (234 files, 791 classes, 42,893 pool entries, **8,977 JP strings**)
- **Verified:** 234/234 `.ifb` files parsed with 0 errors and 0 JP runs in bytecode outside constant pools.
- **Binary format (big-endian):**
  - `u16 BE`: `class_count`
  - Repeated `class_count` times:
    - `u16 BE`: `class_name_len`, `char[class_name_len]` (no NUL)
    - `u32 BE`: `class_body_size` (exact byte length of everything that follows in this class)
    - `u32 BE`: `flags` (always `0`)
    - `u16 BE`: `string_count`
    - Repeated `string_count` times: `u16 BE` `str_len`, `bytes[str_len]` (no NUL)
    - Remaining bytes up to `class_body_size`: fields, method descriptors, and bytecode referencing strings by **16-bit constant-pool index** (not byte offsets!).
- **Pointer/relocation impact:** Resizing any string only requires updating its `u16 BE` `str_len` and its owning class's `u32 BE` `class_body_size`. No bytecode jump offsets or pointers break.
- **Distribution by pack prefix (JP strings):**
  - `Rpg_Ep*` (3,308), `Main_Debug` (2,353 — debug menu, check scope), `Chapter_Ep*` (1,102), `Rpg_Ep*_Area*` (1,016), `Rpg_Map_Map*` (353), `System` (291), `Main_Talk` (252 — **includes full ending staff roll**), `Main_Gakuen` (116), `Main_Menu` (76), `CardMenu` (47), `MiniGame` (34), `Battle` (14), `Main_Zukan` (10), `Main_Walk` (5).
- **Important:** Many constant-pool strings are internal identifiers (class/method/variable names, filenames like `data/vo_kiz_001.ahx`, `no_gamen.iba`, `func_TALK_*`, animation labels like `muhyoujou`, `kintyo`, `musi`). Only player-visible text strings may be translated; identifiers must be preserved verbatim.

### B. `MOJI` `.bin` String Tables (597 files across 10 `.pack` archives, **11,532 total strings**, 0 errors)
- **Verified:** All 597 `MOJI` files parsed with 0 errors; 0 non-`MOJI` `.bin` files contain Japanese text.
- **Binary format (little-endian):**
  - `0x00`: `4s` magic `"MOJI"`
  - `0x04`: `u32 LE` `count`
  - `0x08`: `u32 LE[count]` byte offsets from start of file to each NUL-terminated Shift-JIS string
  - String pool: NUL-terminated Shift-JIS strings (arbitrary length; updating offsets handles any length change).
- **Locations & contents:**
  - `data/System.pack` (12 files, 4,788 strings):
    - `bunsyou1.bin`..`bunsyou7.bin` (7 original short light novel stories, 62/40/138/164/101/205/69 = 779 pages/chunks; rendered by vertical novel engine)
    - `card.bin` (3,424 strings: card names, metadata, descriptions)
    - `CardList.bin` (428 strings)
    - `hissatu.bin` (56 strings: special attacks & descriptions)
    - `item.bin` (100 strings: item names & descriptions)
    - `mojitrans.bin` (1 string: name-entry character grid lookup string!)
  - `data/Main_Zukan.pack` (57 files, 1,349 strings): `BookList*.bin`, `CharacterList.bin`, `CH_01..CH_52.bin` (note: contains filenames like `or01_zkn.iba` and sentinel `NODATA` — do not translate non-text slots!)
  - `data/Main_Zukan_book{,2,3}.pack` (218 files, 1,090 strings): `BK_*.bin` (title, author, illustrator, synopsis, cover filename)
  - `data/Main_Zukan_card{1,2,3}.pack` (231 files, 3,696 strings): card encyclopedia entries
  - `data/Main_Zukan_char.pack` (78 files, 602 strings): character voice/profile entries
  - `data/Main_Gakuen.pack::test.bin` (1 file, 7 strings — test novel text)

### C. Battle `.str` Tables (`data/btl_uni_ini.pack`, 2 JP files out of 10 `.str` files)
- **Verified:** Exact binary record size verified on `Item.str` (`0x21be` = `2 + 254 * 34`) and `name.str` (`0x1cb2` = `2 + 216 * 34`).
- **Binary format:**
  - `u16 LE`: `count`
  - `count` fixed-length records of **34 bytes** each: `u16 LE id` + `char[32]` NUL-padded Shift-JIS string (**max 31 bytes + NUL!**).
  - `Item.str`: 254 entries (battle drop/item names; ID 0 = `なし`).
  - `name.str`: 216 entries (battle skill/attack names; ID 0 = `なし`).
  - Remaining 8 `.str` files (`BG.str`, `Helper.str`, `All.str`, `BGM.str`, `CharHead.str`, `Init_All.str`, `result.str`, `Status.str`) are internal ASCII asset/animation ID tables (do NOT translate).

### D. Hardcoded ARM9 `.rodata` Strings (`0x020b0798..0x020b08f5`, 16 strings)
- **Verified:** Exhaustive NUL-terminated Shift-JIS scan (including kanji-only) over ARM9 `.rodata` (`0x020aa000..0x020b1540`) + xref verification.
- **Character name pointer table** (`0x020a16cc..0x020a16f4`, 11 pointers):
  - `0x020a16cc` → `0x020b07c8` `'%NAME%'`
  - `0x020a16d0` → `0x020b07d0` `'シャナ'`
  - `0x020a16d4` → `0x020b07b8` `'キノ'`
  - `0x020a16d8` → `0x020b07c0` `'イリヤ'`
  - `0x020a16dc` → `0x020b07a0` `'大河'`
  - `0x020a16e0` → `0x020b07f0` `'ドクロちゃん'`
  - `0x020a16e4` → `0x020b07b0` `'美琴'`
  - `0x020a16e8` → `0x020b07d8` `'学園キノ'`
  - `0x020a16ec` → `0x020b0800` `'インデックス'`
  - `0x020a16f0` → `0x020b0798` `'春香'`
  - `0x020a16f4` → `0x020b07a8` `'操緒'`
- **Battle result messages** (referenced from `Battle_ResultScene` literal pool at `0x020765d8..0x020765ec`):
  - `0x020b0878` (22 B): `'はレベルアップしました'` (ref `0x020765d8`)
  - `0x020b0890` (24 B): `'は新しい技を習得しました'` (ref `0x020765dc`)
  - `0x020b08ac` (22 B): `'がレベルアップしました'` (ref `0x020765e0`)
  - `0x020b08c4` (6 B): `'%s<br>'` (proves battle results render via `NSC_Message`!)
  - `0x020b08cc` (16 B): `'を手に入れました'` (ref `0x020765e8`)
  - `0x020b08e0` (22 B): `'何も入手しませんでした'` (ref `0x020765ec`)
- **Relocation:** Because all 16 strings are reached through 32-bit RAM pointers (`0x020a16cc..0x020a16f4` and `0x020765d8..0x020765ec`), any English string longer than its original slot can be cleanly relocated to the autoload hook block at `0x020f8760+`.

## 3. Control Codes & Placeholders (**verified** — ARM9 disassembly + full corpus scan)

### `NSC_Message` tags (`.ifb`, `MOJI` non-novel, ARM9 battle results — `0x0205291c..0x02052b70`)
| Tag | Case-insensitive | Effect | Corpus count |
|---|---|---|---|
| `<BR>` / `<br>` | Yes | Line break: aligns pixel cursor `r4+0x90` up to next multiple of 16, resets `x=0`, advances `y += 16` | 7,015 (`.ifb`) + 1,472 (`MOJI`) |
| `<PR>` / `<pr>` | Yes | Page break / pause (`checkPRCommand`) | supported in engine |
| `<C0>`..`<CF>` | Yes | Text palette color index (`0..15`, default `2`; `<C7>` yellow/highlight, `<C6>` red/accent) | 2,476 (`.ifb`) |
| `<SE0>` / `<SE1>` | Yes | Text speech-blip SE off (`0`) / on (`1`) | 2,479 (`.ifb`) |
| `%NAME%` | Exact | Substituted by script engine with player-entered protagonist name | 81 (`.ifb`) + 3 (`MOJI`) + 1 (ARM9) |

### Novel Reader tags (`bunsyou1..7.bin` — `NSC_Image.hpp`, `0x02043d9c..0x02043ec8`)
| Code | Effect | Corpus count |
|---|---|---|
| `<R1>base<R2>ruby<R3>` | Furigana/ruby annotation: draws `base` in `font15` (`15×15`) and centers `ruby` beside it in `font8_1` (`8×8`) | 1,808 triplets |
| `\n` (any byte `<= 0x20`) | Column/line break (`sub r5, r5, #0x1a` = 26 px step); **warning:** raw ASCII space `0x20` triggers a line break in the unpatched novel renderer! | throughout `bunsyou1..7.bin` |

## 4. Fonts & Draw Routines (**verified**)

### A. Main Dialogue & UI Font: `data/newfont.bin` (`NSC_Message.cpp`)
- **Size:** `128,592` bytes = `7,144` glyphs × `18` bytes/glyph.
- **Format:** **12×12 1bpp, column-major**, stored as 9 little-endian `u16` halfwords (144 bits = 12 columns × 12 rows; bit 0 of each 12-bit column is top pixel `y=0`).
- **Character indexing (`0x02053590` & `0x020535e4`):**
  - **2-byte Shift-JIS (`0x81..0x9F`, `0xE0..`):** `width = 12 px` (`0x02052bb4`).
    - `row = (b0 - 0xC5)` if `b0 >= 0xE0` else `(b0 - 0x81)` if `b0 < 0x88` else `(b0 - 0x85)`.
    - `col = (b1 - 0x41)` if `b1 >= 0x80` else `(b1 - 0x40)`.
    - `offset = (row * 188 + col) * 18`.
  - **1-byte Half-Width ASCII (`< 0x81`):** **NATIVELY SUPPORTED!** `width = 6 px` (`0x02052c48`).
    - `0x20` (space) → offset `0` (blank glyph).
    - `0x21..0x7E` → `glyph_idx = ch + 0x213`, `offset = glyph_idx * 18`.
    - **All 94 printable ASCII glyphs (`!` through `~`) are ALREADY drawn in `newfont.bin`** (5×10 inside 6×12 cell; verified by decoding `A`, `a`, `0` and all 94 slots).
- **Pixel-width / buffer sizing (`0x0205350c` & `0x020525bc`):**
  - `NSC_Message` renders strings into 16×16 4bpp sprite blocks (`BlockInfo`), allocating `ceil(pixel_width / 16)` blocks.
  - `0x0205350c` computes total pixel width (`+12` per SJIS, `+6` per ASCII, `<BR>` rounds up to multiple of 16).
  - **Phase 5 VWF opportunity:** Because the glyph blitter (`0x02052d04..0x02052fa4`) already reads column count from `[sp, #0x14]` (pixel-exact, not fixed tile-aligned!), adding a clean proportional VWF for ASCII requires only hooking the width lookup at `0x02052c48`, `0x0205357c`, and `0x020525bc..0x02052724` to read a 96-byte ASCII width table (and upgrading/redesigning the 94 ASCII glyphs in `newfont.bin` if desired).

### B. Light Novel Vertical Reader Fonts: `data/font15_1.bin`, `data/font15_2.bin`, `data/font8_1.bin` (`NSC_Image.hpp`)
- **Sizes & format:**
  - `font15_1.bin`: `496,320` bytes = `4,136` glyphs (`0x1028`, SJIS rows `0x81..0x96`) × `120` bytes (`16×15` 4bpp linear, 8 bytes/row × 15 rows, background nibble `0xC`).
  - `font15_2.bin`: `451,200` bytes = `3,760` glyphs (remaining JIS X 0208 rows up to `0xEA`) × `120` bytes.
  - `font8_1.bin`: `132,352` bytes = `4,136` glyphs × `32` bytes (`8×8` 4bpp, furigana).
- **Draw routine (`0x02043c80..0x020441c0`):**
  - Blits directly into `Main_Gakuen.pack::page_l.ebp` and `page_r.ebp` (256×256 4bpp buffers, pixel data at `+0x4c`, stride 128 bytes/row).
  - Currently **only handles 2-byte Shift-JIS** (skips ASCII `0x21..0x7E`, treats `<= 0x20` as column break) and draws rotated vertical text for holding the DS sideways like a paperback book.
  - **Phase 5 engine plan:** Hook `0x02043d00..0x020441c0` to render 1-byte English proportional text cleanly across the novel pages (either horizontal in book-held-sideways orientation or upright — confirm orientation against `page_l.ebp` / `mn26_sousa1.iba` in Phase 5).

### C. Name Entry System (**verified**)
- **Character grid graphic:** `data/moji.ebp` AND `data/Main_Menu.pack::moji.ebp` (identical 256×128 4bpp EBP, plus `Main_Menu.pack::moji2.ebp` 256×160, plus `Main_Menu_Sub.pack::mn08_00.iba` & `mn08_01.iba`).
- **Character lookup table:** `data/System.pack::mojitrans.bin` (`MOJI`, 1 string mapping grid cells to Shift-JIS characters).
- **Confirmed name display buffer:** `data/System.pack::syujinkou.ebp` (64×16 4bpp).
- **Important:** When localizing name entry to English (A–Z, a–z, 0–9, punctuation), update `mojitrans.bin`, `data/moji.ebp`, `Main_Menu.pack::moji.ebp`, `Main_Menu.pack::moji2.ebp`, AND `Main_Menu_Sub.pack::mn08_00.iba` / `mn08_01.iba` together, and verify save→reload persistence of player-entered names.

### D. Unused Legacy Fonts (**verified**)
- `data/jp.font` (86,964 bytes): 0 references in ARM9 and 0 references in all 234 `.ifb` scripts.
- `NSC_Font.cpp` (`/data/JA_novel.bin` at `0x020ae03c`): file does not exist in NitroFS; dead legacy class.
