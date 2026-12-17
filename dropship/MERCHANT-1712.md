# Merchant-Sperren 17.12.2026 (Free Listings CH)

Quelle: HYPD `merchant_center_list_disapproved_products`, Konto 5797470070, 3 Seiten à ≤ 250 (Prüfer 17.12.: 632 Zeilen passen nicht in «2 Seiten»), Folge-Token am Ende leer = vollständig. 632 Zeilen (de+fr) = **262 Angebote** (16.12.: 214 Zeilen / 126 Angebote). Stand 17.12. 10:31 UTC → `dropship/_merchant_sperren_stand.json` (überschreibt den Stand vom 16.12., der liegt im Bericht `MERCHANT-SPERREN-1612.md`). Im Merchant wurde nichts geschrieben, am Google-Kanal auch nicht.

Lebend/tot je Angebot gegen den Shop abgeglichen (`automation/merchant_sperren_klassen.py`):
- **lebend** = Variante existiert, Produkt ACTIVE, im Google-Kanal. Nur diese Angebote sind Arbeit am Shop.
- **tot / Draft / ohne Kanal** = läuft bei Google aus, am Shop gibt es nichts zu tun.

## Klassen: 16.12. → 17.12.

| Grund (Free Listings CH) | 16.12. Angebote (lebend) | 17.12. Angebote | davon lebend | lebende Produkte | läuft aus |
|---|---:|---:|---:|---:|---:|
| Werbe-Overlay im Bild | 58 (51) | 76 | **65** | 33 | 11 (10 tot, 1 ohne Kanal) |
| **Bild zu klein (neu)** | 2 (0) | 67 | **65** | **4** | 2 tot |
| Seite nicht verfügbar | 51 (0 aktiv) | 55 | 0 | 0 | 55 (18 Draft, 37 tot) |
| Lokale Vorgabe (Babyartikel) | 2 (0) | 24 | 22 | 1 | 2 tot |
| Bild wartet auf Crawl / langsam / Google-Fehler | – | 14 / 10 / 3 | 27 | 11 | 0 |
| Tabak | 6 (5) | 6 | 4 | 1 | 2 |
| Pflichtattribut (Gutschein) | 5 (0) | 5 | 0 | 0 | 5 tot |
| Lebende Tiere / Preis | 2 / 1 (0) | 2 / 1 | 0 | 0 | 3 tot |
| **Summe** | 126 (≈72 lebend) | 262 | **183** | | 80 |

Die Zahl hat sich verdoppelt, aber zwei Drittel des Zuwachses sind die neue Klasse «Bild zu klein» (65) und Crawl-Meldungen (27). Crawl-Meldungen sind vorübergehend. Google holt gerade neue Bilddateien, darunter die am 16.12. ersetzten Variantenbilder. Sie brauchen keinen Eingriff.

## Gewählte Klasse: «Bild zu klein» (image_too_small)

Die Klasse ist mit «Overlay» gleich gross (je 65 lebende Angebote). Gewählt habe ich sie aus drei Gründen: die Ursache liegt im Import, sie wächst jeden Tag neu, und sie lässt sich ohne Bildurteil beheben. Die verbleibenden Overlay-Fälle (25 «variantenbild») brauchen dagegen eine Sitzungssichtung oder neue Lieferantenbilder.

**Befund:** Alle 65 Angebote gehören zu 4 Bekleidungsprodukten, die **heute 04:45–07:10 UTC** von `cj_category_fill.mjs` angelegt wurden:

| Produkt | gesperrte Varianten | Variantenbilder vorher |
|---|---:|---|
| herren-parka-aus-baumwolle-mit-kapuze-208448 | 24 | 3 Farbbilder à 220×220 |
| elegantes-bandage-kleid-123c00 | 15 | 217×400, 234×397, 249×395 (+286×493) |
| herren-jacke-fur-die-kuhle-jahreszeit-969472 | 14 | 2 Farbbilder à 220×220 |
| herren-flanellhemd-mit-langen-armeln-612100 | 12 | 203×281, 224×271, 227×277 (+418×486) |

Die Hauptbilder sind gross genug (640–1350 px). Google nimmt aber je Angebot das Variantenbild als `image_link`, und für Bekleidung gelten 250×250 als Minimum. CJ liefert die Farbbilder in dieser Grösse. `variantenbild_500.py` hätte sie zwar vergrössert, aber nur im Tageslauf (Bulk, ~16:30 UTC). Merchant hatte die Angebote da schon Stunden vorher gesperrt. `google_variantenbild_gross.py` liest seine Klasse aus `product.feedback`, und dort tauchten die 4 Produkte gar nicht auf.

**Getan (Shopify):**
- Kontaktbogen aller 13 Bilder nach dem Hochrechnen angesehen: jedes zeigt das Produkt in der Farbe der Variante, ohne Text und ohne Fremdmotiv.
- `SCHARF=1 python3 automation/variantenbild_500.py --produkt <handle>` für die 4 Produkte: 13 Bilder per Lanczos auf kurze Seite 600 px gebracht und per `fileUpdate` an Ort und Stelle ersetzt. Die Media-ID bleibt dabei gleich, also bleibt auch die Zuordnung Farbe ↔ Variante. Nichts wurde gelöscht. Die 13 Zeilen stehen mit Status «ok» in `dropship/_variantenbild_500.tsv`.
- **Zurückgelesen: 65 von 65 gesperrten Varianten zeigen jetzt ein Bild ≥ 500 px, Status READY.**

Vorher → nachher (Shop): 65 lebende Angebote mit Bild < 250 px → 0. Merchant übernimmt die Änderung mit Verzögerung (1–3 Tage).

## An der Quelle

- `automation/variantenbild_500.py`: Die Auswahlregel ist jetzt die reine Funktion `waehlen()`. Neu dazu kommen zwei schnelle Wege ohne Bulk: `--produkt <id|handle>` und `--frisch <Stunden>` (alle in den letzten H Stunden angelegten aktiven Produkte). `--selbsttest` prüft 11 Kanarien (Parka 220×220 ja, Kleid 217×400 ja, 500×900 nein, DRAFT/POD/Printful nein, Ledger nein, ProductImage-ID nein).
- `automation/lib/variantenbild_nachlauf.mjs` (neu): Der Importer `cj_category_fill.mjs` stösst direkt nach dem Anhängen der Variantenbilder einen Nachlauf an, nur für dieses Produkt. Er läuft abgekoppelt, startet nach 150 s Wartezeit (Shopify muss die Bilder erst verarbeiten), hat einen Zeitdeckel von 900 s und übernimmt nur numerische IDs in die Shell. Mit `VARIANTENBILD_NACHLAUF=0` lässt er sich abschalten. Test: `automation/lib/variantenbild_nachlauf_test.mjs` (9/9, prüft auch, dass der Aufruf im Importer hinter `variantenBilder` steht).
- `automation/fixer_keepalive.sh`: stündlich `variantenbild_500.py --frisch 30`. Der Lauf nutzt dasselbe flock-Schloss wie der Tageslauf und fängt damit jeden Importer, nicht nur `cj_category_fill`.
- Trockenlauf `--frisch 30` um 10:35 UTC: 172 weitere Variantenbilder < 500 px an Produkten der letzten 30 h. Die meisten haben 300–499 px, sind also für Google heute noch zulässig, ab 31.01.2027 aber nicht mehr. Der Stundenlauf arbeitet sie ab.

## Wächter

- `automation/merchant_sperren_klassen.py` (neu): zählt jede Klasse getrennt nach **lebend** und auslaufend (tot/Draft/ohne Kanal). Ergebnis geht nach `dropship/_merchant_sperren_klassen.json`. `--selbsttest` 8/8.
- Ampel `betreiber_ampel.merchant_sperren()` → Zeile «MERCHANT-SPERREN: …» (Dauerposten; `test_ampel_delta` 237/237 grün). Täglich im `fixer_keepalive`. Ist der HYPD-Stand älter als 4 Tage, erscheint ⚠️ (Merchant ist nur aus einer Sitzung lesbar).
- `tools/taegliche_pruefungen.py`: VARIANTENBILD-500-TEST, VARIANTENBILD-NACHLAUF-TEST, MERCHANT-KLASSEN-TEST.
- Heutige Zeile: `MERCHANT-SPERREN: 183 lebende Angebote (Overlay 65 (33 P.) · Bild zu klein 65 (4 P.) · Lokale Vorgabe 22 (1 P.) · Bild wartet auf Crawl 14 (5 P.)) · 80 laufen aus`. Sie zeigt den Merchant-Stand von 10:31 UTC, also noch vor der Reparatur. «Bild zu klein» fällt erst, wenn die Sitzung den Stand neu aus HYPD liest.

⚠️ Der laufende `fixer_keepalive.sh` (PID 7020, eine Bash-Schleife) liest die neuen Blöcke erst nach einem Neustart. Ebenso nutzen laufende CJ-Runner den Importer-Nachlauf erst, wenn ein Prozess neu startet. Diese Sitzung hat keinen der beiden Prozesse gestartet und darum keinen neu gestartet.

## Nachmessung (Vorschlag: Erinnerung 19.12. ~09:30 UTC)

1. HYPD `list_disapproved_products` (alle Seiten) → Stand neu schreiben → `python3 automation/merchant_sperren_klassen.py`.
2. Erwartung: `image_too_small` für die 4 Handles oben = 0 lebende Angebote. Overlay: die 7 am 16.12. bereinigten Handles (MERCHANT-SPERREN-1612.md) sollten nicht mehr erscheinen.
3. `tail /tmp/variantenbild_500_import.log` und `/tmp/variantenbild_500_frisch.log` prüfen: Laufen die Nachläufe? Neue Importe dürfen kein «Bild zu klein» mehr bekommen.

## Offen (nicht in dieser Runde)

- Overlay: 25 «variantenbild»-Fälle (Sichtung über `google_overlay_sichtung.py boegen`) und 2 Tausch-Vorschläge. Beide Tausch-Vorschläge habe ich im Prüfbogen abgelehnt: LED-Maske wie schon am 16.12. Beim Pilates-Ring-Set ist der Ersatz ein Studiofoto ohne den Ball, der zum 2er-Set gehört. Das gäbe ein falsches Bild vom Angebot.
- Babyartikel «baby-lauflernschuhe-aus-lackleder-050880»: 22 lebende Angebote wegen lokaler Vorgabe. Ob der Artikel im Google-Kanal bleiben soll, entscheidet das Schaufenster. Hier wurde nichts angefasst.
- Tabak-Fehlurteil an «intelligente-tragbare-kaffeetasse-081792» (4 lebende Angebote): wie am 16.12. nur über den Kanal lösbar, nicht angefasst.
