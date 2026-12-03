#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""grid5_kopf_0312.py — die 5-Spalten-Regel des Desktop-Rasters steht im Kopf statt am Dokumentende (03.12.2026, Top-Landeseiten-QA, Befund b1a-5).

BEFUND (Prüfer + eigene Messung am Desktop, 1440 px): auf /search und auf Kollektionen springt das Produktraster nach 0,6–1,3 s von 4 auf 5 Spalten (Layout-Verschiebung CLS 0,28–0,33; «schlecht» ab 0,25).
Ursache GEMESSEN: die Regel «luxGrid5» (`.product-grid[product-grid-view='default'] { --product-grid-columns-desktop: repeat(5, …) !important }`, nur ab 990 px) steht in layout/theme.liquid in einem
<style> am ENDE des Dokuments (Byte 2'340'153 von 2'350'173 auf /search?q=geschenk), das erste Produktraster beginnt bei Byte 1'766'303 — der Browser zeichnet das Raster mit der Standard-Spaltenzahl
(`repeat(auto-fill, minmax(250px, 1fr))`, Zeitpunkt 502 ms) und schaltet auf 5 Spalten (1118 ms), sobald er die späte Regel liest.

WAS ES TUT: dieselbe Regel, unverändert im Wortlaut, ein zweites Mal im <head> (Marker LX-GRID5-KOPF-0312, vor dem frühen Block lx-meister-0111). Die späte Regel bleibt stehen (gleicher Inhalt, kein Konflikt).
Nur ab 990 px Breite; Handy und Tablet unverändert.

  python3 automation/grid5_kopf_0312.py               # Trockenlauf
  SCHARF=1 python3 automation/grid5_kopf_0312.py      # sichern, schreiben, zurücklesen
  SCHARF=1 python3 automation/grid5_kopf_0312.py --zurueck
  python3 automation/grid5_kopf_0312.py --pruefen     # eine Zeile «GRID5-KOPF: …» (nur lesen)
  python3 automation/grid5_kopf_0312.py --selbsttest  # ohne Netz
Rückweg ohne Skript: theme_backup/layout__theme.liquid.vor-grid5-kopf-0312 per themeFilesUpsert zurückschreiben.
"""
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

MARKER = "LX-GRID5-KOPF-0312"
DATEI = "layout/theme.liquid"
SICH = os.path.join(REPO, "theme_backup", "layout__theme.liquid.vor-grid5-kopf-0312")
ANKER = '<style id="lx-meister-0111">'
# Regel im Wortlaut wie die späte «luxGrid5»-Regel (Whitespace gekürzt, gleiche Selektoren und Werte)
REGEL = "@media screen and (min-width: 990px){.product-grid[product-grid-view='default']{--product-grid-columns-desktop:repeat(5, minmax(0, 1fr)) !important}}"
EINFUEGUNG = ('<style id="lx-grid5-kopf-0312">/* ' + MARKER + ': dieselbe Regel wie «luxGrid5» am Dokumentende — hier im Kopf, damit das Raster nicht erst nach ~0,6 s von 4 auf 5 Spalten springt '
              '(CLS 0,28–0,33 auf /search und Kollektionen am Desktop, gemessen 03.12.2026). */\n' + REGEL + "\n</style>\n")
NEU = EINFUEGUNG + ANKER
SPAET = "--product-grid-columns-desktop: repeat(5, minmax(0, 1fr)) !important;"  # die vorhandene späte Regel (Gegenprobe: Wortlaut gleich)


def patchen(raw):
    if MARKER in raw:
        return raw, None
    n = raw.count(ANKER)
    if n != 1:
        raise ValueError(f"Anker {n}× statt 1× — Datei hat sich verändert")
    if SPAET not in raw:
        raise ValueError("die späte luxGrid5-Regel fehlt oder hat einen anderen Wortlaut — Abgleich nötig")
    # der Anker muss im <head> stehen
    if raw.index(ANKER) > raw.index("</head>"):
        raise ValueError("Anker steht nicht im <head>")
    return raw.replace(ANKER, NEU, 1), "5-Spalten-Regel im Kopf eingefügt"


def entpatchen(raw):
    if MARKER not in raw:
        return raw, None
    if raw.count(NEU) != 1:
        raise ValueError("Einfügung nicht unverändert vorhanden — Rückweg nur per Sicherung")
    return raw.replace(NEU, ANKER, 1), "Regel im Kopf entfernt"


def selbsttest():
    f, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            f.append(f"{name}: {str(ist)[:90]!r} ≠ {str(soll)[:90]!r}")

    def wirft(name, fn):
        n[0] += 1
        try:
            fn()
        except ValueError:
            return
        f.append(f"{name}: hätte ValueError werfen müssen")

    roh = "<head>\n" + ANKER + ".x{}</style>\n</head><body>…<style>\n  " + SPAET + "\n</style></body>"
    neu, m = patchen(roh)
    gleich("Meldung", bool(m), True)
    gleich("Marker + Regel stehen im Kopf", neu.index(MARKER) < neu.index("</head>") and neu.index(REGEL) < neu.index("</head>"), True)
    gleich("zweiter Lauf = nichts", patchen(neu)[1], None)
    gleich("Rückweg = Original", entpatchen(neu)[0], roh)
    gleich("Rückweg ohne Marker = nichts", entpatchen(roh)[1], None)
    wirft("Anker fehlt", lambda: patchen(roh.replace(ANKER, "<style>")))
    wirft("Anker doppelt", lambda: patchen(roh + ANKER))
    wirft("späte Regel fehlt", lambda: patchen(roh.replace(SPAET, "")))
    wirft("Anker ausserhalb des Kopfs", lambda: patchen("<head></head>" + ANKER + SPAET))
    gleich("Regel gleich der späten (Wortlaut ohne Whitespace)", REGEL.replace(" ", "").replace("{", "").replace("}", "").endswith(SPAET.replace(" ", "").rstrip(";") + "") or SPAET.replace(" ", "").rstrip(";") in REGEL.replace(" ", ""), True)
    gleich("nur ab 990 px", "min-width: 990px" in REGEL, True)
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"OK ({n[0]} Prüfungen)"))
    return 1 if f else 0


def _gql():
    from kaufwille_zeile import gql
    return gql


def lesen(th):
    nd = _gql()('query($i:ID!,$n:[String!]!){theme(id:$i){files(filenames:$n){nodes{filename checksumMd5 body{... on OnlineStoreThemeFileBodyText{content}}}}}}', {"i": th, "n": [DATEI]})["theme"]["files"]["nodes"]
    if not nd:
        raise SystemExit(f"{DATEI}: live nicht lesbar")
    return nd[0]["body"]["content"], nd[0]["checksumMd5"]


def schreiben(th, inhalt):
    r = _gql()("mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$id,files:$files){upsertedThemeFiles{filename} userErrors{field message}}}",
               {"id": th, "files": [{"filename": DATEI, "body": {"type": "TEXT", "value": inhalt}}]})["themeFilesUpsert"]
    if r["userErrors"]:
        raise SystemExit(f"userErrors {DATEI}: {r['userErrors']}")


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    from main_theme import gid
    if "--pruefen" in argv:
        try:
            print("GRID5-KOPF: " + ("live" if MARKER in lesen(gid())[0] else "nicht live"))
            return 0
        except Exception as e:  # noqa: BLE001
            print(f"GRID5-KOPF: unklar ({type(e).__name__}: {str(e)[:80]})")
            return 1
    zur = "--zurueck" in argv
    scharf = os.environ.get("SCHARF") == "1"
    th = gid(frisch=True)
    raw, md5_0 = lesen(th)
    try:
        neu, meld = (entpatchen if zur else patchen)(raw)
    except ValueError as e:
        print(f"ABBRUCH (fail-closed): {e}")
        return 3
    print(f"{DATEI}: md5 {md5_0} · {meld or 'nichts zu tun'} ({len(raw)} → {len(neu)} Zeichen)")
    if not meld:
        return 0
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt")
        return 0
    if not zur and not os.path.exists(SICH):
        open(SICH, "w", encoding="utf-8").write(raw)
        print("Sicherung:", os.path.relpath(SICH, REPO))
    _, md5_1 = lesen(th)
    if md5_1 != md5_0:
        print(f"ABBRUCH: {DATEI} hat sich geändert ({md5_0} → {md5_1}) — erneut starten")
        return 4
    schreiben(th, neu)
    ok = False
    md5_3 = None
    for _ in range(8):
        time.sleep(2.5)
        raw3, md5_3 = lesen(th)
        ok = raw3 == neu
        if ok:
            break
    print(("RÜCKGELESEN ✓ " if ok else "⚠️ RÜCKLESEN FEHLT ") + f"{DATEI} md5 {md5_0} → {md5_3}")
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
