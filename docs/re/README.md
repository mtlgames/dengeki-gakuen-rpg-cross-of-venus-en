# Reverse-engineering notes

One file per subsystem (ROM map/archives/compression, text engine/fonts/pointers, graphics/FMVs). Every finding is
marked with its verification level:

- **verified** — proven by ARM9 disassembly, full-ROM parse/decompression with 0 errors, decoded known in-game strings,
  or pixel-exact asset rendering.
- **guess** — inferred from patterns or not yet booted/tested in-game; promote to verified before code depends on it.

Addresses are for the clean Japanese dump (`DENGEKI-RPG` / `CX9J`, SHA-1 in `rom.sha1`).

| File | Covers | State |
|---|---|---|
| [rom_map.md](rom_map.md) | Prior work, NDS header, ARM9/autoload/free space, NitroFS inventory, `.pack` archive & LZSS compression, `Main_Debug.pack` | verified |
| [extraction.md](extraction.md) | Script columns, byte coverage, DS banner, data exclusions and marker handoff | verified roundtrip, display groups provisional |
| [marker.md](marker.md) | Marker build, window measurements, display exclusions, ASCII and the first reader spike | cold-boot spike and limitations |
| [text.md](text.md) | Text containers (`.ifb`, `MOJI` `.bin`, `.str`, ARM9 `.rodata`), encoding, control codes, `newfont.bin` & `NSC_Message`, novel vertical reader (`font15`/`font8`), name entry | verified |
| [keyboard.md](keyboard.md) | Name and password keyboards, name plate, name in saves, script bytecode patching | verified in the emulator |
| [reader.md](reader.md) | Short story reader: sideways English pages, page order, keys, scroll bar | verified in the emulator |
| [graphics.md](graphics.md) | `.ebp`, `.bpg` (`BPG1`), `.iba` formats, complete graphics-text survey, duplicate assets, `.mods` FMVs | verified |
