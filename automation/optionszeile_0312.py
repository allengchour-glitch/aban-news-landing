#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""optionszeile_0312.py — die Zeile «Farbe/Ausführung» der Spezifikationstabelle druckt bei Produkten mit sehr langen Optionswerten eine Textwand (03.12.2026, Top-Landeseiten-QA, Bündel B18, Nachprüfung der Ursachen-Linse).

BEFUND (Echtbrowser + Admin-API): `lux_spezifikationen` druckt je Option die ersten 14 Werte plus «(+N weitere)». Bei Produkten, deren Optionswerte der CJ-Import als lange Lieferantenschlüssel angelegt hat, entsteht eine 700-Zeichen-Zeile
(Thermo-Strumpfhose: 79 Werte «Hautfarben Schwarz mit Füssen, 220g, Fleece …», Kristall-Tischlampe, LED Wasserwellen: «3 W-Set n-1 Stück»), die dieselbe Auswahl noch einmal als Fliesstext zeigt — sie steht direkt im Wähler darüber.

WAS ES TUT: in den DREI Produktvorlagen (`templates/product.json`, `product.lxszene.json`, `product.viele-varianten.json`) genau eine Fundstelle je Datei: die Optionszeile erscheint nur noch, wenn der gedruckte Text (die ersten 14 Werte, mit «, » verbunden)
höchstens 220 Zeichen lang ist. Alle anderen Optionszeilen bleiben Zeichen für Zeichen gleich (1'111 von 62'854 Optionszeilen fallen weg = 1,8 %). Kein neuer Text, daher keine FR-Übersetzung nötig. Vorschlag und Ruby-Liquid-Test (liquid 5.5, strict) der Nachprüfung:
Thermo/Kristall/LED verlieren nur die Optionszeile; Rizinus-Wickel (Farbe 4 / Ausführung 6), Mode mit 20 kurzen Farben, Title-only rendern byte-identisch; FR-Zweig ok; Mutationsprobe schlägt an.
Fail-closed: jede Fundstelle genau einmal je Datei; alle drei Dateien werden gelesen, bevor eine geschrieben wird; md5-Fenster je Datei.

  python3 automation/optionszeile_0312.py               # Trockenlauf
  SCHARF=1 python3 automation/optionszeile_0312.py      # sichern, schreiben, zurücklesen
  SCHARF=1 python3 automation/optionszeile_0312.py --zurueck
  python3 automation/optionszeile_0312.py --pruefen     # eine Zeile «OPTIONSZEILE: …» (nur lesen)
  python3 automation/optionszeile_0312.py --selbsttest  # ohne Netz
Rückweg ohne Skript: theme_backup/templates__product*.json.vor-optionszeile-0312 per themeFilesUpsert zurückschreiben.
"""
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

MARKER = "lx_ov"
DATEIEN = ["templates/product.json", "templates/product.lxszene.json", "templates/product.viele-varianten.json"]
_ZEILE = ("<tr><th>{{ option.name }}</th><td>{%- for val in option.values limit: 14 -%}{{ val }}{%- unless forloop.last %}, {% endunless -%}{%- endfor -%}"
          "{%- if option.values.size > 14 %} … (+{{ option.values.size | minus: 14 }} weitere){%- endif -%}</td></tr>{%- assign zeilen = zeilen | plus: 1 -%}")
ALT = "{%- if option.name != 'Title' -%}" + _ZEILE + "{%- endif -%}"
NEU = ("{%- if option.name != 'Title' -%}{%- assign lx_ov = option.values | slice: 0, 14 | join: ', ' -%}{%- if lx_ov.size <= 220 -%}" + _ZEILE + "{%- endif -%}{%- endif -%}")


def sicherung(datei):
    return os.path.join(REPO, "theme_backup", datei.replace("/", "__") + ".vor-optionszeile-0312")


def patchen(raw):
    if MARKER in raw:
        if raw.count(NEU) != 1:
            raise ValueError("Marker vorhanden, aber die Neufassung steht nicht genau einmal da — Datei prüfen")
        return raw, None
    if raw.count(ALT) != 1:
        raise ValueError(f"Anker {raw.count(ALT)}× statt 1×: {ALT!r}")
    return raw.replace(ALT, NEU, 1), "Optionszeile nur noch bei höchstens 220 Zeichen Text"


def entpatchen(raw):
    if MARKER not in raw:
        return raw, None
    if raw.count(NEU) != 1:
        raise ValueError("Neufassung nicht genau einmal gefunden — Rückweg abgebrochen")
    return raw.replace(NEU, ALT, 1), "Optionszeile wieder ohne Längengrenze"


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
    roh = "{%- for option in product.options_with_values -%}\\n" + ALT + "\\n{%- endfor -%}\\n"
    neu, m = patchen(roh)
    gleich("Meldung", bool(m), True)
    gleich("Rückweg = Original", entpatchen(neu)[0], roh)
    gleich("zweiter Lauf = nichts", patchen(neu)[1], None)
    gleich("Rückweg ohne Marker = nichts", entpatchen(roh)[1], None)
    gleich("Fundstelle nie Teilstück des Zielzustands (Wiederholbarkeit)", ALT in NEU, False)
    gleich("Zeilenkörper bleibt Zeichen für Zeichen (kein neuer Text)", NEU.count(_ZEILE), 1)
    gleich("Grenze 220 Zeichen steht genau einmal", NEU.count("<= 220"), 1)
    gleich("kein Doppelanführungszeichen in der Neufassung (JSON bleibt gültig)", '"' in NEU, False)
    gleich("kein Eszett", "ß" in NEU, False)
    wirft("Anker fehlt", lambda: patchen("nichts"))
    wirft("Anker doppelt", lambda: patchen(roh + roh))
    wirft("Marker ohne Neufassung", lambda: patchen("x lx_ov y"))
    wirft("Rückweg: Neufassung doppelt", lambda: entpatchen(neu + neu))
    print("SELBSTTEST " + ("FEHLER:\\n  " + "\\n  ".join(f) if f else f"OK ({n[0]} Prüfungen)"))
    return 1 if f else 0


def _gql():
    from kaufwille_zeile import gql
    return gql


def lesen(th, namen):
    nd = _gql()('query($i:ID!,$n:[String!]!){theme(id:$i){files(filenames:$n){nodes{filename checksumMd5 body{... on OnlineStoreThemeFileBodyText{content}}}}}}', {"i": th, "n": namen})["theme"]["files"]["nodes"]
    aus = {x["filename"]: (x["body"]["content"], x["checksumMd5"]) for x in nd}
    fehlt = [d for d in namen if d not in aus]
    if fehlt:
        raise SystemExit(f"live nicht lesbar: {fehlt}")
    return aus


def schreiben(th, datei, inhalt):
    r = _gql()("mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$id,files:$files){upsertedThemeFiles{filename} userErrors{field message}}}",
               {"id": th, "files": [{"filename": datei, "body": {"type": "TEXT", "value": inhalt}}]})["themeFilesUpsert"]
    if r["userErrors"]:
        raise SystemExit(f"userErrors {datei}: {r['userErrors']}")


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    from main_theme import gid
    if "--pruefen" in argv:
        try:
            aus = lesen(gid(), DATEIEN)
            live = [d for d in DATEIEN if MARKER in aus[d][0]]
            print("OPTIONSZEILE: " + (f"live in allen {len(DATEIEN)} Vorlagen" if len(live) == len(DATEIEN) else f"nur in {len(live)} von {len(DATEIEN)} Vorlagen"))
            return 0 if len(live) == len(DATEIEN) else 1
        except Exception as e:  # noqa: BLE001
            print(f"OPTIONSZEILE: unklar ({type(e).__name__}: {str(e)[:80]})")
            return 1
    zur = "--zurueck" in argv
    scharf = os.environ.get("SCHARF") == "1"
    th = gid(frisch=True)
    aus = lesen(th, DATEIEN)
    plan = {}
    for d in DATEIEN:
        raw, md5 = aus[d]
        try:
            neu, meld = (entpatchen if zur else patchen)(raw)
        except ValueError as e:
            print(f"{d}: ABBRUCH (fail-closed): {e}")
            return 3
        print(f"{d}: md5 {md5} · {meld or 'nichts zu tun'} ({len(raw)} → {len(neu)} Zeichen)")
        if meld:
            plan[d] = (raw, md5, neu)
    if not plan:
        return 0
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt")
        return 0
    rc = 0
    # erst alle sichern, dann md5-Fenster je Datei, dann schreiben
    for d, (raw, md5, neu) in plan.items():
        if not zur and not os.path.exists(sicherung(d)):
            open(sicherung(d), "w", encoding="utf-8").write(raw)
            print("Sicherung:", os.path.relpath(sicherung(d), REPO))
    jetzt = lesen(th, list(plan))
    for d, (raw, md5, neu) in plan.items():
        if jetzt[d][1] != md5:
            print(f"ABBRUCH: {d} hat sich geändert ({md5} → {jetzt[d][1]}) — nichts geschrieben, erneut starten")
            return 4
    for d, (raw, md5, neu) in plan.items():
        schreiben(th, d, neu)
        ok = False
        md5_3 = None
        for _ in range(8):
            time.sleep(2.5)
            raw3, md5_3 = lesen(th, [d])[d]
            ok = raw3 == neu
            if ok:
                break
        print(("RÜCKGELESEN ✓ " if ok else "⚠️ RÜCKLESEN FEHLT ") + f"{d} md5 {md5} → {md5_3}")
        rc = rc or (0 if ok else 2)
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
