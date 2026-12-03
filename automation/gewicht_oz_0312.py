#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""gewicht_oz_0312.py — die Zeile «Gewicht» der Spezifikationstabelle zeigt bei Printful-Ware Unzen statt Gramm (03.12.2026, Top-Landeseiten-QA, Bündel B16, Nachprüfung der Ursachen-Linse).

BEFUND (Echtbrowser + Admin-API + öffentliches /products/….js): Produkte aus dem «Selbst gestalten»-Katalog (Printful) tragen die Gewichtseinheit `oz` (10 Produkte, z. B. Hoodie 11.7 oz, Tasse, T-Shirt, Hartschale).
`{{ v.weight | weight_with_unit: v.weight_unit }}` im Block `lux_spezifikationen` gibt die Einheit der Variante aus; die Kundin in der Schweiz liest «11.7 oz». `variant.weight` ist in Shopify immer in GRAMM (öffentliches JSON: Hoodie S = 332, M = 391).

WAS ES TUT: in den DREI Produktvorlagen (`templates/product.json`, `product.lxszene.json`, `product.viele-varianten.json`) genau eine Fundstelle je Datei ersetzen durch
`{%- comment -%}LX-GEWICHT-G-0312{%- endcomment -%}{%- if v.weight_unit == 'oz' or v.weight_unit == 'lb' -%}{{ v.weight | round }} g{%- else -%}{{ v.weight | weight_with_unit: v.weight_unit }}{%- endif -%}`.
Gramm-/Kilogramm-Ware (CJ, Fortura) läuft unverändert durch den else-Zweig. Die Rizinus-Gewinnerseite nutzt `product.json`, wertet den Ausdruck aber nie aus (die Zeile «Gewicht» kommt dort aus der Beschreibung, `hat_gewicht = true`):
Ihre Ausgabe bleibt gleich (vor dem Schreiben und danach per Browser verglichen, siehe Bericht). Fail-closed: jede Fundstelle genau einmal je Datei; alle drei Dateien werden gelesen, bevor eine geschrieben wird; md5-Fenster je Datei.

  python3 automation/gewicht_oz_0312.py               # Trockenlauf
  SCHARF=1 python3 automation/gewicht_oz_0312.py      # sichern, schreiben, zurücklesen
  SCHARF=1 python3 automation/gewicht_oz_0312.py --zurueck
  python3 automation/gewicht_oz_0312.py --pruefen     # eine Zeile «GEWICHT-OZ: …» (nur lesen)
  python3 automation/gewicht_oz_0312.py --selbsttest  # ohne Netz
Rückweg ohne Skript: theme_backup/templates__product*.json.vor-gewicht-oz-0312 per themeFilesUpsert zurückschreiben.
"""
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

MARKER = "LX-GEWICHT-G-0312"
DATEIEN = ["templates/product.json", "templates/product.lxszene.json", "templates/product.viele-varianten.json"]
ALT = "{{ v.weight | weight_with_unit: v.weight_unit }}"
NEU = ("{%- comment -%}LX-GEWICHT-G-0312{%- endcomment -%}{%- if v.weight_unit == 'oz' or v.weight_unit == 'lb' -%}{{ v.weight | round }} g"
       "{%- else -%}{{ v.weight | weight_with_unit: v.weight_unit }}{%- endif -%}")


def sicherung(datei):
    return os.path.join(REPO, "theme_backup", datei.replace("/", "__") + ".vor-gewicht-oz-0312")


def patchen(raw):
    if MARKER in raw:
        if raw.count(NEU) != 1:
            raise ValueError("Marker vorhanden, aber die Neufassung steht nicht genau einmal da — Datei prüfen")
        return raw, None
    if raw.count(ALT) != 1:
        raise ValueError(f"Anker {raw.count(ALT)}× statt 1×: {ALT!r}")
    return raw.replace(ALT, NEU, 1), "Gewicht bei oz/lb in Gramm ausgeben"


def entpatchen(raw):
    if MARKER not in raw:
        return raw, None
    if raw.count(NEU) != 1:
        raise ValueError("Neufassung nicht genau einmal gefunden — Rückweg abgebrochen")
    return raw.replace(NEU, ALT, 1), "Gewicht wieder mit der Einheit der Variante"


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
    roh = '{%- if v.weight > 0 and hat_gewicht == false -%}<tr><th>Gewicht</th><td>' + ALT + '</td></tr>{%- assign zeilen = zeilen | plus: 1 -%}{%- endif -%}\\n'
    neu, m = patchen(roh)
    gleich("Meldung", bool(m), True)
    gleich("Rückweg = Original", entpatchen(neu)[0], roh)
    gleich("zweiter Lauf = nichts", patchen(neu)[1], None)
    gleich("Rückweg ohne Marker = nichts", entpatchen(roh)[1], None)
    gleich("Fundstelle nie Teilstück des Zielzustands (Wiederholbarkeit): ALT steht in NEU nur im else-Zweig", neu.count(ALT), 1)
    gleich("kein Doppelanführungszeichen in der Neufassung (JSON bleibt gültig)", '"' in NEU, False)
    gleich("kein Eszett", "ß" in NEU, False)
    gleich("nur oz/lb werden umgestellt", ("'oz'" in NEU and "'lb'" in NEU and "'g'" not in NEU and "'kg'" not in NEU), True)
    wirft("Anker fehlt", lambda: patchen("nichts"))
    wirft("Anker doppelt", lambda: patchen(roh + roh))
    wirft("Marker ohne Neufassung", lambda: patchen("x LX-GEWICHT-G-0312 y"))
    wirft("Rückweg: Neufassung doppelt", lambda: entpatchen(neu + neu))
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"OK ({n[0]} Prüfungen)"))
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
            print("GEWICHT-OZ: " + (f"live in allen {len(DATEIEN)} Vorlagen" if len(live) == len(DATEIEN) else f"nur in {len(live)} von {len(DATEIEN)} Vorlagen"))
            return 0 if len(live) == len(DATEIEN) else 1
        except Exception as e:  # noqa: BLE001
            print(f"GEWICHT-OZ: unklar ({type(e).__name__}: {str(e)[:80]})")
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
