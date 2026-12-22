# ChatGPT-Landeseiten, Kollektionen A (22.12.2026, 11:27–11:45 UTC)

Gemessen: echter Browser 390 × 844 (`automation/landeseiten_qa/seite_qa.mjs`), Admin-API (Reihenfolge, Bestand, Texte), Kontaktbogen der Hauptbilder.
Auf allen 12 Seiten stehen Preis und Karte schon im ersten Bildschirm; aktive Ware ist kaufbar (kostueme-ch-lager: 2 von 878 nicht). Entwürfe sieht die Kundschaft nicht.
Die Hindernisse lagen bei Auswahl und Reihenfolge. Ob die Änderungen Warenkörbe bringen, ist offen: 4–26 Besuche je Seite reichen nur für einen Hinweis.

| Seite | Befund | Beleg | Änderung | Rückweg |
|---|---|---|---|---|
| pc-gaming (17/0) | Thema stimmt. Rosa Büro-Mauspad und eine Laptophülle standen auf Platz 8 und 9 | Kontaktbogen | 18 Frontplätze neu, die zwei ans Ende | `--zurueck` |
| damen-jacken-kunstfell (16/4) | Passt, kein Hindernis belegt | Kontaktbogen, 34 aktiv | keine | – |
| kochutensilien-sets (10/1) | Platz 1 «24-teiliges Set» zeigt einen einzelnen Wender, Platz 3 nur Griffe | Browserbild | 24 Frontplätze: Sets, deren Bild das Set zeigt | `--zurueck` |
| make-up-sets | Weihnachtspackung auf Platz 4, Platz 6 und 8 ohne erkennbaren Inhalt | Browserbild | 18 Frontplätze neu | `--zurueck` |
| herren-umhaengetaschen | Kontrollgruppe Textversuch. Mitglied «Retro Leder Schultertasche» ist ein Holster-Gurt, «Grosse Schultertasche» zeigt einen Anhänger | `zuteilung.json`, Kontaktbogen | **keine** (nach 28.12.) | – |
| nachtwaesche-pyjamas | Im Winter standen Sommerhemdchen oben, Pyjamas erst ab Platz 7. «Hellbeige Nachthemd» zeigt geblümte Kleider. «Seidengewebt» ist laut eigenem Text Milchfaser | Browserbild, Produkttext | 21 Frontplätze (Sortierung BEST_SELLING → MANUAL), Reizwäsche ans Ende, geblümtes Kleid raus, 2 Titel, Material berichtigt | `--zurueck` |
| sets-bundles | Platz 3 zeigt einen einzelnen Pinsel, Platz 6 ist ein Tennisrucksack; dazu Bratenspritze als «Gewürz-Set», Klebeband als «Salzbeutel». Platz 1 sprach vom Muttertag | Kontaktbogen, Produktbilder | 24 Frontplätze, 4 Artikel raus, Muttertag-Satz ersetzt | `--zurueck` |
| geschenke-unter-50-franken | Oben stand «Muss es vor Weihnachten da sein? … 2–3 Werktage»: ab heute 12 Uhr Schweizer Zeit zu spät. Kaffeemaschine als «Heiztasse», Stoff als «Teddybär», Titel «Mini-Beamer mit -Unterstützung» | Kollektionstext, Produktbilder | Satz durch Geschenkkarte ersetzt (DE/FR/IT, bleibt auch nach Weihnachten wahr), 23 Frontplätze, 7 Artikel raus, Beamer-Titel | `--zurueck` |
| wandbilder-wanddeko | Platz 2 ist eine Abdeckung für Zählerkästen (CHF 80.90), Platz 6 eine Pinnwand mit Massbild; Schweiz-Poster erst ab Platz 92 | Kontaktbogen, Produktbilder | 24 Frontplätze: Leinwand, Schweiz-Poster, Metall | `--zurueck` |
| lockenstaebe | Thema passt; Platz 1 nannte «Nennspannung 45 V» statt 45 W | Produkttext gegen Titel | nur dieser Satz | `--zurueck` |
| halloween (26) | Seite ist live mit 116 aktiven Artikeln. Oben Direktversand-Ware, die 56 Artikel ab Schweizer Lager erst ab Platz 42. Text ohne Bezug zur Jahreszeit | Export, Browserbild | Kostüme ab Schweizer Lager zuerst, Text nennt 31. Oktober, Fasnacht und Motto-Party (DE/FR/IT) | `--zurueck` |
| kostueme-ch-lager (10/0) | Unter den ersten zwölf nur ein ganzes Kostüm (dazu Baby-Nikolaus), sonst Waggis-Shorts, Latex-Ohren, Trinkhorn | Kontaktbogen | 36 ganze Kostüme nach vorn (Damen, Herren, Kinder gemischt), «ab 11.11.» entfernt (DE/FR/IT) | `--zurueck` |

## Werkzeug und Rückweg
- `anwenden.py` (Trockenlauf / `SCHARF=1` / `--pruefen`), Soll `plan.json`, Sicherung `sicherung.json`. Rückweg: `SCHARF=1 python3 dropship/chatgpt-seiten-2212/kollektionen-a/anwenden.py --zurueck`. Der Rückweg ist nicht ausgeführt worden; er stellt je Kollektion die ersten 600 Plätze wieder her.
- Rücklesen 22.12.: alle 9 Kollektionen Frontplätze wie Soll, 3 Texte × 3 Sprachen, 5 Produkte, Tags. Öffentlich (WebFetch) bestätigt: halloween und geschenke-unter-50-franken; die übrigen nur per Admin-API.
- `geschenk_unterwelten.py` sortiert die zwei Geschenkseiten täglich neu. Damit die Auswahl bleibt: `data/geschenk_fest.json` (erste Plätze, neue Funktion `fest_zuerst`) und 11 Einträge in `data/geschenk_veto.json`. Voller Rückweg heisst: `geschenk_fest.json` löschen, `geschenk_veto.vorher.json` zurückkopieren, dann `--zurueck`.
- Neu auf MANUAL stehen nachtwaesche-pyjamas, halloween und kostueme-ch-lager: dort kommen Neuimporte ans Ende.

## Offen, nur gemeldet
1. «Pelzkragen» bei mehreren Mänteln und Ponchos: echt oder Kunstpelz ist nicht angegeben. Für echten Pelz gilt in der Schweiz eine Deklarationspflicht. Material beim Lieferanten klären.
2. «Kartenetui aus Krokodilleder» (15493800001921): Material/Artenschutz ungeklärt. «Karo Tote» (15518473388417): Muster nahe an Luxusmarken. Beide weiter aktiv.
3. Falsche Titel, wegen der eingefrorenen Titelrunde nicht geändert: «Heiztasse mit Digitaldisplay» (15449487409537, Kaffeemaschine), «Wanddekoration im Bauhaus-Stil» (16651929944455, Pinnwand). Noch zu berichtigen: 16815721283975 (Klebeband), 15508421411201 (Bratenspritze), 16642955149703 (Tennisrucksack), 15453728932225 (geblümtes Kleid).
4. Tastaturen in pc-gaming nennen das Layout meist nicht; für Schweizer Käufer wichtig, Angabe fehlt.
5. Zurück-Link auf wandbilder-wanddeko zeigt «Vorhänge, Gardinen & Rollos» (Theme/Menü, nicht angefasst).
6. geschenke-unter-50-franken wählt nach dem tiefsten Variantenpreis: Einzelne Karten zeigen über CHF 50 (Kerzenständer 55.90, nach hinten gestellt; Dampf-Glätteisen 56.90).

## Nachtrag des unabhängigen Prüfers (22.12.2026)
- `pc-gaming`: Tastatur mit russischem Bild «Light-RU» (16741846483335) stand auf Platz 11, jetzt ganz hinten.
- Bademantel und Mini-Beamer gehören zur Kontrollgruppe der Google-Titelrunde: SEO-Zusatz «| LuxeStyle CH» wieder drin (auch beim Nachthemd), nur der falsche Wortlaut bleibt ersetzt.
- «Kostüm Mittelalterliche Magd» (Tippfehler im Titel) berichtigt.
- `anwenden.py --zurueck` hat jetzt einen Trockenlauf und setzt Produkte feldweise zurück; vorher überschrieb er spätere Änderungen anderer Läufe.
- Weitere Texte: `../pruefer/aendern.py` (selbst-gestalten IT, bestseller-premium-heroes DE/IT) und `last-minute` («Kissen» → «Stofftasche»).
