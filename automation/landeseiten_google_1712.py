#!/usr/bin/env python3
"""Landeseiten Google 17.12.2026: 8 Produktseiten mit 1–5 Google-Sitzungen (14 T) und 0 Warenkörben.

Muster wie automation/uhren_seiten_1612.py (dropship/UHREN-SEITEN-1612.md): erster Absatz = was es ist + 2 belegte Gründe
+ Lieferzeit (General profile, Lager CN → 10–20 Werktage) + Rückgabe; Faktenblock direkt darunter; nur Angaben aus dem
CJ-Datenblatt (Zusatzkonto 2, 17.12.) oder sichtbar auf den Produktbildern (Kontaktbogen gesichtet); Alt-Texte je Bild.
Dazu drei Variantenfehler: Smartwatch «216GB/464GB» (CJ «2 16GB / 4 64GB»), Drohne «Modell A–D» ohne Erklärung
(CJ: Anzahl Akkus), Tierpfoten «Pink Pink Pad». Titel, Preise, Bildreihenfolge, SEO (DE) und Google-Kanal bleiben.

Aufruf:
  python3 automation/landeseiten_google_1712.py            # Trockenlauf: Selbstprüfung, nichts geschrieben
  python3 automation/landeseiten_google_1712.py --zeigen   # dazu die neuen Texte
  python3 automation/landeseiten_google_1712.py --scharf   # schreiben (Sicherung dropship/_landeseiten_vor_1712.json muss existieren), zurücklesen
  python3 automation/landeseiten_google_1712.py --pruefen  # nur zurücklesen
  python3 automation/landeseiten_google_1712.py --zurueck [--scharf]  # ohne --scharf Vorschau; Text, Alt-Texte, Variantennamen, FR zurück
"""
import json, os, re, sys, time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from kaufwille_zeile import gql  # noqa: E402  (Eimer-Etikette über _nachlauf)
from uhren_wasser_beleg import satz_de, satz_fr, MARKE as WASSER_MARKE  # noqa: E402

REPO = os.path.dirname(HIER)
SICHERUNG = os.path.join(REPO, "dropship", "_landeseiten_vor_1712.json")
MARKE = "<!-- lx-landeseite-1712 -->"
LIEFER = "Lieferung in 10–20 Werktagen aus dem Lieferantenlager in China, 30 Tage Rückgabe."
KEIN_WASSER = {"art": "keine"}


def block(rows):
    li = "".join(f"<li><strong>{k}:</strong> {v.replace('<', '&lt;')}</li>" for k, v in rows)
    return f'<div class="ls-produktdetails"><!--ls-feed-details--><h4>Produktdetails</h4><ul>{li}</ul></div>'


def liste(punkte):
    return "<h3>Das zeichnet es aus</h3><ul>" + "".join(f"<li>{p}</li>" for p in punkte) + "</ul>"


SEITEN = {
    "flower-knows-unicorn-relief-puder-blush-203584": dict(
        intro="<strong>Gepresstes Puder-Rouge mit Relief-Prägung</strong> – das Einhorn-Motiv ist direkt in den Puder geprägt, "
              "die verzierte Dose hat einen Spiegel im Deckel. Fünf Farbtöne von hellem Perlton bis Pfirsich und Rosé, "
              "die Dose (72 × 60 × 21 mm) passt in jede Tasche.",
        liefer="Lieferung in 10–20 Werktagen aus dem Lieferantenlager in China. Rückgabe innert 30 Tagen, solange die Dose "
               "ungeöffnet ist (Kosmetik, aus Hygienegründen).",
        rows=[("Art", "gepresstes Puder-Rouge mit Relief-Prägung"), ("Farbtöne", "Schneeperle, Kirschblüte, Honigtee, Halbreifer Pfirsich, Frostrose"),
              ("Masse Dose", "72 × 60 × 21 mm"), ("Gewicht", "ca. 20 g"), ("Lieferumfang", "1 Puderdose")],
        punkte=["Fünf Farbtöne: Schneeperle (heller Perlton), Kirschblüte, Honigtee, Halbreifer Pfirsich und Frostrose",
                "Relief-Prägung im Puder und Spiegel im Deckel (auf den Bildern sichtbar)",
                "Die Gesichtsbilder zeigen je ein Beispiel, wie der Farbton auf der Wange wirkt",
                "Kosmetik: Eine geöffnete Dose können wir aus Hygienegründen nicht zurücknehmen"],
        alt=["Puder-Blush mit Relief-Prägung, fliederfarbener Farbton in geöffneter Dose mit Spiegel, daneben Wangen-Beispiel",
             "Drei Puder-Blush-Dosen mit Einhorn-Prägung auf Glas, Deko-Aufnahme",
             "Puder-Blush, hellrosa Farbton in geöffneter Dose, daneben Wangen-Beispiel",
             "Puder-Blush, Pfirsich-Farbton in geöffneter Dose, daneben Wangen-Beispiel",
             "Puder-Blush, korallroter Farbton in geöffneter Dose, daneben Wangen-Beispiel",
             "Puder-Blush, altrosa Farbton in geöffneter Dose, daneben Wangen-Beispiel",
             "Puder-Blush, rosa Farbton in geöffneter Dose, daneben Wangen-Beispiel"]),

    "armbanduhr-rettangolo-rechteckig-unisex": dict(
        intro="<strong>Rechteckige Quarzuhr für Damen und Herren mit Silikonarmband</strong> – das kantige Gehäuse mit "
              "Strahlen-Zifferblatt und Datumsfenster fällt auf, ist aber nur 10 mm flach und wiegt ca. 100 g. "
              "Sechs Kombinationen aus Armband und Gehäuse.",
        liefer="Versand aus China, 30 Tage Rückgabe.",   # Lieferkasten direkt darüber nennt 10–20 Werktage
        rows=[("Grösse", "46 mm (Herstellerangabe zum Zifferblatt)"), ("Dicke", "10 mm"), ("Gehäusematerial", "Metall-Legierung"),
              ("Armbandmaterial", "Silikon"), ("Uhrwerk", "Quarz"), ("Anzeige", "Analog (Zeiger) mit Datumsfenster"),
              ("Zifferblattform", "rechteckig"), ("Gewicht", "ca. 100 g"), ("Stromversorgung", "Batterie"), ("Lieferumfang", "1 × Uhr")],
        wasser=KEIN_WASSER,
        punkte=["Ausführungen: schwarzes Gehäuse mit schwarzem, braunem oder grünem Armband; silbernes Gehäuse mit schwarzem, "
                "grauem oder blauem Armband",
                "Datumsfenster rechts im Zifferblatt (auf allen Bildern sichtbar)",
                "Quarzwerk mit Batterie, du musst nichts aufziehen",
                "Die Box auf den Bildern steht nicht auf der Packliste des Herstellers – geliefert wird die Uhr"],
        alt=["Rechteckige Quarzuhr am Handgelenk: silbernes Gehäuse, blaues Zifferblatt, blaues Silikonarmband",
             "Rechteckige Quarzuhr, schwarzes Gehäuse und schwarzes Silikonarmband, daneben eine Box (nicht im Lieferumfang)",
             "Rechteckige Quarzuhr, schwarzes Gehäuse mit braunem Silikonarmband",
             "Rechteckige Quarzuhr, silbernes Gehäuse mit schwarzem Silikonarmband",
             "Rechteckige Quarzuhr, silbernes Gehäuse mit grauem Silikonarmband",
             "Rechteckige Quarzuhr, silbernes Gehäuse mit blauem Silikonarmband",
             "Rechteckige Quarzuhr, schwarzes Gehäuse mit grünem Silikonarmband",
             "Rechteckige Quarzuhr, schwarzes Gehäuse und schwarzes Armband, Frontansicht mit Datumsfenster",
             "Rechteckige Quarzuhr, schwarzes Gehäuse und schwarzes Armband vor blauem Hintergrund"],
        xsell=('<p>👉 Passt dazu: <a href="/collections/premium-schmuck">💎 Premium Schmuck</a> · <a href="/collections/sub-ringe">💍 Ringe</a></p>',
               '<p>👉 Passt dazu: <a href="/collections/uhren-auswahl">⌚ Weitere Uhren</a> · <a href="/collections/premium-schmuck">💎 Premium Schmuck</a></p>'),
        rest_ersatz=[('vertical-align:top;">Durchmesser</th>', 'vertical-align:top;">Grösse (Zifferblatt)</th>')]),

    "fitness-smart-armband-mit-schrittzahler-und-le-623600": dict(
        intro="<strong>Schlichtes Schrittzähler-Armband mit LED-Anzeige</strong> – es zeigt Uhrzeit und Datum, zählt Schritte "
              "und Kalorien und weckt dich lautlos per Vibration. Bedient wird es über eine Taste, die Laufzeit liegt laut "
              "Hersteller bei 21 Tagen oder mehr.",
        rows=[("Anzeige", "LED (Uhrzeit, Datum, Schritte, Kalorien)"), ("Wecker", "Vibration (lautlos)"), ("Bedienung", "über eine Taste"),
              ("Laufzeit", "21 Tage oder mehr (Herstellerangabe)"), ("Gesamtlänge", "22.5 cm (Bild 3)"), ("Dicke", "0.8 cm (Bild 3)"),
              ("Verschluss", "Doppelschnalle, verstellbar"), ("Gewicht", "ca. 15 g"), ("Lieferumfang", "1 × Armband")],
        wasser_satz="Wasserschutz: Der Hersteller nennt das Armband wasserdicht, gibt aber keinen Prüfwert (IP oder ATM) an. "
                    "Leg es deshalb vor dem Duschen, Baden oder Schwimmen ab.",
        punkte=["Sechs Farben: Blau, Schwarz, Weiss, Pink, Violett und Grün",
                "Funktionen laut Hersteller-Bild: Uhrzeit/Datum, Schrittzähler, Kalorien, stiller Vibrationswecker",
                "Der Hersteller nennt es für Kinder; mit 22.5 cm Gesamtlänge und Doppelschnalle ist es verstellbar"],
        verboten_extra=[r"Studenten", r"Batterie/Akku"],
        alt=["Schrittzähler-Armband in Pink mit LED-Zeitanzeige",
             "Schrittzähler-Armband am Handgelenk, Funktionen: Uhrzeit, Datum, Schritte, Kalorien, stiller Wecker",
             "Schrittzähler-Armband in Blau mit Massangaben: Gesamtlänge 22.5 cm, Dicke 0.8 cm, Doppelschnalle",
             "Werbebild: Schrittzähler-Armband in Grün am Handgelenk, Bedienung über eine Taste",
             "Schrittzähler-Armband in Schwarz mit LED-Zeitanzeige",
             "Schrittzähler-Armband in Grün mit LED-Zeitanzeige",
             "Schrittzähler-Armband in Weiss mit LED-Zeitanzeige",
             "Schrittzähler-Armband in Violett mit LED-Zeitanzeige",
             "Schrittzähler-Armband in Blau mit LED-Zeitanzeige",
             "Schrittzähler-Armband in Schwarz, schräge Ansicht",
             "Schrittzähler-Armband in Weiss, schräge Ansicht",
             "Schrittzähler-Armband in Pink, schräge Ansicht",
             "Schrittzähler-Armband in Violett, schräge Ansicht",
             "Schrittzähler-Armband in Grün, schräge Ansicht"]),

    "wasserdichte-smartwatch-mit-hd-dual-kamera-650100": dict(
        intro="<strong>Smartwatch mit zwei Kameras und IPS-Touchdisplay</strong> – du machst Fotos direkt vom Handgelenk und "
              "hast Schrittzähler, Blutsauerstoff-Messung und Erinnerungen dabei. Wahlweise mit 16 GB oder 64 GB Speicher, "
              "in Schwarz oder Rot.",
        rows=[("Display", "IPS, Bedienung per Touch und Tasten"), ("Kamera", "zwei Kameras (Foto)"), ("Speicher", "16 GB oder 64 GB (je nach Ausführung)"),
              ("Funktionen", "Schrittzähler, Blutsauerstoff, Erinnerungen, Fotos"), ("Akkulaufzeit", "unter 7 Tagen (Herstellerangabe)"),
              ("Material", "Metall"), ("Gewicht", "ca. 300 g (Herstellerangabe)"), ("Lieferumfang", "Uhr, Ladekabel, Anleitung")],
        wasser={"art": "ja"},
        punkte=["Ausführungen: Schwarz oder Rot, je mit 16 GB oder 64 GB Speicher",
                "Zwei Kameras für Fotos vom Handgelenk",
                "Blutsauerstoff-Messung als Orientierung, kein Medizinprodukt",
                "Akkulaufzeit laut Hersteller unter 7 Tagen, Ladekabel liegt bei"],
        verboten_extra=[r"216\s?GB", r"464\s?GB"],
        varianten={"name": "Ausführung", "werte": {"Schwarz 216GB": "Schwarz · 16 GB", "Schwarz 464GB": "Schwarz · 64 GB",
                                                   "Rot 216GB": "Rot · 16 GB", "Rot 464GB": "Rot · 64 GB"}},
        alt=["Smartwatch mit Dual-Kamera, schwarzes Armband, seitliche Ansicht",
             "Smartwatch mit Dual-Kamera, rotes Armband, schräge Ansicht",
             "Smartwatch mit Dual-Kamera, rotes Armband, Frontansicht mit Zifferblatt-Anzeige",
             "Smartwatch mit Dual-Kamera, schwarzes Armband, Frontansicht mit Zifferblatt-Anzeige",
             "Smartwatch mit Dual-Kamera in Rot und Schwarz nebeneinander",
             "Smartwatch mit Dual-Kamera, schwarzes Armband, schräge Ansicht"]),

    "hd-4k-quadcopter-mit-dual-kamera-f9b6e3": dict(
        intro="<strong>Faltbare Kameradrohne mit zwei Kameras</strong> – laut Hersteller mit 4K-Luftbild in Echtzeit aufs Handy "
              "(Halterung an der Fernbedienung) und Rückkehr per Knopfdruck. Die Ausführungen A bis D unterscheiden sich in "
              "der Zahl der Akkus: 1, 2, 3 oder 4 (C und D zusätzlich mit Mehrfachlader).",
        rows=[("Kamera", "zwei Kameras, 4K laut Hersteller"), ("Steuerung", "Fernbedienung mit Handyhalterung"),
              ("Funktion", "Rückkehr per Knopfdruck"), ("Bauart", "faltbare Arme"), ("Material", "Kunststoff"),
              ("Ausführung A", "1 Akku"), ("Ausführung B", "2 Akkus"), ("Ausführung C", "3 Akkus + Mehrfachlader"),
              ("Ausführung D", "4 Akkus + Mehrfachlader"), ("Immer dabei", "Aufbewahrungstasche, VR-Brille"),
              ("Gewicht", "ca. 800 g (Herstellerangabe)")],
        punkte=["Mehr Akkus = mehr Flüge am Stück: Ausführung A hat 1 Akku, B 2, C 3 und D 4 (C und D mit Mehrfachlader)",
                "Faltbar und in der Tasche verstaut (Bild 6)",
                "Live-Bild aufs Handy: Das Handy steckt in der Halterung der Fernbedienung (Bild 3)",
                "Rückkehr per Knopfdruck (One-Key-Return)"],
        verboten_extra=[r"Modell [ABCD]\b"],
        varianten={"name": "Ausführung", "werte": {"A": "A · 1 Akku", "B": "B · 2 Akkus", "C": "C · 3 Akkus + Mehrfachlader",
                                                   "D": "D · 4 Akkus + Mehrfachlader"}},
        alt=["Faltbare Kameradrohne im Flug über Wüste bei Sonnenuntergang",
             "Kameradrohne im Flug über einem Berggipfel",
             "Kameradrohne mit Fernbedienung und Handyhalterung, daneben zusammengefaltet",
             "Kameradrohne im Flug mit Licht an der Front",
             "Lieferumfang: Drohne, Fernbedienung, Akku, Ersatzpropeller, Aufbewahrungstasche und USB-Kabel",
             "Geöffnete Aufbewahrungstasche mit zusammengefalteter Drohne und Fernbedienung"]),

    "wasserdichte-warm-gefutterte-sneaker-611900": dict(
        intro="<strong>Gefütterte Herren-Sneaker für den Winter</strong> – innen dickes Plüschfutter, aussen Kunstleder, "
              "dazu eine flache PU-Sohle mit Profil und elastische Schnürung mit Schnellverschluss. In Schwarz oder Grau, "
              "Grössen EU 39–45.",
        rows=[("Obermaterial", "Kunstleder"), ("Futter", "Plüsch (warm gefüttert)"), ("Sohle", "PU, flach, mit Profil"),
              ("Verschluss", "elastische Schnürung mit Schnellverschluss"), ("Zehenform", "rund"),
              ("Grössen", "EU 39–45"), ("Farben", "Schwarz, Grau"), ("Gewicht", "ca. 580–700 g je nach Grösse"),
              ("Lieferumfang", "1 Paar")],
        wasser_satz="Wasserschutz: Der Hersteller nennt die Sneaker wasserdicht, gibt aber keinen Prüfwert an.",
        punkte=["Warmes Plüschfutter innen (auf den Bildern sichtbar)",
                "Elastische Schnürung mit Kordelstopper: rein- und rausschlüpfen ohne Binden",
                "Eine Grössentabelle in cm liefert der Hersteller nicht. Passt die Grösse nicht, kannst du innert 30 Tagen zurückgeben",
                "Farben: Schwarz oder Grau"],
        verboten_extra=[r"Fleecefutter aus Polyurethan", r"Polyurethan"],
        alt=["Gefütterter Sneaker in Schwarz, seitliche Ansicht",
             "Gefütterte Sneaker in Schwarz, ein Paar",
             "Gefütterter Sneaker in Schwarz mit sichtbarem Plüschfutter",
             "Gefütterter Sneaker in Schwarz, Werbebild mit Detail der Profilsohle",
             "Gefütterter Sneaker in Grau mit elastischer Schnürung",
             "Gefütterter Sneaker in Schwarz mit elastischer Schnürung",
             "Gefütterter Sneaker in Grau, seitliche Ansicht"]),

    "bunte-tierpfoten-cosplay-handschuhe-611600": dict(
        intro="<strong>Plüsch-Pfotenhandschuhe für Cosplay, Fasnacht und Mottopartys</strong> – flauschige Pfoten mit farbigen "
              "Ballen in Rosa, Blau, Gelb oder Grün, in neun Kombinationen. Eine Grösse für alle, geliefert als Paar.",
        rows=[("Material", "Nylon (Herstellerangabe), Plüsch-Optik"), ("Grösse", "Einheitsgrösse"),
              ("Zweck", "Dekoration und Kostüm (Herstellerangabe)"), ("Gewicht", "ca. 180 g"), ("Lieferumfang", "1 Paar Handschuhe")],
        punkte=["Neun Kombinationen aus Fellfarbe und Ballen: Weiss mit rosa, blauen, gelben oder grünen Ballen, Schwarz mit rosa oder blauen, "
                "Pink mit rosa, Braun mit rosa, Grau mit blauen Ballen",
                "Ballen und Fell gut sichtbar auf den Bildern je Ausführung",
                "Der Hersteller nennt als Zweck Dekoration: ein Kostümteil, kein Handschuh gegen Kälte"],
        verboten_extra=[r"Pink Pink Pad", r"täglichen Gebrauch"],
        varianten={"name": None, "werte": {"Pink Pink Pad": "Pink / Rosa Polster"}},
        alt=["Plüsch-Pfotenhandschuh in Weiss mit rosa Ballen",
             "Plüsch-Pfotenhandschuh in Pink mit rosa Ballen",
             "Plüsch-Pfotenhandschuh in Weiss mit grünen Ballen",
             "Plüsch-Pfotenhandschuh in Grau mit blauen Ballen",
             "Plüsch-Pfotenhandschuh in Schwarz mit rosa Ballen",
             "Plüsch-Pfotenhandschuh in Braun mit rosa Ballen",
             "Plüsch-Pfotenhandschuh in Weiss mit rosa Ballen, Draufsicht",
             "Plüsch-Pfotenhandschuh in Schwarz mit blauen Ballen",
             "Plüsch-Pfotenhandschuh in Weiss mit rosa Ballen, Nahaufnahme",
             "Plüsch-Pfotenhandschuh in Weiss mit blauen Ballen",
             "Plüsch-Pfotenhandschuh in Weiss mit gelben Ballen",
             "Plüsch-Pfotenhandschuh in Weiss mit grünen Ballen, Draufsicht",
             "Plüsch-Pfotenhandschuh in Schwarz mit rosa Ballen, Draufsicht",
             "Plüsch-Pfotenhandschuh in Schwarz mit blauen Ballen, Innenseite",
             "Plüsch-Pfotenhandschuh in Pink mit rosa Ballen, Draufsicht",
             "Plüsch-Pfotenhandschuh in Braun mit rosa Ballen, Innenseite",
             "Plüsch-Pfotenhandschuh in Grau mit blauen Ballen, Draufsicht"]),

    "sportliche-digitaluhr-mit-stahlband-613120": dict(
        intro="<strong>Sportliche Herren-Quarzuhr mit Zeigern und Digitalanzeige</strong> – Analog und Digital in einem: "
              "Wecker, Stoppuhr, Kalender mit Wochentag und Leuchtfunktion, dazu ein Armband aus Edelstahl. "
              "Gehäuse 48 mm, 16.5 mm dick – sie fällt gross aus.",
        rows=[("Gehäusedurchmesser", "48 mm"), ("Dicke", "16.5 mm"), ("Armbandbreite", "22 mm"), ("Armbandlänge", "230 mm"),
              ("Material", "Edelstahl (Herstellerangabe)"), ("Uhrwerk", "Quarz"), ("Anzeige", "Analog (Zeiger) und Digital"),
              ("Funktionen", "Leuchtfunktion, Wecker, Stoppuhr, Kalender, Wochentag, 24-Stunden-Anzeige"),
              ("Gewicht", "ca. 153 g"), ("Stromversorgung", "Batterie"), ("Lieferumfang", "1 × Uhr")],
        wasser=KEIN_WASSER,
        punkte=["Zeiger und Digitalanzeige auf einem Zifferblatt – keine reine Digitaluhr",
                "Ausführungen: Schwarz, Gold, Weiss, Rot und Orange (Farbe von Band, Lünette und Ring siehe Bilder)",
                "Leuchtfunktion, Wecker, Stoppuhr, Kalender mit Wochentag und 24-Stunden-Anzeige",
                "Gross und schwer: 48 mm Durchmesser, 16.5 mm Dicke, ca. 153 g"],
        verboten_extra=[r"hochwertige Anmutung", r"robustem"],
        alt=["Analog-Digital-Herrenuhr in Schwarz mit schwarzem Stahlband, schräge Ansicht",
             "Analog-Digital-Herrenuhr in Gold mit goldenem Stahlband",
             "Analog-Digital-Herrenuhr in Schwarz, Frontansicht mit Zeigern und Digitalanzeigen",
             "Analog-Digital-Herrenuhr mit silbernem Stahlband und schwarzer Lünette, schräge Ansicht",
             "Analog-Digital-Herrenuhr mit silbernem Stahlband und rotem Ring, schräge Ansicht",
             "Analog-Digital-Herrenuhr mit silbernem Stahlband und orangem Ring",
             "Analog-Digital-Herrenuhr mit silbernem Stahlband und weissen Akzenten",
             "Analog-Digital-Herrenuhr mit silbernem Stahlband und rotem Ring, Frontansicht"]),
}

# FR nur bei Rettangolo (einzige Seite mit gespeicherter Übersetzung; body_html und meta_description waren «outdated»,
# meta_description nannte falsch «7–14 jours»).
FR_RETT_INTRO = ("<strong>Montre à quartz rectangulaire pour femme et homme, bracelet en silicone</strong> – un boîtier anguleux avec "
                 "cadran rayonnant et guichet date, mais seulement 10 mm d'épaisseur et environ 100 g. Six combinaisons de bracelet "
                 "et de boîtier. Expédition depuis la Chine, 30 jours de retour.")
FR_RETT_ROWS = [("Taille", "46 mm (indication du fabricant pour le cadran)"), ("Épaisseur", "10 mm"), ("Boîtier", "alliage métallique"),
                ("Bracelet", "silicone"), ("Mouvement", "quartz"), ("Affichage", "analogique (aiguilles) avec guichet date"),
                ("Forme du cadran", "rectangulaire"), ("Poids", "env. 100 g"), ("Alimentation", "pile"), ("Contenu", "1 montre")]
FR_RETT_PUNKTE = ["Versions : boîtier noir avec bracelet noir, brun ou vert ; boîtier argenté avec bracelet noir, gris ou bleu",
                  "Guichet date à droite du cadran (visible sur toutes les photos)",
                  "Mouvement à quartz avec pile, rien à remonter",
                  "La boîte visible sur les photos ne figure pas sur la liste de colisage du fabricant – seule la montre est livrée"]
FR_RETT_META = ("Montre rectangulaire «Rettangolo» à quartz, unisexe, bracelet silicone, 6 coloris. Livraison en 10–20 jours "
                "ouvrables depuis la Chine, 30 jours de retour.")


def lies(h):
    q = """query($h:String!){productByHandle(handle:$h){id title handle status descriptionHtml seo{title description}
      options{id name optionValues{id name}}
      media(first:30){nodes{... on MediaImage{id alt}}}
      translations(locale:"fr"){key value outdated}}}"""
    return gql(q, {"h": h})["productByHandle"]


def bilder(p):
    return [m for m in p["media"]["nodes"] if m.get("id")]


def rest_ab(html, h):
    for anker in ('<div style="background:#f7faf7', "<!--gdetails-->"):
        i = html.find(anker)
        if i >= 0:
            rest = html[i:]
            rest = re.sub(r'\s*<div class="ls-produktdetails">[\s\S]*?</div>', "", rest)  # alter Block (Tierpfoten: nach dem Kasten)
            return rest
    raise SystemExit(f"⛔ {h}: Anker für den unveränderten Schluss fehlt — nicht angefasst")


def neu_html(h, alt_html):
    s = SEITEN[h]
    if MARKE in alt_html:
        return None
    kopf = "<!-- ls-var-v1 -->" if alt_html.startswith("<!-- ls-var-v1 -->") else ""
    m = re.match(r'\s*(<p class="ls-liefer"[\s\S]*?</p>)', alt_html)
    liefer_p = m.group(1) if m else ""
    intro = f"<p>{s['intro']} {s.get('liefer', LIEFER)}</p>"
    if s.get("wasser"):
        wasser = f"{WASSER_MARKE}<p>{satz_de(s['wasser'])}</p>"
    elif s.get("wasser_satz"):
        wasser = f"<p>{s['wasser_satz']}</p>"
    else:
        wasser = ""
    rest = rest_ab(alt_html, h)
    if s.get("xsell"):
        a, b = s["xsell"]
        if a not in rest:
            raise SystemExit(f"⛔ {h}: Querverweis nicht gefunden")
        rest = rest.replace(a, b)
    for a, b in s.get("rest_ersatz", []):
        rest = rest.replace(a, b)
    return kopf + liefer_p + MARKE + intro + block(s["rows"]) + wasser + liste(s["punkte"]) + rest


def neu_fr_rett(fr_alt):
    m = re.match(r'\s*(<p class="ls-liefer"[\s\S]*?</p>)', fr_alt or "")
    liefer = m.group(1).replace("Expédition uniquement en Suisse", "Expédition uniquement en Suisse et au Liechtenstein") if m else ""
    li = "".join(f"<li><strong>{k} :</strong> {v}</li>" for k, v in FR_RETT_ROWS)
    fakten = f'<div class="ls-produktdetails"><!--ls-feed-details--><h4>Détails du produit</h4><ul>{li}</ul></div>'
    punkte = "<h3>Ce qui la distingue</h3><ul>" + "".join(f"<li>{p}</li>" for p in FR_RETT_PUNKTE) + "</ul>"
    return (liefer + MARKE + f"<p>{FR_RETT_INTRO}</p>" + fakten + f"{WASSER_MARKE}<p>{satz_fr(KEIN_WASSER)}</p>" + punkte
            + '<p>👉 À assortir : <a href="/fr/collections/uhren-auswahl">⌚ Autres montres</a> · '
              '<a href="/fr/collections/premium-schmuck">💎 Bijoux premium</a></p>')


def pruefen(h, html):
    s = SEITEN[h]
    fehler = []
    verboten = [r"garantier", r"hochwertig", r"wasserdicht bis", r"ideal für", r"perfekt für", r"vielseitig", r"Fleecefutter aus Polyurethan"] \
        + s.get("verboten_extra", [])
    i_liste = html.find("<h3>Das zeichnet es aus</h3>")
    neu_teil = html[:html.find("</ul>", i_liste) + 5] if i_liste >= 0 else html   # unveränderter Schluss (Drohnen-Hinweis «nicht garantieren») zählt nicht
    for v in verboten:
        if re.search(v, neu_teil, re.I):
            fehler.append(f"verbotene Aussage «{v}»")
    i_intro = html.find(MARKE)
    i_block = html.find('<div class="ls-produktdetails">')
    if not (0 <= i_intro < i_block) or html.find("</p>", i_intro) + 4 != i_block:
        fehler.append("Faktenblock steht nicht direkt unter dem Einleitungsabsatz")
    intro = html[i_intro:i_block]
    if "Rückgabe" not in intro or "30 Tag" not in intro:
        fehler.append("Rückgabe fehlt im ersten Absatz")
    if "10–20 Werktag" not in intro and "10–20 Werktage" not in html[:i_intro]:
        fehler.append("Lieferzeit fehlt vorne")
    if html.count('class="ls-produktdetails"') != 1:
        fehler.append("Faktenblock nicht genau einmal")
    if "ß" in html:
        fehler.append("ß im Text")
    if re.search(r"\b(Sie|Ihr|Ihnen|Ihre)\b", re.sub(r"<[^>]+>", " ", html)):
        fehler.append("Sie-Form")
    return fehler


def plan():
    out = []
    for h, s in SEITEN.items():
        p = lies(h)
        neu = neu_html(h, p["descriptionHtml"])
        if len(bilder(p)) != len(s["alt"]):
            raise SystemExit(f"⛔ {h}: {len(bilder(p))} Bilder, {len(s['alt'])} Alt-Texte — Bilder geändert, nicht angefasst")
        fr = {t["key"]: t for t in p["translations"]}
        out.append(dict(p=p, neu=neu, fr=fr))
    return out


def varianten_aenderung(p, s):
    v = s.get("varianten")
    if not v:
        return []
    jobs = []
    for o in p["options"]:
        werte = [{"id": ov["id"], "name": v["werte"][ov["name"]]} for ov in o["optionValues"] if ov["name"] in v["werte"]]
        if werte or (v.get("name") and o["name"] != v["name"] and len(p["options"]) == 1):
            jobs.append(dict(option={"id": o["id"], **({"name": v["name"]} if v.get("name") else {})}, werte=werte))
    return jobs


def schreiben(eintraege):
    if not os.path.exists(SICHERUNG):
        raise SystemExit("⛔ Sicherung fehlt — erst dropship/_landeseiten_vor_1712.json anlegen")
    for e in eintraege:
        p, h = e["p"], e["p"]["handle"]
        s = SEITEN[h]
        if e["neu"]:
            r = gql("""mutation($i:ProductUpdateInput!){productUpdate(product:$i){product{id} userErrors{field message}}}""",
                    {"i": {"id": p["id"], "descriptionHtml": e["neu"]}})
            print(h, "Text", r["productUpdate"]["userErrors"] or "ok")
        files = [{"id": m["id"], "alt": a} for m, a in zip(bilder(p), s["alt"]) if m.get("alt") != a]
        if files:
            r = gql("""mutation($f:[FileUpdateInput!]!){fileUpdate(files:$f){files{id alt} userErrors{field message}}}""", {"f": files})
            print(h, "Alt", len(files), r["fileUpdate"]["userErrors"] or "ok")
        for j in varianten_aenderung(p, s):
            r = gql("""mutation($p:ID!,$o:OptionUpdateInput!,$v:[OptionValueUpdateInput!]){productOptionUpdate(productId:$p,option:$o,optionValuesToUpdate:$v){
                    userErrors{field message code}}}""", {"p": p["id"], "o": j["option"], "v": j["werte"]})
            print(h, "Varianten", r["productOptionUpdate"]["userErrors"] or "ok")
        if h == "armbanduhr-rettangolo-rechteckig-unisex" and "body_html" in e["fr"]:
            tr = gql("""query($id:ID!){translatableResource(resourceId:$id){translatableContent{key digest}}}""", {"id": p["id"]})
            dig = {c["key"]: c["digest"] for c in tr["translatableResource"]["translatableContent"]}
            t = [{"key": "body_html", "locale": "fr", "value": neu_fr_rett(e["fr"]["body_html"]["value"]), "translatableContentDigest": dig["body_html"]}]
            if "meta_description" in e["fr"] and "meta_description" in dig:
                t.append({"key": "meta_description", "locale": "fr", "value": FR_RETT_META, "translatableContentDigest": dig["meta_description"]})
            r = gql("""mutation($id:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$id,translations:$t){userErrors{field message}}}""",
                    {"id": p["id"], "t": t})
            print(h, "FR", r["translationsRegister"]["userErrors"] or "ok")


def zuruecklesen():
    ok = True
    for h, s in SEITEN.items():
        p = lies(h)
        f = pruefen(h, p["descriptionHtml"])
        if [m.get("alt") for m in bilder(p)] != s["alt"]:
            f.append("Alt-Texte weichen ab")
        v = s.get("varianten")
        if v:
            namen = {ov["name"] for o in p["options"] for ov in o["optionValues"]}
            if not set(v["werte"].values()) <= namen:
                f.append("Variantennamen nicht neu")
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
    alt = json.load(open(SICHERUNG))
    for h, z in alt.items():
        bilder_alt = [m for m in z["media"]["nodes"] if m.get("id")]
        fr = {t["key"]: t["value"] for t in z.get("translations") or []}
        if not scharf:
            print(f"Trockenlauf zurück: {h} · Beschreibung {len(z['descriptionHtml'])} Zeichen · {len(bilder_alt)} Alt-Texte · "
                  f"Optionen {[o['name'] for o in z['options']]} · FR {sorted(fr)}")
            continue
        gql("""mutation($i:ProductUpdateInput!){productUpdate(product:$i){userErrors{message}}}""", {"i": {"id": z["id"], "descriptionHtml": z["descriptionHtml"]}})
        gql("""mutation($f:[FileUpdateInput!]!){fileUpdate(files:$f){userErrors{message}}}""",
            {"f": [{"id": m["id"], "alt": m.get("alt") or ""} for m in bilder_alt]})
        jetzt = lies(h)
        for o_alt, o_neu in zip(z["options"], jetzt["options"]):
            werte = [{"id": nv["id"], "name": av} for nv, av in zip(o_neu["optionValues"], o_alt["values"]) if nv["name"] != av]
            if werte or o_neu["name"] != o_alt["name"]:
                gql("""mutation($p:ID!,$o:OptionUpdateInput!,$v:[OptionValueUpdateInput!]){productOptionUpdate(productId:$p,option:$o,optionValuesToUpdate:$v){userErrors{message}}}""",
                    {"p": z["id"], "o": {"id": o_neu["id"], "name": o_alt["name"]}, "v": werte})
        if "body_html" in fr:
            tr = gql("""query($id:ID!){translatableResource(resourceId:$id){translatableContent{key digest}}}""", {"id": z["id"]})
            dig = {c["key"]: c["digest"] for c in tr["translatableResource"]["translatableContent"]}
            t = [{"key": k, "locale": "fr", "value": fr[k], "translatableContentDigest": dig[k]} for k in ("body_html", "meta_description") if k in fr and k in dig]
            gql("""mutation($id:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$id,translations:$t){userErrors{message}}}""", {"id": z["id"], "t": t})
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
        print(("✅" if not f else "⛔"), h, len(e["p"]["descriptionHtml"]), "→", len(e["neu"]), "; ".join(f),
              "| Varianten:", varianten_aenderung(e["p"], SEITEN[h]) or "-")
        fehler = fehler or bool(f)
        if "--zeigen" in sys.argv:
            print(e["neu"], "\n")
    if fehler:
        raise SystemExit("⛔ Selbstprüfung fehlgeschlagen — nichts geschrieben")
    if "--scharf" in sys.argv:
        schreiben(eintraege)
        time.sleep(3)
        sys.exit(0 if zuruecklesen() else 1)
    print("Trockenlauf — nichts geschrieben (--scharf schreibt)")
