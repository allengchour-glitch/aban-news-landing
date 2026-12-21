# Ads-Landeseiten 21.12.2026 — Kaufhindernisse behoben (Befund → Änderung → Beleg)

Anlass: Google Ads 17.–21.12. ~83 Klicks, ~CHF 37, 0 Käufe, 0 Warenkörbe auf allen 10 Landeseiten.
Werkzeug: `automation/ads_landeseiten_2112.py` (Trockenlauf / `--schreiben` / `--zurueck`). Sicherungen (VORHER, ganzes Produkt inkl.
Varianten/Medien/Metafelder): `dropship/ads-landeseiten-2112/sicherung_<id>.json`; Ergebnis + Rücklesen: `ergebnis.json` (10/10 OK).
Lieferzeit-Kasten = derselbe `<p class="ls-liefer" data-tier="direkt">` wie `versandaussagen_wahrheit.kopfblock("direkt")`
(das Theme-Snippet ls-lieferzeit ist live NICHT eingebunden, der Kasten in der Beschreibung ist die Anzeige) + Metafeld
`custom.lieferzeit` {"ch":"10–20","tier":"direkt","weg":"Direktversand ab Lieferantenlager"}.

| Produkt | Befund | Änderung | Beleg |
|---|---|---|---|
| 15443496927617 Fitness-Tracker ActiveBand | «Akku mit langer Laufzeit» vs 18 mAh | → «Akku, 18 mAh (Herstellerangabe)» | Datenblock 18 mAh |
| | «Bildschirmgrösse: 1» ohne Einheit | Zeile entfernt | — |
| | «Material: Metall», aber Silikonbänder | → «Metall (Herstellerangabe); Armband je nach Ausführung Stahl-, Magnet- oder Silikonband» | Variantennamen |
| | Englische Farbliste (Rose Gold Steel Belt …) | → deutsche Variantennamen | Variantennamen |
| | SEO-Titel abgeschnitten «… Schrittzähler und» | → «Fitness-Tracker «ActiveBand» mit Herzfrequenz und Schrittzähler» | Titel |
| 15516100788609 Senioren-Smartwatch | keine Lieferzeit oben, Metafeld fehlt | Kasten 10–20 Werktage + Metafeld | SKU CJ-…, Tag cj-real |
| | «zuverlässige Kommunikation» unbelegt | gestrichen | — |
| | 4G-Bänder/SIM offen | Hinweis: CH 2G/3G abgeschaltet bzw. werden abgeschaltet, nur 4G; Bänder nennt der Hersteller nicht; SIM-Karte mit Abo nötig, liegt nicht bei | Lieferumfang-Liste (ohne SIM) |
| 15454601576833 Herren-Automatikuhr | Ad-Titel «… \| LuxeStyle CH Goldweiss» | SEO-Titel → «Herren-Automatikuhr mit Edelstahlarmband und Datumsfenster» | Text/Datenblock |
| | Lieferzeit nur im Fliesstext | Kasten + Metafeld | |
| | WELCOME10 im Meta-Text | geprüft: Code AKTIV (10 %, bis 31.12.2027, 1× je Kunde) → bleibt | Admin-API |
| 15430462669185 Cargo-Hose Trail | SEO-Titel abgeschnitten «… Outdoor-Hose im» | → «Herren Cargohose «Trail» mit vielen Taschen, Grössen S–XXL» | Varianten S–XXL |
| 15479417635201 Damen-Smartwatch | keine Lieferzeit oben, Metafeld fehlt | Kasten + Metafeld | CJ-SKU |
| 15470023541121 Plüsch Berner Sennenhund | «hochwertige Qualität» unbelegt | → «Liegender Plüsch-Berner-Sennenhund (70 cm) – Versand ab Schweizer Lager.» | Alt-Text/SEO «liegend» |
| 15510920757633 Sport-Chronograph | Ad-Titel holprig + «\| LuxeStyle CH» | SEO-Titel → «Herren-Chronograph im Military-Look, 53 mm, mit Lederarmband» | Text |
| | keine Lieferzeit oben | Kasten + Metafeld | |
| 15412945191297 Executive | Ad-Titel «\| LuxeStyle CH Blau» | SEO-Titel → «Herrenuhr «Executive» – flache Business-Quarzuhr, 9 mm» | Datenblock 9 mm |
| 15509364179329 Quarzuhr | Titel «quadratisch», Text/Datenblock «rechteckig» | Titel → «Herren Quarz-Armbanduhr, rechteckig», SEO-Titel/-Text angepasst | Bild (Tonneau-Gehäuse) angesehen, Alt-Texte, Datenblock |
| | «Gehäusedurchmesser» bei rechteckigem Gehäuse | → «Gehäusegrösse: 43.5 mm (Herstellerangabe)» | |
| | keine Lieferzeit oben | Kasten + Metafeld | |
| 15522117452161 Quarzuhr sechs Zeiger | Ad-Titel «\| LuxeStyle CH» | SEO-Titel → «Herren-Quarzuhr mit sechs Zeigern und Edelstahl-Gliederarmband» | Text |
| | keine Lieferzeit oben | Kasten + Metafeld | |

## Nicht geändert (mit Grund)
- **Preise, Vergleichspreise, Bewertungen**: verboten bzw. nicht belegbar.
- **Doppelte Bilder** (Fitness-Tracker 6, Automatik 1, Damen-Smartwatch 1) und **Bild der nicht lieferbaren Ausführung** (Quarzuhr rechteckig):
  Medien löschen ist nicht freigegeben → Betreiber/Folgelauf. Alt-Text des Fremdbildes nennt es bereits «nicht bestellbar».
- **Negativer Bestand** Cargo M −2, Damen-Smartwatch Silber −1: Bestandskorrektur nicht im Auftrag (CONTINUE, für Kundin unsichtbar).
- **SKU-Rohtexte** «CJZBNSSY02865-Between gold red» usw.: die SKU ist der Schlüssel des CJ-Bestellautomaten → nicht anfassen.
- **Handle «edle-quarzuhr-aus-edelstahl»**: Handle-Wechsel ändert die Ad-Ziel-URL; Gehäuse ist Legierung, Armband Edelstahl → nur Hinweis.
- **Gewichte 119 g / 195 g** unplausibel, aber ohne Quelle für den richtigen Wert (vermutlich Versandgewicht) → stehen gelassen.
- **Smartwatch-Angaben** (App, iOS/Android, Akkulaufzeit, Wasserschutz), **Hosen-Material/Masstabelle**, **Plüsch-Material/Waschhinweis**,
  **Gehäusedurchmesser Automatik**: nicht in den Shopify-Daten belegt → nicht erfunden; Quelle wäre CJ-/Fortura-Datenblatt (Folgeaufgabe).
- **Lieferzeit Plüsch** in Tagen: Ware im Profil CH-Lager bekommt bewusst keinen Kasten (Kasse rechnet das Datum, `anlass_lieferzeit_wache.py`).
- **Bestand Plüsch 1 Stück**: Kampagne läuft weiter; bei Verkauf DENY → ausverkauft (kein Eingriff in Kampagnen).
- **Marke «TEVISE»** auf dem Zifferblatt der rechteckigen Quarzuhr (Bild): Markenfrage, nicht Teil dieses Auftrags → gemeldet.
- **Produkttitel Sport-Chronograph** («Sport-Chronograph Uhr»): nur SEO-Titel geändert, Produkttitel blieb (Feed-Titel-Neuprüfung vermeiden).
- Französische Übersetzungen der geänderten Texte nicht nachgezogen (FR-Anzeige «Pantalon cargo» betrifft nur den SEO-Titel der Cargo-Hose).

Nachmessung: Klicks/Warenkörbe dieser 10 Landeseiten ab 22.12. gegen 17.–21.12.

## Nachtrag 21.12. ~06:25 UTC
- Rechteckuhr 15509364179329: Bild der nicht bestellbaren Ausführung (MediaImage 70625125499265) per productReorderMedia von Position 2 ans Ende (8/8) verschoben, nichts gelöscht, zurückgelesen.
- Fitness-Tracker 15443496927617: Die 6 «Duplikate» (Bild 8–13) sind die Variantenbilder (je Variante eins) — bleiben. Löschen der Originale 1/3–7 wäre Löschung → nicht gemacht.
