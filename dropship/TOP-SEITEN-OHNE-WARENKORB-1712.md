# Top-Produktseiten ohne Warenkorb (17.12.2026)

Messung: ShopifyQL `FROM sessions`, nur Menschen (`human_or_bot_session = 'human'`), `landing_page_type = 'Product'`, 30 Tage bis 17.12.2026, gruppiert nach `landing_page_path` (Pfade ohne Query zusammengefasst). Quelle und Gerät aus einer zweiten Abfrage mit `referrer_source, referrer_name, utm_source, utm_medium, session_device_type`.

- 449 Einstiegspfade, 721 menschliche Sitzungen auf Produktseiten in 30 T.
- **Nur 12 Produktseiten haben ≥ 5 Sitzungen und 0 Warenkörbe** (keine 25). Davon hat die GPS-Drohne (056128) 1 abgeschlossenen Checkout und fällt heraus. **11 Seiten** bleiben.
- Merchant-Preis-Benchmark (`_preis_benchmark_merchant_1612.json`, 771 Zeilen, Stand 16.12.): **für keine der 11 Seiten gibt es einen Google-Benchmark**. Für die Uhren gibt es den eigenen Shopping-Vergleich (`_uhren_benchmark.json`, `UHREN-PREISVERGLEICH-1612.md`): die Shop-Preise liegen bei 0,69–0,90 × Markt.
- Versand: Alle Seiten unter CHF 50 (Ausnahme: M22 ab 89.90) zahlen CHF 4.90 Versand. Das gilt für alle gleich und ist keine Ursache, die eine Seite von einer anderen unterscheidet.
- Bewertungen: 10 von 11 Seiten haben 0 Bewertungen, die Strumpfhose hat 12 Bewertungen mit 3.25 ★.
- Lieferzeit-Zeile: Alle 11 haben «Lieferung 10–20 Werktage» im Text bzw. im Lieferkasten.

## Tabelle

| Seite | Besuche | Quelle | Gerät | Diagnose | getan |
|---|---|---|---|---|---|
| herren-uhr-mit-automatikwerk-614000 (CHF 43.90) | 15 | Google **cpc** 15 | Handy 12 / Desktop 3 | Klasse U: bezahlte Shopping-Klicks, 84 % fremde Markensuchen (UHREN-SUCHBEGRIFFE-1612). Preis 0,69 × Markt (Benchmark 63.87). 8 Bilder, Hauptbild = Produkt, Varianten deutsch, 0 Bewertungen | Seite am 16.12. überarbeitet (UHREN-SEITEN-1612), Kampagne seit 13.12. pausiert. Nichts weiter geändert |
| herren-quarzuhr-mit-chronograph-und-kalender-712256 (35.90) | 12 | Google cpc 12 | Handy 12 | Klasse U. Benchmark 39.77 → 0,90 × | wie oben |
| herren-quarz-armbanduhr-quadratisch-996672 (33.90) | 10 | Google cpc 10 | Handy 9 / Desktop 1 | Klasse U | wie oben |
| herrenuhr-executive-business-quarz (39.90) | 8 | Google cpc 8 | Handy 7 / Desktop 1 | Klasse U | wie oben |
| edle-quarzuhr-aus-edelstahl-eca88d (34.90) | 5 | Google cpc 5 | Desktop 3 / Handy 2 | Klasse U | wie oben |
| mahagoni-automatik-taschenuhr-633300 (43.90) | 5 | Google cpc 5 (1 über Suchpartner) | Handy 5 | Klasse U | wie oben |
| flower-knows-unicorn-relief-puder-blush-203584 (35.90) | 8 | Google organisch 5, Google product_sync 3 | Handy 7 / Desktop 1 | Klasse M: echte Fremdmarke «Flower Knows» über CJ. Wer die Marke sucht, vergleicht mit dem Original. Bild und Text passen zum Produkt (7 Bilder, 112 Wörter, Farbnamen deutsch). Herkunft und Echtheit sind nicht belegt | Nur gemeldet: Marken-/Echtheitsfrage, kein Textfix |
| unisex-hoodie-selbst-gestalten (POD, 39.90–79.90) | 6 | ChatGPT 4, direkt 2 | Handy 5 / Desktop 1 | Klasse C: ChatGPT-Besuche zum Anschauen. Seite vollständig (17 Bilder, Modelle, Grössentabellen, Lieferzeit). Keine Rückgabe bei Meinungsänderung, Editor-Schritt nötig | Nichts (Seite sauber, Editor ist heilig) |
| thermo-strumpfhose-mit-fleece-futter-065536 (14.90–41.90) | 6 | ChatGPT 6 | Handy 6 | Klasse B: **sichtbar 3.25 ★ aus 12 Bewertungen, 4 × 1 ★** («keine Wärme», «Einheitsgrösse passt nicht», «falsche Leggings geliefert»). 3 Auswahlstufen (Menge × Farbe/Fuss × Stärke). Text erklärt Stärken und Grössentabelle schon ehrlich | Nur gemeldet: Bewertungen bleiben (keine Fakes, keine Löschung) |
| musik-player-ee1d09 (21.90) | 6 | direkt 6 | Handy 6 | Klasse S: direkte Handy-Besuche, vermutlich aus Social (kein UTM). Seite sauber: 8 Bilder, Hauptbild = Produkt, Text mit belegten Werten | Nichts |
| **m22-fernbedienung-…-608100 (Drohne)** | 5 | direkt 5 | Handy 5 | Klasse A: **Seite warb mit einer Variante, die man nicht kaufen kann.** Die 3 4K-Varianten (ab CHF 54.90) hat CJ gestrichen (DENY, nicht kaufbar). Titel «4K oder 6K», SEO, erster Absatz, Liste und Hauptbild (Handy-Fernbedienung der 4K-Version) zeigten sie weiter. Kaufbar ist nur 6K ab CHF 89.90 | **Behoben** (siehe unten) |

## Ursachen-Klassen

| Klasse | Seiten | Besuche | behebbar hier? |
|---|---|---|---|
| U: Uhren aus bezahlten Google-Shopping-Klicks | 6 (+ Sport-Chronograph 693120 mit 1 Warenkorb) | 55 | Schon am 16.12. behoben (Text, Faktenblock, Alt-Texte). Preise liegen unter Markt. Kampagne pausiert. **Nachmessung ab 23.12.** läuft (UHREN-SEITEN-1612). Laut dort: «Nichts weiter am Text drehen» |
| A: Seite wirbt mit gestrichener Variante bzw. «ab»-Preis | 1 (M22) | 5 | **Ja, behoben.** Shopweit 38 Produkte mit derselben Lage (14 davon mit > 20 % Abstand) → Wächter erweitert |
| B: Schlechte echte Bewertungen sichtbar | 1 (Strumpfhose) | 6 | Nein (Bewertungen löschen = Fake). Hebel: Lieferant/Variante prüfen |
| M: Fremdmarke ohne Echtheitsbeleg | 1 (Flower Knows) | 8 | Betreiber-Entscheid (behalten oder raus) |
| C/S: ChatGPT- bzw. direkte Social-Besuche, Seite sauber | 2 (Hoodie, MP3) | 12 | Seitenseitig nichts offen |
| Für alle: 0 Bewertungen, CHF 4.90 Versand unter 50, 10–20 Werktage | 11 | 79 | Nein (keine Fake-Bewertungen, Versand und Lieferzeit gelten überall) |

**Grösste Klasse = U (Uhren).** Sie wurde gestern behoben und wird am 23.12. nachgemessen. Darum wurde dort nichts doppelt angefasst. Die grösste offene, behebbare Klasse ist **A**. Auf den Top-Seiten ist das 1 Seite, shopweit sind es 38 Produkte.

## Getan: Klasse A

**M22-Drohne** (`automation/top_seiten_1712.py`; Trockenlauf → `--scharf`; Sicherung `dropship/_top_seiten_vor_1712.jsonl`; Rückweg `--zurueck --scharf`):
- Titel: «M22 Drohne mit 4K- oder 6K-Kamera …, Fernbedienung wahlweise mit 4.5-Zoll-Bildschirm» → «M22 Drohne mit 6K-Kamera, bürstenlosem Motor und 4.5-Zoll-Bildschirm-Fernbedienung». Der Handle bleibt gleich.
- SEO-Titel und -Beschreibung: «4K» entfernt.
- Erster Absatz: «Lieferbar ist die 6K-Version mit eingebautem 4.5-Zoll-Bildschirm, 1/2/3 Akkus; die 4K-Version führt der Lieferant nicht mehr. Lieferung in 10–20 Werktagen, 30 Tage Rückgabe.» Die Floskel «sorgt für hohe Effizienz und Langlebigkeit» ist weg.
- Liste: «Verfügbar in 4K- und 6K-Versionen» → «Fernbedienung mit eingebautem 4.5-Zoll-Bildschirm». «HD-Aufnahmen für beeindruckende Luftaufnahmen» → «Kamera: 6K laut Lieferant».
- Bilder (am Kontaktbogen gesichtet): Das Hauptbild zeigt jetzt die 4.5-Zoll-Fernbedienung. Danach kommen die Dreifach-Kamera und der Lieferumfang 6K mit 1/2/3 Akkus. Die drei Bilder mit Handy-Fernbedienung (4K) stehen am Ende, mit Alt-Text «frühere 4K-Version … (nicht mehr lieferbar)». Die übrigen Alt-Texte nennen kein «4K oder 6K» mehr.
- Nicht angefasst: Preise, Varianten, Faktenblock, Drohnen-Hinweis (BAZL/Versicherung). Eine FR-Fassung gibt es nicht.
- Rücklesen über die Admin-API: ✅. Geprüft wurden Titel, SEO, Text, «4K» nicht in Titel/SEO, Hauptbild-Alt, keine alten Alt-Texte, kein ß und dass die kaufbaren Varianten ab 89.90 unverändert sind.

**Wächter erweitert statt neu** (`automation/cj_varianten_wache.py`): Neue Funktion `ab_preis_kippt()`. Fehlen einer Shop-Variante bei CJ und liegt danach der kaufbare Mindestpreis > 1,2 × über dem bisherigen «ab»-Preis, meldet die Wache «⚠️ AB-PREIS: … Titel/SEO/Text/Hauptbild prüfen». Ausserhalb von DRY schreibt sie zusätzlich eine Zeile nach `dropship/_ab_preis_kippt.tsv` (Status `offen`). Sie schreibt nichts im Shop. Selbsttest um 4 Fälle ergänzt: alle grün (`--selbsttest`). Die Abfrage holt dafür jetzt auch `price`. Eine Live-Gegenprobe (`DRY=1 NUR_PID=…M22`) brach nach 300 s ohne Ausgabe ab. Vermutlich hat der Einzel-Lock oder der CJ-Takt gewartet. Darum gilt für die Verdrahtung bisher nur der Selbsttest. Der erste echte Lauf im Aufseher zeigt sie.

**Shopweit (Voll-Export aktiver Produkte, 64'669):** 865 Produkte haben teils ausverkaufte Varianten. Bei 38 liegt der günstigste kaufbare Preis > 5 % über dem günstigsten überhaupt, bei 14 um > 20 % (z. B. LED-Garagenleuchte 29.90 → 80.90, Yogamatte 28.90 → 69.90, Seifenspender 21.90 → 52.90). Die Produktseite selbst wählt die erste kaufbare Variante vor (WebFetch M22: «CHF 89.90», kein «ab»). Der Bruch liegt in Titel und Text, die die gestrichene Variante nennen, und in Ankündigungen von aussen (Social/Reels mit altem Preis). Diese 37 weiteren Produkte wurden nicht automatisch umgeschrieben: Jede braucht eine eigene Text- und Bildsichtung. Die Wache meldet sie ab jetzt beim nächsten Durchlauf je Produkt.

## Gestrichene Varianten shopweit (17.12.2026, Nachtrag)

**1. Theme (Karten-Preis).** Shopify `product.price` ist dasselbe wie `price_min` und zählt auch nicht kaufbare Varianten. Darum zeigte die Zusatzzeile der Produktkarte (`.product-grid-view-zoom-out--details`, Block `blocks/_product-card-gallery.liquid`) bei der M22 «CHF 54.90». Dasselbe Muster (`price_min`/`price_varies` über alle Varianten) stand in den eigenen Startseiten-Karten.
- `automation/ab_preis_kaufbar_1712.py` (Marker `LX-ABPREIS-KAUFBAR-1712`). Live-Theme «LuxeStyle – Startseite 21.11.2026» (MAIN), Live-Dateien über die Admin-API gelesen. md5-Gegenprüfung vor dem Schreiben, danach rückgelesen ✓, `--pruefen` → «ok 4/4 Dateien, Snippet da».
- Neues Snippet `snippets/lx-kaufbar-preis.liquid`: Es gibt «V|CENT» aus, mit CENT = günstigste kaufbare Variante (`variants | where: 'available' | sort: 'price'`) und V = 1, wenn die kaufbaren Varianten verschiedene Preise haben («ab»). Ist nichts kaufbar, gilt das alte Verhalten (price_varies/price_min).
- Geändert: die Zoom-out-Zeile (Preis und Vergleichspreis der günstigsten kaufbaren Variante), `snippets/lx-edit-karte.liquid`, `sections/luxe-edit-home.liquid` (Trends, Edit, «Mehr»: 3 Stellen) und `snippets/lxh-hero.liquid` (Hero-Pins).
- Geprüft und unverändert: der Hauptpreis der Horizon-Karte und der Produktseite (`snippets/price.liquid`, `selected_or_first_available_variant`) war schon kaufbar-richtig. `sections/luxe-category` hat nur POD-Ware, die immer kaufbar ist. Die JSON-Kataloge `*.luxe-studio-catalog` (price_min) wurden nicht angefasst.
- Sicherungen: `theme_backup/{blocks___product-card-gallery,snippets__lx-edit-karte,sections__luxe-edit-home,snippets__lxh-hero}.liquid.vor-abpreis-1712`. Rückweg: `SCHARF=1 python3 automation/ab_preis_kaufbar_1712.py --zurueck` (das löscht auch das Snippet).
- WebFetch `luxestyle.ch/search?q=M22+Drohne`: zeigt nur noch «CHF 89.90», kein «Liquid error». Der erste Abruf von `?q=M22` zeigte noch 54.90 und 89.90; das war der Cache. Startseite: kein «Liquid error», die «ab»-Preise werden angezeigt.

**2. Die 14 Produkte mit > 20 % Abstand** (frischer Voll-Export 17.12., 64'671 aktive Produkte: 865 mit teils nicht kaufbaren Varianten, 38 mit > 5 % Abstand, 14 mit > 20 %). Gesichtet wurden Text, Titel, SEO, Optionen und Bildreihe, die ersten 6 Bilder am Kontaktbogen. Korrigiert mit `automation/ab_preis_texte_1712.py` (Sicherung `dropship/_ab_preis_texte_vor_1712.jsonl`, Rückweg `--zurueck --scharf`, rückgelesen ✅ 7/7, Bildreihe nachgeprüft). Varianten und Preise wurden nicht angefasst.

| Produkt | ab alle → kaufbar | Befund | getan |
|---|---|---|---|
| M22 Drohne | 54.90 → 89.90 | (siehe oben) | erledigt (top_seiten_1712.py) |
| Deformierbare LED-Garagenleuchte | 29.90 → 80.90 | «Ausführungen» nannte Warm/Silber/Blau/80 W/Einzelleuchte, Faktenblock «1 Leuchte»; kaufbar nur Weiss 60 W als 2er/3er (mit/ohne Sensor) | Titel «· 2er- oder 3er-Pack», Ausführungs-Satz, Lieferumfang «2 oder 3 Leuchten» |
| Fitness-Yogamatte (10mm) | 28.90 → 69.90 | Text/Liste «61 × 183 cm, Grau oder Schwarz», Hauptbild graue 183er-Matte; kaufbar nur «Schwarz Set 185 × 80» | Text + 2 Listenpunkte, Hauptbild = schwarze 185 × 80 |
| Automatischer Seifenspender | 21.90 → 52.90 | Titel ohne Stückzahl; kaufbar nur 3er/4er in Schwarz | Titel «· 3er- oder 4er-Set», 1 Satz |
| Babysitz Toilettenstuhl | 54.90 → 103.90 | Text «Rosa, Himmelblau, Grün», Hauptbild Rosa, Titel ohne Stückzahl; kaufbar nur 10er-Pack Grün/Blau | Titel «· 10 Stück», Satz + Listenpunkt, Hauptbild «10pcs» Blau, dann Grün |
| Hundebett Warmer Schlafsack | 45.90 → 83.90 | Liste «zwei Grössen S und M»; kaufbar nur M (Set 1/Set 2) | Listenpunkt «Grösse M …, S nicht» |
| Chivo kw10pro Smartwatch | 35.90 → 62.90 | **Hauptbild = USB-Kabel** (gestrichenes Zubehör) | Hauptbild = Uhr, Kabelbild ans Ende |
| Gemüseschneider 7-in-1 | 31.90 → 53.90 | Titel ohne Stückzahl; kaufbar nur «Schwarz · 2 Stück» | Titel «· 2 Stück», 1 Satz |
| Baby Nest Reisebettchen | 22.90 → 47.90 | Text nennt keine Variante, gestrichen sind nur die «A»-Farben | nichts (Karte zeigt jetzt 47.90) |
| 2-in-1 Auto Becherwärmer | 17.90 → 33.90 | gestrichen ist nur «US-Stecker», der Text passt | nichts |
| Faltbares Baby-Bett-Netz 2er Set | 31.90 → 50.90 | kaufbar sind die 2er-Varianten, Titel passt jetzt genau | nichts |
| Ratchetschraubensatz | 34.90 → 51.90 | Text nennt keine Satzgrösse, Hauptbild = grosser Satz | nichts (Variantennamen englisch: eigene Klasse) |
| Mittelalter Prinz (Fortura) | 61.90 → 78.00 | nur M weg, Text ohne Grösse | nichts |
| Kostüm Plüsch Wildschwein (Fortura) | 74.90 → 91.90 | Kindergrössen weg, Text ohne Grösse | nichts |

Nebenbefund, nicht angefasst: Die Yogamatte heisst «10mm», die Lieferantenbilder zeigen «thickened 15mm». Das muss per CJ-Datenblatt geprüft werden.

**3. Wache-Dedupe.** `cj_varianten_wache.py`: Neue Funktion `ab_preis_eintragen()`. Sie schreibt je Produkt-ID höchstens eine «offen»-Zeile. Eine «erledigt»-Zeile mit gleicher Lage (gleiche Preise ab alle/ab kaufbar) sperrt ebenfalls. Kippt der Preis später anders, kommt wieder eine «offen»-Zeile. Kanarien im `--selbsttest`: 18/18 grün (Dedupe, andere ID, erledigt-gleich gesperrt, erledigt-neue Lage offen, Zeilenzahl). `dropship/_ab_preis_kippt.tsv` ist mit den 14 gesichteten Produkten vorbelegt (8 `erledigt`, 6 `geprueft-kein-text`). Die Wache meldet sie darum nicht erneut.

## Nachmessung in 14 Tagen (31.12.2026)

1. Dieselbe ShopifyQL-Abfrage (`SINCE -14d`, ab 17.12.) für die 11 Seiten: Sitzungen → `sessions_with_cart_additions`. Erfolg M22: ≥ 1 Warenkorb bei ≥ 5 Sitzungen. Basis 0/5.
2. Uhren: Zuerst die Nachmessung vom 23.12. (UHREN-SEITEN-1612), am 31.12. dann die zweite Woche.
3. `dropship/_ab_preis_kippt.tsv` lesen: Wie viele neue «offen»-Zeilen hat die Wache geschrieben (die 14 vom 17.12. stehen schon als erledigt/geprueft-kein-text drin)? Dazu die Karten-Gegenprobe `python3 automation/ab_preis_kaufbar_1712.py --pruefen`. Die mit den meisten Sitzungen (gleiche Abfrage) zuerst von Hand angleichen.
4. Strumpfhose: Prüfen, ob neue Bewertungen dazukamen und ob die 1-★-Gründe zu bestimmten Varianten (80 g / Normalgrösse) gehören. Wenn ja, diese Varianten in der Auswahl erklären.
