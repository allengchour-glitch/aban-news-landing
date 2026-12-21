#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""produkt_handy_2112.py — Produktseite am Handy: Titel/Preis höher, Kaufknopf bei Ware ohne Variantenwahl im ersten Bildschirm (21.12.2026, Befund B2 aus dropship/KAUFSTRECKE-2112.md).

GEMESSEN (tools/produktseite_erster_bildschirm.mjs, 390×844, Basis dropship/produktseite-2112/basis.json): Preis 4/4 im ersten Bildschirm, Hauptkaufknopf 0/4
(y 1037–1577). Platzfresser: Galerie 390–417 px (base.css hebt am Handy die Höhenbegrenzung auf), Lieferbox + Weihnachtshinweis VOR dem Kaufblock (~350 px),
Abstände 24 px zwischen 8–10 Blöcken, Innenabstand oben 24 px.

WAS ES TUT (Marker LX-PRODUKT-HANDY-2112, ein <style> im Kopf vor dem frühen Block lx-meister-0111, NUR @media (max-width:749px), NUR body.template-product):
  1. Galerie am Handy höchstens 40svh hoch (bei 844 px = 338 px; Bild bleibt «contain», nichts beschnitten; Zoom-Dialog ausgenommen).
  2. Details-Spalte: Innenabstand oben 8 px statt 24, Abstand zwischen Blöcken 16 px statt 24.
  3. NUR wenn es KEINEN Variantenwähler gibt (Einzelware): Kaufblock vor Lieferbox und Anlass-Hinweis (CSS order, DOM unverändert).
     Bei Ware MIT Variantenwahl bleibt die Reihenfolge: sonst ragte der Kaufblock knapp ins Bild, die Kaufleiste (zeigt sich nur, wenn der
     Kaufblock ganz unterhalb liegt) verschwände und der Knopf selbst läge noch darunter = gar kein Kaufknopf sichtbar (Simulation 21.12., Uhr).
  Desktop (≥ 750 px) unberührt.

  python3 automation/produkt_handy_2112.py               # Trockenlauf
  SCHARF=1 python3 automation/produkt_handy_2112.py      # sichern, schreiben, zurücklesen
  SCHARF=1 python3 automation/produkt_handy_2112.py --zurueck
  python3 automation/produkt_handy_2112.py --pruefen     # eine Zeile «PRODUKT-HANDY: …» (nur lesen)
  python3 automation/produkt_handy_2112.py --selbsttest  # ohne Netz
Rückweg ohne Skript: theme_backup/layout__theme.liquid.vor-produkt-handy-2112 per themeFilesUpsert zurückschreiben.
"""
import hashlib
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

MARKER = "LX-PRODUKT-HANDY-2112"
DATEI = "layout/theme.liquid"
SICH = os.path.join(REPO, "theme_backup", "layout__theme.liquid.vor-produkt-handy-2112")
SICH2 = os.path.join(REPO, "dropship", "produktseite-2112", "vor-produkt-handy-2112__layout__theme.liquid")
NACH = os.path.join(REPO, "dropship", "produktseite-2112", "nach-produkt-handy-2112__layout__theme.liquid")
ANKER = '<style id="lx-meister-0111">'
P = "body.template-product .product-details>.group-block"
OHNE_VW = P + ">.group-block-content:not(:has(variant-picker))"
REGELN = ("@media screen and (max-width:749px){\n"
          "body.template-product .product-information__media :not(.dialog-zoomed-gallery)>.product-media-container{max-height:40vh;max-height:40svh}\n"
          + P + "{padding-block-start:8px}\n"
          + P + ">.group-block-content{gap:16px}\n"
          + OHNE_VW + ">.buy-buttons-block{order:1}\n"
          + OHNE_VW + ">div:has(>[data-lx-delivery])," + OHNE_VW + ">div:has(.lux-anlass-hinweis){order:2}\n"
          + OHNE_VW + ">.buy-buttons-block~*{order:3}\n"
          "}")
EINFUEGUNG = ('<style id="lx-produkt-handy-2112">/* ' + MARKER + ': nur Handy, nur Produktseite — Galerie max 40svh, kleinere Abstaende, '
              'bei Ware ohne Variantenwahl Kaufblock vor Lieferbox/Anlass-Hinweis (B2, dropship/PRODUKTSEITE-HANDY-2112.md). */\n' + REGELN + "\n</style>\n")
NEU = EINFUEGUNG + ANKER


def patchen(raw):
    if MARKER in raw:
        return raw, None
    n = raw.count(ANKER)
    if n != 1:
        raise ValueError(f"Anker {n}× statt 1× — Datei hat sich verändert")
    if raw.index(ANKER) > raw.index("</head>"):
        raise ValueError("Anker steht nicht im <head>")
    return raw.replace(ANKER, NEU, 1), "Handy-Regeln Produktseite im Kopf eingefügt"


def entpatchen(raw):
    if MARKER not in raw:
        return raw, None
    if raw.count(NEU) != 1:
        raise ValueError("Einfügung nicht unverändert vorhanden — Rückweg nur per Sicherung")
    return raw.replace(NEU, ANKER, 1), "Handy-Regeln entfernt"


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
    gleich("Marker + Regeln stehen im Kopf", neu.index(MARKER) < neu.index("</head>") and neu.index("40svh") < neu.index("</head>"), True)
    gleich("zweiter Lauf = nichts", patchen(neu)[1], None)
    gleich("Rückweg = Original", entpatchen(neu)[0], roh)
    gleich("Rückweg ohne Marker = nichts", entpatchen(roh)[1], None)
    wirft("Anker fehlt", lambda: patchen(roh.replace(ANKER, "<style>")))
    wirft("Anker doppelt", lambda: patchen(roh + ANKER))
    wirft("Anker ausserhalb des Kopfs", lambda: patchen("<head></head>" + ANKER))
    gleich("alles in EINER Handy-Media-Query", REGELN.startswith("@media screen and (max-width:749px){") and REGELN.endswith("}") and REGELN.count("@media") == 1, True)
    innen = REGELN[REGELN.index("{") + 1:-1]
    gleich("jede Regel nur auf der Produktseite", all(z.startswith("body.template-product") for z in innen.strip().split("\n")), True)
    gleich("Zoom-Dialog ausgenommen", ":not(.dialog-zoomed-gallery)>.product-media-container" in REGELN, True)
    gleich("Umordnen nur ohne Variantenwähler", all(":not(:has(variant-picker))" in z for z in innen.strip().split("\n") if "order:" in z), True)
    gleich("keine geschweifte Klammer zu viel", REGELN.count("{") == REGELN.count("}"), True)
    gleich("kein !important (Inline-Stile der Blöcke bleiben Herr)", "!important" in REGELN, False)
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
            print("PRODUKT-HANDY: " + ("live" if MARKER in lesen(gid())[0] else "nicht live"))
            return 0
        except Exception as e:  # noqa: BLE001
            print(f"PRODUKT-HANDY: unklar ({type(e).__name__}: {str(e)[:80]})")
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
    print(f"{th} {DATEI}: md5 {md5_0} · {meld or 'nichts zu tun'} ({len(raw)} → {len(neu)} Zeichen)")
    if not meld:
        return 0
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt")
        return 0
    if not zur:
        for s in (SICH, SICH2):
            if not os.path.exists(s):
                open(s, "w", encoding="utf-8").write(raw)
                print("Sicherung:", os.path.relpath(s, REPO))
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
    lokal = hashlib.md5(neu.encode("utf-8")).hexdigest()
    if ok and not zur:
        open(NACH, "w", encoding="utf-8").write(neu)
    print(("RÜCKGELESEN ✓ " if ok else "⚠️ RÜCKLESEN FEHLT ") + f"{DATEI} md5 {md5_0} → {md5_3} (lokal {lokal})")
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
