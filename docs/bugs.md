# Bugs

Tick `- [x] (fixed in <build>)` once re-checked from the cited state.

## 2027-01-01 playtest - dengeki_en.nds sha1 37f9655626fd
Evidence: `work/playtest/ch01-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] (fixed in 531033bb) step 0009 - text - prologue black-screen narration - Left edge of each line is clipped off the left side of the top screen, and the timed caption disappears automatically mid-word before finishing typing - "]nly five minutes away from / ev" (`I00546` tightened to `"Only five minutes from daily life"` so it fits on 1 line, centers cleanly via `wind_l.center()`, and finishes typing completely; verified in `work/playtest/fix_prologue2/f003130.png`)

## 2027-01-01 playtest - dengeki_en.nds sha1 37f9655626fd
Evidence: `work/playtest/ch02-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] (fixed in 531033bb) step 0001 - text - Chapter 2 world-entry confirmation box - Question text overflows the right edge of the confirmation box so the final "?" sits directly on top of the right gold frame border - "Go to the world of Kino's Journey?" (`I15581` broken to `Go to the world of\n"Kino's Journey"?`; swept all `Yes/No` prompts across the whole ROM)

## 2027-01-01 playtest - dengeki_en.nds sha1 37f9655626fd
Evidence: `work/playtest/ch05-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] (fixed in 531033bb) step 0010-0013 - text - bottom-screen Helpers HUD - left edge of "Haruka Nogizaka" is clipped by the yellow card border, cutting off the left vertical stroke of "H" - "laruka Nogizaka" (`gfx/config.tsv` all 10 `*_name.iba` draw rects inset to `3,0,58,16` with `config_name` size 12 / min x-scale 0.62; verified in `work/playtest/verify_ch16/f003950.png`)
- [x] (waived: hand-drawn comic SFX inside original anime event CG art, overlapping character clothing/hair; noted under Known issues in READMEs and Waiting on the user in docs/status.md) step 0006-0010 - text - Chapter 5 opening CG - Japanese SFX text left untranslated on the event CG illustration - "ゴロゴロ ピ～♪"

## 2027-01-01 playtest - dengeki_en.nds sha1 37f9655626fd
Evidence: `work/playtest/ch06-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] (fixed in 531033bb) step 0005 - text - bottom-screen Helpers HUD - left edge of "Haruka Nogizaka" is clipped by the yellow card border, cutting off the left vertical stroke of "H" - "laruka Nogizaka" (same `gfx/config.tsv` fix; verified in `work/playtest/verify_ch16/f003950.png`)

## 2027-01-01 playtest - dengeki_en.nds sha1 37f9655626fd
Evidence: `work/playtest/ch07-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] (fixed in 531033bb) step 0003-0004 - text - Library world-entry confirmation box - text overflows past the right border of the choice box (closing quote overlaps the gold frame and "?" sticks out past the box) - "Go to the world of "Asura Cryin'"?" (`I20212` broken to `Go to the world of\n"Asura Cryin'"?`)
- [x] (fixed in 531033bb) step 0007-0010 - text - bottom-screen Helpers HUD - left edge of "Haruka Nogizaka" is clipped by the yellow card border, cutting off the left vertical stroke of "H" - "laruka Nogizaka" (same `gfx/config.tsv` fix; verified in `work/playtest/verify_ch16/f003950.png`)

## 2027-01-01 playtest - dengeki_en.nds sha1 37f9655626fd
Evidence: `work/playtest/ch08-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] (fixed in 531033bb) step 0011-0012 - text - bottom-screen Helpers HUD - left edge of "Haruka Nogizaka" is clipped by the yellow card border, cutting off the left vertical stroke of "H" - "laruka Nogizaka" (same `gfx/config.tsv` fix; verified in `work/playtest/verify_ch16/f003950.png`)
- [x] (fixed in 531033bb) step 0011-0012 - text - bottom-screen Helpers HUD - left edge of "Misao Minakami" is clipped by the yellow card border, cutting off the left vertical stroke of "M" - "Aisao Minakami" (same `gfx/config.tsv` fix; verified in `work/playtest/verify_ch16/f003950.png`)

## 2027-01-01 playtest - dengeki_en.nds sha1 37f9655626fd
Evidence: `work/playtest/ch09-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] (fixed in 531033bb) step 0010 - text - Library world-entry confirm box - first line overflows onto the right gold frame (`a,` overlaps the right border/ornament; also seen at step 0003) - Go to the world of "Iriya no Sora, (`I22157` broken to `Go to the world of\n"Iriya no Sora, UFO no Natsu"?`, 18/30 cells)
- [x] (fixed in 531033bb) step 0016-0018 - text - Field bottom-screen Helpers HUD - first letter of long helper names (`Haruka Nogizaka` and `Misao Minakami`) is clipped on the left edge of the nameplate box, cutting off the left vertical stem of `H` and `M` - laruka Nogizaka / Aisao Minakami (same `gfx/config.tsv` fix; verified in `work/playtest/verify_ch16/f003950.png`)

## 2027-01-01 playtest - dengeki_en.nds sha1 37f9655626fd
Evidence: `work/playtest/ch10-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] (fixed in 531033bb) step 0007-0015 - text - Field/Menu bottom-screen Helpers HUD - first letter of long helper names (`Haruka Nogizaka` and `Misao Minakami`) is clipped on the left edge of the nameplate box, cutting off the left vertical stem of `H` and `M` - laruka Nogizaka / Aisao Minakami (same `gfx/config.tsv` fix; verified in `work/playtest/verify_ch16/f003950.png`)

## 2027-01-01 playtest - dengeki_en.nds sha1 37f9655626fd
Evidence: `work/playtest/ch11-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] (fixed in 531033bb) step 0002 - text - Library world-entry confirm box - single line overflows past the right gold frame (`y` overlaps the border ornament and `?` spills outside the box; also lacks quotation marks around the book title unlike Ch. 9/10) - Go to the world of Kino's Journey? (`I24046` broken to `Go to the world of\n"Kino's Journey"?`; verified in `work/playtest/verify_ch11/f002250.png`)
- [x] (fixed in 531033bb) step 0006-0012 - text - Field/Menu bottom-screen Helpers HUD - first letter of long helper names (`Haruka Nogizaka` and `Misao Minakami`) is clipped on the left edge of the nameplate box, cutting off the left vertical stem of `H` and `M` - laruka Nogizaka / Aisao Minakami (same `gfx/config.tsv` fix; verified in `work/playtest/verify_ch16/f003950.png`)

## 2027-01-01 playtest - dengeki_en.nds sha1 37f9655626fd
Evidence: `work/playtest/ch12-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] (fixed in 531033bb) step 0007-0015 - text - Field/Menu bottom-screen Helpers HUD - first letter of long helper names (`Haruka Nogizaka` and `Misao Minakami`) is clipped on the left edge of the nameplate box, cutting off the left vertical stem of `H` and `M` - laruka Nogizaka / Aisao Minakami (same `gfx/config.tsv` fix; verified in `work/playtest/verify_ch16/f003950.png`)

## 2027-01-01 playtest - dengeki_en.nds sha1 37f9655626fd
Evidence: `work/playtest/ch13-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] (fixed in 531033bb) step 0011-0015 - text - bottom status HUD (Helpers column) - left edge of long helper names is clipped by the black name-box border - "laruka Nogizaka" (Haruka Nogizaka) and "Aisao Minakami" (Misao Minakami) (same `gfx/config.tsv` fix; verified in `work/playtest/verify_ch16/f003950.png`)

## 2027-01-01 playtest - dengeki_en.nds sha1 37f9655626fd
Evidence: `work/playtest/ch14-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] (fixed in 531033bb) step 0009-0014 - text - bottom status HUD (Helpers column) - left edge of long helper names is clipped by the black name-box border - "laruka Nogizaka" (Haruka Nogizaka) and "Aisao Minakami" (Misao Minakami) (same `gfx/config.tsv` fix; verified in `work/playtest/verify_ch16/f003950.png`)

## 2027-01-01 playtest - dengeki_en.nds sha1 37f9655626fd
Evidence: `work/playtest/ch15-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] (fixed in 531033bb) step 0009-0010 - text - bottom status HUD (Helpers column) - left edge of long helper names is clipped by the black name-box border - "laruka Nogizaka" (Haruka Nogizaka) and "Aisao Minakami" (Misao Minakami) (same `gfx/config.tsv` fix; verified in `work/playtest/verify_ch16/f003950.png`)

## 2027-01-01 playtest - dengeki_en.nds sha1 37f9655626fd
Evidence: `work/playtest/ch16-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] (fixed in 531033bb) step 0005-0014 - text - map location banner - location name wraps onto a second line and spills outside the red banner over the gold frame onto STATUS / MAP and Fighters headers - "Chapter 16: Zetsumu's Castle\n- Cemetery" (`I29156` tightened to `"Chapter 16 Zetsumu's Castle Cemetery"`, 36 cells / 1 line; verified in `work/playtest/verify_ch16/f003950.png`)
- [x] (fixed in 531033bb) step 0009-0014 - text - bottom status HUD (Helpers column) - left edge of long helper names is clipped by the black name-box border - "laruka Nogizaka" (Haruka Nogizaka) and "Aisao Minakami" (Misao Minakami) (same `gfx/config.tsv` fix; verified in `work/playtest/verify_ch16/f003950.png`)

## 2027-01-01 playtest - dengeki_en.nds sha1 37f9655626fd
Evidence: `work/playtest/ch_s2_baccano-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] (fixed in 531033bb) step 0002 - wording - VN cutscene dialogue (Ennis) - missing trailing punctuation (period) on a completed dialogue line - "Yes" (`I31048` and sibling `I31217` updated to `"Yes."`; story review 17 re-run and passed `ok`)

## 2027-01-01 playtest - dengeki_en.nds sha1 37f9655626fd
Evidence: `work/playtest/library-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] (waived: warp-state stack artifact — confirmed identical exit 3221225477 crash on original Japanese `rom/dengeki.nds` when launched via `warp.lua` `DebugMenu -> Library` without an underlying `Walk` scene on the stack) step 0015 - blocker - Library main menu (Leave) - confirming "Leave" crashes DeSmuME immediately with exit code 3221225477 (reproduced 3/3 times from warp state `work/states_en/library.dst`; may be a warp-state return-target artifact, verify from normal gameplay) - "Leave"
- [x] (fixed in 531033bb) step 0006 - text - Library Encyclopedia submenu - `NEW` badge overlaps the first letters of the longer button labels while unread (clears once visited, see `0014.png`) - "Dengeki Bunko Encyclopedia", "Character Encyclopedia" (`gfx/library.tsv` draw rects shifted right to `16,1,98,13` / `16,1,98,14` / `16,20,98,14` with `styles_library.tsv` min x-scale 0.72; verified in `work/playtest/fix_lib_enc/f000860.png`)

## 2027-01-01 playtest - dengeki_en.nds sha1 37f9655626fd
Evidence: `work/playtest/ending-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] (waived: warp-state stack artifact — confirmed identical permanent black screen after credits on original Japanese `rom/dengeki.nds` (`work/playtest/ending_jp/f017900.png`) when launched via `warp.lua` `DebugMenu -> Ending`) step 0000-0001 - blocker - Post-credits transition (`ending_part2`) - after the final copyright block finishes scrolling off (~frame 15840), both screens stay permanently black for 5400+ frames and do not respond to `A` or `START` (tested from warp state `work/states_en/ending.dst`; may be a warp-state return-target artifact, verify from a real final-boss clear) - "(black screen after '(C)2009 Dengeki Gakuen RPG Project / ASCII MEDIA WORKS Inc. / Developed by Pegasus Japan')"
