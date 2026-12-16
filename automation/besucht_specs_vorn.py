#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""besucht_specs_vorn.py — Produktseiten, auf denen Menschen JETZT landen, bekommen den Faktenblock zuerst (16.12.2026, «Verkaufsklasse 16.12.b»).

BEFUND (ShopifyQL 7 T bis 16.12., Mensch, CH/LI, landing_page_path): Die meistbesuchte Produkt-Landeseite der Woche, «Herren-Uhr mit
Automatikwerk» (15 Sitzungen, 0 Warenkörbe), hat KEINEN Faktenblock «Produktdetails» — kein Gehäusedurchmesser, keine Armbandlänge.
Von den 40 meistbesuchten Produkt-Landeseiten hatten 11 keinen Block (u. a. Rang 1 und Rang 7, beides Uhren aus dem Google-Uhren-Test).
URSACHE: Der Nachtrag cj_specs_backfill.mjs (~400/Tag) arbeitet dropship/_cj_specs_vorn.txt (1'711 Uhren, eingefroren seit 06.12.,
«jüngste zuerst») und danach dropship/_cj_specs_prio.txt ab — die Prio-Liste stammt vom 02.09. (44'884 Zeilen «bestand», ohne Sitzungen).
Aktueller Besuch hebt ein Produkt NIRGENDS nach vorn; Rang 1 der Woche stand auf Zeile 1'708 der Vorrang-Liste.

REGEL: Täglich die Produkt-Landeseiten der letzten TAGE (30) nach Sitzungen lesen (Mensch, CH/LI), live prüfen (aktiv, noch keine Liste,
nicht im Ledger quittiert) und nach Sitzungen absteigend in dropship/_cj_specs_besucht.txt schreiben. cj_specs_backfill.mjs liest diese Datei
VOR der Vorrang-Liste (gleiche Punkte, gleiche Slots, gleiche Schreibregeln). Neuimporte bekommen den Block schon im Importer (cj_specs.mjs).

    python3 automation/besucht_specs_vorn.py --selbsttest
    python3 automation/besucht_specs_vorn.py --messen [--tage 7] [--top 40]   # Zeile «BESUCHT-FAKTEN: …», schreibt nichts
    python3 automation/besucht_specs_vorn.py --schreiben [--tage 30]           # schreibt dropship/_cj_specs_besucht.txt (atomar)
Rückweg: Datei dropship/_cj_specs_besucht.txt löschen (oder BESUCHT=0 für den Nachtrag) — die alte Reihenfolge gilt dann wieder.
"""
import json
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
ZIEL = os.path.join(REPO, "dropship", "_cj_specs_besucht.txt")
LEDGER = os.path.join(REPO, "dropship", "_cj_specs_done.txt")
LAND = "session_country IN ('Switzerland', 'Liechtenstein')"

# dieselbe Erkennung wie cj_specs_backfill.mjs (hatListe): eigener/fremder Block mit echten Zeilen oder «<h4>Details</h4>»
BLOCK = re.compile(r'<div class="(?:ls-produktdetails|ls-feed-details|gmc-details)">[\s\S]*?</div>')
KEY = re.compile(r"<strong>([^<]*?):?</strong>")
VERSAND_KEY = re.compile(r"^(Versand|Lieferzeit|Lieferung)$", re.I)


def hat_liste(body):
    body = body or ""
    if "<h4>Details</h4>" in body:
        return True
    m = BLOCK.search(body)
    if not m:
        return False
    keys = [k.strip().rstrip(":") for k in KEY.findall(m.group(0))]
    return not (keys and all(VERSAND_KEY.match(k) for k in keys))


def handle_aus_pfad(pfad):
    m = re.match(r"^(?:/fr|/en|/it)?/products/([^/?#]+)", pfad or "")
    return m.group(1) if m else None


def summiere(rows):
    """rows (ShopifyQL) → [(handle, sitzungen, warenkoerbe)] absteigend; DE- und FR-Pfad zusammengezählt (rein, testbar)."""
    agg = {}
    for r in rows:
        h = handle_aus_pfad(r.get("landing_page_path"))
        if not h:
            continue
        a = agg.setdefault(h, [0, 0])
        a[0] += int(r.get("sessions") or 0)
        a[1] += int(r.get("sessions_with_cart_additions") or 0)
    return sorted(((h, s, c) for h, (s, c) in agg.items()), key=lambda x: (-x[1], x[0]))


def ql(q):
    from kaufwille_zeile import gql
    t = gql('query($q:String!){shopifyqlQuery(query:$q){tableData{columns{name} rows} parseErrors}}', {"q": q})["shopifyqlQuery"]
    if t.get("parseErrors"):
        raise RuntimeError("ShopifyQL " + str(t["parseErrors"])[:160])
    return (t.get("tableData") or {}).get("rows") or []


def besucht(tage):
    rows = ql("FROM sessions SHOW sessions, sessions_with_cart_additions GROUP BY landing_page_path "
              f"WHERE human_or_bot_session = 'human' AND {LAND} AND landing_page_type = 'Product' "
              f"SINCE -{tage}d UNTIL today ORDER BY sessions DESC LIMIT 1000")
    return summiere(rows)


def quittiert():
    if not os.path.exists(LEDGER):
        return set()
    return {l.split("\t")[0] for l in open(LEDGER, encoding="utf-8") if l.strip()}


def pruefe(liste):
    """→ [(handle, sitzungen, warenkoerbe, urteil)]  urteil: offen | hat-liste | nicht-aktiv | fehlt | quittiert
    Je 20 Handles EINE Abfrage (products(query:"handle:a OR handle:b")): der Shop-Eimer ist mit den Dauerläufern geteilt, Einzelabfragen
    brauchten am 16.12. ~9 s je Produkt."""
    from kaufwille_zeile import gql
    done = quittiert()
    daten = {}
    for i in range(0, len(liste), 20):
        teil = [h for h, s, c in liste[i:i + 20]]
        q = " OR ".join(f"handle:{h}" for h in teil)
        d = gql("query($q:String!){products(first:20,query:$q){nodes{handle status descriptionHtml}}}", {"q": q})
        for n in d["products"]["nodes"]:
            daten[n["handle"]] = n
    aus = []
    for h, s, c in liste:
        p = daten.get(h)
        if not p:
            u = "fehlt"
        elif p["status"] != "ACTIVE":
            u = "nicht-aktiv"
        elif hat_liste(p["descriptionHtml"]):
            u = "hat-liste"
        elif h in done:
            u = "quittiert"
        else:
            u = "offen"
        aus.append((h, s, c, u))
    return aus


def zeile(geprueft, tage):
    n = len(geprueft)
    ohne = [g for g in geprueft if g[3] in ("offen", "quittiert")]
    sitz = sum(g[1] for g in geprueft)
    sitz_ohne = sum(g[1] for g in ohne)
    offen = sum(1 for g in geprueft if g[3] == "offen")
    return (f"BESUCHT-FAKTEN: {len(ohne)} von {n} besuchten Produktseiten ({tage} T) ohne Faktenblock "
            f"({sitz_ohne} von {sitz} Sitzungen) · {offen} offen für den Nachtrag")


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    tage = int(argv[argv.index("--tage") + 1]) if "--tage" in argv else 30
    top = int(argv[argv.index("--top") + 1]) if "--top" in argv else 300
    liste = besucht(tage)[:top]
    geprueft = pruefe(liste)
    print(zeile(geprueft, tage))
    for h, s, c, u in geprueft[:15]:
        if u != "hat-liste":
            print(f"  {s:3} Sitz. {c} WK  {u:11} {h}")
    if "--schreiben" in argv:
        offen = [g for g in geprueft if g[3] == "offen"]
        kopf = f"# Produkt-Landeseiten ohne Faktenblock, ShopifyQL {tage} T (Mensch, CH/LI), nach Sitzungen — Erzeuger automation/besucht_specs_vorn.py\n"
        tmp = ZIEL + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(kopf + "".join(f"{h}\tbesucht-{s}\n" for h, s, c, u in offen))
        os.replace(tmp, ZIEL)
        print(f"geschrieben: {ZIEL} ({len(offen)} Handles)")
    return 0


def selbsttest():
    fehler = 0

    def ok(name, ist, soll):
        nonlocal fehler
        if ist != soll:
            fehler += 1
            print(f"✗ {name}: {ist!r} ≠ {soll!r}")
    ok("kein Block", hat_liste("<p>Text</p>"), False)
    ok("eigener Block", hat_liste('<div class="ls-produktdetails"><ul><li><strong>Gehäusedurchmesser:</strong> 40 mm</li></ul></div>'), True)
    ok("nur Versand = leer", hat_liste('<div class="ls-feed-details"><ul><li><strong>Versand:</strong> 10–20 T</li></ul></div>'), False)
    ok("h4 Details", hat_liste("<h4>Details</h4><ul><li>x</li></ul>"), True)
    ok("Fliesstext-Stichpunkte ≠ Block", hat_liste("<ul><li><strong>Gehäuse:</strong> Stahl</li></ul>"), False)
    ok("FR-Pfad", handle_aus_pfad("/fr/products/uhr-1?variant=2"), "uhr-1")
    ok("Kollektion", handle_aus_pfad("/collections/uhren"), None)
    rows = [{"landing_page_path": "/products/a", "sessions": "3", "sessions_with_cart_additions": "0"},
            {"landing_page_path": "/fr/products/a", "sessions": "2", "sessions_with_cart_additions": "1"},
            {"landing_page_path": "/products/b", "sessions": "4", "sessions_with_cart_additions": "0"},
            {"landing_page_path": "/", "sessions": "9", "sessions_with_cart_additions": "1"}]
    ok("summe DE+FR, sortiert", summiere(rows), [("a", 5, 1), ("b", 4, 0)])
    g = [("a", 5, 1, "offen"), ("b", 4, 0, "hat-liste"), ("c", 1, 0, "quittiert")]
    ok("zeile", zeile(g, 7), "BESUCHT-FAKTEN: 2 von 3 besuchten Produktseiten (7 T) ohne Faktenblock (6 von 10 Sitzungen) · 1 offen für den Nachtrag")
    print("SELBSTTEST", "grün" if not fehler else f"ROT ({fehler})")
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
