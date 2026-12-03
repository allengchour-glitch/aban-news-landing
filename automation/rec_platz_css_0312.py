#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""rec_platz_css_0312.py — «Ähnliche Produkte» reservieren ihren Platz, bevor sie laden (03.12.2026, Top-Landeseiten-QA, Befunde b4a-10, b4b-6, b4b-8).

BEFUND (Prüfer + eigene Messung): auf Produktseiten schiebt das Nachladen von «Ähnliche Produkte» den Seitenfuss nach unten (CLS 0,14–0,26 auf Handy und Desktop, bei Normalscrollen 0,002, bei zügigem Scrollen bis zum Abschnitt 0,25).
GEMESSEN (10 Karten, `product-recommendations`): Platzhalter 348 px (Handy 390) / 458 px (Desktop 1280), danach 1898–1958 px (Handy) bzw. 832 (768 px) · 971 (1024) · 1039–1103 (1280) · 1174 (1536). Der Browser kennt die
Höhe nicht vorher, die Skeleton-Zeile ist nur eine Kartenreihe hoch (Horizon-Standard, IntersectionObserver lädt 400 px vor dem Sichtfeld).

WAS ES TUT (Marker LX-RECPLATZ-0312, ein <style> im Kopf vor dem frühen Block lx-meister-0111): solange der Platzhalter (`.product-recommendations__skeleton-item`) im Element steht, reserviert `product-recommendations` eine
Mindesthöhe knapp UNTER der gemessenen geladenen Höhe (Handy `460vw`, ab 750 px `calc(480px + 45vw)`); nach dem Laden ersetzt Horizon den Inhalt, die Regel greift nicht mehr. Bei Fehler/leerer Antwort setzt Horizon die Klasse
`hidden` → `:not(.hidden)` nimmt die Regel weg.

  python3 automation/rec_platz_css_0312.py               # Trockenlauf
  SCHARF=1 python3 automation/rec_platz_css_0312.py      # sichern, schreiben, zurücklesen
  SCHARF=1 python3 automation/rec_platz_css_0312.py --zurueck
  python3 automation/rec_platz_css_0312.py --pruefen     # eine Zeile «REC-PLATZ: …» (nur lesen)
  python3 automation/rec_platz_css_0312.py --selbsttest  # ohne Netz
Rückweg ohne Skript: theme_backup/layout__theme.liquid.vor-rec-platz-0312 per themeFilesUpsert zurückschreiben.
"""
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

MARKER = "LX-RECPLATZ-0312"
DATEI = "layout/theme.liquid"
SICH = os.path.join(REPO, "theme_backup", "layout__theme.liquid.vor-rec-platz-0312")
ANKER = '<style id="lx-meister-0111">'
REGELN = ("@media (max-width:749px){body.template-product product-recommendations:not(.hidden):has(.product-recommendations__skeleton-item){min-height:460vw}}\n"
          "@media (min-width:750px){body.template-product product-recommendations:not(.hidden):has(.product-recommendations__skeleton-item){min-height:calc(480px + 45vw)}}")
EINFUEGUNG = ('<style id="lx-recplatz-0312">/* ' + MARKER + ': «Aehnliche Produkte» reservieren ihre Hoehe, solange nur der Platzhalter steht (CLS 0,14-0,26 beim Nachladen, gemessen 03.12.2026). */\n' + REGELN + "\n</style>\n")
NEU = EINFUEGUNG + ANKER


def patchen(raw):
    if MARKER in raw:
        return raw, None
    n = raw.count(ANKER)
    if n != 1:
        raise ValueError(f"Anker {n}× statt 1× — Datei hat sich verändert")
    # der Anker muss im <head> stehen
    if raw.index(ANKER) > raw.index("</head>"):
        raise ValueError("Anker steht nicht im <head>")
    return raw.replace(ANKER, NEU, 1), "Platzhalter-Höhe im Kopf eingefügt"


def entpatchen(raw):
    if MARKER not in raw:
        return raw, None
    if raw.count(NEU) != 1:
        raise ValueError("Einfügung nicht unverändert vorhanden — Rückweg nur per Sicherung")
    return raw.replace(NEU, ANKER, 1), "Platzhalter-Höhe im Kopf entfernt"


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

    roh = "<head>\n" + ANKER + ".x{}</style>\n</head><body>…</body>"
    neu, m = patchen(roh)
    gleich("Meldung", bool(m), True)
    gleich("Marker + Regeln stehen im Kopf", neu.index(MARKER) < neu.index("</head>") and neu.index("min-height") < neu.index("</head>"), True)
    gleich("zweiter Lauf = nichts", patchen(neu)[1], None)
    gleich("Rückweg = Original", entpatchen(neu)[0], roh)
    gleich("Rückweg ohne Marker = nichts", entpatchen(roh)[1], None)
    wirft("Anker fehlt", lambda: patchen(roh.replace(ANKER, "<style>")))
    wirft("Anker doppelt", lambda: patchen(roh + ANKER))
    wirft("Anker ausserhalb des Kopfs", lambda: patchen("<head></head>" + ANKER))
    gleich("Regel gilt nur beim Platzhalter und nicht bei hidden", ":has(.product-recommendations__skeleton-item)" in REGELN and ":not(.hidden)" in REGELN, True)
    gleich("zwei Medienbereiche (Handy / ab 750 px)", REGELN.count("@media") == 2 and "max-width:749px" in REGELN and "min-width:750px" in REGELN, True)
    gleich("Mindesthöhe unter den gemessenen Werten (Handy 390: 460vw = 1794 < 1898; 1280: 1056 > 1039 nur +17)", int(390 * 4.6) < 1898 and 480 + 0.45 * 1280 - 1039 < 40, True)
    gleich("keine geschweifte Klammer zu viel", REGELN.count("{") == REGELN.count("}"), True)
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
            print("REC-PLATZ: " + ("live" if MARKER in lesen(gid())[0] else "nicht live"))
            return 0
        except Exception as e:  # noqa: BLE001
            print(f"REC-PLATZ: unklar ({type(e).__name__}: {str(e)[:80]})")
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
