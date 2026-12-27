#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""bestbewertet_wache.py — Die Kollektion «⭐ Bestbewertet» hält, was ihr Text verspricht (27.12.2026).

ANLASS (gemessen 27.12.): Der Kollektionstext sagt «mindestens 4 Sternen aus mindestens 3 Bewertungen». Von 30 sichtbaren Artikeln erfüllten es
9 nicht (zuoberst eine Heizjacke mit 3,46; WLAN-Kamera 3,08; zwei Artikel ganz ohne Bewertung). Mitglieder wurden von Hand gesetzt, die Sterne
änderten sich danach, niemand prüfte nach.

REGEL: Die Grenzen kommen aus dem Text der Kollektion selbst (Regex unten). Wer sie nicht erfüllt, fliegt aus der Kollektion (Produkt bleibt im
Shop). Steht kein Versprechen im Text, tut das Werkzeug nichts. Es füllt nicht nach und ändert keine Bewertung (Import-Stopp 12.10. bleibt).
SCHRANKE: mehr als DECKEL_ANTEIL der Mitglieder auf einmal = Messfehler (z. B. Metafelder leer) → Abbruch, nichts geschrieben.

  python3 automation/bestbewertet_wache.py              nur messen (Exit 0 sauber, 1 = Verstösse)
  SCHARF=1 python3 automation/bestbewertet_wache.py     Verstösse entfernen, zurücklesen
  SCHARF=1 python3 automation/bestbewertet_wache.py --zurueck   alles aus dem Ledger wieder aufnehmen
  python3 automation/bestbewertet_wache.py --selbsttest
Wer startet DICH? automation/fixer_keepalive.sh, täglich. Test: tools/taegliche_pruefungen.py (BESTBEWERTET-TEST).
"""
import json, os, re, sys, time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
KOLLEKTIONEN = ("bestseller",)
LEDGER = os.path.join(HIER, "..", "dropship", "_bestbewertet_entfernt.tsv")
DECKEL_ANTEIL = 0.6
VERSPRECHEN = re.compile(r"mindestens\s+(\d(?:[.,]\d)?)\s+Sterne\w*\s+aus\s+mindestens\s+(\d+)\s+Bewertung", re.I)


def versprechen(html):
    """(Sterne, Stimmen) aus dem Kollektionstext oder None."""
    m = VERSPRECHEN.search(re.sub(r"<[^>]+>|&nbsp;", " ", html or ""))
    return (float(m.group(1).replace(",", ".")), int(m.group(2))) if m else None


def sterne(p):
    """(Durchschnitt, Stimmen) aus den Metafeldern reviews.rating / rating_count; ohne Bewertung (0.0, 0)."""
    try:
        return float(json.loads((p.get("s") or {}).get("value") or "{}").get("value") or 0), int(float((p.get("n") or {}).get("value") or 0))
    except (TypeError, ValueError, AttributeError):
        return 0.0, 0


def verstoesse(produkte, grenze):
    return [p for p in produkte if sterne(p)[0] < grenze[0] or sterne(p)[1] < grenze[1]]


def lade(hw, handle):
    q = ('query($h:String!,$c:String){collectionByHandle(handle:$h){id title descriptionHtml ruleSet{rules{column}} products(first:100,after:$c){pageInfo{hasNextPage '
         'endCursor} nodes{id handle status s:metafield(namespace:"reviews",key:"rating"){value} n:metafield(namespace:"reviews",key:"rating_count"){value}}}}}')
    alle, c, kopf = [], None, None
    while True:
        k = hw.gql(q, {"h": handle, "c": c})["data"]["collectionByHandle"]
        if not k:
            return None, []
        kopf = kopf or k
        alle += k["products"]["nodes"]
        if not k["products"]["pageInfo"]["hasNextPage"]:
            return kopf, alle
        c = k["products"]["pageInfo"]["endCursor"]


def aendern(hw, feld, kid, ids):
    r = hw.gql("mutation($k:ID!,$p:[ID!]!){%s(id:$k,productIds:$p){userErrors{message}%s}}" % (feld, " job{id}" if feld == "collectionRemoveProducts" else ""),
               {"k": kid, "p": ids})["data"][feld]
    if r["userErrors"]:
        raise SystemExit("PAUSE: Shopify lehnt ab: " + str(r["userErrors"])[:200])


def lauf(scharf):
    import heilversprechen_wache as hw
    rot = 0
    for h in KOLLEKTIONEN:
        kopf, prod = lade(hw, h)
        grenze = versprechen((kopf or {}).get("descriptionHtml"))
        if not kopf or kopf.get("ruleSet") or not grenze:
            print(f"BESTBEWERTET {h}: kein Versprechen im Text oder automatische Kollektion — nichts zu tun")
            continue
        weg = verstoesse(prod, grenze)
        sicht = sum(1 for p in weg if p["status"] == "ACTIVE")
        print(f"BESTBEWERTET {h}: {len(prod)} Mitglieder · Versprechen ≥ {grenze[0]:g} Sterne aus ≥ {grenze[1]} · {len(weg)} erfüllen es nicht ({sicht} sichtbar)")
        if len(prod) >= 5 and len(weg) > DECKEL_ANTEIL * len(prod):
            raise SystemExit(f"PAUSE: {len(weg)} von {len(prod)} auf einmal — eher Messfehler als Wahrheit, nichts geschrieben")
        for p in weg:
            print("   −", p["handle"][:70], *sterne(p), p["status"])
        if not weg:
            continue
        rot = 1
        if not scharf:
            continue
        with open(LEDGER, "a", encoding="utf-8") as f:
            for p in weg:
                f.write("\t".join([time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), h, p["id"], p["handle"], "%g" % sterne(p)[0], str(sterne(p)[1])]) + "\n")
        aendern(hw, "collectionRemoveProducts", kopf["id"], [p["id"] for p in weg])
        for _ in range(12):                                   # Shopify entfernt in einem Hintergrund-Auftrag
            time.sleep(5)
            rest = verstoesse(lade(hw, h)[1], grenze)
            if not rest:
                break
        print(f"   entfernt und zurückgelesen: {len(weg) - len(rest)} von {len(weg)}")
        rot = 1 if rest else 0
    return rot


def zurueck():
    import heilversprechen_wache as hw
    je = {}
    for z in open(LEDGER, encoding="utf-8"):
        t = z.rstrip("\n").split("\t")
        je.setdefault(t[1], []).append(t[2])
    for h, ids in je.items():
        kopf, _ = lade(hw, h)
        aendern(hw, "collectionAddProducts", kopf["id"], list(dict.fromkeys(ids)))
        print(f"{h}: {len(set(ids))} wieder aufgenommen")
    return 0


def selbsttest():
    b = lambda s, n: {"handle": "x", "s": {"value": json.dumps({"scale_min": "1.0", "value": s})} if s else None, "n": {"value": n} if n else None}
    f = []

    def pr(was, ok):
        if not ok:
            f.append(was)
    echt = "<p>Bestbewertet bei LuxeStyle: Produkte mit mindestens 4 Sternen aus mindestens 3 Bewertungen – die Auswahl …</p>"
    pr("Versprechen gelesen", versprechen(echt) == (4.0, 3))
    pr("Komma-Grenze", versprechen("mindestens 4,5 Sterne aus mindestens 10 Bewertungen") == (4.5, 10))
    pr("ohne Versprechen nichts", versprechen("<p>Unsere Lieblinge, ab CHF 50 gratis.</p>") is None)
    faelle = [(b("3.46", "13"), True), (b("4.8", "10"), False), (b("4.0", "9"), False), (b("5.0", "2"), True), (b("5.0", "3"), False), (b(None, None), True), (b("3.99", "50"), True)]
    pr("Fälle", [bool(verstoesse([p], (4.0, 3))) for p, _ in faelle] == [w for _, w in faelle])
    pr("kaputtes Metafeld zählt als ohne Bewertung", sterne({"s": {"value": "kein json"}, "n": {"value": "5"}}) == (0.0, 0))
    print("BESTBEWERTET-TEST: " + ("ok (11 Fälle)" if not f else "FEHLER " + " · ".join(f)))
    return 1 if f else 0


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    if "--zurueck" in sys.argv:
        sys.exit(zurueck() if os.environ.get("SCHARF") == "1" else "nur mit SCHARF=1")
    e = lauf(os.environ.get("SCHARF") == "1")
    print("FERTIG")
    sys.exit(e)
