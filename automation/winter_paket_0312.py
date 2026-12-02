#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""winter_paket_0312.py — Winter-Paket: handverlesene Kollektion «Kuscheldecken & Wolldecken für den Winter» + Ratgeberseite «Warm durch den Winter» (02.12.2026,
Betreiber «mache alles was du gratis kannst für kunden suchen»; Plan Workflow wf_6933c6ed-b87 + Skeptiker, Punkt WINTER-PAKET, dropship/gratis-kunden-0312/PLAN-skeptiker.json).

WARUM: Der Cluster Winter/Textil ist der grösste Cluster der ChatGPT-Besuche (30 T: 92 Sitzungen, 11 Warenkörbe); eine Landekollektion und eine Antwortseite mit nur belegten Angaben
fehlten. Jede Aussage der Seite stammt aus Produktdaten (Preis, Grösse, Material nur, wenn der Produkttext/Datenblatt es nennt) oder aus den Richtlinien. Keine Gesundheitsversprechen.

AUSWAHL von Hand nach Kontaktbogen (02.12.): ACTIVE, alle verfügbar, ≥ 5 Bilder, ohne Lieferantenmarke und ohne Fremdmotive. Verworfen: Coral-Fleece (Etikett mit chinesischem Text im Titelbild),
«Blue Lives Matter»-Druck, Weihnachts-/Oster-Drucke, Kinder-/Tiermuster, Plüsch-/Kissen-Bilder, «im amerikanischen Stil», handgestrickte Acryl-Decke (alle Varianten ausverkauft, «Frühling/Herbst»).

  python3 automation/winter_paket_0312.py              # Trockenlauf (prüft Produkte, schreibt nichts)
  SCHARF=1 python3 automation/winter_paket_0312.py     # Kollektion (MANUAL) anlegen + in alle 6 Kanäle publizieren, Seite anlegen + veröffentlichen, zurücklesen
  SCHARF=1 python3 automation/winter_paket_0312.py --zurueck   # Kollektion aus allen Kanälen nehmen, Seite unveröffentlicht (Handles bleiben)
  python3 automation/winter_paket_0312.py --pruefen    # eine Zeile «WINTER-PAKET: …» (nur lesen)
  python3 automation/winter_paket_0312.py --selbsttest
"""
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
REPO = os.path.dirname(HIER)
ORDNER = os.path.join(REPO, "dropship", "winter-0312")

PUBLIKATIONEN = ["gid://shopify/Publication/301970915713", "gid://shopify/Publication/301971014017", "gid://shopify/Publication/302032716161",
                 "gid://shopify/Publication/302566834561", "gid://shopify/Publication/302872297857", "gid://shopify/Publication/302994456961"]
K_HANDLE, K_TITEL = "kuscheldecken-winter", "Kuscheldecken & Wolldecken für den Winter"
K_MARKE = "<!-- LX-WINTER-0312 -->"
K_TEXT = ("<p>Handverlesene Kuscheldecken und Wolldecken für Sofa und Bett. Die Lieferzeit im Direktversand beträgt 10 bis 20 Werktage; das Lieferdatum steht beim Artikel "
          "und in der Kasse. Gratis-Versand ab CHF 50 nach Rabatt.</p><p><a href=\"/pages/warm-durch-den-winter\">Ratgeber: Warm durch den Winter</a></p>" + K_MARKE)
K_SEO_TITEL = "Kuscheldecken & Wolldecken für den Winter | LuxeStyle"
K_SEO_TEXT = ("Handverlesene Kuscheldecken und Wolldecken für Sofa und Bett, ab CHF 20.90. Lieferzeit im Direktversand 10 bis 20 Werktage, Lieferdatum in der Kasse.")

# Reihenfolge = Reihenfolge in der Kollektion (schönste Bilder zuerst, die teuerste zuletzt); Satz = nur belegte Angaben aus Produktdaten
DECKEN = (
    ("gestrickte-sofadecke-mit-quasten-608900", "Gestrickte Sofadecke mit Quasten",
     "ab CHF 28.90 · Polyacryl, 127 × 180 cm (480 g) oder 130 × 230 cm (670 g), in Kurkuma, Beige, Khaki, Rauchgrau und Marineblau."),
    ("kuscheldecke-mit-quasten-341952", "Kuscheldecke mit Quasten",
     "ab CHF 30.90 · Mischgewebe im Jacquard-Verfahren mit Quasten, 127 × 152 cm oder 130 × 220 cm, in Gelb, Grau, Khaki und Beige."),
    ("xxl-hoodie-decke-mit-taschen-fur-sie-ihn-059264", "XXL Hoodie-Decke mit Taschen für Sie & Ihn",
     "CHF 37.90 · übergrosser Kapuzenpullover mit Taschen für Frauen und Männer, Polyester, Einheitsgrösse, in mehreren Längen und Farben."),
    ("kuscheldecke-klein-fuers-nickerchen-61368a", "Kuscheldecke klein · fürs Nickerchen",
     "CHF 23.90 · Polyester, 127 × 170 cm, in Khaki, Dunkelgrau und Hellgrau."),
    ("kuscheldecke-rot-schwarz-kariert-613800", "Kuscheldecke Rot-Schwarz Kariert",
     "CHF 34.90 · Polyester, klassisches Karomuster, Einheitsgrösse, auch in Khaki-Kariert."),
    ("wolldecke-mit-hahnentrittmuster-und-quasten-334336", "Wolldecke mit Hahnentrittmuster und Quasten",
     "ab CHF 20.90 · Polyacryl, 650 g, 130 × 152 cm oder 130 × 220 cm, in Marineblau, Karamell und Schwarz-Weiss."),
    ("wolldecke-mit-schottenkaro-638800", "Wolldecke mit Schottenkaro",
     "CHF 78.90 · Wolle, 140 × 210 cm, Karomuster in drei Farbstellungen."),
)
THERMO = "thermo-strumpfhose-mit-fleece-futter-065536"

P_HANDLE = "warm-durch-den-winter"
P_TITEL = "Warm durch den Winter: Handwärmer, Kuscheldecken und Thermo-Strumpfhosen"
P_SEO_TITEL = "Warm durch den Winter: Handwärmer, Decken | LuxeStyle"
P_SEO_TEXT = "Handwärmer, Kuscheldecken und Thermo-Strumpfhosen für kalte Tage: was sich eignet, was es kostet, wie lange die Lieferung dauert."


def seiten_body():
    li = "".join(f"<li><a href='/products/{h}'><strong>{t}</strong></a> – {s}</li>" for h, t, s in DECKEN)
    return (
        "<p><strong>Kurz gesagt:</strong> Für kalte Hände eignen sich Handwärmer (wiederaufladbar per USB oder zum Wegwerfen), für den Abend auf dem Sofa eine Kuscheldecke, "
        "für draussen eine Thermo-Strumpfhose mit Fleece-Futter. Alle Artikel kommen im Direktversand in 10 bis 20 Werktagen; das Lieferdatum steht beim Artikel und in der Kasse.</p>"
        "<h2>Handwärmer: USB oder Einweg?</h2>"
        "<ul><li>USB-Handwärmer lassen sich wieder aufladen; einige haben zusätzlich eine Powerbank-Funktion (steht im Artikeltitel). Die Laufzeit nennen wir nur, wenn der Hersteller sie angibt.</li>"
        "<li>Einweg-Handwärmer brauchen keinen Strom und werden nach dem Gebrauch entsorgt.</li></ul>"
        "<p><a href='/collections/handwaermer'>Alle Handwärmer ansehen</a></p>"
        "<h2>Kuscheldecken und Wolldecken</h2>"
        f"<ul>{li}</ul>"
        f"<p><a href='/collections/{K_HANDLE}'>Alle Decken ansehen</a></p>"
        "<h2>Thermo-Strumpfhose mit Fleece-Futter</h2>"
        f"<p>Die Thermo-Strumpfhose mit Fleece-Futter kostet ab CHF 14.90 (je nach Stärke 80 g, 220 g oder mit dickem Fleece). <a href='/products/{THERMO}'>Zum Artikel</a></p>"
        "<h2>Gut zu wissen</h2>"
        "<ul><li>Direktversand: 10 bis 20 Werktage. Das Lieferdatum steht beim Artikel und in der Kasse.</li>"
        "<li>Gratis-Versand ab CHF 50 nach Rabatt (Schweiz); darunter kostet der Versand CHF 7.</li>"
        "<li>30 Tage Rückgabe, freiwillig und ohne Angabe von Gründen (Ausnahmen: selbst gestaltete Artikel; Voraussetzungen und Ablauf in der <a href='/policies/refund-policy'>Rückgaberichtlinie</a>).</li></ul>"
        "<h2>Häufige Fragen</h2>"
        "<h3>Wie lange dauert die Lieferung?</h3>"
        "<p>Im Direktversand 10 bis 20 Werktage. Das genaue Lieferdatum steht beim Artikel und in der Kasse, bevor du bezahlst.</p>"
        "<h3>Sind die Handwärmer wiederaufladbar?</h3>"
        "<p>Die USB-Handwärmer ja, sie werden per USB geladen. Einweg-Handwärmer nicht. Die Art steht im Artikeltitel.</p>"
        "<h3>Kann ich eine Decke zurückgeben?</h3>"
        "<p>Ja. Wir gewähren freiwillig 30 Tage Rückgabe ab Erhalt, ohne Angabe von Gründen; die Ware muss unbenutzt und vollständig in der Originalverpackung sein. "
        "Alle Bedingungen stehen in der <a href='/policies/refund-policy'>Rückgaberichtlinie</a>.</p>"
        "<h3>Ab wann ist der Versand gratis?</h3>"
        "<p>In der Schweiz ab CHF 50 nach Rabatt. Darunter kostet der Versand CHF 7.</p>"
    )


Q_PROD = ('query($h:String!){productByHandle(handle:$h){id handle title status variants(first:60){nodes{availableForSale}} mediaCount{count}}}')
M_KOLL = ('mutation($i:CollectionInput!){collectionCreate(input:$i){collection{id handle title sortOrder productsCount{count}} userErrors{field message}}}')
M_PUB = ('mutation($id:ID!,$p:[PublicationInput!]!){publishablePublish(id:$id,input:$p){userErrors{field message}}}')
M_UNPUB = ('mutation($id:ID!,$p:[PublicationInput!]!){publishableUnpublish(id:$id,input:$p){userErrors{field message}}}')
Q_KOLL = ('query($h:String!){collectionByHandle(handle:$h){id handle title descriptionHtml sortOrder productsCount{count} resourcePublicationsCount{count}}}')
Q_SEITE = ('query($q:String!){pages(first:1,query:$q){nodes{id handle isPublished body}}}')
M_SEITE_NEU = ('mutation($p:PageCreateInput!){pageCreate(page:$p){page{id handle isPublished} userErrors{field code message}}}')
M_SEITE_UPD = ('mutation($id:ID!,$p:PageUpdateInput!){pageUpdate(id:$id,page:$p){page{id isPublished} userErrors{field code message}}}')


def selbsttest():
    f = []
    body = seiten_body()
    for h, t, s in DECKEN:
        if f"/products/{h}" not in body:
            f.append(f"Seite ohne {h}")
    for verboten in ("Rheuma", "Schmerz", "Gesundheit", "heilt", "garantiert", "nur noch", "Aktion", "statt CHF"):
        if verboten.lower() in body.lower() or verboten.lower() in K_TEXT.lower():
            f.append(f"verbotenes Wort «{verboten}»")
    if len(P_SEO_TITEL) > 60 or len(K_SEO_TITEL) > 60 or len(P_SEO_TEXT) > 160 or len(K_SEO_TEXT) > 160:
        f.append("SEO-Längen")
    if len({h for h, _, _ in DECKEN}) != len(DECKEN):
        f.append("doppelter Handle")
    if body.count("<h2>") != 5 or body.count("<h3>") != 4:
        f.append(f"Gliederung {body.count('<h2>')}/{body.count('<h3>')}")
    if len(PUBLIKATIONEN) != 6:
        f.append("Publikationen ≠ 6")
    if f:
        print("SELBSTTEST FEHLER:", *f, sep="\n  ")
        return 1
    print("Selbsttest OK")
    return 0


def main():
    if "--selbsttest" in sys.argv:
        return selbsttest()
    from kaufwille_zeile import gql
    scharf = os.environ.get("SCHARF") == "1"
    koll = gql(Q_KOLL, {"h": K_HANDLE})["collectionByHandle"]
    seite = (gql(Q_SEITE, {"q": f"handle:{P_HANDLE}"})["pages"]["nodes"] or [None])[0]
    if "--pruefen" in sys.argv:
        ok = bool(koll) and koll["productsCount"]["count"] >= len(DECKEN) and koll["resourcePublicationsCount"]["count"] >= 6 and bool(seite) and seite["isPublished"]
        print("WINTER-PAKET: " + (f"✓ Kollektion {koll['productsCount']['count']} Decken in {koll['resourcePublicationsCount']['count']} Kanälen, Seite veröffentlicht" if ok
                                  else f"⚠️ Kollektion {'fehlt' if not koll else str(koll['productsCount']['count']) + ' Artikel/' + str(koll['resourcePublicationsCount']['count']) + ' Kanäle'}; Seite {'fehlt' if not seite else ('ok' if seite['isPublished'] else 'unveröffentlicht')}"))
        return 0
    if "--zurueck" in sys.argv:
        if not scharf:
            print("TROCKEN — SCHARF=1 nimmt Kollektion aus den Kanälen und setzt die Seite auf unveröffentlicht")
            return 0
        if koll:
            r = gql(M_UNPUB, {"id": koll["id"], "p": [{"publicationId": p} for p in PUBLIKATIONEN]})["publishableUnpublish"]
            print("  Kollektion unveröffentlicht", r["userErrors"] or "✓")
        if seite and seite["isPublished"]:
            r = gql(M_SEITE_UPD, {"id": seite["id"], "p": {"isPublished": False}})["pageUpdate"]
            print("  Seite unveröffentlicht", r["userErrors"] or "✓")
        return 0
    # Produkte prüfen
    ids, probleme = [], []
    for h, titel, _ in DECKEN:
        p = gql(Q_PROD, {"h": h})["productByHandle"]
        if not p:
            probleme.append(f"{h}: nicht gefunden")
            continue
        verf = sum(1 for v in p["variants"]["nodes"] if v["availableForSale"])
        if p["status"] != "ACTIVE" or verf == 0 or p["mediaCount"]["count"] < 5:
            probleme.append(f"{h}: {p['status']}, {verf} verfügbare Varianten, {p['mediaCount']['count']} Bilder")
        ids.append(p["id"])
        print(f"  ✓ {h[:52]:52s} {p['status']} · {verf}/{len(p['variants']['nodes'])} Varianten verfügbar · {p['mediaCount']['count']} Bilder")
    t = gql(Q_PROD, {"h": THERMO})["productByHandle"]
    if not t or t["status"] != "ACTIVE":
        probleme.append(f"{THERMO}: nicht ACTIVE")
    if probleme:
        print("WINTER-PAKET: nichts geschrieben —", *probleme, sep="\n  ")
        return 2
    print(f"  Kollektion {K_HANDLE}: {'steht schon (' + str(koll['productsCount']['count']) + ' Artikel)' if koll else 'neu'} · Seite {P_HANDLE}: {'steht schon' if seite else 'neu'}")
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt")
        return 0
    os.makedirs(ORDNER, exist_ok=True)
    json.dump({"zeit": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "kollektion_vorher": koll, "seite_vorher": seite, "produkte": ids},
              open(os.path.join(ORDNER, "vorher.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"START {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} winter_paket_0312", flush=True)
    if not koll:
        r = gql(M_KOLL, {"i": {"title": K_TITEL, "handle": K_HANDLE, "descriptionHtml": K_TEXT, "products": ids, "sortOrder": "MANUAL",
                               "seo": {"title": K_SEO_TITEL, "description": K_SEO_TEXT}}})["collectionCreate"]
        if r["userErrors"]:
            print("WINTER-PAKET: userErrors", r["userErrors"])
            return 3
        koll = r["collection"]
        print("  Kollektion angelegt", koll["id"], koll["productsCount"])
    r = gql(M_PUB, {"id": koll["id"], "p": [{"publicationId": p} for p in PUBLIKATIONEN]})["publishablePublish"]      # Falle 2: nie automatisch publiziert
    print("  in 6 Kanälen veröffentlicht" if not r["userErrors"] else f"  publish userErrors {r['userErrors']}")
    if not seite:
        r = gql(M_SEITE_NEU, {"p": {"title": P_TITEL, "handle": P_HANDLE, "body": seiten_body(), "isPublished": True,
                                    "metafields": [{"namespace": "global", "key": "title_tag", "type": "single_line_text_field", "value": P_SEO_TITEL},
                                                   {"namespace": "global", "key": "description_tag", "type": "single_line_text_field", "value": P_SEO_TEXT}]}})["pageCreate"]
        if r["userErrors"]:
            print("WINTER-PAKET: Seite userErrors", r["userErrors"])
            return 3
        print("  Seite angelegt", r["page"]["id"])
    n = gql(Q_KOLL, {"h": K_HANDLE})["collectionByHandle"]
    s2 = (gql(Q_SEITE, {"q": f"handle:{P_HANDLE}"})["pages"]["nodes"] or [None])[0]
    ok = (n and n["productsCount"]["count"] == len(DECKEN) and n["resourcePublicationsCount"]["count"] == 6 and n["sortOrder"] == "MANUAL"
          and s2 and s2["isPublished"] and "Handwärmer" in s2["body"])
    print(f"WINTER-PAKET: {'✓ Kollektion ' + str(n['productsCount']['count']) + ' Artikel in ' + str(n['resourcePublicationsCount']['count']) + ' Kanälen, Seite veröffentlicht' if ok else '✗ Rücklesen weicht ab — dropship/winter-0312/vorher.json'}")
    print(f"FERTIG rc={0 if ok else 3} {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}", flush=True)
    return 0 if ok else 3


if __name__ == "__main__":
    sys.exit(main())
