# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-31 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics; Western name order (given name first). Owner's standing answer. |
| D2 | 2026-12-31 | Romanization source for names | official art, earlier patch, Hepburn | Official English names where they exist, else an earlier fan patch, else Hepburn without macrons. Owner's standing answer. |
| D3 | 2026-12-31 | Credits | stay Japanese, translate | English. Owner's standing answer. |
| D4 | 2026-12-31 | Abbreviations | engine work first (default), abbreviate | Skill default (not asked): full names and terms, engine work before shortening. |
| D5 | 2026-12-31 | Graphics text left in Japanese | none (default), list | Translate all of it (titles, menus, banners, cards); keep the original Japanese logo only if it has no official English version. Owner's standing answer. |
| D6 | 2026-12-31 | Specs and plans | need approval, pre-approved | Pre-approved: go through every checkpoint without asking. |
| D7 | 2026-12-31 | Existing saves or savestates | - | None provided; build the debug tool as usual. |
| D8 | 2026-12-31 | Review agent | claude, codex, opencode, antigravity | `codex` through the skill's `review_agent.py` (harness setting; it wins over any other entry here). |
| D9 | 2026-12-31 | Publishing | - | (Replaced by D11.) No GitHub release and no change to the repo's visibility: the run ends at a built and verified release zip. |
| D10 | 2026-12-31 | Phase handoff | local checkpoint or push | The unattended harness explicitly requests a commit and push to main at the phase boundary. D9 remains in force. |
| D11 | 2027-01-01 | Publishing v1.0 | - | The owner asked to publish and then clean up: the repo goes public with a GitHub release `v1.0`, then `clean.py` frees the disk. Replaces D9. |

## Defaults chosen while translating

Nobody was there to ask, so these are the project's own choices. The owner can overrule any of them.

| # | Date | Question | Choice and reason |
|---|---|---|---|
| T1 | 2026-12-31 | Name and password entry | English keyboard, ABC and QWERTY pages. Names up to 8 letters, passwords up to 13; the case typed doesn't matter for passwords. A Japanese save loads with the hero named "Dengeki", since its name has no English letters. |
| T2 | 2026-12-31 | Kana and kanji puzzles | Rebuilt so they can be solved in English: chapter 5 levers spell Excalibolg (Ex, c, a, li, bo, l, g), the chapter 6 floor letters spell PALMTOP, chapter 7 passwords are Meioutei, Asura Machina and Belial Doll, the chapter 9 stone reads GUTS. |
| T3 | 2026-12-31 | Short story reader | The DS stays held sideways, as the menus and controls of the reader are drawn. The left page comes first, right on the D-pad turns forward and the scroll bar runs left to right (Japanese books go the other way). 29 letters by 16 lines a page. |
| T4 | 2026-12-31 | Title logo | "Cross of Venus" was already English. The small Japanese line above it reads DENGEKI GAKUEN RPG; the katakana reading below it is gone. |
| T5 | 2026-12-31 | Book titles | Official English titles where one was published, otherwise translated. D5 covers the pictures too: the 220 book covers of the encyclopedia and the 125 Core and Unit cards with a cover on them are lettered in English, title, author, artist and publisher's mark. English that was printed on a cover already stays. On a card, about 50 pixels wide, only the title is lettered; the small print is removed. |
| T6 | 2026-12-31 | Attribute icons | N, F, L, M for Neutral, Fight, Love, Mind: the icons are 16 pixels wide, and the menus spell the words out. |
| T7 | 2026-12-31 | Encyclopedia tabs | The Japanese order stays (it is the order in the data), so the tabs read A, Ka, Sa, Ta, Na, Ha, Ma, Ya, Ra, Wa. |
| T8 | 2026-12-31 | Chapter cards | "Chapter N" with the English title. The foreign readings printed over two titles (Nuit Étoile, Asura Machina) are dropped from the cards. |
| T9 | 2026-12-31 | Recipes, not art | Redrawn pictures are described in `gfx/*.tsv` and drawn on the player's own ROM by the build, so the repo holds no game art. |
| T10 | 2026-12-31 | Dokuro-chan's coarser jokes | The joke stays, in the milder of two possible wordings where school-age characters are the target. |
| T11 | 2026-12-31 | Developer menu (`Main_Debug.pack`) | Not translated: no player can open it. |
| T12 | 2026-12-31 | Word-tunnel videos (`warp*.mods`) | Lettered in English. The project has its own encoder (`tools/mobiclip.py`); the build redraws all 18 from the player's cart and needs ffmpeg and numba for it. |
| T13 | 2026-12-31 | Names too long for a list | One full name everywhere (D4). Where a list is too narrow, the name is drawn in letters 4 or 3 pixels wide (`tools/narrow.py`) instead of being shortened. |
| T14 | 2026-12-31 | Chapter 6 title | "Something-or-Other Tiger" on the banner, the save slot and in the word-tunnel video, since "Palmtop" is the answer to that chapter's floor puzzle. |
| T15 | 2026-12-31 | Opening movie | Its Japanese words are lettered in English: the names of 11 special moves, the line above the title, the club form and the attribute badges; the katakana reading under the title is gone, as on the title screen (T4). `tools/opening.py`, `gfx/video/opening.tsv`. |
| T16 | 2026-12-31 | What may stay Japanese in a picture | Nothing without a D row above that names the picture. `tools/redraw.py check` enforces it: a reason typed into `gfx/survey.tsv` isn't enough. |
