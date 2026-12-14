#!/usr/bin/env python3
"""tote_produktlinks_umleiten.py — Klasse «verlinktes Produkt ist DRAFT/weg und hat keinen Redirect» (14.12.2026).

ANLASS: Aufräum-Lauf 13.12. (dropship/SAUBER-AUDIT-1312.json): 12 gedraftete Produkte (+1 nie vorhandener Handle) werden aus
11 veröffentlichten Ratgebern/Seiten verlinkt und liefern 404, weil die Draft-Läufe keinen urlRedirect setzen.

WAS ES TUT: liest Bodies aller veröffentlichten Artikel + Seiten, sammelt /products/<handle>, prüft Status (ACTIVE?) und
bestehende Weiterleitung. Für jedes nicht-ACTIVE oder fehlende Produkt OHNE Weiterleitung legt es /products/<handle> →
passende Kollektion an (Tabelle ZIELE, Stichwörter im Handle; Fallback /collections/bestseller-unter-50 ist NICHT erlaubt –
ohne Treffer meldet es nur). Body der Seiten wird NIE verändert (POD-Editor heilig).

MODUS: Standard = TROCKENLAUF (nur melden). Schreiben nur mit SCHARF=1. Exit 0 sauber, 1 = Befunde (Trockenlauf) oder Fehler.
Jede Kollektion als Ziel wird vorher auf Existenz + Veröffentlichung im Online Store geprüft (sonst kein Ziel).
Selbsttest: --selbsttest (reine Funktionen, keine Netzaufrufe).
"""
import json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Reihenfolge zählt: erster Treffer gewinnt. Wortgrenzen beachten (Handle-Teile sind durch '-' getrennt).
ZIELE = [
    (r"(^|-)(solar)(-|$)", "powerbanks-solar"),
    (r"(^|-)(power-?bank|mah)(-|$)|powerbank", "powerbanks"),
    (r"(^|-)(eau-de-parfum|parfum|parfuem|duft|eau-de-toilette)(-|$)", "parfum-duefte"),
    (r"(^|-)(foundation|make-?up|lippenstift|concealer|puder)(-|$)", "make-up"),
    (r"(^|-)(messerhalter|messer|messerschaerfer)(-|$)", "messerschaerfer"),
    (r"(^|-)(hardcase|handyhuelle|handyh)(-|$)|hardcase", "handyhuellen"),
]


def ziel_fuer(handle):
    h = handle.lower()
    for muster, coll in ZIELE:
        if re.search(muster, h):
            return coll
    return None


def handles_aus_html(html):
    return set(re.findall(r'/products/([a-z0-9][a-z0-9\-_%]*)', html or "", flags=re.I))


def selbsttest():
    fehler = 0

    def ok(b, t):
        nonlocal fehler
        if not b:
            fehler += 1
            print("FAIL", t)
    ok(ziel_fuer("30000-mah-powerbank-mit-lcd-display-9a8211") == "powerbanks", "powerbank")
    ok(ziel_fuer("wasserdichte-solar-powerbank-mit-wireless-char-623500") == "powerbanks-solar", "solar zuerst")
    ok(ziel_fuer("eau-de-parfum-fur-damen-fruchtig-floral-315586") == "parfum-duefte", "parfum")
    ok(ziel_fuer("farbwechselnde-foundation-30ml-845186") == "make-up", "foundation")
    ok(ziel_fuer("magnetischer-messerhalter-aus-massivholz-623300") == "messerschaerfer", "messerhalter")
    ok(ziel_fuer("hardcase-iphone") == "handyhuellen", "hardcase")
    ok(ziel_fuer("kleine-leine-fuer-hunde") is None, "kleine/leine kein Treffer")
    ok(ziel_fuer("unbekanntes-ding-123") is None, "kein Fallback")
    ok(handles_aus_html('<a href="/products/abc-1">x</a> <a href="https://luxestyle.ch/products/xyz-2?variant=3">y</a>') == {"abc-1", "xyz-2"}, "html")
    print("selbsttest", "OK" if not fehler else "FEHLER %d" % fehler)
    return 0 if not fehler else 1


def main():
    from kaufwille_zeile import gql
    scharf = os.environ.get("SCHARF") == "1"
    handles = {}  # handle -> quelle
    for art, feld in (("articles", "body"), ("pages", "body")):
        cur = None
        while True:
            q = "query($c:String){%s(first:50,after:$c,query:\"published_status:published\"){pageInfo{hasNextPage endCursor} nodes{handle %s}}}" % (art, feld)
            d = gql(q, {"c": cur})[art]
            for n in d["nodes"]:
                for h in handles_aus_html(n.get(feld)):
                    handles.setdefault(h, art + "/" + n["handle"])
            if not d["pageInfo"]["hasNextPage"]:
                break
            cur = d["pageInfo"]["endCursor"]
    print("verlinkte Produkt-Handles:", len(handles))
    tote = []
    for h, quelle in sorted(handles.items()):
        p = gql('query($h:String!){productByIdentifier(identifier:{handle:$h}){status}}', {"h": h}).get("productByIdentifier")
        if p and p["status"] == "ACTIVE":
            continue
        r = gql('query($q:String!){urlRedirects(first:1,query:$q){nodes{target}}}', {"q": "path:/products/" + h})["urlRedirects"]["nodes"]
        if r:
            continue
        tote.append((h, quelle, p["status"] if p else "FEHLT"))
    print("ohne Weiterleitung:", len(tote))
    gemacht = ohne_ziel = 0
    for h, quelle, st in tote:
        z = ziel_fuer(h)
        if not z:
            print("KEIN ZIEL (nur melden):", h, st, "←", quelle)
            ohne_ziel += 1
            continue
        c = gql('query($h:String!){collectionByIdentifier(identifier:{handle:$h}){id resourcePublicationsCount{count} productsCount{count}}}', {"h": z}).get("collectionByIdentifier")
        if not c or not (c.get("resourcePublicationsCount") or {}).get("count") or c["productsCount"]["count"] < 5:
            print("ZIEL UNBRAUCHBAR:", h, "→", z)
            ohne_ziel += 1
            continue
        if not scharf:
            print("TROCKEN:", h, st, "→ /collections/" + z, "←", quelle)
            continue
        r = gql("mutation($i:UrlRedirectInput!){urlRedirectCreate(urlRedirect:$i){urlRedirect{id path target} userErrors{field message}}}",
                {"i": {"path": "/products/" + h, "target": "/collections/" + z}})["urlRedirectCreate"]
        print("ANGELEGT:" if r["urlRedirect"] else "FEHLER:", h, r["urlRedirect"] or r["userErrors"])
        gemacht += 1 if r["urlRedirect"] else 0
    print("FERTIG tote_produktlinks_umleiten: angelegt=%d ohne_ziel=%d offen_trocken=%d" % (gemacht, ohne_ziel, 0 if scharf else len(tote) - ohne_ziel))
    return 0 if (scharf or not tote) and not ohne_ziel else 1


if __name__ == "__main__":
    sys.exit(selbsttest() if "--selbsttest" in sys.argv else main())
