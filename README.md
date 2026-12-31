# Dengeki Gakuen RPG: Cross of Venus English translation

Unofficial English fan translation of **Dengeki Gakuen RPG: Cross of Venus** (Nintendo DS, ASCII Media Works, 2009 — original `CX9J` release): the source text, graphics recipes, and tools that build the patch.

This repository holds no game data you can play; you need your own dump of the Japanese game. Do not share pre-patched ROMs.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a savestate helps most.

## Translation status

| Part | Status |
|---|---|
| Dialogue, story, side stories, short novels | Translated (all 16 main chapters, 3 S-chapters, and bonus short stories; sideways reader adapted to left-to-right English pages) |
| Menus, items, skills, cards, encyclopedias, tutorials, system messages | Translated (full names kept via narrow letters where lists are tight; unreachable developer menu `Main_Debug.pack` left in Japanese) |
| Title screen, logos, signs, 220 book covers, 125 Core/Unit cards, chapter cards | Translated (generated on the player's ROM from recipes in `gfx/*.tsv`) |
| Name & password entry | Translated (English ABC & QWERTY keyboards, 8-letter names, 13-letter case-insensitive passwords; kana/kanji puzzles rebuilt in English) |
| Videos, voiced lines, credits roll, DS home-menu banner | Translated (opening move plates, all 18 word-tunnel videos, ending credits, and DS banner in English; voiced Japanese audio kept) |

Current progress: [docs/status.md](docs/status.md).

## Base ROM

Apply the patch to (or build from) a clean Japanese dump of **Dengeki Gakuen RPG: Cross of Venus (Japan)** (`DENGEKI-RPG` / `CX9J`):

- **Size:** `134,217,728` bytes (128 MiB)
- **CRC32:** `0F5E3F8F`
- **MD5:** `0fa8666430f41680c96667721b1e46ab`
- **SHA-1:** `fd947cdb785bd793379babed47a8196d8a6c4d5c` (enforced by `rom.sha1`)

## Emulators & known issues

- **Tested in:** DeSmuME (QA fork `qa-6`) and melonDS 1.1 (JIT disabled).
- **Cold boot:** Always start the patched ROM from a cold boot (savestates from the Japanese ROM are incompatible). Existing Japanese `.sav`/`.dsv` saves load with the hero named `"Dengeki"`.
- **Known issues:**
  - Seven encyclopedia book covers (`varupurugisu`, `gakkouwodeyou`, `wesutadhia`, `zefagarudo`, `soukoku`, `tennsinoresipi`, `asurakurainn`) show flat-colour repairs beside the English title where Japanese lettering overlapped background art.
  - Hand-drawn Japanese comic sound-effect lettering (`ゴロゴロ ピ～♪`) drawn across character art in the Chapter 5 Dokuro-chan event CG is kept as part of the original illustration.
  - A tiny 20 px fan-circle emblem on a convention poster (`Rpg_Map_Map014`) has no readable lettering and is left untouched.
  - The unreachable developer menu (`Main_Debug.pack`) is left in Japanese.
  - Honorifics (`-san`, `-kun`, `-chan`, `-sama`, `-sensei`) are kept with Western name order, encyclopedia tabs retain the game's `A, Ka, Sa, Ta, Na, Ha, Ma, Ya, Ra, Wa` data order, and Chapter 6's title intentionally reads *Something-or-Other Tiger* to avoid spoiling its floor puzzle.

## What's here

| Path | What it is |
|---|---|
| `script/` | Every text block: original Japanese and English. Translation fixes go here. |
| `gfx/` | Graphics and video redraw recipes (`*.tsv`, drawn onto the player's ROM at build time). |
| `glossary.md` | Binding names, terms and style rules. |
| `tools/` | Python build chain: extract, insert, lint, QA, release. |
| `tests/` | pytest suite (ROM-dependent tests skip when the ROM is absent). |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress and open bugs; each phase's check and whether it passed. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |
| `.codex/agents/`, `.opencode/agents/` | Subagent types (translator, reviewer, visual QA, playtester, graphics) for Codex and opencode; Claude Code gets them from the plugin. |

## Build from your own dump

Needs Python 3.12+, [ffmpeg](https://ffmpeg.org) on the PATH and your own dump of the Japanese game.

```sh
git clone https://github.com/mtlgames/dengeki-gakuen-rpg-cross-of-venus-en
cd dengeki-gakuen-rpg-cross-of-venus-en
python -m pip install ndspy==4.2.0 numpy pillow numba pytest keystone-engine
# copy your dump to: rom/dengeki.nds
#   (134,217,728 bytes, CRC32 0F5E3F8F, MD5 0fa8666430f41680c96667721b1e46ab,
#    SHA-1 fd947cdb785bd793379babed47a8196d8a6c4d5c; see rom.sha1)
python -X utf8 tools/build.py                          # -> build/dengeki_en.nds
python -X utf8 tools/check.py                          # fast tests + text lint
python -X utf8 tools/check.py --slow                   # includes the full rebuild with a dump
```

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT. The original Japanese text in `script/` is ASCII Media Works' and is included only
so the translation can be checked against it. Dengeki Gakuen RPG: Cross of Venus is (c) ASCII Media Works; this project
is not affiliated with them. Do not share patched ROMs.

The translation was made with extensive AI assistance (Claude by Anthropic, Codex by OpenAI, Gemini by Google). Corrections are very welcome.
