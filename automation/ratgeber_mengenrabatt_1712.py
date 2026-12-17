#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ratgeber_mengenrabatt_1712.py — einmalige Korrektur der Mengenrabatt-Versprechen in Blog-Artikeln + Seite «Firmen & Vereine» (17.12.2026).

ANLASS (live gemessen 17.12.2026): Der automatische Rabatt «Bundle: 2+ Artikel -10%» (allItems) ist seit 27.10.2026 06:36 UTC EXPIRED.
Aktiv sind nur noch drei automatische Rabatte auf Kollektionen: mengenrabatt-ab-2-stueck (Tag mengenrabatt-a, 4'945 Artikel: ab 2 Stück 5 %,
ab 3 Stück 10 %) und mengenrabatt-ab-3-stueck (Tag mengenrabatt-b, 1'914 Artikel: ab 3 Stück 5 %). Sechs Artikel und die Seite firmen-vereine
versprachen trotzdem «ab 2 Artikeln automatisch 10 %» — für die dort verlinkten Produkte (Diffuser, Öle, Uhren, Wallets, Jade-Roller,
Faszienrollen …) gilt gar kein Mengenrabatt (einzige Ausnahmen: Retro-Sonnenbrille = A, Rosenquarz-Roller = B — beide nicht Teil eines
Versprechens). Darum: Satz/Block entfernt; FAQ-Antworten (HTML + JSON-LD) auf die wahre Regel umgeschrieben; Seite auf die wahre Regel mit Link.

Jede Ersetzung ist exakt (alt → neu) und greift nur, wenn «alt» genau einmal im Feld steht (idempotent). FR nur dort, wo eine FR-Fassung
besteht und vorher NICHT outdated war (frischer Digest). JSON-LD wird vor dem Schreiben geparst.

  python3 automation/ratgeber_mengenrabatt_1712.py           Trockenlauf
  SCHARF=1 python3 automation/ratgeber_mengenrabatt_1712.py  schreibt; Sicherung dropship/ratgeber-mengenrabatt-1712/vorher.json
"""
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
SICHERUNG = os.path.join(REPO, "dropship", "ratgeber-mengenrabatt-1712", "vorher.json")

ANTWORT_DIFFUSER = ("Einen allgemeinen Mengenrabatt gibt es nicht: Er gilt nur für ausgewählte Artikel, und die Produktseite zeigt ihn dann direkt an. "
                    "Kaufst du Diffuser und Öle-Set zusammen, zählt der Betrag gemeinsam für den Gratisversand in der Schweiz ab CHF 50.")
ANTWORT_WELLNESS = ("Einen allgemeinen Mengenrabatt gibt es nicht: Er gilt nur für ausgewählte Artikel, und die Produktseite zeigt ihn dann direkt an. "
                    "Für deine erste Bestellung kannst du den Code WELCOME10 für 10 % Nachlass nutzen.")
ALT_DIFFUSER = "Ja, ab zwei Artikeln im Warenkorb wird automatisch ein Rabatt von 10 % gewährt. Das ist ideal, wenn du einen Diffuser und ein Öle-Set zusammen kaufst."
ALT_WELLNESS = ("Ja, ab 2 Artikeln erhältst du automatisch 10 % Rabatt. Dieser Rabatt ist nicht mit anderen Codes kombinierbar. "
                "Für deine erste Bestellung kannst du zudem den Code WELCOME10 für 10 % Nachlass nutzen.")

# (typ, handle, feld, alt, neu, grund) — feld: body | fr_body (Artikel) bzw. seite (Seite)
PLAN = [
    ("artikel", "manner-geschenke-unter-50-chf-7-ideen-die-wirklich-ankommen", "body",
     "<p>Ab 2 Artikeln im Warenkorb gibt’s automatisch 10 % Rabatt — zum Beispiel, wenn du zwei Geschenke kombinierst.</p>", "",
     "Satz «ab 2 Artikeln automatisch 10 %» entfernt (keiner der 10 verlinkten Artikel hat Mengenrabatt ab 2)"),
    ("artikel", "manner-geschenke-unter-50-chf-7-ideen-die-wirklich-ankommen", "fr_body",
     "<p>Dès 2 articles dans le panier, vous obtenez automatiquement 10 % de réduction — par exemple en combinant deux cadeaux.</p>", "",
     "FR: dieselbe Zeile entfernt"),
    ("artikel", "5-minuten-morgen-routine-jade-roller-gua-sha", "body",
     "für Spa-Feeling pur. Ab 2 Artikeln gibt’s automatisch 10 % Rabatt im Warenkorb.</p>", "für Spa-Feeling pur.</p>",
     "Satz entfernt (Jade Roller nicht in der Rabatt-Kollektion)"),
    ("artikel", "ultimative-self-care-routine-wellness-hacks", "body",
     "kombiniert Jade Roller + Aroma Diffuser zum Sparpreis.</p><p><strong>Ab 2 Artikeln gibt’s automatisch 10 % Rabatt im Warenkorb.</strong></p>",
     "kombiniert Jade Roller + Aroma Diffuser.</p>",
     "Satz + «zum Sparpreis» entfernt (es gibt keinen Set-/Kombipreis)"),
    ("artikel", "welcher-aroma-diffuser-passt-zu-dir-guide-2026", "body",
     "<h2>🎁 Pro-Tipp: Bundle-Aktion</h2><p>Spar mehr beim Kombi-Kauf:</p><ul>\n<li> <strong>Ab 2 Artikeln:</strong> automatisch -10 % im Warenkorb</li> "
     "<li>Perfekt für: Diffuser + Öle-Set</li>\n</ul>", "",
     "Abschnitt «Bundle-Aktion» entfernt (Diffuser/Öle ohne Mengenrabatt)"),
    ("artikel", "welcher-aroma-diffuser-passt-zu-dir-guide-2026", "body", "<p>%s</p>" % ALT_DIFFUSER, "<p>%s</p>" % ANTWORT_DIFFUSER,
     "FAQ-Antwort (HTML) auf die wahre Regel"),
    ("artikel", "welcher-aroma-diffuser-passt-zu-dir-guide-2026", "body", '"text": "%s"' % ALT_DIFFUSER, '"text": "%s"' % ANTWORT_DIFFUSER,
     "FAQ-Antwort (JSON-LD) auf die wahre Regel"),
    ("artikel", "10-wellness-geschenke-unter-chf-50-2026", "body",
     "<h2>🎁 Premium-Bundle-Aktion</h2><p>Spar mit den Codes:</p>", "<h2>🎁 Rabatt für deine erste Bestellung</h2><p>Spar mit dem Code:</p>",
     "Überschrift ohne «Bundle-Aktion»"),
    ("artikel", "10-wellness-geschenke-unter-chf-50-2026", "body",
     "\n<li> <strong>Ab 2 Artikeln</strong> = automatisch -10 % (nicht mit anderen Codes kombinierbar)</li>", "",
     "Listenzeile «Ab 2 Artikeln = -10 %» entfernt"),
    ("artikel", "10-wellness-geschenke-unter-chf-50-2026", "body", "<p>%s</p>" % ALT_WELLNESS, "<p>%s</p>" % ANTWORT_WELLNESS,
     "FAQ-Antwort (HTML) auf die wahre Regel"),
    ("artikel", "10-wellness-geschenke-unter-chf-50-2026", "body", '"text": "%s"' % ALT_WELLNESS, '"text": "%s"' % ANTWORT_WELLNESS,
     "FAQ-Antwort (JSON-LD) auf die wahre Regel"),
    ("artikel", "wellness-routine-100-chf", "body",
     '<p style="font-style:italic">Ab 2 Artikeln gibt’s automatisch 10 % Rabatt im Warenkorb.</p>', "",
     "Satz entfernt (Faszienrollen/Diffuser ohne Mengenrabatt)"),
    ("seite", "firmen-vereine", "seite",
     "<li>Mengenrabatt: –10 % ab 2 Artikeln, automatisch im Warenkorb.</li>",
     '<li>Mengenrabatt auf <a href="/collections/mengenrabatt-ab-2-stueck">ausgewählte Artikel</a>: ab 2 Stück 5 %, ab 3 Stück 10 %, automatisch im Warenkorb.</li>',
     "Seite: auf die wahre Regel (Auswahl verlinkt)"),
]


def ld_ok(html):
    """Alle JSON-LD-Blöcke parsebar? → (ok, anzahl)."""
    n = 0
    for m in re.finditer(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', html, re.S | re.I):
        n += 1
        try:
            json.loads(m.group(1))
        except ValueError:
            return False, n
    return True, n


def anwenden(text, schritte):
    """Rein. → (neu, gemacht, fehlend). Nur Schritte, deren «alt» genau einmal vorkommt."""
    gemacht, fehlend = [], []
    for alt, neu, grund in schritte:
        if text.count(alt) == 1:
            text = text.replace(alt, neu)
            gemacht.append(grund)
        else:
            fehlend.append("%s (alt %d×)" % (grund, text.count(alt)))
    return text, gemacht, fehlend


def main():
    from kaufwille_zeile import gql
    import ratgeber_preise_wache as RP
    scharf = os.environ.get("SCHARF") == "1"
    arts = {a["handle"]: a for a in RP.artikel_laden(gql)}
    ziele = {}
    for typ, h, feld, alt, neu, grund in PLAN:
        ziele.setdefault((typ, h), []).append((feld, alt, neu, grund))
    sicherung, schreiben = [], []
    for (typ, h), schritte in ziele.items():
        if typ == "artikel":
            a = arts[h]
            gid, de = a["id"], a["body"] or ""
        else:
            p = gql('query($q:String!){pages(first:1,query:$q){nodes{id handle body}}}', {"q": "handle:%s" % h})["pages"]["nodes"][0]
            gid, de = p["id"], p["body"] or ""
        tr = gql('query($id:ID!){translatableResource(resourceId:$id){translatableContent{key digest} translations(locale:"fr"){key value outdated}}}',
                 {"id": gid})["translatableResource"]
        fr = {t["key"]: t for t in tr["translations"]}
        dig = {c["key"]: c["digest"] for c in tr["translatableContent"]}
        de_neu, g1, f1 = anwenden(de, [(x[1], x[2], x[3]) for x in schritte if x[0] in ("body", "seite")])
        fr_alt = (fr.get("body_html") or {}).get("value") or ""
        fr_schritte = [(x[1], x[2], x[3]) for x in schritte if x[0] == "fr_body"]
        fr_neu, g2, f2 = anwenden(fr_alt, fr_schritte) if fr_alt else (fr_alt, [], [x[2] + " (keine FR)" for x in fr_schritte])
        ok_de, n_de = ld_ok(de_neu)
        ok_fr, n_fr = ld_ok(fr_neu)
        print("%s %s: DE %d gemacht%s · FR %d gemacht%s · JSON-LD DE %s (%d) FR %s (%d) · FR %s"
              % (typ, h, len(g1), (" — FEHLT " + "; ".join(f1)) if f1 else "", len(g2), (" — FEHLT " + "; ".join(f2)) if f2 else "",
                 "ok" if ok_de else "KAPUTT", n_de, "ok" if ok_fr else "KAPUTT", n_fr,
                 "vorhanden" + (" (outdated)" if (fr.get("body_html") or {}).get("outdated") else "") if fr_alt else "keine"))
        for x in g1 + g2:
            print("   · " + x)
        if not (ok_de and ok_fr):
            print("   ABBRUCH für %s: JSON-LD nicht parsebar" % h)
            continue
        if not g1 and not g2:
            continue
        sicherung.append({"typ": typ, "id": gid, "handle": h, "body": de,
                          "fr": {k: {"value": v["value"], "outdated": v["outdated"]} for k, v in fr.items() if k == "body_html"}})
        schreiben.append((typ, gid, h, de_neu if g1 else None, fr_neu if g2 else None, dig.get("body_html"),
                          (fr.get("body_html") or {}).get("outdated")))
    if not scharf:
        print("TROCKEN: %d Ziele zu schreiben (SCHARF=1 schreibt)" % len(schreiben))
        return
    if not schreiben:
        print("nichts zu tun")
        return
    os.makedirs(os.path.dirname(SICHERUNG), exist_ok=True)
    alt = json.load(open(SICHERUNG)) if os.path.exists(SICHERUNG) else []
    bekannt = {x["id"] for x in alt}
    json.dump(alt + [x for x in sicherung if x["id"] not in bekannt], open(SICHERUNG, "w"), ensure_ascii=False, indent=1)
    print("Sicherung: %s" % os.path.relpath(SICHERUNG, REPO))
    for typ, gid, h, de_neu, fr_neu, _dig, fr_outdated in schreiben:
        if de_neu is not None:
            if typ == "artikel":
                r = gql("mutation($id:ID!,$a:ArticleUpdateInput!){articleUpdate(id:$id,article:$a){article{body} userErrors{field message}}}",
                        {"id": gid, "a": {"body": de_neu}})["articleUpdate"]
                rueck = (r.get("article") or {}).get("body")
            else:
                r = gql("mutation($id:ID!,$p:PageUpdateInput!){pageUpdate(id:$id,page:$p){page{body} userErrors{field message}}}",
                        {"id": gid, "p": {"body": de_neu}})["pageUpdate"]
                rueck = (r.get("page") or {}).get("body")
            if r["userErrors"]:
                print("FEHLER %s: %s" % (h, r["userErrors"]))
                continue
            print("GESCHRIEBEN DE %s %s" % (h, "rückgelesen gleich" if rueck == de_neu else "Rücklese weicht ab (Normalisierung?)"))
        if fr_neu is not None:
            if fr_outdated:
                print("FR %s: war vorher outdated — nicht registriert" % h)
                continue
            time.sleep(1.0)
            tr = gql('query($id:ID!){translatableResource(resourceId:$id){translatableContent{key digest}}}', {"id": gid})["translatableResource"]
            dig = {c["key"]: c["digest"] for c in tr["translatableContent"]}["body_html"]
            rr = gql("mutation($id:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$id,translations:$t){userErrors{field message} translations{key outdated}}}",
                     {"id": gid, "t": [{"key": "body_html", "value": fr_neu, "locale": "fr", "translatableContentDigest": dig}]})["translationsRegister"]
            print("FR %s: %s" % (h, rr["userErrors"] or "registriert %s" % rr["translations"]))
    time.sleep(2)
    # Nachlese: frischer Abruf, FR outdated?
    for typ, gid, h, *_r in schreiben:
        tr = gql('query($id:ID!){translatableResource(resourceId:$id){translations(locale:"fr"){key outdated value}}}', {"id": gid})["translatableResource"]
        for t in tr["translations"]:
            if t["key"] == "body_html":
                print("NACHLESE FR %s: outdated=%s, «Dès 2 articles» drin=%s" % (h, t["outdated"], "Dès 2 articles" in t["value"]))


if __name__ == "__main__":
    main()
