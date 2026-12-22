# Reste nach Beschreibungs- und Titel-Runde (22.12.2026)

## Geändert: 22 Produkte, live zurückgelesen 22/22
Handle, Status, Preise, SKU und Varianten-IDs gleich wie vorher. CJ-Aufrufe: 0 (Datenblätter aus `beschreibung-altname-2212/teil_*.jsonl`).

| Produkt | Änderung | Beleg |
|---|---|---|
| 15452678783361 Futternapf, 15452676194689 Schüssel | Material Stein → Keramik | Datenblatttext «Ceramic» |
| 15498833527169 Schlüsselhülle | Material Leder → PVC | Datenblatttext «PVC» |
| 15497471689089 Reiseadapter | Material Metall → Gehäuse PC, Leiter Phosphorkupfer | Datenblatt |
| 15452677472641 Armatur | Material Kunststoff → Kunststoff, teilweise Kupfer | Datenblatt «Partially copper» |
| 16742373785991 Handytasche (Leder), 15450214924673 Lenkradbezug (Carbon), 15450301628801 Organizer (Leder) | Material-Zeile entfernt | unbelegt bzw. widersprüchlich |
| 15452677767553 Seifenspender (Kunststoff/Ceramic), 16613794120071 Telefon (Metall, Bild zeigt Kunststoffgehäuse) | Material-Zeile entfernt | Quellen widersprechen sich |
| 16656662233479 Velorucksack | «20–35 Liter» aus Titel, Alt-Texten und Faktenblock entfernt, kein neues Volumen behauptet | Shopbild 12 L, 42×30×10 cm |
| 15501879148929 Citrin-Armband | «Qualität: mit leichten Einschlüssen / ohne», «Perlengrösse: 8/10 mm» | Text nannte die Einschlüsse schon |
| 15500160991617 Uhr | Roségold, Silber, Schwarz (statt «Chang Hülle») | Variantenbilder |
| 15501882458497 Malset | «0 × 50» → «40 × 50 mit Rahmen» | Datenblatt 40×50 |
| 15500285378945 Armatur | «Glänzend», «Glänzend, hohes Modell» | Variantenbilder |
| 15500076253569 Glasbodenhalter | «Olecranon …» → «Schnabel …» | Variantenbilder («Eagle beak») |
| 15500891685249 Poliermaschine | «Jane Unterstützung» → «2 Schwämme und Wollhaube» | Variantenbild |
| 15485423747457 Trinkflasche | «12 oz (ca. 355 ml)», «20 oz (ca. 590 ml)» | Umrechnung |
| 15452919366017, 15496271495553 | Französisch (Titel, Text, Meta) neu über translationsRegister | deutsche Seite |
| 15453745054081 T-Shirt | Ratgeber-Link Hemden → Herren-Basics (nennt T-Shirts) | Artikel gelesen |
| 16820415955335 Wandtuch | Werbezeile mit WELCOME10 entfernt | |

## Nicht geändert
- Gesichtsdampfer 15499699585409, Variante «CN»: ist bereits unverkäuflich (DENY, Bestand 0, availableForSale false); EU bleibt kaufbar.
- 16608455917959 Fahrradwerkzeug «Metall»: nicht falsch (Carbonstahl ist Metall).
- Französische/italienische Übersetzungen für die umbenannten Optionswerte: es gab keine.

## Zählung Material gegen Titel (nur gelesen)
67'879 aktive · 33'457 mit Faktenblock · 16'915 mit Material-Zeile · **197 Widersprüche** (Export vor den Berichtigungen; 2 davon sind jetzt behoben).
Liste `material_widerspruch.tsv`: Keramik 103 (davon 83 «Stein»), Kunstleder 28, Leder 22, Metall 12, Holz 10, Baumwolle 8, Übrige 14.
Die Zahl ist eine Regel-Schätzung: einzelne Zeilen sind Teil-Treffer (z. B. «Keramiknapf mit Holzständer», Fliesen-Aufkleber), und «Kunstleder» gegen «Leder» ist meist
die ungenaue Lieferantenangabe. Vor einer Massen-Berichtigung je Zeile prüfen. Am klarsten: Keramik als «Stein» und «Rindsleder/Vollnarbenleder» im Titel bei Polyester.
`python3 zaehlen.py <bulk.jsonl> [aus.tsv]` · Kanarien 30/30 · `python3 mutation.py` 10/10.

## Rückweg
    python3 dropship/reste-2212/anwenden.py --zurueck            # Trockenlauf
    SCHARF=1 python3 dropship/reste-2212/anwenden.py --zurueck
Sicherung `sicherung.jsonl` (volles HTML, Titel, Optionen, Varianten, Alt-Texte, Übersetzungen), Protokoll `ledger.tsv`. Der Rückweg wurde nur trocken gelaufen.
