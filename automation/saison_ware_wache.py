#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""saison_ware_wache.py — Saisonware mit hartem Datum: Lieferfrist länger als bis zum Anlass → aus dem Verkauf (30.11.2026).

ANLASS: Am 30.11. standen 21 Adventskalender mit CJ-Direktversand (10–20 Werktage) im Verkauf; bestellt am letzten Tag vor Advent kommen
sie frühestens um den 15.12. Der Betreiber hat die 21 auf Frage bestätigt («Ja, alle 21 auf DRAFT»). Dauer-Anweisung 05.10.: jede behobene
Klasse bekommt Regel + Wächter, der auch NEUE Importe erfasst — der CJ-Grind legt laufend neue Ware an, auch Adventskalender.

WAS DIESER WÄCHTER TUT (täglich aus dem Aufseher):
  Liegt heute im Sperrfenster einer Regel (Advent: 03.11. bis 30.09. des Folgejahres — früher bestellt kommt Direktversand noch bis zum 1.12.),
  sucht er aktive Produkte mit dem Titelmuster, die CJ-Direktversand sind (Tag `cj-real`, kein Schweizer-Lager-Tag), und
    --live    setzt sie auf DRAFT + Tag `saison-vorbei-<regel>-<JJJJ>`, schreibt sie in `dropship/saison-ware/manifest.jsonl`
    (ohne --live: nur Meldung). Obergrenze 40 je Lauf. Rückweg: --zurueck [regel] (nur Manifest-Einträge, nie fremde Produkte).
  Meldung: eine Zeile «SAISON-WARE: …» nur bei Befund, bei Ausfall «unklar».
Nur die Klasse Adventskalender ist vom Betreiber freigegeben; weitere Regeln (Valentinstag, Ostern …) erst nach seinem Ja in REGELN eintragen.

  python3 automation/saison_ware_wache.py [--live]
  python3 automation/saison_ware_wache.py --zurueck advent
  python3 automation/saison_ware_wache.py --selbsttest
"""
import datetime as dt
import json
import os
import re
import sys
import urllib.request

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(REPO, "dropship", "saison-ware", "manifest.jsonl")
SHOP = "au3j0y-hq.myshopify.com"
OBERGRENZE = 40
SCHWEIZ_TAGS = ("profil-ch-lager", "ch-lager", "blitzversand", "fortura", "eu-lager-de-geprueft")

# Titelmuster mit Wortgrenze: «Adventskalender», «Advents-Kalender», «Advent Calendar»; NICHT «Adventure-Rucksack».
REGELN = {
    "advent": {
        "titel": re.compile(r"\badvents?[-\s]?kalender|\badvent[-\s]calendar", re.I),
        "suche": "title:*advent*",
        "von": (11, 3),    # ab hier kommt Direktversand (bis zu 28 Tage) nicht mehr vor dem 1.12. an
        "bis": (9, 30),    # ab 1.10. wieder verkäuflich (Saisonstart im Herbst)
    },
}


def im_fenster(regel, heute):
    m, t = (heute.month, heute.day)
    von, bis = regel["von"], regel["bis"]
    return (m, t) >= von or (m, t) <= bis


def ist_direktversand(tags):
    return "cj-real" in tags and not any(t in tags for t in SCHWEIZ_TAGS)


def passende(regel, produkte):
    return [p for p in produkte if regel["titel"].search(p["title"] or "") and ist_direktversand(p["tags"])]


def gql(q, v=None):
    tok = open("/tmp/cj_shop_token.txt").read().strip()
    req = urllib.request.Request(f"https://{SHOP}/admin/api/2026-01/graphql.json",
                                 data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                 headers={"X-Shopify-Access-Token": tok, "Content-Type": "application/json"})
    d = json.load(urllib.request.urlopen(req, timeout=60))
    if d.get("errors"):
        raise RuntimeError(str(d["errors"])[:200])
    return d["data"]


def aktive(regel):
    out, cur = [], None
    while True:
        d = gql('query($c:String,$q:String){products(first:100, after:$c, query:$q){pageInfo{hasNextPage endCursor} nodes{id handle title tags}}}',
                {"c": cur, "q": f"status:active AND {regel['suche']}"})["products"]
        out += d["nodes"]
        if not d["pageInfo"]["hasNextPage"]:
            return out
        cur = d["pageInfo"]["endCursor"]


def lauf(live, heute):
    meld, fehler = [], 0
    for name, regel in REGELN.items():
        if not im_fenster(regel, heute):
            continue
        treffer = passende(regel, aktive(regel))
        if not treffer:
            continue
        tag = f"saison-vorbei-{name}-{heute.year}"
        if not live:
            meld.append(f"{name}: {len(treffer)} aktive Direktversand-Produkte im Sperrfenster (Trockenlauf)")
            continue
        ok = []
        for p in treffer[:OBERGRENZE]:
            try:
                r = gql('mutation($i:ProductUpdateInput!){productUpdate(product:$i){userErrors{message}}}', {"i": {"id": p["id"], "status": "DRAFT"}})["productUpdate"]
                if r["userErrors"]:
                    fehler += 1
                    continue
                gql('mutation($id:ID!,$t:[String!]!){tagsAdd(id:$id,tags:$t){userErrors{message}}}', {"id": p["id"], "t": [tag]})
                ok.append(p)
            except Exception:  # noqa: BLE001
                fehler += 1
        if ok:
            os.makedirs(os.path.dirname(MANIFEST), exist_ok=True)
            with open(MANIFEST, "a", encoding="utf-8") as f:
                for p in ok:
                    f.write(json.dumps({"regel": name, "tag": tag, "id": p["id"], "handle": p["handle"], "stand": heute.isoformat()}, ensure_ascii=False) + "\n")
            meld.append(f"{name}: {len(ok)} neue Direktversand-Produkte auf DRAFT (Lieferfrist > Anlass, Tag {tag}; Rückweg --zurueck {name})"
                        + (f", {len(treffer) - len(ok)} über der Obergrenze" if len(treffer) > len(ok) else ""))
    if fehler:
        meld.append(f"{fehler} Fehler beim Schreiben")
    return meld


def zurueck(name):
    if not os.path.exists(MANIFEST):
        print("kein Manifest")
        return
    n = 0
    for z in open(MANIFEST, encoding="utf-8"):
        e = json.loads(z)
        if e["regel"] != name:
            continue
        gql('mutation($i:ProductUpdateInput!){productUpdate(product:$i){userErrors{message}}}', {"i": {"id": e["id"], "status": "ACTIVE"}})
        gql('mutation($id:ID!,$t:[String!]!){tagsRemove(id:$id,tags:$t){userErrors{message}}}', {"id": e["id"], "t": [e["tag"]]})
        n += 1
    print(f"zurück: {n}")


def selbsttest():
    f = []

    def gl(n, ist, soll):
        if ist != soll:
            f.append(f"{n}: {ist!r} ≠ {soll!r}")
    r = REGELN["advent"]
    for t, soll in (("Adventskalender mit 24 Türchen", True), ("Advents-Kalender Set", True), ("Advent Calendar Beauty", True),
                    ("Adventure-Rucksack für Outdoor", False), ("Weihnachtsdeko Kranz", False), ("Socken-Adventskalender 24 Paar", True)):
        gl(f"Titel {t}", bool(r["titel"].search(t)), soll)
    for d, soll in ((dt.date(2026, 11, 2), False), (dt.date(2026, 11, 3), True), (dt.date(2026, 12, 15), True), (dt.date(2027, 9, 30), True),
                    (dt.date(2027, 10, 1), False), (dt.date(2026, 10, 20), False)):
        gl(f"Fenster {d}", im_fenster(r, d), soll)
    gl("Direktversand cj-real", ist_direktversand(["cj-real"]), True)
    gl("Schweizer Lager bleibt", ist_direktversand(["cj-real", "profil-ch-lager"]), False)
    gl("ohne cj-real bleibt", ist_direktversand(["fortura"]), False)
    gl("passende filtert Titel UND Versand",
       [p["handle"] for p in passende(r, [{"title": "Adventskalender A", "tags": ["cj-real"], "handle": "a"},
                                          {"title": "Adventskalender B", "tags": ["cj-real", "ch-lager"], "handle": "b"},
                                          {"title": "Adventure Rucksack", "tags": ["cj-real"], "handle": "c"}])], ["a"])
    if f:
        print("SELBSTTEST FEHLER:\n  " + "\n  ".join(f))
        return 1
    print("SELBSTTEST OK (15 Prüfungen)")
    return 0


def main():
    if "--selbsttest" in sys.argv:
        return selbsttest()
    if "--zurueck" in sys.argv:
        zurueck(sys.argv[sys.argv.index("--zurueck") + 1] if len(sys.argv) > sys.argv.index("--zurueck") + 1 else "advent")
        return 0
    try:
        meld = lauf("--live" in sys.argv, dt.date.today())
    except Exception as e:  # noqa: BLE001
        print(f"SAISON-WARE: unklar ({type(e).__name__}: {str(e)[:70]})")
        return 0
    if meld:
        print("SAISON-WARE: " + " · ".join(meld))
    return 0


if __name__ == "__main__":
    sys.exit(main())
