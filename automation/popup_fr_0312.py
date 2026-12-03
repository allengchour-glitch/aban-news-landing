#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""popup_fr_0312.py — das Newsletter-Popup öffnet sich nicht mehr auf dem französischen Warenkorb und Konto (03.12.2026, Hinweis aus dem Codex-Handoff R386, selbst gemessen).

BEFUND: Codex meldete «Popup-Skript öffnet im privaten Test auch auf /fr/cart». GEMESSEN am Quelltext (sections/footer-group.json, Block «E-Mail-Capture-Popup»): die Seitenprüfung `seiteOk()` lautet
`!/^\\/(cart|checkouts|account)/.test(location.pathname)` — sie kennt die Sprachvorsilbe nicht: «/fr/cart», «/fr/account», «/fr/checkouts/…» gelten als erlaubte Seiten, das Popup (Code WELCOME10) legt sich
nach der Wartezeit über den französischen Warenkorb. Auf Deutsch gilt die Sperre (Entscheid 05.10.2026: nie auf Warenkorb/Konto). Der Rückkehr-Streifen «Dein Warenkorb wartet» kennt die Vorsilbe schon.

WAS ES TUT (eine Ersetzung, Marker LX-POP-FR-0312 als Kommentar im Skript): die Prüfung lässt eine zweibuchstabige Sprachvorsilbe zu: `/^\\/(?:[a-z]{2}(?:-[a-z]{2})?\\/)?(cart|checkouts|account)/`. Deutsche Pfade unverändert.

  python3 automation/popup_fr_0312.py               # Trockenlauf
  SCHARF=1 python3 automation/popup_fr_0312.py      # sichern, schreiben, zurücklesen
  SCHARF=1 python3 automation/popup_fr_0312.py --zurueck
  python3 automation/popup_fr_0312.py --pruefen     # eine Zeile «POPUP-FR: …» (nur lesen)
  python3 automation/popup_fr_0312.py --selbsttest  # ohne Netz
Rückweg ohne Skript: theme_backup/sections__footer-group.json.vor-popup-fr-0312 per themeFilesUpsert zurückschreiben.
"""
import json
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

MARKER = "LX-POP-FR-0312"
DATEI = "sections/footer-group.json"
SICH = os.path.join(REPO, "theme_backup", "sections__footer-group.json.vor-popup-fr-0312")

# Rohtext der JSON-Datei: ein Schrägstrich-Rückstrich im JavaScript steht dort als \\\\/ (JSON-Escape)
ANKER = r"function seiteOk(){ return !/^\\/(cart|checkouts|account)/.test(location.pathname); }"
NEU = (r"function seiteOk(){ /* " + MARKER + r": auch mit Sprachvorsilbe (/fr/cart) */ return !/^\\/(?:[a-z]{2}(?:-[a-z]{2})?\\/)?(cart|checkouts|account)/.test(location.pathname); }")


def _json(raw):
    """Die Vorlagen-Datei beginnt mit einem /* … */-Kommentar; gibt das Objekt zurück oder wirft ValueError."""
    return json.loads(raw[raw.index("{"):])


def _delivery(obj):
    return obj["sections"]["main"]["blocks"]["product-details"]["blocks"]["lux_delivery"]["settings"]["custom_liquid"]


def patchen(raw):
    """(neu, Meldung) — Meldung None = nichts zu tun. Wirft ValueError (fail-closed)."""
    if MARKER in raw:
        return raw, None
    n = raw.count(ANKER)
    if n != 1:
        raise ValueError(f"Anker {n}× statt 1× — Datei hat sich verändert")
    neu = raw.replace(ANKER, NEU, 1)
    _json(neu)  # bleibt gültiges JSON
    if NEU not in neu:
        raise ValueError("Ersetzung nicht angekommen")
    return neu, "Popup-Seitenprüfung kennt die Sprachvorsilbe"


def entpatchen(raw):
    if MARKER not in raw:
        return raw, None
    if raw.count(NEU) != 1:
        raise ValueError("Einfügung nicht unverändert vorhanden — Rückweg nur per Sicherung")
    alt = raw.replace(NEU, ANKER, 1)
    _json(alt)
    return alt, "Zweig entfernt"


def selbsttest():
    import re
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

    obj = {"a": {"custom_liquid": "x " + ANKER.replace("\\\\", "\\") + " y"}}
    roh = "/* k */\n" + json.dumps(obj, ensure_ascii=False)
    gleich("Fixture enthält den Anker genau einmal", roh.count(ANKER), 1)
    neu, m = patchen(roh)
    gleich("Meldung", bool(m), True)
    gleich("Marker steht drin", MARKER in neu, True)
    gleich("zweiter Lauf = nichts", patchen(neu)[1], None)
    gleich("Rückweg = Original", entpatchen(neu)[0], roh)
    gleich("Rückweg ohne Marker = nichts", entpatchen(roh)[1], None)
    wirft("Anker fehlt", lambda: patchen(roh.replace(ANKER, "anderes")))
    wirft("Anker doppelt", lambda: patchen(roh + ANKER))
    # Verhalten der neuen Regel (gleiche Semantik wie im JavaScript-Literal)
    rx = re.compile(r"^/(?:[a-z]{2}(?:-[a-z]{2})?/)?(cart|checkouts|account)")
    for pfad, soll in [("/cart", True), ("/fr/cart", True), ("/fr/account/login", True), ("/checkouts/abc", True), ("/de-ch/cart", True),
                       ("/products/cart-halter", False), ("/collections/cart-zubehoer", False), ("/fr/collections/cart", False), ("/", False), ("/fr", False), ("/pages/faq", False)]:
        gleich("Pfad " + pfad, bool(rx.search(pfad)), soll)
    gleich("Produktseiten mit Vorsilbe bleiben erlaubt", bool(rx.search("/fr/products/x")), False)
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


def zeile():
    from main_theme import gid
    c = lesen(gid())[0]
    return "POPUP-FR: " + ("Sperre mit Sprachvorsilbe live" if MARKER in c else "nicht live")


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    if "--pruefen" in argv:
        try:
            print(zeile())
            return 0
        except Exception as e:  # noqa: BLE001
            print(f"POPUP-FR: unklar ({type(e).__name__}: {str(e)[:80]})")
            return 1
    from main_theme import gid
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
