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

## Nachmessung in 14 Tagen (31.12.2026)

1. Dieselbe ShopifyQL-Abfrage (`SINCE -14d`, ab 17.12.) für die 11 Seiten: Sitzungen → `sessions_with_cart_additions`. Erfolg M22: ≥ 1 Warenkorb bei ≥ 5 Sitzungen. Basis 0/5.
2. Uhren: Zuerst die Nachmessung vom 23.12. (UHREN-SEITEN-1612), am 31.12. dann die zweite Woche.
3. `dropship/_ab_preis_kippt.tsv` lesen: Wie viele neue «offen»-Zeilen hat die Wache geschrieben? Die mit den meisten Sitzungen (gleiche Abfrage) zuerst von Hand angleichen.
4. Strumpfhose: Prüfen, ob neue Bewertungen dazukamen und ob die 1-★-Gründe zu bestimmten Varianten (80 g / Normalgrösse) gehören. Wenn ja, diese Varianten in der Auswahl erklären.
