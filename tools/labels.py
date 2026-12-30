"""The words drawn into pictures and videos spell names the way the script does.

    python -X utf8 tools/labels.py

Reads the texts of gfx/*.tsv and gfx/video/*.tsv. A word the script never uses that is one letter or so away from a name
of glossary.md or script/names.txt is a misspelling ("Ryuuji" for Ryuji). A card's name on its art must be the name in
script/names.txt.
"""
from difflib import get_close_matches
import re
import sys

import batches
from redraw import GFX, ROOT, recipes, tsv

WORD = re.compile(r"[A-Za-z][A-Za-z'-]{3,}")
NEAR = 0.88  # Ryuuji:Ryuji is 0.91, Quantity:Quality 0.80


def words(text):
    text = re.sub(r"<[^>]*>|\\n|\n", " ", re.sub(r"\{\S+ |\}", "", text))
    return [re.sub(r"'s$|[-']+$", "", w) for w in WORD.findall(text)]


def labels():
    for ops in recipes().values():
        for op in ops:
            if op[5]:
                yield op[0], op[5]
    for path in sorted((GFX / "video").glob("*.tsv")):
        for n, cols in tsv(path):
            yield f"{path.name}:{n}", cols[-1]


def misspelt(texts):
    names = {}
    lines = (ROOT / "script/names.txt").read_text("utf8").splitlines()
    for text in [line.split(" = ", 1)[1].replace("/", " ") for line in lines if " = " in line] + \
            [en for _, ens, _ in batches.glossary() for en in ens]:
        names |= {w.lower(): w for w in words(text) if w[0].isupper()}
    used = set(names)
    for path in (ROOT / "script").glob("*.tsv"):
        head, *rows = path.read_text("utf8").splitlines()
        if "en" in (head := head.split("\t")):
            used |= {w.lower() for row in rows for w in words(row.split("\t")[head.index("en")])}
    for where, text in texts:
        for word in words(text):
            if word.lower() not in used and (near := get_close_matches(word.lower(), names, 1, NEAR)):
                yield f"{where}: {word!r} is close to the name {names[near[0]]!r}"


def main():
    texts = list(labels())
    bad = list(misspelt(texts))
    print(*bad, f"{len(texts)} texts on pictures and videos, {len(bad)} misspelt names", sep="\n")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
