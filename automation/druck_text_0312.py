#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""druck_text_0312.py — der Aufklapptext «Versand & Lieferung» widerspricht dem Lieferdatum bei selbst gestalteten Artikeln (03.12.2026, Top-Landeseiten-QA, Befund b3b-3).

BEFUND (Prüfer, Notizbuch + Tasse; eigene Messung): oben am Artikel steht «Bestelle jetzt – Lieferung voraussichtlich 17. Dez. – 4. Jan.» (= 10–20 Werktage, Profil «Allgemein»), im Aufklapptext darunter
«Selbst gestaltete Artikel werden für dich gedruckt und brauchen 7–14 Werktage.» Beides steht auf jeder Produktseite. Ursache: der Block lux_delivery rechnet 7–14 Werktage nur für Produkte der
Druck-Tarifgruppe (Shop-Metafeld luxe.druck_profil_ids, Tarif «Druck», z. B. Bügeltransfer), alle anderen Selbst-gestalten-Artikel (Tasse, Shirt, Hoodie, Notizbuch … bei Printful) laufen im Allgemein-Tarif
mit 10–20 Werktagen — der Pauschalsatz im Aufklapptext gilt also nur für einen Teil. Wer 14 Werktage erwartet und nach 20 bekommt, reklamiert.

WAS ES TUT: der Satz heisst jetzt «Selbst gestaltete Artikel werden für dich gedruckt; je nach Druckpartner dauert es 7–14 oder 10–20 Werktage.» (die Angabe «Datum für diesen Artikel oben beim Artikel
und in der Kasse» steht im Satz davor schon). Dasselbe auf Französisch (Sie-Form → «vous»); die bisherige französische Übersetzung war ausserdem schon veraltet (nannte einen EU-Lager-Satz, den der deutsche
Text nicht mehr hat) — der Lauf legt sie für den ganzen Absatz neu an. Betroffen: templates/product.json, product.lxszene.json, product.viele-varianten.json (gleicher Absatz, je eine Übersetzung).
Keine Zahl wird kürzer (Regel: Lieferzeit 10–20 Werktage nicht verkürzen vor dem 11.01.).

  python3 automation/druck_text_0312.py                # Trockenlauf (Theme-Texte)
  SCHARF=1 python3 automation/druck_text_0312.py       # sichern, schreiben, zurücklesen, dann FR registrieren
  SCHARF=1 python3 automation/druck_text_0312.py --fr  # nur die französischen Übersetzungen (nach einem Abbruch)
  SCHARF=1 python3 automation/druck_text_0312.py --zurueck   # deutschen Satz zurück (FR bleibt unter dem neuen Schlüssel liegen)
  python3 automation/druck_text_0312.py --pruefen      # eine Zeile «DRUCK-TEXT: …» (nur lesen)
  python3 automation/druck_text_0312.py --selbsttest   # ohne Netz
Rückweg ohne Skript: theme_backup/templates__<name>.json.vor-druck-text-0312 per themeFilesUpsert zurückschreiben.
"""
import hashlib
import json
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

ALT = "Selbst gestaltete Artikel werden für dich gedruckt und brauchen 7–14 Werktage."
NEU = "Selbst gestaltete Artikel werden für dich gedruckt; je nach Druckpartner dauert es 7–14 oder 10–20 Werktage."

DATEIEN = ["templates/product.json", "templates/product.lxszene.json", "templates/product.viele-varianten.json"]
THEME_ID = "214565814663"

# Vollständiger neuer französischer Absatz (Grundlage: die bisherige Übersetzung, ohne den veralteten EU-Lager-Satz, mit neuem Druck-Satz)
FR_ALT_FRAGMENT = "Les articles personnalisés sont imprimés pour vous et demandent 7–14 jours ouvrés."
FR_NEU_FRAGMENT = "Les articles personnalisés sont imprimés pour vous ; selon le partenaire d'impression, comptez 7–14 ou 10–20 jours ouvrés."


def sich(name):
    return os.path.join(REPO, "theme_backup", name.replace("/", "__") + ".vor-druck-text-0312")


def _json(raw):
    return json.loads(raw[raw.index("{"):])


def patchen(raw):
    if NEU in raw and ALT not in raw:
        return raw, None
    n = raw.count(ALT)
    if n != 1:
        raise ValueError(f"Satz {n}× statt 1× — Datei hat sich verändert")
    neu = raw.replace(ALT, NEU, 1)
    _json(neu)  # bleibt gültiges JSON
    return neu, "Satz zu den Druck-Lieferzeiten angeglichen"


def entpatchen(raw):
    if ALT in raw and NEU not in raw:
        return raw, None
    if raw.count(NEU) != 1:
        raise ValueError("neuer Satz nicht genau einmal vorhanden — Rückweg nur per Sicherung")
    alt = raw.replace(NEU, ALT, 1)
    _json(alt)
    return alt, "Satz zurückgesetzt"


def fr_absatz(de_absatz, fr_vorher):
    """Neuer FR-Absatz: bisherige Übersetzung, ohne den EU-Lager-Satzteil, mit dem neuen Druck-Satz. Wirft ValueError, wenn die Vorlage nicht passt."""
    fr = fr_vorher
    eu = ", <strong>depuis l'entrepôt de l'UE 2–7 jours ouvrés</strong>"
    if eu in fr:
        fr = fr.replace(eu, "", 1)
    if fr.count(FR_ALT_FRAGMENT) != 1:
        raise ValueError("französischer Altsatz nicht genau einmal vorhanden")
    fr = fr.replace(FR_ALT_FRAGMENT, FR_NEU_FRAGMENT, 1)
    # Plausibilität gegen den deutschen Absatz: gleiche Zahlen, gleiche Auszeichnungen
    import re
    zahlen = lambda s: sorted(re.findall(r"\d+(?:–\d+)?", s))  # noqa: E731
    if zahlen(re.sub(r"<[^>]+>", "", de_absatz)) != zahlen(re.sub(r"<[^>]+>", "", fr)):
        raise ValueError(f"Zahlen im FR-Absatz weichen vom deutschen ab: {zahlen(de_absatz)} / {zahlen(fr)}")
    if de_absatz.count("<strong>") != fr.count("<strong>"):
        raise ValueError("Anzahl der Fettungen weicht ab")
    return fr


def selbsttest():
    f, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            f.append(f"{name}: {str(ist)[:100]!r} ≠ {str(soll)[:100]!r}")

    def wirft(name, fn):
        n[0] += 1
        try:
            fn()
        except ValueError:
            return
        f.append(f"{name}: hätte ValueError werfen müssen")

    obj = {"a": "<p>x " + ALT + " y</p>"}
    roh = "/* k */\n" + json.dumps(obj, ensure_ascii=False)
    neu, m = patchen(roh)
    gleich("Meldung", bool(m), True)
    gleich("neuer Satz steht drin", NEU in neu and ALT not in neu, True)
    gleich("zweiter Lauf = nichts", patchen(neu)[1], None)
    gleich("Rückweg = Original", entpatchen(neu)[0], roh)
    gleich("Rückweg ohne Änderung = nichts", entpatchen(roh)[1], None)
    wirft("Satz fehlt", lambda: patchen("/* k */\n{}"))
    wirft("Satz doppelt", lambda: patchen(roh + ALT))
    gleich("NEU enthält keine zugesagte kürzere Zahl", "7–14" in NEU and "10–20" in NEU, True)
    gleich("kein Eszett", "ß" in NEU or "ß" in FR_NEU_FRAGMENT, False)
    gleich("FR in Sie-Form (vous), kein tu", ("vous" in FR_NEU_FRAGMENT) and (" tu " not in FR_NEU_FRAGMENT), True)
    de = "<p>A. <strong>ab Schweizer Lager meist 2–3 Werktage</strong>, <strong>Direktversand 10–20 Werktage</strong>. " + NEU + " Ab CHF 50 versenden wir in der Schweiz kostenlos.</p>"
    fr_alt = ("<p>Après l'achat. <strong>depuis l'entrepôt suisse, en général 2–3 jours ouvrés</strong>, <strong>depuis l'entrepôt de l'UE 2–7 jours ouvrés</strong>, "
              "<strong>expédition directe 10–20 jours ouvrés</strong>. " + FR_ALT_FRAGMENT + " À partir de CHF 50, nous expédions gratuitement en Suisse.</p>")
    fr = fr_absatz(de, fr_alt)
    gleich("FR: EU-Satz weg", "UE" in fr, False)
    gleich("FR: neuer Satz drin", FR_NEU_FRAGMENT in fr, True)
    wirft("FR: Altsatz fehlt → Abbruch", lambda: fr_absatz(de, "<p>anderes</p>"))
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"OK ({n[0]} Prüfungen)"))
    return 1 if f else 0


def _gql():
    from kaufwille_zeile import gql
    return gql


def lesen(th, name):
    nd = _gql()('query($i:ID!,$n:[String!]!){theme(id:$i){files(filenames:$n){nodes{filename checksumMd5 body{... on OnlineStoreThemeFileBodyText{content}}}}}}', {"i": th, "n": [name]})["theme"]["files"]["nodes"]
    if not nd:
        raise SystemExit(f"{name}: live nicht lesbar")
    return nd[0]["body"]["content"], nd[0]["checksumMd5"]


def schreiben(th, name, inhalt):
    r = _gql()("mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$id,files:$files){upsertedThemeFiles{filename} userErrors{field message}}}",
               {"id": th, "files": [{"filename": name, "body": {"type": "TEXT", "value": inhalt}}]})["themeFilesUpsert"]
    if r["userErrors"]:
        raise SystemExit(f"userErrors {name}: {r['userErrors']}")


Q_TR = 'query($i:ID!){ translatableResource(resourceId:$i){ translatableContent{ key value digest } translations(locale:"fr"){ key value outdated } } }'
M_REG = 'mutation($i:ID!,$t:[TranslationInput!]!){ translationsRegister(resourceId:$i, translations:$t){ userErrors{ message field } } }'


def fr_registrieren(scharf):
    """Je Vorlage: Schlüssel des Absatzes mit dem NEUEN deutschen Satz suchen, neuen FR-Absatz aufbauen, registrieren, zurücklesen. Rückgabe 0 = ok."""
    gql = _gql()
    rc = 0
    fr_haupt = None  # FR-Absatz der Haupt-Vorlage: Grundlage für die Sonder-Vorlagen, die bisher keine französische Fassung hatten (gleicher deutscher Absatz)
    for name in DATEIEN:
        stamm = name.split("/")[-1][:-5]  # product / product.lxszene / product.viele-varianten
        rid = f"gid://shopify/OnlineStoreThemeJsonTemplate/{stamm}?theme_id={THEME_ID}"
        r = gql(Q_TR, {"i": rid})["translatableResource"]
        ziele = [c for c in r["translatableContent"] if NEU in (c["value"] or "")]
        if len(ziele) != 1:
            print(f"  FR {stamm}: {len(ziele)} Absätze mit dem neuen Satz (erwartet 1) — übersprungen (Theme-Text schon live? kurz warten und --fr wiederholen)")
            rc = rc or 5
            continue
        c = ziele[0]
        vorhanden = next((t for t in r["translations"] if t["key"] == c["key"]), None)
        if vorhanden and FR_NEU_FRAGMENT in (vorhanden["value"] or "") and not vorhanden["outdated"]:
            print(f"  FR {stamm}: schon übersetzt ✓")
            if fr_haupt is None:
                fr_haupt = vorhanden["value"]
            continue
        # Grundlage: eine vorhandene FR-Übersetzung dieses Absatzes (alter Schlüssel mit dem alten Satz) — Suche über die Übersetzungen
        grund = None
        for t in r["translations"]:
            if FR_ALT_FRAGMENT in (t["value"] or ""):
                grund = t["value"]
                break
        if grund is None and fr_haupt is None:
            print(f"  FR {stamm}: keine bisherige FR-Übersetzung als Grundlage gefunden — übersprungen")
            rc = rc or 5
            continue
        try:
            fr = fr_absatz(c["value"], grund) if grund is not None else fr_haupt
        except ValueError as e:
            print(f"  FR {stamm}: ABBRUCH {e}")
            rc = rc or 5
            continue
        if fr_haupt is None:
            fr_haupt = fr
        print(f"  FR {stamm}: neuer Absatz ({len(fr)} Zeichen) für Schlüssel …{c['key'][-14:]}")
        if not scharf:
            continue
        rr = gql(M_REG, {"i": rid, "t": [{"locale": "fr", "key": c["key"], "value": fr, "translatableContentDigest": c["digest"]}]})["translationsRegister"]
        if rr["userErrors"]:
            print("  FEHLER", stamm, rr["userErrors"])
            rc = rc or 2
            continue
        ok = False
        for _ in range(6):
            time.sleep(2.5)
            r2 = gql(Q_TR, {"i": rid})["translatableResource"]
            have = {t["key"]: t for t in r2["translations"]}
            ok = c["key"] in have and have[c["key"]]["value"] == fr and not have[c["key"]]["outdated"]
            if ok:
                break
        print(("  RÜCKGELESEN ✓ " if ok else "  ⚠️ RÜCKLESEN FEHLT ") + stamm)
        rc = rc or (0 if ok else 3)
    return rc


def zeile():
    from main_theme import gid
    th = gid()
    teile = []
    for name in DATEIEN:
        c = lesen(th, name)[0]
        teile.append(f"{name.split('/')[-1]} " + ("neu" if (NEU in c and ALT not in c) else "ALT" if ALT in c else "?"))
    return "DRUCK-TEXT: " + " · ".join(teile)


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    scharf = os.environ.get("SCHARF") == "1"
    if "--pruefen" in argv:
        try:
            print(zeile())
            return 0
        except Exception as e:  # noqa: BLE001
            print(f"DRUCK-TEXT: unklar ({type(e).__name__}: {str(e)[:80]})")
            return 1
    if "--fr" in argv:
        return fr_registrieren(scharf)
    from main_theme import gid
    zur = "--zurueck" in argv
    th = gid(frisch=True)
    arbeit = []
    for name in DATEIEN:
        raw, md5_0 = lesen(th, name)
        try:
            neu, meld = (entpatchen if zur else patchen)(raw)
        except ValueError as e:
            print(f"ABBRUCH (fail-closed) in {name}: {e}")
            return 3
        print(f"{name}: md5 {md5_0} · {meld or 'nichts zu tun'}")
        if meld:
            arbeit.append((name, raw, md5_0, neu))
    if not arbeit:
        return fr_registrieren(scharf) if (scharf and not zur) else 0
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt")
        return 0
    for name, raw, md5_0, neu in arbeit:
        if not zur and not os.path.exists(sich(name)):
            open(sich(name), "w", encoding="utf-8").write(raw)
            print("Sicherung:", os.path.relpath(sich(name), REPO))
        _, md5_1 = lesen(th, name)
        if md5_1 != md5_0:
            print(f"ABBRUCH: {name} hat sich geändert ({md5_0} → {md5_1}) — erneut starten")
            return 4
        schreiben(th, name, neu)
        ok = False
        md5_3 = None
        for _ in range(8):
            time.sleep(2.5)
            raw3, md5_3 = lesen(th, name)
            ok = raw3 == neu
            if ok:
                break
        print(("RÜCKGELESEN ✓ " if ok else "⚠️ RÜCKLESEN FEHLT ") + f"{name} md5 {md5_0} → {md5_3}")
        if not ok:
            return 2
    if zur:
        return 0
    time.sleep(8)  # die Übersetzungsliste braucht einen Moment, bis der neue Schlüssel sichtbar ist
    return fr_registrieren(True)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
