# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 4. Extract, not started (phase 3 Identity build done 2026-12-31). The current build is Japanese.
- **Done:**
  - Phase 0 (setup): repo wired (hooks, `rom.sha1`, DeSmuME QA fork qa-6), guard canary blocked, smoke boot route `tools/routes/boot.txt` reaches first dialogue (~2,100 frames).
  - Phase 1 (research and recon): full RE notes recorded in `docs/re/README.md`, `docs/re/rom_map.md`, `docs/re/text.md`, and `docs/re/graphics.md`.
    - ARM9 (`759,192` B, uncompressed, no overlays, ITCM/DTCM autoloads, main arena-lo `0x020f8760` with 2 xrefs).
    - `.pack` archive format & custom LZSS (`0x01ffb024`) verified 100% (579/579 `.pack`, 12,820/12,820 entries decompressed with 0 errors).
    - All 4 text containers mapped and verified: 234 `.ifb` constant-pool scripts (8,977 JP strings, incl. ending staff roll in `Main_Talk.pack` and leftover developer debug menu in `Main_Debug.pack`), 597 `MOJI` `.bin` tables (11,532 strings, incl. 7 short novels `bunsyou1..7.bin`, cards, items, skills, Zukan, and `mojitrans.bin`), 2 fixed-width battle `.str` tables (`btl_uni_ini.pack::{Item,name}.str`), and 16 ARM9 `.rodata` battle/result strings (`0x020b0798..0x020b08f5`).
    - Encoding & fonts verified: standard Shift-JIS (CP932) + native 1-byte half-width ASCII (`6 px`, all 94 printable ASCII glyphs already in `data/newfont.bin` 12×12 1bpp column-major) in `NSC_Message`; tags `<BR>`, `<PR>`, `<C0..F>`, `<SE0/1>`, `%NAME%`. Light novel vertical reader (`font15_1/2.bin`, `font8_1.bin`, `<R1>/<R2>/<R3>`) draws onto `page_l/r.ebp` (`0x02043c80`).
    - All 3 custom graphics formats (`.ebp`, `.bpg`/`BPG1`, `.iba`) cracked and pixel-verified; complete graphics-text survey recorded in `docs/re/graphics.md` (incl. duplicate copies across packs and 20 `.mods` FMVs).
  - Phase 2 (debug tool): full cold-boot warp library, save editor, string viewer, and FMV check verified (`scene_states.py regen` 62/62 ok in ~52s, 0 duplicate proof shots).
    - `tools/debug/warp.lua` + `tools/debug/scenes.tsv`: 59 cold-boot warps covering title/menus/config/name entry/save/load/gameover/levelup/ending/debug menu, all pause submenus, school hub (library, bookshelf, short novel list/reader/menu, tutorials, item/card shops, casino + 3 minigames), all 4 Zukan screens (unlocked with entry opened), battles (select/normal/boss), maps, and all 16 main chapters + 3 S-chapters, plus `GOD=1`, `NOENC=1`, `FAST=1`, and instant RAM `unlock_all`.
    - `tools/debug/save.py` + `tools/debug/save_layout.md` + `work/saves/{base_school,edited_rich,edited_low}.dsv`: NitroSDK `SVC_GetCRC16(0xA5C3)` dual-mirrored BackupRom save inspector/editor; all 3 `.dsv` fixtures boot cleanly from title -> Continue -> Slot 1 into `Walk`.
    - `tools/debug/msgview.lua`: hooks `NSC_Message::changeMessage` (`0x02052264`, `--debugger`), injects arbitrary hex-encoded strings via a reusable `StringPool` slot, logs `TEXT <id>`, captures PNGs, and auto-rewinds savestate for unlimited strings per cold boot.
    - FMV playback (`VoiceDebugTest`): `opening.mods`, `ending.mods`, and `warp01.mods` inspected and documented in `docs/re/graphics.md` (no spoken dialogue lines; `warp*.mods` have baked-in zooming JP title/keyword tunnels).
  - Phase 3 (identity build): `python -X utf8 tools/build.py --identity` rebuilt 579 packs and recompressed all 12,820 entries, including 234 IFB scripts, 597 MOJI tables and both battle text tables. NitroFS rebuild matched all 134,217,728 bytes (SHA-1 `fd947cdb785bd793379babed47a8196d8a6c4d5c`, 22.8 s). Cold-boot smoke passed through name entry to Kizuna's first dialogue (`work/qa/smoke/final.png`). Keep this target independent of translation edits.
- **Next:** phase 4 (Extract). Use `tools/pack.py` and `tools/text_formats.py` for the packed text, plus the ARM9 strings in `docs/re/text.md`. Build the table codec and script files, distinguish identifiers from visible text, and prove byte roundtrips and full range coverage. Phase 3 treats string values as bytes and leaves ARM9 intact.
- **Open bugs:** none.
- **Waiting on the user:**
  - non-blocking: keyboard input in the DeSmuME window (`tools/desmume/desmume-qa/DeSmuME.exe`) is not checked, since this ran unattended; scripted input works.
  - non-blocking: 220 real Dengeki Bunko light novel cover art thumbnails (`Main_Zukan_book*.pack`) and 129 miniaturized cover Core/Unit cards (`Main_Zukan_card2/3.pack`) — proceeding with keeping original Japanese book cover artwork while translating all 100 Ability cards (`Main_Zukan_card1` + `btl_help`) and all UI/menu/banner/tutorial/nameplate graphics.
  - non-blocking: 18 `data/warp*.mods` Mobiclip FMVs contain zooming Japanese keyword/novel-title text baked into video frames (no spoken dialogue); re-encoding `.mods` requires a proprietary Mobiclip encoder, so proceeding with keeping original `.mods` FMVs unless requested otherwise.
