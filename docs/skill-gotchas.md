# Skill Gotchas

Short notes on rough edges encountered while running `translate-retro-game` workflows on this project (for future skill maintenance).

- **CP932 aliases** (`scripts/tbl.py`, `references/pipeline.md` §Extract). Python writes 黑 as EEEC, but the game stores FC4B. Use the spelling on the cartridge in the table. A roundtrip alone can pass with a misleading `[FC]K` in the script.

- **Identity build** (`references/pipeline.md`): Check already-aligned blocks. Dengeki's packer always adds 1–32 bytes of padding to both directories and streams, and reserves the longest distance-1 LZSS token for EOF.

- **DeSmuME QA fork (`qa-6`) JIT crash on `packClose("Main_Gakuen")`:** Under default JIT mode (no `--debugger`), exiting a `Main_Gakuen` scene via `packClose("Main_Gakuen")` after Lua modified `StringPool` / scene-stack handles crashes DeSmuME with `0xC0000005` (exit `3221225477`), whereas the exact same script runs cleanly under `--debugger` (interpreter). Workaround: hop through a `Main_Menu` scene (`Menu_EnvSetting`) instead of closing `Main_Gakuen` so warps run fast under JIT without `--debugger`. (`references/emulator-qa.md`, `references/platform-nds.md`)
- **`emu.py` / `scene_states.py` on Windows PowerShell 5.1:** `Set-Content -Encoding UTF8` writes a UTF-8 BOM that breaks TSV first-column parsing in `scene_states.py` (scene name gets `\ufeff` prefix). Always write `.tsv` files UTF-8 without BOM. (`scripts/scene_states.py`)
- **`references/platform-nds.md`** Check the order of crt0 operations. CX9J clears static BSS after copying autoloads. Raising the BSS end to match the new arena low erases the payload.
- **`references/pipeline.md`** Thousands of full-length debug markers with the same byte sum delay CX9J's StringPool loader past scripted inputs. Vary both fill and length and keep a full-width sample on screen.
- **`references/emulator-qa.md`** A translated pool can lose a bucket used by a debug warp. The transient short-story selector needs an allocated bucket at sum(bytes) modulo 1024 = 896. Combat result shots also need selection by visible ID because the frame varies.
