# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 7. Insert, fit, check, not started (phase 6 passed 2026-12-31). In `build/dengeki_en.nds` the script, name entry, menus, signs and word-tunnel videos are English; the 349 pictures of Japanese book covers are not (see Open work).
- **Done:**
  - Phases 0-5: setup, recon, debug tool (59 cold-boot warps), identity build, extraction, marker build. Facts are in `docs/re/`; the marker gate `tools/marker.py --check` still passes with the wider save slot (35 letters) and the sideways story pages (29 × 16).
  - Phase 6 (translate): proof is `python -X utf8 tools/translation_check.py`, about 40 s.
    - Script: 10,657 English rows in `script/*.tsv`, unwrapped; the build wraps them (`tools/entext.py`, box sizes in `docs/boxes.tsv`). The 7 rows the build counts as "still Japanese" are the cursor arrow `→`. The developer menu (`debug` rows) is not translated (T11).
    - Reviews by codex: 31 batch reviews (376 entries changed) and a story pass over all 33 chapters by `tools/story_review.py`. Every chapter was read again after its last change, and each verdict is the report's own assessment of the exact text it read (`work/qa/story/reports/`). After any script edit: `story_review.py export`, then `run` (2-3 minutes a chapter, 6 at a time). Declined suggestions with reasons: `docs/story-declined.md`.
    - Names: one full name everywhere, from `script/names.txt`. Names too wide for a list are drawn in narrow letters (`tools/narrow.py`), seen working in the card shop.
    - Word tunnels: all 18 `data/warp*.mods` are lettered in English (`tools/warp.py`, `gfx/video/warp.tsv`). All decode cleanly; video 01 was watched in the game.
    - Name and password keyboard in English, names of 8 letters, passwords of 13 (`tools/keyboard.py`, `docs/re/keyboard.md`).
    - Short stories read sideways like a western book: left page first, right turns forward (`tools/reader.py`, `docs/re/reader.md`).
    - Pictures: `gfx/survey.tsv` lists 1,110, of which 713 are redrawn and 397 kept with a reason (349 of those are the covers below). Recipes in `gfx/*.tsv`, drawn on the player's ROM by the build (`docs/re/graphics.md` §4).
- **Open work from the phase 6 review** (`translation_check.py` doesn't fail on these: it accepts any survey row with a reason):
  - Book covers: 220 encyclopedia covers (`Main_Zukan_book*`) and 129 Core and Unit cards made from them (`Main_Zukan_card2`, `card3`) still show Japanese titles. D5 says to translate cards, and nobody has granted an exception. The tools are ready and unused: `cover:` in `tools/redraw.py` copies a cover's redraw onto its card, and pixel letters (`tiny`, `pixel3`, `pixel4`) are there for small print. Ruler sheets are in `work/gfx/covers1/`, the match of cards to covers in `work/gfx/covers/fit.tsv`.
  - Small lettering: six card names on a tutorial picture (`gfx/guide2.tsv:314-319`) are 4.8 px type and smudge; redraw them in pixel letters. The review also counted 86 places where a redraw may not cover the original strokes; nobody has gone through them yet.
- **Next:** phase 7. Set its `check` in `docs/status.json`. Suggested parts: `tools/check.py`, `tools/translation_check.py`, a `romdiff.py` run that allows only the packs, the font, `arm9.bin` and the file table to change, and `docs/polish.md` ticked. After that phase 8, the QA tour.
- **To look at in phase 8** (not checked in the emulator yet):
  - all 59 warp scenes load on the English build and were looked at once, small (`work/qa/en_states/`); the full tour with verdicts is still to come;
  - the accepted passwords typed at the chapter 7 doors, an 8-letter name after save and reload, `%NAME%` in dialogue with 8 letters;
  - the other 17 word tunnels, and the card list, book list and battle lists with their longest names in narrow letters (a state saved in the card menu crashes the emulator when loaded, on the original ROM too: go there from a cold boot);
  - the reader's bookmark, last page and left-handed setting;
  - where money, coins and play time sit beside the English labels on the pause menu;
  - tiny lettering in the tutorial thumbnails (15_1 and the card strips are barely readable; so were the originals).
- **Known limits of the tools:** `tools/ifb_asm.py --check` can't decode 31 of 791 script classes (opcodes above 0x81, map classes only). The build copies their code unchanged. Touch input can't be scripted in `emu.py`.
- **Open bugs:** none.
- **Waiting on the user:**
  - non-blocking: keyboard input in the DeSmuME window (`tools/desmume/desmume-qa/DeSmuME.exe`) is not checked, since this ran unattended; scripted input works.
  - non-blocking: may the 349 pictures of published Japanese book covers (encyclopedia, Core and Unit cards) stay as printed? Without a yes they are to be lettered in English (Open work).
  - non-blocking: the project's own choices are listed as T1 to T14 in `docs/decisions.md`; any of them can be overruled.
