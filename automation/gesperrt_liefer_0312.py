#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""gesperrt_liefer_0312.py — gesperrte Selbst-gestalten-Produkte werben nicht mehr mit «Bestelle jetzt – Lieferung voraussichtlich …» (03.12.2026, Top-Landeseiten-QA, Befund b3a-1).

BEFUND (Prüfer, Handy + Desktop, am Bügeltransfer): die Seite trägt den Sperrkasten «Personalisierung derzeit nicht bestellbar» (Marker `data-lspod-blocked`, von lx-v63-editor mode=blocked gesetzt,
Grund: Druckdatenübergabe an den Fremd-Produktionspartner noch nicht bestätigt) und der Hauptknopf ist tot — gleichzeitig zeigt der grüne Kasten «Wird für dich gedruckt · Bestelle jetzt – Lieferung
voraussichtlich 17. Dez. – 4. Jan.». Eine Kundin liest zwei gegensätzliche Aussagen (Sackgasse). GEMESSEN: drei Produkte tragen den Marker (dad-cap-selbst-gestalten, buegeltransfer-selbst-gestalten,
magnet-zum-selbstgestalten), alle mit dem Standard-Produkt-Template.

WAS ES TUT (eine Einfügung in templates/product.json, Block lux_delivery, Marker LX-GESPERRT-LIEFER-0312): neben dem vorhandenen Zweig «Geschenkkarte → keine Lieferbox» kommt ein zweiter Zweig
`elsif closest.product.description contains 'data-lspod-blocked'` — er gibt KEINE Lieferbox aus, nur das versteckte Wort «Lieferung voraussichtlich» (damit das Ersatz-Skript in snippets/meta-tags.liquid
nicht seinerseits eine Box «Voraussichtliche Lieferung …» einsetzt; derselbe Kniff wie beim Geschenkkarten-Zweig). Alle anderen Produkte: Ausgabe unverändert (die Bedingung ist für sie falsch).
Gibt der Betreiber das Produkt frei (Sperrkasten weg), erscheint die Lieferbox von selbst wieder.

  python3 automation/gesperrt_liefer_0312.py               # Trockenlauf
  SCHARF=1 python3 automation/gesperrt_liefer_0312.py      # sichern, schreiben, zurücklesen
  SCHARF=1 python3 automation/gesperrt_liefer_0312.py --zurueck
  python3 automation/gesperrt_liefer_0312.py --pruefen     # eine Zeile «GESPERRT-LIEFER: …» (nur lesen)
  python3 automation/gesperrt_liefer_0312.py --selbsttest  # ohne Netz
Rückweg ohne Skript: theme_backup/templates__product.json.vor-gesperrt-liefer-0312 per themeFilesUpsert zurückschreiben.
"""
import json
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

MARKER = "LX-GESPERRT-LIEFER-0312"
DATEI = "templates/product.json"
SICH = os.path.join(REPO, "theme_backup", "templates__product.json.vor-gesperrt-liefer-0312")

# Rohtext der JSON-Datei (Anführungszeichen wären \" — der Anker und der neue Text enthalten keine)
ANKER = "Lieferung voraussichtlich: per E-Mail.</span>{%- else -%}{%- comment -%} LX-FR-0911"
NEU = ("Lieferung voraussichtlich: per E-Mail.</span>"
       "{%- elsif closest.product.description contains 'data-lspod-blocked' -%}"
       "{%- comment -%} " + MARKER + ": Personalisierung gesperrt (Sperrkasten data-lspod-blocked) = keine Lieferbox und kein «Bestelle jetzt»; der Sperrkasten erklaert den Grund. {%- endcomment -%}"
       "<span hidden data-lx-kein-liefertermin>Lieferung voraussichtlich: derzeit nicht bestellbar.</span>"
       "{%- else -%}{%- comment -%} LX-FR-0911")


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
    liq = _delivery(_json(neu))  # bleibt gültiges JSON, Block erreichbar
    if "elsif closest.product.description contains 'data-lspod-blocked'" not in liq:
        raise ValueError("neuer Zweig steht nicht im Block lux_delivery")
    # Liquid-Klammern des Blocks müssen sich die Waage halten: jedes if/unless/for/case/capture hat sein end…
    import re
    auf = len(re.findall(r"\{%-?\s*(?:if|unless|for|case|capture)\b", liq))
    zu = len(re.findall(r"\{%-?\s*end(?:if|unless|for|case|capture)\b", liq))
    if auf != zu:
        raise ValueError(f"Liquid-Klammern im Block unausgeglichen: {auf} auf / {zu} zu")
    return neu, "Zweig für gesperrte Personalisierung eingefügt"


def entpatchen(raw):
    if MARKER not in raw:
        return raw, None
    if raw.count(NEU) != 1:
        raise ValueError("Einfügung nicht unverändert vorhanden — Rückweg nur per Sicherung")
    alt = raw.replace(NEU, ANKER, 1)
    _json(alt)
    return alt, "Zweig entfernt"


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

    block = ("{%- if closest.product.gift_card? -%}<span>x</span><span hidden data-lx-kein-liefertermin>" + ANKER[:ANKER.index("{%- else")].split("</span>")[0].split(">")[-1] + "</span>"
             "{%- else -%}{%- comment -%} LX-FR-0911: x {%- endcomment -%}{%- if a -%}b{%- endif -%}{%- endif -%}")
    # kleine, aber echte Vorlage: Struktur wie live
    obj = {"sections": {"main": {"blocks": {"product-details": {"blocks": {"lux_delivery": {"settings": {"custom_liquid": block}}}}}}}}
    roh = "/* kommentar */\n" + json.dumps(obj, ensure_ascii=False, indent=2)
    gleich("Fixture enthält den Anker genau einmal", roh.count(ANKER), 1)
    neu, m = patchen(roh)
    gleich("Meldung beim Einfügen", bool(m), True)
    gleich("Marker steht drin", MARKER in neu, True)
    gleich("Zweig im Block", "elsif closest.product.description contains 'data-lspod-blocked'" in _delivery(_json(neu)), True)
    gleich("zweiter Lauf = nichts zu tun", patchen(neu)[1], None)
    gleich("Rückweg stellt das Original her", entpatchen(neu)[0], roh)
    gleich("Rückweg ohne Marker = nichts zu tun", entpatchen(roh)[1], None)
    wirft("Anker fehlt → fail-closed", lambda: patchen(roh.replace(ANKER, "anderes")))
    wirft("Anker doppelt → fail-closed", lambda: patchen(roh + ANKER))
    gleich("kein Anführungszeichen im neuen Text (Rohtext-sicher)", '"' in NEU or "\\" in NEU, False)
    gleich("versteckter Satz enthält «Lieferung voraussichtlich» (Ersatz-Skript bleibt still)", "Lieferung voraussichtlich: derzeit nicht bestellbar." in NEU, True)
    gleich("kein Eszett", "ß" in NEU, False)
    gleich("zusätzliche Zweige: genau ein elsif mehr", NEU.count("{%- elsif") - ANKER.count("{%- elsif"), 1)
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
    return "GESPERRT-LIEFER: " + ("Zweig live" if MARKER in c else "nicht live")


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    if "--pruefen" in argv:
        try:
            print(zeile())
            return 0
        except Exception as e:  # noqa: BLE001
            print(f"GESPERRT-LIEFER: unklar ({type(e).__name__}: {str(e)[:80]})")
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
