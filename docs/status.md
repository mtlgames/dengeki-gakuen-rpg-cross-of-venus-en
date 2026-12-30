# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 1. Research and recon, not started (phase 0 Setup done 2026-12-31). No build yet.
- **Done:** repo wired (hooks, `rom.sha1`, DeSmuME QA fork qa-6), guard canary blocked in session, emulator self-check ok on the original dump, `tools/routes/boot.txt` goes from a cold boot to the first dialogue (~2,100 frames, seconds to run).
- **Next:** phase 1. First look at the ROM: header `DENGEKI-RPG` / `CX9J`, no overlays, arm9 759,192 bytes as stored, 3,000 files flat in `/data`: 579 `.pack`, 1,829 `.ahx` + 566 `.adx` (CRI audio), 20 `.mods` (Mobiclip video: `opening`, `ending`, `warp01`...; check for voiced lines and drawn text), fonts `jp.font`, `font8_1.bin`, `font15_1.bin`, `font15_2.bin`, `newfont.bin`, and `moji.ebp`. No format looked into yet.
- **Open bugs:** none.
- **Waiting on the user:** non-blocking: keyboard input in the DeSmuME window (`tools/desmume/desmume-qa/DeSmuME.exe`) is not checked, since this ran unattended; scripted input works.
