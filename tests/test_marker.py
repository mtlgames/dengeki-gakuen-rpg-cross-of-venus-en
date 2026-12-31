"""The width and insertion invariants do not need the retail cart or emulator."""
from pathlib import Path
from struct import pack_into, unpack_from
import sys

import pytest
from ndspy import _common

sys.path.append(str(Path(__file__).resolve().parents[1] / "tools"))
import english
import insert_check
import marker
import text_formats as fmt


def test_widths_and_roles():
    limits = marker.windows()
    assert len(limits) == 57
    displayed = set()
    for row in english.rows():
        group = marker.group(row)
        if row["kind"] == "data" or row["id"] == "I11362":
            assert group is None
        if group and group != "banner":
            displayed.add(group)
            probe = marker.marker(row, group, *limits[group])
            marker.measure(group, marker.visible(probe), limits)
            if row["id"] == "I41215":
                assert sum(probe.encode()) % 1024 == sum(b"Gakuen_TanpenSelect") % 1024
    assert displayed == set(limits)


def test_occupied_cells():
    limits = marker.windows()
    marker.measure("dialogue", marker.visible("<SE0><C7>%NAME%" + "x"*26), limits)
    with pytest.raises(ValueError):
        marker.measure("dialogue", marker.visible("%NAME%" + "x"*27), limits)
    with pytest.raises(ValueError):
        marker.measure("dialogue", "A\nB\n" + "x"*35, limits)
    with pytest.raises(ValueError):
        marker.measure("novel", "a\n"*16 + "b", limits)
    with pytest.raises(ValueError):
        marker.measure("purchase", '">', limits)


def test_banner_crc_and_no_spill():
    raw = bytes(0x840)
    row = {"offset": "0x340", "id": "T00002"}
    data = english.banner(raw, [(row, "Title".encode("utf-16le"))])
    assert data[0x340:0x34c].decode("utf-16le") == "Title\0"
    assert data[0x440:] == raw[0x440:]
    assert unpack_from("<H", data, 2)[0] == _common.crc16(data[32:])
    with pytest.raises(ValueError):
        english.banner(raw, [(row, b"x"*256)])


def test_nested_edits_preserve_ids_and_code():
    cls = fmt.ScriptClass(b"Talk", [b"key", b"message", b"resource"], b"\x01\x02")
    block = fmt.write_ifb([cls, cls])
    row = {"id": "I00001", "owner": "1:Talk", "slot": "1"}
    a, b = fmt.read_ifb(english.member(block, [(row, b"longer than before")], []))
    assert a == cls and b.code == cls.code
    assert b.strings == [b"key", b"longer than before", b"resource"]
    data = fmt.write_moji([b"a", b"b", b"c"])
    edits = [({"id": "M00001", "slot": "0"}, b"new value")]
    assert fmt.read_moji(english.member(data, edits, [])) == [b"new value", b"b", b"c"]


def test_cart_check_fails_stray_and_missing_writes():
    cls = lambda name, code, text=b"jp": fmt.ScriptClass(name, [b"key", text], code)
    old = fmt.write_ifb([cls(b"Talk", b"\x01"), cls(b"PersonParamSub", b"\x02")])
    check = lambda talk, plate, edits={(0, 1): b"en"}: insert_check.member_stray(
        "m", "script.ifb", old, fmt.write_ifb([talk, plate]), edits, False)
    talk, plate = cls(b"Talk", b"\x01", b"en"), cls(b"PersonParamSub", b"\x03")
    assert not check(talk, plate)
    assert check(cls(b"Talk", b"\x09", b"en"), plate)  # bytecode of a class no patch owns
    assert check(talk, cls(b"PersonParamSub", b"\x02"))  # a patch that was not applied
    assert check(cls(b"Talk", b"\x01"), plate)  # a row that was not put in
    assert check(talk, plate, {})  # a string with no row
    assert insert_check.member_stray("m", "a.iba", b"a", b"b", {}, False)
    assert insert_check.member_stray("m", "a.iba", b"a", b"a", {}, True)


def test_autoload_keeps_bss_clear_below_payload():
    arm = bytearray(0xb9598)
    pack_into("<II", arm, 0xba0, 0x020b9580, 0x020b9598)
    pack_into("<I", arm, 0xbb0, 0x020f8760)
    pack_into("<I", arm, 0xa16cc, 0x020b07c8)
    row = {"ref": "0x20a16cc", "offset": "0xb07c8"}
    english.resident(arm, [(row, b"Hero")])
    assert unpack_from("<I", arm, 0xbb0)[0] == 0x020f8760
    assert unpack_from("<I", arm, 0x5d58)[0] == 0x020f8780
    assert unpack_from("<I", arm, 0xa16cc)[0] == 0x020f8760
    assert arm[0xb9580:0xb9585] == b"Hero\0"
    assert unpack_from("<III", arm, len(arm)-12) == (0x020f8760, 32, 0)
