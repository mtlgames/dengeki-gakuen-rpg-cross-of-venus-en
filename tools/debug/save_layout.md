# Save File Layout (`CX9J` / 32 KB EEPROM `.dsv`)

Verified from `arm9.bin` (`NSC_BackupRom` at `0x02045f10..0x02047b04`) and `Main_Menu.pack::Menu_SaveLoad.saveData` / `loadData`, and bit-verified against a genuine in-game save (`work/saves/base_school.dsv`).

## 1. Slot Map (Dual-Mirrored for Recovery)
Configured by `GameData::GameData`: `new BackupRom(3, 4096, 1024)`.
DeSmuME `.dsv` stores raw 32,768-byte EEPROM followed by a 122-byte DeSmuME footer (`32,890` bytes total).

| Slot | Primary Offset | Backup Offset | Size | Purpose |
|---|---:|---:|---:|---|
| 0 | `0x0000` | `0x0400` | `0x0400` (1,024 B) | System header / global metadata |
| 1 | `0x0800` | `0x1800` | `0x1000` (4,096 B) | Save Slot 1 |
| 2 | `0x2800` | `0x3800` | `0x1000` (4,096 B) | Save Slot 2 |
| 3 | `0x4800` | `0x5800` | `0x1000` (4,096 B) | Save Slot 3 |

## 2. Slot Header (`0x00..0x2F`, 48 bytes) & Checksums
Checksums use NitroSDK `SVC_GetCRC16` (reflected poly `0xA001`, init `0xA5C3`, at `0x02047a7c..0x02047ac0`).

| Offset | Type | Field | Notes |
|---:|---|---|---|
| `0x00` | `4s` | Magic | `b"7NED"` (`0x44454E37`) |
| `0x04` | `u16 LE` | `payload_crc` | `SVC_GetCRC16(0xA5C3, slot[0x30:0x1000])` (4,048 bytes) |
| `0x06` | `u16 LE` | `header_crc` | `SVC_GetCRC16(0xA5C3, hdr_zeroed_6_to_21)` (48 bytes) |
| `0x08..0x15` | `14 B` | Reserved | Zeroed during `header_crc` calculation |
| `0x16` | `u8` | `valid` | `1` for populated slot, `0` for empty |
| `0x18` | `u64 LE` | `rtc` | NitroSDK RTC timestamp |
| `0x20` | `u32 LE` | `flag1` | `PlayerNameCode[0..3]` (4 × `u8` indices into `mojitrans.bin`) |
| `0x24` | `u32 LE` | `flag2` | `PlayerNameCode[4]` (`u8`) |
| `0x28` | `u32 LE` | `flag3` | Packed: `level[6:0] \| chapter[11:7] \| mapID[16:12] \| areaID[24:17] \| clearGame[26:25] \| saveChapter[31:27]` |
| `0x2C` | `u32 LE` | `flag4` | `m_GD_PlayTime` (seconds) |

## 3. Payload Bit-Stream (`0x30..0x66F`, 400 × `u32 LE` words, LSB-first within each `u32`)
- Words `0..67` (`m_GD_flags`): 2,176 story/event/unlock flag bits (e.g. `2045..2047` Bunko, `2102..2106` NEW badges, `2117..2124` short novels).
- Words `68..69` (`m_aryKityouFlag`): key items bitmask (64 bits).
- Words `70..76` (`m_aryCardZukanFlag`): Card Zukan bitmask (224 bits).
- Words `77..78` (`m_aryCharZukanFlag`): Character Zukan bitmask (64 bits).
- Words `79..81` (`m_aryEventZukanFlag`): Event CG Zukan bitmask (96 bits).
- Word `82` (`m_aryBookZukanFlag`): Book Zukan bitmask (32 bits).
- Bit `2656` (`83 * 32`) onward: tightly bit-packed stream (`writeStream` / `readStream`, LSB-first):
  - `m_aryItemFlag[0..24]`: 25 × 7 bits
  - Positions (`posX/Z/V` 3×9b, `realPosX/Y` 2×32b, backups 3×9b + 2×32b): 182 bits
  - `m_GD_ClearChapter` (5b), `m_GD_ClearGame` (1b), `m_GD_PlayTimeCount` (6b), `m_GD_SpecialBookFlag` (2b)
  - `m_GD_RorensuFlag` (16b), `m_GD_HoroFlag` (16b), `m_GD_FiroFlag` (16b)
  - `m_GD_Party_Money` (32b), `m_GD_Party_Gold` (16b)
  - `m_GD_Party_Tairetu[0..2]` (3×7b), `m_GD_Party_HelperTairetu[0..2]` (3×7b)
  - `m_GD_Party_Member` (12b), `m_GD_Party_PowerPoint` (8b), `m_GD_BattleWinCharID` (7b), `m_GD_BattleTutorial` (32b), `m_GD_BattleSouguuRitu` (1b sign + 16b mag)
  - `m_GD_Party_Status[0..10]`: 11 × 214 bits (`HP/EP/maxHP/maxEP` 4×14b, `AP/DP/TAIRYOKU/SEISINRYOKU` 4×10b, `Level` 7b, `NextEXP/EXP` 2×32b, `HissatuCount[0..3]` 4×10b, `Hissatu` 3b, `Status` 4b)
  - `m_GD_Party_Card[0..149]`: 150 × 39 bits (`cardID` 9b, `levelUpPoint` 6b, `zokusei1/2` 2×3b, `baseCore/Unit` 2×9b)
  - Card Decks (`3 × 4 × 8b` = 96b)
  - Volumes (`BGM/Voice/SE` 3×3b), `GameLevel` (2b), `MessageSpeed` (2b), `KeyConfig[0..3]` (4×2b)
  - `DoorStatus[0..19]` (20×9b), `NumDoorStatus` (5b), `BGM` (16b), `BattleCustomKey` (1b), `SubMissionFlag1/2` (2×8b), `BattleRE` (8b), `BattleHardRankCount` (16b), `TanpenShiori[0..6]` (7×10b), `SaveChapterBackup` (5b).
