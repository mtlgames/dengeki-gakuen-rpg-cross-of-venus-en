"""The keyboard patches fit the original code, and the passwords the maps ask for can be typed."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import pytest  # noqa: E402

import keyboard  # noqa: E402

PASSWORDS = ("I20392", "I20558", "I20559", "I20881", "I20882", "I20917", "I20918", "I30731", "I30732")
NAMES = ("I11362", "I42461")


def english():
    rows = {}
    for line in (ROOT / "script/ifb.tsv").read_text(encoding="utf8").splitlines():
        cells = line.split("\t")
        if cells[0] in PASSWORDS + NAMES:
            rows[cells[0]] = cells[10]
    return rows


@pytest.mark.skipif(not (ROOT / "rom/dengeki.nds").exists(), reason="no rom")
def test_patches_fit():
    keyboard.main()


def test_passwords_and_name():
    rows = english()
    for i in PASSWORDS:
        text = rows[i]
        assert len(text) <= keyboard.PASSWORD and set(text) <= set(keyboard.LETTERS), (i, text)
        # what transMoji8 makes of it, however the player types it
        assert " ".join(w[:1].upper() + w[1:].lower() for w in text.split(" ")) == text, (i, text)
    assert {rows[i] for i in NAMES} == {keyboard.DEFAULT}
