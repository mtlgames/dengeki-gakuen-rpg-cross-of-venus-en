"""Extraction invariants, including the cases a simple text filter would miss."""
from pathlib import Path
import sys

import pytest

sys.path.append(str(Path(__file__).resolve().parents[1] / "tools"))
import extract
from tbl import Table
import text_formats as formats


@pytest.mark.slow
@pytest.mark.skipif(not extract.SOURCE.is_file(), reason="requires the Japanese ROM")
def test_script_against_dump():
    extract.extract()


def test_game_table():
    table = Table.load(extract.TABLES / "jp.tbl")
    raw = b" \t\xfcK\n\x01" + "……　".encode("cp932")
    jp, used = table.decode(raw, length=len(raw))
    assert used == len(raw)
    assert jp == " {tab}黑{lf}[01]……　"
    assert table.encode(jp) == raw
    ascii_bytes = bytes(range(32, 127))
    assert table.encode(ascii_bytes.decode()) == ascii_bytes


def test_banner():
    field = "でんげきがくえんRPG\nCross of Venus".encode("utf-16-le")
    data = bytes(0x240) + field.ljust(256, b"\0") * 6
    slots = list(extract.banner_slots(data))
    assert slots[-1].offset == 0x740 and slots[-1].raw == field
    table = Table.load(extract.TABLES / "banner.tbl")
    assert table.encode("でんげきがくえんRPG{lf}Cross of Venus") == field
    with pytest.raises(ValueError, match="padding"):
        list(extract.banner_slots(data[:-1] + b"x"))


def test_pool_indices_and_ranges():
    # Repeated class names, odd offsets, duplicate values and empty slots all occur.
    cls = formats.ScriptClass(b"X", [b"", b"abc", b"abc"], b"\x02")
    data = formats.write_ifb([cls, cls])
    slots = list(extract.ifb_slots(data))
    assert [s.slot for s in slots] == [0, 1, 2] * 2
    assert slots[1].owner == "0:X" and slots[4].owner == "1:X"
    assert [s.offset for s in slots[:3]] == [17, 19, 24]
    assert all(data[s.offset:s.offset + len(s.raw)] == s.raw for s in slots)
    slots = list(extract.moji_slots(formats.write_moji([b"ab", b"cd"])))
    assert [(s.offset, s.ref) for s in slots] == [(16, "0x8"), (19, "0xc")]
    slots = list(extract.battle_slots(formats.write_battle([(9, b"a"), (2, b"b")])))
    assert [(s.offset, s.ref) for s in slots] == [(4, "9"), (38, "2")]


def test_text_vs_keys():
    assert extract.ifb_box("Chapter_Ep01", "Episode", 1, "……") == "dialogue"
    assert extract.ifb_box("System", "Base", 118, "絶夢") == "speaker"
    assert not extract.ifb_box("System", "Base", 317, "フェードイン全体")
    assert not extract.ifb_box("Main_Walk", "Walk", 140, "フェード待ち")
    assert not extract.ifb_box("Chapter_Ep10", "Episode", 69, "data/ｅ13.adx")
    assert not extract.ifb_box("System", "GameData", 278, "闘")
    assert not extract.moji_box("card.bin", 19, "闘")
    assert not extract.moji_box("card.bin", 10, "テーマ")
    assert extract.moji_box("card.bin", 10, "旅") == "theme"
    assert extract.moji_box("BK_216.bin", 2, "3") == "illustrator"
    assert not extract.moji_box("CH_01.bin", 4, "NODATA")
    assert not extract.moji_box("mojitrans.bin", 0, "あかさたな")


def test_unmasked_sweep():
    raw = "大河".encode("cp932")
    groups = {"ifb": [], "moji": [], "arm9": [("", "", extract.Slot(0, 0, raw, "name"))]}
    for value in (raw, "あいう".encode("cp932")):
        data = b"x" + value + b"\0"
        extract.audit(groups, [("a.bin", data, [(1, len(data) - 1)])])
        with pytest.raises(ValueError, match="uncovered"):
            extract.audit(groups, [("a.bin", data, [(1, len(data) - 2)])])


def test_script_integrity(tmp_path):
    path = tmp_path / "script.tsv"
    slot = extract.Slot(0, 0, b" abc ")
    row = slot.fields("I00001", "Test", "script.ifb", " abc ", "ascii", "test")
    for column, value in ((-2, " ABC "), (-3, "abc"), (0, "I00002")):
        edited = row.copy()
        edited[column] = value
        path.write_text(extract.HEADER + "\n" + "\t".join(edited) + "\n", encoding="utf-8")
        if column == -2:
            extract.check_rows(path, [row])
        else:
            with pytest.raises(ValueError, match="source mismatch"):
                extract.check_rows(path, [row])
    row[-1] = "data"
    path.write_text(extract.HEADER + "\n" + "\t".join(row[:-2] + ["abc", "data"]) + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="data row"):
        extract.check_rows(path, [row])
