#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""fr_groessenblock_0312.py — der Grössen-Hinweis und die Grössentabelle («lux_sizeguide») erscheinen auch auf /fr (03.12.2026, Top-Landeseiten-QA, Bündel B11, Teil 1 der Nachprüfung).

BEFUND (frische FR-Kopie der Blusenseite 09:35 UTC + Offline-Rendering mit Ruby-Liquid 5.14 der echten Live-Blöcke): auf /fr heisst die Option «Taille» (übersetzt), `lux_sizeguide` fragt aber nur nach `grösse`, `groesse` und `size` — der Grössen-Block bleibt für
französische Besucherinnen LEER (DE-Kopie: 10 Treffer, FR-Kopie: 0). Der Block trägt die französischen Texte schon (Muster LX-FR-0911); es fehlt nur der Name der Option.

WAS ES TUT: in den DREI Produktvorlagen (`templates/product.json`, `product.lxszene.json`, `product.viele-varianten.json`) genau eine Fundstelle je Datei: `or on contains 'size'` bekommt `or on contains 'taille'`. Die deutsche Ausgabe bleibt Byte für Byte gleich (die Bedingung
ist auf /de nie wahr). Kein neuer Text, kein Preis, keine Versandzusage; die Rizinus-Gewinnerseite hat keine Grössenoption und rendert unverändert. Teil 2 und 3 der Nachprüfung (gelber Kasten, FR-Warenkorb) sind Übersetzungen von Liefer-/Versandaussagen
und bleiben bis zur Sicht des Betreibers offen (siehe `dropship/LANDESEITEN-QA-0312.md`).
Fail-closed: jede Fundstelle genau einmal je Datei; alle drei Dateien werden gelesen, bevor eine geschrieben wird; md5-Fenster je Datei.

  python3 automation/fr_groessenblock_0312.py               # Trockenlauf
  SCHARF=1 python3 automation/fr_groessenblock_0312.py      # sichern, schreiben, zurücklesen
  SCHARF=1 python3 automation/fr_groessenblock_0312.py --zurueck
  python3 automation/fr_groessenblock_0312.py --pruefen     # eine Zeile «FR-GROESSENBLOCK: …» (nur lesen)
  python3 automation/fr_groessenblock_0312.py --selbsttest  # ohne Netz
Rückweg ohne Skript: theme_backup/templates__product*.json.vor-fr-groessenblock-0312 per themeFilesUpsert zurückschreiben.
"""
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

MARKER = "on contains 'taille'"
DATEIEN = ["templates/product.json", "templates/product.lxszene.json", "templates/product.viele-varianten.json"]
ALT = "or on contains 'size' -%}{%- for gv in option.values -%}"
NEU = "or on contains 'size' or on contains 'taille' -%}{%- for gv in option.values -%}"


def sicherung(datei):
    return os.path.join(REPO, "theme_backup", datei.replace("/", "__") + ".vor-fr-groessenblock-0312")


def patchen(raw):
    if MARKER in raw:
        if raw.count(NEU) != 1:
            raise ValueError("Marker vorhanden, aber die Neufassung steht nicht genau einmal da — Datei prüfen")
        return raw, None
    if raw.count(ALT) != 1:
        raise ValueError(f"Anker {raw.count(ALT)}× statt 1×: {ALT!r}")
    return raw.replace(ALT, NEU, 1), "Grössenblock erkennt auch die französische Option «Taille»"


def entpatchen(raw):
    if MARKER not in raw:
        return raw, None
    if raw.count(NEU) != 1:
        raise ValueError("Neufassung nicht genau einmal gefunden — Rückweg abgebrochen")
    return raw.replace(NEU, ALT, 1), "Grössenblock wieder ohne «taille»"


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
    roh = "{%- if on contains 'grösse' or on contains 'groesse' " + ALT + "{%- assign x = 1 -%}"
    neu, m = patchen(roh)
    gleich("Meldung", bool(m), True)
    gleich("Rückweg = Original", entpatchen(neu)[0], roh)
    gleich("zweiter Lauf = nichts", patchen(neu)[1], None)
    gleich("Rückweg ohne Marker = nichts", entpatchen(roh)[1], None)
    gleich("Fundstelle nie Teilstück des Zielzustands (Wiederholbarkeit)", ALT in NEU, False)
    gleich("«taille» steht genau einmal in der Neufassung", NEU.count("taille"), 1)
    gleich("kein Doppelanführungszeichen in der Neufassung (JSON bleibt gültig)", '"' in NEU, False)
    gleich("kein Eszett", "ß" in NEU, False)
    wirft("Anker fehlt", lambda: patchen("nichts"))
    wirft("Anker doppelt", lambda: patchen(roh + roh))
    wirft("Marker ohne Neufassung", lambda: patchen("x on contains 'taille' y"))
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
            print("FR-GROESSENBLOCK: " + (f"live in allen {len(DATEIEN)} Vorlagen" if len(live) == len(DATEIEN) else f"nur in {len(live)} von {len(DATEIEN)} Vorlagen"))
            return 0 if len(live) == len(DATEIEN) else 1
        except Exception as e:  # noqa: BLE001
            print(f"FR-GROESSENBLOCK: unklar ({type(e).__name__}: {str(e)[:80]})")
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
