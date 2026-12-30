# Dengeki Gakuen RPG: Cross of Venus English translation

Unofficial English fan translation of **Dengeki Gakuen RPG: Cross of Venus** (Nintendo DS, ASCII Media Works, 2009):
the source text and tools that build the patch.

**Work in progress: there is no playable patch yet.** Once there is one, it will be on [Releases](../../releases).
This repository holds no game data you can play; you need your own dump of the Japanese game.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a savestate
helps most.

## Translation status

| Part | Status |
|---|---|
| Dialogue and story | Not started |
| Menus, items, skills, system messages | Not started |
| Title screen, logos, graphics with text | Not started |
| Name entry | Not started |
| Videos, voiced lines, credits roll | Not started |

Current progress: [docs/status.md](docs/status.md).

## What's here

| Path | What it is |
|---|---|
| `script/` | Every text block: original Japanese and English. Translation fixes go here. |
| `glossary.md` | Binding names, terms and style rules. |
| `tools/` | Python build chain: extract, insert, lint, release. |
| `tests/` | pytest suite (ROM-dependent tests skip when the ROM is absent). |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress and open bugs; each phase's check and whether it passed. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |
| `.codex/agents/`, `.opencode/agents/` | Subagent types (translator, reviewer, visual QA, playtester, graphics) for Codex and opencode; Claude Code gets them from the plugin. |

## Build from your own dump

Needs Python 3.12+ and your own dump of the Japanese game. The current build reconstructs the Japanese ROM byte-for-byte. The `_en` output name is reserved for the translation.

```sh
git clone https://github.com/mtlgames/dengeki-gakuen-rpg-cross-of-venus-en
cd dengeki-gakuen-rpg-cross-of-venus-en
python -m pip install ndspy==4.2.0 pytest
# copy your dump to: rom/dengeki.nds
#   (134217728 bytes, SHA-1 fd947cdb785bd793379babed47a8196d8a6c4d5c; the build refuses any other dump, see rom.sha1)
python -X utf8 tools/build.py --identity               # -> build/dengeki_en.nds
python -X utf8 tools/check.py                          # fast tests
python -X utf8 tools/check.py --slow                   # includes the full rebuild with a dump
```

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT. The original Japanese text in `script/` is ASCII Media Works' and is included only
so the translation can be checked against it. Dengeki Gakuen RPG: Cross of Venus is (c) ASCII Media Works; this project
is not affiliated with them. Do not share patched ROMs.

The translation was made with extensive AI assistance (Claude by Anthropic). Corrections are very welcome.
