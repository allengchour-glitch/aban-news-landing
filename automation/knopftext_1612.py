#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""knopftext_1612.py — Handy-Kaufleiste: Knopf zeigt Text «In den Warenkorb» statt nur das Symbol (16.12.2026, Folgeaufgabe 5).

BEFUND (gemessen 16.12.2026 an der Live-Datei sections/product-information.liquid, Theme 214565814663): Horizon blendet unter 750 px die Beschriftung des Kaufleisten-Knopfs für JEDES Produkt
aus (`.sticky-add-to-cart__bar .add-to-cart-text__content` = 1×1 px, clip) und macht den Knopf quadratisch (`width: var(--height-buy-buttons)`). Nicht die Titellänge ist schuld: der Titel
ist `flex:1; min-width:0; text-overflow: ellipsis` und wird ohnehin gekürzt. LX-KAUFLEISTE-0312 zeigt «Auswählen» nur, solange der Tipp zur Auswahl springt; danach (und bei Einzelvariante,
z. B. Kristall-Set 3-teilig) blieb nur das Warenkorb-Symbol; auf der Rizinus-Seite (`data-lx-leiste="aus"`) immer.

WAS ES TUT (Marke LX-KNOPFTEXT-1612, nur CSS im `{% stylesheet %}`-Block, direkt hinter `/* /LX-KAUFLEISTE-0312 */`): bei lieferbarer Ausführung und solange NICHT «Auswählen» gilt,
zeigt der Knopf am Handy «In den Warenkorb» (FR «Ajouter au panier», EN «Add to cart») ohne Symbol; der Titel wird gekürzt (Ellipse). Die Ausführungszeile bleibt einzeilig (Ellipse; auf der Rizinus-Seite
wuchs die Leiste sonst von 92 auf 114 px). Unter 390 px fällt das Vorschaubild weg, damit Preis und Knopf Platz haben. Kein JS, keine Logik-Änderung (Klickverhalten, «Auswählen», Ausverkauft-Text bleiben).

  python3 automation/knopftext_1612.py               # Trockenlauf
  SCHARF=1 python3 automation/knopftext_1612.py      # sichern, schreiben, zurücklesen
  SCHARF=1 python3 automation/knopftext_1612.py --zurueck
  python3 automation/knopftext_1612.py --pruefen     # Zeile «KNOPFTEXT: …»
  python3 automation/knopftext_1612.py --selbsttest
  python3 automation/knopftext_1612.py --css         # nur den CSS-Block ausgeben (für die Browser-Probe)
Rückweg ohne Skript: theme_backup/sections__product-information.liquid.vor-knopftext-1612 per themeFilesUpsert zurückschreiben.
"""
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

MARKER = "LX-KNOPFTEXT-1612"
DATEI = "sections/product-information.liquid"
SICH = os.path.join(REPO, "theme_backup", "sections__product-information.liquid.vor-knopftext-1612")
ANKER = "  /* /LX-KAUFLEISTE-0312 */\n"
S = "sticky-add-to-cart[data-variant-available='true']:not([data-lx-waehlen='true'])"
REGELN = (
    "  @media screen and (max-width: 749px) {\n"
    f"    {S} .sticky-add-to-cart__variant {{ margin: 0; line-height: 1.25; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}\n"
    f"    {S} .sticky-add-to-cart__button {{ width: auto; flex-shrink: 0; padding-inline: 14px; }}\n"
    f"    {S} .sticky-add-to-cart__button .add-to-cart-icon {{ display: none; }}\n"
    f"    {S} .sticky-add-to-cart__button .add-to-cart-text__content {{ position: static; width: auto; height: auto; margin: 0; padding: 0; overflow: visible; clip: auto; white-space: nowrap; font-weight: 600; }}\n"
    f"    {S} .sticky-add-to-cart__button .add-to-cart-text__content > span {{ display: none !important; }}\n"
    f"    {S} .sticky-add-to-cart__button .add-to-cart-text__content::before {{ content: 'In den Warenkorb'; }}\n"
    f"    :lang(fr) {S} .sticky-add-to-cart__button .add-to-cart-text__content::before {{ content: 'Ajouter au panier'; }}\n"
    f"    :lang(en) {S} .sticky-add-to-cart__button .add-to-cart-text__content::before {{ content: 'Add to cart'; }}\n"
    "  }\n"
    "  @media screen and (max-width: 389px) {\n"
    f"    {S} .sticky-add-to-cart__image {{ display: none; }}\n"
    "  }\n")
EINFUEGUNG = ("  /* " + MARKER + " (16.12.2026): Handy-Kaufleiste zeigt Text statt nur Warenkorb-Symbol (Horizon versteckt die Beschriftung unter 750 px fuer jedes Produkt; der Titel wird gekuerzt). "
              "Gilt nur bei lieferbarer Ausfuehrung und solange nicht «Auswaehlen» (LX-KAUFLEISTE-0312) gilt. Ruecknahme: Block bis /" + MARKER + " loeschen. */\n"
              + REGELN + "  /* /" + MARKER + " */\n")
NEU = ANKER + EINFUEGUNG


def patchen(raw):
    if MARKER in raw:
        return raw, None
    n = raw.count(ANKER)
    if n != 1:
        raise ValueError(f"Anker {n}× statt 1× — Datei hat sich verändert")
    if not (raw.index("{% stylesheet %}") < raw.index(ANKER) < raw.index("{% endstylesheet %}")):
        raise ValueError("Anker steht nicht im {% stylesheet %}-Block")
    return raw.replace(ANKER, NEU, 1), "Knopftext-Regeln hinter LX-KAUFLEISTE-0312 eingefügt"


def entpatchen(raw):
    if MARKER not in raw:
        return raw, None
    if raw.count(NEU) != 1:
        raise ValueError("Einfügung nicht unverändert vorhanden — Rückweg nur per Sicherung")
    return raw.replace(NEU, ANKER, 1), "Knopftext-Regeln entfernt"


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

    roh = "<x></x>\n{% stylesheet %}\n  .a { color: red; }\n" + ANKER + "{% endstylesheet %}\n{% schema %}{}{% endschema %}"
    neu, m = patchen(roh)
    gleich("Meldung", bool(m), True)
    gleich("Block im Stylesheet", neu.index("{% stylesheet %}") < neu.index(MARKER) < neu.index("{% endstylesheet %}"), True)
    gleich("zweiter Lauf = nichts", patchen(neu)[1], None)
    gleich("Rückweg = Original", entpatchen(neu)[0], roh)
    wirft("Anker fehlt", lambda: patchen(roh.replace(ANKER, "")))
    wirft("Anker doppelt", lambda: patchen(roh + ANKER))
    gleich("Klammern ausgeglichen", EINFUEGUNG.count("{") == EINFUEGUNG.count("}"), True)
    gleich("kein Liquid-Tag im CSS", "{%" in EINFUEGUNG or "{{" in EINFUEGUNG, False)
    gleich("Auswählen bleibt ausgenommen", REGELN.count(":not([data-lx-waehlen='true'])") == 9, True)
    gleich("nur lieferbar", REGELN.count("[data-variant-available='true']") == 9, True)
    gleich("DE/FR/EN-Text", all(t in REGELN for t in ("'In den Warenkorb'", "'Ajouter au panier'", "'Add to cart'")), True)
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
    if "--css" in argv:
        print(REGELN)
        return 0
    from main_theme import gid
    if "--pruefen" in argv:
        try:
            print("KNOPFTEXT: " + ("live" if MARKER in lesen(gid())[0] else "nicht live"))
            return 0
        except Exception as e:  # noqa: BLE001
            print(f"KNOPFTEXT: unklar ({type(e).__name__}: {str(e)[:80]})")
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
