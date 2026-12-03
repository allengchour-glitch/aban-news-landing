#!/usr/bin/env python3
"""Setzt in allen ki-helfer*.html die Version (?v=<Prüfsumme>) an CSS- und JS-Links.

/css/* und /js/* werden ein Jahr lang als unveränderlich zwischengespeichert (_headers).
Ohne neue Version sehen Besucher nach einer Änderung weiter die alte Datei.
Läuft in build-pages.sh vor dem Deploy; --pruefen meldet Abweichungen (Exit 1), ändert nichts.
"""
import glob, hashlib, re, sys

DATEIEN = ["css/ki-helfer.css", "js/ki-helfer.js", "js/ki-helfer-vorlagen.js"]


def version(pfad):
    return hashlib.sha256(open(pfad, "rb").read()).hexdigest()[:12]


def main():
    pruefen = "--pruefen" in sys.argv
    v = {d: version(d) for d in DATEIEN}
    falsch = 0
    for html in sorted(glob.glob("ki-helfer*.html") + glob.glob("vorlage*.html")):
        s = open(html, encoding="utf-8").read()
        neu = s
        for d, h in v.items():
            neu = re.sub(r'(["\']/' + re.escape(d) + r')(\?v=[0-9A-Za-z]+)?(["\'])', r"\1?v=" + h + r"\3", neu)
        if neu != s:
            falsch += 1
            if not pruefen:
                open(html, "w", encoding="utf-8").write(neu)
                print("aktualisiert:", html)
            else:
                print("veraltet:", html)
    print("Versionen:", v)
    return 1 if (pruefen and falsch) else 0


if __name__ == "__main__":
    sys.exit(main())
