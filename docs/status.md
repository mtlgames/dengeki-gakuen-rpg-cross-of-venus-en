# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 7. Insert, fit, check, not started (phase 6 passed 2026-12-31). `build/dengeki_en.nds` is fully English: script, name entry and pictures.
- **Done:**
  - Phases 0-5: setup, recon, debug tool (59 cold-boot warps), identity build, extraction, marker build. Facts are in `docs/re/`; the marker gate `tools/marker.py --check` still passes with the wider save slot (35 letters) and the sideways story pages (29 × 16).
  - Phase 6 (translate): proof is `python -X utf8 tools/translation_check.py`, about 40 s.
    - Script: 10,657 English rows in `script/*.tsv`, unwrapped; the build wraps them (`tools/entext.py`, box sizes in `docs/boxes.tsv`). The 7 rows the build counts as "still Japanese" are the cursor arrow `→`. The developer menu (`debug` rows) is not translated (T11).
    - Reviews by codex: 31 batch reviews (376 entries changed) and a story pass over all 33 chapters (about 125 changed, 9 suggestions declined with the reason in `work/qa/story/verdicts/`). No Critical or Important finding is open. The pass caught four memos of the chapter 14 counting puzzle that had lost their sounds.
    - Name and password keyboard in English, names of 8 letters, passwords of 13 (`tools/keyboard.py`, `docs/re/keyboard.md`).
    - Short stories read sideways like a western book: left page first, right turns forward (`tools/reader.py`, `docs/re/reader.md`).
    - Pictures: `gfx/survey.tsv` lists 1,110, of which 713 are redrawn and 397 kept with a reason. Recipes in `gfx/*.tsv`, drawn on the player's ROM by the build (`docs/re/graphics.md` §4).
- **Next:** phase 7. Set its `check` in `docs/status.json`. Suggested parts: `tools/check.py`, `tools/translation_check.py`, a `romdiff.py` run that allows only the packs, the font, `arm9.bin` and the file table to change, and `docs/polish.md` ticked. After that phase 8, the QA tour.
- **To look at in phase 8** (not checked in the emulator yet):
  - all 59 warp scenes load on the English build and were looked at once, small (`work/qa/en_states/`); the full tour with verdicts is still to come;
  - the accepted passwords typed at the chapter 7 doors, an 8-letter name after save and reload, `%NAME%` in dialogue with 8 letters;
  - the reader's bookmark, last page and left-handed setting;
  - where money, coins and play time sit beside the English labels on the pause menu;
  - tiny lettering in the tutorial thumbnails (15_1 and the card strips are barely readable; so were the originals).
- **Known limits of the tools:** `tools/ifb_asm.py --check` can't decode 31 of 791 script classes (opcodes above 0x81, map classes only). The build copies their code unchanged. Touch input can't be scripted in `emu.py`.
- **Open bugs:** none.
- **Waiting on the user:**
  - non-blocking: keyboard input in the DeSmuME window (`tools/desmume/desmume-qa/DeSmuME.exe`) is not checked, since this ran unattended; scripted input works.
  - non-blocking: the 220 photos of Japanese book covers in the encyclopedia and the 129 Core and Unit cards made from them stay Japanese. They show the published books.
  - non-blocking: 18 `data/warp*.mods` videos (8 s each, on entering a world) have Japanese words flying through a tunnel. No free encoder for the format is known, so they stay as they are.
  - non-blocking: the project's own choices are listed as T1 to T12 in `docs/decisions.md`; any of them can be overruled.
