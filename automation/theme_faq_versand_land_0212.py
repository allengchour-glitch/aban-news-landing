#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""theme_faq_versand_land_0212.py — Versandpreis MIT Land in den FAQ-Antworten der Kollektions-Templates (02.12.2026).

ANLASS: `liefergebiet_text_wache.py` meldete seit dem Theme-Wechsel (21.11.) täglich «Versandpreis ohne Land» in
`templates/collection.lxbewegt.json` und `templates/collection.lxkopf.json`: die FAQ-Antwort «Wie lange dauert der Versand in
die Schweiz?» endet mit «Gratis-Versand ab CHF 50 nach Rabatt, sonst CHF 7.00.» — der Satz allein nennt kein Land. Seit
Liechtenstein Lieferland ist (09.10.), gilt dort CHF 14.90 ohne Gratisversand; ein Satz mit Preis braucht sein Land im selben Satz
(Regel der Wache, dieselbe Kanonform wie in den Kollektionstexten: dropship/…, Journal 01.12. «KOLL-VERSPRECHEN»).

NEU: «Der Versand in die Schweiz kostet CHF 7 und ist ab CHF 50 Bestellwert nach Abzug von Rabatten gratis.»
Der Rest der Antwort («Ab Schweizer Lager meist 2–3 Werktage …») bleibt, er entspricht der Kasse (versand_transit_regel.json).

  python3 automation/theme_faq_versand_land_0212.py              # Trockenlauf: liest das Live-Theme, zeigt was sich ändert
  SCHARF=1 python3 automation/theme_faq_versand_land_0212.py     # Sicherung nach theme_backup/, schreiben, zurücklesen
  python3 automation/theme_faq_versand_land_0212.py --selbsttest # ohne Netz
Rückweg: Sicherung `theme_backup/templates__<datei>.vor-versand-land-0212` per themeFilesUpsert zurückschreiben.
"""
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)

DATEIEN = ("templates/collection.lxbewegt.json", "templates/collection.lxkopf.json")
ALT = "Gratis-Versand ab CHF 50 nach Rabatt, sonst CHF 7.00."
NEU = "Der Versand in die Schweiz kostet CHF 7 und ist ab CHF 50 Bestellwert nach Abzug von Rabatten gratis."


# Shopify-Vorlagen beginnen mit einem Kommentarkopf «/* … auto-generated … */» vor dem JSON (so liefert ihn die Admin-API).
KOPF = re.compile(r"^\s*/\*.*?\*/", re.S)


def ersetzen(raw):
    """Rein: (neuer Text | None, Stand). Genau EIN Treffer wird ersetzt, alles andere bleibt Byte für Byte; das Ergebnis muss gültiges
    JSON sein (der Text steht in einem JSON-String; Satz und Ersatz enthalten keine Anführungszeichen)."""
    n = raw.count(ALT)
    if n == 0:
        return None, "schon neu" if NEU in raw else "Satz nicht gefunden"
    if n != 1:
        return None, f"Satz {n}× gefunden (erwartet 1) — nicht raten"
    neu = raw.replace(ALT, NEU, 1)
    try:
        json.loads(KOPF.sub("", neu, count=1))
    except ValueError as e:
        return None, f"Ergebnis kein gültiges JSON ({e})"
    return neu, "ersetzt"


def lesen(gql, th, datei):
    n = gql('query($i:ID!,$f:String!){theme(id:$i){files(filenames:[$f]){nodes{checksumMd5 body{... on OnlineStoreThemeFileBodyText{content}}}}}}',
            {"i": th, "f": datei})["theme"]["files"]["nodes"]
    if not n:
        raise SystemExit(f"{datei}: Datei nicht im Live-Theme")
    return n[0]["body"]["content"], n[0]["checksumMd5"]


def schreiben(gql, th, datei, inhalt):
    r = gql("mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$id,files:$files){"
            "upsertedThemeFiles{filename} userErrors{field message}}}",
            {"id": th, "files": [{"filename": datei, "body": {"type": "TEXT", "value": inhalt}}]})["themeFilesUpsert"]
    if r["userErrors"]:
        raise SystemExit(f"{datei}: userErrors {r['userErrors']}")


def selbsttest():
    from liefergebiet_text_wache import versandpreis_ohne_land
    kopf = '/*\n * IMPORTANT: The contents of this file are auto-generated.\n */\n{"sections":{"faq":{"settings":{"custom_liquid":"<details><summary>Wie lange dauert der Versand in die Schweiz?</summary><p>Ab Schweizer Lager meist 2–3 Werktage — immer mit Sendungsverfolgung. '
    fuss = '</p></details>"}}}}'
    roh = kopf + ALT + fuss
    neu, st = ersetzen(roh)
    zwei = kopf + ALT + " " + ALT + fuss
    kaputt = '{"a":"' + ALT + '"'   # JSON nach dem Ersetzen ungültig (Klammer fehlt)
    erg = [
        ("Detektor kennt den alten Satz (Befund vor der Korrektur)", len(versandpreis_ohne_land("t.json", roh)) == 1),
        ("Ersetzen liefert gültiges JSON (mit Shopify-Kommentarkopf) mit dem neuen Satz", neu is not None and NEU in neu and ALT not in neu
         and json.loads(KOPF.sub("", neu, count=1))),
        ("Fixture trägt den Kommentarkopf wie die echte Datei (sonst prüft der Test nichts)", roh.lstrip().startswith("/*")),
        ("Nach dem Ersetzen: kein «Versandpreis ohne Land» mehr", neu is not None and versandpreis_ohne_land("t.json", neu) == []),
        ("Der neue Satz nennt die Schweiz UND den Preis UND «nach Abzug von Rabatten»", "Schweiz" in NEU and "CHF 7" in NEU and "nach Abzug von Rabatten" in NEU),
        ("Rest des Textes bleibt Byte für Byte", neu is not None and neu.replace(NEU, ALT) == roh),
        ("zweiter Lauf: «schon neu» (idempotent)", neu is not None and ersetzen(neu) == (None, "schon neu")),
        ("Satz fehlt → nicht raten", ersetzen("nichts") == (None, "Satz nicht gefunden")),
        ("Satz doppelt → nicht raten", ersetzen(zwei)[0] is None and "2×" in ersetzen(zwei)[1]),
        ("ungültiges JSON nach dem Ersetzen → None", ersetzen(kaputt)[0] is None and "JSON" in ersetzen(kaputt)[1]),
    ]
    ok = 0
    for name, gut in erg:
        ok += bool(gut)
        print(f"  {'ok ' if gut else 'FEHLER'} {name}")
    print(f"SELBSTTEST {'OK' if ok == len(erg) else 'FEHLER'}: {ok}/{len(erg)}")
    return ok == len(erg)


def main():
    args = sys.argv[1:]
    if args == ["--selbsttest"]:
        return 0 if selbsttest() else 1
    if args:   # nie still live arbeiten (Lehre 5)
        print(f"unbekannter Schalter {args} — erlaubt: keiner (Trockenlauf; SCHARF=1 schreibt) oder --selbsttest", file=sys.stderr)
        return 2
    from kaufwille_zeile import gql
    from main_theme import gid
    scharf = os.environ.get("SCHARF") == "1"
    th = gid()
    rc = 0
    for datei in DATEIEN:
        raw, md5 = lesen(gql, th, datei)
        neu, st = ersetzen(raw)
        print(f"{datei}: {st} ({len(raw)} → {len(neu) if neu else len(raw)} Zeichen, md5 {md5})")
        if neu is None:
            rc = rc or (0 if st == "schon neu" else 1)
            continue
        if not scharf:
            continue
        sich = os.path.join(HIER, "..", "theme_backup", "templates__" + datei.split("/")[1] + ".vor-versand-land-0212")
        open(sich, "w", encoding="utf-8").write(raw)
        schreiben(gql, th, datei, neu)
        ok = False
        for _ in range(5):
            time.sleep(3)
            raw2, md5_2 = lesen(gql, th, datei)
            ok = NEU in raw2 and ALT not in raw2
            if ok:
                break
        print(("  RÜCKGELESEN ✓ " if ok else "  ⚠️ RÜCKLESEN FEHLT ") + f"md5 {md5} → {md5_2}")
        rc = rc or (0 if ok else 1)
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt")
    return rc


if __name__ == "__main__":
    sys.exit(main())
