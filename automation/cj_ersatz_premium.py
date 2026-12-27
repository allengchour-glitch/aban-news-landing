#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""cj_ersatz_premium.py — teure Ware bei CJ suchen: Was gibt es ab USD 80, das zu LuxeStyle passt? (28.12.2026)

ANLASS: Betreiber 27.12. «schaue bessere und teure produkt», «ja maximum», «teuerste sachen auch», «js» (Suche nach dem Punkte-Reset).
LIEST NUR. Kein Produkt wird angelegt, nichts bestellt. Der Name beginnt mit «cj_ersatz», damit die wenigen Aufrufe nicht hinter dem
Kosten-Nachtrag warten (cj_takt.IMMER_FREI). Kosten: listV2 = 50 Punkte je Aufruf, product/query und freightCalculate je 10.

  python3 automation/cj_ersatz_premium.py --suche ZIEL.json          je Suchwort eine Seite (50 Treffer) ab USD 80
  python3 automation/cj_ersatz_premium.py --pruefen ZIEL.json PID…   Varianten, Gewicht, Fracht CN→CH, Verkaufspreis nach unserer Regel
  python3 automation/cj_ersatz_premium.py --selbsttest
"""
import json
import os
import re
import subprocess
import sys
import urllib.parse

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
AB_USD = float(os.environ.get("AB_USD", "80"))
SUCHE = {
    "Ledertaschen": ["genuine leather handbag women", "leather briefcase men", "crocodile leather bag"],
    "Uhren": ["automatic mechanical watch men", "sapphire automatic watch", "women luxury watch"],
    "Schmuck": ["18K gold necklace", "natural gemstone ring gold", "pearl necklace"],
    "Sonnenbrillen": ["polarized sunglasses titanium"],
    "Portemonnaies": ["genuine leather wallet"],
    "Reisetaschen": ["leather travel duffel bag", "aluminum luggage"],
    "Schmuckkästen": ["jewelry box leather large", "watch winder box"],
    "Kleidung": ["leather jacket men genuine", "cashmere coat women", "down jacket women fur"],
    "Zuhause": ["crystal chandelier", "massage chair", "robot vacuum cleaner", "projector 4k"],
    "Freizeit": ["electric scooter", "telescope astronomical", "electric guitar"],
}
# Klassen, die im Shop gesperrt sind (nur Vorfilter für die Liste; das volle Tor steht im Importer)
SPERRE = re.compile(r"\b(knife|knives|sword|dagger|axe|gun|rifle|airsoft|holster|crossbow|drone|quadcopter|cigar\w*|vape|hookah|sex|erotic|costume|cosplay|helmet)\b", re.I)


def zahl_preis(s):
    """«92.50 -- 138.20» → (92.5, 138.2); «85» → (85.0, 85.0); Unsinn → (None, None)."""
    z = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", str(s or "").replace(",", ""))]
    return (min(z), max(z)) if z else (None, None)


def zeile(x, gruppe, wort):
    lo, hi = zahl_preis(x.get("nowPrice") or x.get("sellPrice"))
    return {"pid": str(x.get("id") or ""), "name": (x.get("nameEn") or "").strip(), "usd": lo, "usd_max": hi, "gruppe": gruppe, "wort": wort,
            "gelistet": x.get("listedNum"), "lager": x.get("warehouseInventoryNum"), "sku": x.get("sku"), "bild": x.get("bigImage"),
            "kat": x.get("threeCategoryName") or x.get("twoCategoryName"), "typ": x.get("productType")}


def passt(z, ab=AB_USD):
    return bool(z["pid"] and z["name"] and z["usd"] is not None and z["usd"] >= ab and not SPERRE.search(z["name"]))


def suchen(ziel):
    from cj_versand_ch_guard import cj
    alle, bericht = {}, []
    for gruppe, woerter in SUCHE.items():
        for w in woerter:
            code, d, msg = cj(f"/product/listV2?page=1&size=50&startSellPrice={AB_USD:.0f}&keyWord=" + urllib.parse.quote(w))
            roh = ((d or {}).get("content") or [{}])[0].get("productList") or [] if code == 200 else []
            gut = [z for z in (zeile(x, gruppe, w) for x in roh) if passt(z)]
            for z in gut:
                alle.setdefault(z["pid"], z)
            bericht.append({"gruppe": gruppe, "wort": w, "code": code, "total": (d or {}).get("totalRecords") if isinstance(d, dict) else None,
                            "treffer": len(roh), "ab_preis": len(gut), "meldung": "" if code == 200 else msg[:120]})
            print(f"{gruppe:14s} {w:34s} code {code} · {len(roh):3d} Treffer · {len(gut):3d} ab USD {AB_USD:.0f}", flush=True)
    with open(ziel, "w", encoding="utf-8") as f:
        json.dump({"ab_usd": AB_USD, "bericht": bericht, "produkte": sorted(alle.values(), key=lambda z: -z["usd"])}, f, ensure_ascii=False, indent=1)
    print(f"{len(alle)} verschiedene Produkte ab USD {AB_USD:.0f} → {ziel}")


def chf(usd_gesamt, gramm):
    """Verkaufspreis nach der Regel der Importer (automation/cj_preis.mjs), damit keine zweite Formel entsteht."""
    code = f"import('{os.path.join(HIER, 'cj_preis.mjs')}').then(m=>console.log(m.chf({float(usd_gesamt)},{int(gramm)})))"
    r = subprocess.run(["/opt/node22/bin/node", "-e", code], capture_output=True, text=True, timeout=30)
    return r.stdout.strip() or None


def pruefen(ziel, pids):
    from cj_versand_ch_guard import cj
    from cj_ersatz_suche import optionen, KANARIENVOGEL_VID
    if not optionen(KANARIENVOGEL_VID)[0]:
        sys.exit("⛔ Kanarienvogel #1018 ohne Versandweg: Werkzeug blind, kein Urteil")
    d = json.load(open(ziel, encoding="utf-8"))
    nach = {p["pid"]: p for p in d["produkte"]}
    for pid in pids:
        code, det, msg = cj("/product/query?pid=" + pid)
        vs = (det or {}).get("variants") or []
        if code != 200 or not vs:
            print(f"?  {pid} keine Varianten ({msg[:60]})"); continue
        v = vs[0]
        n, fracht = optionen(v["vid"])
        ek = zahl_preis(v.get("variantSellPrice"))[0]
        g = int(float(v.get("variantWeight") or 0))
        e = {"varianten": len(vs), "ek_usd": ek, "gramm": g, "ch_wege": n, "fracht_usd": fracht, "vk_chf": chf(ek, g) if ek and n else None,
             "bilder": len((det or {}).get("productImageSet") or []), "material": (det or {}).get("materialNameEnSet") or (det or {}).get("materialNameEn")}
        nach.setdefault(pid, {"pid": pid, "name": (det or {}).get("productNameEn")}).update(e)
        print(f"{'✅' if n else '⛔'} {pid} EK {ek} USD · Fracht {fracht} USD ({n} Wege) · {g} g · VK {e['vk_chf']} CHF · {len(vs)} Var. · {nach[pid]['name'][:70]}", flush=True)
        json.dump(d, open(ziel, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def selbsttest():
    rot, n = [], 0

    def p(name, ok):
        nonlocal n
        n += 1
        if not ok:
            rot.append(name)

    p("Spanne", zahl_preis("92.50 -- 138.20") == (92.5, 138.2))
    p("ein Preis", zahl_preis("85") == (85.0, 85.0) and zahl_preis(120.4) == (120.4, 120.4))
    p("Tausender", zahl_preis("1,250.00") == (1250.0, 1250.0))
    p("leer", zahl_preis(None) == (None, None) and zahl_preis("n/a") == (None, None))
    z = zeile({"id": 7, "nameEn": " Genuine Leather Handbag ", "sellPrice": "95.00", "nowPrice": "82.10 -- 99.00"}, "Ledertaschen", "x")
    p("nowPrice geht vor", z["usd"] == 82.1 and z["pid"] == "7" and z["name"] == "Genuine Leather Handbag")
    p("ab 80 passt", passt(z, 80) and not passt(z, 90))
    p("ohne Preis raus", not passt(zeile({"id": 1, "nameEn": "Bag"}, "g", "w"), 80))
    p("Klinge raus", not passt(zeile({"id": 1, "nameEn": "Damascus Knife Leather", "sellPrice": "120"}, "g", "w"), 80))
    p("Drohne und Helm raus", not passt(zeile({"id": 1, "nameEn": "4K Drone", "sellPrice": "120"}, "g", "w"), 80)
      and not passt(zeile({"id": 1, "nameEn": "Motorcycle Helmet", "sellPrice": "120"}, "g", "w"), 80))
    p("Wortgrenze: Begun, Gunmetal bleiben", passt(zeile({"id": 1, "nameEn": "Gunmetal Watch", "sellPrice": "120"}, "g", "w"), 80))
    print(f"SELBSTTEST {'OK' if not rot else 'ROT'} (cj_ersatz_premium, {n} Prüfungen)" + ("" if not rot else ": " + "; ".join(rot)))
    return 0 if not rot else 1


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--selbsttest"]:
        sys.exit(selbsttest())
    if len(a) == 2 and a[0] == "--suche":
        suchen(a[1])
    elif len(a) > 2 and a[0] == "--pruefen":
        pruefen(a[1], a[2:])
    else:
        sys.exit(__doc__)
