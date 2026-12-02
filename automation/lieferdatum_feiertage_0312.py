#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""lieferdatum_feiertage_0312.py — Produktseite und Warenkorb zählen Feiertage wie die Kasse NICHT als Werktag (02.12.2026).

ANLASS (Betreiber 02.12. «verbessere alles, hyptnotisiere bis zum kauf» → Kaufweg am Handy gegangen, tools/kaufweg_handy.mjs, Mini-Projektor,
02.12. 21:01 UTC): Produktseite «Lieferung voraussichtlich 17. Dez. – 31. Dez.», Kasse «Standard Do., 17. Dez–Mo., 4. Jan». Gleicher Anfang, das Ende
liegt in der Kasse 2 Werktage (4 Kalendertage) später. Ursache: Der Theme-Block rechnet nur Mo–Fr (Marke LUX-KASSENDATUM), die Kasse zählt gesetzliche
Feiertage nicht (Shopify-Hilfe «Setting up manual delivery dates», Rechenbeispiel: «Holidays don't count as fulfillment time»). 2026 fallen Weihnachten
(25.12.) und Neujahr (1.1.) auf Freitage — genau 2 Werktage: 31. Dez. + 2 Feiertage → 4. Jan. (Nachgerechnet: `referenz()` unten, Selbsttest = beide
gemessenen Daten). Folge ohne Korrektur: Wer «bis 31. Dez.» liest und im letzten Schritt «bis 4. Jan.» sieht, erlebt einen späten Widerspruch (klassischer
Abbruchgrund), und die Zusage der Seite wäre zu früh. Das ist ehrliche Überzeugung: dasselbe, wahre Datum an jeder Stelle.

WAS DAS SKRIPT TUT: schreibt in die vier LIVE-Vorlagen mit der Werktage-Schleife (templates/product.json, product.lxszene.json,
product.viele-varianten.json, cart.json) NUR zwei Stellen um: eine Hilfsvariable `lx_tagid` (Monat-Tag) und die Bedingung der Schleife
(`… or lx_tagid == '12-25' or lx_tagid == '01-01'`). Marke im Quelltext: LX-FEIERTAGE-0312. Alles andere bleibt unberührt (Prüfung: genau EIN Text
unterscheidet sich je Datei). Es sind nur die zwei Feiertage eingetragen, die die Kasse am 02.12. messbar übersprungen hat und die in Zürich
landesweit gelten; kantonale Feiertage (26.12., 2.1.) fallen 2026/27 auf ein Wochenende. Kommt ein weiterer Feiertag ins Fenster (1. August, Ostern),
zuerst die Kasse messen (kaufweg_handy.mjs), dann FEIERTAGE hier ergänzen.

  python3 automation/lieferdatum_feiertage_0312.py              # Trockenlauf: zeigt je Vorlage «neu» / «schon» / «Anker fehlt»
  SCHARF=1 python3 automation/lieferdatum_feiertage_0312.py     # sichern (theme_backup/), schreiben, zurücklesen (idempotent)
  python3 automation/lieferdatum_feiertage_0312.py --pruefen    # nur lesen: eine Zeile «LIEFERDATUM-FEIERTAGE: …»
  SCHARF=1 python3 automation/lieferdatum_feiertage_0312.py --zurueck   # nur die zwei Stellen zurückbauen
  python3 automation/lieferdatum_feiertage_0312.py --selbsttest # ohne Netz

WÄCHTER: kassen_lieferdatum_wache.py (Aufseher, täglich) ruft `befunde()` mit auf → «⚠️ KASSEN-DATUM THEME: … Feiertags-Regel fehlt», falls ein
Theme-Update oder ein Rückspielen die Marke wieder entfernt.
FAIL-CLOSED: kein Schreiben, wenn das Theme nicht MAIN ist, ein Anker nicht genau einmal vorkommt oder die geänderte Datei nicht mehr als JSON lesbar wäre.
Rückweg ohne Skript: Sicherung `theme_backup/templates__<name>.vor-feiertage-0312`.
"""
import datetime as dt
import json
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
REPO = os.path.dirname(HIER)

DATEIEN = ("templates/product.json", "templates/product.lxszene.json", "templates/product.viele-varianten.json", "templates/cart.json")
MARKE = "LX-FEIERTAGE-0312"
FEIERTAGE = ("12-25", "01-01")          # Monat-Tag; Weihnachten + Neujahr (Kasse am 02.12.2026 gemessen, Rechnung siehe referenz())

A_ALT = "{%- assign lx_wt = lx_t | date: '%w' | plus: 0 -%}"
U_ALT = "{%- unless lx_wt == 0 or lx_wt == 6 -%}"
A_NEU = (A_ALT + "{%- assign lx_tagid = lx_t | date: '%m-%d' -%}{%- comment -%} " + MARKE +
         ": Feiertage zählen wie bei der Kasse nicht als Werktag (Shopify-Hilfe: Holidays don't count). Gemessen 02.12.2026: Kasse 17. Dez bis 4. Jan, "
         "Seite vorher bis 31. Dez. {%- endcomment -%}")
U_NEU = "{%- unless lx_wt == 0 or lx_wt == 6 or " + " or ".join(f"lx_tagid == '{f}'" for f in FEIERTAGE) + " -%}"


def sicherung(name):
    return os.path.join(REPO, "theme_backup", name.replace("/", "__") + ".vor-feiertage-0312")


def zerlegen(raw):
    """(Kopfkommentar vor dem JSON, geparstes JSON) — Shopify-Vorlagen tragen einen /* … */-Kopf."""
    i = raw.find("{", raw.find("*/") if "*/" in raw else 0)
    return raw[:i], json.loads(raw[i:])


def _blaetter(x, pfad=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from _blaetter(v, pfad + "/" + str(k))
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from _blaetter(v, pfad + f"[{i}]")
    else:
        yield pfad, x


def nur_eine_aenderung(alt, neu):
    """Genau EIN Blatt (Text) unterscheidet sich zwischen den geparsten Fassungen, sonst nichts → True."""
    try:
        a = dict(_blaetter(zerlegen(alt)[1]))
        b = dict(_blaetter(zerlegen(neu)[1]))
    except Exception:  # noqa: BLE001
        return False
    if a.keys() != b.keys():
        return False
    return sum(1 for k in a if a[k] != b[k]) == 1


def patch(raw):
    """Rein: Dateitext → (neuer Text | None, 'neu' | 'schon' | 'anker')."""
    if MARKE in raw:
        return raw, "schon"
    if raw.count(A_ALT) != 1 or raw.count(U_ALT) != 1:
        return None, "anker"
    neu = raw.replace(A_ALT, A_NEU).replace(U_ALT, U_NEU)
    if not nur_eine_aenderung(raw, neu):
        return None, "anker"
    return neu, "neu"


def unpatch(raw):
    """Rein: Dateitext → (Text ohne die zwei Stellen | None, 'zurueck' | 'nichts' | 'anker')."""
    if MARKE not in raw:
        return raw, "nichts"
    if raw.count(A_NEU) != 1 or raw.count(U_NEU) != 1:
        return None, "anker"
    return raw.replace(U_NEU, U_ALT).replace(A_NEU, A_ALT), "zurueck"


def referenz(jetzt, tmin, tmax, feiertage=FEIERTAGE):
    """Python-Abbild der Liquid-Schleife (lux_delivery / lux_cart_trust): jetzt = Ortszeit des Shops (naiv)."""
    von = 1 + tmin
    if jetzt.hour >= 12 or jetzt.weekday() >= 5:
        von += 1
    bis = von + tmax - tmin
    t = jetzt.replace(hour=12, minute=0, second=0, microsecond=0)
    n, d_from, d_to = 0, None, None
    for _ in range(35):
        t += dt.timedelta(days=1)
        if t.weekday() < 5 and t.strftime("%m-%d") not in feiertage:
            n += 1
            if n == von:
                d_from = t
            if n == bis:
                d_to = t
                break
    return d_from.date(), d_to.date()


def lesen(gql, th):
    r = gql('query($i:ID!,$f:[String!]!){theme(id:$i){role files(filenames:$f,first:10){nodes{filename checksumMd5 '
            'body{... on OnlineStoreThemeFileBodyText{content}}}}}}', {"i": th, "f": list(DATEIEN)})["theme"]
    texte = {n["filename"]: (n["body"]["content"], n["checksumMd5"]) for n in r["files"]["nodes"]}
    return r["role"], texte


def schreiben(gql, th, name, inhalt):
    r = gql("mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$id,files:$files)"
            "{upsertedThemeFiles{filename} userErrors{field message}}}",
            {"id": th, "files": [{"filename": name, "body": {"type": "TEXT", "value": inhalt}}]})["themeFilesUpsert"]
    if r["userErrors"]:
        raise SystemExit(f"{name}: userErrors {r['userErrors']}")


def befunde(gql):
    """Für den Tageswächter: Liste Befunde (leer = alle vier Vorlagen tragen die Feiertags-Regel). Wirft nie."""
    try:
        from main_theme import gid
        rolle, texte = lesen(gql, gid())
    except Exception as e:  # noqa: BLE001
        return [f"Feiertags-Regel unklar ({type(e).__name__})"]
    out = [] if rolle == "MAIN" else [f"Feiertags-Prüfung: Theme nicht MAIN ({rolle})"]
    for n in DATEIEN:
        if n not in texte:
            out.append(f"{n}: nicht lesbar (Feiertags-Regel)")
        elif MARKE not in texte[n][0]:
            out.append(f"{n}: Feiertags-Regel {MARKE} fehlt — Seite zeigt in der Feiertagszeit ein zu frühes Enddatum (Kasse überspringt 25.12./1.1.)")
    return out


def selbsttest():
    f = []
    # 1) Rechnung gegen die zwei GEMESSENEN Daten vom 02.12.2026 (Mini-Projektor, Bestellung Mi. 22:00 Ortszeit, CJ-Direktversand 9/19 Werktage nach Bearbeitung)
    jetzt = dt.datetime(2026, 12, 2, 22, 0)
    if referenz(jetzt, 9, 19, ()) != (dt.date(2026, 12, 17), dt.date(2026, 12, 31)):
        f.append("ohne Feiertage ≠ alte Seite 17.–31. Dez.")
    if referenz(jetzt, 9, 19) != (dt.date(2026, 12, 17), dt.date(2027, 1, 4)):
        f.append("mit Feiertagen ≠ Kasse 17. Dez – 4. Jan.")
    # 2) ausserhalb der Feiertage ändert sich nichts (Kalibrierung vom 13.10. bleibt)
    for j in (dt.datetime(2026, 10, 13, 9, 0), dt.datetime(2026, 10, 13, 13, 30), dt.datetime(2026, 10, 17, 10, 0), dt.datetime(2026, 11, 2, 11, 59)):
        if referenz(j, 9, 19) != referenz(j, 9, 19, ()):
            f.append(f"Oktober/November verschoben: {j}")
    # 3) Feiertage auf Wochenende ändern nichts (26.12.2026 = Sa, 2.1.2027 = Sa)
    if referenz(dt.datetime(2026, 12, 14, 9, 0), 1, 2, ("12-26", "01-02")) != referenz(dt.datetime(2026, 12, 14, 9, 0), 1, 2, ()):
        f.append("Wochenend-Feiertag verschoben")
    # 4) CH-Lager 1–2 Werktage am Mittwoch vor Weihnachten 9 Uhr: Do 24. = 1... (Fr 25. Feiertag) → Mo 28.
    if referenz(dt.datetime(2026, 12, 23, 9, 0), 1, 2) != (dt.date(2026, 12, 28), dt.date(2026, 12, 29)):
        f.append(f"CH-Lager 23.12.: {referenz(dt.datetime(2026, 12, 23, 9, 0), 1, 2)}")
    # 5) Patch: Anker, Idempotenz, Rückweg, JSON bleibt gültig, genau eine Änderung
    liquid = ("{%- for lx_i in (1..35) -%}\n    {%- assign lx_t = lx_t | plus: 86400 -%}\n    " + A_ALT + "\n    " + U_ALT +
              "\n      {%- assign lx_n = lx_n | plus: 1 -%}\n    {%- endunless -%}\n  {%- endfor -%}")
    raw = "/*\n * Kopf\n */\n" + json.dumps({"sections": {"main": {"blocks": {"lux_delivery": {"settings": {"custom_liquid": liquid, "x": "y"}}}}}},
                                          ensure_ascii=False, indent=2)
    neu, st = patch(raw)
    if st != "neu" or neu is None or MARKE not in neu or "lx_tagid == '12-25'" not in neu or "lx_tagid == '01-01'" not in neu:
        f.append(f"patch: {st}")
    else:
        zerlegen(neu)
        if patch(neu) != (neu, "schon"):
            f.append("patch nicht idempotent")
        alt, st2 = unpatch(neu)
        if st2 != "zurueck" or alt != raw:
            f.append(f"unpatch: {st2}")
        if unpatch(raw) != (raw, "nichts"):
            f.append("unpatch ohne Marke")
    if patch(raw.replace(U_ALT, "{%- unless lx_wt == 0 -%}"))[1] != "anker":
        f.append("fehlender Anker nicht erkannt")
    if patch(raw.replace(A_ALT, A_ALT + A_ALT))[1] != "anker":
        f.append("doppelter Anker nicht erkannt")
    # Mutationsprobe: ein zweites geändertes Blatt darf nicht durchgehen
    if nur_eine_aenderung(raw, raw.replace('"x": "y"', '"x": "z"').replace(A_ALT, A_NEU).replace(U_ALT, U_NEU)):
        f.append("zweite Änderung nicht erkannt")
    if f:
        print("SELBSTTEST FEHLER:", *f, sep="\n  ")
        return 1
    print("Selbsttest OK (Rechnung = beide gemessenen Daten; Patch idempotent, umkehrbar, 1 Änderung je Datei)")
    return 0


def main():
    if "--selbsttest" in sys.argv:
        return selbsttest()
    from kaufwille_zeile import gql
    from main_theme import gid
    scharf = os.environ.get("SCHARF") == "1"
    zurueck = "--zurueck" in sys.argv
    th = gid()
    rolle, texte = lesen(gql, th)
    if rolle != "MAIN":
        print(f"LIEFERDATUM-FEIERTAGE: Theme nicht MAIN ({rolle}) — nichts geändert")
        return 2
    fehlt = [n for n in DATEIEN if n not in texte]
    if fehlt:
        print(f"LIEFERDATUM-FEIERTAGE: Vorlage(n) nicht lesbar: {fehlt}")
        return 2
    if "--pruefen" in sys.argv:
        schon = [n for n in DATEIEN if MARKE in texte[n][0]]
        print("LIEFERDATUM-FEIERTAGE: " + (f"✓ {len(schon)}/{len(DATEIEN)} Vorlagen überspringen {' und '.join(FEIERTAGE)}" if len(schon) == len(DATEIEN)
              else f"⚠️ Feiertags-Regel fehlt in {[n for n in DATEIEN if n not in schon]}"))
        return 0
    plan = {}
    for n in DATEIEN:
        raw = texte[n][0]
        plan[n] = unpatch(raw) if zurueck else patch(raw)
    for n, (neu, st) in plan.items():
        print(f"  {n}: {st}")
    if any(st == "anker" for _, st in plan.values()):
        print("LIEFERDATUM-FEIERTAGE: Anker passt nicht (genau einmal erwartet) — nichts geschrieben")
        return 2
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt" + (" (zurück)" if zurueck else ""))
        return 0
    print(f"START {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} lieferdatum_feiertage_0312", flush=True)
    os.makedirs(os.path.join(REPO, "theme_backup"), exist_ok=True)
    # Lese-Schreib-Fenster schliessen: unmittelbar vor dem Schreiben noch einmal lesen; hat sich eine Vorlage verändert (anderer Schreiber), wird sie
    # NICHT überschrieben (Exit 4, nichts geschrieben, später wiederholen). themeFilesUpsert ersetzt die ganze Datei.
    _, aktuell = lesen(gql, th)
    for n, (neu, st) in plan.items():
        if st not in ("schon", "nichts") and aktuell[n][1] != texte[n][1]:
            print(f"LIEFERDATUM-FEIERTAGE: {n} hat sich seit dem Lesen verändert (md5 {texte[n][1][:8]} → {aktuell[n][1][:8]}) — nichts geschrieben, später wiederholen")
            return 4
    for n, (neu, st) in plan.items():
        if st in ("schon", "nichts"):
            continue
        if not zurueck and not os.path.exists(sicherung(n)):
            open(sicherung(n), "w", encoding="utf-8").write(texte[n][0])
        schreiben(gql, th, n, neu)
    rolle2, nach = lesen(gql, th)
    ok = True
    for n in DATEIEN:
        raw = nach[n][0]
        stimmt = (MARKE not in raw) if zurueck else (MARKE in raw and U_NEU in raw)
        try:
            zerlegen(raw)
        except Exception:  # noqa: BLE001
            stimmt = False
        print(f"  zurückgelesen {n}: {'✓' if stimmt else '✗'} (md5 {texte[n][1][:8]} → {nach[n][1][:8]})")
        ok &= stimmt
    print(f"LIEFERDATUM-FEIERTAGE: {'✓ geschrieben und zurückgelesen' if ok else '✗ Rücklesen weicht ab — Sicherung theme_backup/*.vor-feiertage-0312'}")
    print(f"FERTIG rc={0 if ok else 3} {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}", flush=True)
    return 0 if ok else 3


if __name__ == "__main__":
    sys.exit(main())
