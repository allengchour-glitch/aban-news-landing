#!/usr/bin/env python3
"""Uhren-Seiten 16.12.2026 (HYPD Hebel 3): die 7 Uhren mit den meisten Shopping-Klicks und 0 Warenkörben.

Ziel: Ein Shopping-Besucher sieht in den ersten Sekunden, was die Uhr ist, zwei belegte Kaufgründe, Lieferzeit und Rückgabe,
und direkt darunter den Faktenblock. Jede Angabe stammt aus dem CJ-Datenblatt (Zusatzkonto 2, 16.12.) oder ist auf den
Produktbildern sichtbar (Datumsfenster, Wochentag, Glasboden). Entfernt wurden unbelegte Aussagen (Gangreserve 40 h,
Faltschliesse, «hohe Kratzfestigkeit», «garantieren Langlebigkeit»). Wassersätze = automation/uhren_wasser_beleg.satz_de/fr.

Aufruf:
  python3 automation/uhren_seiten_1612.py            # Trockenlauf: zeigt neue Texte und Alt-Texte
  python3 automation/uhren_seiten_1612.py --scharf   # Sicherung dropship/_uhren_seiten_vor_1612.jsonl, schreiben, zurücklesen
  python3 automation/uhren_seiten_1612.py --zurueck [--scharf]  # ohne --scharf nur Vorschau; Beschreibung, Alt-Texte und FR aus der Sicherung zurück
Preise, Titel, Varianten, Bilder-Reihenfolge und Google-Kanal bleiben unberührt.
"""
import json, os, re, sys, time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from kaufwille_zeile import gql  # noqa: E402
from uhren_wasser_beleg import satz_de, satz_fr, MARKE as WASSER_MARKE  # noqa: E402

REPO = os.path.dirname(HIER)
SICHERUNG = os.path.join(REPO, "dropship", "_uhren_seiten_vor_1612.jsonl")
MARKE = "<!-- lx-uhrseite-1612 -->"
LIEFER = "Lieferung in 10–20 Werktagen aus dem Lieferantenlager in China, 30 Tage Rückgabe."
KEIN_WASSER = {"art": "keine"}


def block(rows):
    li = "".join(f"<li><strong>{k}:</strong> {v.replace('<', '&lt;')}</li>" for k, v in rows)
    return f'<div class="ls-produktdetails"><!--ls-feed-details--><h4>Produktdetails</h4><ul>{li}</ul></div>'


def liste(punkte):
    return "<h3>Das zeichnet es aus</h3><ul>" + "".join(f"<li>{p}</li>" for p in punkte) + "</ul>"


# handle → Inhalt. rows = Faktenblock (Reihenfolge wie cj_specs UHR_REIHE), wasser = Zustand für satz_de, alt = Alt-Text je Medium (Reihenfolge = media).
SEITEN = {
    "herren-quarz-armbanduhr-quadratisch-996672": dict(
        intro="<strong>Rechteckige Herren-Quarzuhr mit Lederarmband</strong> – ein markantes Gehäuse (43.5 mm) mit Zifferblatt in "
              "Skelett-Optik, das im Büro wie am Wochenende auffällt. Das Quarzwerk läuft mit Batterie, du musst nichts aufziehen.",
        rows=[("Gehäusedurchmesser", "43.5 mm"), ("Dicke", "15.5 mm"), ("Gehäusematerial", "Edelstahl (Herstellerangabe)"),
              ("Armbandmaterial", "Leder (Herstellerangabe)"), ("Uhrwerk", "Quarz"), ("Zifferblattform", "rechteckig"),
              ("Gewicht", "ca. 87 g"), ("Stromversorgung", "Batterie"), ("Lieferumfang", "1 × Uhr")],
        wasser=KEIN_WASSER,
        punkte=["Ausführungen: <strong>Blau</strong> (silbernes Gehäuse, blaues Zifferblatt, blaues Armband), <strong>Weiss</strong> "
                "(silbernes Gehäuse, weisses Zifferblatt, braunes Armband), <strong>Schwarz</strong> (roségoldenes Gehäuse, schwarzes "
                "Zifferblatt, schwarzes Armband)",
                "Zifferblatt in Skelett-Optik mit zwei kleinen Zifferblättern",
                "Spiral-Krone zum Einstellen der Uhrzeit",
                "Ein Bild zeigt ein roségoldenes Gehäuse mit weissem Zifferblatt – diese Ausführung bieten wir nicht an"],
        alt=["Herren-Quarzuhr rechteckig, Ausführung Schwarz (roségoldenes Gehäuse) auf Zahnrädern",
             "Rechteckige Quarzuhr mit roségoldenem Gehäuse und weissem Zifferblatt (diese Ausführung ist nicht bestellbar)",
             "Herren-Quarzuhr rechteckig, Ausführung Schwarz: roségoldenes Gehäuse, schwarzes Zifferblatt, schwarzes Lederarmband",
             "Herren-Quarzuhr rechteckig, Ausführung Weiss: silbernes Gehäuse, weisses Zifferblatt, braunes Lederarmband",
             "Herren-Quarzuhr rechteckig, Ausführung Schwarz, Nahaufnahme von Zifferblatt und Krone",
             "Herren-Quarzuhr rechteckig, Ausführung Schwarz, schräge Ansicht",
             "Rechteckige Quarzuhr am Handgelenk, Ausführung Schwarz",
             "Herren-Quarzuhr rechteckig, Ausführung Blau: silbernes Gehäuse, blaues Zifferblatt, blaues Lederarmband"]),

    "herren-uhr-mit-automatikwerk-614000": dict(
        intro="<strong>Herren-Automatikuhr mit Gliederarmband aus Edelstahl</strong> – sie läuft ohne Batterie und zieht sich beim "
              "Tragen selbst auf. Dazu Datumsfenster und gehärtetes Mineralglas, in vier Farben von Goldweiss bis Silberweiss.",
        rows=[("Armbandmaterial", "Edelstahl"), ("Gehäuseboden", "Edelstahl"), ("Material", "Metall"), ("Uhrglas", "Mineralglas (gehärtet)"),
              ("Uhrwerk", "Automatik (mechanisch)"), ("Anzeige", "Analog (Zeiger) mit Datumsfenster"),
              ("Wasserdichtigkeit", "30 m (nur spritzwassergeschützt, nicht zum Schwimmen)"), ("Gewicht", "ca. 160 g"),
              ("Lieferumfang", "1 × Uhr")],
        wasser={"art": "wert", "m": 30},
        punkte=["Ausführungen: Goldweiss, Goldschwarz und Goldblau (goldene Lünette, Armband zweifarbig Silber/Gold) sowie Silberweiss "
                "(ganz in Silber)",
                "Automatikwerk: kein Batteriewechsel. Liegt die Uhr länger, bleibt sie stehen – dann kurz bewegen und die Zeit neu stellen",
                "Datumsfenster bei 3 Uhr",
                "Gehärtetes Mineralglas, Gliederarmband und Gehäuseboden aus Edelstahl",
                "Den Gehäusedurchmesser nennt der Hersteller nicht"],
        alt=["Herren-Automatikuhr, Ausführung Goldschwarz: schwarzes Zifferblatt, goldene Lünette, zweifarbiges Edelstahlarmband",
             "Herren-Automatikuhr, Ausführung Goldblau: blaues Zifferblatt, goldene Lünette, zweifarbiges Edelstahlarmband",
             "Herren-Automatikuhr, Ausführung Silberweiss: weisses Zifferblatt, silbernes Gehäuse und Armband",
             "Herren-Automatikuhr, Ausführung Goldweiss, Nahaufnahme mit Datumsfenster",
             "Herren-Automatikuhr, Ausführung Goldweiss, am Handgelenk",
             "Herren-Automatikuhr, Ausführung Goldweiss: weisses Zifferblatt, goldene Lünette, zweifarbiges Edelstahlarmband",
             "Herren-Automatikuhr, Ausführung Goldweiss, schräge Ansicht",
             "Herren-Automatikuhr, Ausführung Goldschwarz, Frontansicht"]),

    "herren-quarzuhr-mit-chronograph-und-kalender-712256": dict(
        intro="<strong>Sportliche Herren-Quarzuhr mit Chronograph</strong> – die Stoppfunktion bedienst du über die Drücker «Start» "
              "und «Reset», dazu Datumsanzeige und Leuchtzeiger. Gehäuse 47 mm, bequemes Silikonarmband 26 mm breit.",
        rows=[("Gehäusedurchmesser", "47 mm"), ("Armbandbreite", "26 mm"), ("Armbandlänge", "225 mm"),
              ("Gehäusematerial", "Metall-Legierung"), ("Armbandmaterial", "Silikon"), ("Schliessenmaterial", "Edelstahl"),
              ("Uhrwerk", "Quarz"), ("Anzeige", "Analog (Zeiger)"), ("Zifferblattform", "rund"),
              ("Wasserdichtigkeit", "30 m (nur spritzwassergeschützt, nicht zum Schwimmen)"), ("Gewicht", "ca. 110 g"),
              ("Stromversorgung", "Batterie"), ("Lieferumfang", "1 × Quarzuhr")],
        wasser={"art": "wert", "m": 30},
        punkte=["Chronograph (Stoppuhr) mit Drückern «Start» und «Reset»",
                "Datumsanzeige und Leuchtzeiger für die Ablesbarkeit im Dunkeln",
                "Gehäuse 47 mm × 14 mm aus Metall-Legierung",
                "Silikonarmband mit Dornschliesse aus Edelstahl",
                "Ausführungen: Schwarz-Gelb, Silber-Schwarz, Roségold-Blau"],
        alt=["Herren-Chronograph, Ausführung Silber-Schwarz: schwarzes Zifferblatt mit roten Akzenten, schwarzes Silikonarmband",
             "Herren-Chronograph, Ausführung Schwarz-Gelb: schwarzes Gehäuse, gelbe Akzente, schwarzes Silikonarmband",
             "Herren-Chronograph, Ausführung Roségold-Blau: blaues Zifferblatt, blaues Silikonarmband",
             "Herren-Chronograph, Ausführung Roségold-Blau, Frontansicht",
             "Herren-Chronograph, Ausführung Silber-Schwarz, seitliche Ansicht mit Drückern",
             "Herren-Chronograph, Ausführung Roségold-Blau, seitliche Ansicht mit Drückern",
             "Herren-Chronograph, Ausführung Schwarz-Gelb, Frontansicht",
             "Herren-Chronograph, Ausführung Silber-Schwarz, Frontansicht",
             "Herren-Chronograph, Ausführung Schwarz-Gelb mit Start- und Reset-Drücker",
             "Herren-Chronograph, Ausführung Roségold-Blau mit Start- und Reset-Drücker"]),

    "multifunktionale-sport-chronograph-uhr-693120": dict(
        intro="<strong>Grosse Herren-Quarzuhr mit Chronograph im Military-Look</strong> – 53-mm-Gehäuse mit Hilfszifferblättern und "
              "Datumsanzeige, gehärtetes Mineralglas und Lederarmband mit Dornschliesse. Sie fällt gross aus und passt eher zu "
              "kräftigen Handgelenken.",
        rows=[("Gehäusedurchmesser", "53 mm"), ("Dicke", "12.5 mm"), ("Armbandmaterial", "Leder (Herstellerangabe)"), ("Material", "Metall"),
              ("Uhrglas", "Mineralglas (gehärtet)"), ("Uhrwerk", "Quarz"), ("Gewicht", "ca. 75 g"), ("Stromversorgung", "Batterie"),
              ("Lieferumfang", "1 × Quarzuhr")],
        wasser=KEIN_WASSER,
        punkte=["Ausführungen: schwarzes Gehäuse mit hellbraunem Lederarmband oder silbernes Gehäuse mit grauem Lederarmband",
                "Chronograph und Datumsanzeige, Quarzwerk mit Batterie",
                "Gehärtetes Mineralglas",
                "Dornschliesse, Gewicht nur ca. 75 g"],
        alt=["Sport-Chronograph, schwarzes Gehäuse mit hellbraunem Lederarmband",
             "Sport-Chronograph, Rückseite mit Dornschliesse, hellbraunes Lederarmband",
             "Sport-Chronograph, silbernes Gehäuse mit grauem Lederarmband, schräge Ansicht",
             "Sport-Chronograph, silbernes Gehäuse mit grauem Lederarmband",
             "Sport-Chronograph, schwarzes Gehäuse mit hellbraunem Lederarmband, Detailansichten",
             "Sport-Chronograph am Handgelenk"]),

    "herrenuhr-executive-business-quarz": dict(
        intro="<strong>Flache Herren-Business-Uhr mit Quarzwerk</strong> – das Gehäuse ist nur 9 mm dünn (49.5 mm Durchmesser) und "
              "passt unter den Hemdsärmel, mit Wochentagsanzeige und in sechs Farben.",
        liefer="Versand aus China, 30 Tage Rückgabe.",
        rows=None,  # vorhandener Block bleibt (stimmt mit CJ überein)
        wasser={"art": "nein"},
        punkte=["Flaches Gehäuse: 9 mm dick, 49.5 mm Durchmesser, Armbandbreite 22 mm",
                "Wochentagsanzeige im Fenster",
                "Quarzwerk mit Batterie",
                "Sechs Ausführungen: Schwarz, Blau, Silberschwarz, Blau-Weiss, Gold, Braun",
                "Die Box auf den Bildern steht nicht auf der Packliste des Herstellers – geliefert wird die Uhr"],
        alt=["Herrenuhr «Executive», Ausführung Blau, Nahaufnahme mit Wochentagsanzeige",
             "Herrenuhr «Executive», Ausführung Schwarz: schwarzes Gehäuse und Zifferblatt, schwarzes Armband",
             "Herrenuhr «Executive», Ausführung Blau: blaues Zifferblatt, braunes Armband",
             "Herrenuhr «Executive», Ausführung Silberschwarz: silbernes Gehäuse, schwarzes Zifferblatt",
             "Herrenuhr «Executive», Ausführung Blau-Weiss: weisses Zifferblatt, blaues Armband",
             "Herrenuhr «Executive», Ausführung Gold: roségoldenes Gehäuse, schwarzes Zifferblatt",
             "Herrenuhr «Executive», Ausführung Braun: roségoldenes Gehäuse, weisses Zifferblatt, braunes Armband",
             "Herrenuhr «Executive», Ausführung Schwarz"]),

    "edle-quarzuhr-aus-edelstahl-eca88d": dict(
        intro="<strong>Auffällige Herren-Quarzuhr mit sechs Zeigern</strong> – farbiges Zifferblatt mit drei kleinen Zifferblättern, "
              "dazu ein Gliederarmband aus Edelstahl (140–230 mm lang). Das Gehäuse ist 52 mm breit und fällt gross aus.",
        rows=[("Gehäusebreite", "52 mm"), ("Dicke", "11 mm"), ("Armbandbreite", "22 mm"), ("Armbandlänge", "140-230 mm"),
              ("Gehäusematerial", "Metall-Legierung"), ("Armbandmaterial", "Edelstahl"), ("Uhrwerk", "Quarz"), ("Gewicht", "ca. 85 g"),
              ("Stromversorgung", "Batterie"), ("Lieferumfang", "1 × Quarzuhr")],
        wasser=KEIN_WASSER,
        punkte=["Ausführungen: Silber-Gold mit rotem Zifferblatt, Blau-Gold mit blauem Zifferblatt, Schwarz",
                "Gehäuse aus Metall-Legierung mit Vakuumbeschichtung (Herstellerangabe), 52 mm breit, 11 mm dick",
                "Gliederarmband aus Edelstahl, 22 mm breit, 140–230 mm lang",
                "Quarzwerk mit Batterie"],
        alt=["Quarzuhr mit sechs Zeigern, Ausführung Schwarz",
             "Quarzuhr mit sechs Zeigern, Ausführung Blau-Gold mit blauem Zifferblatt",
             "Quarzuhr mit sechs Zeigern, Ausführung Schwarz, Nahaufnahme des Zifferblatts",
             "Quarzuhr mit sechs Zeigern, Ausführung Silber-Gold mit rotem Zifferblatt, Nahaufnahme",
             "Quarzuhr mit sechs Zeigern, Ausführung Silber-Gold mit rotem Zifferblatt und Edelstahlarmband",
             "Quarzuhr mit sechs Zeigern, Ausführung Blau-Gold mit blauem Edelstahlarmband",
             "Quarzuhr mit sechs Zeigern, Ausführung Schwarz mit schwarzem Edelstahlarmband"]),

    "mahagoni-automatik-taschenuhr-633300": dict(
        intro="<strong>Mechanische Taschenuhr mit Holzgehäuse</strong> – rotbraunes Holz (Mahagoni laut Hersteller), ein Fenster im "
              "Zifferblatt und ein Glasboden, durch den du das Werk arbeiten siehst. Sie läuft ohne Batterie.",
        rows=[("Dicke", "12 mm"), ("Material", "Holz (Gehäuse), Metall"), ("Uhrwerk", "Automatik (mechanisch)"), ("Gewicht", "ca. 80 g"),
              ("Lieferumfang", "1 × Taschenuhr (eine Kette steht nicht auf der Packliste)")],
        wasser=KEIN_WASSER,
        punkte=["Ausführungen: Kupfer mit hellem Zifferblatt, Kupfer mit schwarzem Zifferblatt, Gold mit Zifferblatt in Holzoptik",
                "Werk vorne durch das Zifferblatt und hinten durch den Glasboden sichtbar",
                "Mechanisches Werk mit Automatikaufzug (Herstellerangabe), keine Batterie",
                "Gehäusedicke 12 mm; den Durchmesser nennt der Hersteller nicht",
                "Einige Bilder zeigen die Uhr an einer Kette. Die Kette steht nicht auf der Packliste des Herstellers"],
        alt=["Taschenuhr mit Holzgehäuse, Kupfer mit schwarzem Zifferblatt, an einer Kette",
             "Taschenuhr mit Holzgehäuse, Kupfer mit hellem Zifferblatt, an einer Kette",
             "Taschenuhr mit Holzgehäuse, Kupfer mit hellem Zifferblatt",
             "Taschenuhr mit Holzgehäuse, Gold mit Zifferblatt in Holzoptik",
             "Taschenuhr mit Holzgehäuse, Kupfer mit schwarzem Zifferblatt",
             "Taschenuhr mit Holzgehäuse, Kupfer mit hellem Zifferblatt, Frontansicht",
             "Taschenuhr, Rückseite mit Glasboden: das mechanische Werk ist sichtbar",
             "Taschenuhr mit Holzgehäuse, Kupfer mit schwarzem Zifferblatt, Frontansicht"]),
}

# Executive hat eine FR-Übersetzung (einzige der 7): wird mitgezogen.
FR_EXECUTIVE_INTRO = ("<strong>Montre business plate pour homme, mouvement à quartz</strong> – le boîtier ne fait que 9 mm d'épaisseur "
                      "(49,5 mm de diamètre) et se glisse sous la manche de chemise, avec affichage du jour de la semaine et en six couleurs. "
                      "Expédition depuis la Chine, 30 jours pour retourner.")
FR_EXECUTIVE_ROWS = [("Diamètre du boîtier", "49,5 mm"), ("Épaisseur", "9 mm"), ("Largeur du bracelet", "22 mm"), ("Matériau", "métal"),
                     ("Mouvement", "quartz"), ("Affichage", "analogique (aiguilles)"), ("Étanche", "non"), ("Poids", "env. 100 g"),
                     ("Alimentation", "pile"), ("Contenu", "1 × montre"),
                     ("Expédition", "🇨🇭 Suisse et Liechtenstein · livraison 10–20 jours ouvrables"),
                     ("Couleur", "Noir, Bleu, Argent-noir, Bleu-blanc, Or, Brun")]
FR_EXECUTIVE_PUNKTE = ["Boîtier plat : 9 mm d'épaisseur, 49,5 mm de diamètre, bracelet de 22 mm",
                       "Jour de la semaine affiché dans une fenêtre",
                       "Mouvement à quartz avec pile",
                       "Six versions : Noir, Bleu, Argent-noir, Bleu-blanc, Or, Brun",
                       "La boîte visible sur les photos ne figure pas sur la liste de colisage du fabricant – seule la montre est livrée"]


def lies(h):
    q = """query($h:String!){productByHandle(handle:$h){id title handle status descriptionHtml
      media(first:30){nodes{... on MediaImage{id alt}}}
      translations(locale:"fr"){key value outdated}}}"""
    return gql(q, {"h": h})["productByHandle"]


def rest_ab(html, h):
    """Alles ab dem Vertrauenskasten bzw. (Executive) ab <!--gdetails--> bleibt unverändert."""
    for anker in ('<div style="background:#f7faf7', "<!--gdetails-->"):
        i = html.find(anker)
        if i >= 0:
            return html[i:]
    raise SystemExit(f"⛔ {h}: Anker für den unveränderten Schluss fehlt — nicht angefasst")


def neu_html(h, alt_html):
    s = SEITEN[h]
    if MARKE in alt_html:
        return None  # schon geschrieben
    kopf = "<!-- ls-var-v1 -->" if alt_html.startswith("<!-- ls-var-v1 -->") else ""
    liefer_p = ""
    m = re.match(r'\s*(<p class="ls-liefer"[\s\S]*?</p>)', alt_html)
    if m:
        liefer_p = m.group(1)
    intro = f"<p>{s['intro']} {s.get('liefer', LIEFER)}</p>"
    if s["rows"] is None:
        b = re.search(r'<div class="ls-produktdetails">[\s\S]*?</div>', alt_html)
        if not b:
            raise SystemExit(f"⛔ {h}: Faktenblock fehlt")
        fakten = b.group(0)
    else:
        fakten = block(s["rows"])
    wasser = f"{WASSER_MARKE}<p>{satz_de(s['wasser'])}</p>"
    rest = rest_ab(alt_html, h)
    if h == "herrenuhr-executive-business-quarz":
        rest = rest.replace('<p>👉 Passt dazu: <a href="/collections/premium-schmuck">💎 Premium Schmuck</a> · <a href="/collections/sub-ringe">💍 Ringe</a></p>',
                            '<p>👉 Passt dazu: <a href="/collections/uhren-auswahl">⌚ Weitere Uhren</a> · <a href="/collections/premium-schmuck">💎 Premium Schmuck</a></p>')
    return kopf + liefer_p + MARKE + intro + fakten + wasser + liste(s["punkte"]) + rest


def neu_fr_executive(fr_alt):
    m = re.match(r'\s*(<p class="ls-liefer"[\s\S]*?</p>)', fr_alt or "")
    liefer = m.group(1).replace("Livraison uniquement en Suisse", "Livraison uniquement en Suisse et au Liechtenstein") if m else ""
    li = "".join(f"<li><strong>{k} :</strong> {v}</li>" for k, v in FR_EXECUTIVE_ROWS)
    fakten = f'<div class="ls-produktdetails"><!--ls-feed-details--><h4>Détails du produit</h4><ul>{li}</ul></div>'
    punkte = "<h3>Ce qui la distingue</h3><ul>" + "".join(f"<li>{p}</li>" for p in FR_EXECUTIVE_PUNKTE) + "</ul>"
    return (liefer + MARKE + f"<p>{FR_EXECUTIVE_INTRO}</p>" + fakten + f"{WASSER_MARKE}<p>{satz_fr({'art': 'nein'})}</p>" + punkte
            + '<p>👉 À assortir : <a href="/fr/collections/uhren-auswahl">⌚ Autres montres</a> · '
              '<a href="/fr/collections/premium-schmuck">💎 Bijoux premium</a></p>')


def pruefen(h, html):
    """Selbstprüfung des neuen Texts: keine unbelegten Aussagen, Faktenblock direkt nach dem Einleitungsabsatz, Lieferzeit + Rückgabe vorne."""
    fehler = []
    verboten = [r"40 Stunden", r"Faltschliesse", r"Kratzfestigkeit", r"garantier", r"hochwertig", r"wasserdicht bis", r"Leuchtzeiger" if "614000" in h else r"$^"]
    for v in verboten:
        if re.search(v, html, re.I):
            fehler.append(f"verbotene Aussage «{v}»")
    i_intro = html.find(MARKE)
    i_block = html.find('<div class="ls-produktdetails">')
    if not (0 <= i_intro < i_block) or html.find("</p>", i_intro) + 4 != i_block:
        fehler.append("Faktenblock steht nicht direkt unter dem Einleitungsabsatz")
    intro = html[i_intro:i_block]
    if "30 Tage Rückgabe" not in intro:
        fehler.append("Rückgabe fehlt im ersten Absatz")
    if h != "herrenuhr-executive-business-quarz" and "10–20 Werktagen" not in intro:
        fehler.append("Lieferzeit fehlt im ersten Absatz")
    if html.count('class="ls-produktdetails"') != 1:
        fehler.append("Faktenblock nicht genau einmal")
    if "ß" in html:
        fehler.append("ß im Text")
    return fehler


def plan():
    out = []
    for h in SEITEN:
        p = lies(h)
        alt_html = p["descriptionHtml"]
        neu = neu_html(h, alt_html)
        medien = p["media"]["nodes"]
        if len(medien) != len(SEITEN[h]["alt"]):
            raise SystemExit(f"⛔ {h}: {len(medien)} Medien, {len(SEITEN[h]['alt'])} Alt-Texte — Bilder geändert, nicht angefasst")
        fr = {t["key"]: t for t in p["translations"]}
        out.append(dict(p=p, neu=neu, fr=fr))
    return out


def schreiben(eintraege):
    with open(SICHERUNG, "a") as f:
        for e in eintraege:
            p = e["p"]
            f.write(json.dumps({"zeit": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "id": p["id"], "handle": p["handle"],
                                "descriptionHtml": p["descriptionHtml"], "alts": {m["id"]: m.get("alt") for m in p["media"]["nodes"]},
                                "fr": {k: v["value"] for k, v in e["fr"].items()}}, ensure_ascii=False) + "\n")
    print("Sicherung:", SICHERUNG)
    for e in eintraege:
        p, h = e["p"], e["p"]["handle"]
        if e["neu"]:
            r = gql("""mutation($i:ProductUpdateInput!){productUpdate(product:$i){product{id} userErrors{field message}}}""",
                    {"i": {"id": p["id"], "descriptionHtml": e["neu"]}})
            print(h, "Text", r["productUpdate"]["userErrors"] or "ok")
        files = [{"id": m["id"], "alt": a} for m, a in zip(p["media"]["nodes"], SEITEN[h]["alt"]) if m.get("alt") != a]
        if files:
            r = gql("""mutation($f:[FileUpdateInput!]!){fileUpdate(files:$f){files{id alt} userErrors{field message}}}""", {"f": files})
            print(h, "Alt", len(files), r["fileUpdate"]["userErrors"] or "ok")
        if "body_html" in e["fr"] and h == "herrenuhr-executive-business-quarz":
            tr = gql("""query($id:ID!){translatableResource(resourceId:$id){translatableContent{key digest}}}""", {"id": p["id"]})
            dig = {c["key"]: c["digest"] for c in tr["translatableResource"]["translatableContent"]}
            r = gql("""mutation($id:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$id,translations:$t){userErrors{field message}}}""",
                    {"id": p["id"], "t": [{"key": "body_html", "locale": "fr", "value": neu_fr_executive(e["fr"]["body_html"]["value"]),
                                           "translatableContentDigest": dig["body_html"]}]})
            print(h, "FR", r["translationsRegister"]["userErrors"] or "ok")


def zuruecklesen():
    ok = True
    for h in SEITEN:
        p = lies(h)
        html = p["descriptionHtml"]
        f = pruefen(h, html)
        alts = [m.get("alt") for m in p["media"]["nodes"]]
        if alts != SEITEN[h]["alt"]:
            f.append("Alt-Texte weichen ab")
        fr = {t["key"]: t for t in p["translations"]}
        if "body_html" in fr:
            if fr["body_html"]["outdated"]:
                f.append("FR body_html outdated")
            if MARKE not in fr["body_html"]["value"]:
                f.append("FR nicht neu")
        print(("✅" if not f else "⛔"), h, "; ".join(f))
        ok = ok and not f
    return ok


def zurueck(scharf=False):
    """Trockenlauf ohne --scharf (Prüfer 16.12.: vorher schrieb --zurueck sofort, ohne Vorschau)."""
    zeilen = [json.loads(z) for z in open(SICHERUNG)]
    erste = {}
    for z in zeilen:
        erste.setdefault(z["handle"], z)
    for h, z in erste.items():
        if not scharf:
            print(f"Trockenlauf zurück: {h} · Beschreibung {len(z['descriptionHtml'])} Zeichen · {len(z['alts'])} Alt-Texte · FR {'ja' if 'body_html' in z['fr'] else 'nein'}")
            continue
        gql("""mutation($i:ProductUpdateInput!){productUpdate(product:$i){userErrors{message}}}""", {"i": {"id": z["id"], "descriptionHtml": z["descriptionHtml"]}})
        gql("""mutation($f:[FileUpdateInput!]!){fileUpdate(files:$f){userErrors{message}}}""",
            {"f": [{"id": k, "alt": v or ""} for k, v in z["alts"].items()]})
        if "body_html" in z["fr"]:
            tr = gql("""query($id:ID!){translatableResource(resourceId:$id){translatableContent{key digest}}}""", {"id": z["id"]})
            dig = {c["key"]: c["digest"] for c in tr["translatableResource"]["translatableContent"]}
            gql("""mutation($id:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$id,translations:$t){userErrors{message}}}""",
                {"id": z["id"], "t": [{"key": "body_html", "locale": "fr", "value": z["fr"]["body_html"], "translatableContentDigest": dig["body_html"]}]})
        print("zurück:", h)


if __name__ == "__main__":
    if "--zurueck" in sys.argv:
        zurueck("--scharf" in sys.argv); sys.exit(0)
    if "--pruefen" in sys.argv:
        sys.exit(0 if zuruecklesen() else 1)
    eintraege = plan()
    fehler = False
    for e in eintraege:
        h = e["p"]["handle"]
        if e["neu"] is None:
            print("= schon neu:", h); continue
        f = pruefen(h, e["neu"])
        print(("✅" if not f else "⛔"), h, len(e["p"]["descriptionHtml"]), "→", len(e["neu"]), "; ".join(f))
        fehler = fehler or bool(f)
        if "--zeigen" in sys.argv:
            print(e["neu"][:1800], "\n")
    if fehler:
        raise SystemExit("⛔ Selbstprüfung fehlgeschlagen — nichts geschrieben")
    if "--scharf" in sys.argv:
        schreiben([e for e in eintraege])
        time.sleep(3)
        sys.exit(0 if zuruecklesen() else 1)
    print("Trockenlauf — nichts geschrieben (--scharf schreibt)")
