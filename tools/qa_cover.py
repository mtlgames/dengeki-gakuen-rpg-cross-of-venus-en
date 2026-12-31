"""Run full string-viewer and novel-viewer text coverage for Phase 8 (textcover.py gate).

Renders every player-reachable NSC_Message string (9,865) through the game's real
NSC_Message::changeMessage via tools/debug/msgview.lua, and every novel page (786)
through tools/novel.asm via tools/debug/novelview.lua, logging TEXT <hex_id> into
work/qa/cover/. Writes docs/text_unshown.tsv for the 2,384 non-player strings
(Main_Debug.pack developer menu + DS firmware iconBanner) and runs textcover.py.

Usage:
  python -X utf8 tools/qa_cover.py [--jobs 6] [--blocks 16] [--force]
"""
from __future__ import annotations

import argparse
import hashlib
import math
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from skill import SCRIPTS
sys.path.append(SCRIPTS)
import pool as pool_mod
from english import rows
import entext
import qa_export

PY = [sys.executable, "-X", "utf8"]
EMU = str(Path(SCRIPTS) / "emu.py")
TEXTCOVER = str(Path(SCRIPTS) / "textcover.py")
ROM = ROOT / "build/dengeki_en.nds"
COVER = ROOT / "work/qa/cover"
WAIVE = ROOT / "docs/text_unshown.tsv"


def write_lists(msg_tsv: Path, novel_tsv: Path) -> tuple[int, int]:
    n_msg = qa_export.write_msgview_list(msg_tsv)
    novel_lines = ["# id\thex_id\thex_bytes"]
    for row in rows():
        if row["kind"] == "data":
            continue
        box = entext.group(row)
        if box != entext.NOVEL or not row["en"]:
            continue
        encoded = entext.encode(row, row["en"], box)
        novel_lines.append(f"{row['id']}\t{qa_export.hex_id(row['id'])}\t{encoded.hex()}")
    novel_tsv.parent.mkdir(parents=True, exist_ok=True)
    novel_tsv.write_text("\n".join(novel_lines) + "\n", encoding="utf-8")
    return n_msg, len(novel_lines) - 1


def write_waivers() -> int:
    lines = ["# id\treason"]
    for row in rows():
        if row["kind"] == "data":
            continue
        box = entext.group(row)
        if box in ("debug", "cursor"):
            lines.append(f"{row['id']}\tT11 developer menu (Main_Debug.pack), unreachable in normal play")
        elif box == "banner":
            lines.append(f"{row['id']}\tNDS iconBanner title shown only by DS firmware home menu, not read in-game")
    WAIVE.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return len(lines) - 1


def sha1_file(path: Path) -> str:
    h = hashlib.sha1()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--blocks", type=int, default=16)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args(argv)

    qa_export.export_all()
    COVER.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / "build/strings.tsv", COVER / "strings.tsv")

    msg_tsv = ROOT / "work/qa/msgview_strings.tsv"
    novel_tsv = ROOT / "work/qa/novel_strings.tsv"
    n_msg, n_novel = write_lists(msg_tsv, novel_tsv)
    n_waive = write_waivers()
    print(f"Prepared {n_msg} msgview strings, {n_novel} novel pages, {n_waive} waivers", flush=True)

    rhash = sha1_file(ROM)
    mhash = sha1_file(msg_tsv)
    nhash = sha1_file(novel_tsv)

    jobs: list[tuple[str, list[str], Path, int, str]] = []
    # Msgview blocks
    chunk = math.ceil(n_msg / args.blocks)
    for b in range(args.blocks):
        lo = b * chunk + 1
        hi = min(n_msg, (b + 1) * chunk)
        if lo > hi:
            break
        name = f"msgview_{b:02d}"
        out_dir = COVER / name
        frames = (hi - lo + 1) * 30 + 2500
        cmd = PY + [
            EMU, str(ROM), "--out", str(out_dir),
            "--script", "tools/debug/warp.lua",
            "--script", "tools/debug/msgview.lua",
            "--var", "SCENE='ch01'",
            "--var", f"STRINGS_TSV='{msg_tsv.as_posix()}'",
            "--var", f"FROM={lo}",
            "--var", f"TO={hi}",
            "--var", "HOLD_FRAMES=1",
            "--var", "NO_SHOTS=1",
            "--var", "FAST_LOOP=1",
            "--frames", str(frames),
            "--debugger",
        ]
        jobs.append((name, cmd, out_dir, max(300, frames // 50), f"{rhash}:{mhash}:{lo}:{hi}"))

    # Novel blocks (2 blocks of ~393 pages)
    n_blocks = 2
    n_chunk = math.ceil(n_novel / n_blocks)
    for b in range(n_blocks):
        lo = b * n_chunk + 1
        hi = min(n_novel, (b + 1) * n_chunk)
        if lo > hi:
            break
        name = f"novel_{b:02d}"
        out_dir = COVER / name
        frames = (hi - lo + 1) * 25 + 2000
        cmd = PY + [
            EMU, str(ROM), "--out", str(out_dir),
            "--script", "tools/debug/warp.lua",
            "--script", "tools/debug/novelview.lua",
            "--var", "SCENE='novel_reader'",
            "--var", f"NOVEL_TSV='{novel_tsv.as_posix()}'",
            "--var", f"FROM={lo}",
            "--var", f"TO={hi}",
            "--frames", str(frames),
            "--debugger",
        ]
        jobs.append((name, cmd, out_dir, max(240, frames // 40), f"{rhash}:{nhash}:{lo}:{hi}"))

    by_name = {j[0]: j for j in jobs}
    mdir = COVER / "_markers"
    if args.force and mdir.exists():
        shutil.rmtree(mdir, ignore_errors=True)

    def run_one(name: str) -> int:
        _, cmd, out_dir, timeout, _ = by_name[name]
        out_dir.mkdir(parents=True, exist_ok=True)
        rc = pool_mod.run_cmd(cmd, str(out_dir / "cmd.log"), timeout=timeout)
        if rc != 0:
            return rc
        log_text = (out_dir / "log.txt").read_text("utf-8", errors="replace") if (out_dir / "log.txt").exists() else ""
        if "MSGVIEW_DONE" not in log_text and "NOVELVIEW_DONE" not in log_text:
            return 2
        return 0

    results = pool_mod.run_pool(
        [j[0] for j in jobs],
        run_one,
        workers=args.jobs,
        key=lambda n: by_name[n][4],
        marker=lambda n: str(mdir / f"{n}.done"),
    )
    failed = [n for n, st in results.items() if st not in ("ok", "skipped")]
    if failed:
        print(f"Coverage blocks FAILED ({len(failed)}): {', '.join(failed)}")
        return 1

    print("All coverage blocks done; running textcover.py...", flush=True)
    return subprocess.call(
        PY + [TEXTCOVER, str(COVER), str(ROOT / "build/strings.tsv"), "--waive", str(WAIVE)],
        cwd=ROOT, stdin=subprocess.DEVNULL,
    )


if __name__ == "__main__":
    sys.exit(main())
