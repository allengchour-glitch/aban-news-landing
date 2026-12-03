#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""cta_oben_0312.py — zwei reine Textseiten bekommen einen sichtbaren Kauf-Knopf weit oben (03.12.2026, Top-Landeseiten-QA, Bündel B21).

BEFUND (Prüfer, Handy 390 px, Messdaten m.json/d.json): `/pages/geschenkkarte-schweiz` hat keinen Kaufknopf (`kaufKnopf = null`), der einzige Weg zur Karte ist ein unterstrichener Textlink im zweiten Absatz;
`/pages/selbst-gestalten` zeigt bis y = 4848 von 5730 px nur Text — der Knopf «Jetzt dein Unikat gestalten» steht erst am Seitenende (nach den Grössentabellen). Beide Seiten sind Landeseiten mit Kaufabsicht
(«Es eilt?» für die Geschenkkarte, Suche nach «T-Shirt selbst gestalten»). GEMESSEN 03.12.: Geschenkkarte hat keine französische Übersetzung (die /fr-Seite zeigt den deutschen Text), «Selbst gestalten» hat eine
aktuelle französische Fassung (Knopf am Ende «Créez votre pièce unique»).

WAS ES TUT (nur Verweise auf vorhandene, kaufbare Ziele — keine neue Aussage):
  * Geschenkkarte: der Textlink im zweiten Absatz wird zum Knopf (gleicher Text, gleiches Ziel `/products/luxestyle-gutschein`), ein zweiter Knopf «Geschenkkarte wählen» steht vor «Mehr Ideen».
  * Selbst gestalten: derselbe Knopf, der am Ende steht (gleiche Gestaltung, gleiches Ziel `/collections/selbst-gestalten`), steht zusätzlich direkt unter dem Einleitungsabsatz; die französische Fassung bekommt ihn
    mit `/fr/collections/selbst-gestalten` und «Créez votre pièce unique» (Sie-Form).
Fail-closed: jede Fundstelle muss GENAU einmal vorkommen (oder schon im Zielzustand stehen), sonst Abbruch ohne Schreiben. Vorher-Zustand je Seite im Ledger `dropship/cta-oben-0312.json`.

  python3 automation/cta_oben_0312.py               # Trockenlauf
  SCHARF=1 python3 automation/cta_oben_0312.py      # schreibt Seiten + FR-Übersetzung, liest zurück
  SCHARF=1 python3 automation/cta_oben_0312.py --zurueck
  python3 automation/cta_oben_0312.py --pruefen     # eine Zeile «CTA-OBEN: …» (nur lesen)
  python3 automation/cta_oben_0312.py --selbsttest
"""
import json
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
LEDGER = os.path.join(REPO, "dropship", "cta-oben-0312.json")

# Gestaltung des vorhandenen Knopfes am Ende von «Selbst gestalten» (Seitentext, unverändert übernommen)
KNOPF_STIL = "display:inline-block;background:#c9a35f;color:#151515;font-weight:700;font-size:1.2rem;padding:16px 34px;border-radius:8px;text-decoration:none;"
KNOPF_STIL_LANG = "display:inline-block;background:#c9a35f;color:#151515;font-weight:700;font-size:1.1rem;line-height:1.35;padding:14px 26px;border-radius:8px;text-decoration:none;text-align:center;"


def knopf(href, text, stil=KNOPF_STIL, abstand="margin:18px 0 22px;"):
    return f'<p style="{abstand}"><a href="{href}" style="{stil}">{text}</a></p>'


GK_ALT_1 = '<p><a href="/products/luxestyle-gutschein"><strong>Geschenkkarte wählen: CHF 25, CHF 50 oder CHF 100</strong></a></p>'
GK_NEU_1 = knopf("/products/luxestyle-gutschein", "Geschenkkarte wählen: CHF 25, CHF 50 oder CHF 100", KNOPF_STIL_LANG)
GK_ALT_2 = '(<a href="/policies/terms-of-service">AGB</a>).</p><h2>Mehr Ideen</h2>'
GK_NEU_2 = '(<a href="/policies/terms-of-service">AGB</a>).</p>' + knopf("/products/luxestyle-gutschein", "Geschenkkarte wählen", KNOPF_STIL, "margin:24px 0 10px;") + "<h2>Mehr Ideen</h2>"

SG_DE_ALT = "bedruckt.</p>\n<h2>So funktioniert es</h2>"
SG_DE_NEU = "bedruckt.</p>\n" + knopf("/collections/selbst-gestalten", "Jetzt dein Unikat gestalten") + "\n<h2>So funktioniert es</h2>"
SG_FR_ALT = "votre création.</p>\n<h2>Comment ça marche</h2>"
SG_FR_NEU = "votre création.</p>\n" + knopf("/fr/collections/selbst-gestalten", "Créez votre pièce unique") + "\n<h2>Comment ça marche</h2>"

SEITEN = [
    {"name": "geschenkkarte-schweiz", "id": "gid://shopify/Page/767570477447",
     "de": [(GK_ALT_1, GK_NEU_1), (GK_ALT_2, GK_NEU_2)], "fr": None, "marker": "/products/luxestyle-gutschein\" style=\"display:inline-block"},
    {"name": "selbst-gestalten", "id": "gid://shopify/Page/698444710273",
     "de": [(SG_DE_ALT, SG_DE_NEU)], "fr": [(SG_FR_ALT, SG_FR_NEU)], "marker": "Jetzt dein Unikat gestalten</a></p>\n<h2>So funktioniert es"},
]

Q_SEITE = 'query($i:ID!){ page(id:$i){ id handle body } }'
M_SEITE = 'mutation($i:ID!,$p:PageUpdateInput!){ pageUpdate(id:$i, page:$p){ page{ id } userErrors{ field message } } }'
Q_TR = 'query($i:ID!){ translatableResource(resourceId:$i){ translatableContent{ key value digest } translations(locale:"fr"){ key value outdated } } }'
M_REG = 'mutation($i:ID!,$t:[TranslationInput!]!){ translationsRegister(resourceId:$i, translations:$t){ userErrors{ message field } } }'


def ersetzen(text, paare, rueck=False):
    """Jedes Paar muss GENAU einmal vorkommen (neu→alt beim Rückweg). Steht schon der Zielzustand, wird übersprungen. Wirft ValueError."""
    for alt, neu in paare:
        a, n = (neu, alt) if rueck else (alt, neu)
        if text.count(a) != 1:
            if text.count(n) == 1:
                continue
            raise ValueError(f"{text.count(a)}× statt 1×: {a[:70]!r}")
        text = text.replace(a, n, 1)
    return text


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

    gk, sg = SEITEN
    de_gk = "<p>Es eilt?</p>" + GK_ALT_1 + "<h2>Gut</h2><p>Ende " + GK_ALT_2 + "<ul></ul>"
    neu = ersetzen(de_gk, gk["de"])
    gleich("Geschenkkarte: zwei Knöpfe", neu.count('style="display:inline-block'), 2)
    gleich("Geschenkkarte: Ziel bleibt das Produkt", neu.count('href="/products/luxestyle-gutschein"'), 2)
    gleich("Geschenkkarte: alter Textlink weg", "<strong>Geschenkkarte wählen" in neu, False)
    gleich("Geschenkkarte: zweiter Lauf = unverändert", ersetzen(neu, gk["de"]), neu)
    gleich("Geschenkkarte: Rückweg = Original", ersetzen(neu, gk["de"], rueck=True), de_gk)
    wirft("Fundstelle fehlt", lambda: ersetzen("nichts", gk["de"]))
    wirft("Fundstelle doppelt", lambda: ersetzen(de_gk + GK_ALT_1, gk["de"]))
    de_sg = "<p>Gestalte dein Stück ... bedruckt.</p>\n<h2>So funktioniert es</h2>\n<ol></ol>"
    neu_sg = ersetzen(de_sg, sg["de"])
    gleich("Selbst gestalten DE: Knopf nach der Einleitung", neu_sg.index("Jetzt dein Unikat gestalten") < neu_sg.index("So funktioniert es"), True)
    gleich("Selbst gestalten DE: Ziel Kollektion", 'href="/collections/selbst-gestalten"' in neu_sg, True)
    gleich("Selbst gestalten DE: Rückweg = Original", ersetzen(neu_sg, sg["de"], rueck=True), de_sg)
    fr_sg = "<p>… selon votre création.</p>\n<h2>Comment ça marche</h2>\n<ol></ol>"
    neu_fr = ersetzen(fr_sg, sg["fr"])
    gleich("Selbst gestalten FR: Ziel /fr/…", 'href="/fr/collections/selbst-gestalten"' in neu_fr and 'href="/collections/' not in neu_fr, True)
    gleich("Selbst gestalten FR: Rückweg = Original", ersetzen(neu_fr, sg["fr"], rueck=True), fr_sg)
    gleich("Fundstelle ist nie Teilstück des Zielzustands (sonst nicht wiederholbar)", [a in nn for s_ in SEITEN for fld in ("de", "fr") for a, nn in (s_[fld] or [])], [False] * (len(gk["de"]) + len(sg["de"]) + len(sg["fr"])))
    alle = GK_NEU_1 + GK_NEU_2 + SG_DE_NEU + SG_FR_NEU
    gleich("kein Eszett", "ß" in alle, False)
    gleich("FR in Sie-Form (kein tu/ton)", any(w in SG_FR_NEU.lower() for w in (" tu ", " ton ", " ta ", "ta ")), False)
    gleich("Knopf-Stil der Selbst-gestalten-Seite = vorhandener Endknopf", KNOPF_STIL, "display:inline-block;background:#c9a35f;color:#151515;font-weight:700;font-size:1.2rem;padding:16px 34px;border-radius:8px;text-decoration:none;")
    gleich("Pflichtfelder der Seiten", all(s["id"].startswith("gid://shopify/Page/") and s["de"] for s in SEITEN), True)
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"OK ({n[0]} Prüfungen)"))
    return 1 if f else 0


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    from kaufwille_zeile import gql
    scharf = os.environ.get("SCHARF") == "1"
    rueck = "--zurueck" in argv
    if "--pruefen" in argv:
        fehlt = []
        for s in SEITEN:
            pg = gql(Q_SEITE, {"i": s["id"]})["page"]
            if not pg or pg["handle"] != s["name"] or s["marker"] not in pg["body"]:
                fehlt.append(s["name"])
        print("CTA-OBEN: " + ("beide Seiten tragen den Kauf-Knopf oben" if not fehlt else "fehlt auf " + ", ".join(fehlt)))
        return 1 if fehlt else 0
    rc = 0
    ledger = json.load(open(LEDGER)) if os.path.exists(LEDGER) else {}
    for s in SEITEN:
        pg = gql(Q_SEITE, {"i": s["id"]})["page"]
        if not pg or pg["handle"] != s["name"]:
            print(f"{s['name']}: Seite nicht gefunden/Handle abweichend — übersprungen")
            rc = rc or 3
            continue
        try:
            neu = ersetzen(pg["body"], s["de"], rueck)
        except ValueError as e:
            print(f"{s['name']}: ABBRUCH DE (fail-closed): {e}")
            rc = rc or 3
            continue
        print(f"{s['name']}: DE {'unverändert' if neu == pg['body'] else 'Änderung'} ({len(pg['body'])} → {len(neu)} Zeichen)")
        fr_neu = fr_t = body_c = None
        tr = gql(Q_TR, {"i": s["id"]})["translatableResource"]
        body_c = next(c for c in tr["translatableContent"] if c["key"] == "body_html")
        fr_t = next((t for t in tr["translations"] if t["key"] == "body_html"), None)
        if s["fr"] and fr_t and not fr_t["outdated"]:
            try:
                fr_neu = ersetzen(fr_t["value"], s["fr"], rueck)
            except ValueError as e:
                print(f"{s['name']}: ABBRUCH FR (fail-closed): {e}")
                rc = rc or 3
                continue
            print(f"{s['name']}: FR {'unverändert' if fr_neu == fr_t['value'] else 'Änderung'}")
        elif s["fr"]:
            print(f"{s['name']}: FR veraltet/fehlt — nicht angefasst")
        if not scharf:
            continue
        if neu != pg["body"]:
            if not rueck:
                ledger.setdefault(s["name"], {})["de_vorher"] = pg["body"]
                if fr_neu is not None and fr_t:
                    ledger[s["name"]]["fr_vorher"] = fr_t["value"]
                json.dump(ledger, open(LEDGER, "w"), ensure_ascii=False, indent=1)
            r = gql(M_SEITE, {"i": s["id"], "p": {"body": neu}})["pageUpdate"]
            if r["userErrors"]:
                print("FEHLER pageUpdate", r["userErrors"])
                rc = rc or 2
                continue
            ok = False
            for _ in range(8):
                time.sleep(2.5)
                ok = gql(Q_SEITE, {"i": s["id"]})["page"]["body"] == neu
                if ok:
                    break
            print(("  RÜCKGELESEN ✓ " if ok else "  ⚠️ RÜCKLESEN FEHLT ") + s["name"] + " DE")
            rc = rc or (0 if ok else 2)
            if fr_neu is not None:      # Digest NACH dem deutschen Schreiben frisch holen
                time.sleep(4)
                tr = gql(Q_TR, {"i": s["id"]})["translatableResource"]
                body_c = next(c for c in tr["translatableContent"] if c["key"] == "body_html")
        if fr_neu is not None and fr_t and fr_neu != fr_t["value"]:
            rr = gql(M_REG, {"i": s["id"], "t": [{"locale": "fr", "key": "body_html", "value": fr_neu, "translatableContentDigest": body_c["digest"]}]})["translationsRegister"]
            if rr["userErrors"]:
                print("FEHLER translationsRegister", rr["userErrors"])
                rc = rc or 2
                continue
            ok = False
            for _ in range(8):
                time.sleep(2.5)
                t2 = next((t for t in gql(Q_TR, {"i": s["id"]})["translatableResource"]["translations"] if t["key"] == "body_html"), None)
                ok = bool(t2) and t2["value"] == fr_neu and not t2["outdated"]
                if ok:
                    break
            print(("  RÜCKGELESEN ✓ " if ok else "  ⚠️ RÜCKLESEN FEHLT ") + s["name"] + " FR")
            rc = rc or (0 if ok else 2)
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
