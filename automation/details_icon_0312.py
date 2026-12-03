#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""details_icon_0312.py — die zugeklappte Zeile «Mehr über …» am Kollektionsende bekommt ein Aufklapp-Symbol (03.12.2026, Top-Landeseiten-QA, Bündel B38).

BEFUND (Prüfer, Handy 390 px und Desktop, 5 Kollektionen): unter dem Produktraster steht eine fette Zeile «Mehr über Kuscheldecken & Heizdecken» zwischen zwei Haarlinien ohne Pfeil oder Plus — sie wirkt wie eine leere Überschrift,
dahinter stecken Beschreibung und «Häufige Fragen» (u. a. Lieferzeit, Rückgabe, Stecker). GEMESSEN: `.lx-collection-details__description summary{display:flex}` unterdrückt das Standarddreieck, ein eigenes Symbol ist im Abschnitt
`sections/lx-collection-details.liquid` nicht definiert (der Abschnitt gilt für alle Kollektionen). Im echten Browser vorher/nachher an `kuschel-heizdecken` getestet: Zeile 358 px breit, danach «+» am rechten Rand, geöffnet «–».

WAS ES TUT (Marker LX-DETAILS-ICON-0312, nur im `{% stylesheet %}`-Block dieses einen Abschnitts, vor der Regel `.lx-collection-details__rte`): `summary` bekommt `justify-content: space-between`, ein `::after` mit «+» (geöffnet: «–», `\\2013`).
Fokus-Rahmen, Höhe 44 px und Klickfläche bleiben unverändert.

  python3 automation/details_icon_0312.py               # Trockenlauf
  SCHARF=1 python3 automation/details_icon_0312.py      # sichern, schreiben, zurücklesen
  SCHARF=1 python3 automation/details_icon_0312.py --zurueck
  python3 automation/details_icon_0312.py --pruefen     # eine Zeile «DETAILS-ICON: …» (nur lesen)
  python3 automation/details_icon_0312.py --selbsttest  # ohne Netz
Rückweg ohne Skript: theme_backup/sections__lx-collection-details.liquid.vor-details-icon-0312 per themeFilesUpsert zurückschreiben.
"""
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

MARKER = "LX-DETAILS-ICON-0312"
DATEI = "sections/lx-collection-details.liquid"
SICH = os.path.join(REPO, "theme_backup", "sections__lx-collection-details.liquid.vor-details-icon-0312")
ANKER = "  .lx-collection-details__rte {\n    max-width: 72ch;"
REGELN = ("  .lx-collection-details__description summary {\n"
          "    justify-content: space-between;\n"
          "    gap: 1rem;\n"
          "  }\n\n"
          "  .lx-collection-details__description summary::after {\n"
          "    content: \"+\";\n"
          "    flex: none;\n"
          "    font-size: 1.5rem;\n"
          "    font-weight: 400;\n"
          "    line-height: 1;\n"
          "  }\n\n"
          "  .lx-collection-details__description[open] summary::after {\n"
          "    content: \"\\2013\";\n"
          "  }\n")
EINFUEGUNG = ("  /* " + MARKER + ": Aufklapp-Symbol fuer die Zeile «Mehr ueber …» (display:flex am summary unterdrueckt das Standarddreieck). */\n"
              + REGELN + "\n")
NEU = EINFUEGUNG + ANKER


def patchen(raw):
    if MARKER in raw:
        return raw, None
    n = raw.count(ANKER)
    if n != 1:
        raise ValueError(f"Anker {n}× statt 1× — Datei hat sich verändert")
    if "{% stylesheet %}" not in raw or not (raw.index("{% stylesheet %}") < raw.index(ANKER) < raw.index("{% endstylesheet %}")):
        raise ValueError("Anker steht nicht im {% stylesheet %}-Block")
    return raw.replace(ANKER, NEU, 1), "Aufklapp-Symbol-Regeln im Stylesheet-Block eingefügt"


def entpatchen(raw):
    if MARKER not in raw:
        return raw, None
    if raw.count(NEU) != 1:
        raise ValueError("Einfügung nicht unverändert vorhanden — Rückweg nur per Sicherung")
    return raw.replace(NEU, ANKER, 1), "Regeln im Stylesheet-Block entfernt"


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

    roh = "<section>…</section>\n{% stylesheet %}\n  .a { color: red; }\n\n" + ANKER + "\n    padding-block-start: .75rem;\n  }\n{% endstylesheet %}\n{% schema %}{}{% endschema %}"
    neu, m = patchen(roh)
    gleich("Meldung", bool(m), True)
    gleich("Marker und Regeln stehen im Stylesheet-Block", neu.index("{% stylesheet %}") < neu.index(MARKER) < neu.index("summary::after") < neu.index("{% endstylesheet %}"), True)
    gleich("zweiter Lauf = nichts", patchen(neu)[1], None)
    gleich("Rückweg = Original", entpatchen(neu)[0], roh)
    gleich("Rückweg ohne Marker = nichts", entpatchen(roh)[1], None)
    wirft("Anker fehlt", lambda: patchen(roh.replace(ANKER, "  .x {")))
    wirft("Anker doppelt", lambda: patchen(roh + ANKER))
    wirft("Anker ausserhalb des Stylesheet-Blocks", lambda: patchen(ANKER + "\n{% stylesheet %}\n{% endstylesheet %}"))
    gleich("Regeln treffen nur die Beschreibungszeile", REGELN.count(".lx-collection-details__description") == 3 and "siblings" not in REGELN, True)
    gleich("«+» zu, «–» (2013) offen", '"+"' in REGELN and "\\2013" in REGELN and "[open]" in REGELN, True)
    gleich("keine geschweifte Klammer zu viel", REGELN.count("{") == REGELN.count("}"), True)
    gleich("Höhe und Fokus werden nicht angefasst", "min-height" not in REGELN and "outline" not in REGELN, True)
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
            print("DETAILS-ICON: " + ("live" if MARKER in lesen(gid())[0] else "nicht live"))
            return 0
        except Exception as e:  # noqa: BLE001
            print(f"DETAILS-ICON: unklar ({type(e).__name__}: {str(e)[:80]})")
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
