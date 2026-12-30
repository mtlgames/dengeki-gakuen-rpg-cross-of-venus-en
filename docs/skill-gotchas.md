# Skill Gotchas

Short notes on rough edges encountered while running `translate-retro-game` workflows on this project (for future skill maintenance).

- **DeSmuME QA fork (`qa-6`) JIT crash on `packClose("Main_Gakuen")`:** Under default JIT mode (no `--debugger`), exiting a `Main_Gakuen` scene via `packClose("Main_Gakuen")` after Lua modified `StringPool` / scene-stack handles crashes DeSmuME with `0xC0000005` (exit `3221225477`), whereas the exact same script runs cleanly under `--debugger` (interpreter). Workaround: hop through a `Main_Menu` scene (`Menu_EnvSetting`) instead of closing `Main_Gakuen` so warps run fast under JIT without `--debugger`. (`references/emulator-qa.md`, `references/platform-nds.md`)
- **`emu.py` / `scene_states.py` on Windows PowerShell 5.1:** `Set-Content -Encoding UTF8` writes a UTF-8 BOM that breaks TSV first-column parsing in `scene_states.py` (scene name gets `\ufeff` prefix). Always write `.tsv` files UTF-8 without BOM. (`scripts/scene_states.py`)
