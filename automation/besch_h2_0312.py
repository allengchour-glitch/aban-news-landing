#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""besch_h2_0312.py — Zwischenüberschriften (h2) der Produktbeschreibung nicht mehr grösser als der Produkttitel (03.12.2026, Top-Landeseiten-QA, Bündel B35).

BEFUND (Prüfer, Handy 390 px und Desktop, Scheich-Kostüm): die Überschriften «Produktdetails» und «Warum bei LuxeStyle kaufen?» in der Beschreibung sind 36 px (Desktop 48 px) gross, der Produkttitel nur 24 px (Desktop 32 px);
«Warum bei LuxeStyle kaufen?» füllt drei Zeilen der rechten Spalte. GEMESSEN 03.12.: der Beschreibungsblock trägt die Klasse `rte lux-beschreibung`; die vorhandene Regel `.rte.lux-beschreibung h3` (Block «lx-optik-1011-produkt»,
«C37: Zwischenüberschriften der Beschreibung kleiner als der Titel») deckt nur h3 ab, die Fortura-/Schweizer-Lager-Beschreibungen (1 592 aktive Produkte mit «Warum bei LuxeStyle kaufen?») benutzen h2 — und das Theme stellt h2 in Display-Grösse dar.

WAS ES TUT (Marker LX-BESCH-H2-0312, ein <style> im Kopf vor dem frühen Block lx-meister-0111; nur Produktbeschreibungen, denn `lux-beschreibung` gibt es nur dort):
  `.rte.lux-beschreibung h2` bekommt dieselbe Schrift wie die h3-Regel, Grösse 1.5rem (Handy 1.375rem), Gewicht 600, Zeilenhöhe 1.3 — kleiner als der Titel, grösser/gleich wie die h3 der Beschreibung.

  python3 automation/besch_h2_0312.py               # Trockenlauf
  SCHARF=1 python3 automation/besch_h2_0312.py      # sichern, schreiben, zurücklesen
  SCHARF=1 python3 automation/besch_h2_0312.py --zurueck
  python3 automation/besch_h2_0312.py --pruefen     # eine Zeile «BESCH-H2: …» (nur lesen)
  python3 automation/besch_h2_0312.py --selbsttest  # ohne Netz
Rückweg ohne Skript: theme_backup/layout__theme.liquid.vor-besch-h2-0312 per themeFilesUpsert zurückschreiben.
"""
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

MARKER = "LX-BESCH-H2-0312"
DATEI = "layout/theme.liquid"
SICH = os.path.join(REPO, "theme_backup", "layout__theme.liquid.vor-besch-h2-0312")
ANKER = '<style id="lx-meister-0111">'
SERIF = '"Iowan Old Style","Palatino Linotype",Palatino,Georgia,"Times New Roman",serif'
REGELN = (".rte.lux-beschreibung h2{font-family:" + SERIF + ";font-size:1.5rem;font-weight:600;line-height:1.3}\n"
          "@media screen and (max-width:749px){.rte.lux-beschreibung h2{font-size:1.375rem}}")
EINFUEGUNG = ('<style id="lx-besch-h2-0312">/* ' + MARKER + ': h2 der Produktbeschreibung kleiner als der Produkttitel (Theme stellt h2 in Display-Groesse dar; '
              'Fortura-Beschreibungen nutzen h2, die vorhandene Regel kennt nur h3). */\n' + REGELN + "\n</style>\n")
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
    return raw.replace(ANKER, NEU, 1), "CSS-Regel für Beschreibungs-h2 im Kopf eingefügt"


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

    roh = "<head>\n" + ANKER + ".x{}</style>\n</head><body>…</body>"
    neu, m = patchen(roh)
    gleich("Meldung", bool(m), True)
    gleich("Marker + Regeln stehen im Kopf", neu.index(MARKER) < neu.index("</head>") and neu.index("lux-beschreibung h2") < neu.index("</head>"), True)
    gleich("zweiter Lauf = nichts", patchen(neu)[1], None)
    gleich("Rückweg = Original", entpatchen(neu)[0], roh)
    gleich("Rückweg ohne Marker = nichts", entpatchen(roh)[1], None)
    wirft("Anker fehlt", lambda: patchen(roh.replace(ANKER, "<style>")))
    wirft("Anker doppelt", lambda: patchen(roh + ANKER))
    wirft("Anker ausserhalb des Kopfs", lambda: patchen("<head></head>" + ANKER))
    gleich("Regel trifft nur den Beschreibungsblock (rte + lux-beschreibung), nur h2", ".rte.lux-beschreibung h2{" in REGELN and "h3" not in REGELN and "h1" not in REGELN, True)
    gleich("Handy-Grösse kleiner als Desktop-Grösse", "font-size:1.375rem" in REGELN.split("@media")[1] and "font-size:1.5rem" in REGELN.split("@media")[0], True)
    gleich("Schrift = die der vorhandenen h3-Regel", SERIF in REGELN, True)
    gleich("keine geschweifte Klammer zu viel", REGELN.count("{") == REGELN.count("}"), True)
    gleich("keine Grösse über dem Produkttitel (Handy 24 px = 1.5rem bei 16 px, Desktop 32 px)", "2rem" not in REGELN and "2.5rem" not in REGELN, True)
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
            print("BESCH-H2: " + ("live" if MARKER in lesen(gid())[0] else "nicht live"))
            return 0
        except Exception as e:  # noqa: BLE001
            print(f"BESCH-H2: unklar ({type(e).__name__}: {str(e)[:80]})")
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
