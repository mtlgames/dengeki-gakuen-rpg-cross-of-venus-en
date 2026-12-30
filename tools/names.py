"""Fill the name tables (cards, attacks, items, titles, plates, map strip) from script/names.txt.

    python -X utf8 tools/names.py           report names with no English and names that fit no listed form
    python -X utf8 tools/names.py --write   also write them into script/*.tsv (overwrites: edit names.txt, not the tsv)

Also fills lines that hold only punctuation, digits or Latin letters. Everything else belongs to tools/batches.py.
"""
import re
import sys

import batches
from batches import ROOT
from entext import ascii_form, layout_problems, plain, punctuation

BOXES = {"fighter", "battle-name", "battle-Item", "card-name", "CardList", "shop-name", "theme", "item-name", "key-name",
         "skill-name", "books", "book-title", "series", "CharacterList", "character", "speaker", "default",
         "Gakuen_TanpenSelect"}
PLACES = [  # map strip and slot labels, longest first
    ("電撃学園", "Dengeki Gakuen"), ("園原中学校", "Sonohara Middle School"), ("白城学園高校", "Hakujo High School"),
    ("聖ゲルニカ学園", "Saint Guernica Academy"), ("コロシアム", "Colosseum"), ("学園都市", "Academy City"),
    ("乃木坂邸", "Nogizaka Manor"), ("暴走ルルネルグ", "Rampaging Lulunerg"), ("ルルネルグ", "Lulunerg"),
    ("大河の自宅マンション", "Taiga's Apartment Bldg."), ("大河の部屋", "Taiga's Room"),
    ("大河と竜児の自宅前", "Outside Taiga & Ryuji's Homes"), ("鳴桜邸", "Meiou Manor"), ("御崎市", "Misaki City"),
    ("大人の国", "Land of Adults"), ("外次元", "Outer Dimension"), ("春香の部屋", "Haruka's Room"),
    ("裕人の部屋", "Yuuto's Room"), ("葉月の部屋", "Hazuki's Room"), ("コミックマーケット", "Comic Market"),
    ("コンクール会場", "Contest Hall"), ("ハッピースプリング島", "Happy Spring Island"), ("公園", "Park"),
    ("依田デパート", "Yoda Dept. Store"), ("絶夢の居城", "Zetsumu's Castle"), ("狼と香辛料", "Spice and Wolf"),
    ("バッカーノ!", "Baccano!"), ("いぬかみっ!", "Inukami!"), ("夜の購買部", "School Store at Night"), ("???", "???"),
]
ROOMS = {
    "廊下": "Hallway", "教室": "Classroom", "購買部": "School Store", "図書室": "Library", "編集部": "Editorial Office",
    "中庭": "Courtyard", "遊技場": "Arcade", "屋上": "Rooftop", "バルブ室": "Valve Room", "ポンプ室": "Pump Room",
    "体育倉庫": "Gym Storage", "選手宿舎": "Barracks", "闘技場前": "Arena Gate", "市街": "Town", "第七学区": "District 7",
    "第六学区": "District 6", "第七学区下水道": "D7 Sewers", "下水道": "Sewers", "屋外": "Grounds", "屋内": "Interior",
    "図書室前": "Outside Library", "地下駐車場": "Underground Parking", "マンション屋上": "Apartments Roof",
    "時計塔": "Clock Tower", "時空外": "Beyond Time", "コスプレ喫茶": "Cosplay Cafe", "音楽室": "Music Room",
    "控え室": "Waiting Room", "墓地": "Graveyard", "城壁": "Ramparts", "地下牢": "Dungeon", "礼拝堂": "Chapel",
    "城内": "Inside", "墓石の広間": "Grave Hall", "墓標の丘": "Grave Hill", "庭園": "Garden",
}


def key(text):
    text = ascii_form(re.sub("<BR>", "/", text, flags=re.I)).replace("〜", "~").replace("〇", "○")
    return re.sub(r"[\s　]", "", text)


def table():
    out = {}
    for line in (ROOT / "script/names.txt").read_text("utf8").splitlines():
        if line and not line.startswith("# "):
            jp, *forms = line.split(" = ")
            jp = key(jp)
            if not forms or out.get(jp, forms) != forms:
                raise ValueError(f"names.txt: bad or conflicting row {line!r}")
            out[jp] = forms
    return out


def floor(text):
    m = re.fullmatch(r"(防空壕|マンション)?(B?\d+)F", text)
    if not m:
        return ROOMS.get(text)
    level = m[2] + "F"
    return {"防空壕": "Shelter ", "マンション": "Apartments ", None: ""}[m[1]] + level


def place(jp):
    """'１章　　園原中学校　防空壕Ｂ１Ｆ' -> 'Ch. 1  Sonohara Middle School: Shelter B1F'."""
    m = re.match(r"^([\dS]+)章", text := ascii_form(jp).replace("　", " ").strip())
    head, text = (f"Ch. {m[1]}  ", text[m.end():].strip()) if m else ("", text)
    parts = text.split()
    town = dict(PLACES).get(parts[0])
    if not town or len(parts) > 2:
        return None
    if len(parts) == 1:
        return head + town
    room = floor(parts[1])
    town = town.replace(" Middle School", " Middle").replace(" High School", " High")
    return f"{head}{town}: {room}" if room else None


def english(e, names):
    box, jp = e["box"], e["_row"]["jp"]
    if box == "map":
        return place(jp)
    if box == "choice" and jp in ("はい", "いいえ"):
        return "Yes" if jp == "はい" else "No"
    if box == "dialogue":  # "<item> を手に入れました", "<person> が仲間になりました"
        text = plain(jp).replace(" / ", "")
        for tail, line in (("を手に入れました", "You got {}!"), ("が仲間になりました", "{} joined the party!")):
            if text.endswith(tail) and (forms := names.get(key(text[:-len(tail)]))):
                return line.format(forms[0])
    forms = names.get(key(jp)) if box in BOXES else None
    if forms:
        breaks = len(re.findall("<BR>", jp, re.I))
        for form in forms:
            if breaks:
                form = "\\n".join(form.rsplit("/", breaks))
            if not layout_problems(box, form, jp):
                return form
        print(f"no form fits {box} {e['id']} {jp}: {forms}")
        return None
    if not batches.JAPANESE.search(jp):
        return punctuation(jp) if box != "books" else ascii_form(plain(jp))
    return None


def main():
    names, new, missing = table(), {}, []
    for _, _, entries in batches.docs():
        for e in entries:
            if not e["box"]:
                continue
            en = english(e, names)
            if en is not None:
                new[batches.entry_key(e)] = en
            elif e["box"] in BOXES | {"map"}:
                missing.append(f"{e['id']}\t{e['box']}\t{e['jp']}")
    print("\n".join(missing))
    print(f"{len(new)} filled, {len(missing)} without English")
    if "--write" in sys.argv:
        batches.merge(new, True)
    return 1 if missing else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
