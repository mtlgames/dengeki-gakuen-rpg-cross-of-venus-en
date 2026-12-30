"""Cold boots for the marker gate. Output is disposable, including the states."""
from concurrent.futures import ThreadPoolExecutor
import subprocess
import sys

from build import ROOT

ROM = ROOT / "build/marker.nds"
WORK = ROOT / "work/qa/marker"
WARP = "tools/debug/warp.lua"
PY = [sys.executable, "-X", "utf8", "tools/skill.py"]
ATTACK = "380 -;30 right;" + "5 a;8 -;"*115
STOCK = "280 -;4 down;80 -;4 down;80 -;4 a;"
ASCII = "  " + "".join(map(chr, range(33, 127)))


def run(*cmd):
    subprocess.run([*PY, *cmd], cwd=ROOT, check=True)


def routes():
    yield "boot", None, 2400, "", "1610", ["--route", "tools/routes/boot.txt", "--smoke"]
    yield "book", "zukan_book", 1150, "120 -;4 a;80 -;4 a;100 -;4 a", "770,920", []
    yield "charlist", "zukan_char", 800, "", "620", []
    yield "buy", "shop_item", 850, "90 -;4 a;100 -;4 a;80 -;4 a", "580,680", []
    yield "cards", "shop_card", 800, "90 -;4 a;100 -;4 a;80 -;4 a", "580", []
    yield "key", "menu_item", 1120, "120 -;4 right;120 -;4 down", "", []
    yield "travel", "map_school", 1050, "160 -;20 up;4 a;220 -;50 up;90 -;25 up;" + "4 a;40 -;"*8, "", ["--var", "YOUKO=1"]
    yield "lvl", "levelup", 840, "250 -;" + "4 a;80 -;"*5, "", []
    yield "load", "load_screen", 820, "140 -;4 a", "", ["--sav", "work/saves/base_school.dsv"]
    yield "friend", "menu_status", 1800, "130 -;" + "4 r;100 -;"*11, "1650", ["--var", "PARTY=1"]
    yield "stock2", "card_menu", 1100, STOCK+"100 -;4 y", "850", ["--var", "CARDS=1"]
    growth = ("260 -;4 right;50 -;4 right;80 -;4 a;100 -;4 a;100 -;4 a;"
              "120 -;4 left;80 -;4 a")
    yield "growth", "card_menu", 1500, growth, "890,980,1270,1310", ["--var", "CARDS=1", "--var", "GROW=1"]
    yield "ability2", "card_menu", 1380, STOCK+"100 -;4 down;60 -;4 down;80 -", "", ["--var", "CARDS=1"]
    yield "ability", "shop_card", 1140, "110 -;4 a;100 -;4 down;40 -;4 down;40 -;4 a;80 -;4 down", "", []
    yield "victory", "battle_boss", 1790, ATTACK, ",".join(map(str, range(940, 1761, 20))), []
    yield "drop", "battle_boss", 2380, ATTACK, ",".join(map(str, range(1740, 2351, 8))), [
        "--var", "DROP=501", "--debugger"]
    probes = WORK / "probes.tsv"
    # Literal '<' is escaped with DEL, so the parser sees no extra tags.
    glyphs = ASCII.translate({60: 127})
    strings = {
        "ascii": "<BR>".join(glyphs[i:i+32] for i in range(0, 96, 32)),
        "bounds": ("W"*37+"<BR>")*2+"W"*34,
        "name": "<SE0>%NAME%  Player name!<BR>Half a cell?<BR>OK!",
    }
    probes.write_text("".join(f"{k}\t{v.encode().hex()}\n" for k,v in strings.items()), "ascii")
    yield "probes", "ch01", 1800, "", "", ["--script", "tools/debug/msgview.lua", "--debugger",
            "--var", f"STRINGS_TSV='{probes.as_posix()}'", "--var", "HOLD_FRAMES=22"]


def route(args):
    name, scene, frames, extra, shots, flags = args
    out = WORK / name
    if scene:
        flags.extend(["--script", WARP, "--var", f"SCENE='{scene}'"])
    if extra:
        flags.extend(["--var", f"EXTRA='{extra}'"])
    if shots:
        flags.extend(["--shots", shots])
    run("emu.py", ROM, "--out", out, "--frames", str(frames), *flags)


def tour():
    WORK.mkdir(parents=True, exist_ok=True)
    run("scene_states.py", "regen", "tools/debug/scenes.tsv", "--rom", ROM,
        "--warp", WARP, "--out", WORK / "states", "--jobs", "4")
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(route, routes()))
