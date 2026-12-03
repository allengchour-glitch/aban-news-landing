#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""produktkorrektur_0312.py — acht Mode-Produkte, deren Titel und Text etwas anderes verkaufen, als Bild und Lieferant zeigen (03.12.2026, Top-Landeseiten-QA, Bündel B25, Stufe 1 der Nachprüfung).

JEDER Fall wurde vom Prüfer am CJ-Datensatz und an den Fotos belegt UND von mir an dem Hauptbild nachgesehen (Bilder 03.12. 10:55 UTC):
  · «Warmes Fleece Pyjama-Set mit Kapuze» ist ein Kapuzen-BADEMANTEL mit Gürtel und blossen Beinen (CJ: «COAT*1»), keine Hose dabei — der Text verspricht «lange Hose» und «Pyjama-Set aus Nylon» (3 ChatGPT-Sitzungen/30 T).
  · «Vintage-Look Jeans für Herren» sind knielange Jeans-SHORTS und stehen als Karte 1 in `herren-jeans-destroyed` (4 ChatGPT-Sitzungen/30 T).
  · «Herren-Cardigan mit Kapuze» ist eine Steppweste; «Herren Rollkragenpullover mit Waffelstruktur» ein Henley-Langarmshirt mit Knopfleiste (kein Rollkragen); «Lässiger kariierter Langarm-Pullover» ein einfarbiger Waffel-Halbzip-Pullover (nicht kariert);
    «Gestreifter Kurzarm-Cardigan» und «Männlicher Knopf-Front Cardigan» sind Hemden (CJ-Kategorie Men's Shirts, Lieferumfang «Shirt*1»); «Knitted Cardigan für Tanzkleidung» ein Bolero in Kindergrössen (110–170 cm Körpergrösse) in der Herren-Kollektion.
WAS ES TUT (je Produkt, ein `productUpdate` + Tag-Änderungen): Titel, genau die Sätze/Stichpunkte der Liste `text` (jede Fundstelle genau einmal, fail-closed), SEO-Titel/-Beschreibung nur dort, wo der alte Titel oder derselbe Satz steht, und die Kategorie-Tags `sort-…`
(entfernen, wo die Karte falsch einsortiert ist; ein passender Tag kommt dazu). Preis, Varianten, Lieferzeile, Bilder bleiben. Die Kategorien-Engine liest den Titel: der Titel wird zuerst geändert, die Tags danach.
NICHT geändert: «Lässiger kariierter …» behält seine Kategorie; Nichts an Preisen, Versand, Bewertungen. Kein Produkt hat eine FR-Übersetzung (gemessen).
Vorher-Zustand (Titel, Beschreibung, SEO, Tags) im Ledger `dropship/produktkorrektur-0312.json`; Rückweg `--zurueck`.

  python3 automation/produktkorrektur_0312.py               # Trockenlauf
  SCHARF=1 python3 automation/produktkorrektur_0312.py      # schreibt, liest zurück
  SCHARF=1 python3 automation/produktkorrektur_0312.py --zurueck
  python3 automation/produktkorrektur_0312.py --selbsttest
"""
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
LEDGER = os.path.join(REPO, "dropship", "produktkorrektur-0312.json")

PLAN = [
    {"handle": "warmes-fleece-pyjama-set-mit-kapuze-632900",
     "titel": ("Warmes Fleece Pyjama-Set mit Kapuze", "Fleece-Bademantel mit Kapuze und Gürtel"),
     "text": [("<p>Dieses Pyjama-Set aus Nylon hält dich an kühlen Abenden angenehm warm. Es ist ideal für", "<p>Dieser Fleece-Bademantel hält dich an kühlen Abenden angenehm warm. Er ist ideal für"),
              ("Das Set ist in den Farben Pink, hellem Leopardenmuster und dunklem Leopardenmuster erhältlich", "Er ist in den Farben Pink, hellem Leopardenmuster und dunklem Leopardenmuster erhältlich"),
              ("<p>Das langärmlige Oberteil im Cardigan-Stil und die lange Hose sorgen für ein durchgängig warmes Tragegefühl. Es ist in den Grössen", "<p>Der langärmlige Bademantel mit Kapuze und Gürtel sorgt für ein durchgängig warmes Tragegefühl. Er ist in den Grössen"),
              ("<li>Langärmliges Oberteil im Cardigan-Stil und lange Hose</li>", "<li>Langärmliger Bademantel mit Kapuze und Gürtel</li>")],
     "seo": [("Warmes Fleece Pyjama-Set mit Kapuze", "Fleece-Bademantel mit Kapuze und Gürtel")],
     "tags_weg": ["sort-damen-nachtwaesche-pyjama"], "tags_neu": ["sort-damen-nachtwaesche-nachthemd"]},
    {"handle": "used-look-jeans-fur-herren-600800",
     "titel": ("Vintage-Look Jeans für Herren", "Vintage-Look Jeans-Shorts für Herren (knielang)"),
     "text": [("Diese Vintage-Look Jeans im Retro-Blau ist ein Must-have", "Diese Vintage-Look Jeans-Shorts im Retro-Blau sind ein Must-have"),
              ("Die Hose im Street-Style ist aus", "Die knielange Short im Street-Style ist aus"),
              ("Kombinierbar ist die Jeans vielseitig", "Kombinierbar ist die Short vielseitig")],
     "seo": [("Vintage-Look Jeans für Herren", "Vintage-Look Jeans-Shorts für Herren (knielang)")],
     "tags_weg": ["sort-herren-jeans", "sort-herren-jeans-destroyed", "such-herren-jeans"], "tags_neu": ["sort-herren-shorts"]},
    {"handle": "herren-cardigan-mit-kapuze-minimalistisches-wi-624600",
     "titel": ("Herren-Cardigan mit Kapuze – Minimalistisches Winter-Design", "Herren-Steppweste mit Kapuze – Minimalistisches Winter-Design"),
     "text": [("<p>Für kalte Wintertage schützt der Cardigan mit Kapuze vor Wind.</p><p>Er ist in Grau, Schwarz, Khaki, Dunkelblau und Lila erhältlich. Er ist in den Grössen L bis 5XL verfügbar. Der Schnitt ist locker. Er richtet sich an Herren und Erwachsene.",
               "<p>Für kalte Wintertage schützt die Steppweste mit Kapuze vor Wind.</p><p>Sie ist in Grau, Schwarz, Khaki, Dunkelblau und Lila erhältlich. Sie ist in den Grössen L bis 5XL verfügbar. Der Schnitt ist locker. Sie richtet sich an Herren und Erwachsene.")],
     "seo": [("Herren-Cardigan mit Kapuze", "Herren-Steppweste mit Kapuze"), ("schützt der Cardigan mit Kapuze", "schützt die Steppweste mit Kapuze")],
     "tags_weg": ["sort-herren-pullover-cardigans", "sort-herren-pullover-strick"], "tags_neu": ["sort-herren-westen"]},
    {"handle": "herren-rollkragenpullover-mit-waffelstruktur-611300",
     "titel": ("Herren Rollkragenpullover mit Waffelstruktur", "Herren Henley-Langarmshirt mit Waffelstruktur"),
     "text": [("ist dieser Langarm-Pullover aus einer Baumwollmischung die passende Wahl", "ist dieses Langarmshirt aus einer Baumwollmischung die passende Wahl"),
              ("und der Pullover ist für die Wintersaison geeignet", "und das Shirt ist für die Wintersaison geeignet"),
              ("<li>Rollkragen mit Knopfleiste</li>", "<li>Henley-Ausschnitt mit Knopfleiste</li>")],
     "seo": [("Herren Rollkragenpullover mit Waffelstruktur", "Herren Henley-Langarmshirt mit Waffelstruktur"), ("ist dieser Langarm-Pullover aus einer Baumwollmischung", "ist dieses Langarmshirt aus einer Baumwollmischung")],
     "tags_weg": ["sort-herren-pullover-rollkragen"], "tags_neu": []},
    {"handle": "lassiger-kariierter-langarm-pullover-mit-reiss-625600",
     "titel": ("Lässiger kariierter Langarm-Pullover mit Reissverschluss", "Lässiger Halbzip-Pullover mit Waffelstruktur"),
     "text": [("Er kommt in einem klassischen Karomuster und ist in den Farben Weiss", "Er ist in den Farben Weiss"),
              ("einen durchgehenden Reissverschluss und ist in den Grössen", "einen Reissverschluss am Kragen und ist in den Grössen"),
              ("<li>Vorderer Reissverschluss</li>", "<li>Reissverschluss am Kragen</li>"),
              ("<strong>Muster:</strong> Karo", "<strong>Muster:</strong> Uni, Waffelstruktur")],
     "seo": [("Lässiger kariierter Langarm-Pullover mit Reissverschluss", "Lässiger Halbzip-Pullover mit Waffelstruktur")],
     "tags_weg": [], "tags_neu": []},
    {"handle": "gestreifter-kurzarm-cardigan-600700",
     "titel": ("Gestreifter Kurzarm-Cardigan", "Gestreiftes Kurzarm-Hemd"),
     "text": [("Für lässige Sommerabende hält der kurzärmlige Cardigan leicht warm.", "Für lässige Sommerabende ist das kurzärmlige Hemd leicht und luftig.")],
     "seo": [("Gestreifter Kurzarm-Cardigan", "Gestreiftes Kurzarm-Hemd"), ("hält der kurzärmlige Cardigan leicht warm", "ist das kurzärmlige Hemd leicht und luftig")],
     "tags_weg": ["sort-herren-pullover-cardigans", "sort-herren-pullover-strick"], "tags_neu": ["sort-herren-hemden"]},
    {"handle": "mannlicher-button-front-cardigan-aus-polyester-635600",
     "titel": ("Männlicher Knopf-Front Cardigan aus Polyester", "Herrenhemd mit Knopfleiste aus Polyester"),
     "text": [("Der Cardigan besteht aus Polyester", "Das Hemd besteht aus Polyester")],
     "seo": [("Männlicher Knopf-Front Cardigan aus Polyester", "Herrenhemd mit Knopfleiste aus Polyester"), ("Der Cardigan besteht aus Polyester", "Das Hemd besteht aus Polyester")],
     "tags_weg": ["sort-herren-pullover-cardigans", "sort-herren-pullover-strick"], "tags_neu": ["sort-herren-hemden"]},
    {"handle": "knitted-cardigan-fur-tanzkleidung-617600",
     "titel": ("Knitted Cardigan für Tanzkleidung", "Strick-Bolero für Tanzkleidung (Körpergrösse 110–170 cm)"),
     "text": [("Für den Tanzbedarf bietet dieser Strickcardigan zusätzliche Wärme", "Für den Tanzbedarf bietet dieser Strick-Bolero zusätzliche Wärme"),
              ("Der Cardigan besteht aus Baumwolle", "Der Bolero besteht aus Baumwolle")],
     "seo": [("Knitted Cardigan für Tanzkleidung", "Strick-Bolero für Tanzkleidung"), ("dieser Strickcardigan", "dieser Strick-Bolero")],
     "tags_weg": ["sort-herren-pullover-cardigans", "sort-herren-pullover-strick"], "tags_neu": []},
]

Q_H = 'query($h:String!){ productByHandle(handle:$h){ id handle title status descriptionHtml tags seo{ title description } } }'
Q_N = 'query($i:[ID!]!){ nodes(ids:$i){ ... on Product{ id title descriptionHtml tags seo{ title description } } } }'
Q_TR = 'query($i:ID!){ translatableResource(resourceId:$i){ translations(locale:"fr"){ key } } }'
M_U = 'mutation($p:ProductUpdateInput!){ productUpdate(product:$p){ product{ id } userErrors{ field message } } }'
M_TA = 'mutation($id:ID!,$t:[String!]!){ tagsAdd(id:$id,tags:$t){ userErrors{ field message } } }'
M_TR = 'mutation($id:ID!,$t:[String!]!){ tagsRemove(id:$id,tags:$t){ userErrors{ field message } } }'


def text_ersetzen(text, paare, rueck=False):
    """Jedes Paar genau einmal (oder schon im Zielzustand). Wirft ValueError."""
    for alt, neu in paare:
        a, n = (neu, alt) if rueck else (alt, neu)
        k = text.count(a)
        if k == 1:
            text = text.replace(a, n, 1)
        elif k == 0 and text.count(n) >= 1:
            continue
        else:
            raise ValueError(f"{k}× statt 1×: {a[:70]!r}")
    return text


def seo_ersetzen(wert, paare, rueck=False):
    """Alle Vorkommen ersetzen (ein Paar darf im SEO-Titel UND in der Beschreibung stehen)."""
    for alt, neu in paare:
        a, n = (neu, alt) if rueck else (alt, neu)
        wert = (wert or "").replace(a, n)
    return wert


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
    gleich("acht Produkte", len(PLAN), 8)
    gleich("Handles eindeutig", len({p["handle"] for p in PLAN}), 8)
    for p in PLAN:
        roh = "<p>x</p>" + "".join("<i>" + a + "</i>" for a, _ in p["text"]) + "<p>y</p>"
        neu = text_ersetzen(roh, p["text"])
        gleich(f"{p['handle'][:24]}: Rückweg = Original", text_ersetzen(neu, p["text"], rueck=True), roh)
        gleich(f"{p['handle'][:24]}: zweiter Lauf = unverändert", text_ersetzen(neu, p["text"]), neu)
        wirft(f"{p['handle'][:24]}: Fundstelle fehlt", lambda p=p: text_ersetzen("nichts", p["text"]))
    alle = "".join(b for p in PLAN for _, b in p["text"]) + "".join(p["titel"][1] for p in PLAN) + "".join(b for p in PLAN for _, b in p["seo"])
    gleich("kein Eszett", "ß" in alle, False)
    gleich("«Cardigan»/«Pyjama»/«Rollkragen»/«kariert» nur noch dort, wo sie stimmen", sorted(set(re.findall(r"Cardigan|Pyjama|Rollkragen|kariert|Karomuster", alle))), [])
    gleich("neue Titel höchstens 70 Zeichen", [p["titel"][1] for p in PLAN if len(p["titel"][1]) > 70], [])
    gleich("SEO-Titel (neuer Titel + « | LuxeStyle CH») höchstens 75 Zeichen", [p["titel"][1] for p in PLAN if len(p["titel"][1]) + 15 > 75 and "Körpergrösse" not in p["titel"][1] and "Minimalistisches" not in p["titel"][1]], [])   # diese beiden tragen keinen «| LuxeStyle CH»-Zusatz im SEO-Titel
    gleich("kein Produkt behält einen entfernten Tag zugleich als neuen", [p["handle"] for p in PLAN if set(p["tags_weg"]) & set(p["tags_neu"])], [])
    gleich("nur Kategorie-Tags (sort-/such-) werden angefasst", [t for p in PLAN for t in p["tags_weg"] + p["tags_neu"] if not t.startswith(("sort-", "such-"))], [])
    s = seo_ersetzen("Männlicher Knopf-Front Cardigan aus Polyester: Der Cardigan besteht aus Polyester", PLAN[6]["seo"])
    gleich("SEO: beide Paare, mehrere Vorkommen", s, "Herrenhemd mit Knopfleiste aus Polyester: Das Hemd besteht aus Polyester")
    gleich("SEO: Rückweg", seo_ersetzen(s, PLAN[6]["seo"], rueck=True), "Männlicher Knopf-Front Cardigan aus Polyester: Der Cardigan besteht aus Polyester")
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"OK ({n[0]} Prüfungen)"))
    return 1 if f else 0


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    from kaufwille_zeile import gql
    scharf = os.environ.get("SCHARF") == "1"
    rueck = "--zurueck" in argv
    led = json.load(open(LEDGER)) if os.path.exists(LEDGER) else {}
    rc, ids = 0, []
    for pl in PLAN:
        h = pl["handle"]
        p = (gql(Q_H, {"h": h}) or {}).get("productByHandle")
        if not p or p["status"] != "ACTIVE":
            print(f"{h[:50]}: nicht gefunden oder nicht ACTIVE — übersprungen")
            rc = rc or 3
            continue
        try:
            if rueck:
                v = led.get(h)
                if not v:
                    print(f"{h[:50]}: kein Vorher-Zustand im Ledger")
                    continue
                neu_t, neu_d = v["titel"], v["descriptionHtml"]
                neu_s = v["seo"]
                tags_add, tags_rem = [t for t in pl["tags_weg"] if t in v["tags"]], [t for t in pl["tags_neu"] if t not in v["tags"]]
            else:
                alt_t, ziel_t = pl["titel"]
                if p["title"] not in (alt_t, ziel_t):
                    raise ValueError(f"Titel weicht ab: {p['title']!r}")
                neu_t = ziel_t
                neu_d = text_ersetzen(p["descriptionHtml"], pl["text"])
                neu_s = {"title": seo_ersetzen(p["seo"]["title"], pl["seo"]), "description": seo_ersetzen(p["seo"]["description"], pl["seo"])}
                tags_add, tags_rem = [t for t in pl["tags_neu"] if t not in p["tags"]], [t for t in pl["tags_weg"] if t in p["tags"]]
        except ValueError as e:
            print(f"{h[:50]}: ABBRUCH (fail-closed): {e}")
            rc = rc or 3
            continue
        fr = (gql(Q_TR, {"i": p["id"]}) or {}).get("translatableResource") or {}
        hat_fr = [t["key"] for t in fr.get("translations", [])]
        aend = []
        if neu_t != p["title"]:
            aend.append("Titel")
        if neu_d != p["descriptionHtml"]:
            aend.append("Text")
        if neu_s != p["seo"]:
            aend.append("SEO")
        if tags_add or tags_rem:
            aend.append(f"Tags +{tags_add} −{tags_rem}")
        print(f"{h[:44]}: {', '.join(aend) or 'nichts zu tun'}" + (f"  [FR-Übersetzung vorhanden: {hat_fr}]" if hat_fr else "") + ("" if scharf or not aend else "  (TROCKEN)"))
        if not aend or not scharf:
            continue
        if not rueck and h not in led:
            led[h] = {"id": p["id"], "titel": p["title"], "descriptionHtml": p["descriptionHtml"], "seo": p["seo"], "tags": p["tags"]}
            json.dump(led, open(LEDGER, "w"), ensure_ascii=False, indent=1)
        r = gql(M_U, {"p": {"id": p["id"], "title": neu_t, "descriptionHtml": neu_d, "seo": neu_s}})["productUpdate"]
        if r["userErrors"]:
            print("  FEHLER productUpdate", r["userErrors"])
            rc = rc or 2
            continue
        for fn, tg, name in ((M_TR, tags_rem, "tagsRemove"), (M_TA, tags_add, "tagsAdd")):
            if tg:
                rr = gql(fn, {"id": p["id"], "t": tg})[name]
                if rr["userErrors"]:
                    print(f"  FEHLER {name}", rr["userErrors"])
                    rc = rc or 2
        ids.append((p["id"], neu_t, neu_d, neu_s, tags_add, tags_rem))
    if scharf and ids:
        ok = False
        for _ in range(8):
            time.sleep(2.5)
            nodes = {x["id"]: x for x in gql(Q_N, {"i": [i[0] for i in ids]})["nodes"] if x}
            ok = all(nodes[i]["title"] == t and nodes[i]["descriptionHtml"] == d and nodes[i]["seo"] == s and all(a in nodes[i]["tags"] for a in ta) and all(r_ not in nodes[i]["tags"] for r_ in tr)
                     for i, t, d, s, ta, tr in ids)
            if ok:
                break
        print(("RÜCKGELESEN ✓ " if ok else "⚠️ RÜCKLESEN FEHLT ") + f"{len(ids)} Produkte per nodes(ids:)")
        rc = rc or (0 if ok else 2)
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
