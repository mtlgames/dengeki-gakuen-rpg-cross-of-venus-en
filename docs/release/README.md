# Dengeki Gakuen RPG: Cross of Venus (NDS) — English Translation v{VERSION}

Unofficial English fan translation patch for **Dengeki Gakuen RPG: Cross of Venus**
(Nintendo DS, ASCII Media Works, 2009 — original `CX9J` release, not the later *Special* re-release).

This archive contains only an xdelta3 patch and this README. No game ROM or copyrighted game data is included.
Do not share pre-patched ROMs.

## Translation status

| Part | Status |
|---|---|
| Dialogue, story, side stories, short novels | Translated (all 16 main chapters, 3 S-chapters, and bonus short stories; short story reader rotated left-to-right) |
| Menus, items, skills, cards, encyclopedias, tutorials, system messages | Translated (full names kept via narrow letters where lists are tight) |
| Title screen, logos, signs, 220 book covers, 125 Core/Unit cards, chapter cards | Translated |
| Name & password entry | Translated (English ABC & QWERTY keyboards, 8-letter names, 13-letter case-insensitive passwords; puzzles adapted to English) |
| Opening movie, 18 word-tunnel videos, credits roll, DS home-menu banner | Translated (opening move plates, word tunnels, ending credits, and DS banner in English; voiced dialogue audio remains Japanese) |

## Base ROM & verification

Apply the `.xdelta` patch to a clean, untrimmed Japanese dump of **Dengeki Gakuen RPG: Cross of Venus (Japan)** (`CX9J`):

- **Base ROM:** {BASE}
- **Base ROM MD5:** `0fa8666430f41680c96667721b1e46ab`
- **Patched ROM:** {PATCHED}

## How to patch

Use [xdelta UI](https://www.romhacking.net/utilities/598/), [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher),
[RomPatcher.js](https://www.marcrobledo.com/RomPatcher.js/), or `xdelta3` on the command line:

```sh
xdelta3 -d -s dengeki.nds Dengeki_Gakuen_RPG_EN_v{VERSION}.xdelta dengeki_en.nds
```

## Emulators & cold-boot note

- **Tested in:** DeSmuME (QA fork `qa-6`) and melonDS 1.1 (JIT disabled).
- **Cold boot required:** Start the patched ROM from a fresh cold boot. Savestates created on the Japanese ROM carry old code/VRAM and will break. Existing Japanese `.sav`/`.dsv` save files can be loaded; any Japanese hero name is automatically displayed as `"Dengeki"` because the English name table contains Latin characters only.

## Known issues & translation notes

- **Honorifics & names:** Japanese honorifics (`-san`, `-kun`, `-chan`, `-sama`, `-sensei`) are kept with Western name order. Official English titles and spellings are used where published.
- **Puzzles:** Kana/kanji puzzles are adapted to English (Chapter 5 levers spell `Excalibolg`, Chapter 6 floor tiles spell `PALMTOP`, Chapter 7 passwords are `Meioutei`, `Asura Machina`, and `Belial Doll`, Chapter 9 stone reads `GUTS`). Chapter 6's title intentionally reads *Something-or-Other Tiger* to avoid spoiling its puzzle.
- **Short story reader:** The DS stays held sideways (matching the game's reader controls), with pages reading left-to-right like a western book (left page first, right turns forward).
- **Encyclopedia tabs:** Book/character encyclopedia tabs keep the game's Japanese alphabetical data order (`A, Ka, Sa, Ta, Na, Ha, Ma, Ya, Ra, Wa`).
- **Book covers:** Seven encyclopedia book covers (`varupurugisu`, `gakkouwodeyou`, `wesutadhia`, `zefagarudo`, `soukoku`, `tennsinoresipi`, `asurakurainn`) have flat-colour fills beside the English title where Japanese lettering overlapped background art.
- **Event CG comic SFX:** Hand-drawn Japanese comic SFX (`ゴロゴロ ピ～♪`) integrated into the Chapter 5 Dokuro-chan event illustration is kept intact as part of the artwork.
- **Unreachable debug menu:** The leftover developer menu (`Main_Debug.pack`), which cannot be opened in normal gameplay, is left in Japanese.
- **Voiced lines:** Japanese voice audio (`.ahx`/`.adx`) is kept intact.

## Credits & disclosure

- **Tools & translation:** Dengeki Gakuen RPG English translation project (`mtlgames/dengeki-gakuen-rpg-cross-of-venus-en`, MIT Licence).
- **Fonts used for redrawn graphics & videos:** Fira Sans (OFL 1.1) and Crimson Text (OFL 1.1).
- **AI assistance:** This translation was produced with extensive AI assistance (Claude by Anthropic, Codex by OpenAI, Gemini by Google). Bug reports and wording corrections are very welcome on GitHub.

*Dengeki Gakuen RPG: Cross of Venus* is (c) 2009 ASCII Media Works / Dengeki Gakuen RPG Project. This is an unofficial fan translation and is not affiliated with the copyright holders.
