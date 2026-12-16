#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""landeseiten17_32_1612.py — Kundinnen-Prüfung der Produkt-Landeseiten Rang 17–32 (16.12.2026, Spur «landeseiten-17-32»).

Rangliste: ShopifyQL `FROM sessions … GROUP BY landing_page_path`, nur Menschen, CH/LI, landing_page_type Product, 30 Tage,
nur ACTIVE, ohne die 16 aus dropship/_produktseiten_vor_1612/ (seiten1 + produktseiten2). 9 von 16 sind Uhren (Uhren-Werbetest).
Jede Angabe hat eine Quelle: CJ product/query (Datenblatt, Packliste, Variantennamen) oder das Bild der Variante bzw. das
Lieferantenbild in der CJ-Beschreibung (von Hand angesehen, Kontaktbogen). Wasseraussagen der Uhren fasst diese Spur NICHT an
(eigene Spur automation/uhren_wasser_beleg.py, #114). «Stromversorgung: Batterie/Akku» → Regel automation/uhr_stromzeile.py.

    python3 automation/landeseiten17_32_1612.py            # Trockenlauf (zeigt jede Änderung, bricht bei fehlendem Ausschnitt ab)
    python3 automation/landeseiten17_32_1612.py --schreiben [name …]
Sicherung VOR dem ersten Schreiben: dropship/_landeseiten-17-32_vor_1612/<handle>.json (Produkt + FR-Übersetzungen).
"""
import json
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from kaufwille_zeile import gql  # noqa: E402
import uhr_stromzeile as strom  # noqa: E402

SCHREIBEN = "--schreiben" in sys.argv
SICH = os.path.join(HIER, "..", "dropship", "_landeseiten-17-32_vor_1612")

Q = '''query($h:String!){productByHandle(handle:$h){id handle title productType status descriptionHtml seo{title description}
 options{id name optionValues{id name}} variants(first:100){nodes{id title sku price}}}}'''
QFR = '''query($id:ID!){translatableResource(resourceId:$id){translatableContent{key value digest}
 translations(locale:"fr"){key value outdated}}}'''


def live(h):
    p = gql(Q, {"h": h})["productByHandle"]
    if not p or p["status"] != "ACTIVE":
        raise SystemExit(f"ABBRUCH {h}: nicht aktiv/fehlt")
    return p


def fr_lesen(pid):
    d = gql(QFR, {"id": pid})["translatableResource"]
    return {c["key"]: c for c in d["translatableContent"]}, {t["key"]: t for t in d["translations"]}


def sichern(p):
    os.makedirs(SICH, exist_ok=True)
    pfad = os.path.join(SICH, p["handle"] + ".json")
    if os.path.exists(pfad):
        return
    _, fr = fr_lesen(p["id"])
    json.dump({"produkt": p, "fr": fr}, open(pfad, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"  Sicherung {os.path.relpath(pfad, os.path.join(HIER, '..'))}")


def ersetze(text, paare, wo):
    for alt, neu in paare:
        n = text.count(alt)
        if n != 1:
            raise SystemExit(f"ABBRUCH {wo}: Ausschnitt {n}× statt 1×: {alt[:80]!r}")
        text = text.replace(alt, neu)
    return text


def produkt(p, **felder):
    for k, v in felder.items():
        alt = p["seo"] if k == "seo" else p.get(k)
        if k == "descriptionHtml":
            print(f"  {k}: {len(alt)} → {len(v)} Zeichen")
        else:
            print(f"  {k}: {alt!r}\n     → {v!r}")
    if SCHREIBEN:
        r = gql('mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{field message}}}', {"p": {"id": p["id"], **felder}})
        if r["productUpdate"]["userErrors"]:
            raise SystemExit(f"Fehler {p['handle']}: {r['productUpdate']['userErrors']}")


def optionswerte(p, optname, mapping):
    o = next(o for o in p["options"] if o["name"] == optname)
    fehlt = set(mapping) - {v["name"] for v in o["optionValues"]}
    if fehlt:
        raise SystemExit(f"ABBRUCH {p['handle']}: Optionswerte fehlen {fehlt}")
    neu = [mapping.get(v["name"], v["name"]) for v in o["optionValues"]]
    if len(set(neu)) != len(neu):
        raise SystemExit("ABBRUCH: neue Optionswerte nicht eindeutig")
    upd = [{"id": v["id"], "name": mapping[v["name"]]} for v in o["optionValues"] if v["name"] in mapping]
    print(f"  Option {optname}: " + " | ".join(f"{a} → {b}" for a, b in mapping.items()))
    if SCHREIBEN:
        r = gql('''mutation($pid:ID!,$o:OptionUpdateInput!,$v:[OptionValueUpdateInput!]){
          productOptionUpdate(productId:$pid,option:$o,optionValuesToUpdate:$v){userErrors{field message}}}''',
                {"pid": p["id"], "o": {"id": o["id"]}, "v": upd})
        if r["productOptionUpdate"]["userErrors"]:
            raise SystemExit(f"Optionsfehler: {r['productOptionUpdate']['userErrors']}")


def fr_setzen(pid, werte):
    """werte: {key: neuer FR-Wert oder None (= bestehenden FR-Wert mit frischem Digest neu registrieren)}"""
    inhalt, fr = fr_lesen(pid)
    tr = []
    for k, v in werte.items():
        if v is None:
            if k not in fr:
                continue
            v = fr[k]["value"]
        tr.append({"locale": "fr", "key": k, "value": v, "translatableContentDigest": inhalt[k]["digest"]})
    print(f"  FR: {[t['key'] for t in tr]}")
    if SCHREIBEN and tr:
        e = gql('mutation($id:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$id,translations:$t){userErrors{field message}}}',
                {"id": pid, "t": tr})["translationsRegister"]["userErrors"]
        if e:
            raise SystemExit(f"FR-Fehler {pid}: {e}")


def batterie(body, titel, typ):
    art, grund = strom.entscheid(titel, typ, body)
    if not art:
        raise SystemExit(f"ABBRUCH Batterie-Regel greift nicht: {grund}")
    return strom.neu_de(body, art)


def start(h):
    print(f"\n== {h}")
    p = live(h)
    if SCHREIBEN:
        sichern(p)
    return p


# ------------------------------------------------------------------------------------------------ Uhren
def automatik():
    """17 · CJ «Golden White … White»; Variantenbild «Weiss» = ganz silbern. Lieferantenbilder: Gangreserve ~40 h, Datum, Leuchtzeiger,
    Faltschliesse mit Doppeldrücker."""
    p = start("herren-uhr-mit-automatikwerk-614000")
    b = ersetze(p["descriptionHtml"], [
        ("Goldblau und Weiss erhältlich", "Goldblau und Silberweiss erhältlich"),
        ("<li>Ausführungen: Goldweiss, Goldschwarz, Goldblau, Weiss</li>", "<li>Ausführungen: Goldweiss, Goldschwarz, Goldblau, Silberweiss</li>"),
        ("<li>Automatikwerk ohne Batterie</li>",
         "<li>Automatikwerk ohne Batterie, Gangreserve laut Hersteller ca. 40 Stunden</li>\n<li>Datumsfenster und Leuchtzeiger</li>\n"
         "<li>Faltschliesse mit Druckknöpfen</li>"),
    ], p["handle"])
    optionswerte(p, "Farbe", {"Weiss": "Silberweiss"})
    produkt(p, descriptionHtml=b)


def chrono_megir():
    """18 · Variantenbilder: «Grau» = schwarzes Gehäuse, gelbe Akzente; «Silber» = Silber/schwarzes Armband; «Blau» = Roségold/blau."""
    p = start("herren-quarzuhr-mit-chronograph-und-kalender-712256")
    optionswerte(p, "Farbe", {"Grau": "Schwarz-Gelb", "Silber": "Silber-Schwarz", "Blau": "Roségold-Blau"})
    produkt(p, descriptionHtml=batterie(p["descriptionHtml"], p["title"], p["productType"]))


def sport_chrono():
    """19 · Text sagte «schwarzes Lederarmband oder Stahlarmband» — beide Variantenbilder zeigen Lederarmbänder
    (Schwarz: hellbraun, Silber: grau). «militärische Präzision» = Floskel (CJ: «Military Watch» = Stil)."""
    p = start("multifunktionale-sport-chronograph-uhr-693120")
    b = ersetze(p["descriptionHtml"], [
        ("vereint sportliche Eleganz mit militärischer Präzision", "verbindet sportliches Design mit Military-Look"),
        ("<li>Erhältlich mit schwarzem Lederarmband oder Stahlarmband</li>",
         "<li>Zwei Ausführungen, beide mit Lederarmband: schwarzes Gehäuse mit hellbraunem Armband oder silbernes Gehäuse mit grauem Armband</li>"),
    ], p["handle"])
    optionswerte(p, "Farbe", {"Schwarz": "Schwarz · hellbraunes Lederarmband", "Silber": "Silber · graues Lederarmband"})
    produkt(p, descriptionHtml=batterie(b, p["title"], p["productType"]))


def quadratisch():
    p = start("herren-quarz-armbanduhr-quadratisch-996672")
    produkt(p, descriptionHtml=batterie(p["descriptionHtml"], p["title"], p["productType"]))


def executive():
    p = start("herrenuhr-executive-business-quarz")
    produkt(p, descriptionHtml=batterie(p["descriptionHtml"], p["title"], p["productType"]))


def kalender_edelstahl():
    """22 · CJ: Case material alloy, Strap stainless steel — der Text sagte «Quarzuhr aus robustem Edelstahl» und «Gehäuse … aus
    Edelstahl», zwei Sätze später «Gehäuse aus Legierung». Variantennamen aus CJ «silver shell with orange ring and black surface»."""
    p = start("quarz-edelstahl-uhr-mit-kalenderfunktion-721024")
    b = ersetze(p["descriptionHtml"], [
        ("Diese stilvolle Quarzuhr aus robustem Edelstahl ist", "Diese Quarzuhr mit Edelstahlarmband ist"),
        ("Das hochwertige Mineralglas schützt zuverlässig vor Kratzern, während", "Das gehärtete Mineralglas schützt das Zifferblatt, während"),
        ("<li>Gehäuse (43mm) und Armband aus Edelstahl</li>", "<li>Armband aus Edelstahl, Gehäuse (43 mm) aus Legierung</li>"),
        ("<li>In verschiedenen Farbkombinationen erhältlich (silber/orange/schwarz, silber/orange/weiss, silber/schwarz/schwarz, "
         "silber/schwarz/weiss, silber/blau/blau)</li>",
         "<li>Fünf Ausführungen: Lünette orange mit schwarzem oder weissem Zifferblatt, Lünette schwarz mit schwarzem oder weissem "
         "Zifferblatt, Lünette blau mit blauem Zifferblatt</li>"),
    ], p["handle"])
    optionswerte(p, "Farbe", {"Silber / orange / Schwarz": "Lünette orange · Zifferblatt schwarz",
                              "Silber / orange / Weiss": "Lünette orange · Zifferblatt weiss",
                              "Silber / Schwarz": "Lünette schwarz · Zifferblatt schwarz",
                              "Silber / Schwarz / Weiss": "Lünette schwarz · Zifferblatt weiss",
                              "Silber / Blau": "Lünette blau · Zifferblatt blau"})
    produkt(p, descriptionHtml=b)


def taschenuhr():
    """24 · Bilder: rotbraunes Holzgehäuse mit Metallbügel, Werk sichtbar (vorn skelettiert, Rückseite offen) — CJ-Material «Metal»
    allein ist falsch. «Gold Kaffee Nudeln» = CJ «Golden Coffee Noodles» (Zifferblatt in Holzmaserung, Variantenbild)."""
    p = start("mahagoni-automatik-taschenuhr-633300")
    b = ersetze(p["descriptionHtml"], [
        ("Diese elegante Taschenuhr im chinesischen Stil ist", "Diese Taschenuhr mit rotbraunem Holzgehäuse ist"),
        ("Kupfer mit weissem Zifferblatt, Kupfer mit schwarzem Zifferblatt und Gold mit Kaffeefarbenem Zifferblatt",
         "Kupfer mit hellem Zifferblatt, Kupfer mit schwarzem Zifferblatt und Gold mit Zifferblatt in Holzoptik"),
        ("passt perfekt in jede Tasche", "passt in die Westen- oder Jackentasche"),
        ("<li>Erhältlich in Kupfer mit weissem Zifferblatt, Kupfer mit schwarzem Zifferblatt oder Gold mit Kaffeefarbenem Zifferblatt</li>",
         "<li>Erhältlich in Kupfer mit hellem Zifferblatt, Kupfer mit schwarzem Zifferblatt oder Gold mit Zifferblatt in Holzoptik</li>"),
        ("<li>Universell passend</li>\n", ""),
        ("<li>Im chinesischen Stil gehalten</li>",
         "<li>Gehäuse aus Holz (Mahagoni laut Lieferant), das Uhrwerk ist vorne und auf der Rückseite sichtbar</li>"),
        ("<strong>Material:</strong> Metall</li>", "<strong>Material:</strong> Holz (Gehäuse), Metall</li>"),
    ], p["handle"])
    optionswerte(p, "Farbe", {"Kupfer Weiss Oberfläche": "Kupfer · helles Zifferblatt",
                              "Kupfer Schwarz Oberfläche": "Kupfer · schwarzes Zifferblatt",
                              "Gold Kaffee Nudeln": "Gold · Zifferblatt in Holzoptik"})
    produkt(p, descriptionHtml=b)


def sechs_zeiger():
    """25 · Titel «aus Edelstahl»: CJ Case material Alloy, nur das Armband ist Edelstahl. Variantenbilder: Silber-Gold/rot, Blau-Gold/blau,
    ganz schwarz («Black shell black»)."""
    p = start("edle-quarzuhr-aus-edelstahl-eca88d")
    t = "Quarzuhr mit sechs Zeigern und Edelstahlarmband"
    optionswerte(p, "Farbe", {"Goldrot": "Silber-Gold · rotes Zifferblatt", "Goldblau": "Blau-Gold · blaues Zifferblatt",
                              "Schwarz Muschelschwarz": "Schwarz"})
    produkt(p, title=t, seo={"title": f"{t} | LuxeStyle CH", "description": p["seo"]["description"]},
            descriptionHtml=batterie(p["descriptionHtml"], p["title"], p["productType"]))


def holzuhr():
    """29 · erster Absatz war Rohtext («analoges Zeitmessgerät … um die Uhrzeit zuverlässig abzulesen», Druckschnalle doppelt,
    «Plexiglas-Spiegel» = CJ «plexiglass mirror»). Bilder: Gehäuse UND Gliederarmband aus Holz. FR-Titel trug «Zifferblatt»."""
    p = start("holzuhr-fur-herren-quarz-50-mm-zifferblatt-90b630")
    body0 = p["descriptionHtml"]
    i = body0.index("<p>Die Uhr ist ein analoges Zeitmessgerät")
    alt_p = body0[i:body0.index("</p>", i) + 4]
    if "Plexiglas" not in alt_p or "Druckschnalle" not in alt_p:
        raise SystemExit("ABBRUCH holzuhr: erster Absatz unerwartet")
    neu_p = ("<p>Analoge Herrenuhr mit Gehäuse und Gliederarmband aus Holz, angetrieben von einem Quarzwerk. Das Zifferblatt misst 50 mm "
             "im Durchmesser und liegt unter Acrylglas, das Gehäuse ist 10 mm dick. Die geriffelte Krone lässt sich leicht drehen; das "
             "Armband schliesst mit einer beidseitigen Druckschnalle aus Edelstahl.</p>")
    b = ersetze(p["descriptionHtml"], [(alt_p, neu_p), ('<li>Edelstahl\u2011Druckschnalle beidseitig</li>', "<li>Beidseitige Druckschnalle aus Edelstahl</li>")],
                p["handle"])
    b = batterie(b, p["title"], p["productType"])
    produkt(p, descriptionHtml=b)
    _, fr = fr_lesen(p["id"])
    frb = fr["body_html"]["value"]
    fr_alt_p = frb[frb.index("<p>"):frb.index("</p>") + 4]
    if "dispositif de mesure du temps" not in fr_alt_p:
        raise SystemExit("ABBRUCH holzuhr FR: erster Absatz unerwartet")
    frb = frb.replace(fr_alt_p, "<p>Montre analogique pour homme avec boîtier et bracelet à maillons en bois, animée par un mouvement à quartz. "
                      "Le cadran mesure 50 mm de diamètre et se trouve sous un verre acrylique ; le boîtier a une épaisseur de 10 mm. La couronne "
                      "striée se tourne facilement ; le bracelet se ferme par une boucle déployante double en acier inoxydable.</p>")
    frb = strom.neu_fr(frb, "quarz")
    fr_setzen(p["id"], {"title": "Montre en bois pour hommes – quartz, cadran de 50 mm", "body_html": frb})


def mondphase():
    p = start("herrenuhr-mit-mondphase-434880")
    produkt(p, descriptionHtml=batterie(p["descriptionHtml"], p["title"], p["productType"]))
    fr_setzen(p["id"], {"body_html": None})   # FR hat die Zeile nicht → unverändert mit frischem Digest


# ------------------------------------------------------------------------------------------------ übrige
def mp3():
    """23 · Titel «Musik-Player» sagte nichts; «bis zu 32 GB Speicherplatz enthalten» falsch (CJ: «Support 32G memory card»,
    Kartenslot); «Batterie» = eingebauter Akku 250 mAh; Variante «5 keys» = Bedienrad mit 5 Tasten (Bild)."""
    p = start("musik-player-ee1d09")
    t = "MP3-Player mit Bluetooth, Radio und Kartenslot"
    b = ersetze(p["descriptionHtml"], [
        ("<p>Der Musik-Player unterstützt Bluetooth 4.2 und bietet ein mattes, nicht rutschendes Design. Er kann bis zu 32 GB an "
         "Speicherplatz enthalten und unterstützt Musik, Radio, Aufnahmen, Videos, E-Books und eine integrierte Stoppuhr.</p>",
         "<p>Der MP3-Player hat Bluetooth 4.2, ein mattes Gehäuse und ein Bedienrad mit fünf Tasten. Musik und Videos liest er von einer "
         "Speicherkarte bis 32 GB (Kartenslot); eine Speicherkarte nennt der Lieferant nicht im Lieferumfang. Dazu kommen Radio, "
         "Sprachaufnahme, E-Book-Anzeige und eine Stoppuhr.</p>"),
        ("<li>Unterstützung für MP3-Musikformat und AMV-Videformat</li>", "<li>Formate: MP3 (Musik) und AMV (Video)</li>"),
        ("<li>Automatische Wiederaufnahme bei Unterbrechungen</li>", "<li>Setzt die Wiedergabe an der zuletzt gehörten Stelle fort</li>"),
        ("<li>Wechselbarkeit zwischen 13 Sprachen</li>", "<li>Menü in 13 Sprachen umstellbar (ab Werk Englisch)</li>"),
        ("<li>Einbau einer 250 mAh-Polymer-Lithium-Batterie mit einer Spielzeit von etwa 6-8 Stunden</li>",
         "<li>Eingebauter Lithium-Polymer-Akku (250 mAh), laut Hersteller ca. 6–8 Stunden Wiedergabe</li>"),
    ], p["handle"])
    produkt(p, title=t, descriptionHtml=b, seo={"title": f"{t} | LuxeStyle CH", "description":
            "MP3-Player mit Bluetooth 4.2, Radio, Sprachaufnahme und Kartenslot für Speicherkarten bis 32 GB. Akku 250 mAh, laut "
            "Hersteller ca. 6–8 Stunden Wiedergabe."})


def drohne_m22():
    """26 · Titel versprach «6K-Kamera» für alle 6 Varianten (3 sind 4K); SEO/Text «45-Zoll-Bildschirm» (= 4.5 Zoll), «Bürstenmotor»
    neben «bürstenlos», «Ladecable», «für Jung und Alt» neben «ab 15 Jahren». Lieferumfang = CJ-Packliste + Variantenbilder (Akkus)."""
    p = start("m22-fernbedienung-mit-45-zoll-bildschirm-und-b-608100")
    t = "M22 Drohne mit 4K- oder 6K-Kamera und bürstenlosem Motor, Fernbedienung wahlweise mit 4.5-Zoll-Bildschirm"
    b = ersetze(p["descriptionHtml"], [
        ("<p>Die M22-Fernbedienung mit 45-Zoll-Bildschirm und bürstenlosem UAV ist ein technisches Highlight für Jung und Alt. Sie eignet "
         "sich perfekt für Luftaufnahmen und bietet eine Vielzahl von Versionen an 4K und 6K mit oder ohne Bildschirm.",
         "<p>Die Faltdrohne M22 mit bürstenlosem Motor ist für Luftaufnahmen gedacht. Es gibt sie als 4K-Version mit normaler "
         "Fernbedienung oder als 6K-Version mit einer Fernbedienung mit 4.5-Zoll-Bildschirm, jeweils mit 1, 2 oder 3 Akkus."),
        ("<li>Bürstenmotor für optimale Leistung und Langlebigkeit</li>", "<li>Bürstenloser Motor</li>"),
        ("<li>Optische Flow-Hoverfunktion für stabile Flugbewegungen</li>", "<li>Schwebefunktion mit optischem Positionssensor (Optical Flow)</li>"),
        ("<li>Masse unter 30 cm für einfache Handhabung</li>", "<li>Grösse laut Lieferant unter 30 cm</li>"),
        ("<li>Enthält Fernbedienung, Ladecable, Ersatzrotoren und Zubehör</li>",
         "<li>Lieferumfang laut Lieferant: Drohne, Fernbedienung, Aufbewahrungstasche, 1–3 Akkus (je nach Variante), 4 Ersatzpropeller, "
         "Ladekabel, Schraubendreher, Anleitung</li>"),
        ("ca. 570 g – 610 g (je nach Variante)",
         "ca. 570 g – 610 g (Versandangabe je nach Variante; das Fluggewicht der Drohne allein nennt der Lieferant nicht)"),
        ("<strong>Stromversorgung:</strong> Batterie/Akku</li>", "<strong>Stromversorgung:</strong> Akku (wechselbar)</li>"),
    ], p["handle"])
    produkt(p, title=t, descriptionHtml=b, seo={"title": "M22 Drohne 4K oder 6K, bürstenloser Motor | LuxeStyle CH", "description":
            "Faltdrohne M22 mit bürstenlosem Motor, Optical-Flow-Schwebefunktion und Hinderniserkennung: 4K mit normaler Fernbedienung "
            "oder 6K mit 4.5-Zoll-Bildschirm-Fernbedienung, 1 bis 3 Akkus."})


def hamster():
    """27 · Stichpunkte waren CJ-Rohtext («Tier-Modellierung», «Verpackt in PVC-Plastikbeutel», «Füllmaterial: Schwamm»).
    Variantenbilder: Braun = Piratenumhang + Hut, Grau = Ringelshirt + Mütze; Unterseite: Fach mit Schraube."""
    p = start("sprechender-hamster-65e878")
    b = ersetze(p["descriptionHtml"], [
        ("<li>Tier-Modellierung</li>\n<li>Verpackt in PVC-Plastikbeutel</li>\n<li>Füllmaterial: Schwamm</li>",
         "<li>Wiederholt Gesprochenes mit hoher, verstellter Stimme</li>\n<li>Weicher Plüsch, Füllung aus Schaumstoff</li>\n"
         "<li>Laut Produktbildern: Braun mit Piratenumhang und Hut, Grau mit Ringelshirt und Mütze</li>\n"
         "<li>Batteriefach mit Schraube an der Unterseite; ob Batterien beiliegen, gibt der Lieferant nicht an</li>"),
    ], p["handle"])
    produkt(p, descriptionHtml=b, seo={"title": p["seo"]["title"], "description":
            "Sprechender Plüsch-Hamster, der wiederholt, was du sagst – mit hoher, lustiger Stimme. Braun als Pirat oder Grau mit Ringelshirt."})


def katzenhaengematte():
    """28 · «Liegefläche 43 × 30 cm» gilt nur für S (CJ: M = 52 × 30 cm). Variantenbilder: «Samt» und «Flausch» sind beide die
    Bommel-Ausführung (CJ «Pom-pom style»), «Katzenpfote» = Pfoten-Anhänger."""
    p = start("faltbare-katzenhangematte-mit-saugnapfen-639500")
    b = ersetze(p["descriptionHtml"], [("Die Liegefläche ist 43 × 30 cm gross.",
                                        "Die Liegefläche misst in Grösse S 43 × 30 cm, in Grösse M 52 × 30 cm.")], p["handle"])
    optionswerte(p, "Ausführung", {"Hellblau Basis": "Hellblau schlicht", "Hellblau Katzenpfote": "Hellblau mit Pfoten",
                                   "Hellblau Samt": "Hellblau mit Bommeln", "Milchgelb Basis": "Milchgelb schlicht",
                                   "Milchgelb Katzenpfote": "Milchgelb mit Pfoten", "Milchgelb Flausch": "Milchgelb mit Bommeln"})
    produkt(p, descriptionHtml=b)
    _, fr = fr_lesen(p["id"])
    frb = ersetze(fr["body_html"]["value"], [("La surface de couchage mesure 43 × 30 cm.",
                                              "La surface de couchage mesure 43 × 30 cm en taille S et 52 × 30 cm en taille M.")], "FR katze")
    fr_setzen(p["id"], {"body_html": frb})


def winterset():
    """30 · Bilder zeigen an allen drei Teilen flauschigen Plüschbesatz, der Text nannte nur Strick; Lieferantenbild: «The colors of the
    three products are slightly different». SEO-Titel fehlte."""
    p = start("3-teiliges-winterset-handschuhe-mutze-schal-621800")
    b = ersetze(p["descriptionHtml"], [
        ("<li>Komplettset mit Handschuhen, Mütze und Schal</li>",
         "<li>Komplettset mit Handschuhen, Mütze und Schal</li>\n<li>Alle drei Teile mit flauschigem Plüschbesatz (laut Produktbildern)</li>\n"
         "<li>Die drei Teile können im Farbton leicht voneinander abweichen (Hinweis des Lieferanten)</li>"),
    ], p["handle"])
    produkt(p, descriptionHtml=b, seo={"title": "3-teiliges Winterset: Handschuhe, Mütze, Schal | LuxeStyle CH",
                                        "description": p["seo"]["description"]})


SNEAKER_TAB = ('<div class="ls-masstabelle"><h4>📏 Grösse nach Fusslänge (mm, laut Hersteller)</h4>'
               '<table><thead><tr><th>EU-Grösse</th><th>Fusslänge</th></tr></thead><tbody>'
               '<tr><td>38</td><td>240</td></tr><tr><td>39</td><td>245</td></tr><tr><td>40</td><td>250</td></tr>'
               '<tr><td>41</td><td>255</td></tr><tr><td>42</td><td>260</td></tr><tr><td>43</td><td>265</td></tr></tbody></table>'
               '<p>Für Grösse 37 nennt der Hersteller keine Fusslänge. Laut Hersteller fällt der Schuh normal aus: Wer bei Sportschuhen 41 '
               'trägt, wählt 40; bei breiten Füssen eine Grösse grösser.</p></div><!--/ls-masstabelle-->')


def sneaker():
    """32 · CJ-Variantenname «Increased By 8CM», Lieferantenbild «Invisible internal height increase 6CM», Seitenskala «6–8 cm» →
    «6–8 cm laut Lieferant». Grössentabelle aus dem Lieferantenbild (38–43). FR war veraltet und falsch («semelle plateforme»)."""
    p = start("herren-sneaker-mit-8-cm-plateausohle-610100")
    t = "Herren Sneaker mit versteckter Erhöhung (6–8 cm)"
    b = ersetze(p["descriptionHtml"], [
        ("mit einer versteckten Erhöhung von 8 cm, die als Einlage im Inneren sitzt.",
         "mit einer versteckten Erhöhung, die als Einlage im Inneren sitzt. Die Höhe gibt der Lieferant mit 6–8 cm an."),
        ("beide Ausführungen haben die Erhöhung von 8 cm.", "beide Ausführungen haben dieselbe Erhöhung."),
        ("<li>Erhöhung: 8 cm, versteckt im Inneren</li>", "<li>Erhöhung: 6–8 cm laut Lieferant, versteckt im Inneren</li>"),
        ("<strong>Masse:</strong> 37,38,39,40,41,42,43</li>", "<strong>Grössen:</strong> EU 37–43</li>"),
        ('<div class="ls-produktdetails">', SNEAKER_TAB + "\n" + '<div class="ls-produktdetails">'),
    ], p["handle"])
    optionswerte(p, "Farbe", {"Weiss erhöht 8 cm": "Weiss", "Schwarz erhöht 8 cm": "Schwarz"})
    produkt(p, title=t, descriptionHtml=b, seo={"title": f"{t} | LuxeStyle CH", "description":
            "Herren-Sneaker aus echtem Leder mit versteckter Innenerhöhung (6–8 cm laut Lieferant), Mesh-Futter und Gummisohle. Weiss oder Schwarz, EU 37–43."})
    fr_body = ("<p>Cette basket basse pour homme cache une rehausse intérieure sous forme de semelle ; le fournisseur indique une hauteur de 6 à 8 cm. "
               "Vue de l'extérieur, elle ressemble à une chaussure de loisir ordinaire à lacets.</p>"
               "<h4>Matière et construction</h4><p>Tige en cuir véritable, doublure en mesh, semelle en caoutchouc, talon plat ; la rehausse vient "
               "de la semelle intérieure. Style board shoe, coutures décoratives et détails contrastés.</p>"
               "<h4>Couleur et taille</h4><p>Blanc ou noir, tailles EU 37 à 43. Livré : une paire.</p>"
               '<div class="ls-masstabelle"><h4>📏 Taille selon la longueur du pied (mm, selon le fabricant)</h4>'
               "<table><thead><tr><th>Taille EU</th><th>Longueur du pied</th></tr></thead><tbody>"
               "<tr><td>38</td><td>240</td></tr><tr><td>39</td><td>245</td></tr><tr><td>40</td><td>250</td></tr>"
               "<tr><td>41</td><td>255</td></tr><tr><td>42</td><td>260</td></tr><tr><td>43</td><td>265</td></tr></tbody></table>"
               "<p>Pas de longueur indiquée pour la taille 37. Selon le fabricant, la chaussure taille normalement : si vous portez du 41 en "
               "baskets, choisissez le 40 ; pieds larges : une taille au-dessus.</p></div>"
               '<div class="ls-produktdetails"><h4>Détails du produit</h4><ul><li><strong>Matière :</strong> cuir</li>'
               "<li><strong>Poids :</strong> env. 780 g – 900 g (selon la variante)</li><li><strong>Tailles :</strong> EU 37–43</li></ul></div>"
               '<div style="background:#f7faf7;border:1px solid #d9e7d9;border-radius:10px;padding:11px 14px;margin:12px 0;font-size:14px;line-height:1.5;">'
               "<strong>🛡️ Achetez sans souci :</strong> ✅ Informations vérifiées · 🚚 Livraison 10–20 jours ouvrables · 🔄 30 jours de retour · "
               "🇨🇭 Boutique suisse · 💳 TWINT, Carte &amp; Klarna.</div>")
    fr_setzen(p["id"], {"title": "Baskets pour hommes avec rehausse cachée (6–8 cm)", "body_html": fr_body,
                        "meta_title": "Baskets pour hommes avec rehausse cachée (6–8 cm) | LuxeStyle CH",
                        "meta_description": "Baskets homme en cuir véritable avec rehausse intérieure cachée (6–8 cm selon le fournisseur), doublure mesh, semelle caoutchouc. Blanc ou noir, EU 37–43."})


ALLE = [automatik, chrono_megir, sport_chrono, quadratisch, executive, kalender_edelstahl, mp3, taschenuhr, sechs_zeiger, drohne_m22,
        hamster, katzenhaengematte, holzuhr, winterset, mondphase, sneaker]

if __name__ == "__main__":
    print("SCHREIBEN" if SCHREIBEN else "TROCKENLAUF")
    nur = [a for a in sys.argv[1:] if not a.startswith("--")]
    for f in ALLE:
        if not nur or f.__name__ in nur:
            f()
