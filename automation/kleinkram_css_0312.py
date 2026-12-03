#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""kleinkram_css_0312.py — zwei kleine CSS-Regeln im <head>: Lieferdatum bricht nicht mehr mitten in der Spanne um; Filtername «Kategorie» gross (03.12.2026, Top-Landeseiten-QA, Befunde b2b-4/-7/-12/-17, b3a-8/-13/-16/-23, b1a-6, b3b-10/-11).

BEFUND (Prüfer, Handy 390 px): im grünen Lieferkasten umbricht die Datumsspanne mitten in sich («17.» / «Dez. – 4. Jan.») auf 8 von 8 geprüften Produktseiten; GEMESSEN: der Container
`[data-lx-delivery]` enthält genau EIN <strong> (die Spanne), 294 px breit und zweizeilig. Auf jeder Kollektions- und Suchseite heisst der Filter «kategorie» klein geschrieben (der Rest gross): die Beschriftung
kommt aus der Einstellung der Filter-App («OnlineStoreFilterSetting», Quelltext «kategorie», per API nicht änderbar), das Element ist `span.facets__label` in `details[id*="filter-p-t-category"]`.

WAS ES TUT (Marker LX-KLEINKRAM-0312, ein <style> im Kopf vor dem frühen Block lx-meister-0111):
  1. `[data-lx-delivery] strong{white-space:nowrap}` — die Spanne wandert als Ganzes in die nächste Zeile.
  2. `details[id*="filter-p-t-category"] .facets__label::first-letter{text-transform:uppercase}` — nur der erste Buchstabe dieses einen Filters; die französische Beschriftung «Catégorie» ist schon gross (keine Wirkung).

  python3 automation/kleinkram_css_0312.py               # Trockenlauf
  SCHARF=1 python3 automation/kleinkram_css_0312.py      # sichern, schreiben, zurücklesen
  SCHARF=1 python3 automation/kleinkram_css_0312.py --zurueck
  python3 automation/kleinkram_css_0312.py --pruefen     # eine Zeile «KLEINKRAM-CSS: …» (nur lesen)
  python3 automation/kleinkram_css_0312.py --selbsttest  # ohne Netz
Rückweg ohne Skript: theme_backup/layout__theme.liquid.vor-kleinkram-css-0312 per themeFilesUpsert zurückschreiben.
"""
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

MARKER = "LX-KLEINKRAM-0312"
DATEI = "layout/theme.liquid"
SICH = os.path.join(REPO, "theme_backup", "layout__theme.liquid.vor-kleinkram-css-0312")
ANKER = '<style id="lx-meister-0111">'
REGELN = ("[data-lx-delivery] strong{white-space:nowrap}\n"
          "details[id*=\"filter-p-t-category\"] .facets__label::first-letter{text-transform:uppercase}")
EINFUEGUNG = ('<style id="lx-kleinkram-0312">/* ' + MARKER + ': (1) Lieferdatum im gruenen Kasten nicht mitten in der Spanne umbrechen, (2) Filter «kategorie» mit grossem Anfangsbuchstaben '
              '(Quelltext der Filter-App klein, per API nicht aenderbar). */\n' + REGELN + "\n</style>\n")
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
    return raw.replace(ANKER, NEU, 1), "zwei CSS-Regeln im Kopf eingefügt"


def entpatchen(raw):
    if MARKER not in raw:
        return raw, None
    if raw.count(NEU) != 1:
        raise ValueError("Einfügung nicht unverändert vorhanden — Rückweg nur per Sicherung")
    return raw.replace(NEU, ANKER, 1), "Regeln im Kopf entfernt"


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
    gleich("Marker + Regeln stehen im Kopf", neu.index(MARKER) < neu.index("</head>") and neu.index("white-space:nowrap") < neu.index("</head>"), True)
    gleich("zweiter Lauf = nichts", patchen(neu)[1], None)
    gleich("Rückweg = Original", entpatchen(neu)[0], roh)
    gleich("Rückweg ohne Marker = nichts", entpatchen(roh)[1], None)
    wirft("Anker fehlt", lambda: patchen(roh.replace(ANKER, "<style>")))
    wirft("Anker doppelt", lambda: patchen(roh + ANKER))
    wirft("Anker ausserhalb des Kopfs", lambda: patchen("<head></head>" + ANKER))
    gleich("Regel 1 trifft nur den Liefer-Container", "[data-lx-delivery] strong" in REGELN, True)
    gleich("Regel 2 trifft nur den Kategorie-Filter, nur den ersten Buchstaben", "filter-p-t-category" in REGELN and "::first-letter" in REGELN, True)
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
            print("KLEINKRAM-CSS: " + ("live" if MARKER in lesen(gid())[0] else "nicht live"))
            return 0
        except Exception as e:  # noqa: BLE001
            print(f"KLEINKRAM-CSS: unklar ({type(e).__name__}: {str(e)[:80]})")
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
