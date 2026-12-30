# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool, not started (phase 1 Research and recon done 2026-12-31). No build yet.
- **Done:**
  - Phase 0 (setup): repo wired (hooks, `rom.sha1`, DeSmuME QA fork qa-6), guard canary blocked, smoke boot route `tools/routes/boot.txt` reaches first dialogue (~2,100 frames).
  - Phase 1 (research and recon): full RE notes recorded in `docs/re/README.md`, `docs/re/rom_map.md`, `docs/re/text.md`, and `docs/re/graphics.md`.
    - ARM9 (`759,192` B, uncompressed, no overlays, ITCM/DTCM autoloads, main arena-lo `0x020f8760` with 2 xrefs).
    - `.pack` archive format & custom LZSS (`0x01ffb024`) verified 100% (579/579 `.pack`, 12,820/12,820 entries decompressed with 0 errors).
    - All 4 text containers mapped and verified: 234 `.ifb` constant-pool scripts (8,977 JP strings, incl. ending staff roll in `Main_Talk.pack` and leftover developer debug menu in `Main_Debug.pack`), 597 `MOJI` `.bin` tables (11,532 strings, incl. 7 short novels `bunsyou1..7.bin`, cards, items, skills, Zukan, and `mojitrans.bin`), 2 fixed-width battle `.str` tables (`btl_uni_ini.pack::{Item,name}.str`), and 16 ARM9 `.rodata` battle/result strings (`0x020b0798..0x020b08f5`).
    - Encoding & fonts verified: standard Shift-JIS (CP932) + native 1-byte half-width ASCII (`6 px`, all 94 printable ASCII glyphs already in `data/newfont.bin` 12×12 1bpp column-major) in `NSC_Message`; tags `<BR>`, `<PR>`, `<C0..F>`, `<SE0/1>`, `%NAME%`. Light novel vertical reader (`font15_1/2.bin`, `font8_1.bin`, `<R1>/<R2>/<R3>`) draws onto `page_l/r.ebp` (`0x02043c80`).
    - All 3 custom graphics formats (`.ebp`, `.bpg`/`BPG1`, `.iba`) cracked and pixel-verified; complete graphics-text survey recorded in `docs/re/graphics.md` (incl. duplicate copies across packs and 20 `.mods` FMVs).
- **Next:** phase 2 (Debug tool). Investigate `data/System.pack::script.ifb` (`Main` class) and `data/Main_Debug.pack::script.ifb` (`DebugMenu`, `ChapterSelectStart`, `MAPSelectStart`, `BattleSelectStart`) to build `tools/debug/warp.lua`, `tools/debug/scenes.tsv`, string viewer, and `--sav-cases` save tests, then pass `scene_states.py regen`. Also check `.mods` FMVs (`opening.mods`, `ending.mods`, `warp*.mods`) for voiced lines or drawn JP text via warp.
- **Open bugs:** none.
- **Waiting on the user:**
  - non-blocking: keyboard input in the DeSmuME window (`tools/desmume/desmume-qa/DeSmuME.exe`) is not checked, since this ran unattended; scripted input works.
  - non-blocking: 220 real Dengeki Bunko light novel cover art thumbnails (`Main_Zukan_book*.pack`) and 129 miniaturized cover Core/Unit cards (`Main_Zukan_card2/3.pack`) — proceeding with keeping original Japanese book cover artwork while translating all 100 Ability cards (`Main_Zukan_card1` + `btl_help`) and all UI/menu/banner/tutorial/nameplate graphics.
