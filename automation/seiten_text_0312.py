#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""seiten_text_0312.py — Service-Angaben auf drei Seiten gleich formuliert, Tracking-Abschnitt mit Link (03.12.2026, Top-Landeseiten-QA, Befunde b1b-2 und b1b-3).

BEFUND (Prüfer): Versand-Seite «Antwort innerhalb 24h Werktag, Service in Deutsch · English · Français · Italiano», Über-uns «Antwort-Zeit: 24h Werktag» + «Deutsch · English · Français», Kontakt-Seite «Antwort in der Regel
innert 24 Stunden an Werktagen» + «Du kannst auf Deutsch, Englisch oder Französisch schreiben». Italienisch wird nur auf der Versand-Seite zugesagt, die Antwortzeit ist einmal Zusage, einmal «in der Regel». Der Abschnitt
«Tracking» sagt «Danach kannst du die Sendung jederzeit verfolgen», verlinkt aber nicht auf /pages/tracking («Wo ist meine Bestellung?»), die Kontakt-Seite tut es.

WAS ES TUT (Bezug = Kontakt-Seite, die ausführlichste und weichste Fassung): Versand-Seite und Über-uns sagen «in der Regel innert 24 Stunden an Werktagen», Italiano entfällt (Deutsch · English · Français), der Tracking-Satz
bekommt den Link. Die französische Fassung der Versand-Seite (aktuell, nicht veraltet) wird mit denselben Änderungen nachgezogen; die französische Über-uns ist schon veraltet (anderer Rückstand) und bleibt für den FR-Lauf liegen.

  python3 automation/seiten_text_0312.py               # Trockenlauf (zeigt die Änderungen)
  SCHARF=1 python3 automation/seiten_text_0312.py      # schreibt Seiten + FR-Übersetzung, liest zurück, Ledger dropship/seiten-text-0312.json
  SCHARF=1 python3 automation/seiten_text_0312.py --zurueck
  python3 automation/seiten_text_0312.py --selbsttest
"""
import json
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
LEDGER = os.path.join(REPO, "dropship", "seiten-text-0312.json")

ANTWORT_DE = "Antwort in der Regel innert 24 Stunden an Werktagen"
SEITEN = [
    {"name": "versand-lieferung", "id": "gid://shopify/Page/697899450753",
     "de": [
         ("— Antwort innerhalb 24h Werktag, Service in Deutsch · English · Français · Italiano.</p>",
          "— " + ANTWORT_DE + ", Service in Deutsch · English · Français.</p>"),
         ("Danach kannst du die Sendung jederzeit verfolgen. Wenn du unsicher bist,",
          'Danach kannst du die Sendung jederzeit verfolgen (<a href="/pages/tracking" style="color:#8b7355">Wo ist meine Bestellung?</a>). Wenn du unsicher bist,'),
     ],
     "fr": [
         ("— réponse sous 24 h ouvrables, service en Deutsch · English · Français · Italiano.</p>",
          "— réponse en général sous 24 heures les jours ouvrables, service en Deutsch · English · Français.</p>"),
         ("Vous pouvez ensuite suivre l'envoi à tout moment. Si vous ne savez pas",
          "Vous pouvez ensuite suivre l'envoi à tout moment (<a href=\"/fr/pages/tracking\" style=\"color:#8b7355\">Où est ma commande ?</a>). Si vous ne savez pas"),
     ]},
    {"name": "ueber-uns", "id": "gid://shopify/Page/697899549057",
     "de": [("<li>🇨🇭 Antwort-Zeit: 24h Werktag</li>", "<li>🇨🇭 " + ANTWORT_DE + "</li>")],
     "fr": None},
]

Q_SEITE = 'query($i:ID!){ page(id:$i){ id handle body } }'
M_SEITE = 'mutation($i:ID!,$p:PageUpdateInput!){ pageUpdate(id:$i, page:$p){ page{ id } userErrors{ field message } } }'
Q_TR = 'query($i:ID!){ translatableResource(resourceId:$i){ translatableContent{ key value digest } translations(locale:"fr"){ key value outdated } } }'
M_REG = 'mutation($i:ID!,$t:[TranslationInput!]!){ translationsRegister(resourceId:$i, translations:$t){ userErrors{ message field } } }'


def ersetzen(text, paare, rueck=False):
    """Jedes Paar muss GENAU einmal vorkommen (neu→alt beim Rückweg). Wirft ValueError."""
    for alt, neu in paare:
        a, n = (neu, alt) if rueck else (alt, neu)
        if text.count(a) != 1:
            if text.count(n) == 1:      # schon im Zielzustand
                continue
            raise ValueError(f"{text.count(a)}× statt 1×: {a[:70]!r}")
        text = text.replace(a, n, 1)
    return text


def selbsttest():
    f, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            f.append(f"{name}: {str(ist)[:80]!r} ≠ {str(soll)[:80]!r}")

    def wirft(name, fn):
        n[0] += 1
        try:
            fn()
        except ValueError:
            return
        f.append(f"{name}: hätte ValueError werfen müssen")

    p = SEITEN[0]
    de = "x " + p["de"][0][0] + " y " + p["de"][1][0] + " z"
    neu = ersetzen(de, p["de"])
    gleich("beide Ersetzungen", all(b in neu for _, b in p["de"]), True)
    gleich("kein Italiano mehr", "Italiano" in neu, False)
    gleich("zweiter Lauf = unverändert", ersetzen(neu, p["de"]), neu)
    gleich("Rückweg = Original", ersetzen(neu, p["de"], rueck=True), de)
    wirft("Fundstelle fehlt", lambda: ersetzen("nichts", p["de"]))
    wirft("Fundstelle doppelt", lambda: ersetzen(de + p["de"][0][0], p["de"]))
    gleich("Antwortzeit überall gleich (DE)", all(ANTWORT_DE in b for s in SEITEN for _, b in s["de"][:1]), True)
    gleich("Tracking-Link zeigt auf /pages/tracking", "/pages/tracking" in p["de"][1][1] and "/fr/pages/tracking" in p["fr"][1][1], True)
    gleich("kein Eszett", any("ß" in b for s in SEITEN for _, b in s["de"]), False)
    gleich("FR in Sie-Form (kein tu)", any(" tu " in b or "ton " in b.lower() for s in SEITEN if s["fr"] for _, b in s["fr"]), False)
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"OK ({n[0]} Prüfungen)"))
    return 1 if f else 0


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    from kaufwille_zeile import gql
    scharf = os.environ.get("SCHARF") == "1"
    rueck = "--zurueck" in argv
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
        fr_neu = None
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
            for _ in range(6):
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
            for _ in range(6):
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
