#!/usr/bin/env python3
"""fr_versandpreis_wache.py — alter Versandpreis CHF 7 in französischen Übersetzungen (15.12.2026).

ANLASS: Der Versand CH unter CHF 50 kostet seit 13.12.2026 CHF 4.90 (vorher 7.00). Die deutschen Texte wurden umgestellt,
die FR-Übersetzungen nicht: weihnachtspyjama-familie, eine weitere Kollektion und zwei Seiten sagten am 15.12. noch
«CHF 7» bzw. «CHF 7.00» (behoben, Sicherung dropship/_fr_chf7_vor_1512.json). Rücksendekosten «CHF 7–15» sind etwas anderes
und zählen NICHT.

    python3 tools/fr_versandpreis_wache.py              # liest Kollektionen, Seiten, Artikel, Richtlinien (fr); letzte Zeile «FR-VERSANDPREIS: …»
    python3 tools/fr_versandpreis_wache.py --selbsttest
Nur lesen.
"""
import os
import re
import sys

ALT = re.compile(r"CHF\s*7(?:[.,]00|[.,]-)?(?![\d–\-])(?![.,]\d)|(?<![\d.,])7(?:[.,]00)?\s*CHF")   # 16.12.: auch «CHF 7.»/«CHF 7,» am Satzende (übersah 7 Stellen)
TYPEN = ["COLLECTION", "PAGE", "ARTICLE", "SHOP_POLICY"]


def treffer(text):
    return [m.group(0) for m in ALT.finditer(text or "")]


def selbsttest():
    f = []
    ja = ["la livraison coûte CHF 7 et", "Suisse : CHF 7.00 · GRATUIT", "coûte <strong>CHF 7.00</strong>", "7.00 CHF", "CHF 7.-", "en dessous CHF 7. Délai", "Livraison CHF 7, gratuite"]
    nein = ["frais de retour (CHF 7–15)", "Vous (CHF 7-15)", "CHF 4.90", "CHF 17.90", "CHF 70", "CHF 7.90", "CHF 27"]
    for t in ja:
        if not treffer(t):
            f.append(f"übersehen: {t}")
    for t in nein:
        if treffer(t):
            f.append(f"Fehlalarm: {t}")
    print("SELBSTTEST " + ("OK" if not f else "FEHLGESCHLAGEN: " + "; ".join(f)) + f" ({len(ja) + len(nein)} Fälle)")
    return 0 if not f else 1


def main():
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "automation"))
    from kaufwille_zeile import gql
    funde, n = [], 0
    for typ in TYPEN:
        cur = None
        while True:
            d = gql('query($t:TranslatableResourceType!,$a:String){translatableResources(resourceType:$t,first:100,after:$a){pageInfo{hasNextPage endCursor} '
                    'nodes{resourceId translations(locale:"fr"){key value}}}}', {"t": typ, "a": cur})
            if not d:
                print(f"FR-VERSANDPREIS: unklar ({typ} nicht lesbar)")
                return 1
            tr = d["translatableResources"]
            for nd in tr["nodes"]:
                n += 1
                for t in nd["translations"]:
                    for h in treffer(t["value"]):
                        funde.append((nd["resourceId"], t["key"], h))
            if not tr["pageInfo"]["hasNextPage"]:
                break
            cur = tr["pageInfo"]["endCursor"]
    for x in funde[:10]:
        print("  ", *x)
    print(f"{'⚠️ ' if funde else ''}FR-VERSANDPREIS: {len(funde)} Stellen mit altem Versandpreis CHF 7 (von {n} Ressourcen, Soll CHF 4.90)")
    return 1 if funde else 0


if __name__ == "__main__":
    sys.exit(selbsttest() if "--selbsttest" in sys.argv else main())
