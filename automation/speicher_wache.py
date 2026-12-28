#!/usr/bin/env python3
"""speicher_wache.py — USB-Sticks, Speicherkarten und SSD mit erfundener Kapazität aus dem Verkauf (28.12.2026).

BEFUND: ein USB-Stick «128 TB» für CHF 18.90, einer «16 TB» für CHF 19.90, eine Notebook-SSD «4 TB» billiger als dieselbe mit 1 TB. Solche Speicher melden dem
Computer eine falsche Grösse und überschreiben die Daten, sobald der echte Platz voll ist. Gemessen an 61 Speicherartikeln: Echte kosten ab CHF 90 je Terabyte,
die drei gefälschten 0 bis 62.
REGEL: Datenträger ab 256 GB unter CHF 75 je TB, oder Stick/Karte über 2 TB → ganzer Artikel auf Entwurf + Tag speicher-falsch-nicht-live (die Endung sperrt jeden Wiederbeleber).
NIE: Gehäuse, Dockingstationen, Kartenleser, Hüllen, Konsolen, Kameras — dort ist die Zahl die unterstützte Grösse.
    python3 automation/speicher_wache.py --selbsttest
    python3 automation/speicher_wache.py             # Probelauf (Exit 2 = etwas zu tun)
    SCHARF=1 python3 automation/speicher_wache.py    # auf Entwurf (höchstens CAP=10 je Lauf)
"""
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER)
KATALOG, TAG = "/tmp/anschluss_katalog.jsonl", "speicher-falsch-nicht-live"
PRO_TB, AB_GB, STICK_TB = 75.0, 256, 2
WARE = re.compile(r"usb-?stick|flash-?laufwerk|flash-?speicher|speicherstick|speicherkarte|micro-?sd|\btf\b|\bssd\b|festplatte|pendrive|datenträger", re.I)
STICK = re.compile(r"stick|flash|speicherkarte|micro-?sd|\btf\b|pendrive", re.I)
KEIN = re.compile(r"gehäuse|docking|adapter|leser|hülle|\bbox\b|etui|kühler|kabel|kamera|konsole|lampe|programmer|halter|rekorder|\bcam\b|tasche|wächter|wache|ständer", re.I)
GROESSE = re.compile(r"(?<![\w.,])(\d{1,4}) ?(TB|GB)\b", re.I)
FRAGE = "query($i:[ID!]!){nodes(ids:$i){... on Product{id title status tags variants(first:100){nodes{title price}}}}}"


def gb(t):
    m = GROESSE.search(t or "")
    return int(m[1]) * (1000 if m[2].upper() == "TB" else 1) if m else 0


def urteil(p):
    """→ Grund oder ''."""
    t = p["title"]
    if not WARE.search(t) or KEIN.search(t):
        return ""
    F = []
    for v in p["variants"]["nodes"]:
        g = gb(v["title"]) or gb(t); preis = float(v["price"])
        if g >= AB_GB and preis > 0 and preis / g * 1000 < PRO_TB or g > STICK_TB * 1000 and STICK.search(t):
            F.append((g, preis))
    if not F:
        return ""
    g, preis = max(F)
    return f"{g // 1000} TB" * (g >= 1000) + f"{g} GB" * (g < 1000) + f" für CHF {preis:.2f} ({preis / g * 1000:.0f} je TB, echte ab 90)"


def selbsttest():
    F = []; ok = lambda n, a, b: None if a == b else F.append(f"{n}: {a!r} ≠ {b!r}")
    P = lambda t, *v: {"title": t, "variants": {"nodes": [{"title": a, "price": str(b)} for a, b in v]}}
    ok("16 TB", bool(urteil(P("USB-Stick aus Metall", ("Schwarz-1 TB", 15.9), ("Schwarz-16 TB", 19.9)))), True); ok("128TB", bool(urteil(P("USB-C Dual-Flash-Laufwerk", ("Gold / 128TB", 18.9)))), True)
    ok("SSD 4 TB zu billig", bool(urteil(P("Schnelle SSD für Notebooks", ("4 TB", 39.9)))), True); ok("Stick 4 TB teuer", bool(urteil(P("USB-Stick", ("4 TB", 900)))), True)
    ok("echte SSD", urteil(P("Mini-SSD", ("1 TB", 185.9), ("512 GB", 111.9))), ""); ok("echte 2 TB", urteil(P("Magnetische Mobile SSD", ("2TB", 376.9))), ""); ok("Stick 128 GB", urteil(P("USB-Stick Pinguin", ("128GB", 19.0))), "")
    ok("Karte 256 GB", urteil(P("TF (micro-SD) Speicherkarte", ("256GB", 34.0))), ""); ok("Gehäuse", urteil(P("Festplattengehäuse bis 16 TB", ("16 TB", 17.9))), ""); ok("Konsole", urteil(P("Retro-Konsole mit Speicherkarte", ("256 GB", 60.0))), "")
    ok("Grösse im Titel", bool(urteil(P("USB-Stick 2 TB", ("Rot", 15.9)))), True); ok("Festplatte", urteil(P("Externe Festplatte", ("2 TB", 196.9))), ""); ok("Preis 0", urteil(P("SSD", ("1 TB", 0))), "")
    ok("andere Ware", urteil(P("Notebook mit grossem Speicher", ("1 TB", 20))), ""); ok("kleine Karte billig", urteil(P("USB-Stick", ("128 GB", 5.0))), ""); ok("grosse SSD zum echten Preis", urteil(P("Externe SSD", ("4 TB", 700))), "")
    ok("Stick 2 TB zum echten Preis", urteil(P("USB-Stick", ("2 TB", 260))), ""); ok("ab 256 GB", bool(urteil(P("USB-Stick", ("256 GB", 9.9)))), True)
    ok("Grund", urteil(P("USB-Stick", ("16 TB", 19.9))), "16 TB für CHF 19.90 (1 je TB, echte ab 90)")
    print("SPEICHER-WACHE Selbsttest:", "OK" if not F else "FEHLER\n  " + "\n  ".join(F)); return 1 if F else 0


def main():
    from kaufwille_zeile import gql
    scharf, cap = os.environ.get("SCHARF") == "1", int(os.environ.get("CAP", "10")); ids = {}
    if os.path.exists(KATALOG):
        for l in open(KATALOG, encoding="utf-8"):
            d = json.loads(l)
            if d["status"] == "ACTIVE" and WARE.search(d["title"]) and not KEIN.search(d["title"]): ids[d["id"]] = 1
    neu = gql("query{products(first:250,sortKey:CREATED_AT,reverse:true,query:\"status:active\"){nodes{id title}}}")["products"]["nodes"]
    if len(neu) < 100: raise RuntimeError("Neuware nicht lesbar")
    ids.update({p["id"]: 1 for p in neu if WARE.search(p["title"]) and not KEIN.search(p["title"])}); ids = list(ids); n = gut = schlecht = 0
    for k in range(0, len(ids), 15):
        for p in gql(FRAGE, {"i": ids[k:k + 15]})["nodes"]:
            u = urteil(p) if p and p["status"] == "ACTIVE" else ""
            if not u: continue
            n += 1; print(f"  falsch {p['id'].split('/')[-1]} {p['title'][:70]} | {u}")
            if not scharf or gut + schlecht >= cap: continue
            e = gql("mutation($p:ProductUpdateInput!){productUpdate(product:$p){product{status tags} userErrors{message}}}", {"p": {"id": p["id"], "status": "DRAFT", "tags": sorted({*p["tags"], TAG})}})["productUpdate"]
            q = gql(FRAGE, {"i": [p["id"]]})["nodes"][0]; r = not e["userErrors"] and q["status"] == "DRAFT" and TAG in q["tags"]; gut += r; schlecht += not r
    print(f"{'FERTIG ' + time.strftime('%FT%TZ', time.gmtime()) + ': ' if not schlecht and (scharf or not n) else ''}SPEICHER-WACHE: {len(ids)} Datenträger · {n} mit erfundener Kapazität" + (f" · {gut} vom Netz · {schlecht} Fehler" if scharf else ""))
    return 1 if schlecht else 2 if n and not scharf else 0


if __name__ == "__main__":
    sys.exit(selbsttest() if "--selbsttest" in sys.argv else main())
