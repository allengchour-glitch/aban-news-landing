#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""elektronik_specs_1612.py — Faktenblock «Produktdetails» bei Elektronik messen (16.12.2026, Betreiber «spezifikationen zu wenig bei elektronik»).

Elektronik = aktives Produkt mit Tag «elektronik» ODER Shopify-Kategorie unter «Electronics» ODER einem der Elektronik-Tags unten
(drohne, kopfhoerer, lautsprecher, ladegeraet, powerbank, kamera, smartwatch, beamer, …). «Zeilen» = <li> im Block
<div class="ls-produktdetails|ls-feed-details|gmc-details"> (ohne reine Versandzeilen) — dieselbe Erkennung wie cj_specs_backfill.mjs.

    python3 automation/elektronik_specs_1612.py --lesen      # Bulk-Export aktiver Produkte → /tmp/elektronik_katalog.jsonl
    python3 automation/elektronik_specs_1612.py --messen [--tage 30] [--json datei]   # Zeile «ELEKTRONIK-SPECS: …», Top 50 nach Sitzungen
    python3 automation/elektronik_specs_1612.py --liste N    # schreibt dropship/_cj_specs_elektronik.txt (besuchte zuerst, dann Rest)
    python3 automation/elektronik_specs_1612.py --selbsttest
"""
import json
import os
import re
import statistics
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
KATALOG = os.environ.get("ELEKTRONIK_KATALOG", "/tmp/elektronik_katalog.jsonl")
LISTE = os.path.join(REPO, "dropship", "_cj_specs_elektronik.txt")

ELEKTRO_TAGS = {"elektronik", "drohne", "drohnen", "kopfhoerer", "lautsprecher", "ladegeraet", "ladegerät", "powerbank", "kamera",
                "smartwatch", "beamer", "projektor", "sort-drohnen-fpv", "sort-kameradrohnen-quadrocopter", "sort-kopfhoerer-audio",
                "sort-kopfhoerer-ohrhoerer", "sort-kopfhoerer-kabellos-bluetooth", "sort-bluetooth-lautsprecher-boxen", "sort-lautsprecher",
                "sort-ladegeraete-netzteile", "sort-auto-ladegeraete", "sort-kabellos-laden", "sort-kabellos-laden-mehrfach",
                "sort-smartwatches", "sort-smartwatches-anruf", "sort-beamer-heimprojektoren", "sort-ueberwachungskameras",
                "sort-pc-komponenten", "sort-tastatur-maus", "sort-tastaturen", "sort-elektronik-kleinteile", "sort-smart-home-gadgets",
                "such-kamera", "such-projektor", "kat-laden"}
BLOCK = re.compile(r'<div class="(?:ls-produktdetails|ls-feed-details|gmc-details)">[\s\S]*?</div>')
KEY = re.compile(r"<strong>([^<]*?):?</strong>")
VERSAND_KEY = re.compile(r"^(Versand|Lieferzeit|Lieferung)$", re.I)

BULK = ('{ products(query: "status:active") { edges { node { id handle title status tags productType category { fullName } descriptionHtml '
        'variants { edges { node { sku } } } } } } }')
BULK_STAND = "query($i:ID!){ node(id:$i){ ... on BulkOperation{ id status errorCode objectCount url } } }"


def ist_elektronik(tags, kategorie):
    t = {x.lower() for x in tags or []}
    return bool(t & ELEKTRO_TAGS) or str(kategorie or "").startswith("Electronics")


def block_zeilen(body):
    """→ Liste der Schlüssel im Faktenblock (leer = kein Block / nur Versand)."""
    body = body or ""
    m = BLOCK.search(body)
    if not m:
        if "<h4>Details</h4>" in body:
            seg = body.split("<h4>Details</h4>", 1)[1].split("</ul>", 1)[0]
            return [k.strip().rstrip(":") for k in KEY.findall(seg)] or ["?"]
        return []
    keys = [k.strip().rstrip(":") for k in KEY.findall(m.group(0))]
    if keys and all(VERSAND_KEY.match(k) for k in keys):
        return []
    return [k for k in keys if not VERSAND_KEY.match(k)]


def lesen():
    from kaufwille_zeile import gql
    from bulk_laden import bulk_laden
    bid = None
    for _ in range(15):
        d = gql('mutation($q:String!){ bulkOperationRunQuery(query:$q){ bulkOperation{ id status } userErrors{ message } } }', {"q": BULK})["bulkOperationRunQuery"]
        if not d["userErrors"] and d.get("bulkOperation"):
            bid = d["bulkOperation"]["id"]; break
        print("  Bulk läuft schon — warte 20 s"); time.sleep(20)
    if not bid:
        return 3
    t0 = time.time()
    while time.time() - t0 < 900:
        time.sleep(8)
        s = gql(BULK_STAND, {"i": bid})["node"]
        if s and s["status"] == "COMPLETED":
            break
        if s and s["status"] in ("FAILED", "CANCELED", "EXPIRED"):
            print("Bulk", s); return 3
    else:
        return 3
    print(f"Bulk fertig: {s['objectCount']} Objekte nach {time.time()-t0:.0f} s")
    return 0 if bulk_laden(s["url"], KATALOG) else 3


def katalog():
    prod = {}
    with open(KATALOG, encoding="utf-8") as f:
        for l in f:
            d = json.loads(l)
            if "__parentId" in d:
                p = prod.get(d["__parentId"])
                if p is not None and d.get("sku") and not p.get("sku"):
                    p["sku"] = d["sku"]
                continue
            d["kategorie"] = (d.get("category") or {}).get("fullName") or ""
            prod[d["id"]] = d
    return [p for p in prod.values() if p.get("status") == "ACTIVE" and ist_elektronik(p.get("tags"), p["kategorie"])]


def kennzahlen(liste):
    z = [len(block_zeilen(p.get("descriptionHtml"))) for p in liste]
    mit = [x for x in z if x > 0]
    return {"aktiv": len(liste), "mit_block": len(mit), "ohne_block": len(z) - len(mit),
            "median_mit": statistics.median(mit) if mit else 0, "median_alle": statistics.median(z) if z else 0,
            "le3": sum(1 for x in z if x <= 3), "verteilung": {str(k): z.count(k) for k in sorted(set(z))}}


def besucht_map(tage):
    from besucht_specs_vorn import besucht
    return {h: (s, c) for h, s, c in besucht(tage)}


def messen(tage, json_out=None):
    liste = katalog()
    k = kennzahlen(liste)
    bes = besucht_map(tage)
    top = sorted([p for p in liste if p["handle"] in bes], key=lambda p: -bes[p["handle"]][0])[:50]
    kt = kennzahlen(top)
    cj = sum(1 for p in liste if str(p.get("sku") or "").upper().startswith(("CJ", "CJ-")))
    print(f"ELEKTRONIK-SPECS: {k['aktiv']} aktiv · mit Block {k['mit_block']} · ohne {k['ohne_block']} · Median Zeilen (mit Block) {k['median_mit']} · "
          f"≤3 Zeilen {k['le3']} · CJ-SKU {cj}")
    print(f"TOP50 ({tage} T): {len(top)} besucht · mit Block {kt['mit_block']} · Median {kt['median_mit']} · ≤3 Zeilen {kt['le3']}")
    print("Verteilung Zeilen:", k["verteilung"])
    for p in top[:15]:
        print(f"  {bes[p['handle']][0]:3} Sitz.  {len(block_zeilen(p.get('descriptionHtml'))):2} Z.  {p['handle'][:70]}")
    if json_out:
        out = {"zeit": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "tage": tage, "alle": k, "top50": kt,
               "top": [{"handle": p["handle"], "sitzungen": bes[p["handle"]][0], "zeilen": block_zeilen(p.get("descriptionHtml")), "sku": p.get("sku")} for p in top]}
        json.dump(out, open(json_out, "w"), ensure_ascii=False, indent=1)
    return 0


def liste_schreiben(n, tage=30, ausschluss=None, datei=None):
    """Besuchte Elektronik-Seiten mit ≤ 5 Zeilen zuerst (nach Sitzungen), dann Rest mit ≤ 3 Zeilen; nur CJ-SKU.
    ausschluss = Menge von Handles, die nicht auf die Liste kommen (Tagesjob elektronik_specs_tag.py: schon versucht); datei = Zielpfad (Standard LISTE)."""
    ausschluss = ausschluss or set()
    liste = [p for p in katalog() if str(p.get("sku") or "").upper().startswith("CJ") and p["handle"] not in ausschluss]
    bes = besucht_map(tage)
    a = sorted([p for p in liste if p["handle"] in bes and len(block_zeilen(p.get("descriptionHtml"))) <= 5], key=lambda p: -bes[p["handle"]][0])
    # 16.12.2026 Lauf 2: im Rest zuerst Produkte OHNE Block (Lauf 2: ohne Block 56 von 57 geschrieben; mit 1–3 Zeilen nur 1 von 93 erweitert,
    # 85 «nichts Neues»), dann dünne Blöcke — gleiche CJ-Aufrufe, mehr Ertrag.
    b = sorted([p for p in liste if p["handle"] not in bes and len(block_zeilen(p.get("descriptionHtml"))) <= 3],
               key=lambda p: len(block_zeilen(p.get("descriptionHtml"))) > 0)
    zeilen = [f"{p['handle']}\tbesucht-{bes[p['handle']][0]}" for p in a] + [f"{p['handle']}\trest" for p in b]
    zeilen = zeilen[:n]
    ziel = datei or LISTE
    tmp = ziel + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write("# Elektronik ohne/mit dünnem Faktenblock — Erzeuger automation/elektronik_specs_1612.py (besuchte zuerst)\n" + "\n".join(zeilen) + "\n")
    os.replace(tmp, ziel)
    print(f"geschrieben {ziel}: {len(zeilen)} (besucht {len(a)}, Rest {len(b)}, ausgeschlossen {len(ausschluss)})")
    return 0


def selbsttest():
    f = 0

    def ok(n, ist, soll):
        nonlocal f
        if ist != soll:
            f += 1; print(f"✗ {n}: {ist!r} ≠ {soll!r}")
    ok("tag", ist_elektronik(["Elektronik"], ""), True)
    ok("kategorie", ist_elektronik([], "Electronics > Audio > Headphones"), True)
    ok("nein", ist_elektronik(["gadget"], "Home & Garden"), False)
    ok("block", block_zeilen('<div class="ls-produktdetails"><h4>P</h4><ul><li><strong>Akku:</strong> 1</li><li><strong>Versand:</strong> x</li></ul></div>'), ["Akku"])
    ok("nur versand", block_zeilen('<div class="ls-feed-details"><ul><li><strong>Versand:</strong> x</li></ul></div>'), [])
    ok("kein block", block_zeilen("<p>x</p>"), [])
    print("SELBSTTEST", "grün" if not f else f"ROT ({f})")
    return 1 if f else 0


def main(a):
    if "--selbsttest" in a:
        return selbsttest()
    if "--lesen" in a:
        return lesen()
    tage = int(a[a.index("--tage") + 1]) if "--tage" in a else 30
    if "--liste" in a:
        return liste_schreiben(int(a[a.index("--liste") + 1]), tage)
    return messen(tage, a[a.index("--json") + 1] if "--json" in a else None)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
