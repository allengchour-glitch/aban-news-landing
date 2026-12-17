# Ratgeber-Links 17.12.2026: 2 tote und 6 umgeleitete Ziele in 5 Artikeln

**Ergebnis:** Die Wache meldete um 05:09 UTC `RATGEBER-LINKS: 2 tot · 6 umgeleitet`. Nach der Reparatur (05:13 UTC) meldet sie `RATGEBER-LINKS: 0 tot · 0 umgeleitet (360 Artikel, 2135 Links)`, Kanarienvogel ok.
Alle 8 Ziele waren gedraftete Produkte: 2 Parfums (tot), 5 Powerbanks und 1 Messerhalter (Weiterleitung auf eine Kollektion).

## Vorgehen
- Gemessen mit `automation/blog_linkziele_wache.py`, den Vorschlag lieferte `ratgeber_links_reparieren.py --vorschlag`. Dessen Vorgabe (Endziel der Weiterleitung, also `/collections/powerbanks` bzw. `/collections/messerschaerfer`) wurde nicht übernommen. Powerbanks sind seit heute aus der Google-Werbung (`POWERBANK-BESTAND-1712.md`), und der Messerhalter verwies auf eine Messerschärfer-Kollektion.
- `ratgeber_links_reparieren.py --scharf` ändert nur href-Werte. Hier mussten aber Sätze, Überschriften, Preise und FAQ-Einträge mit angepasst werden. Deshalb wurde per Skript geschrieben: genaue Ersetzungen (jede Stelle musste genau so oft vorkommen wie erwartet), JSON-LD danach geparst, unter dem Blog-Lock `/tmp/lock_blog_preise.lock`, je Artikel `articleUpdate` und Rücklesen. Alle 5 Artikel lasen sich identisch zurück.
- Vor dem Schreiben wurde geprüft, dass sich kein Body seit dem Abruf geändert hatte.
- **Sicherung:** `dropship/_ratgeber_links_sicherung_1712.json` (id, handle, updatedAt, Body vorher). Rückweg: den Body aus der Sicherung per `articleUpdate` zurückschreiben.
- **Ersatzprodukte:** Jedes ist ACTIVE, im Online Store publiziert, nicht in der Werbetest-Sperre und ohne Risiko-Tags (Klinge, Kostüm, ausverkauft, nicht versendbar, Duplikat). Keines hat Akku oder Gefahrgut, keines ist eine Powerbank. Die Hauptbilder wurden als Kontaktbogen angesehen: keine Fremdmarke (der Parfum-Flakon trägt den Aufdruck «STORYOFLOVE», das ist keine bekannte Marke). Die Aussagen im Text stammen aus der Produktbeschreibung.

## Je Artikel: alt → neu

**1. `parfum-kaufen-herren-guide` (Ratgeber)**
- EdP-Aufzählung, Beispielsatz «Eau de Parfum «Rosenduft»» (CHF 19.90, tot) → **Satz entfernt.** Es ist kein aktives Rosen-Eau-de-Parfum im Sortiment; der Rosenwasser-Roll-on steht schon weiter unten im Artikel.
- «Holzduft-Parfum» (ab CHF 15.90, 100 ml, Fremdname «Dirty Words», tot) → **Amber Wood Eau de Cologne für Herren** `/products/amber-wood-eau-de-cologne-fur-herren-361026`, CHF 36.90 (Live-Preis). Der Text wurde neu geschrieben: Amber- und Holzaromen, Kopfnote Limette und Zitrus, 100-ml-Glasflakon. Es ist das einzige aktive holzige Herrenparfum. Der Preis liegt höher, darum wird er offen genannt.
- Absatz «Rosenduft» unter «Unsere Auswahl» → **Absatz entfernt** (gleicher Grund wie oben).

**2. `manner-geschenke-unter-50-chf-7-ideen-die-wirklich-ankommen` (Magazin)**
- #3 «Solar Powerbank 10'000 mAh — CHF 23.90» → **#3 Kulturbeutel aus PU-Leder — CHF 23.90** `/products/kulturbeutel-mit-3-fachern-pu-leder-630500`: drei Fächer, Trocken-Nass-Trennung, wasserdicht. Auch angepasst: der Bonus «Outdoor-Set: Powerbank + Sonnenbrille» wird zu «Reise-Set: Kulturbeutel + Sonnenbrille = CHF 40.80», und die 2 FAQ-Stellen (HTML und JSON-LD) nennen jetzt den Kulturbeutel.
- #7 «Magnetischer Messerhalter — CHF 23.90» → **#7 Holz-Gewürzmühle — ab CHF 21.90** `/products/holz-gewurzmuhle-mit-keramikmahlwerk-768256`: Akazienholz, Keramikmahlwerk, zwei Grössen.
- Preise in Überschriften auf den Live-Preis gesetzt: Herrenuhr «ab CHF 18.90» (vorher ohne «ab», die Varianten kosten 18.90–22.90), Rucksack 20.90 → **31.90**, Sonnenbrille 39.90 → **16.90**.

**3. `reise-gadgets-2026-7-must-haves-fur-jeden-trip` (Magazin)**
- #1 «Solar Powerbank 10'000 mAh — CHF 23.90» → **#1 Packwürfel-Set, 6-teilig — CHF 18.90** `/products/6-teiliges-reise-organizer-set-fur-kleidung-359040`: 6 Würfelbeutel, zusammen 280 g. Das passt zum vorhandenen Bonus-Tipp «Packwürfel».
- Fazit «Thermosflasche + RFID-Wallet + Solar-Powerbank — rund 103 Franken» → «… + Packwürfel-Set — rund 100 Franken» (31.90 + 49.90 + 18.90).
- FAQ «Welches Gadget hilft bei der Stromversorgung unterwegs?» (Solar-Powerbank) → **entfernt**, im HTML und im JSON-LD. Das JSON-LD ist weiter gültig mit 3 Fragen.
- Preise in Überschriften auf den Live-Preis gesetzt: Thermosflasche 28.90 → **ab 31.90**, Rucksack 20.90 → **31.90**, Sonnenbrille 39.90 → **16.90**, T-Shirt ab 32.90 → **ab 27.90**.

**4. `powerbank-kaufen-mah-schwindel-2026` (Ratgeber)**
- «30'000-mAh-Powerbank mit LCD-Display» (CHF 31.90) und «Variante mit eingebauten Kabeln» (CHF 21.90) → **Links und Preise entfernt.** Die Ratschläge bleiben als allgemeine Kaufkriterien stehen.
- Nebenbefund behoben: Die Zeile «magnetische 10'000-mAh-Powerbank mit 20 W (CHF 28.90)» verlinkte nur auf eine Kollektion, und ein solches Produkt ist nicht aktiv (siehe POWERBANK-BESTAND-1712). Sie ist jetzt ein allgemeiner Hinweis ohne Preis und ohne Link.

**5. `powerbank-handgepaeck-regeln-flug` (Ratgeber)**
- Abschnitt «Vier Powerbanks aus unserem Sortiment» mit 4 Karten: 2 zeigten auf gedraftete Produkte (PD20W 10'000 mAh, Mini 20'000 mAh), 2 auf eine Kollektion mit Produkten, die es nicht gibt (Magnet 20 W, 30'000 mAh mit 4 Kabeln). Er wurde ersetzt durch **«Powerbanks aus unserem Sortiment»: ein kurzer Absatz** mit Link auf `/collections/elektronik-laden`, Hinweis auf die Wh-Formel, Versand CHF 4.90 bzw. gratis ab CHF 50.
- «Die hier gezeigten Powerbanks» wird zu «Unsere Powerbanks». Im Schluss-Hinweis entfällt der Satz «Preise gelten zum genannten Stand», weil der Artikel keine Preise mehr nennt.

## Rest (nicht geändert)
- **Männergeschenke / Reise-Gadgets:** «Slim Wallet RFID — CHF 49.90» verlinkt auf die Kollektion `portemonnaie`, nicht auf ein Produkt. Der Preis lässt sich so nicht prüfen. Der Bonus «Klassik-Set = CHF 68.80» rechnet mit diesem Preis.
- Die FR-Übersetzungen der 5 Artikel sind jetzt veraltet (Klasse FR-OUTDATED).
- Die Preise in den Blöcken `lx-produkte` wurden nicht angefasst, die pflegt `blog_preise_aktualisieren.py`.

## Prüfer-Nachtrag (17.12.2026)
- Unabhängig nachgemessen: Wache `0 tot · 0 umgeleitet (360 Artikel, 2135 Links)`, Kanarienvogel ok. Diff Sicherung ↔ live: nur die beschriebenen Stellen. Alle neuen Ziele ACTIVE + Online Store, Preise im Text = Live-Preise, Produktaussagen stehen in den Beschreibungen. JSON-LD der 5 Artikel parst.
- Behoben: Die Zusammenfassung (summary) von `powerbank-handgepaeck-regeln-flug` versprach noch «vier Powerbanks mit ausgerechneten Wh-Werten» → jetzt «eine Beispielrechnung für gängige Grössen» (articleUpdate unter Blog-Lock, zurückgelesen). Sicherung: `dropship/_ratgeber_links_sicherung_1712_summary.json`.
