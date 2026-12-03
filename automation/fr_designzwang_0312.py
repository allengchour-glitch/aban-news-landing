#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""fr_designzwang_0312.py — der Kaufknopf-Ersatz «Zuerst dein Design gestalten» und seine Hinweise sprechen auf /fr Französisch (03.12.2026, Top-Landeseiten-QA, Bündel B09, Teil A).

BEFUND (Prüfer + Nachprüfung, Echtbrowser): auf `/fr/products/unisex-hoodie-selbst-gestalten` sind Kaufknopf («Zuerst dein Design gestalten»), Anleitungsabsatz und der Sperr-Hinweis für gesperrte Personalisierung deutsch. Ursache: der Block LSPOD-DESIGNZWANG in
`blocks/buy-buttons.liquid` (Zeilen ≈ 248–273) kennt nur `request.locale.iso_code == 'en'` und gibt sonst Deutsch aus — ein fr-Zweig fehlt (Englisch ist unveröffentlicht, Französisch veröffentlicht). Das betrifft jedes Selbst-gestalten-Produkt auf /fr.
Der Block läuft NUR bei Designzwang-Produkten (Beschreibung enthält `lspod-designer`, Tag `wunschdesign` oder `selbst-gestalten`); alle anderen Produkte (auch der Rizinus-Wickel) laufen unverändert durch den Else-Zweig.

WAS ES TUT (der von der Nachprüfung vorbereitete und mit echtem Ruby-Liquid 5.14 geprüfte Vorschlag, +9 Zeilen): drei zusätzliche `{%- elsif request.locale.iso_code == 'fr' -%}`-Zweige — Knopf «D’abord, personnalisez votre article», Sperr-Hinweis, Anleitung in Sie-Form. DE und EN bleiben unverändert.
Die französische Anleitung zitiert die deutschen Knopfnamen des Editors («Druckvorschau prüfen», «Druckvorschau bestätigen und in den Warenkorb») mit französischer Erklärung — der Editor selbst ist auf /fr noch deutsch (Teil B, Betreiber-Freigabe nötig: vorbereiteter FR-Editor von Codex,
`dropship/codex-social/antwort/pod-v640-fr/`). KOPPLUNG: sobald der FR-Editor freigeschaltet wird, müssen diese Zitate auf «Vérifier le bon à tirer» / «Confirmer le bon à tirer et ajouter au panier» umgestellt werden.

  python3 automation/fr_designzwang_0312.py               # Trockenlauf
  SCHARF=1 python3 automation/fr_designzwang_0312.py      # sichern, schreiben, zurücklesen
  SCHARF=1 python3 automation/fr_designzwang_0312.py --zurueck
  python3 automation/fr_designzwang_0312.py --pruefen     # eine Zeile «FR-DESIGNZWANG: …» (nur lesen)
  python3 automation/fr_designzwang_0312.py --selbsttest  # ohne Netz
Rückweg ohne Skript: theme_backup/blocks__buy-buttons.liquid.vor-fr-designzwang-0312 per themeFilesUpsert zurückschreiben.
"""
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

MARKER = "D’abord, personnalisez votre article"
DATEI = "blocks/buy-buttons.liquid"
SICH = os.path.join(REPO, "theme_backup", "blocks__buy-buttons.liquid.vor-fr-designzwang-0312")
I4 = "                "   # Einrückung wie in der Live-Datei (16 Leerzeichen)
PAARE = [   # (alt, neu): jede Fundstelle genau einmal; «alt» ist nie Teilstück von «neu» (Wiederholbarkeit)
    (I4 + "{%- if request.locale.iso_code == 'en' -%}\n" + I4 + "  🎨 Create your design first\n" + I4 + "{%- else -%}\n",
     I4 + "{%- if request.locale.iso_code == 'en' -%}\n" + I4 + "  🎨 Create your design first\n"
     + I4 + "{%- elsif request.locale.iso_code == 'fr' -%}\n" + I4 + "  🎨 D’abord, personnalisez votre article\n" + I4 + "{%- else -%}\n"),
    (I4 + "  {%- if request.locale.iso_code == 'en' -%}\n" + I4 + "    Personalisation is currently not available for this item. The reason is explained in the box below.\n" + I4 + "  {%- else -%}\n",
     I4 + "  {%- if request.locale.iso_code == 'en' -%}\n" + I4 + "    Personalisation is currently not available for this item. The reason is explained in the box below.\n"
     + I4 + "  {%- elsif request.locale.iso_code == 'fr' -%}\n" + I4 + "    La personnalisation n’est actuellement pas possible pour cet article. La raison est expliquée dans l’encadré plus bas.\n" + I4 + "  {%- else -%}\n"),
    (I4 + "add it to the cart there — that way your print file travels with the order.\n" + I4 + "{%- else -%}\n",
     I4 + "add it to the cart there — that way your print file travels with the order.\n"
     + I4 + "{%- elsif request.locale.iso_code == 'fr' -%}\n"
     + I4 + "  Cet article est imprimé avec votre propre création. Vous la réalisez plus bas dans l’éditeur, la vérifiez avec\n"
     + I4 + "  « Druckvorschau prüfen » (aperçu d’impression) et l’ajoutez au panier avec « Druckvorschau bestätigen und in den Warenkorb »\n"
     + I4 + "  (confirmer l’aperçu et ajouter au panier) : c’est la seule façon de transmettre votre fichier d’impression avec la commande.\n"
     + I4 + "{%- else -%}\n"),
]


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
            raise ValueError("Marker vorhanden, aber nicht alle drei Zweige — Datei prüfen")
        return raw, None
    if raw.count("LSPOD-DESIGNZWANG") < 2:
        raise ValueError("Block LSPOD-DESIGNZWANG nicht gefunden")
    return _ersetzen(raw), "drei fr-Zweige im Designzwang-Block eingefügt"


def entpatchen(raw):
    if MARKER not in raw:
        return raw, None
    return _ersetzen(raw, rueck=True), "drei fr-Zweige entfernt"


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

    roh = "{%- comment -%} LSPOD-DESIGNZWANG {%- endcomment -%}\nvorn\n" + "".join(alt + "<mitte>\n" for alt, _ in PAARE) + "{%- comment -%} LSPOD-DESIGNZWANG {%- endcomment -%}\nhinten"
    neu, m = patchen(roh)
    gleich("Meldung", bool(m), True)
    gleich("drei fr-Zweige", neu.count("request.locale.iso_code == 'fr'"), 3)
    gleich("Rückweg = Original", entpatchen(neu)[0], roh)
    gleich("zweiter Lauf = nichts", patchen(neu)[1], None)
    gleich("Rückweg ohne Marker = nichts", entpatchen(roh)[1], None)
    gleich("Fundstelle nie Teilstück des Zielzustands", [a in nn for a, nn in PAARE], [False] * 3)
    wirft("Anker fehlt", lambda: patchen(roh.replace(PAARE[1][0], "x")))
    wirft("Anker doppelt", lambda: patchen(roh + PAARE[0][0]))
    wirft("Block nicht gefunden", lambda: patchen("nur Text"))
    alle = "".join(nn for _, nn in PAARE)
    gleich("kein Eszett", "ß" in alle, False)
    gleich("kein «tu»-Ton (Sie-Form)", any(w in alle.lower() for w in (" tu ", " ton ", " ta ", " tes ")), False)
    gleich("DE- und EN-Zeilen bleiben in den Zielen erhalten", all(x in alle for x in ("Create your design first", "Personalisation is currently", "travels with the order")), True)
    gleich("Knopfname zitiert die deutschen Editor-Beschriftungen", "« Druckvorschau prüfen »" in alle and "« Druckvorschau bestätigen und in den Warenkorb »" in alle, True)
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
            print("FR-DESIGNZWANG: " + ("live" if MARKER in lesen(gid())[0] else "nicht live"))
            return 0
        except Exception as e:  # noqa: BLE001
            print(f"FR-DESIGNZWANG: unklar ({type(e).__name__}: {str(e)[:80]})")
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
