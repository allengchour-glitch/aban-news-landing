#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""fr_kopfpfad_0312.py — die Brotkrume («Home › Kategorie …») der Kollektionsseiten sagt auf /fr «Accueil» (03.12.2026, Top-Landeseiten-QA, Bündel B12, Nachprüfung der Ursachen-Linse).

BEFUND (Echtbrowser + Admin-API, 03.12. 10:05 UTC): `snippets/lx-kopf-pfad.liquid` trägt das Wort «Home» fest im Linktext (Zeile 53) und im JSON-LD `BreadcrumbList` (Position 1, Zeile 63); auf allen ≈ 1'748 Kollektionen
steht es deshalb auch auf /fr (Handy: «‹ Home»), während die FR-Produktseiten schon «Accueil» sagen. Das Snippet lief nur mit `Home`, ein fr-Zweig fehlte.

WAS ES TUT (Vorschlag der Nachprüfung, hier mit Marker, Sicherung, md5-Fenster und Rückweg): eine Variable `lx_home_text` (Vorgabe `Home`, auf /fr `Accueil`) nach dem `{%- liquid … -%}`-Block, Linktext und JSON-LD-Name lesen sie.
Die deutsche Ausgabe bleibt Byte für Byte gleich (Render-Test der Nachprüfung mit python-liquid: DE alt = neu in 2 Fällen; FR: nur diese zwei Stellen ändern sich). Sonst nichts: kein Preis, keine Versandzusage, nicht die Produktseite.

  python3 automation/fr_kopfpfad_0312.py               # Trockenlauf
  SCHARF=1 python3 automation/fr_kopfpfad_0312.py      # sichern, schreiben, zurücklesen
  SCHARF=1 python3 automation/fr_kopfpfad_0312.py --zurueck
  python3 automation/fr_kopfpfad_0312.py --pruefen     # eine Zeile «FR-KOPFPFAD: …» (nur lesen)
  python3 automation/fr_kopfpfad_0312.py --selbsttest  # ohne Netz
Rückweg ohne Skript: theme_backup/snippets__lx-kopf-pfad.liquid.vor-fr-kopfpfad-0312 per themeFilesUpsert zurückschreiben.
"""
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

MARKER = "lx_home_text"
DATEI = "snippets/lx-kopf-pfad.liquid"
SICH = os.path.join(REPO, "theme_backup", "snippets__lx-kopf-pfad.liquid.vor-fr-kopfpfad-0312")

ANKER_LINK = '">Home</a>\n  {%- if p_title != blank %}<span aria-hidden="true" class="lx-kp__weg">&rsaquo;</span>'
NEU_LINK = '">{{ lx_home_text }}</a>\n  {%- if p_title != blank %}<span aria-hidden="true" class="lx-kp__weg">&rsaquo;</span>'
ANKER_LD = '"position":1,"name":"Home","item":'
NEU_LD = '"position":1,"name":{{ lx_home_text | json }},"item":'
ANKER_ENDE = "  endif\n-%}\n{% unless show_usp == false %}"
NEU_ENDE = ("  endif\n-%}\n{%- assign lx_home_text = 'Home' -%}\n"
            "{%- if request.locale.iso_code == 'fr' -%}{%- assign lx_home_text = 'Accueil' -%}{%- endif -%}\n{% unless show_usp == false %}")
PAARE = [(ANKER_LINK, NEU_LINK), (ANKER_LD, NEU_LD), (ANKER_ENDE, NEU_ENDE)]   # jede Fundstelle genau einmal; «alt» ist nie Teilstück von «neu» (Wiederholbarkeit)


def _ersetzen(raw, rueck=False):
    for alt, neu in PAARE:
        a, n = (neu, alt) if rueck else (alt, neu)
        if raw.count(a) != 1:
            raise ValueError(f"Anker {raw.count(a)}× statt 1×: {a[:70]!r}")
        raw = raw.replace(a, n, 1)
    return raw


def patchen(raw):
    if MARKER in raw:
        if any(neu not in raw for _, neu in PAARE):
            raise ValueError("Marker vorhanden, aber nicht alle drei Stellen — Datei prüfen")
        return raw, None
    return _ersetzen(raw), "Variable lx_home_text (Home / auf /fr Accueil) in Linktext und JSON-LD"


def entpatchen(raw):
    if MARKER not in raw:
        return raw, None
    return _ersetzen(raw, rueck=True), "Variable entfernt, «Home» fest wie zuvor"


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
    roh = ("{%- liquid\n  assign x = 1\n" + ANKER_ENDE + "\n<nav>\n  <a href=\"{{ routes.root_url }}\" class=\"a" + ANKER_LINK
           + "\n{\"@type\":\"ListItem\"," + ANKER_LD + "\"x\"}\n")
    neu, m = patchen(roh)
    gleich("Meldung", bool(m), True)
    gleich("Marker steht dreimal (Variable, Link, JSON-LD) plus Zuweisung", neu.count(MARKER), 4)
    gleich("«Home» steht nur noch als Vorgabewert", neu.count("Home"), 1)
    gleich("Rückweg = Original", entpatchen(neu)[0], roh)
    gleich("zweiter Lauf = nichts", patchen(neu)[1], None)
    gleich("Rückweg ohne Marker = nichts", entpatchen(roh)[1], None)
    gleich("Fundstelle nie Teilstück des Zielzustands", [a in nn for a, nn in PAARE], [False] * 3)
    wirft("Anker fehlt", lambda: patchen(roh.replace(ANKER_LD, "x")))
    wirft("Anker doppelt", lambda: patchen(roh + ANKER_LD))
    wirft("Marker ohne alle Stellen", lambda: patchen(roh.replace(ANKER_LINK, '">{{ lx_home_text }}</a>')))
    alle = "".join(nn for _, nn in PAARE)
    gleich("Accueil nur in der fr-Bedingung", alle.count("Accueil"), 1)
    gleich("kein Eszett", "ß" in alle, False)
    gleich("JSON-LD-Name geht durch den json-Filter (Anführungszeichen sicher)", "lx_home_text | json" in NEU_LD, True)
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
            print("FR-KOPFPFAD: " + ("live" if MARKER in lesen(gid())[0] else "nicht live"))
            return 0
        except Exception as e:  # noqa: BLE001
            print(f"FR-KOPFPFAD: unklar ({type(e).__name__}: {str(e)[:80]})")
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
