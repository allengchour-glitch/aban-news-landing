# Verkaufstexte nach der Titel-Runde (22.12.2026)

## Was
280 Beschreibungen nannten noch die alte, teils falsche Ware. Ersetzt wurde nur der freie Verkaufstext; Shop-Bausteine, Titel, Handle, Status, Preise und Kanäle blieben. Werkzeug `automation/beschreibung_ersetzen.py`, Texte `geprueft_1.jsonl` bis `geprueft_3.jsonl` (131 von den Prüfern berichtigt, 149 unverändert).

## Zahlen
- Selbsttest 124/124, Mutationsprobe 64/64, Trockenlauf 280/280.
- Scharf geschrieben: 280/280 (zuerst 3 mit Rücklesen, dann der Rest), 0 Fehler. SEO-Beschreibung geändert: 7, SEO-Titel unverändert.
- Live zurückgelesen (280): Text wie geschrieben, SEO wie vorgesehen, Titel und Status unverändert, Handle gleich wie in `sicherung.jsonl`.
- Bausteine: 275 im Gesamtvergleich gleich. Bei 5 (15500990415233, 15454247289217, 15478425747841, 15500193759617, 16607257887111) stand der alte Freitext in zwei Teilen; der Gesamtvergleich weicht deshalb an der Nahtstelle ab, jeder einzelne Baustein steht byte-gleich live.
- Altes Titelwort: in keinem neuen Text und keiner SEO-Beschreibung.
- `tools/taegliche_pruefungen.py`: Eintrag BESCHREIBUNG-ERSETZEN-TEST, deren Selbsttest 513/513.

## Rückweg
    python3 automation/beschreibung_ersetzen.py --zurueck                              # Trockenlauf (LAUFZEIT=500 für alle 280)
    SCHARF=1 LAUFZEIT=55 python3 automation/beschreibung_ersetzen.py --zurueck [--nur ID,ID]   # wiederholen, bis «rest» fehlt
Sicherung: `vorher.jsonl` (volles HTML und SEO), Protokoll `ledger.tsv` und `geschrieben.jsonl`. Trockenlauf des Rückwegs: 280/280. Bei den 5 zweiteiligen Seiten greift der Rückweg nur, solange die Seite seither unverändert ist.

## Offen (nicht geändert, Entscheid nötig)
Vor weiterem Verkauf prüfen:
- nr 8 (15501941735809) GPS-Tracker für Katzen und Hunde mit LED-Licht: Datenblatt nennt Mithören/Sprachüberwachung; rechtlich heikel, Entwurf empfohlen.
- nr 124 (15501866762625) Grundplatte für Winkelschleifer 100 bis 125 mm, auch mit Schutzhaube: Datenblatt nennt Sägeblätter für den Winkelschleifer; gefährlich. Der Warnsatz im Text ist ohne Datenblattbeleg.
- nr 198 (15500351897985) Elektrolyse-Sprühflasche mit Akku für Reinigungswasser, 500 ml: beim Lieferanten Gerät für Desinfektionsmittel; Biozidrecht.
- Klingen-Regel mit `ist_handklinge` prüfen: nr 125 (16609918747015) Multifunktions-Küchenschere mit Flaschenöffner, 19 cm; nr 133 (15501948977537) Pillendose mit Tablettenteiler aus Kunststoff, für unterwegs.
- Kosmetik ohne geklärte CH-Konformität: nr 153, 154, 157, 161, 163. Kopfschutz/Sport nr 264, 266, 269, 270: Konformität unbelegt.
- Heil-/Wirkversprechen stehen in Bildern: nr 134, 153, 154, 160, 162.
- Tierwohl: nr 6, 20 (geschlossene Kugelhaube für Katzen), 15 (Metallhalsband). Nachbau-Verdacht: Uhren nr 77, 79. Fremde Marken auf Bildern: u. a. nr 5, 23, 27, 58, 70, 108, 112, 130.

Angaben, die nicht zusammenpassen:
- nr 250 (16656662233479) Velorucksack aus Polyester mit Reflektoren, 20–35 Liter: Titel 20–35 l, Shopbild 12 l; Titel, SEO-Titel und Faktenblock nennen das Volumen noch.
- Titel/Optionen: nr 42 (S–5XL, wählbar bis 4XL), 81 (Klett, Fotos ohne), 34 («geflochten» nicht erkennbar).
- Bild passt nicht zur Auswahl: nr 46, 72, 74, 75, 83, 96, 99, 185, 240 (Variante Pink).
- Nur eine Variante im Shop, Lieferant hat viele: nr 169, 170, 174, 194, 272. nr 195 Vorhang «1M»: Masse unklar. nr 177: evtl. Bastelset. nr 150: Variante «CN» aus dem Verkauf nehmen.
- Lieferumfang/Stückzahl unklar: nr 29, 33, 66, 116, 238, 254.
- Faktenblock/Optionen falsch: nr 25 («Stein» statt Keramik), 56 («Leder» ohne Beleg), 62, 76, 99 («0 × 50»), 110, 111, 119.
- Ratgeber-Link im Baustein passt nicht: 15453745054081 (T-Shirt verlinkt Hemden-Ratgeber).

## Unabhängige Abnahme (22.12.2026)
- Alle 280 live mit eigener Zerlegung gegen `sicherung.jsonl` geprüft: Bausteine gleich, Titel, Handle, Status, SEO-Titel unverändert. Selbsttest 124/124, Mutationsprobe 64/64, Rückweg-Trockenlauf an 3 Produkten ok.
- 40 zufällige gegen Bild und Datenblatt: 1 Fehler, behoben (`geprueft_4_abnahme.jsonl`): nr 178 (15452677767553) Seifenspender nannte die Lotionpumpe der Eulen-Modelle; das Eichhörnchen hat laut Bild und Lieferantenname eine Schaumpumpe.
- Zusätzlich offen: nr 170 (15500202377601) Lockenstab: Artikelnummer ohne Variante, Bild zeigt US-Stecker, Stecker/Durchmesser/Farbe unklar. nr 178: Faktenblock «Kunststoff», Lieferantenname «Ceramic». nr 8: ob eine SIM-Karte nötig ist, steht nirgends.
