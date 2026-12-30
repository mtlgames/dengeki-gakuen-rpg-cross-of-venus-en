# Original string inventory

Run `python -X utf8 tools/extract.py --check` from the repo root. It verifies the dump hash, rebuilds the inventory from the cartridge and checks the two codec tables and every TSV column except editable English. It also rejects English on protected data. The slow test suite includes this check. Use `--write` for initial generation. It refuses to overwrite a differing script file.

| Script | ID prefix | Slots | Payload bytes | text | ascii | data |
|---|---|---:|---:|---:|---:|---:|
| ifb.tsv | I | 42,893 | 803,448 | 8,967 | 22 | 33,904 |
| moji.tsv | M | 11,532 | 303,920 | 3,527 | 60 | 7,945 |
| battle.tsv | B | 470 | 5,613 | 465 | 5 | 0 |
| arm9.tsv | A | 17 | 182 | 15 | 0 | 2 |
| banner.tsv | T | 6 | 528 | 6 | 0 | 0 |
| **All** | | **54,918** | **1,113,691** | **12,980** | **87** | **41,851** |

## Reading the script

Each UTF-8 line has 12 literal tab-separated fields. Split without CSV quoting or stripping whitespace. Edit only `en`. Preserve the full-width space and ASCII blanks in `jp`. IDs follow the original file and pool order within each format. Keep separate slots even when the text repeats.

- `pack` is the stem of `data/<pack>.pack`. `member` identifies the unpacked file. All `offset` values are **byte offsets within the original member**, ARM9 image or banner. `bytes` excludes length words, terminators and padding. Find entries by owner and slot when resizing.
- IFB `owner` combines the zero-based class ordinal and class name. Some names repeat in the same archive. `slot` is the zero-based pool index. Keep the order and write the new class sizes with `write_ifb`.
- MOJI `slot` indexes the pointer array. `ref` locates the little-endian pointer in the original member. Battle `slot` indexes a 34-byte record, `ref` is its numeric key, and the name has a 31-byte budget plus NUL.
- ARM9 `owner` selects the name table or result literals. `slot` indexes that table, and `ref` is the absolute address of the pointer word. Add the load base to `offset` to get its original target.
- Banner `owner` gives the language in DS order. The six 256-byte fields start at banner offset `0x240`. Use UTF-16LE, a two-byte NUL and zero padding. Recompute the banner CRC on insertion.
- `kind=text` includes Japanese punctuation-only lines and developer diagnostics. `ascii` covers display candidates already in ASCII, including staff credits, book titles and a player-name placeholder. `data` is protected. The batch adapter should read `entry["_row"]["kind"]` and queue only untranslated `text` rows. The `box` column is an initial grouping for marker work. Document measured groups separately or update the classifier as needed.

## Encoding and exclusions

`tbl/jp.tbl` covers observed CP932 glyphs plus printable ASCII. The IBM code FC4B in M07196 means 黑. `tbl/banner.tbl` uses two-byte keys. Both use the skill's `Table` codec with explicit byte lengths. Raw line feeds and tabs appear as `{lf}` and `{tab}`. Keep native angle-bracket commands and `%NAME%` literal. The novel source has an extra `<R1>` in each of M07466, M07481 and M07500. Preserve the sources and account for this when handling ruby in the English renderer.

The following are provisional display decisions based on pool context and table layout. Confirm them during marker QA.

- Keep IFB identifiers, paths (including `data/ｅ13.adx`), effect dispatch strings in `System.Base` slots 317–362 and the corresponding fade calls intact. Speaker names in slots 118–215 are separate. Keep the single blank in `Gakuen_Tanpen` as padding.
- Card records have 16 fields. Names and descriptions are fields 0 and 1. Fields 3 and 4 contain attribute and type keys shared with IFB code such as `getAttributeDisp` and shop icon selection. Field 10 has a sentinel `テーマ` used by `isExistUnitCardTheme`. Actual theme names are display candidates. Check the card screens for direct rendering of any keys and use translated display labels if needed.
- MOJI protects asset lists, filenames, numeric stats, `NODATA` and the name-entry grid. Change the grid with the keyboard code and art. Keep the two ARM9 format strings intact.

For the phase 5 display assignments and additional exclusions see [marker.md](marker.md). Use the marker classifier alongside the original inventory for translation batches.

## Coverage and limits

The readers account for all 234 IFBs, 597 MOJI tables and two battle tables, including empty entries. They reconstruct entire members byte for byte. MOJI pointers must account for consecutive NUL-terminated records up to EOF. ARM9 targets are checked independently against three padded ranges, with a byte-aligned scan for extra or interior pointers. The banner reader checks every field's padding.

The unmasked scan searches all 12,820 unpacked members, 2,421 loose files and both CPUs for runs of at least three kana and 128 distinct name patterns from the speaker, profile and ARM9 tables. Single-kanji names require a following NUL to reduce chance matches. Hits outside recorded slots were confined to IBA graphics (2,172), ADX (6), AHX (2), MODS (5) and the font8_1 bitmap (1). The scan cannot establish visibility, detect every short or kanji-only string outside known tables, or detect glyphs assembled in code. Graphics and video text remain separate from these TSVs. Check the marker screens against [graphics.md](graphics.md).
