# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| `data/newfont.bin` | player's original CX9J ROM | proprietary game asset | no standalone distribution | dialogue and UI | Existing 6 px ASCII. Draw backslash at 5C and copy the less-than glyph into the DEL slot for escaped text. |
| `data/font15_1.bin` | player's original CX9J ROM | proprietary game asset | no standalone distribution | horizontal reader | Generate the first 94 6×12 cells in the build from the player's menu font. No font dump is tracked. Check the final delta with patchaudit. |
| <fonts/Title.ttf> | <url, v1.2> | <OFL 1.1> | <yes, as rendered glyphs> | <typeset.py title cards> | <-> |
