#!/usr/bin/env python3
"""warenkorb_versandsatz_1612.py — Widerspruch im Warenkorb entfernen (16.12.2026, dropship/KASSE-ABBRUCH-1612.md).

BEFUND (Handy-Kaufweg 16.12., tools/kaufweg_handy.mjs): der Warenkorb zeigt oben «🎉 Gratis-Versand gesichert» bzw.
«Versand in der Schweiz CHF 4.90 · noch X bis zum Gratisversand», direkt darüber aber den Horizon-Standardsatz
«Preise in CHF. Versand wird beim Checkout berechnet.» — zwei Aussagen zum selben Betrag, eine davon «unbekannt».
Unklare Versandkosten sind der häufigste Kassen-Abbruchgrund. Die konkrete Zeile (warenkorb_gratisversand.py) bleibt,
der Standardsatz wird auf «Preise in CHF.» gekürzt (DE + FR, nur die *_without_discounts-Schlüssel mit «Preise in CHF»).
Rückweg: --zurueck (schreibt die Sicherung theme_backup/locales__<sprache>.json.vor-versandsatz-1612 zurück).
Aufruf: python3 automation/warenkorb_versandsatz_1612.py [--trocken|--pruefen|--zurueck]
"""
import json, os, re, sys
HIER = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HIER); sys.path.insert(0, HIER)
from warenkorb_ergaenzung_1612 import lesen, schreiben  # noqa: E402

ALT = {"de": ("Preise in CHF. Versand wird beim Checkout berechnet.", "Preise in CHF."),
       "fr": ("Prix en CHF. L’expédition est calculée lors du paiement.", "Prix en CHF.")}
RX = re.compile(r'("[a-z_]*without_discounts(?:_html)?":\s*")([^"]*)(")')


def patchen(t, sprache):
    alt, neu = ALT[sprache]
    n = 0
    def f(m):
        nonlocal n
        if m.group(2) == alt:
            n += 1
            return m.group(1) + neu + m.group(3)
        return m.group(0)
    return RX.sub(f, t), n


def sich(sprache):
    return os.path.join(REPO, "theme_backup", f"locales__{sprache}.json.vor-versandsatz-1612")


def main(a):
    from main_theme import gid
    th = gid()
    for sp in ("de", "fr"):
        name = f"locales/{sp}.json"
        t, _ = lesen(th, name)
        if "--zurueck" in a:
            schreiben(th, name, open(sich(sp), encoding="utf-8").read()); print(sp, "zurück"); continue
        neu, n = patchen(t, sp)
        rest = len([m for m in RX.finditer(neu) if m.group(2) == ALT[sp][0]])
        if "--pruefen" in a or "--trocken" in a:
            print(f"{sp}: {n} Schlüssel noch mit Standardsatz" if "--pruefen" in a else f"{sp}: würde {n} ändern"); continue
        if n == 0:
            print(sp, "schon erledigt"); continue
        json.loads(re.sub(r"^\s*/\*.*?\*/", "", neu, flags=re.S))  # gültiges JSON (Kopfkommentar der Locale weg)
        if not os.path.exists(sich(sp)):
            open(sich(sp), "w", encoding="utf-8").write(t)
        schreiben(th, name, neu)
        zurueck, _ = lesen(th, name)
        assert zurueck == neu, "Rücklesen ≠ geschrieben"
        print(f"{sp}: {n} Schlüssel geändert, zurückgelesen ok, Rest {rest}")


if __name__ == "__main__":
    main(sys.argv[1:])
