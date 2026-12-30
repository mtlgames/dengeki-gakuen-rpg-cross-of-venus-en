# Skill Gotchas

Short notes on rough edges encountered while running `translate-retro-game` workflows on this project (for future skill maintenance).

- **CP932 aliases** (`scripts/tbl.py`, `references/pipeline.md` §Extract). Python writes 黑 as EEEC, but the game stores FC4B. Use the spelling on the cartridge in the table. A roundtrip alone can pass with a misleading `[FC]K` in the script.

- **Identity build** (`references/pipeline.md`): Check already-aligned blocks. Dengeki's packer always adds 1–32 bytes of padding to both directories and streams, and reserves the longest distance-1 LZSS token for EOF.

- **DeSmuME QA fork (`qa-6`) JIT crash on `packClose("Main_Gakuen")`:** Under default JIT mode (no `--debugger`), exiting a `Main_Gakuen` scene via `packClose("Main_Gakuen")` after Lua modified `StringPool` / scene-stack handles crashes DeSmuME with `0xC0000005` (exit `3221225477`), whereas the exact same script runs cleanly under `--debugger` (interpreter). Workaround: hop through a `Main_Menu` scene (`Menu_EnvSetting`) instead of closing `Main_Gakuen` so warps run fast under JIT without `--debugger`. (`references/emulator-qa.md`, `references/platform-nds.md`)
- **`emu.py` / `scene_states.py` on Windows PowerShell 5.1:** `Set-Content -Encoding UTF8` writes a UTF-8 BOM that breaks TSV first-column parsing in `scene_states.py` (scene name gets `\ufeff` prefix). Always write `.tsv` files UTF-8 without BOM. (`scripts/scene_states.py`)
- **`references/platform-nds.md`** Check the order of crt0 operations. CX9J clears static BSS after copying autoloads. Raising the BSS end to match the new arena low erases the payload.
- **`references/pipeline.md`** Thousands of full-length debug markers with the same byte sum delay CX9J's StringPool loader past scripted inputs. Vary both fill and length and keep a full-width sample on screen.
- **`references/emulator-qa.md`** A translated pool can lose a bucket used by a debug warp. The transient short-story selector needs an allocated bucket at sum(bytes) modulo 1024 = 896. Combat result shots also need selection by visible ID because the frame varies.

- **`references/graphics.md` §Edit:** a picture of mirrored tiles (H flip in the quad list) can be drawn a pixel off by the 3D hardware. Compare redraws in the emulator, not only in the decoder.
- **`references/graphics.md`:** first surveys miss text inside pictures of screens (tutorial pages) and on map backgrounds. Sweep maps in crops at zoom 2, not at half size.
- **`references/graphics.md`:** keep redraws as recipes (area, style, text) that the build applies to the player's ROM. No art in git, a style change is one line, and a check can read the English.
- **`scripts/emu.py` (DeSmuME):** touch input never reaches this game, on the original ROM too. Use the D-pad in routes and warps.
- **`references/platform-nds.md`:** a reader for a DS held sideways needs more than turned text: page order, turning keys and the scroll bar follow the Japanese right-to-left book and live in the script bytecode, not in the ARM9.
- **`scripts/review_agent.py` with codex:** 31 batch reviews and 33 story reviews ran 6 at a time without trouble. Ask for a machine-readable `### Fixes` block (id, weight, new text) and apply it with a script; about 1 in 60 fixes breaks a width or glossary rule.
- **`scripts/hooks/guard_bash.py`:** `python -X utf8 - <<'E'` with any backslash escape is blocked, and an empty heredoc opens the interactive prompt of Python 3.14, which waits for ever in a background shell.
- **`scripts/emu.py` (DeSmuME), `references/emulator-qa.md`:** a `--route` holds the keys of its `-` stretches too, so it overrides a warp script that presses buttons itself. Save a state after the warp and run the route from that. A state taken in this game's card menu crashes the emulator (0xC0000005) when loaded, on the original ROM too.
- **`references/translation.md` §Review:** a story verdict must come from a report on the current text. Verdicts marked `fixed` by hand passed the gate here while the changed chapters had never been read again.
- **`references/graphics.md` §Parallel redraws:** a survey that accepts any typed reason for "kept" hides unfinished work: 349 pictures passed the gate that way. Give each row a state the check can test (redrawn, no Japanese, never loaded, or the number of the owner's ruling) and give videos rows too.
- **`references/graphics.md` §Edit and re-import:** filling erased letters from their neighbours with `np.roll` wraps round the picture and pulls in transparent columns; four graphics agents worked round it before the tool was fixed. Test that art pixels never turn transparent.
- **`references/platform-nds.md`:** `ndspy.rom.NintendoDSRom` keeps several copies of a 128 MB cart (over 1 GB a process). Parallel checks run out of memory; read the file table through `mmap` instead (`tools/gfxsheet.py cart_files`).
- **`references/translation.md` §Review:** names lettered into pictures and videos are outside `batches.py lint`. A close-match test against the script's names found nothing false at a cutoff of 0.88 and catches "Ryuuji" for "Ryuji".
