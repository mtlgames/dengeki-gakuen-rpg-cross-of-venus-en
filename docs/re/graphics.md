# Graphics Formats, Graphics-Text Survey, and FMVs

## 1. Custom Graphics Formats (**verified** — ARM9 disassembly + pixel-exact renders of 7 EBP, 108 BPG, 2,507 IBA)

### A. `.ebp` (Raw Linear Bitmap + 16-Color RGBA Palette)
Used for `data/moji.ebp`, `Main_Menu.pack::{moji,moji2}.ebp`, `Main_Gakuen.pack::{page_l,page_r}.ebp`, `System.pack::{syujinkou,font}.ebp`.
- `0x00`: `u32 LE` `width`
- `0x04`: `u32 LE` `height`
- `0x08`: `u32 LE` `bpp` (`4` = 4bpp packed 2 px/byte, low nibble first; `font.ebp` uses `0x35` / 1 byte per pixel)
- `0x0C..0x4B`: 16 × 4-byte `R, G, B, A` palette entries (`0x40` bytes)
- `0x4C..EOF`: linear pixel data (`width * height * bpp / 8` bytes).

### B. `.bpg` (`BPG1` — NDS 8×8 Meta-Tiled 8bpp Sprites/BGs)
Used exclusively in `data/btl_help.pack` (106 files) and `data/Main_Debug.pack` (2 files).
- `0x00`: `4s` magic `"BPG1"`
- `0x04`: `u16 LE` `ncolors` (256)
- `0x06`: `u16 LE` `bpp` (8)
- `0x08`: `u16 LE` `width`, `0x0A`: `u16 LE` `height`
- `0x0C`: `u16 LE` `block_w` (`16`/`32`/`64`), `0x0E`: `u16 LE` `block_h` (`16`/`32`/`64`)
- `0x10..0x10+ncolors*2`: RGB555 palette (`512` bytes for 256 colors)
- Remaining bytes: 8bpp pixel indices ordered as `(block_w × block_h)` meta-blocks left-to-right, top-to-bottom, each meta-block containing `8×8` tiles left-to-right, top-to-bottom.
- **Verified** pixel-exact on `card_bg00.bpg`, `hoj_ef01.bpg`, `icn16.bpg`, `icn32.bpg`.

### C. `.iba` (`ISLIB` Bitmap Animation — NDS 3D Hardware Textures + Tile Quads)
Used for 9,499 files across almost all `.pack` archives. Disassembled from `NSC_IBAPlayer.cpp` (`0x020561f4..0x02056a3c`) and verified on 2,507/2,507 rendered files with 0 errors.
- Header (`0x14` bytes):
  - `+0x00`: `u8` `fmt` (`1`=A3I5, `2`=INDEX4 2bpp, `3`=INDEX16 4bpp, `4`=INDEX256 8bpp, `6`=A5I3)
  - `+0x01`: `u8` `pattern_count` (animation frames)
  - `+0x02`: `u8` `pal_colors_minus_1` (`ncolors = byte + 1`)
  - `+0x03`: `u8` `pal_count`
  - `+0x04`: `u16 LE` `tex_width`, `+0x06`: `u16 LE` `tex_height`
  - `+0x08`: `u32 LE` `pattern_meta_size`
  - `+0x0C`: `u32 LE` `tex_data_size`
  - `+0x10`: `u16 LE` `label_count`, `+0x12`: `u16 LE` `pad`
- Labels: `label_count` entries of `(u16 frame_idx, u16 name_len, char[name_len])`, 4-byte aligned.
- Palettes: `pal_count × ncolors × 2` bytes RGB555 (index 0 transparent on INDEX4/16/256).
- Pattern metadata (`pattern_meta_size` bytes): `pattern_count` `IBAPatternData` records (24-byte header + `group_count` 64×64 `IBAPrimGroup`s containing 3-byte 8×8-aligned textured strip quads with H/V flip flags, 4-byte padded per group).
- Texture pixels (`tex_data_size` bytes): linear NDS texture data (LSB-first within bytes for 2bpp/4bpp). Because the texture atlas is linear and quad UVs point into it, redrawing in place preserves all palettes, frames, and layout cleanly (and `pattern_meta` can also be rebuilt if extra tiles are needed).

---

## 2. Graphics-Text Survey (Phase 1 — **verified** via full render + visual inspection of all UI/menu/scene packs)

Scope ruling (**Decision D5**): Translate all graphics text (titles, menus, banners, cards, tutorials, nameplates); keep original Japanese logo only if no official English version exists.

### A. System, Logos, Chapters & Map Banners
| Pack / File | Asset(s) | Japanese Text / Role | Notes / Duplicates |
|---|---|---|---|
| `System.pack` | `mapname01_00`..`mapname16_00`, `mapname17_00a/b/c` (19 `.iba`) | Chapter title cards (`1章 第三種接近遭遇` .. `16章 世界を動かす力の源`, `S章 狼と香辛料 / バッカーノ！ / いぬかみっ！`) | 256×32 banners |
| `System.pack` + `Rpg_Map_MapName.pack` | `mapname00_01`..`mapname16_01` (17 `.iba` in `Rpg_Map_MapName`, `mapname00_01` duplicated identically in `System.pack`) | Area-name banners (`電撃学園`, `園原中学校`, `コロシアム`, `学園都市 第七学区`, etc.) | **Duplicate:** `mapname00_01.iba` in both packs |
| `System.pack` | `mn_yes.iba`, `mn_no.iba` (2 `.iba`) | `はい` / `いいえ` confirm buttons | 64×16 |
| `System.pack` + `Main_Menu.pack` | `ev_btn.iba` (2 `.iba`, differ slightly in size/hash) | `X 非表示` (hide UI during event CG) | **Update both** (`System` 56×16, `Main_Menu` 64×16) |
| `System.pack` + `Main_Gakuen.pack` | `mn17_03_00.iba`, `mn17_03_01.iba` | Shop quantity window (`購入数`, `合計金額`, `円`) & `売却数` | **Identical duplicate** in both packs |
| `System.pack` + `CardMenu.pack` + `Main_Menu.pack` + `btl_uni_ini.pack` + `btl_help.pack` | `zoksei00..03.iba`, `mn15_00..03.iba`, `teki_zoku00..03.iba`, `icn16.bpg` | 4 attribute kanji icons: `無` (None), `闘` (Fight/Power), `恋` (Love), `知` (Mind/Intellect) | **5 copies** across 5 packs! Update all 5 |
| `System.pack` + `Main_Menu.pack` | `no_gamen.iba`, `stafroll_logo.iba`, `title.iba`, `title_bg.iba`, `title_logo.iba` | Game title logo (`電撃学園RPG Cross of Venus` + Japanese copyright line) | Logo has English `Cross of Venus` + JP subtitle `電撃学園RPG` (check D5: translate copyright/subtitle or keep logo art) |
| `Main_Menu.pack` | `taikenban.iba` (`体験版`), `yokoku.iba` (`鋭意製作中`) | Unused demo/preview banners | Verify unreachable; translate or leave if unused |

### B. Title Menu, Pause Menu, Save/Load, Config, Controls & Name Entry
| Pack / File | Asset(s) | Japanese Text / Role | Notes / Duplicates |
|---|---|---|---|
| `Main_Menu.pack` + `Main_Menu_Sub.pack` | `mn04_base.iba`, `mn04_01.iba`, `mn04_01on.iba` | Title menu (`新規開始`, `ロード`, `環境設定`) + animated highlight buttons | **Duplicated** across `Main_Menu` & `Main_Menu_Sub` (`mn04_base` differs in size) |
| `Main_Menu.pack` | `mn05_00l.iba`, `mn05_00s.iba` | Load (`ロード`, `削除`, `名前`, `プレイ`) & Save (`セーブ`) header/screen | 256×192, 88×24 |
| `Main_Menu_Sub.pack` | `mn06_00.iba`, `mn06_01..05.iba` (6 `.iba`) | Button config screen (`ボタン設定`, `攻撃/強攻撃`, `必殺技`, `防御`, `キャラ交代`, `デフォルトに戻す`, `設定終了`) | Multi-frame (`__f4`) buttons |
| `Main_Menu_Sub.pack` | `mn07_00.iba`, `mn07_01..08.iba`, `mn07_b03..b09.iba` (16 `.iba`) | Environment config (`環境設定`, `ボイス`, `文字`, `難易度`, `ボタン設定`, `初期設定に戻す`, `設定終了`, `遅い/普通/速い`, `易しい/難しい`, `デフォルト/カスタム`) | `mn07_01/03`, `b01/02` already English (`BGM/SE/ON/OFF`) |
| `data/moji.ebp` + `Main_Menu.pack` + `Main_Menu_Sub.pack` | `moji.ebp` (2 identical copies), `moji2.ebp`, `Main_Menu::moji.iba`, `mn08_00.iba`, `mn08_01.iba`, `mn08_ue.iba`, `mn08_back{,_on}`, `mn08_delete{,_on}`, `mn08_kana{,_on}`, `mn08_ok{,_on}`, `mn08_space{,_on}` | Name entry screen (`名前入力`, `操作説明`, kana/katakana grids, `戻る`, `消去`, `かな/カナ`, `決定`, `空白`) | Paired with `System.pack::mojitrans.bin`! Update all copies |
| `Main_Menu.pack` | `mn10_base.iba`, `mn10_01..06{,on}.iba`, `mn10_07.iba` (14 `.iba`) | Pause menu (`メニュー`, `アイテム`, `電撃カード`, `隊列`, `必殺技`, `ステータス`, `オプション`, `セーブ`, `ロード`, `環境設定`, `ゲーム終了`, `キャラ選択`) | Animated (`__f8` / `__f3`) buttons |
| `Main_Menu.pack` | `mn11_01base`, `mn11_02base`, `mn11_01`, `mn11_02` (4 `.iba`) | Item menu (`アイテム`, `消費アイテム`, `重要品`, `アイテム名`) | Animated tabs (`__f8`) |
| `Main_Menu.pack` | `mn13_base`, `mn13_base2` (2 `.iba`) | Party formation (`隊列`, `戦闘キャラ`, `ヘルパーキャラ`, `ヘルパー`) | 256×192 |
| `Main_Menu.pack` | `mn14_base.iba` | Special moves list (`必殺技`, `技名`, `消費EP`) | 256×192 |
| `Main_Menu.pack` | `mn15_base.iba`, `mn15_base2.iba` | Status screen (`ステータス`, `属性`, `攻撃力`, `防御力`, `体力`, `精神`, `得意`) | 256×192, 40×112 |
| `Main_Menu.pack` | `mn16_base.iba`, `mn16_01..04{,on}.iba` (9 `.iba`) | Options submenu (`オプション`, `セーブ`, `ロード`, `環境設定`, `ゲーム終了`) | Animated buttons |
| `Main_Menu.pack` | `mn30_base.iba`, `mn30_01.iba` | Level-up stat allocation (`レベルアップ`, `獲得ポイント`, `攻撃力/防御力/体力/精神`, `終了`) | 256×192, 56×32 |
| `Main_Menu.pack` | `battle.iba`, `map_menu.iba` (2 `.iba`) | Full-screen controls guides (`戦闘画面操作`, `マップ・メニュー操作`) | 256×192 |
| `Main_Menu.pack` + `Main_System.pack` | `ac01/bd01/id01/id09/is01/kt01/nh01/or01/ss01/td01_name.iba` (10 in `Main_Menu`, 9 in `Main_System`) | Character nameplates (`水無神操緒`, `ドクロ`, `インデックス`, `御坂美琴`, `伊里野加奈`, `キノ`, `乃木坂春香`, `デンゲキ`, `シャナ`, `逢坂大河`) | **Identical duplicates** in `Main_Menu` & `Main_System` (`or01_name` only in `Main_Menu`) |
| `Main_System.pack` | `mn09_01base.iba`, `mn09_02base.iba` | Bottom-screen RPG HUD (`所持金`, `円`, `コイン`, `枚`, `プレイ`, `戦闘キャラ`, `ヘルパーキャラ`) | 256×192 |

### C. Card Menu (`CardMenu.pack`)
| Pack / File | Asset(s) | Japanese Text / Role | Notes |
|---|---|---|---|
| `CardMenu.pack` | `mn12_01base1..3`, `mn12_01d1..d4`, `mn12_01d3_01`, `mn12_02d2`, `mn12_01..04` (`__f8`), `mn12_02_01`, `mn12_03_02`, `mn12_05` (16 `.iba`) | Dengeki Card UI (`電撃カード`, `リスト`, `生成`, `成長`, `デッキ`, `カード名`, `枚数`, `属性`, `コアカード`, `ユニットカード`, `アビリティカード`, `レシピ`, `外す`, `選択`) | `zoksei00..03` counted in §A |

### D. School Hub, Shop, Library, Bookshelf, Novel Reader, Casino & Illustrated Tutorials (`Main_Gakuen*.pack`, `MiniGame.pack`)
| Pack / File | Asset(s) | Japanese Text / Role | Notes |
|---|---|---|---|
| `Main_Gakuen.pack` | `mn17_01_00/01/02{,on}/03{,on}/04{,on}/10/11/12`, `mn17_02_00/01/02..07{,on}/08/10/11/12` (32 `.iba`) | School Shop (`購買部/アイテム`, `購買部/カード`, `購入`, `売却`, `やめる`, `アイテムの購入/売却`, `カードの購入/売却`, `コア/ユニット/アビリティカード購入/売却`, `所持金`, `値段`, `所持数`) | Animated buttons (`__f6` / `__f3`) |
| `Main_Gakuen.pack` | `mn21_01_00..05{,on}`, `mn21_02_00..05{,on}`, `mn21_03_00..03{,on}` (25 `.iba`) | Library menu (`図書室`, `キズナと話す`, `文庫本`, `図鑑`, `短編集`, `電撃文庫図鑑`, `キャラクター図鑑`, `カード図鑑`, `イベント図鑑`, `次の世界の話`, `チュートリアル`) | Animated buttons |
| `Main_Gakuen.pack` + `Main_Gakuen_Sub.pack` | `mn22_01`, `mn22_02`, `mn22_b01..b16`, `mn22_bs`, `mn22_bs01..03`, `mn22_bt01..07` + `_lp`/`_on` animated twins (85 `.iba`) | Bookshelf tabs (`文庫本`, `短編集`) + 20 chapter book spines + 7 short-story novel book spines (`キノの旅`, `撲殺天使ドクロちゃん`, `世界平和は一家団欒の後に`, `乃木坂春香の秘密`, `アスラクライン`, `バッカーノ！`, `狼と香辛料`) | Static in `Main_Gakuen`, animated `_lp`/`_on` in `Main_Gakuen_Sub` |
| `Main_Gakuen.pack` + `Main_Gakuen_Sub2.pack` | `page_l.ebp`, `mn26_01_00`, `mn26_03_00`, `mn26_04_00`, `mn26_05_00/01`, `mn26_kkoku01`, `mn26_sousa1/2`, `mn26_01_01..04_on`, `mn26_03_02..04_on`, `mn26_back_on`, `mn26_ok_on` (18 files) | Sideways-held Novel Reader UI (`本を閉じる`, `しおりをはさむ`, `設定変更`, `閉じる`, `本体設定`, `右手持ち用/左手持ち用`, `本を閉じますか？はい/いいえ`, controls guides `短編集操作`, `短編集メニュー操作`, `page_l.ebp` watermark) | Rotated 90° for sideways DS reading |
| `Main_Gakuen_Sub.pack` | `mn28_00`, `mn28_01_1..mn28_15_6` (50 `.iba`) | Illustrated Tutorial Viewer (`チュートリアル` index + 49 full-screen 256×192 illustrated tutorial pages) | Heavy text-in-graphics group; ideal for scripted generator in Phase 6 |
| `Main_Gakuen_Sub2.pack` | `mn20_01_00..04{,on}`, `mn20_02_00..04{,on}`, `mn20_03_00/01`, `mn20_04_00/10`, `mn20_05_00a/b/c`, `mn20_05_01..03{,on}` (29 `.iba`) | Arcade/Casino menu (`遊技場`, `ミニゲーム`, `コイン購入`, `商品交換`, `ガールズペア`, `シャッフル4`, `ヴィーナスルーレット`, `遊ぶ`, `説明`, `購入金額`, `枚`, `円`) | Animated buttons |
| `MiniGame.pack` | `mg01_01.iba`, `mg02_01.iba`, `mg03_01.iba` (3 `.iba`) | Casino HUD (`所持/獲得`, `残り回数`, `回数`, `枚数`, `倍`) | 256×192 |

### E. Encyclopedia (`Main_Zukan.pack`)
| Pack / File | Asset(s) | Japanese Text / Role | Notes |
|---|---|---|---|
| `Main_Zukan.pack` | `mn23_00`, `mn23_00_01..10`, `mn23_01`, `mn23_02`, `mn24_00`, `mn24_00_01`, `mn24_01`, `mn24_02`, `mn25_01`, `mn25_01_00..07`, `mn25_02`, `mn25_02_01..03`, `mn25_03`, `mn27_00`, `mn27_01` (33 `.iba`) | Zukan screens & tabs (`電撃文庫図鑑`, `あ行..わ行` tabs, `タイトル/作者/イラスト/作品紹介`, `キャラクター図鑑`, `キャラ名/登場作品/キャラ解説`, `ボイス再生/シナリオボイス`, `カード図鑑`, `全/闘/恋/知/無/機`, `属性別/コア/ユニット/アビリティ/カードの解説`, `イベント図鑑`, `収集/達成率`) | Note: `あ行..わ行` index tabs match Japanese alphabetical sorting of `BookList*.bin` |

### F. Battle HUD, Results, Helper Nameplates & In-Battle Tutorials (`btl_uni_ini.pack`, `btl_help.pack`, `Main_Menu_Sub.pack`)
| Pack / File | Asset(s) | Japanese Text / Role | Notes |
|---|---|---|---|
| `btl_uni_ini.pack` | `result.iba` (256×192) | Battle Result screen (`戦闘結果`, `最大コンボ数`, `獲得経験値`, `経験値ボーナス（装備品＋コンボ数）`, `獲得金額`) | Text values overlaid by `Battle_ResultScene` |
| `btl_uni_ini.pack` + `Main_Menu_Sub.pack` | `tutrial_waku.iba`, `tutrial01_00..tutrial11_01` (35 `.iba` in `btl_uni_ini`), `tutrial00`, `tutrial12_00..04` (6 `.iba` in `Main_Menu_Sub`) | In-battle & level-up tutorial popups (`チュートリアル` frame + 40 256×72 text overlays) | Plain text on transparent boxes — very clean to batch-render |
| `btl_help.pack` | `icn16.bpg` (64×96) | Helper nameplates (`インデックス`, `乃木坂春香`, `水無神操緒`) + 4 attribute kanji (`無/闘/恋/知`) | 8×8 meta-tiled `BPG1` |

### G. Dengeki Cards & Book Covers (Large Artwork Sets)
| Pack / File | Count | Description | Proposed Handling |
|---|---:|---|---|
| `Main_Zukan_card1.pack` (`.iba`) + `btl_help.pack` (`.bpg`) | 100 pairs (200 files) | Ability cards (`hoj_ef01..15`, `kai_ef01..07`, `kou_ef01..20`, `sou_ef01..37`, `syo_ef01..20`, `tok_ef01`): custom card art with **vertical Japanese skill name down right edge** | In scope (can batch-generate both `.iba` and `.bpg` twins from translated card names in Phase 6) |
| `Main_Zukan_book{,2,3}.pack` | 220 `.iba` | Published Japanese Dengeki Bunko light novel cover art thumbnails (80×112) | In scope: lettered in English (groups `covers1` to `covers8`) |
| `Main_Zukan_card2.pack` (`c_01..31`) & `Main_Zukan_card3.pack` (`u_01..98`) | 129 `.iba` | Core & Unit cards — miniaturized Japanese light novel cover artwork inside card frames | In scope: lettered in English (group `covercards`). 4 are blank white. `card.bin` names no card for `u_09, u_20, u_68, u_77..79, u_89, u_91..98` |

### H. Graphics Already English / No Japanese Text (**verified**)
- `Main_Menu.pack`: `game_over.iba` ("This World is Over"), `mn_con.iba` ("To be continue"), `start_press.iba` / `start_wait.iba` ("PRESS START"), `amw_logo.iba`, `pj_logo.iba`, `MobiclipBlackForBackground.iba`
- `Chapter_Ep16.pack`: `fin.iba` ("Fin."), `fin00.iba`
- `System.pack`: `font.ebp` (`0123456789:/-`), `crimwlogo.iba`, `mn_new.iba` ("NEW"), all `btn_*.iba`
- `btl_uni_ini.pack`: `pause.iba` ("PAUSE"), `chain_y.iba` ("CHAIN"), `hit.iba` ("hit"), `hit_0..9`, `suuji_*`
- `btl_help.pack`: `card_bg00..03.bpg` ("NO CARD", "LV."), `icn32.bpg`
- `CardMenu.pack`: `mn12_04_00..03`, `mn12_04d` ("NO CARD", "LV.")
- `Rpg_Object_PLATE`: `1F..8F`; `Rpg_Object_SEKIBAN` / `EXIT`: pure icons.

---

## 3. Mobiclip FMVs (`.mods`, 20 files — **verified** via `VoiceDebugTest` in-emulator playback)
All 20 `.mods` files are 256×192 Mobiclip (`MODS`) videos with embedded audio (`acodec = 0x20003`), inspected in Phase 2 by playing them in-game via `DebugMenu` -> `VoiceDebugTest` (`Y` button):
- `data/opening.mods` (5.87 MB, 2,140 frames @ 20 fps = **107.0s**, 24 kHz audio) — anime/gameplay promotional OP with vocal theme song. **No spoken dialogue lines** and no burned-in lyrics/credits; gameplay montage clips contain the plates of 11 special moves, attribute badges and the science club's form, and the game logo shows twice (`電撃学園RPG Cross of Venus`). The build letters them in English: `gfx/video/opening.tsv` holds the words, `tools/opening.py` draws them and encodes only the stretches that hold one (836 of 2,140 pictures); the rest and the sound stay as they are on the cart. The file grows from 5.87 to 6.24 MB. `python -X utf8 tools/opening.py sheet --frames 508,560 --out FILE` shows Japanese above English.
- `data/ending.mods` (996 KB, 780 frames @ 30 fps = **26.0s**, 16.384 kHz audio) — animated open light novel flipping through character portrait illustrations (Shana, Misao, Taiga, Dokuro, Haruka, Index, Kino, Iriya, Kizuna, Protagonist) and closing cover art. **No readable Japanese text and no spoken dialogue.**
- `data/warp01.mods`..`data/warp15.mods`, `data/warp17_bk/ik/ok.mods` (18 files, 160 frames @ 20 fps = **8.0s** each, 16 kHz audio) — blue light-tunnel world-warp transitions when entering each novel world. **No spoken dialogue**, but zooming **Japanese keyword phrases and novel titles** are baked into the video frames (e.g. `warp01.mods`: `夏休み最後の夜`, `園原市立園原中学校`, `夜のプール`, `第三種接近遭遇`, `イリヤの空 UFOの夏`). The build letters them in English: `gfx/video/warp.tsv` holds the words, `tools/warp.py` rebuilds the tunnel from the player's cart and draws them, `tools/mobiclip.py` encodes the pictures and keeps the sound blocks. `python -X utf8 tools/warp.py sheet 01 --out FILE` shows Japanese above English. Finished videos are cached in `work/cache/warp`.

---

## 4. Redraws

`gfx/survey.tsv` is the list the build and the checks use: one row per picture or video with its state, `redraw` (and the
group), `video` (and the table in `gfx/video/`), `none` (no readable Japanese on it), `unused` (the game never loads it)
or `japanese` (stays, by a D row of `docs/decisions.md` that names it; there is none today). It replaces the tables of section 2 where they differ. Pictures the first survey missed: festival
boards and school signs on the maps (`Rpg_Map_Map001`, `Rpg_Map_Map009`), the letter floor of `map06_01_down`, the
science club form (`evcg07_02`, `evcg07_03`), the small screens inside the tutorial pages, the attribute words of
`teki_zoku*` and the plates of the bookshelf.

- `gfx/<group>.tsv`: picture, frames, area, how to clear it, style, text, box. `gfx/styles*.tsv`: font, size, colours,
  outline, alignment, narrowest letter width, line pitch, turn.
- `python -X utf8 tools/redraw.py check [--group G]` fails on a survey row without a recipe or ruling, a video without a
  row, text that doesn't fit, more colours than the picture has, cover art with new holes, or a picture that grew.
- `python -X utf8 tools/labels.py` fails on a name in a picture or video that is almost, but not quite, a name of the script.
- Cards (`gfx/covercards.tsv`): `cover:` takes the cleaned art and the title over from the book's cover at the card's place
  and size, `,bare` only the art. 21 cards show books without a page in the encyclopedia and are lettered on their own.
- `python -X utf8 tools/redraw.py sheet REGEX --group G --zoom 3 --out FILE` shows the original beside the new picture.
- `python -X utf8 tools/gfx.py` decodes and re-encodes all 9,613 pictures of the cart and compares them.
