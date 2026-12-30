# ROM Map, Archives, and Compression

All findings below apply to `rom/dengeki.nds` (`DENGEKI-RPG` / `CX9J`, 128 MiB retail dump).

## 1. Prior Work
- A fan translation patch exists for the later re-release *Dengeki Gakuen RPG: Cross of Venus Special* (not this original `CX9J` release). Per community notes, it translated story/NPC/event/item/card/zukan text and left image-based menus, config/save screens, and battle tutorials in Japanese. No source code or tools are used here; all formats below were reverse-engineered directly from `CX9J`.

## 2. NDS Header & Memory Map (**verified** — parsed directly from `rom/dengeki.nds`)
- **ROM size:** `134,217,728` bytes (`0x8000000`, 128.00 MiB)
- **Used ROM size (header `0x80`):** `0x7a64de0` (122.39 MiB) → **~5.61 MiB** of trailing `0xFF` cart padding available before 128 MiB boundary.
- **Title / Code / Maker / Version:** `'DENGEKI-RPG'` / `'CX9J'` / `'2J'` / `0`
- **Banner (`0xf5c00`):** All 6 language slots (JP/EN/FR/DE/IT/ES) currently hold `'でんげきがくえんRPG\nCross of Venus\nASCII MEDIA WORKS'` (UTF-16LE).
- **Overlays:** None (`OV9 = 0`, `OV7 = 0`). All code lives in `arm9.bin` (and its ITCM/DTCM autoload blocks).
- **ARM9:**
  - ROM offset: `0x4000`, size: `0xb9598` (`759,192` bytes), **uncompressed** (`ndspy.codeCompression.decompress` confirms no BLZ footer).
  - Load address: `0x02000000`, entry point: `0x02000800`.
  - `arm9PostData`: `2106c0de a00b0000 00000000` → `ModuleParams` at `0x02000ba0` (`arm9 + 0xba0`).
- **ARM7:** ROM offset `0xbd600`, size `0x270f0` (`159,984` bytes), RAM `0x02380000`.
- **FNT / FAT:** FNT at `0xe4800` (`0xb49e` bytes); FAT at `0xefe00` (`0x5dc0` bytes = 3,000 entries).

### ModuleParams (`0x02000ba0`) & Autoload Blocks (**verified** — ARM9 crt0 `0x02000898..0x02000908`)
| Field | Offset | Value | Meaning |
|---|---|---|---|
| `autoload_list_start` | `+0x00` | `0x020b9580` | Start of 2-entry autoload table |
| `autoload_list_end` | `+0x04` | `0x020b9598` | End of autoload table |
| `autoload_info_start` | `+0x08` | `0x020b1540` | Start of autoload payload in `arm9.bin` |
| `static_bss_start` | `+0x0c` | `0x020b1540` | Zeroed by crt0 |
| `static_bss_end` | `+0x10` | `0x020f8760` | Main RAM arena lo (`OS_GetInitArenaLo`) |
| `compressed_static_end` | `+0x14` | `0x00000000` | Uncompressed |
| `sdk_version` | `+0x18` | `0x04027536` | NitroSDK 4.2 |

Autoload blocks (12 bytes each at `arm9 + 0xb9580`):
- `[0]` **ITCM**: RAM `0x01ff8000`, size `0x7fe0`, BSS `0x20` (file `0xb1540..0xb9520`) — contains hot `ISLIB`/`ISCRIPT` VM routines and the `.pack` decompressor (`0x01ffb024`).
- `[1]` **DTCM**: RAM `0x027e0000`, size `0x60`, BSS `0x2440` (file `0xb9520..0xb9580`).

### Free Space (**verified** — ARM9 xref scan + ROM header)
- **NitroFS / ROM space:** ~5.61 MiB free between `0x7a64de0` and `0x8000000`. All `.pack` files and standalone data files can be freely rebuilt and resized via NitroFS (`ndsrom.py save()`).
- **Hook RAM (Main RAM for ARM9 code/width tables):**
  - `0x020f8760` (`static_bss_end` / Main RAM arena lo) is referenced in only **2 places** in ARM9: `0x02000bb0` (`ModuleParams + 0x10`) and `0x02005d58` (`OS_GetInitArenaLo` literal).
  - Following `platform-nds.md`, any resident ARM9 hook code/data (e.g., VWF width table + novel horizontal renderer) should be added as a 3rd autoload block loaded at `0x020f8760` with `0x02000bb0` and `0x02005d58` raised to `0x020f8760 + hook_size` (aligned to `0x20`).
  - Note: zero runs inside `arm9.bin` (e.g. `0x020aa8c8..0x020aacf0`, `0x428` bytes) are NOT assumed free without write-watch/xref proof; use the autoload arena mechanism instead.

## 3. NitroFS File Inventory (**verified** — 3,000 files, all flat in `/data`)
| Extension | Count | Total Size | Purpose |
|---|---:|---:|---|
| `.ahx` | 1,829 | 38.84 MiB | CRI ADX/AHX voiced dialogue (`vo_sya_*`, `vo_kiz_*`, etc.) |
| `.pack` | 579 | 39.83 MiB | Custom compressed archives (12,820 inner files total) |
| `.adx` | 566 | 26.83 MiB | CRI ADX BGM (`bgm*`), SE (`sy*`, `e*`, `ke*`), battle voices (`*_vo*`) |
| `.mods` | 20 | 13.97 MiB | Mobiclip FMVs (`opening`, `ending`, `warp01..15`, `warp17_bk/ik/ok`) |
| `.bin` | 4 | 1.15 MiB | Standalone fonts: `font15_1.bin`, `font15_2.bin`, `font8_1.bin`, `newfont.bin` |
| `.font` | 1 | 0.08 MiB | `jp.font` (86,964 bytes; 0 xrefs in ARM9 or `.ifb` — **unused legacy font**) |
| `.ebp` | 1 | 0.02 MiB | `moji.ebp` (16,460 bytes; byte-identical duplicate of `Main_Menu.pack::moji.ebp`) |

## 4. `.pack` Archive Format (**verified** — 579/579 files, 12,820/12,820 entries parsed with 0 errors)
Engine: `ISLIB` / `ISCRIPT` / `NSLIB` (C++ RTTI and `__FILE__` strings are intact in `arm9.bin`).

Header (12 bytes, **big-endian**):
- `0x00`: `u32 BE` = `0` (always 0 across all 579 files)
- `0x04`: `u32 BE` = `file_count`
- `0x08`: `u32 BE` = `data_start` (32-byte aligned)

Directory entries (`file_count` entries starting at `0x0C`, **little-endian**):
- `u16 LE`: `name_len`
- `char[name_len]`: ASCII filename (no NUL)
- `u16 LE`: `flags` (always `0` across all 12,820 entries)
- `u32 LE`: `comp_type` (always `2` across all 12,820 entries)
- `u32 LE`: `stored_size` (32-byte aligned compressed payload size; data slices are sequential from `data_start`)
- `u32 LE`: `uncomp_size` (exact decompressed size)

Padding between end of directory and `data_start` is filled with `0xFF` bytes (verified on all 579 files). Advance by `32 - (end % 32)` bytes. All 27 already-aligned directories have a full extra block.

Inner file breakdown across all 579 `.pack` files:
- `.iba`: 9,499 (NDS 3D-textured sprite/UI/BG/CG animations)
- `.bin`: 2,333 (597 `MOJI` text containers + 1,736 binary battle/map/effect data files)
- `.eff`: 629 (battle effect/animation data)
- `.ifb`: 234 (`ISCRIPT` compiled bytecode + constant-pool scripts)
- `.bpg`: 108 (tiled 8bpp battle card/icon images, `BPG1`)
- `.str`: 10 (battle string tables; 2 contain Japanese: `Item.str`, `name.str`)
- `.ebp`: 6 (4bpp/8bpp raw bitmap buffers with 16-color RGBA palette)
- `.ef`: 1 (0-byte dummy file `btl_ene_02_boss01.pack::effect02.ef`)

## 5. `.pack` Compression Format (`comp_type = 2`) (**verified** — ARM9 ITCM `0x01ffb024` + 12,820/12,820 exact-length decompressions)
Disassembled from ITCM `0x01ffb024..0x01ffb13c` (called by `ScriptEngine_File.cpp` at `0x02036738`):
- **First flag byte:** `flags = *src++`; high nibble is always `0x8` (tag nibble, ignored by decompressor); **only the low 4 bits** are read MSB-first (`mask = 0x08, 0x04, 0x02, 0x01`).
- **Subsequent flag bytes:** `flags = *src++`; **all 8 bits** are read MSB-first (`mask = 0x80 .. 0x01`).
- **Bit = 1 (literal):** `*dst++ = *src++`.
- **Bit = 0 (backreference / EOF):** read `u16 LE` `token = src[0] | (src[1] << 8); src += 2`:
  - If `token == 0xFFFF`: **end of stream** (return bytes written).
  - Otherwise:
    - `length = (token >> 12) + 2` (range `2..17`)
    - `disp = 0x1000 - (token & 0x0FFF)` (range `1..4096`; `0x0FFF` = 1 byte back)
    - Copy `length` bytes byte-by-byte from `dst - disp` (supports RLE overlap; reads past start of buffer are not used in valid streams).
- Stored payload uses the same strict next-boundary rule as the directory. Even the empty `effect02.ef` has a 32-byte stream beginning with `80 FF FF`.
- **Encoder verified by phase 3.** `tools/pack.py` greedily takes the longest match in the preceding 4,096 bytes, preferring the nearest on ties and allowing overlap. Shorten a 17-byte match at distance 1 to 16 after choosing it, since `0xFFFF` signals EOF. This reproduces all 12,820 stored streams byte-for-byte.

## 6. Leftover Developer Debug Menu (**verified** — parsed `Main_Debug.pack` & `System.pack`)
- `data/Main_Debug.pack::script.ifb` contains a complete developer debug suite (11 classes, 2,353 JP strings):
  - `DebugMenu` (`テストメニュー`)
  - `ChapterSelectStart` (`章別開始` — jump to any chapter)
  - `MAPSelectStart` (`ＭＡＰ確認選択` — jump to any map)
  - `BattleSelectStart` (jump to any battle)
  - `CardDebugTest`, `CharDebugTest`, `PictureDebugTest`, `SpriteTest`, `VoiceDebugTest`
- `data/System.pack::script.ifb` (`Main` class) directly references `Main_Debug`, `Debug`, `Debug_AddHeroin`, `Debug_LevelUp`, `Debug_getWazaExp`, and `m_GD_Debug_BattleSwitch`. This is the primary entry point for Phase 2's debug/warp tool.
