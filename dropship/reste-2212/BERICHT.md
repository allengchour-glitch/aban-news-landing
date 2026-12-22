# Reste nach Beschreibungs- und Titel-Runde (22.12.2026)

## Geändert: 23 Produkte, live zurückgelesen 23/23 (davon 1 in der Abnahme dazu)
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
| 15498833527169 Schlüsselhülle (Abnahme) | «Five Key Schwarz und Rot/Blau» → «Schwarz-Rot», «Schwarz-Blau» | Variantenbilder |
| 15483936014721 Milbensauger (Abnahme) | 3 englische Optionswerte deutsch, wie die Nachbarwerte | Schreibweise der übrigen Werte |
| 16820415955335 Wandtuch | Werbezeile mit WELCOME10 entfernt | |

## Nicht geändert
- Gesichtsdampfer 15499699585409, Variante «CN»: ist bereits unverkäuflich (DENY, Bestand 0, availableForSale false); EU bleibt kaufbar.
- 16608455917959 Fahrradwerkzeug «Metall»: nicht falsch (Carbonstahl ist Metall).
- Französische/italienische Übersetzungen für die umbenannten Optionswerte: es gab keine.

## Zählung Material gegen Titel (nur gelesen, Export vor den Berichtigungen)
67'879 aktiv · 33'457 mit Faktenblock · 16'915 mit Material-Zeile · **192 Widersprüche**, davon 2 behoben → **190** in `material_widerspruch.tsv`.
Keramik 102 (meist «Stein»), Kunstleder 26, Leder 22, Metall 12, Baumwolle 8, Holz 8, Übrige 12.
`python3 zaehlen.py <bulk.jsonl> [aus.tsv]` · Kanarien 38/38 · `python3 mutation.py` 16/16.

## Unabhängige Abnahme (22.12.2026)
- Alle Produkte live gegen Sicherung, Datenblatt und (wo massgebend) Variantenbild verglichen: nur Gewolltes geändert; Handle, Status, Preise, SKU, Varianten- und Options-IDs gleich.
- Französisch korrigiert (15496271495553): «Lot de coussin» → «Lot de coussins», «ta chaise» → «votre chaise» (der Shop siezt).
- 40 zufällige Zeilen der Liste (Startwert 2212) mit Beschreibung gelesen: 37 echt, 2 Fehlalarme (Bambusgrün, Hundeleine), 1 Grenzfall (Schild-Set mit Metallpferd) = **92,5 %**.
- Danach alle Titel der Liste gelesen und Regel geschärft: 6 Fehlalarme raus (dazu Wildlederimitat aus Polyester 2×, «holziges», Fliesen-Aufkleber), 1 verpasster Fall dazu (16612196811143).
- Was im Widerspruch falsch ist, sagt die Liste nicht: bei den Rindsledertaschen (22 Leder) ist «Polyester» meist das Innenfutter, bei «Baumwoll-Jacken» ist eher der Titel falsch. Teil-Treffer bleiben (Napf mit Ständer, Becher mit Strohhalm).

## Rückweg
    python3 dropship/reste-2212/anwenden.py --zurueck [--nur ID,ID]   # Trockenlauf
    SCHARF=1 python3 dropship/reste-2212/anwenden.py --zurueck [--nur ID,ID]
Dreht nur zurück, wo live noch unser Stand steht. An 15485423747457 echt hin und zurück geprüft (danach gleich Sicherung, dann wieder angewendet).
Sicherung `sicherung.jsonl`, Protokoll `ledger.tsv`. Ein zweiter Lauf von `anwenden.py` ändert nichts mehr (schon drin 23/23).
