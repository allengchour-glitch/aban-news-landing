#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""sport_tag_wache.py — die Tags sport/outdoor/fitness muessen am TITEL verdient sein (19.12.2026).

ANLASS (GEMESSEN 19.12. 08:28 UTC): Die CJ-Gruppe «sport» (cj_category_fill.mjs) stempelt sport/outdoor/fitness auf jede ihrer
fuenf Kategorien; Babyphone, USB-Webcam, Air Cooler, Kostuem, Abendkleid, Handbrause landeten in Sport-Karten.
REGEL: data/sport_tag_regel.json (dieselbe Datei liest der Importer ueber automation/sport_tag.mjs). Nur Produkte vom Typ
«Sport & Outdoor» (nur_gruppen_typen) werden geprueft; Sneaker/Schuhe/Mode mit eigenem Typ bleiben unberuehrt.

STANDARD: TROCKEN (nur messen, Bericht dropship/SPORT-TAGS-1912.md). Schreiben nur mit SCHARF=1 und NUR die klar falschen
(Titel nicht verdient UND Treffer in der Liste «fremd» der Regeldatei), hoechstens SPORT_TAG_MAX (Standard 200) je Lauf, Eimer-Etikette,
jede Schreibung zurueckgelesen, Ledger dropship/_sport_tag.tsv (Rueckweg: Tags wieder setzen).

  python3 automation/sport_tag_wache.py --kanarien     Kanarien gegen die Regel (Exit 1 bei Fehler)
  python3 automation/sport_tag_wache.py                TROCKEN, schreibt nur den Bericht
  SCHARF=1 python3 automation/sport_tag_wache.py       schreibt (Deckel 200)
"""
import json, os, re, sys, time, unicodedata

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "automation"))
REGEL = json.load(open(os.path.join(REPO, "data", "sport_tag_regel.json"), encoding="utf-8"))
TAGS = REGEL["tags"]
TYPEN = set(REGEL["nur_gruppen_typen"])
LEDGER = os.path.join(REPO, "dropship", "_sport_tag.tsv")
SCHARF = os.environ.get("SCHARF") == "1"
MAX = int(os.environ.get("SPORT_TAG_MAX", "200"))
# Nur was EINDEUTIG fremd ist (Elektronik, Haushalt, Haustier, Kostüm, Schmuck …; Liste «fremd» in der Regeldatei) wird geschrieben.
# Unverdient, aber nicht eindeutig fremd (Taschen, Haltungsgurte, Jacken, Sneaker …) wird NUR gemeldet — der Importer lässt solche künftig ohne Tag.
FREMD = re.compile(REGEL["fremd"])


def norm(t):
    t = (t or "").lower().replace("ß", "ss")
    return "".join(c for c in unicodedata.normalize("NFD", t) if not unicodedata.combining(c))


def baue(ausser=()):
    teil = lambda o: "|".join(v for k, v in o.items() if k not in ausser)
    return re.compile(teil(REGEL["ja"])), re.compile(teil(REGEL["nein"]))


def verdient(titel, rx=None):
    ja, nein = rx or baue()
    n = norm(titel)
    return bool(ja.search(n)) and not nein.search(n)


def kanarien():
    f = 0
    for titel, soll in REGEL["kanarien"]:
        ist = verdient(titel)
        f += ist != soll
        print(f"  {'OK  ' if ist == soll else 'FEHL'} {titel} → {ist}")
    print(f"KANARIEN {len(REGEL['kanarien']) - f}/{len(REGEL['kanarien'])}")
    return 0 if not f else 1


def klar_falsch(titel):
    """Nur diese schreibt die Wache: nicht verdient UND eindeutig fremd (Liste «fremd»)."""
    return not verdient(titel) and bool(FREMD.search(norm(titel)))


def main():
    from seo_autopilot import gql
    ok, grenz, falsch, cur = 0, [], [], None
    q = "(tag:sport OR tag:outdoor OR tag:fitness) status:active product_type:'Sport & Outdoor'"
    while True:
        d = gql('query($c:String,$q:String){ products(first:250, after:$c, query:$q){ pageInfo{hasNextPage endCursor} '
                'nodes{ id handle title productType tags } } }', {"c": cur, "q": q})
        pg = d["products"]
        for p in pg["nodes"]:
            if p["productType"] not in TYPEN or not any(t in TAGS for t in p["tags"]):
                continue
            if verdient(p["title"]):
                ok += 1
            elif klar_falsch(p["title"]):
                falsch.append(p)
            else:
                grenz.append(p)
        if not pg["pageInfo"]["hasNextPage"]:
            break
        cur = pg["pageInfo"]["endCursor"]
    geschrieben = fehler = 0
    if SCHARF:
        for p in falsch[:MAX]:
            weg = [t for t in p["tags"] if t in TAGS]
            r = gql('mutation($id:ID!,$t:[String!]!){ tagsRemove(id:$id, tags:$t){ userErrors{ message } } }', {"id": p["id"], "t": weg})
            if (r.get("tagsRemove") or {}).get("userErrors"):
                fehler += 1; continue
            n = gql('query($id:ID!){ product(id:$id){ tags } }', {"id": p["id"]}).get("product") or {}
            if any(t in (n.get("tags") or []) for t in weg):
                fehler += 1; continue
            geschrieben += 1
            with open(LEDGER, "a", encoding="utf-8") as f:
                f.write(f"{p['handle']}\t{time.strftime('%Y-%m-%d')}\t{'+'.join(weg)}-entfernt\t{p['title'][:80]}\n")
            time.sleep(0.3)
    modus = f" → entfernt {geschrieben}, Fehler {fehler}" if SCHARF else " (TROCKEN)"
    kopf = (f"## Wache-Lauf {time.strftime('%Y-%m-%d %H:%M')} UTC\n\nTyp «Sport & Outdoor» aktiv mit sport/outdoor/fitness: {ok + len(falsch) + len(grenz)} · "
            f"verdient: {ok} · klar falsch: {len(falsch)}{modus} · unverdient, nicht eindeutig fremd (nur gemeldet): {len(grenz)}\n\n")
    liste = ("### Klar falsch (erste 100)\n" + "\n".join(f"- {p['title'][:90]} (`{p['handle']}`)" for p in falsch[:100]) +
             "\n\n### Unverdient, nicht eindeutig fremd (erste 60, nie geschrieben)\n" + "\n".join(f"- {p['title'][:90]}" for p in grenz[:60]) + "\n")
    with open(os.path.join(REPO, "dropship", "_sport_tag_lauf.md"), "w", encoding="utf-8") as f:
        f.write(kopf + liste)
    print(f"SPORT-TAGS: {ok} verdient · {len(falsch)} klar falsch{modus} · {len(grenz)} nicht eindeutig fremd, nur gemeldet → dropship/_sport_tag_lauf.md")
    return 0 if not fehler else 1


if __name__ == "__main__":
    sys.exit(kanarien() if "--kanarien" in sys.argv else main())
