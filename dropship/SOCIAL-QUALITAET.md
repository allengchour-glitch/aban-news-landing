# Social-Qualität — Stand 2026-12-04 00:31 UTC

Erzeugt von `automation/social_qualitaet_wache.mjs` — **nur lesend**: kein Post, keine Caption, kein Profil und keine Planung wurde geändert. Jede Aktion unten ist ein **Vorschlag**.

## Gelesen

- Instagram: 100 Beiträge (letzte 100, mit Aufrufen/Reichweite aus Insights)
- Facebook: 132 Seitenbeiträge + 0 Reels ohne Seitenbeitrag (letzte 60 Tage; Profil-/Titelbildwechsel ausgenommen)
- Metricool-Planer: 340 Einträge (−30/+7 Tage) · Pinterest-Analyse: 68 Pins
- Geprüft: 640 Beiträge, 947 Medien (ffprobe/ebur128/Tesseract)
- Shopify live: Gratisversand CH ab CHF 50 Warenkorb nach Rabatt (öffentliche Aussage «ab CHF 50» ist damit gedeckt) · Standard CHF 7 · Kanarienvogel Suche: ok (sku: und title: liefern 0 für Unsinn)

## Zusammenfassung

**221 Fehler · 201 Warnungen · 333 Hinweise** — Fehler/Warnungen in 348 von 640 Beiträgen.

Vorgeschlagene Aktionen (nichts davon ausgeführt):

- Facebook: 89 × Caption korrigieren · 47 × löschen/neu posten — beides per API möglich, sobald freigegeben [Q1]
- Instagram: 63 × Caption in der App korrigieren (API kann es nicht [Q2]) · 70 × löschen/neu posten (nur App/PC oder Facebook-User-Token [Q2])
- TikTok/YouTube/Pinterest: 79 × in der jeweiligen App (Metricool löscht nur Geplantes [Q3])
- Schutzregel: 0 Beiträge über 500 Aufrufe → nie löschen, nur Caption

| Klasse | Instagram | Facebook | Pinterest | TikTok | YouTube | Summe |
|---|---:|---:|---:|---:|---:|---:|
| CODE | 8 | 8 | 3 | 4 | · | 23 |
| DIREKTLINK | · | · | 68 | · | · | 68 |
| DOPPEL | 55 | 33 | · | 6 | 5 | 99 |
| FORMAT | 85 | 58 | 31 | 49 | · | 223 |
| PREIS | 40 | 64 | 12 | 12 | 11 | 139 |
| PRODUKT | 4 | 3 | 3 | · | · | 10 |
| TEXT | 22 | 22 | · | · | · | 44 |
| TON | 18 | 20 | · | 22 | 17 | 77 |
| VERSAND | 23 | 29 | 11 | 8 | 1 | 72 |

Produkt zugeordnet: 294 von 640 Beiträgen (Link 175, Titel 94, Ledger 25).

Dazu: 123 Facebook-Beiträge ohne Direktlink (Liste unten) · 150 Beiträge mit Preis, aber ohne sichere Produktzuordnung · 0 Beiträge mit nicht messbaren Medien.

## Befunde (Fehler zuerst, dann nach Aufrufen; Hinweise stehen gesammelt weiter unten)

### FEHLER · Instagram reel · 2026-11-25 09:11 UTC · 455 Aufrufe
- Post: https://www.instagram.com/reel/DgKLDwFhH2H/
- Text: «Dreifach-Ladegerät 👀 «Dreifach-Ladegerät» — Das Dreifach-Ladegerät ist ein vielseitiges Zubehör für dein Smartphone. ab CHF 14.90 · Gratis…»
- Produkt: Dreifach-Ladegerät (ACTIVE, https://luxestyle.ch/products/dreifach-ladegerat-366912, SKU CJ-CJJT160595101AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 14.90 (ab), Shop CHF 18.90–21.90 («Dreifach-Ladegerät», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Facebook reel · 2026-10-25 11:15 UTC · 293 Aufrufe
- Post: https://www.facebook.com/reel/1631976381761052/ · Zwilling: https://www.instagram.com/reel/De6lAkaIyzK/
- Text: «Charger Nachtlicht 👀 «3-in-1 Faltbares Wireless Charger Nachtlicht» — Dieses multifunktionale Gadget ist Ladestation, Handyhalter und Lese…»
- Produkt: 3-in-1 Faltbares Wireless Charger Nachtlicht (ACTIVE, https://luxestyle.ch/products/3-in-1-faltbares-wireless-charger-nachtlicht-265408, SKU CJ-CJCD154096301AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 17.90 (ab), Shop CHF 21.90–22.90 («3-in-1 Faltbares Wireless Charger Nachtlicht», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · TikTok video · 2026-11-15 12:00 UTC · 273 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7708352119962733856
- Text: «Wichtelgeschenk unter CHF 20? Dieser Panda wartet schon 🐼 Plüsch Panda, 15 cm, empfohlen ab 3 Jahren · CHF 19.90 Schweiz: ab Schweizer Lag…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-05 18:00 UTC gepostet: https://www.tiktok.com/@luxestyle.ch/video/7704735970611973408  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-11-10 18:00 UTC · 270 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7706590233550277921
- Text: «Wichteln in der Familie und ein Kind ab 2 Jahren auf der Liste? 🚜 Der BRUDER Roadmax Traktor hat ein detailliertes Führerhaus, grosse Prof…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-11-11 12:00 UTC · 265 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7706868169293434144
- Text: «11.11. und noch keine Geschenkidee? 🎁 Fünf Geschenke bis CHF 30: LED Tulpen-Planet CHF 28.90, Keramikbecher CHF 17.90, Tennisarmband ab CH…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · Facebook reel · 2026-11-24 17:40 UTC · 261 Aufrufe
- Post: https://www.facebook.com/reel/2423587991713335/ · Zwilling: https://www.instagram.com/reel/DgIg5ebCokG/
- Text: «Lenkrad-Tisch 👀 «Lenkrad-Tisch für unterwegs» — Dieser multifunktionale Lenkrad-Tisch ist dein idealer Begleiter für unterwegs. CHF 19.90 …»
- Produkt: Lenkrad-Tisch für unterwegs (ACTIVE, https://luxestyle.ch/products/lenkrad-tisch-fur-unterwegs-8f43ff, SKU CJ-CJQCNBFX00015-black) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 19.90, Shop CHF 23.90 («Lenkrad-Tisch für unterwegs», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · TikTok video · 2026-11-23 13:00 UTC · 261 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7711336362770697505
- Text: «Eine Rose, die leuchtet. 🌹 Eine Rose im Glascover mit warmem LED-Licht, in sechs Farben wählbar. Betrieb mit AAA-Batterie (nicht enthalten…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-11-10 10:00 UTC · 259 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7706466549053361440
- Text: «Ein kleines Mitbringsel gesucht? Der Waschbär hilft 🧸 Plüsch Waschbär, 14 cm · CHF 20.90 · empfohlen ab 3 Jahren, nicht für Kinder unter 3…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-07 12:00 UTC gepostet: https://www.tiktok.com/@luxestyle.ch/video/7705383335169658144  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-11-17 13:00 UTC · 257 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7709109765963533601
- Text: «Zucchini wird zu Spiralen. 🥒 Der 3-in-1 Gemüsehobel hobelt, schneidet und zerkleinert, mit Saugfuss für mehr Stabilität und drei Edelstahl…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-11-13 09:00 UTC · 257 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7707563517016018209
- Text: «Eine Decke, die man anziehen kann 🛋️ XXL Hoodie-Decke mit Taschen, für Frauen und Männer · CHF 37.90 Schweiz: Lieferung 10–20 Werktage Ver…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-04 18:00 UTC gepostet: https://www.tiktok.com/@luxestyle.ch/video/7704364538862308641  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-11-23 18:05 UTC · 254 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7711416333551848736
- Text: «Rock mit Pailletten rosa CHF 30.90 · Gratis Versand ab CHF 50 · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/rock-mit-pailletten-rosa-fgssc…»
- Produkt: Rock mit Pailletten rosa (ACTIVE, https://luxestyle.ch/products/rock-mit-pailletten-rosa-fgssck4741, SKU fortura-CK4741S) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 30.90, Shop CHF 32.90 («Rock mit Pailletten rosa», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-11-13 18:00 UTC · 254 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7707703142586010912
- Text: «Ein Plüschtier für Kinder ab 3 Jahren? 🐧 Der Plüsch Kaiserpinguin ist 26 cm gross und ab 3 Jahren empfohlen – nicht geeignet für Kinder un…»
- Produkt: Plüsch Kaiserpinguin 26 cm (ACTIVE, https://luxestyle.ch/products/plusch-kaiserpinguin-26-cm-fga17842, SKU fortura-17842) — Zuordnung: erste Zeile
- **FEHLER PREIS:** Lockpreis: Caption CHF 30.90, Shop CHF 32.90 («Plüsch Kaiserpinguin 26 cm», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-11-14 12:00 UTC · 253 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7707980998968937760
- Text: «Wichtelgeschenk für sie gesucht? 🎁 Geflochtenes Leder in Schwarz, Blau oder Braun mit Hufeisen-Schnalle aus Edelstahl, Länge 20 oder 22 cm…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-11-18 12:00 UTC · 252 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7709465451138534689
- Text: «Knoblauch und Zwiebeln per Druck hacken: der Knoblauch- und Zwiebelhacker mit Edelstahlklingen. Zerkleinert auch anderes Gemüse. Shop: luxe…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-11-12 09:00 UTC · 252 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7707192679620283681
- Text: «Ein Rucksack mit USB-Anschluss fürs Pendeln 🎒 Leichter Laptop-Rucksack, 14 oder 17 Zoll, USB-Schnittstelle (ohne Kabel) · ab CHF 44.90 je …»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-08 12:00 UTC gepostet: https://www.tiktok.com/@luxestyle.ch/video/7705754377784479008  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-11-10 14:00 UTC · 252 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7706528046089506081
- Text: «Ein Bagger, dessen Aufsatz um 360° schwenkt 🏗️ JCB Mikrobagger 8010 CTS, Massstab 1:16, ab 3 Jahren · CHF 26.90 Schweiz: ab Schweizer Lage…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-11-11 09:00 UTC · 250 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7706821431014772001
- Text: «Eine Uhr in Roségold, fertig zum Verschenken 🎁 Elegante Damenuhr mit Box, vier Farbkombinationen · CHF 40.90 Schweiz: Lieferung 10–20 Werk…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-06 18:00 UTC gepostet: https://www.tiktok.com/@luxestyle.ch/video/7705106204585954592  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-11-14 09:00 UTC · 249 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7707934434254802208
- Text: «Wichtelgeschenk für sie gesucht, das unter CHF 20 bleibt? 🍪 Ein nachgebildeter Keks auf brauner Spange (4 g, Kunstharz), wahlweise als Her…»
- Produkt: Haarspange Keks (ACTIVE, https://luxestyle.ch/products/schokoladen-ohrring-haarstecker-609700, SKU CJJT298338704DW) — Zuordnung: erste Zeile
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]
- **WARNUNG PREIS:** veraltet: Caption CHF 20.00, Shop CHF 15.90 («Haarspange Keks», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-11-12 18:00 UTC · 248 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7707331704163224865
- Text: «Fürs Wichteln oder den Adventstisch noch eine Idee gesucht? 🦌 Der Kerzenhalter aus Eisen ist als Hirsch beziehungsweise Elch gestaltet, mi…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-11-14 18:00 UTC · 247 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7708074199721512225
- Text: «Wichtelgeschenk für ein Kind ab 4 Jahren gesucht? 🎁 Radfahrer mit Rennrad und Helm, Gliedmassen und Kopf sind beweglich, die Hände greifen…»
- Produkt: bworld Rennrad mit Radfahrer (ACTIVE, https://luxestyle.ch/products/bworld-rennrad-mit-radfahrer-fga063110, SKU fortura-063110) — Zuordnung: erste Zeile
- **FEHLER PREIS:** Lockpreis: Caption CHF 25.90, Shop CHF 28.90 («bworld Rennrad mit Radfahrer», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-11-11 18:00 UTC · 246 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7706960660818775329
- Text: «Wer hat schon ein Hochlandrind als Kuscheltier? 🐮 Plüsch Hochlandrind, 25 cm · CHF 35.90 Schweiz: ab Schweizer Lager · Lieferdatum beim Ar…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · Facebook reel · 2026-10-13 16:12 UTC · 246 Aufrufe
- Post: https://www.facebook.com/reel/974071779084749/
- Text: «Dein Zuhause, gemütlicher 👀 «3D Acryl Notiztafel mit LED-Beleuchtung» — Diese stylische 3D Acryl Notiztafel ist ein echter Hingucker und p…»
- Produkt: 3D Acryl Notiztafel mit LED-Beleuchtung (ACTIVE, https://luxestyle.ch/products/3d-acryl-notiztafel-mit-led-beleuchtung-831232, SKU CJ-1602480145124831232) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 15.90, Shop CHF 19.90 («3D Acryl Notiztafel mit LED-Beleuchtung», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · TikTok video · 2026-11-17 19:00 UTC · 245 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7709203187554651425
- Text: «Licht im Detail: der Sternenlicht-Projektor für Schlafzimmer. Welche Ausführung welche Scheiben mitbringt, steht beim Artikel. Shop: luxest…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-12-02 08:05 UTC · 244 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7714599354279021857
- Text: «Metall-Holzplatten-Griff 👀 «Metall-Holzplatten-Griff mit Schnellclip» — Für das schnelle Befestigen von Holz‑ oder Metallplatten im Werkst…»
- Produkt: Metall-Holzplatten-Griff mit Schnellclip (ACTIVE, https://luxestyle.ch/products/metall-holzplatten-griff-mit-schnellclip-b72717, SKU CJ-291D5EAB-AD94-4D5F-A904-9) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 33.90, Shop CHF 34.90 («Metall-Holzplatten-Griff mit Schnellclip», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · Facebook reel · 2026-10-06 19:19 UTC · 244 Aufrufe
- Post: https://www.facebook.com/reel/4575730245997130/
- Text: «Für die Katze, die alles darf 👀 «Magisches Katzenkratzbrett mit Orgel-Design» — Dieses innovative Kratzbrett bietet deiner Katze eine attr…»
- Produkt: Magisches Katzenkratzbrett mit Orgel-Design (ACTIVE, https://luxestyle.ch/products/magisches-katzenkratzbrett-mit-orgel-design-709120, SKU CJMY182379201AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 20.90 («Magisches Katzenkratzbrett mit Orgel-Design», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · TikTok video · 2026-11-26 10:05 UTC · 243 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7712404450601651489
- Text: «Bondi Blue Katzenpullover für Katzen ab CHF 16.90 · Gratis Versand ab CHF 50 · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/bondi-blue-petp…»
- Produkt: Bondi Blue Katzenpullover für Katzen (ACTIVE, https://luxestyle.ch/products/bondi-blue-petpullover-fur-katzen-760576, SKU CJYD195271801AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90 (ab), Shop CHF 18.90–21.90 («Bondi Blue Katzenpullover für Katzen», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-11-20 19:30 UTC · 241 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7710323035911245089
- Text: «Licht wie Wasserwellen. ✨ Die LED-Wasserwellen-Projektionsleuchte wirft bewegte Lichtmuster an Wand und Decke. Schau dir den Effekt im Vide…»
- Produkt: LED Wasserwellen Projektionsleuchte (ACTIVE, https://luxestyle.ch/products/led-wasserwellen-projektionsleuchte-677504, SKU CJ-CJYD188109102BY) — Zuordnung: Link im Text
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-11-25 18:05 UTC · 233 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7712158985285029153
- Text: «Handyhalterung 👀 «Magnetische Handyhalterung fürs Auto» — Diese magnetische Handyhalterung fürs Auto bietet zuverlässigen Halt für dein Sm…»
- Produkt: Magnetische Handyhalterung fürs Auto (ACTIVE, https://luxestyle.ch/products/magnetische-handyhalterung-furs-auto-333952, SKU CJ-CJYD195670501AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 15.90 (ab), Shop CHF 19.90–41.90 («Magnetische Handyhalterung fürs Auto», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-11-27 10:05 UTC · 232 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7712775631217364257
- Text: «Multifunktionaler Vertikal-Spiralschneider CHF 27.90 · Gratis Versand ab CHF 50 · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/multifunktio…»
- Produkt: Multifunktionaler Vertikal-Spiralschneider (ACTIVE, https://luxestyle.ch/products/multifunktionaler-vertikal-spiralschneider-58cc21, SKU CJ-D278DA96-FA77-4E57-B6A4-C) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 27.90, Shop CHF 29.90 («Multifunktionaler Vertikal-Spiralschneider», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-11-21 13:00 UTC · 230 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7710593991275859232
- Text: «Wasser, das zu schweben scheint. 💧 Beim Anti-Gravitations-Duftbefeuchter scheinen die Tropfen langsam nach oben zu fliessen, dazu befeucht…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-05 13:00 UTC gepostet: https://www.tiktok.com/@luxestyle.ch/video/7704656794383076641  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-11-22 13:00 UTC · 228 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7710964953187994912
- Text: «Wassersäulen, die leuchten. 🎶 Der LED-Wasser-Speaker lässt farbige Fontänen sprudeln, mit zwei Lautsprechern und 3.5-mm-Anschluss. Auch in…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · Facebook reel · 2026-10-07 08:05 UTC · 225 Aufrufe
- Post: https://www.facebook.com/reel/973700865257985/
- Text: «Wusstest du das schon? 👀 «Elektrischer Handwärmer & Powerbank» — Dieser kompakte elektrische Handwärmer ist der ideale Begleiter für kalte…»
- Produkt: Elektrischer Handwärmer & Powerbank (ACTIVE, https://luxestyle.ch/products/elektrischer-handwarmer-powerbank-2d860b, SKU CJXFLPCD00382-Pink) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 25.90, Shop CHF 26.90 («Elektrischer Handwärmer & Powerbank», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · TikTok video · 2026-11-23 18:48 UTC · 221 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7711425315788049697
- Text: «Perücke Valentina neon orange CHF 24.90 · Gratis Versand ab CHF 50 · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/perucke-valentina-neon-or…»
- Produkt: Perücke Valentina neon orange (ACTIVE, https://luxestyle.ch/products/perucke-valentina-neon-orange-fga974975, SKU fortura-974975) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 24.90, Shop CHF 27.90 («Perücke Valentina neon orange», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-11-26 21:05 UTC · 220 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7712573971178327329
- Text: «Fächer für Rave wild XL 64 cm CHF 21.90 · Gratis Versand ab CHF 50 · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/facher-fur-rave-wild-xl-6…»
- Produkt: Fächer für Rave wild XL 64 cm (ACTIVE, https://luxestyle.ch/products/facher-fur-rave-wild-xl-64-cm-fgabo18601, SKU fortura-BO18601) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 21.90, Shop CHF 25.90 («Fächer für Rave wild XL 64 cm», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · Facebook reel · 2026-10-10 08:05 UTC · 217 Aufrufe
- Post: https://www.facebook.com/reel/968778666281645/
- Text: «Endlich Ruhe beim Gassi? 👀 «Smart Roboter-Hund» — Der Smart Roboter-Hund ist ein interaktives Spielzeug, das Kinder unterhalten und gleich…»
- Produkt: Smart Roboter-Hund (ACTIVE, https://luxestyle.ch/products/smart-roboter-hund-573504, SKU CJDZ109573301AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 34.90, Shop CHF 35.90 («Smart Roboter-Hund», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Facebook reel · 2026-10-08 16:10 UTC · 215 Aufrufe
- Post: https://www.facebook.com/reel/2169948270224273/
- Text: «Wusstest du das schon? 👀 «Mini-Heizplatte» CHF 16.90 · Gratis Versand ab CHF 50 · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/mini-heizpl…»
- Produkt: Mini-Heizplatte (ACTIVE, https://luxestyle.ch/products/mini-heizplatte-497152, SKU CJJF187885001AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 19.90 («Mini-Heizplatte», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Facebook reel · 2026-10-11 18:19 UTC · 214 Aufrufe
- Post: https://www.facebook.com/reel/1386696783627693/
- Text: «Wusstest du das schon? 👀 «Vorratsbox für Getreide» — Diese praktische Vorratsbox aus lebensmittelechtem Polypropylen ist umweltfreundlich,…»
- Produkt: Vorratsbox für Getreide (ACTIVE, https://luxestyle.ch/products/vorratsbox-fur-getreide-8f38c8, SKU CJJJJTCC00293-Gray) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 21.90, Shop CHF 25.90–27.90 («Vorratsbox für Getreide», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Facebook reel · 2026-10-06 16:09 UTC · 207 Aufrufe
- Post: https://www.facebook.com/reel/1028099653587270/
- Text: «Dein Hund wird es lieben 👀 «Schräge Keramik Futterschale für Haustiere» — Diese stilvolle Futterschale aus Keramik ist ideal für Katzen un…»
- Produkt: Schräge Keramik Futterschale für Haustiere (ACTIVE, https://luxestyle.ch/products/schrage-keramik-futterschale-fur-haustiere-d48574, SKU CJJJCWMY01524-White 2pcs) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 34.90, Shop CHF 37.90–67.90 («Schräge Keramik Futterschale für Haustiere», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Facebook reel · 2026-11-26 18:20 UTC · 200 Aufrufe
- Post: https://www.facebook.com/reel/1108590102215564/
- Text: «Latex Maske Schweinekopf CHF 31.90 · Gratis Versand ab CHF 50 · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/latex-maske-schweinekopf-fgabo…»
- Produkt: Latex Maske Schweinekopf (ACTIVE, https://luxestyle.ch/products/latex-maske-schweinekopf-fgabo97519, SKU fortura-BO97519) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 31.90, Shop CHF 32.90 («Latex Maske Schweinekopf», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Facebook reel · 2026-10-09 15:07 UTC · 195 Aufrufe
- Post: https://www.facebook.com/reel/1111127505180828/
- Text: «Neu bei LuxeStyle 👀 «Doppelstrahl-Luftbefeuchter» — Dieser Luftbefeuchter mit grosser Kapazität spendet eine angenehme Atmosphäre in deine…»
- Produkt: Doppelstrahl-Luftbefeuchter (ACTIVE, https://luxestyle.ch/products/doppelstrahl-luftbefeuchter-127936, SKU CJ-1633699880617127936) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 17.90, Shop CHF 22.90 («Doppelstrahl-Luftbefeuchter», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Facebook reel · 2026-10-12 16:08 UTC · 186 Aufrufe
- Post: https://www.facebook.com/reel/39269793555969001/
- Text: «Das eine Teil fürs Wohnzimmer 👀 «Kleine Möwe LED-Nachtlicht» — Dieses charmante Nachtlicht in Form einer kleinen Möwe sorgt für eine gemüt…»
- Produkt: Kleine Möwe LED-Nachtlicht (ACTIVE, https://luxestyle.ch/products/kleine-mowe-led-nachtlicht-445440, SKU CJZN112235601AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 23.90, Shop CHF 26.90 («Kleine Möwe LED-Nachtlicht», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Facebook reel · 2026-10-09 08:05 UTC · 185 Aufrufe
- Post: https://www.facebook.com/reel/28973798595570264/
- Text: «Das Gadget, das alle wollen 👀 «Kabelloser Glättkamm mit Schnellaufheizung» — Der kabellose Glättkamm ist dein idealer Begleiter für unterw…»
- Produkt: Kabelloser Glättkamm mit Schnellaufheizung (ACTIVE, https://luxestyle.ch/products/kabelloser-glattkamm-mit-schnellaufheizung-430336, SKU CJJF192715901AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 18.90, Shop CHF 22.90 («Kabelloser Glättkamm mit Schnellaufheizung», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Instagram reel · 2026-10-25 11:17 UTC · 175 Aufrufe
- Post: https://www.instagram.com/reel/De6lAkaIyzK/ · Zwilling: https://www.facebook.com/reel/1631976381761052/
- Text: «Charger Nachtlicht 👀 «3-in-1 Faltbares Wireless Charger Nachtlicht» — Dieses multifunktionale Gadget ist Ladestation, Handyhalter und Lese…»
- Produkt: 3-in-1 Faltbares Wireless Charger Nachtlicht (ACTIVE, https://luxestyle.ch/products/3-in-1-faltbares-wireless-charger-nachtlicht-265408, SKU CJ-CJCD154096301AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 17.90 (ab), Shop CHF 21.90–22.90 («3-in-1 Faltbares Wireless Charger Nachtlicht», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Facebook reel · 2026-10-10 16:06 UTC · 167 Aufrufe
- Post: https://www.facebook.com/reel/1089649820718512/
- Text: «Licht an, Stimmung an 👀 «ROCKBROS Velo Frontlicht USB-Ladefunktion» — Das ROCKBROS YQ-QD Velo Frontlicht sorgt für sichere Fahrten bei Nac…»
- Produkt: ROCKBROS Velo Frontlicht USB-Ladefunktion (ACTIVE, https://luxestyle.ch/products/rockbros-velo-frontlicht-usb-ladefunktion-0d243e, SKU CJ-494BAA05-2679-4827-A836-5) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 20.90, Shop CHF 24.90 («ROCKBROS Velo Frontlicht USB-Ladefunktion», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Facebook reel · 2026-12-01 17:36 UTC · 166 Aufrufe
- Post: https://www.facebook.com/reel/1868604404277345/ · Zwilling: https://www.instagram.com/reel/Dgah9yYp20j/
- Text: «Dumpling-Maschine 👀 «Elektrische Dumpling-Maschine» — Für die schnelle Zubereitung von Teigtaschen in der eigenen Küche. CHF 33.90 · Grati…»
- Produkt: Elektrische Dumpling-Maschine (ACTIVE, https://luxestyle.ch/products/elektrische-dumpling-maschine-542976, SKU CJ-1633063470524542976) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 33.90, Shop CHF 34.90 («Elektrische Dumpling-Maschine», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Facebook reel · 2026-10-13 08:06 UTC · 161 Aufrufe
- Post: https://www.facebook.com/reel/1651721633103658/
- Text: «Kleines Upgrade, grosser Glow 👀 «Multifunktionaler Trimmer für Haar & Bart» — Dieses 2-in-1-Gerät ist ideal für die präzise Haarentfernung…»
- Produkt: Multifunktionaler Trimmer für Haar & Bart (ACTIVE, https://luxestyle.ch/products/multifunktionaler-trimmer-fur-haar-bart-5ab11f, SKU CJ-6F6ECF3E-FF5E-46BF-8259-6) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 23.90, Shop CHF 26.90 («Multifunktionaler Trimmer für Haar & Bart», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Instagram reel · 2026-11-24 17:41 UTC · 151 Aufrufe
- Post: https://www.instagram.com/reel/DgIg5ebCokG/
- Text: «Lenkrad-Tisch 👀 «Lenkrad-Tisch für unterwegs» — Dieser multifunktionale Lenkrad-Tisch ist dein idealer Begleiter für unterwegs. CHF 19.90 …»
- Produkt: Lenkrad-Tisch für unterwegs (ACTIVE, https://luxestyle.ch/products/lenkrad-tisch-fur-unterwegs-8f43ff, SKU CJ-CJQCNBFX00015-black) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 19.90, Shop CHF 23.90 («Lenkrad-Tisch für unterwegs», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Facebook reel · 2026-10-21 10:16 UTC · 140 Aufrufe
- Post: https://www.facebook.com/reel/1774703283745785/
- Text: «LED-Velo-Blinklicht 👀 «LED-Velo-Blinklicht mit smarter Richtungsanzeige» — Dieses multifunktionale LED-Blinklicht wurde speziell für Velof…»
- Produkt: LED-Velo-Blinklicht mit smarter Richtungsanzeige (ACTIVE, https://luxestyle.ch/products/led-velo-blinklicht-mit-smarter-richtungsanzei-585729, SKU CJ-CJZX290419401AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 21.90, Shop CHF 22.90 («LED-Velo-Blinklicht mit smarter Richtungsanzeige», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Instagram reel · 2026-11-25 17:46 UTC · 136 Aufrufe
- Post: https://www.instagram.com/reel/DgLGVw1MQhp/
- Text: «Kleiner Cartoon-Dampfer 👀 «Kleiner Cartoon-Dampfer» — Dieser kleine, tragbare Dampfer ist ideal für den Einsatz zu Hause. CHF 15.90 · Grat…»
- Produkt: Kleiner Cartoon-Dampfer (ACTIVE, https://luxestyle.ch/products/kleiner-cartoon-dampfer-953088, SKU CJ-CJJT130154801AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 15.90, Shop CHF 17.90 («Kleiner Cartoon-Dampfer», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Instagram reel · 2026-11-18 09:09 UTC · 136 Aufrufe
- Post: https://www.instagram.com/reel/Df4JbXMFFpv/
- Text: «Knoblauch und Zwiebeln per Druck hacken: der Knoblauch- und Zwiebelhacker arbeitet mit einem einfachen Druckmechanismus. Er zerkleinert Zwi…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Instagram reel · 2026-11-17 19:07 UTC · 136 Aufrufe
- Post: https://www.instagram.com/reel/Df2pCebjIRK/
- Text: «Zucchini wird zu Spiralen. 🥒 Der 3-in-1 Gemüsehobel hobelt, schneidet und zerkleinert, mit Saugfuss für mehr Stabilität und drei Edelstahl…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Facebook reel · 2026-11-25 09:08 UTC · 133 Aufrufe
- Post: https://www.facebook.com/reel/1046219018530122/ · Zwilling: https://www.instagram.com/reel/DgKLDwFhH2H/
- Text: «Dreifach-Ladegerät 👀 «Dreifach-Ladegerät» — Das Dreifach-Ladegerät ist ein vielseitiges Zubehör für dein Smartphone. ab CHF 14.90 · Gratis…»
- Produkt: Dreifach-Ladegerät (ACTIVE, https://luxestyle.ch/products/dreifach-ladegerat-366912, SKU CJ-CJJT160595101AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 14.90 (ab), Shop CHF 18.90–21.90 («Dreifach-Ladegerät», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Instagram reel · 2026-12-01 17:36 UTC · 123 Aufrufe
- Post: https://www.instagram.com/reel/Dgah9yYp20j/
- Text: «Dumpling-Maschine 👀 «Elektrische Dumpling-Maschine» — Für die schnelle Zubereitung von Teigtaschen in der eigenen Küche. CHF 33.90 · Grati…»
- Produkt: Elektrische Dumpling-Maschine (ACTIVE, https://luxestyle.ch/products/elektrische-dumpling-maschine-542976, SKU CJ-1633063470524542976) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 33.90, Shop CHF 34.90 («Elektrische Dumpling-Maschine», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Facebook reel · 2026-10-22 18:16 UTC · 106 Aufrufe
- Post: https://www.facebook.com/reel/1122139923907304/
- Text: «Herren Sneaker mit 8 cm Plateausohle CHF 45.90 · Gratis Versand ab CHF 50 · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/herren-sneaker-mit…»
- Produkt: Herren Sneaker mit versteckter Erhöhung 8 cm (ACTIVE, https://luxestyle.ch/products/herren-sneaker-mit-8-cm-plateausohle-610100, SKU CJ-CJYD215582301AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 45.90, Shop CHF 47.90–50.90 («Herren Sneaker mit versteckter Erhöhung 8 cm», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Facebook reel · 2026-10-14 07:05 UTC · 96 Aufrufe
- Post: https://www.facebook.com/reel/1435030561403873/
- Text: «Eleganter Damenmantel mit Fellkragen ab CHF 23.90 · Gratis Versand ab CHF 50 · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/eleganter-damen…»
- Produkt: Eleganter Damenmantel mit Fellkragen (ACTIVE, https://luxestyle.ch/products/eleganter-damenmantel-mit-fellkragen-601300, SKU CJ-CJYD270208401AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 23.90 (ab), Shop CHF 26.90–27.90 («Eleganter Damenmantel mit Fellkragen», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Instagram reel · 2026-11-10 11:08 UTC · 79 Aufrufe
- Post: https://www.instagram.com/reel/Dfjwjw9Co7L/
- Text: «Ein Bagger, dessen Aufsatz um 360° schwenkt 🏗️ JCB Mikrobagger 8010 CTS, Massstab 1:16, ab 3 Jahren · CHF 26.90 Ab Schweizer Lager · Liefe…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Facebook bild · 2026-10-05 21:16 UTC · 75 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122143702881350792
- Text: «🍂 Herbst-Favorit Warme Touchscreen-Handschuhe für Ski und Velo · CHF 19.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 …»
- Produkt: Warme Touchscreen-Handschuhe für Ski und Velo (ACTIVE, https://luxestyle.ch/products/warme-touchscreen-handschuhe-fur-ski-und-velo-651900, SKU CJ-CJYD257108201AZ) — Zuordnung: Link im Text
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 19.90, Shop CHF 23.90 («Warme Touchscreen-Handschuhe für Ski und Velo», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Facebook reel · 2026-10-19 10:16 UTC · 57 Aufrufe
- Post: https://www.facebook.com/reel/1035163192918612/
- Text: «Neu bei LuxeStyle 👀 «DIY Stickset mit 50 Garnfarben» — Entdecke die Welt des Stickens mit diesem umfassenden DIY Stickset. CHF 21.90 · Gra…»
- Produkt: DIY Stickset mit 50 Garnfarben (ACTIVE, https://luxestyle.ch/products/diy-stickset-mit-50-garnfarben-cb3e23, SKU CJ-27E52A8C-844D-46BD-8A9F-9) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 21.90, Shop CHF 25.90 («DIY Stickset mit 50 Garnfarben», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Instagram karussell · 2026-11-13 11:16 UTC · 54 Aufrufe
- Post: https://www.instagram.com/p/DfrgKNZiF-m/
- Text: «Ein Plüschtier für Kinder ab 3 Jahren? 🐧 Der Plüsch Kaiserpinguin ist 26 cm gross und ab 3 Jahren empfohlen – nicht geeignet für Kinder un…»
- Produkt: Plüsch Kaiserpinguin 26 cm (ACTIVE, https://luxestyle.ch/products/plusch-kaiserpinguin-26-cm-fga17842, SKU fortura-17842) — Zuordnung: erste Zeile
- (+ 2 Hinweise, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 30.90, Shop CHF 32.90 («Plüsch Kaiserpinguin 26 cm», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Facebook reel · 2026-11-25 17:46 UTC · 49 Aufrufe
- Post: https://www.facebook.com/reel/3315392165333852/ · Zwilling: https://www.instagram.com/reel/DgLGVw1MQhp/
- Text: «Kleiner Cartoon-Dampfer 👀 «Kleiner Cartoon-Dampfer» — Dieser kleine, tragbare Dampfer ist ideal für den Einsatz zu Hause. CHF 15.90 · Grat…»
- Produkt: Kleiner Cartoon-Dampfer (ACTIVE, https://luxestyle.ch/products/kleiner-cartoon-dampfer-953088, SKU CJ-CJJT130154801AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 15.90, Shop CHF 17.90 («Kleiner Cartoon-Dampfer», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Facebook reel · 2026-10-18 20:17 UTC · 49 Aufrufe
- Post: https://www.facebook.com/reel/1403814541924377/
- Text: «Sportlicher Herren Hoodie mit Taschen ab CHF 21.90 · Gratis Versand ab CHF 50 · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/sportlicher-he…»
- Produkt: Sportlicher Herren Hoodie mit Taschen (ACTIVE, https://luxestyle.ch/products/sportlicher-herren-hoodie-mit-taschen-615200, SKU CJ-CJWY294926401AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 21.90 (ab), Shop CHF 25.90–29.90 («Sportlicher Herren Hoodie mit Taschen», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Instagram karussell · 2026-11-08 10:03 UTC · 46 Aufrufe
- Post: https://www.instagram.com/p/DfefwCPCPMy/
- Text: «Wichteln in Sicht und noch kein Geschenk für sie? 🎁 Ein Hochlandrind als Plüschtier, 25 cm gross – ein spezielles Kuscheltier, wer hat das…»
- Produkt: Plüsch Hochlandrind (ACTIVE, https://luxestyle.ch/products/plusch-hochlandrind-fga59641, SKU fortura-59641) — Zuordnung: erste Zeile
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 35.90, Shop CHF 36.90 («Plüsch Hochlandrind», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Facebook reel · 2026-11-16 18:07 UTC · 37 Aufrufe
- Post: https://www.facebook.com/reel/1130119220008240/
- Text: «Licht im Detail. Entdecke den Sternenlicht-Projektor und prüfe die gewünschte Ausführung auf der Produktseite: https://luxestyle.ch/product…»
- Produkt: Sternenlicht-Projektor für Schlafzimmer (ACTIVE, https://luxestyle.ch/products/sternenlicht-projektor-fur-schlafzimmer-732544, SKU CJSN139239101AZ) — Zuordnung: Link im Text
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-10-20 08:04 UTC gepostet: https://www.facebook.com/reel/932383226401475/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Instagram karussell · 2026-11-02 17:04 UTC · 37 Aufrufe
- Post: https://www.instagram.com/p/DfPzMzQjZWv/ · Zwilling: https://www.facebook.com/122102579637350792/posts/122150523675350792
- Text: «Wichteln mit Kindern ab 3 Jahren und Budget unter CHF 20? 🐼 Der Plüsch Panda ist 15 cm gross und für Kinder ab 3 Jahren empfohlen, ein Wic…»
- Produkt: Plüsch Panda 15 cm (ACTIVE, https://luxestyle.ch/products/plusch-panda-15-cm-fga25867, SKU fortura-25867) — Zuordnung: erste Zeile
- (+ 2 Hinweise, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 20.00, Shop CHF 23.90 («Plüsch Panda 15 cm», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Facebook reel · 2026-10-11 04:05 UTC · 37 Aufrufe
- Post: https://www.facebook.com/reel/1659130978984248/
- Text: «Wusstest du das schon? 👀 «360° drehbarer Laptop-Ständer für Tische» CHF 49.90 · Gratis Versand ab CHF 50 · Klarna & TWINT 🇨🇭 🔗 luxestyl…»
- Produkt: 360° drehbarer Laptop-Ständer für Tische (ACTIVE, https://luxestyle.ch/products/360-drehbarer-laptop-stander-fur-tische-152192, SKU CJ-1428221328070152192) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 49.90, Shop CHF 60.90 («360° drehbarer Laptop-Ständer für Tische», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Facebook reel · 2026-10-11 10:05 UTC · 30 Aufrufe
- Post: https://www.facebook.com/reel/1681703129979200/
- Text: «Wusstest du das schon? 👀 «Multicolor Lidschatten-Palette» — Diese vielseitige Lidschatten-Palette bietet eine umfassende Auswahl an Farbtö…»
- Produkt: Multicolor Lidschatten-Palette (ACTIVE, https://luxestyle.ch/products/multicolor-lidschatten-palette-942976, SKU CJ-1795753844194942976) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 36.90, Shop CHF 37.90 («Multicolor Lidschatten-Palette», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Facebook reel · 2026-10-20 10:15 UTC · 29 Aufrufe
- Post: https://www.facebook.com/reel/1420552990231131/
- Text: «Haltungs-Korrektor 👀 «Haltungs-Korrektor für Rücken und Schlüsselbein» — Dieser Haltungs-Korrektor unterstützt dich dabei, eine aufrechte …»
- Produkt: Haltungs-Korrektor für Rücken und Schlüsselbein (ACTIVE, https://luxestyle.ch/products/haltungs-korrektor-fur-rucken-und-schlusselbei-5da7b0, SKU CJ-CJYDQTJM00295-Black-L) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 15.90, Shop CHF 18.90 («Haltungs-Korrektor für Rücken und Schlüsselbein», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Instagram karussell · 2026-11-06 17:10 UTC · 27 Aufrufe
- Post: https://www.instagram.com/p/DfaHBaADcge/
- Text: «Noch ein Wichtelgeschenk für ein Kind ab 3 gesucht? 🏗️ Der Baggerarm ist voll funktionsfähig, der Aufsatz schwenkt um 360° und das Räumsch…»
- Produkt: JCB Mikrobagger 8010 CTS (ACTIVE, https://luxestyle.ch/products/jcb-mikrobagger-8010-cts-fga062003, SKU fortura-062003) — Zuordnung: erste Zeile
- **FEHLER PREIS:** Lockpreis: Caption CHF 26.90, Shop CHF 29.90 («JCB Mikrobagger 8010 CTS», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Facebook reel · 2026-10-19 18:16 UTC · 27 Aufrufe
- Post: https://www.facebook.com/reel/3428163517384067/
- Text: «Wusstest du das schon? 👀 «Faltbare Doppel-Futternäpfe für unterwegs» — Für die Fütterung deiner Haustiere unterwegs oder auf Reisen sind d…»
- Produkt: Faltbare Doppel-Futternäpfe für unterwegs (ACTIVE, https://luxestyle.ch/products/faltbare-doppel-futternapfe-fur-unterwegs-411328, SKU CJMY183864101AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 23.90, Shop CHF 27.90 («Faltbare Doppel-Futternäpfe für unterwegs», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Instagram karussell · 2026-11-05 11:16 UTC · 26 Aufrufe
- Post: https://www.instagram.com/p/DfW5ymJCil5/
- Text: «Fürs Wichteln oder als kleines Mitbringsel noch etwas Weiches gesucht? 🧸 Der graue Plüsch Waschbär (14 cm) wird zu einem speziellen Freund…»
- Produkt: Plüsch Waschbär (ACTIVE, https://luxestyle.ch/products/plusch-waschbar-fga41332, SKU fortura-41332) — Zuordnung: erste Zeile
- (+ 2 Hinweise, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 20.90, Shop CHF 24.90 («Plüsch Waschbär», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Instagram karussell · 2026-11-28 14:25 UTC · 24 Aufrufe
- Post: https://www.instagram.com/p/DgSduDtiP7B/
- Text: «Herren Kunstfellmantel mit Leopardenmuster · CHF 37.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür ehrli…»
- Produkt: Herren Kunstfellmantel mit Leopardenmuster (ACTIVE, https://luxestyle.ch/products/herren-kunstfellmantel-mit-leopardenmuster-614000, SKU CJ-CJYD295141901AZ) — Zuordnung: erste Zeile
- **FEHLER PREIS:** Lockpreis: Caption CHF 37.90, Shop CHF 38.90–41.90 («Herren Kunstfellmantel mit Leopardenmuster», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Instagram reel · 2026-11-14 14:06 UTC · 23 Aufrufe
- Post: https://www.instagram.com/reel/DfuYIc7gPGV/
- Text: «Wichtelgeschenk für sie gesucht? 🎁 Geflochtenes Leder in Schwarz, Blau oder Braun mit Hufeisen-Schnalle aus Edelstahl, Länge 20 oder 22 cm…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Instagram bild · 2026-11-30 18:51 UTC · 20 Aufrufe
- Post: https://www.instagram.com/p/DgYFqb5lZPx/
- Text: «Minimalistische Tischlampe mit Stoffabdeckung · CHF 171.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür e…»
- Produkt: Minimalistische Tischlampe mit Stoffabdeckung (DRAFT, nicht im Onlineshop, SKU CJSN149596202BY) — Zuordnung: erste Zeile
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PRODUKT:** Beworbenes Produkt «Minimalistische Tischlampe mit Stoffabdeckung» ist DRAFT, nicht im Onlineshop (Zuordnung: erste Zeile)  
  → Vorschlag: Produkt nicht kaufbar: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Instagram karussell · 2026-11-14 10:03 UTC · 20 Aufrufe
- Post: https://www.instagram.com/p/Dft8g1YjeOX/
- Text: «Wichtelgeschenk für ein Kind ab 4 Jahren gesucht? 🎁 Radfahrer mit Rennrad und Helm, Gliedmassen und Kopf sind beweglich, die Hände greifen…»
- Produkt: bworld Rennrad mit Radfahrer (ACTIVE, https://luxestyle.ch/products/bworld-rennrad-mit-radfahrer-fga063110, SKU fortura-063110) — Zuordnung: erste Zeile
- **FEHLER PREIS:** Lockpreis: Caption CHF 25.90, Shop CHF 28.90 («bworld Rennrad mit Radfahrer», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]
- **WARNUNG FORMAT:** Bild 424×484 — Breite unter 1080 (Medium 1/2)  
  → Vorschlag: unscharf: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]
- **WARNUNG FORMAT:** Bild 408×467 — Breite unter 1080 (Medium 2/2)  
  → Vorschlag: unscharf: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Instagram reel · 2026-11-11 08:03 UTC · 20 Aufrufe
- Post: https://www.instagram.com/reel/DfmAeS9Afbe/
- Text: «11.11. und noch keine Geschenkidee? 🎁 Fünf Geschenke bis CHF 30, jedes mit Preis und Lieferzeit: LED Tulpen-Planet (CHF 28.90), Retro-Voge…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Instagram karussell · 2026-12-02 21:38 UTC · 19 Aufrufe
- Post: https://www.instagram.com/p/DgdiYBFFXMF/
- Text: «Gusseisen Teekessel „Diamond“ 1000ml · CHF 46.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür ehrlich ang…»
- Produkt: Gusseisen Teekessel „Diamond“ 1000ml (ACTIVE, https://luxestyle.ch/products/gusseisen-teekessel-diamond-1000ml-622400, SKU CJYD234443201AZ) — Zuordnung: erste Zeile
- **FEHLER PREIS:** Lockpreis: Caption CHF 46.90, Shop CHF 47.90 («Gusseisen Teekessel „Diamond“ 1000ml», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Facebook reel · 2026-10-07 19:19 UTC · 19 Aufrufe
- Post: https://www.facebook.com/reel/959057663390581/
- Text: «Wusstest du das schon? 👀 «Matte Lippenmischung mit langer Haltbarkeit» — Diese Lippenmischung bietet ein mattes Finish und lässt sich leic…»
- Produkt: Matte Lippenmischung mit langer Haltbarkeit (ACTIVE, https://luxestyle.ch/products/matte-lippenmischung-mit-langer-haltbarkeit-035840, SKU CJYD204288101AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 23.90, Shop CHF 26.90 («Matte Lippenmischung mit langer Haltbarkeit», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Instagram bild · 2026-11-28 20:28 UTC · 18 Aufrufe
- Post: https://www.instagram.com/p/DgTHJ9yCCRT/
- Text: «Kinder-Winterschneeschuhe mit weicher Sohle · CHF 35.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür ehrl…»
- Produkt: Kinder-Winterschneeschuhe mit weicher Sohle (ACTIVE, https://luxestyle.ch/products/kinder-winterschneeschuhe-mit-weicher-sohle-615400, SKU CJ-CJYD331829004DW) — Zuordnung: erste Zeile
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 35.90, Shop CHF 36.90–38.90 («Kinder-Winterschneeschuhe mit weicher Sohle», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Instagram bild · 2026-11-24 22:08 UTC · 16 Aufrufe
- Post: https://www.instagram.com/p/DgI_hZMiihx/
- Text: «🍂 Herbst-Favorit Lässiger Kapuzenpullover für Damen · CHF 24.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, d…»
- Produkt: Lässiger Kapuzenpullover für Damen (ACTIVE, https://luxestyle.ch/products/lassiger-kapuzenpullover-fur-damen-612700, SKU CJ-CJWY276566601AZ) — Zuordnung: erste Zeile
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 24.90, Shop CHF 28.90 («Lässiger Kapuzenpullover für Damen», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-24 21:31 UTC gepostet: (geplant, Metricool 440859498)  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Instagram reel · 2026-11-16 18:09 UTC · 16 Aufrufe
- Post: https://www.instagram.com/reel/Dfz9umbEZMH/
- Text: «Licht im Detail. Entdecke den Sternenlicht-Projektor und prüfe die gewünschte Ausführung über den Link im Profil.»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Instagram reel · 2026-11-23 19:31 UTC · 15 Aufrufe
- Post: https://www.instagram.com/reel/DgGIxIMEVYf/
- Text: «Eine Rose, die leuchtet. 🌹 Eine Rose im Glascover mit warmem LED-Licht, in sechs Farben wählbar. Betrieb mit AAA-Batterie (nicht enthalten…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · TikTok video · 2026-11-24 18:24 UTC · 14 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7711790249768308001
- Text: «LED Nachtlicht 👀 «Ocean Wave Projektor LED Nachtlicht» — Tauche dein Zuhause in eine entspannende Unterwasserwelt mit dem Ocean Wave Proje…»
- Produkt: Ocean Wave Projektor LED Nachtlicht (ACTIVE, https://luxestyle.ch/products/ocean-wave-projektor-led-nachtlicht-33b26c, SKU CJ-CJJZLELE00014-Black upgra) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 19.90, Shop CHF 27.90–28.90 («Ocean Wave Projektor LED Nachtlicht», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · Instagram reel · 2026-11-24 19:31 UTC · 13 Aufrufe
- Post: https://www.instagram.com/reel/DgItj4-EyCB/
- Text: «Funkelnd, leicht und zeitlos. ✨ Das Tennisarmband mit dekorativem Besatz gibt es in Weiss oder Gold und in vier Grössen. Shop: luxestyle.ch…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · TikTok video · 2026-11-24 18:05 UTC · 13 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7711787381690518823
- Text: «LED Sensor-Lichtleiste 👀 «LED Sensor-Lichtleiste» — Diese LED Sensor-Lichtleiste ist ein vielseitiges Trend-Produkt, das für seine praktis…»
- Produkt: LED Sensor-Lichtleiste (ACTIVE, https://luxestyle.ch/products/led-sensor-lichtleiste-5e2d3d, SKU CJ-CJJZLELE00235-Cold light ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 14.90 (ab), Shop CHF 15.90–88.90 («LED Sensor-Lichtleiste», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-11-24 13:00 UTC · 12 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7711707348577815841
- Text: «Funkelnd, leicht und zeitlos. ✨ Das Tennisarmband mit dekorativem Besatz gibt es in Weiss oder Gold und in vier Grössen. Shop: luxestyle.ch…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · Facebook reel · 2026-11-14 14:03 UTC · 12 Aufrufe
- Post: https://www.facebook.com/reel/2152756682106461/ · Zwilling: https://www.instagram.com/reel/DfuYIc7gPGV/
- Text: «Wichtelgeschenk für sie gesucht? 🎁 Geflochtenes Leder in Schwarz, Blau oder Braun mit Hufeisen-Schnalle aus Edelstahl, Länge 20 oder 22 cm…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Facebook reel · 2026-10-08 08:06 UTC · 11 Aufrufe
- Post: https://www.facebook.com/reel/1411403190511856/
- Text: «Wusstest du das schon? 👀 «Feuchtigkeitsspendender Lippen-Gloss» — Ein transparenter Lippen-Gloss, der Feuchtigkeit spendet und die Lippen …»
- Produkt: Feuchtigkeitsspendender Lippen-Gloss (ACTIVE, https://luxestyle.ch/products/feuchtigkeitsspendender-lippen-gloss-699520, SKU CJYD195199801AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 23.90, Shop CHF 26.90 («Feuchtigkeitsspendender Lippen-Gloss», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Instagram karussell · 2026-12-01 15:34 UTC · 10 Aufrufe
- Post: https://www.instagram.com/p/DgaT_P-CGQ3/
- Text: «Eleganter Kerzenhalter Gold-Marmor · CHF 87.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür ehrlich anges…»
- Produkt: Eleganter Kerzenhalter Gold-Marmor (ACTIVE, https://luxestyle.ch/products/eleganter-kerzenhalter-gold-marmor-638400, SKU CJ-2602141219251638400) — Zuordnung: erste Zeile
- **FEHLER PREIS:** Lockpreis: Caption CHF 87.90, Shop CHF 89.90 («Eleganter Kerzenhalter Gold-Marmor», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Instagram bild · 2026-12-01 16:33 UTC · 9 Aufrufe
- Post: https://www.instagram.com/p/DgaarpGiAVj/
- Text: «Transparente Acryl-Tischlampe mit Touch-Steuerung · CHF 37.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafü…»
- Produkt: Transparente Acryl-Tischlampe mit Touch-Steuerung (ACTIVE, https://luxestyle.ch/products/transparente-acryl-tischlampe-mit-touch-steuer-215104, SKU CJSN113047001AZ) — Zuordnung: erste Zeile
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 37.90, Shop CHF 38.90–39.90 («Transparente Acryl-Tischlampe mit Touch-Steuerung», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Instagram reel · 2026-12-03 17:14 UTC · 8 Aufrufe
- Post: https://www.instagram.com/reel/DgfpCrchlJQ/
- Text: «Verstellbares Armband 👀 «Verstellbares Armband mit Süsswasserperlen» — Für den Alltag, wenn du dein Outfit dezent akzentuieren möchtest, i…»
- Produkt: Verstellbares Armband mit hellen Perlen (ACTIVE, https://luxestyle.ch/products/verstellbares-armband-mit-susswasserperlen-375488, SKU CJSL119079801AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 18.90–23.90 («Verstellbares Armband mit hellen Perlen», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Facebook album · 2026-11-13 11:15 UTC · 8 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122152968393350792 · Zwilling: https://www.instagram.com/p/DfrgKNZiF-m/
- Text: «Ein Plüschtier für Kinder ab 3 Jahren? 🐧 Der Plüsch Kaiserpinguin ist 26 cm gross und ab 3 Jahren empfohlen – nicht geeignet für Kinder un…»
- Produkt: Plüsch Kaiserpinguin 26 cm (ACTIVE, https://luxestyle.ch/products/plusch-kaiserpinguin-26-cm-fga17842, SKU fortura-17842) — Zuordnung: erste Zeile
- (+ 2 Hinweise, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 30.90, Shop CHF 32.90 («Plüsch Kaiserpinguin 26 cm», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Facebook reel · 2026-11-17 19:04 UTC · 6 Aufrufe
- Post: https://www.facebook.com/reel/1810576186820157/ · Zwilling: https://www.instagram.com/reel/Df2pCebjIRK/
- Text: «Zucchini wird zu Spiralen. 🥒 Der 3-in-1 Gemüsehobel hobelt, schneidet und zerkleinert, mit Saugfuss für mehr Stabilität und drei Edelstahl…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Facebook reel · 2026-11-18 09:06 UTC · 5 Aufrufe
- Post: https://www.facebook.com/reel/1170411215638982/ · Zwilling: https://www.instagram.com/reel/Df4JbXMFFpv/
- Text: «Knoblauch und Zwiebeln per Druck hacken: der Knoblauch- und Zwiebelhacker arbeitet mit einem einfachen Druckmechanismus. Er zerkleinert Zwi…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Facebook album · 2026-11-14 10:02 UTC · 5 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122153165379350792 · Zwilling: https://www.instagram.com/p/Dft8g1YjeOX/
- Text: «Wichtelgeschenk für ein Kind ab 4 Jahren gesucht? 🎁 Radfahrer mit Rennrad und Helm, Gliedmassen und Kopf sind beweglich, die Hände greifen…»
- Produkt: bworld Rennrad mit Radfahrer (ACTIVE, https://luxestyle.ch/products/bworld-rennrad-mit-radfahrer-fga063110, SKU fortura-063110) — Zuordnung: erste Zeile
- **FEHLER PREIS:** Lockpreis: Caption CHF 25.90, Shop CHF 28.90 («bworld Rennrad mit Radfahrer», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]
- **WARNUNG FORMAT:** Bild 424×484 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2)  
  → Vorschlag: unscharf: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]
- **WARNUNG FORMAT:** Bild 408×467 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 2/2)  
  → Vorschlag: unscharf: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Facebook reel · 2026-11-21 19:31 UTC · 4 Aufrufe
- Post: https://www.facebook.com/reel/1127606873213670/ · Zwilling: https://www.instagram.com/reel/DgA_KbCHL02/
- Text: «Wasser, das zu schweben scheint. 💧 Beim Anti-Gravitations-Duftbefeuchter scheinen die Tropfen langsam nach oben zu fliessen, dazu befeucht…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-05 17:11 UTC gepostet: https://www.facebook.com/reel/1651496333243305/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Facebook album · 2026-11-08 10:02 UTC · 4 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122151902703350792 · Zwilling: https://www.instagram.com/p/DfefwCPCPMy/
- Text: «Wichteln in Sicht und noch kein Geschenk für sie? 🎁 Ein Hochlandrind als Plüschtier, 25 cm gross – ein spezielles Kuscheltier, wer hat das…»
- Produkt: Plüsch Hochlandrind (ACTIVE, https://luxestyle.ch/products/plusch-hochlandrind-fga59641, SKU fortura-59641) — Zuordnung: erste Zeile
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 35.90, Shop CHF 36.90 («Plüsch Hochlandrind», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Facebook album · 2026-11-06 17:09 UTC · 4 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122151516747350792 · Zwilling: https://www.instagram.com/p/DfaHBaADcge/
- Text: «Noch ein Wichtelgeschenk für ein Kind ab 3 gesucht? 🏗️ Der Baggerarm ist voll funktionsfähig, der Aufsatz schwenkt um 360° und das Räumsch…»
- Produkt: JCB Mikrobagger 8010 CTS (ACTIVE, https://luxestyle.ch/products/jcb-mikrobagger-8010-cts-fga062003, SKU fortura-062003) — Zuordnung: erste Zeile
- **FEHLER PREIS:** Lockpreis: Caption CHF 26.90, Shop CHF 29.90 («JCB Mikrobagger 8010 CTS», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Pinterest pin · 2026-11-25 04:47 UTC · 3 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645586563142/
- Text: «🍂 Herbst-Favorit Lässiger Kapuzenpullover für Damen · CHF 24.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, d…»
- Produkt: Lässiger Kapuzenpullover für Damen (ACTIVE, https://luxestyle.ch/products/lassiger-kapuzenpullover-fur-damen-612700, SKU CJ-CJWY276566601AZ) — Zuordnung: erste Zeile
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 24.90, Shop CHF 28.90 («Lässiger Kapuzenpullover für Damen», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### FEHLER · Pinterest pin · 2026-11-07 04:47 UTC · 3 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645585109379/
- Text: «Noch ein Wichtelgeschenk für ein Kind ab 3 gesucht? 🏗️ Der Baggerarm ist voll funktionsfähig, der Aufsatz schwenkt um 360° und das Räumsch…»
- Produkt: JCB Mikrobagger 8010 CTS (ACTIVE, https://luxestyle.ch/products/jcb-mikrobagger-8010-cts-fga062003, SKU fortura-062003) — Zuordnung: erste Zeile
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 26.90, Shop CHF 29.90 («JCB Mikrobagger 8010 CTS», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### FEHLER · Facebook bild · 2026-10-06 16:34 UTC · 3 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122143921845350792
- Text: «🍂 Herbst-Favorit Französische Bulldogge Tasse · CHF 51.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür e…»
- Produkt: Französische Bulldogge Tasse (ACTIVE, https://luxestyle.ch/products/franzosische-bulldogge-tasse-541824, SKU CJYD180671201AZ) — Zuordnung: Link im Text
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 51.90, Shop CHF 60.90 («Französische Bulldogge Tasse», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Pinterest pin · 2026-11-29 04:46 UTC · 2 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645586881921/
- Text: «Kinder-Winterschneeschuhe mit weicher Sohle · CHF 35.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür ehrl…»
- Produkt: Kinder-Winterschneeschuhe mit weicher Sohle (ACTIVE, https://luxestyle.ch/products/kinder-winterschneeschuhe-mit-weicher-sohle-615400, SKU CJ-CJYD331829004DW) — Zuordnung: erste Zeile
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 35.90, Shop CHF 36.90–38.90 («Kinder-Winterschneeschuhe mit weicher Sohle», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### FEHLER · Facebook reel · 2026-11-22 19:31 UTC · 2 Aufrufe
- Post: https://www.facebook.com/reel/1159321203228440/ · Zwilling: https://www.instagram.com/reel/DgDj-JsDr5m/
- Text: «Wassersäulen, die leuchten. 🎶 Der LED-Wasser-Speaker lässt farbige Fontänen sprudeln, mit zwei Lautsprechern und 3.5-mm-Anschluss. Im Vide…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-07 17:09 UTC gepostet: https://www.facebook.com/reel/908936765536062/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Facebook reel · 2026-11-11 08:03 UTC · 2 Aufrufe
- Post: https://www.facebook.com/reel/1020905711027186/ · Zwilling: https://www.instagram.com/reel/DfmAeS9Afbe/
- Text: «11.11. und noch keine Geschenkidee? 🎁 Fünf Geschenke bis CHF 30, jedes mit Preis und Lieferzeit: LED Tulpen-Planet (CHF 28.90), Retro-Voge…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Facebook reel · 2026-10-20 18:16 UTC · 2 Aufrufe
- Post: https://www.facebook.com/reel/3021707761505821/
- Text: «Fitness Leggings 👀 «Fitness Leggings mit Po-Push-up Effekt» — Diese Fitness Leggings sind ein absolutes Trend-Produkt und ideal für Yoga, …»
- Produkt: Fitness Leggings mit Po-Push-up Effekt (ACTIVE, https://luxestyle.ch/products/fitness-leggings-mit-po-push-up-effekt-609216, SKU CJ-CJJS109445501AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 14.90 (ab), Shop CHF 19.90–26.90 («Fitness Leggings mit Po-Push-up Effekt», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Facebook reel · 2026-11-23 19:31 UTC · 1 Aufrufe
- Post: https://www.facebook.com/reel/1119757074237666/ · Zwilling: https://www.instagram.com/reel/DgGIxIMEVYf/
- Text: «Eine Rose, die leuchtet. 🌹 Eine Rose im Glascover mit warmem LED-Licht, in sechs Farben wählbar. Betrieb mit AAA-Batterie (nicht enthalten…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Pinterest pin · 2026-11-15 04:47 UTC · 1 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645585762270/
- Text: «Wichtelgeschenk für ein Kind ab 4 Jahren gesucht? 🎁 Radfahrer mit Rennrad und Helm, Gliedmassen und Kopf sind beweglich, die Hände greifen…»
- Produkt: bworld Rennrad mit Radfahrer (ACTIVE, https://luxestyle.ch/products/bworld-rennrad-mit-radfahrer-fga063110, SKU fortura-063110) — Zuordnung: erste Zeile
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 25.90, Shop CHF 28.90 («bworld Rennrad mit Radfahrer», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### FEHLER · Facebook reel · 2026-10-21 18:16 UTC · 1 Aufrufe
- Post: https://www.facebook.com/reel/1794971765050244/
- Text: «Flared Jumpsuit 👀 «Ärmelloser flared Jumpsuit für Yoga & Fitness» — Dieser ärmellose Jumpsuit mit ausgestelltem Bein ist ein echtes Trend-…»
- Produkt: Ärmelloser flared Jumpsuit für Yoga & Fitness (ACTIVE, https://luxestyle.ch/products/armelloser-flared-jumpsuit-fur-yoga-fitness-735168, SKU CJ-CJTZ200810301AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 14.90 (ab), Shop CHF 19.90–22.90 («Ärmelloser flared Jumpsuit für Yoga & Fitness», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Facebook bild · 2026-10-06 10:28 UTC · 1 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122143842081350792
- Text: «🍂 Herbst-Favorit Warme, wasserdichte High-Top Winterschuhe für Damen · CHF 30.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung …»
- Produkt: Warme, wasserdichte High-Top Winterschuhe für Damen (ACTIVE, https://luxestyle.ch/products/warme-wasserdichte-high-top-winterschuhe-fur-d-825024, SKU CJ-CJPB157107601AZ) — Zuordnung: Link im Text
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 30.90, Shop CHF 32.90–35.90 («Warme, wasserdichte High-Top Winterschuhe für Damen», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Instagram video · 2026-12-03 18:05 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DgfpCrchlJQ/ · Zwilling: https://facebook.com/reel/2972546943099374
- Text: «Verstellbares Armband 👀 «Verstellbares Armband mit Süsswasserperlen» — Für den Alltag, wenn du dein Outfit dezent akzentuieren möchtest, i…»
- Produkt: Verstellbares Armband mit hellen Perlen (ACTIVE, https://luxestyle.ch/products/verstellbares-armband-mit-susswasserperlen-375488, SKU CJSL119079801AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 18.90–23.90 («Verstellbares Armband mit hellen Perlen», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-03 17:14 UTC gepostet: https://www.instagram.com/reel/DgfpCrchlJQ/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Facebook video · 2026-12-03 18:05 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/2972546943099374 · Zwilling: https://www.instagram.com/reel/DgfpCrchlJQ/
- Text: «Verstellbares Armband 👀 «Verstellbares Armband mit Süsswasserperlen» — Für den Alltag, wenn du dein Outfit dezent akzentuieren möchtest, i…»
- Produkt: Verstellbares Armband mit hellen Perlen (ACTIVE, https://luxestyle.ch/products/verstellbares-armband-mit-susswasserperlen-375488, SKU CJSL119079801AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 18.90–23.90 («Verstellbares Armband mit hellen Perlen», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: FB-API POST /{post-id} message=… [Q1]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-03 17:15 UTC gepostet: https://www.facebook.com/reel/2972546943099374/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Facebook reel · 2026-12-03 17:15 UTC · 0 Aufrufe
- Post: https://www.facebook.com/reel/2972546943099374/ · Zwilling: https://www.instagram.com/reel/DgfpCrchlJQ/
- Text: «Verstellbares Armband 👀 «Verstellbares Armband mit Süsswasserperlen» — Für den Alltag, wenn du dein Outfit dezent akzentuieren möchtest, i…»
- Produkt: Verstellbares Armband mit hellen Perlen (ACTIVE, https://luxestyle.ch/products/verstellbares-armband-mit-susswasserperlen-375488, SKU CJSL119079801AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 18.90–23.90 («Verstellbares Armband mit hellen Perlen», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · YouTube video · 2026-12-03 16:05 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/I8kqOnLZ0rY
- Text: «Kristallperlenarmband 👀 «Kristallperlenarmband mit Sieben Chakren» — Für deine tägliche Chakra‑Ausbalancierung bietet das Armband klare Or…»
- Produkt: Kristallperlenarmband mit Sieben Chakren (ACTIVE, https://luxestyle.ch/products/kristallperlenarmband-mit-sieben-chakren-67f1c6, SKU CJZBLXSL01116-Seven chakras) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 36.90, Shop CHF 37.90–58.90 («Kristallperlenarmband mit Sieben Chakren», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

### FEHLER · Instagram bild · 2026-12-02 22:36 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DgdiYBFFXMF/
- Text: «Gusseisen Teekessel „Diamond“ 1000ml · CHF 46.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür ehrlich ang…»
- Produkt: Gusseisen Teekessel „Diamond“ 1000ml (ACTIVE, https://luxestyle.ch/products/gusseisen-teekessel-diamond-1000ml-622400, SKU CJYD234443201AZ) — Zuordnung: erste Zeile
- **FEHLER PREIS:** Lockpreis: Caption CHF 46.90, Shop CHF 47.90 («Gusseisen Teekessel „Diamond“ 1000ml», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Pinterest pin · 2026-12-02 05:06 UTC · 0 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645587117193/
- Text: «Dumpling-Maschine 👀 «Elektrische Dumpling-Maschine» — Für die schnelle Zubereitung von Teigtaschen in der eigenen Küche. CHF 33.90 · Grati…»
- Produkt: Elektrische Dumpling-Maschine (ACTIVE, https://luxestyle.ch/products/elektrische-dumpling-maschine-542976, SKU CJ-1633063470524542976) — Zuordnung: Link im Text
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 33.90, Shop CHF 34.90 («Elektrische Dumpling-Maschine», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### FEHLER · YouTube video · 2026-12-02 05:05 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/ZwEgEgJkz6Y
- Text: «Wusstest du das schon? 👀 «Wassergetriebene Rotationsreinigungsbürste» — Alle Teile, inklusive der drehbaren Köpfe, sind demontierbar. CHF …»
- Produkt: Wassergetriebene Rotationsreinigungsbürste (ACTIVE, https://luxestyle.ch/products/wassergetriebene-rotationsreinigungsburste-3c3f9f, SKU CJ-7B78A943-CC3B-4DA9-B9DA-A) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 23.90, Shop CHF 26.90 («Wassergetriebene Rotationsreinigungsbürste», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

### FEHLER · Pinterest pin · 2026-12-02 04:46 UTC · 0 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645587116349/
- Text: «Transparente Acryl-Tischlampe mit Touch-Steuerung · CHF 37.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafü…»
- Produkt: Transparente Acryl-Tischlampe mit Touch-Steuerung (ACTIVE, https://luxestyle.ch/products/transparente-acryl-tischlampe-mit-touch-steuer-215104, SKU CJSN113047001AZ) — Zuordnung: erste Zeile
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 37.90, Shop CHF 38.90–39.90 («Transparente Acryl-Tischlampe mit Touch-Steuerung», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### FEHLER · Pinterest pin · 2026-12-02 04:46 UTC · 0 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645587116350/
- Text: «Eleganter Kerzenhalter Gold-Marmor · CHF 87.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür ehrlich anges…»
- Produkt: Eleganter Kerzenhalter Gold-Marmor (ACTIVE, https://luxestyle.ch/products/eleganter-kerzenhalter-gold-marmor-638400, SKU CJ-2602141219251638400) — Zuordnung: erste Zeile
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 87.90, Shop CHF 89.90 («Eleganter Kerzenhalter Gold-Marmor», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### FEHLER · Instagram video · 2026-12-01 18:35 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/Dgah9yYp20j/ · Zwilling: https://facebook.com/reel/1868604404277345
- Text: «Dumpling-Maschine 👀 «Elektrische Dumpling-Maschine» — Für die schnelle Zubereitung von Teigtaschen in der eigenen Küche. CHF 33.90 · Grati…»
- Produkt: Elektrische Dumpling-Maschine (ACTIVE, https://luxestyle.ch/products/elektrische-dumpling-maschine-542976, SKU CJ-1633063470524542976) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 33.90, Shop CHF 34.90 («Elektrische Dumpling-Maschine», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-01 17:36 UTC gepostet: https://www.instagram.com/reel/Dgah9yYp20j/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Facebook video · 2026-12-01 18:35 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1868604404277345 · Zwilling: https://www.instagram.com/reel/Dgah9yYp20j/
- Text: «Dumpling-Maschine 👀 «Elektrische Dumpling-Maschine» — Für die schnelle Zubereitung von Teigtaschen in der eigenen Küche. CHF 33.90 · Grati…»
- Produkt: Elektrische Dumpling-Maschine (ACTIVE, https://luxestyle.ch/products/elektrische-dumpling-maschine-542976, SKU CJ-1633063470524542976) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 33.90, Shop CHF 34.90 («Elektrische Dumpling-Maschine», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: FB-API POST /{post-id} message=… [Q1]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-01 17:36 UTC gepostet: https://www.facebook.com/reel/1868604404277345/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Instagram bild · 2026-12-01 17:31 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DgaarpGiAVj/
- Text: «Transparente Acryl-Tischlampe mit Touch-Steuerung · CHF 37.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafü…»
- Produkt: Transparente Acryl-Tischlampe mit Touch-Steuerung (ACTIVE, https://luxestyle.ch/products/transparente-acryl-tischlampe-mit-touch-steuer-215104, SKU CJSN113047001AZ) — Zuordnung: erste Zeile
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 37.90, Shop CHF 38.90–39.90 («Transparente Acryl-Tischlampe mit Touch-Steuerung», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-01 16:33 UTC gepostet: https://www.instagram.com/p/DgaarpGiAVj/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Instagram bild · 2026-12-01 16:33 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DgaT_P-CGQ3/
- Text: «Eleganter Kerzenhalter Gold-Marmor · CHF 87.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür ehrlich anges…»
- Produkt: Eleganter Kerzenhalter Gold-Marmor (ACTIVE, https://luxestyle.ch/products/eleganter-kerzenhalter-gold-marmor-638400, SKU CJ-2602141219251638400) — Zuordnung: erste Zeile
- **FEHLER PREIS:** Lockpreis: Caption CHF 87.90, Shop CHF 89.90 («Eleganter Kerzenhalter Gold-Marmor», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Instagram bild · 2026-12-01 12:23 UTC · n/a Aufrufe · GEPLANT (ERROR (The media could not be fetched from this URI: https://cdn.shopify.com/s/files/1/0943/6856/3585/files/1a9f1610-685d-4498-bb65-7a47f9990e6e_water.jpg?v=1795875923&format=pjpg&width=1080.Please check the limitations section in our development document for more information: https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-user/media#creating))
- Post: (geplant, Metricool 449228178)
- Text: «Fell-Schnüffelmatte für Hunde · CHF 16.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür ehrlich angeschrie…»
- Produkt: Fell-Schnüffelmatte für Hunde (ACTIVE, https://luxestyle.ch/products/fell-schnuffelmatte-fur-hunde-623200, SKU CJ-2611130912331623200) — Zuordnung: erste Zeile
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 17.90 («Fell-Schnüffelmatte für Hunde», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-01 11:16 UTC gepostet: (geplant, Metricool 449140365)  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Instagram bild · 2026-12-01 11:16 UTC · n/a Aufrufe · GEPLANT (ERROR (The media could not be fetched from this URI: https://cdn.shopify.com/s/files/1/0943/6856/3585/files/1a9f1610-685d-4498-bb65-7a47f9990e6e_water.jpg?v=1795875923&format=pjpg&width=1080.Please check the limitations section in our development document for more information: https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-user/media#creating))
- Post: (geplant, Metricool 449140365)
- Text: «Fell-Schnüffelmatte für Hunde · CHF 16.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür ehrlich angeschrie…»
- Produkt: Fell-Schnüffelmatte für Hunde (ACTIVE, https://luxestyle.ch/products/fell-schnuffelmatte-fur-hunde-623200, SKU CJ-2611130912331623200) — Zuordnung: erste Zeile
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 17.90 («Fell-Schnüffelmatte für Hunde», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Pinterest pin · 2026-12-01 04:47 UTC · 0 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645587044142/
- Text: «Minimalistische Tischlampe mit Stoffabdeckung · CHF 171.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür e…»
- Produkt: Minimalistische Tischlampe mit Stoffabdeckung (DRAFT, nicht im Onlineshop, SKU CJSN149596202BY) — Zuordnung: erste Zeile
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PRODUKT:** Beworbenes Produkt «Minimalistische Tischlampe mit Stoffabdeckung» ist DRAFT, nicht im Onlineshop (Zuordnung: erste Zeile)  
  → Vorschlag: Produkt nicht kaufbar: löschen und sauber neu posten. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### FEHLER · Instagram bild · 2026-11-30 19:50 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DgYFqb5lZPx/
- Text: «Minimalistische Tischlampe mit Stoffabdeckung · CHF 171.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür e…»
- Produkt: Minimalistische Tischlampe mit Stoffabdeckung (DRAFT, nicht im Onlineshop, SKU CJSN149596202BY) — Zuordnung: erste Zeile
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PRODUKT:** Beworbenes Produkt «Minimalistische Tischlampe mit Stoffabdeckung» ist DRAFT, nicht im Onlineshop (Zuordnung: erste Zeile)  
  → Vorschlag: Produkt nicht kaufbar: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-30 18:51 UTC gepostet: https://www.instagram.com/p/DgYFqb5lZPx/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Pinterest pin · 2026-11-29 04:46 UTC · 0 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645586881923/
- Text: «Herren Kunstfellmantel mit Leopardenmuster · CHF 37.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür ehrli…»
- Produkt: Herren Kunstfellmantel mit Leopardenmuster (ACTIVE, https://luxestyle.ch/products/herren-kunstfellmantel-mit-leopardenmuster-614000, SKU CJ-CJYD295141901AZ) — Zuordnung: erste Zeile
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 37.90, Shop CHF 38.90–41.90 («Herren Kunstfellmantel mit Leopardenmuster», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### FEHLER · Instagram bild · 2026-11-28 21:27 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DgTHJ9yCCRT/
- Text: «Kinder-Winterschneeschuhe mit weicher Sohle · CHF 35.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür ehrl…»
- Produkt: Kinder-Winterschneeschuhe mit weicher Sohle (ACTIVE, https://luxestyle.ch/products/kinder-winterschneeschuhe-mit-weicher-sohle-615400, SKU CJ-CJYD331829004DW) — Zuordnung: erste Zeile
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 35.90, Shop CHF 36.90–38.90 («Kinder-Winterschneeschuhe mit weicher Sohle», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-28 20:28 UTC gepostet: https://www.instagram.com/p/DgTHJ9yCCRT/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Instagram bild · 2026-11-28 15:23 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DgSduDtiP7B/
- Text: «Herren Kunstfellmantel mit Leopardenmuster · CHF 37.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür ehrli…»
- Produkt: Herren Kunstfellmantel mit Leopardenmuster (ACTIVE, https://luxestyle.ch/products/herren-kunstfellmantel-mit-leopardenmuster-614000, SKU CJ-CJYD295141901AZ) — Zuordnung: erste Zeile
- **FEHLER PREIS:** Lockpreis: Caption CHF 37.90, Shop CHF 38.90–41.90 («Herren Kunstfellmantel mit Leopardenmuster», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Instagram video · 2026-11-26 19:19 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DgNvH4dJvhY/
- Text: «Latex Maske Schweinekopf CHF 31.90 · Gratis Versand ab CHF 50 · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/latex-maske-schweinekopf-fgabo…»
- Produkt: Latex Maske Schweinekopf (ACTIVE, https://luxestyle.ch/products/latex-maske-schweinekopf-fgabo97519, SKU fortura-BO97519) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 31.90, Shop CHF 32.90 («Latex Maske Schweinekopf», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Facebook video · 2026-11-26 19:19 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1108590102215564
- Text: «Latex Maske Schweinekopf CHF 31.90 · Gratis Versand ab CHF 50 · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/latex-maske-schweinekopf-fgabo…»
- Produkt: Latex Maske Schweinekopf (ACTIVE, https://luxestyle.ch/products/latex-maske-schweinekopf-fgabo97519, SKU fortura-BO97519) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 31.90, Shop CHF 32.90 («Latex Maske Schweinekopf», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: FB-API POST /{post-id} message=… [Q1]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-26 18:20 UTC gepostet: https://www.facebook.com/reel/1108590102215564/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Pinterest pin · 2026-11-26 05:27 UTC · 0 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645586639829/
- Text: «Kleiner Cartoon-Dampfer 👀 «Kleiner Cartoon-Dampfer» — Dieser kleine, tragbare Dampfer ist ideal für den Einsatz zu Hause. CHF 15.90 · Grat…»
- Produkt: Kleiner Cartoon-Dampfer (ACTIVE, https://luxestyle.ch/products/kleiner-cartoon-dampfer-953088, SKU CJ-CJJT130154801AZ) — Zuordnung: Link im Text
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 15.90, Shop CHF 17.90 («Kleiner Cartoon-Dampfer», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### FEHLER · Pinterest pin · 2026-11-26 05:17 UTC · 0 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645586639385/
- Text: «Dreifach-Ladegerät 👀 «Dreifach-Ladegerät» — Das Dreifach-Ladegerät ist ein vielseitiges Zubehör für dein Smartphone. ab CHF 14.90 · Gratis…»
- Produkt: Dreifach-Ladegerät (ACTIVE, https://luxestyle.ch/products/dreifach-ladegerat-366912, SKU CJ-CJJT160595101AZ) — Zuordnung: Link im Text
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 14.90 (ab), Shop CHF 18.90–21.90 («Dreifach-Ladegerät», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### FEHLER · Instagram video · 2026-11-25 18:45 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DgLGVw1MQhp/ · Zwilling: https://facebook.com/reel/3315392165333852
- Text: «Kleiner Cartoon-Dampfer 👀 «Kleiner Cartoon-Dampfer» — Dieser kleine, tragbare Dampfer ist ideal für den Einsatz zu Hause. CHF 15.90 · Grat…»
- Produkt: Kleiner Cartoon-Dampfer (ACTIVE, https://luxestyle.ch/products/kleiner-cartoon-dampfer-953088, SKU CJ-CJJT130154801AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 15.90, Shop CHF 17.90 («Kleiner Cartoon-Dampfer», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-25 17:46 UTC gepostet: https://www.instagram.com/reel/DgLGVw1MQhp/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Facebook video · 2026-11-25 18:45 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/3315392165333852 · Zwilling: https://www.instagram.com/reel/DgLGVw1MQhp/
- Text: «Kleiner Cartoon-Dampfer 👀 «Kleiner Cartoon-Dampfer» — Dieser kleine, tragbare Dampfer ist ideal für den Einsatz zu Hause. CHF 15.90 · Grat…»
- Produkt: Kleiner Cartoon-Dampfer (ACTIVE, https://luxestyle.ch/products/kleiner-cartoon-dampfer-953088, SKU CJ-CJJT130154801AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 15.90, Shop CHF 17.90 («Kleiner Cartoon-Dampfer», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: FB-API POST /{post-id} message=… [Q1]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-25 17:46 UTC gepostet: https://www.facebook.com/reel/3315392165333852/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · YouTube video · 2026-11-25 16:55 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/aQyMKFGcSiI
- Text: «Handpoliert 👀 «Acacia-Snackplatte Handpoliert» — Die Acacia-Snackplatte ist eine handgefertigte, aus natürlicher Akazienholz gefertigte Sn…»
- Produkt: Acacia-Snackplatte Handpoliert (ACTIVE, https://luxestyle.ch/products/acacia-snackplatte-handpoliert-433600, SKU CJ-CJVR105755601AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 14.90 (ab), Shop CHF 19.90–69.90 («Acacia-Snackplatte Handpoliert», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

### FEHLER · Instagram video · 2026-11-25 10:05 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DgKLDwFhH2H/ · Zwilling: https://facebook.com/reel/1046219018530122
- Text: «Dreifach-Ladegerät 👀 «Dreifach-Ladegerät» — Das Dreifach-Ladegerät ist ein vielseitiges Zubehör für dein Smartphone. ab CHF 14.90 · Gratis…»
- Produkt: Dreifach-Ladegerät (ACTIVE, https://luxestyle.ch/products/dreifach-ladegerat-366912, SKU CJ-CJJT160595101AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 14.90 (ab), Shop CHF 18.90–21.90 («Dreifach-Ladegerät», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-25 09:11 UTC gepostet: https://www.instagram.com/reel/DgKLDwFhH2H/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Facebook video · 2026-11-25 10:05 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1046219018530122 · Zwilling: https://www.instagram.com/reel/DgKLDwFhH2H/
- Text: «Dreifach-Ladegerät 👀 «Dreifach-Ladegerät» — Das Dreifach-Ladegerät ist ein vielseitiges Zubehör für dein Smartphone. ab CHF 14.90 · Gratis…»
- Produkt: Dreifach-Ladegerät (ACTIVE, https://luxestyle.ch/products/dreifach-ladegerat-366912, SKU CJ-CJJT160595101AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 14.90 (ab), Shop CHF 18.90–21.90 («Dreifach-Ladegerät», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: FB-API POST /{post-id} message=… [Q1]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-25 09:08 UTC gepostet: https://www.facebook.com/reel/1046219018530122/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · YouTube video · 2026-11-25 10:05 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/9F10xwQTgyo
- Text: «Biegbare Auto-Halterung 👀 «Magnetische biegbare Auto-Halterung mit 15W Wireless Charger» — Diese magnetische Handyhalterung mit integriert…»
- Produkt: Magnetische biegbare Auto-Halterung mit 15W Wireless Charger (ACTIVE, https://luxestyle.ch/products/magnetische-biegbare-auto-halterung-mit-15w-wi-305664, SKU CJ-CJSJ179397501AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 20.90 (ab), Shop CHF 23.90–46.90 («Magnetische biegbare Auto-Halterung mit 15W Wireless Charger», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

### FEHLER · Pinterest pin · 2026-11-25 05:04 UTC · 0 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645586563840/
- Text: «Lenkrad-Tisch 👀 «Lenkrad-Tisch für unterwegs» — Dieser multifunktionale Lenkrad-Tisch ist dein idealer Begleiter für unterwegs. CHF 19.90 …»
- Produkt: Lenkrad-Tisch für unterwegs (ACTIVE, https://luxestyle.ch/products/lenkrad-tisch-fur-unterwegs-8f43ff, SKU CJ-CJQCNBFX00015-black) — Zuordnung: Link im Text
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 19.90, Shop CHF 23.90 («Lenkrad-Tisch für unterwegs», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### FEHLER · Pinterest pin · 2026-11-25 04:52 UTC · 0 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645586563409/
- Text: «Krone Seekönigin CHF 30.90 · Gratis Versand ab CHF 50 · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/krone-seekonigin-fgabo64556 (Link in B…»
- Produkt: Krone Seekönigin (DRAFT, nicht im Onlineshop, SKU fortura-BO64556) — Zuordnung: Link im Text
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PRODUKT:** Beworbenes Produkt «Krone Seekönigin» ist DRAFT, nicht im Onlineshop (Zuordnung: Link im Text)  
  → Vorschlag: Produkt nicht kaufbar: löschen und sauber neu posten. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### FEHLER · Instagram bild · 2026-11-24 23:07 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DgI_hZMiihx/
- Text: «🍂 Herbst-Favorit Lässiger Kapuzenpullover für Damen · CHF 24.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, d…»
- Produkt: Lässiger Kapuzenpullover für Damen (ACTIVE, https://luxestyle.ch/products/lassiger-kapuzenpullover-fur-damen-612700, SKU CJ-CJWY276566601AZ) — Zuordnung: erste Zeile
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 24.90, Shop CHF 28.90 («Lässiger Kapuzenpullover für Damen», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-24 21:31 UTC gepostet: (geplant, Metricool 440859498)  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Instagram bild · 2026-11-24 21:31 UTC · n/a Aufrufe · GEPLANT (ERROR (The media could not be fetched from this URI: https://cdn.shopify.com/s/files/1/0943/6856/3585/files/11e72b51-a5ec-48f7-8caf-6a65c92e6bfa.jpg?v=1783210233&format=pjpg.Please check the limitations section in our development document for more information: https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-user/media#creating))
- Post: (geplant, Metricool 440859498)
- Text: «🍂 Herbst-Favorit Lässiger Kapuzenpullover für Damen · CHF 24.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, d…»
- Produkt: Lässiger Kapuzenpullover für Damen (ACTIVE, https://luxestyle.ch/products/lassiger-kapuzenpullover-fur-damen-612700, SKU CJ-CJWY276566601AZ) — Zuordnung: erste Zeile
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 24.90, Shop CHF 28.90 («Lässiger Kapuzenpullover für Damen», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Facebook video · 2026-11-24 20:30 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1167074269356113 · Zwilling: https://www.instagram.com/reel/DgItj4-EyCB/
- Text: «Funkelnd, leicht und zeitlos. ✨ Das Tennisarmband mit dekorativem Besatz gibt es in Weiss oder Gold und in vier Grössen. Shop: luxestyle.ch…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-24 19:31 UTC gepostet: https://www.facebook.com/reel/1167074269356113/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Instagram video · 2026-11-24 20:30 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DgItj4-EyCB/ · Zwilling: https://facebook.com/reel/1167074269356113
- Text: «Funkelnd, leicht und zeitlos. ✨ Das Tennisarmband mit dekorativem Besatz gibt es in Weiss oder Gold und in vier Grössen. Shop: luxestyle.ch…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-24 19:31 UTC gepostet: https://www.instagram.com/reel/DgItj4-EyCB/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Facebook reel · 2026-11-24 19:31 UTC · 0 Aufrufe
- Post: https://www.facebook.com/reel/1167074269356113/ · Zwilling: https://www.instagram.com/reel/DgItj4-EyCB/
- Text: «Funkelnd, leicht und zeitlos. ✨ Das Tennisarmband mit dekorativem Besatz gibt es in Weiss oder Gold und in vier Grössen. Shop: luxestyle.ch…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Instagram video · 2026-11-24 18:39 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DgIg5ebCokG/ · Zwilling: https://facebook.com/reel/2423587991713335
- Text: «Lenkrad-Tisch 👀 «Lenkrad-Tisch für unterwegs» — Dieser multifunktionale Lenkrad-Tisch ist dein idealer Begleiter für unterwegs. CHF 19.90 …»
- Produkt: Lenkrad-Tisch für unterwegs (ACTIVE, https://luxestyle.ch/products/lenkrad-tisch-fur-unterwegs-8f43ff, SKU CJ-CJQCNBFX00015-black) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 19.90, Shop CHF 23.90 («Lenkrad-Tisch für unterwegs», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-24 17:41 UTC gepostet: https://www.instagram.com/reel/DgIg5ebCokG/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Facebook video · 2026-11-24 18:39 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/2423587991713335 · Zwilling: https://www.instagram.com/reel/DgIg5ebCokG/
- Text: «Lenkrad-Tisch 👀 «Lenkrad-Tisch für unterwegs» — Dieser multifunktionale Lenkrad-Tisch ist dein idealer Begleiter für unterwegs. CHF 19.90 …»
- Produkt: Lenkrad-Tisch für unterwegs (ACTIVE, https://luxestyle.ch/products/lenkrad-tisch-fur-unterwegs-8f43ff, SKU CJ-CJQCNBFX00015-black) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 19.90, Shop CHF 23.90 («Lenkrad-Tisch für unterwegs», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: FB-API POST /{post-id} message=… [Q1]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-24 17:40 UTC gepostet: https://www.facebook.com/reel/2423587991713335/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · YouTube video · 2026-11-24 16:05 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/E_6pVFgs8pg
- Text: «Handstaubsauger 👀 «Kabelloser Handstaubsauger für Auto & Zuhause» — Dieser kabellose Handstaubsauger ist ein echtes Trend-Produkt und idea…»
- Produkt: Kabelloser Handstaubsauger für Auto & Zuhause (ACTIVE, https://luxestyle.ch/products/kabelloser-handstaubsauger-fur-auto-zuhause-3da44c, SKU CJ-CJQCQCCZ00034-7903black-W) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 14.90 (ab), Shop CHF 18.90 («Kabelloser Handstaubsauger für Auto & Zuhause», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

### FEHLER · YouTube video · 2026-11-24 13:00 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/JJTCor-K_AE
- Text: «Funkelnd, leicht und zeitlos. ✨ Das Tennisarmband mit dekorativem Besatz gibt es in Weiss oder Gold und in vier Grössen. Farben, Grössen, a…»
- Produkt: Tennisarmband mit dekorativem Besatz (ACTIVE, https://luxestyle.ch/products/dreifachklinken-tennisarmband-mit-zirkon-613400, SKU CJSL271600801AZ) — Zuordnung: Link im Text
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-06 12:00 UTC gepostet: https://www.youtube.com/shorts/EJBUhkOy4MA  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

### FEHLER · Instagram video · 2026-11-24 10:05 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DgHmRgOj--s/
- Text: «Krone Seekönigin CHF 30.90 · Gratis Versand ab CHF 50 · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/krone-seekonigin-fgabo64556 (Link in B…»
- Produkt: Krone Seekönigin (DRAFT, nicht im Onlineshop, SKU fortura-BO64556) — Zuordnung: Link im Text
- **FEHLER PRODUKT:** Beworbenes Produkt «Krone Seekönigin» ist DRAFT, nicht im Onlineshop (Zuordnung: Link im Text)  
  → Vorschlag: Produkt nicht kaufbar: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Facebook video · 2026-11-24 10:05 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/3724514894371132
- Text: «Krone Seekönigin CHF 30.90 · Gratis Versand ab CHF 50 · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/krone-seekonigin-fgabo64556 ➕ Folge Lu…»
- Produkt: Krone Seekönigin (DRAFT, nicht im Onlineshop, SKU fortura-BO64556) — Zuordnung: Link im Text
- **FEHLER PRODUKT:** Beworbenes Produkt «Krone Seekönigin» ist DRAFT, nicht im Onlineshop (Zuordnung: Link im Text)  
  → Vorschlag: Produkt nicht kaufbar: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · YouTube video · 2026-11-24 10:05 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/oL6SNRxYtAA
- Text: «Perücke Lola Biene CHF 23.90 · Gratis Versand ab CHF 50 · Klarna & TWINT 🇨🇭 🔗 https://luxestyle.ch/products/perucke-lola-biene-fgaor32528»
- Produkt: Perücke Lola Biene (ACTIVE, https://luxestyle.ch/products/perucke-lola-biene-fgaor32528, SKU fortura-OR32528) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 23.90, Shop CHF 26.90 («Perücke Lola Biene», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

### FEHLER · Pinterest pin · 2026-11-24 04:58 UTC · 0 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645586487736/
- Text: «Augenmaske Teufel CHF 35.90 · Gratis Versand ab CHF 50 · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/augenmaske-teufel-fga908485 (Link in …»
- Produkt: Augenmaske Teufel (DRAFT, nicht im Onlineshop, SKU fortura-908485) — Zuordnung: Link im Text
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PRODUKT:** Beworbenes Produkt «Augenmaske Teufel» ist DRAFT, nicht im Onlineshop (Zuordnung: Link im Text)  
  → Vorschlag: Produkt nicht kaufbar: löschen und sauber neu posten. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### FEHLER · Facebook video · 2026-11-23 20:30 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1119757074237666 · Zwilling: https://www.instagram.com/reel/DgGIxIMEVYf/
- Text: «Eine Rose, die leuchtet. 🌹 Eine Rose im Glascover mit warmem LED-Licht, in sechs Farben wählbar. Betrieb mit AAA-Batterie (nicht enthalten…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-23 19:31 UTC gepostet: https://www.facebook.com/reel/1119757074237666/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Instagram video · 2026-11-23 20:30 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DgGIxIMEVYf/ · Zwilling: https://facebook.com/reel/1119757074237666
- Text: «Eine Rose, die leuchtet. 🌹 Eine Rose im Glascover mit warmem LED-Licht, in sechs Farben wählbar. Betrieb mit AAA-Batterie (nicht enthalten…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-23 19:31 UTC gepostet: https://www.instagram.com/reel/DgGIxIMEVYf/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · YouTube video · 2026-11-23 20:29 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/TTZYshF_rew
- Text: «Zylinder rot Deluxe CHF 35.90 · Gratis Versand ab CHF 50 · Klarna & TWINT 🇨🇭 🔗 https://luxestyle.ch/products/zylinder-rot-deluxe-fga9257…»
- Produkt: Zylinder rot Deluxe (ACTIVE, https://luxestyle.ch/products/zylinder-rot-deluxe-fga925708, SKU fortura-925708) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 35.90, Shop CHF 36.90 («Zylinder rot Deluxe», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

### FEHLER · Instagram video · 2026-11-23 18:05 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DgF4_78ADJJ/
- Text: «Augenmaske Teufel CHF 35.90 · Gratis Versand ab CHF 50 · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/augenmaske-teufel-fga908485 (Link in …»
- Produkt: Augenmaske Teufel (DRAFT, nicht im Onlineshop, SKU fortura-908485) — Zuordnung: Link im Text
- **FEHLER PRODUKT:** Beworbenes Produkt «Augenmaske Teufel» ist DRAFT, nicht im Onlineshop (Zuordnung: Link im Text)  
  → Vorschlag: Produkt nicht kaufbar: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Facebook video · 2026-11-23 18:05 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/2046068790130057
- Text: «Augenmaske Teufel CHF 35.90 · Gratis Versand ab CHF 50 · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/augenmaske-teufel-fga908485 ➕ Folge L…»
- Produkt: Augenmaske Teufel (DRAFT, nicht im Onlineshop, SKU fortura-908485) — Zuordnung: Link im Text
- **FEHLER PRODUKT:** Beworbenes Produkt «Augenmaske Teufel» ist DRAFT, nicht im Onlineshop (Zuordnung: Link im Text)  
  → Vorschlag: Produkt nicht kaufbar: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · YouTube video · 2026-11-23 13:00 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/ffb5OLzHhBY
- Text: «Eine Rose, die leuchtet. 🌹 Eine Rose im Glascover mit warmem LED-Licht, in sechs Farben wählbar. Betrieb mit AAA-Batterie (nicht enthalten…»
- Produkt: Ewige Rose mit LED-Licht (ACTIVE, https://luxestyle.ch/products/ewige-rose-mit-led-licht-718080, SKU CJ-CJJT134315801AZ) — Zuordnung: Link im Text
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-11 13:00 UTC gepostet: https://www.youtube.com/shorts/FoD_2LfxjCw  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

### FEHLER · Pinterest bild · 2026-11-23 12:29 UTC · n/a Aufrufe
- Post: https://www.pinterest.es/pin/1111333645586424229
- Text: «📦 Lieferzeit Schweiz: 10–20 Werktage · Direktversand ab Lieferantenlager · Versand nur in die Schweiz und nach Liechtenstein Robuste Cargo…»
- **FEHLER VERSAND:** Liechtenstein erwähnt (Markt = nur CH seit 22.09.): «in die Schweiz und nach Liechtenstein Robuste Cargo-Hose im Am»  
  → Vorschlag: Caption korrigieren. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### FEHLER · Facebook video · 2026-11-22 20:30 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1159321203228440 · Zwilling: https://www.instagram.com/reel/DgDj-JsDr5m/
- Text: «Wassersäulen, die leuchten. 🎶 Der LED-Wasser-Speaker lässt farbige Fontänen sprudeln, mit zwei Lautsprechern und 3.5-mm-Anschluss. Im Vide…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-07 17:09 UTC gepostet: https://www.facebook.com/reel/908936765536062/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Instagram video · 2026-11-22 20:30 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DgDj-JsDr5m/ · Zwilling: https://facebook.com/reel/1159321203228440
- Text: «Wassersäulen, die leuchten. 🎶 Der LED-Wasser-Speaker lässt farbige Fontänen sprudeln, mit zwei Lautsprechern und 3.5-mm-Anschluss. Im Vide…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-07 17:09 UTC gepostet: https://www.instagram.com/reel/Dfcrxn_GvhT/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · YouTube video · 2026-11-22 13:00 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/Gt0FkdqJfRo
- Text: «Wassersäulen, die leuchten. 🎶 Der LED-Wasser-Speaker lässt farbige Fontänen sprudeln, mit zwei Lautsprechern und 3.5-mm-Anschluss. Im Vide…»
- Produkt: LED-Wasser-Speaker mit 3D-Ton (ACTIVE, https://luxestyle.ch/products/led-wasser-speaker-mit-3d-ton-e17c58, SKU CJ-CJXFBXYS00001-Black) — Zuordnung: Link im Text
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-07 19:30 UTC gepostet: https://www.youtube.com/shorts/nPtCEHwHRz0  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

### FEHLER · Facebook video · 2026-11-21 20:30 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1127606873213670 · Zwilling: https://www.instagram.com/reel/DgA_KbCHL02/
- Text: «Wasser, das zu schweben scheint. 💧 Beim Anti-Gravitations-Duftbefeuchter scheinen die Tropfen langsam nach oben zu fliessen, dazu befeucht…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-05 17:11 UTC gepostet: https://www.facebook.com/reel/1651496333243305/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Instagram video · 2026-11-21 20:30 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DgA_KbCHL02/ · Zwilling: https://facebook.com/reel/1127606873213670
- Text: «Wasser, das zu schweben scheint. 💧 Beim Anti-Gravitations-Duftbefeuchter scheinen die Tropfen langsam nach oben zu fliessen, dazu befeucht…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-05 17:14 UTC gepostet: https://www.instagram.com/reel/DfXilV7nPDy/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · YouTube video · 2026-11-21 13:00 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/b6dRizv39RE
- Text: «Wasser, das zu schweben scheint. 💧 Beim Anti-Gravitations-Duftbefeuchter scheinen die Tropfen langsam nach oben zu fliessen, dazu befeucht…»
- Produkt: Anti-Gravitations-Duftbefeuchter mit schwebenden Tropfen (ACTIVE, https://luxestyle.ch/products/anti-gravitations-duftbefeuchter-mit-schwebend-903040, SKU CJ-CJJT170517301AZ) — Zuordnung: Link im Text
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-05 20:00 UTC gepostet: https://www.youtube.com/shorts/E7tx0nVBju8  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

### FEHLER · YouTube video · 2026-11-20 19:30 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/D3QLJigVfpw
- Text: «Licht wie Wasserwellen. ✨ Die LED-Wasserwellen-Projektionsleuchte wirft bewegte Lichtmuster an Wand und Decke. Schau dir den Effekt im Vide…»
- Produkt: LED Wasserwellen Projektionsleuchte (ACTIVE, https://luxestyle.ch/products/led-wasserwellen-projektionsleuchte-677504, SKU CJ-CJYD188109102BY) — Zuordnung: Link im Text
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-12 16:00 UTC gepostet: https://www.youtube.com/shorts/8ZH31Vrxd5g  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

### FEHLER · YouTube video · 2026-11-19 19:00 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/N6ud3swkxFs
- Text: «Licht im Detail: ein Blick auf den Sternenlicht-Projektor. Die gewünschte Ausführung auf der Produktseite prüfen: https://luxestyle.ch/prod…»
- Produkt: Sternenlicht-Projektor für Schlafzimmer (ACTIVE, https://luxestyle.ch/products/sternenlicht-projektor-fur-schlafzimmer-732544, SKU CJSN139239101AZ) — Zuordnung: Link im Text
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

### FEHLER · YouTube video · 2026-11-18 18:00 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/u7maUT-AgXM
- Text: «Der Knoblauch- und Zwiebelhacker zerkleinert Zwiebeln, Knoblauch und anderes Gemüse per Druck. Edelstahlklingen, mehrschichtiger Aufbau für…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

### FEHLER · Facebook video · 2026-11-18 10:00 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1170411215638982 · Zwilling: https://www.instagram.com/reel/Df4JbXMFFpv/
- Text: «Knoblauch und Zwiebeln per Druck hacken: der Knoblauch- und Zwiebelhacker arbeitet mit einem einfachen Druckmechanismus. Er zerkleinert Zwi…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-18 09:06 UTC gepostet: https://www.facebook.com/reel/1170411215638982/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Instagram video · 2026-11-18 10:00 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/Df4JbXMFFpv/ · Zwilling: https://facebook.com/reel/1170411215638982
- Text: «Knoblauch und Zwiebeln per Druck hacken: der Knoblauch- und Zwiebelhacker arbeitet mit einem einfachen Druckmechanismus. Er zerkleinert Zwi…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-18 09:09 UTC gepostet: https://www.instagram.com/reel/Df4JbXMFFpv/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Facebook video · 2026-11-17 20:00 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1810576186820157 · Zwilling: https://www.instagram.com/reel/Df2pCebjIRK/
- Text: «Zucchini wird zu Spiralen. 🥒 Der 3-in-1 Gemüsehobel hobelt, schneidet und zerkleinert, mit Saugfuss für mehr Stabilität und drei Edelstahl…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-17 19:04 UTC gepostet: https://www.facebook.com/reel/1810576186820157/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Instagram video · 2026-11-17 20:00 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/Df2pCebjIRK/ · Zwilling: https://facebook.com/reel/1810576186820157
- Text: «Zucchini wird zu Spiralen. 🥒 Der 3-in-1 Gemüsehobel hobelt, schneidet und zerkleinert, mit Saugfuss für mehr Stabilität und drei Edelstahl…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-17 19:07 UTC gepostet: https://www.instagram.com/reel/Df2pCebjIRK/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · YouTube video · 2026-11-17 18:30 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/Qb17SsAax3Y
- Text: «8 Fächer, kompakt verstaut. Die Medizin-Box mit 8 Fächern lässt sich zusammenklappen. Im kurzen Video siehst du die Aufteilung und das Öffn…»
- Produkt: Medizin-Box mit 8 Fächern (ACTIVE, https://luxestyle.ch/products/medizin-box-mit-8-fachern-612200, SKU CJJT254323201AZ) — Zuordnung: Link im Text
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

### FEHLER · YouTube video · 2026-11-17 13:00 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/M8R5SmT-w7g
- Text: «Zucchini wird zu Spiralen. 🥒 Der 3-in-1 Gemüsehobel hobelt, schneidet und zerkleinert, mit Saugfuss für mehr Stabilität und drei Edelstahl…»
- Produkt: 3-in-1 Gemüsehobel mit Scharfen Messern (ACTIVE, https://luxestyle.ch/products/3-in-1-gemusehobel-mit-scharfen-messern-940928, SKU CJ-CJCF173757401AZ) — Zuordnung: Link im Text
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

### FEHLER · Instagram video · 2026-11-16 19:00 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/Dfz9umbEZMH/
- Text: «Licht im Detail. Entdecke den Sternenlicht-Projektor und prüfe die gewünschte Ausführung über den Link im Profil.»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-16 18:09 UTC gepostet: https://www.instagram.com/reel/Dfz9umbEZMH/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Facebook video · 2026-11-16 19:00 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1130119220008240
- Text: «Licht im Detail. Entdecke den Sternenlicht-Projektor und prüfe die gewünschte Ausführung auf der Produktseite: https://luxestyle.ch/product…»
- Produkt: Sternenlicht-Projektor für Schlafzimmer (ACTIVE, https://luxestyle.ch/products/sternenlicht-projektor-fur-schlafzimmer-732544, SKU CJSN139239101AZ) — Zuordnung: Link im Text
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-10-20 08:04 UTC gepostet: https://www.facebook.com/reel/932383226401475/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · YouTube video · 2026-11-14 16:00 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/0rPdx6l8fhs
- Text: «Wichtelgeschenk für sie gesucht? 🎁 Geflochtenes Leder in Schwarz, Blau oder Braun mit Hufeisen-Schnalle aus Edelstahl, Länge 20 oder 22 cm…»
- Produkt: Geflochtenes Lederarmband mit Hufeisen-Schnalle (ACTIVE, https://luxestyle.ch/products/geflochtenes-lederarmband-mit-hufeisen-schnall-639500, SKU CJSL276540401AZ) — Zuordnung: Link im Text
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

### FEHLER · Facebook video · 2026-11-14 15:00 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/2152756682106461 · Zwilling: https://www.instagram.com/reel/DfuYIc7gPGV/
- Text: «Wichtelgeschenk für sie gesucht? 🎁 Geflochtenes Leder in Schwarz, Blau oder Braun mit Hufeisen-Schnalle aus Edelstahl, Länge 20 oder 22 cm…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-14 14:03 UTC gepostet: https://www.facebook.com/reel/2152756682106461/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Instagram video · 2026-11-14 15:00 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DfuYIc7gPGV/ · Zwilling: https://facebook.com/reel/2152756682106461
- Text: «Wichtelgeschenk für sie gesucht? 🎁 Geflochtenes Leder in Schwarz, Blau oder Braun mit Hufeisen-Schnalle aus Edelstahl, Länge 20 oder 22 cm…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-14 14:06 UTC gepostet: https://www.instagram.com/reel/DfuYIc7gPGV/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Facebook bild · 2026-11-14 11:00 UTC · n/a Aufrufe
- Post: https://facebook.com/122108214291350792/posts/122153165379350792 · Zwilling: https://www.instagram.com/p/Dft8g1YjeOX/
- Text: «Wichtelgeschenk für ein Kind ab 4 Jahren gesucht? 🎁 Radfahrer mit Rennrad und Helm, Gliedmassen und Kopf sind beweglich, die Hände greifen…»
- Produkt: bworld Rennrad mit Radfahrer (ACTIVE, https://luxestyle.ch/products/bworld-rennrad-mit-radfahrer-fga063110, SKU fortura-063110) — Zuordnung: erste Zeile
- **FEHLER PREIS:** Lockpreis: Caption CHF 25.90, Shop CHF 28.90 («bworld Rennrad mit Radfahrer», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: FB-API POST /{post-id} message=… [Q1]
- **WARNUNG FORMAT:** Bild 424×484 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2)  
  → Vorschlag: unscharf: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]
- **WARNUNG FORMAT:** Bild 408×467 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 2/2)  
  → Vorschlag: unscharf: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Instagram bild · 2026-11-14 11:00 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/Dft8g1YjeOX/ · Zwilling: https://facebook.com/122108214291350792/posts/122153165379350792
- Text: «Wichtelgeschenk für ein Kind ab 4 Jahren gesucht? 🎁 Radfahrer mit Rennrad und Helm, Gliedmassen und Kopf sind beweglich, die Hände greifen…»
- Produkt: bworld Rennrad mit Radfahrer (ACTIVE, https://luxestyle.ch/products/bworld-rennrad-mit-radfahrer-fga063110, SKU fortura-063110) — Zuordnung: erste Zeile
- **FEHLER PREIS:** Lockpreis: Caption CHF 25.90, Shop CHF 28.90 («bworld Rennrad mit Radfahrer», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]
- **WARNUNG FORMAT:** Bild 424×484 — Breite unter 1080 (Medium 1/2)  
  → Vorschlag: unscharf: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]
- **WARNUNG FORMAT:** Bild 408×467 — Breite unter 1080 (Medium 2/2)  
  → Vorschlag: unscharf: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · YouTube video · 2026-11-14 10:00 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/JqfSBJEJwEc
- Text: «Wichtelgeschenk für ein Kind ab 4 Jahren gesucht? 🎁 Radfahrer mit Rennrad und Helm, Gliedmassen und Kopf sind beweglich, die Hände greifen…»
- Produkt: bworld Rennrad mit Radfahrer (ACTIVE, https://luxestyle.ch/products/bworld-rennrad-mit-radfahrer-fga063110, SKU fortura-063110) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 25.90, Shop CHF 28.90 («bworld Rennrad mit Radfahrer», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

### FEHLER · Facebook bild · 2026-11-13 12:15 UTC · n/a Aufrufe
- Post: https://facebook.com/122108214291350792/posts/122152968393350792 · Zwilling: https://www.instagram.com/p/DfrgKNZiF-m/
- Text: «Ein Plüschtier für Kinder ab 3 Jahren? 🐧 Der Plüsch Kaiserpinguin ist 26 cm gross und ab 3 Jahren empfohlen – nicht geeignet für Kinder un…»
- Produkt: Plüsch Kaiserpinguin 26 cm (ACTIVE, https://luxestyle.ch/products/plusch-kaiserpinguin-26-cm-fga17842, SKU fortura-17842) — Zuordnung: erste Zeile
- (+ 2 Hinweise, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 30.90, Shop CHF 32.90 («Plüsch Kaiserpinguin 26 cm», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: FB-API POST /{post-id} message=… [Q1]

### FEHLER · Instagram bild · 2026-11-13 12:15 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DfrgKNZiF-m/ · Zwilling: https://facebook.com/122108214291350792/posts/122152968393350792
- Text: «Ein Plüschtier für Kinder ab 3 Jahren? 🐧 Der Plüsch Kaiserpinguin ist 26 cm gross und ab 3 Jahren empfohlen – nicht geeignet für Kinder un…»
- Produkt: Plüsch Kaiserpinguin 26 cm (ACTIVE, https://luxestyle.ch/products/plusch-kaiserpinguin-26-cm-fga17842, SKU fortura-17842) — Zuordnung: erste Zeile
- (+ 2 Hinweise, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 30.90, Shop CHF 32.90 («Plüsch Kaiserpinguin 26 cm», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · YouTube video · 2026-11-13 10:00 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/DDjWSjBNH5c
- Text: «Ein Plüschtier für Kinder ab 3 Jahren? 🐧 Der Plüsch Kaiserpinguin ist 26 cm gross und ab 3 Jahren empfohlen, nicht geeignet für Kinder unt…»
- Produkt: Plüsch Kaiserpinguin 26 cm (ACTIVE, https://luxestyle.ch/products/plusch-kaiserpinguin-26-cm-fga17842, SKU fortura-17842) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 30.90, Shop CHF 32.90 («Plüsch Kaiserpinguin 26 cm», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

### FEHLER · YouTube video · 2026-11-12 10:00 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/JjSKvRPiwy4
- Text: «Fürs Wichteln oder den Adventstisch noch eine Idee gesucht? 🦌 Der Kerzenhalter aus Eisen ist als Hirsch beziehungsweise Elch gestaltet, mi…»
- Produkt: Weihnachts-Kerzenhalter aus Eisen (ACTIVE, https://luxestyle.ch/products/weihnachtsdeer-kerzenhalter-aus-eisen-1b5d86, SKU CJJZGJSD00854-Black) — Zuordnung: Link im Text
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

### FEHLER · YouTube video · 2026-11-11 16:00 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/XfE1-B8iqb8
- Text: «11.11. und noch keine Geschenkidee? 🎁 Fünf Geschenke bis CHF 30, jedes mit Preis und Lieferzeit: LED Tulpen-Planet (CHF 28.90), Retro-Voge…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

### FEHLER · YouTube video · 2026-11-11 10:00 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/TdL1K__wXak
- Text: «Wer hat schon ein Hochlandrind als Kuscheltier? 🐮 Plüsch Hochlandrind, 25 cm · CHF 35.90 Ab Schweizer Lager · Lieferdatum beim Artikel. Ve…»
- Produkt: Plüsch Hochlandrind (ACTIVE, https://luxestyle.ch/products/plusch-hochlandrind-fga59641, SKU fortura-59641) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 35.90, Shop CHF 36.90 («Plüsch Hochlandrind», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

### FEHLER · Facebook video · 2026-11-11 09:00 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1020905711027186 · Zwilling: https://www.instagram.com/reel/DfmAeS9Afbe/
- Text: «11.11. und noch keine Geschenkidee? 🎁 Fünf Geschenke bis CHF 30, jedes mit Preis und Lieferzeit: LED Tulpen-Planet (CHF 28.90), Retro-Voge…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-11 08:03 UTC gepostet: https://www.facebook.com/reel/1020905711027186/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Instagram video · 2026-11-11 09:00 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DfmAeS9Afbe/ · Zwilling: https://facebook.com/reel/1020905711027186
- Text: «11.11. und noch keine Geschenkidee? 🎁 Fünf Geschenke bis CHF 30, jedes mit Preis und Lieferzeit: LED Tulpen-Planet (CHF 28.90), Retro-Voge…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-11 08:03 UTC gepostet: https://www.instagram.com/reel/DfmAeS9Afbe/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · YouTube video · 2026-11-10 16:00 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/OGGwUgaN1Js
- Text: «Ein Bagger, dessen Aufsatz um 360° schwenkt 🏗️ JCB Mikrobagger 8010 CTS, Massstab 1:16, ab 3 Jahren · CHF 26.90 Ab Schweizer Lager · Liefe…»
- Produkt: JCB Mikrobagger 8010 CTS (ACTIVE, https://luxestyle.ch/products/jcb-mikrobagger-8010-cts-fga062003, SKU fortura-062003) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 26.90, Shop CHF 29.90 («JCB Mikrobagger 8010 CTS», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

### FEHLER · Facebook video · 2026-11-10 12:00 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1704177608010716 · Zwilling: https://www.instagram.com/reel/Dfjwjw9Co7L/
- Text: «Ein Bagger, dessen Aufsatz um 360° schwenkt 🏗️ JCB Mikrobagger 8010 CTS, Massstab 1:16, ab 3 Jahren · CHF 26.90 Ab Schweizer Lager · Liefe…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-10 11:05 UTC gepostet: https://www.facebook.com/reel/1704177608010716/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Instagram video · 2026-11-10 12:00 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/Dfjwjw9Co7L/ · Zwilling: https://facebook.com/reel/1704177608010716
- Text: «Ein Bagger, dessen Aufsatz um 360° schwenkt 🏗️ JCB Mikrobagger 8010 CTS, Massstab 1:16, ab 3 Jahren · CHF 26.90 Ab Schweizer Lager · Liefe…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-10 11:08 UTC gepostet: https://www.instagram.com/reel/Dfjwjw9Co7L/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Facebook reel · 2026-11-10 11:05 UTC · 0 Aufrufe
- Post: https://www.facebook.com/reel/1704177608010716/ · Zwilling: https://www.instagram.com/reel/Dfjwjw9Co7L/
- Text: «Ein Bagger, dessen Aufsatz um 360° schwenkt 🏗️ JCB Mikrobagger 8010 CTS, Massstab 1:16, ab 3 Jahren · CHF 26.90 Ab Schweizer Lager · Liefe…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · YouTube video · 2026-11-10 10:00 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/t2GbsFcFWak
- Text: «Wichteln in der Familie und ein Kind ab 2 Jahren auf der Liste? 🚜 Der BRUDER Roadmax Traktor hat ein detailliertes Führerhaus, grosse Prof…»
- Produkt: BRUDER ROADMAX Traktor · Nr. 03451 (ACTIVE, https://luxestyle.ch/products/bruder-roadmax-traktor-fga03451, SKU fortura-03451) — Zuordnung: Link im Text
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

### FEHLER · Facebook bild · 2026-11-08 11:00 UTC · n/a Aufrufe
- Post: https://facebook.com/122108214291350792/posts/122151902703350792 · Zwilling: https://www.instagram.com/p/DfefwCPCPMy/
- Text: «Wichteln in Sicht und noch kein Geschenk für sie? 🎁 Ein Hochlandrind als Plüschtier, 25 cm gross – ein spezielles Kuscheltier, wer hat das…»
- Produkt: Plüsch Hochlandrind (ACTIVE, https://luxestyle.ch/products/plusch-hochlandrind-fga59641, SKU fortura-59641) — Zuordnung: erste Zeile
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 35.90, Shop CHF 36.90 («Plüsch Hochlandrind», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: FB-API POST /{post-id} message=… [Q1]

### FEHLER · Instagram bild · 2026-11-08 11:00 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DfefwCPCPMy/ · Zwilling: https://facebook.com/122108214291350792/posts/122151902703350792
- Text: «Wichteln in Sicht und noch kein Geschenk für sie? 🎁 Ein Hochlandrind als Plüschtier, 25 cm gross – ein spezielles Kuscheltier, wer hat das…»
- Produkt: Plüsch Hochlandrind (ACTIVE, https://luxestyle.ch/products/plusch-hochlandrind-fga59641, SKU fortura-59641) — Zuordnung: erste Zeile
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 35.90, Shop CHF 36.90 («Plüsch Hochlandrind», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Facebook bild · 2026-11-06 18:00 UTC · n/a Aufrufe
- Post: https://facebook.com/122108214291350792/posts/122151516747350792 · Zwilling: https://www.instagram.com/p/DfaHBaADcge/
- Text: «Noch ein Wichtelgeschenk für ein Kind ab 3 gesucht? 🏗️ Der Baggerarm ist voll funktionsfähig, der Aufsatz schwenkt um 360° und das Räumsch…»
- Produkt: JCB Mikrobagger 8010 CTS (ACTIVE, https://luxestyle.ch/products/jcb-mikrobagger-8010-cts-fga062003, SKU fortura-062003) — Zuordnung: erste Zeile
- **FEHLER PREIS:** Lockpreis: Caption CHF 26.90, Shop CHF 29.90 («JCB Mikrobagger 8010 CTS», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: FB-API POST /{post-id} message=… [Q1]

### FEHLER · Instagram bild · 2026-11-06 18:00 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DfaHBaADcge/ · Zwilling: https://facebook.com/122108214291350792/posts/122151516747350792
- Text: «Noch ein Wichtelgeschenk für ein Kind ab 3 gesucht? 🏗️ Der Baggerarm ist voll funktionsfähig, der Aufsatz schwenkt um 360° und das Räumsch…»
- Produkt: JCB Mikrobagger 8010 CTS (ACTIVE, https://luxestyle.ch/products/jcb-mikrobagger-8010-cts-fga062003, SKU fortura-062003) — Zuordnung: erste Zeile
- **FEHLER PREIS:** Lockpreis: Caption CHF 26.90, Shop CHF 29.90 («JCB Mikrobagger 8010 CTS», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Facebook bild · 2026-11-05 12:15 UTC · n/a Aufrufe
- Post: https://facebook.com/122108214291350792/posts/122151208125350792 · Zwilling: https://www.instagram.com/p/DfW5ymJCil5/
- Text: «Fürs Wichteln oder als kleines Mitbringsel noch etwas Weiches gesucht? 🧸 Der graue Plüsch Waschbär (14 cm) wird zu einem speziellen Freund…»
- Produkt: Plüsch Waschbär (ACTIVE, https://luxestyle.ch/products/plusch-waschbar-fga41332, SKU fortura-41332) — Zuordnung: erste Zeile
- (+ 2 Hinweise, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 20.90, Shop CHF 24.90 («Plüsch Waschbär», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: FB-API POST /{post-id} message=… [Q1]

### FEHLER · Instagram bild · 2026-11-05 12:15 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DfW5ymJCil5/ · Zwilling: https://facebook.com/122108214291350792/posts/122151208125350792
- Text: «Fürs Wichteln oder als kleines Mitbringsel noch etwas Weiches gesucht? 🧸 Der graue Plüsch Waschbär (14 cm) wird zu einem speziellen Freund…»
- Produkt: Plüsch Waschbär (ACTIVE, https://luxestyle.ch/products/plusch-waschbar-fga41332, SKU fortura-41332) — Zuordnung: erste Zeile
- (+ 2 Hinweise, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 20.90, Shop CHF 24.90 («Plüsch Waschbär», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Facebook album · 2026-11-05 11:15 UTC · 0 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122151208125350792 · Zwilling: https://www.instagram.com/p/DfW5ymJCil5/
- Text: «Fürs Wichteln oder als kleines Mitbringsel noch etwas Weiches gesucht? 🧸 Der graue Plüsch Waschbär (14 cm) wird zu einem speziellen Freund…»
- Produkt: Plüsch Waschbär (ACTIVE, https://luxestyle.ch/products/plusch-waschbar-fga41332, SKU fortura-41332) — Zuordnung: erste Zeile
- (+ 2 Hinweise, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 20.90, Shop CHF 24.90 («Plüsch Waschbär», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Facebook album · 2026-11-02 17:03 UTC · 0 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122150523675350792 · Zwilling: https://www.instagram.com/p/DfPzMzQjZWv/
- Text: «Wichteln mit Kindern ab 3 Jahren und Budget unter CHF 20? 🐼 Der Plüsch Panda ist 15 cm gross und für Kinder ab 3 Jahren empfohlen, ein Wic…»
- Produkt: Plüsch Panda 15 cm (ACTIVE, https://luxestyle.ch/products/plusch-panda-15-cm-fga25867, SKU fortura-25867) — Zuordnung: erste Zeile
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 20.00, Shop CHF 23.90 («Plüsch Panda 15 cm», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Facebook bild · 2026-10-09 13:25 UTC · 0 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122144834175350792
- Text: «🍂 Herbst-Favorit Herren Octopus High-top Retro Martin Boots · CHF 32.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Wer…»
- Produkt: Herren Octopus High-top Retro Worker-Boots (ACTIVE, https://luxestyle.ch/products/herren-octopus-high-top-retro-martin-boots-754752, SKU CJ-CJPB136215001AZ) — Zuordnung: Link im Text
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 32.90, Shop CHF 34.90–37.90 («Herren Octopus High-top Retro Worker-Boots», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Facebook bild · 2026-10-09 01:14 UTC · 0 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122144664459350792
- Text: «🍂 Herbst-Favorit Lange Damenstiefel mit Schnallen und Nieten · CHF 34.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 We…»
- Produkt: Lange Damenstiefel mit Schnallen und Nieten (ACTIVE, https://luxestyle.ch/products/lange-damenstiefel-mit-schnallen-und-nieten-627400, SKU CJ-CJNS286909901AZ) — Zuordnung: Link im Text
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 34.90, Shop CHF 35.90–36.90 («Lange Damenstiefel mit Schnallen und Nieten», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Facebook bild · 2026-10-08 00:14 UTC · 0 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122144344857350792
- Text: «🍂 Herbst-Favorit Jacquard Cashew Fransen-Schal für Damen · CHF 21.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werkta…»
- Produkt: Jacquard Cashew Fransen-Schal für Damen (ACTIVE, https://luxestyle.ch/products/jacquard-cashew-fransen-schal-fur-damen-621300, SKU CJWJ277389901AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 21.90, Shop CHF 25.90 («Jacquard Cashew Fransen-Schal für Damen», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Facebook album · 2026-10-07 23:17 UTC · 0 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122144333709350792
- Text: «Herren Pullover Langarm Strickpullover · CHF 29.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür ehrlich a…»
- Produkt: Herren Pullover Langarm Strickpullover (ACTIVE, https://luxestyle.ch/products/herren-pullover-langarm-strickpullover-611700, SKU CJ-CJYD299980301AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 29.90, Shop CHF 30.90–32.90 («Herren Pullover Langarm Strickpullover», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Facebook bild · 2026-10-07 11:25 UTC · 0 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122144135127350792
- Text: «🍂 Herbst-Favorit Locker geschnittenes Pullover-Kleid mit Schlitz · CHF 30.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–2…»
- Produkt: Locker geschnittenes Pullover-Kleid mit Schlitz (ACTIVE, https://luxestyle.ch/products/locker-geschnittenes-pullover-kleid-mit-schlit-603700, SKU CJ-CJMY296410001AZ) — Zuordnung: Link im Text
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 30.90, Shop CHF 32.90 («Locker geschnittenes Pullover-Kleid mit Schlitz», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Facebook bild · 2026-10-06 23:12 UTC · 0 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122144002311350792
- Text: «🍂 Herbst-Favorit Gefütterter Kapuzenpullover mit Reissverschluss · CHF 27.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–2…»
- Produkt: Gefütterter Kapuzenpullover mit Reissverschluss (ACTIVE, https://luxestyle.ch/products/gefutterter-kapuzenpullover-mit-reissverschlus-602400, SKU CJ-CJWY299995901AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 27.90, Shop CHF 29.90–30.90 («Gefütterter Kapuzenpullover mit Reissverschluss», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Facebook reel · 2026-10-05 15:12 UTC · 0 Aufrufe
- Post: https://www.facebook.com/reel/2161699004730499/
- Text: «Endlich Ruhe beim Gassi? 👀 «Hundegeschirr-Set für kleine bis mittelgrosse Hunde» — Dieses bequeme und atmungsaktive Hundegeschirr-Set ist …»
- Produkt: Hundegeschirr-Set für kleine bis mittelgrosse Hunde (ACTIVE, https://luxestyle.ch/products/hundegeschirr-set-fur-kleine-bis-mittelgrosse-e4d174, SKU CJJJCWGY02089-Macaran-S) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 21.90, Shop CHF 24.90–25.90 («Hundegeschirr-Set für kleine bis mittelgrosse Hunde», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: FB-API POST /{post-id} message=… [Q1]
- **WARNUNG FORMAT:** Video 360×640 unter 720×1280  
  → Vorschlag: zu kleine Auflösung: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Facebook bild · 2026-10-05 15:10 UTC · 0 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122143628313350792
- Text: «🇨🇭 Ab Schweizer Lager – in 1–2 Werktagen bei dir Haarige Tarantel · CHF 22.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Versand ab S…»
- Produkt: Haarige Tarantel (DRAFT, nicht im Onlineshop, SKU fortura-98264) — Zuordnung: Link im Text
- **FEHLER PRODUKT:** Beworbenes Produkt «Haarige Tarantel» ist DRAFT, nicht im Onlineshop (Zuordnung: Link im Text)  
  → Vorschlag: Produkt nicht kaufbar: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]
- **WARNUNG VERSAND:** Lieferzeit-Zusage kürzer als die ehrliche Angabe 10–20 Werktage: «b Schweizer Lager – in 1–2 Werktagen bei dir Haarige Tar»  
  → Vorschlag: nur stehen lassen, wenn das Produkt ab CH-Lager kommt; sonst Caption korrigieren. Weg: FB-API POST /{post-id} message=… [Q1]
- **WARNUNG VERSAND:** Lieferzeit-Zusage kürzer als die ehrliche Angabe 10–20 Werktage: «ab Schweizer Lager in 1–2 Werktagen · 30 Tage Rückgabe»  
  → Vorschlag: nur stehen lassen, wenn das Produkt ab CH-Lager kommt; sonst Caption korrigieren. Weg: FB-API POST /{post-id} message=… [Q1]

### FEHLER · Facebook bild · 2026-10-05 08:29 UTC · 0 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122143527681350792
- Text: «🇨🇭 Ab Schweizer Lager – in 1–2 Werktagen bei dir Liegender Plüschwolf · CHF 28.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Versand …»
- Produkt: Liegender Plüschwolf (ACTIVE, https://luxestyle.ch/products/liegender-pluschwolf-fga87797, SKU fortura-87797) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 28.90, Shop CHF 30.90 («Liegender Plüschwolf», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: FB-API POST /{post-id} message=… [Q1]
- **WARNUNG VERSAND:** Lieferzeit-Zusage kürzer als die ehrliche Angabe 10–20 Werktage: «b Schweizer Lager – in 1–2 Werktagen bei dir Liegender P»  
  → Vorschlag: nur stehen lassen, wenn das Produkt ab CH-Lager kommt; sonst Caption korrigieren. Weg: FB-API POST /{post-id} message=… [Q1]
- **WARNUNG VERSAND:** Lieferzeit-Zusage kürzer als die ehrliche Angabe 10–20 Werktage: «ab Schweizer Lager in 1–2 Werktagen · 30 Tage Rückgabe»  
  → Vorschlag: nur stehen lassen, wenn das Produkt ab CH-Lager kommt; sonst Caption korrigieren. Weg: FB-API POST /{post-id} message=… [Q1]

### FEHLER · Facebook reel · 2026-10-05 06:55 UTC · 0 Aufrufe
- Post: https://www.facebook.com/reel/1564870908288266/
- Text: «Das trägt jetzt jeder 👀 «Business Rucksack für Reise und Alltag» — Dieser schlichte Rucksack ist dein idealer Begleiter für Business, Reis…»
- Produkt: Business Rucksack für Reise und Alltag (ACTIVE, https://luxestyle.ch/products/business-rucksack-fur-reise-und-alltag-879296, SKU CJYD178798601AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 47.90, Shop CHF 48.90 («Business Rucksack für Reise und Alltag», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: FB-API POST /{post-id} message=… [Q1]
- **WARNUNG FORMAT:** Video 360×640 unter 720×1280  
  → Vorschlag: zu kleine Auflösung: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Facebook bild · 2026-10-05 02:28 UTC · 0 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122143463283350792
- Text: «🇨🇭 Ab Schweizer Lager – in 1–2 Werktagen bei dir Einweg-Pappbecher Bayern · CHF 24.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Vers…»
- Produkt: Einweg-Pappbecher Bayern (ACTIVE, https://luxestyle.ch/products/einweg-pappbecher-bayern-fga918b, SKU fortura-918-B) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 24.90, Shop CHF 27.90 («Einweg-Pappbecher Bayern», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: FB-API POST /{post-id} message=… [Q1]
- **WARNUNG VERSAND:** Lieferzeit-Zusage kürzer als die ehrliche Angabe 10–20 Werktage: «b Schweizer Lager – in 1–2 Werktagen bei dir Einweg-Papp»  
  → Vorschlag: nur stehen lassen, wenn das Produkt ab CH-Lager kommt; sonst Caption korrigieren. Weg: FB-API POST /{post-id} message=… [Q1]
- **WARNUNG VERSAND:** Lieferzeit-Zusage kürzer als die ehrliche Angabe 10–20 Werktage: «ab Schweizer Lager in 1–2 Werktagen · 30 Tage Rückgabe»  
  → Vorschlag: nur stehen lassen, wenn das Produkt ab CH-Lager kommt; sonst Caption korrigieren. Weg: FB-API POST /{post-id} message=… [Q1]

<details><summary>133 Beiträge nur mit Warnungen (aufklappen)</summary>

### WARNUNG · TikTok bild · 2026-11-27 18:00 UTC · 215 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7712900274079239457
- Text: «Ein Bommel oder zwei: welche Wichtel hängst du auf? Weihnachts-Plüschfiguren im 5er-Set, aus Stoff, mit Schlaufe zum Aufhängen. Zwei Modell…»
- (+ 4 Hinweise, siehe Hinweis-Liste)
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «. 🖤 Black Friday: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### WARNUNG · TikTok bild · 2026-11-28 18:00 UTC · 194 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7713270302779641127
- Text: «Warmlicht, Farblicht oder ohne Licht? Wisch durch. 🎄 Weihnachtsgirlande aus PVC mit Kiefernzapfen, roten Beeren und roten Schleifen. Erhäl…»
- (+ 4 Hinweise, siehe Hinweis-Liste)
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «ck Week bis 30.11.: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### WARNUNG · TikTok bild · 2026-11-29 18:00 UTC · 191 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7713641661846310177
- Text: «Fünf Farben, ein Kartenetui: Welche passt zu dir? Kartenetui aus Aluminiumlegierung im schlichten, minimalistischen Stil. Für Kreditkarten …»
- (+ 4 Hinweise, siehe Hinweis-Liste)
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «bis morgen, 30.11.: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### WARNUNG · TikTok bild · 2026-11-26 18:00 UTC · 181 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7712528044447042849
- Text: «Gelb oder Dunkelblau: Welcher Kaffeebecher wäre deiner? Kaffeebecher aus Edelstahl, 300 ml, ohne Henkel, minimalistisches Design. Sechs Aus…»
- (+ 2 Hinweise, siehe Hinweis-Liste)
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «ck Week bis 30.11.: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### WARNUNG · Pinterest pin · 2026-11-12 04:47 UTC · 114 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645585520882/
- Text: «Wichtelgeschenk für sie gesucht, das unter CHF 20 bleibt? 🍪 Ein nachgebildeter Keks auf brauner Spange (4 g, Kunstharz), wahlweise als Her…»
- Produkt: Haarspange Keks (ACTIVE, https://luxestyle.ch/products/schokoladen-ohrring-haarstecker-609700, SKU CJJT298338704DW) — Zuordnung: erste Zeile
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG PREIS:** veraltet: Caption CHF 20.00, Shop CHF 15.90 («Haarspange Keks», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### WARNUNG · Instagram karussell · 2026-11-11 11:16 UTC · 42 Aufrufe
- Post: https://www.instagram.com/p/DfmWjVnDWbs/
- Text: «Wichtelgeschenk für sie gesucht, das unter CHF 20 bleibt? 🍪 Ein nachgebildeter Keks auf brauner Spange (4 g, Kunstharz), wahlweise als Her…»
- Produkt: Haarspange Keks (ACTIVE, https://luxestyle.ch/products/schokoladen-ohrring-haarstecker-609700, SKU CJJT298338704DW) — Zuordnung: erste Zeile
- (+ 2 Hinweise, siehe Hinweis-Liste)
- **WARNUNG PREIS:** veraltet: Caption CHF 20.00, Shop CHF 15.90 («Haarspange Keks», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Instagram karussell · 2026-11-10 17:08 UTC · 33 Aufrufe
- Post: https://www.instagram.com/p/DfkaAekDZzD/
- Text: «Wichteln in der Familie und ein Kind ab 2 Jahren auf der Liste? 🚜 Der BRUDER Roadmax Traktor hat ein detailliertes Führerhaus, grosse Prof…»
- (+ 2 Hinweise, siehe Hinweis-Liste)
- **WARNUNG FORMAT:** Bild 718×392 — Breite unter 1080 (Medium 2/2)  
  → Vorschlag: unscharf: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Instagram karussell · 2026-11-07 10:03 UTC · 32 Aufrufe
- Post: https://www.instagram.com/p/Dfb7AZuCAtQ/
- Text: «Wichteln steht an und du suchst etwas für einen gemütlichen Sofaabend? 🛋️ Übergrosser Kapuzenpullover mit Taschen, der dich warm einpackt …»
- Produkt: XXL Hoodie-Decke mit Taschen für Sie & Ihn (ACTIVE, https://luxestyle.ch/products/xxl-hoodie-decke-mit-taschen-fur-sie-ihn-059264, SKU CJ-CJSY1589450-Short pink-On) — Zuordnung: erste Zeile
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG FORMAT:** Bild 719×720 — Breite unter 1080 (Medium 1/2)  
  → Vorschlag: unscharf: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Instagram bild · 2026-10-27 07:21 UTC · 32 Aufrufe
- Post: https://www.instagram.com/p/De_TqrLCINz/ · Zwilling: https://www.facebook.com/122102579637350792/posts/122149125927350792
- Text: «Untot und blutverschmiert 🧟 Kostüm «Priester Zombie» von Widmann – für alle, die an Halloween auffallen wollen. CHF 35.90 Noch rechtzeitig…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG VERSAND:** Lieferzeit-Zusage kürzer als die ehrliche Angabe 10–20 Werktage: «weizer Lager, meist in 2–3 Werktagen bei dir Gratis Vers»  
  → Vorschlag: nur stehen lassen, wenn das Produkt ab CH-Lager kommt; sonst Caption korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Instagram bild · 2026-10-27 16:51 UTC · 30 Aufrufe
- Post: https://www.instagram.com/p/DfAU7Keigyq/ · Zwilling: https://www.facebook.com/122102579637350792/posts/122149221183350792
- Text: «Schwarz-rot, lang, mit Pony: die Perücke für die Vampirin 🧛‍♀️ Von Widmann – macht aus jedem schwarzen Outfit einen Halloween-Look. CHF 24…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG VERSAND:** Lieferzeit-Zusage kürzer als die ehrliche Angabe 10–20 Werktage: «weizer Lager, meist in 2–3 Werktagen bei dir Gratis Vers»  
  → Vorschlag: nur stehen lassen, wenn das Produkt ab CH-Lager kommt; sonst Caption korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Instagram bild · 2026-10-26 16:41 UTC · 29 Aufrufe
- Post: https://www.instagram.com/p/De9vCzBiq0U/ · Zwilling: https://www.facebook.com/122102579637350792/posts/122149007373350792
- Text: «Für kleine Hexen 🧙‍♀️ Kleid und Hut von Widmann – fertig für die Halloween-Runde. Grössen stehen auf der Produktseite. CHF 38.90 Bestell j…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG VERSAND:** Lieferzeit-Zusage kürzer als die ehrliche Angabe 10–20 Werktage: «weizer Lager, meist in 2–3 Werktagen bei dir Gratis Vers»  
  → Vorschlag: nur stehen lassen, wenn das Produkt ab CH-Lager kommt; sonst Caption korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Instagram bild · 2026-10-26 07:11 UTC · 27 Aufrufe
- Post: https://www.instagram.com/p/De8tuEIjcBl/ · Zwilling: https://www.facebook.com/122102579637350792/posts/122148913683350792
- Text: «Das Gebiss, das aus jedem Outfit einen Vampir macht 🧛 Graf-Dracula-Gebiss in Weiss, verkauft im Bündel zu 10 Stück – genug für die ganze G…»
- (+ 2 Hinweise, siehe Hinweis-Liste)
- **WARNUNG VERSAND:** Lieferzeit-Zusage kürzer als die ehrliche Angabe 10–20 Werktage: «weizer Lager, meist in 2–3 Werktagen bei dir Gratis Vers»  
  → Vorschlag: nur stehen lassen, wenn das Produkt ab CH-Lager kommt; sonst Caption korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Instagram karussell · 2026-11-26 16:09 UTC · 26 Aufrufe
- Post: https://www.instagram.com/p/DgNf7UVCNjN/
- Text: «Kaffeebecher in Gelb oder Dunkelblau? ☕ Der Kaffeebecher ist aus Edelstahl und fasst 300 ml. Er kommt ohne Henkel aus, das Design ist schli…»
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «ck Week bis 30.11.: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Instagram bild · 2026-10-28 07:31 UTC · 25 Aufrufe
- Post: https://www.instagram.com/p/DfB5nhuilNe/ · Zwilling: https://www.facebook.com/122102579637350792/posts/122149359501350792
- Text: «Der Auftritt für den Grafen 🦇 Kostüm «Vampir» von Widmann in Erwachsenengrösse. Das Bild zeigt es mit Zubehör – was genau im Lieferumfang …»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG VERSAND:** Lieferzeit-Zusage kürzer als die ehrliche Angabe 10–20 Werktage: «weizer Lager, meist in 2–3 Werktagen bei dir Gratis Vers»  
  → Vorschlag: nur stehen lassen, wenn das Produkt ab CH-Lager kommt; sonst Caption korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Instagram bild · 2026-11-29 15:11 UTC · 23 Aufrufe
- Post: https://www.instagram.com/p/DgVHx26iKJ3/
- Text: «Press-on-Nägel mit Schneeflocken-Glitzer · CHF 16.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür ehrlich…»
- Produkt: Press-on-Nägel mit Schneeflocken-Glitzer (ACTIVE, https://luxestyle.ch/products/press-on-nagel-mit-schneeflocken-glitzer-614800, SKU CJYD375154101AZ) — Zuordnung: erste Zeile
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-29 14:25 UTC gepostet: (geplant, Metricool 446397470)  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Instagram karussell · 2026-11-27 16:08 UTC · 22 Aufrufe
- Post: https://www.instagram.com/p/DgQEsKDCokn/
- Text: «Fünf Wichtel für deine Weihnachtsdeko 🎄 Die Weihnachts-Plüschfiguren im 5er-Set sind aus Stoff. Jede Figur trägt eine andere Mütze und hat…»
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «. 🖤 Black Friday: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Instagram karussell · 2026-11-29 16:07 UTC · 19 Aufrufe
- Post: https://www.instagram.com/p/DgVOH0LiMFj/
- Text: «Rot, Blau, Schwarz, Dunkelgrau oder Silber? 💳 Das Kartenetui ist aus einer Aluminiumlegierung, schlicht und minimalistisch. Darin haben de…»
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «bis morgen, 30.11.: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Instagram karussell · 2026-11-28 16:05 UTC · 19 Aufrufe
- Post: https://www.instagram.com/p/DgSpF06DTWY/
- Text: «Warmlicht, Farblicht oder ganz ohne Licht: welche nimmst du? 🎄 Die Weihnachtsgirlande ist aus PVC und mit Kiefernzapfen, roten Beeren und …»
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «ck Week bis 30.11.: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Facebook album · 2026-11-11 11:15 UTC · 3 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122152554969350792 · Zwilling: https://www.instagram.com/p/DfmWjVnDWbs/
- Text: «Wichtelgeschenk für sie gesucht, das unter CHF 20 bleibt? 🍪 Ein nachgebildeter Keks auf brauner Spange (4 g, Kunstharz), wahlweise als Her…»
- Produkt: Haarspange Keks (ACTIVE, https://luxestyle.ch/products/schokoladen-ohrring-haarstecker-609700, SKU CJJT298338704DW) — Zuordnung: erste Zeile
- (+ 2 Hinweise, siehe Hinweis-Liste)
- **WARNUNG PREIS:** veraltet: Caption CHF 20.00, Shop CHF 15.90 («Haarspange Keks», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### WARNUNG · Facebook bild · 2026-10-27 16:50 UTC · 3 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122149221183350792 · Zwilling: https://www.instagram.com/p/DfAU7Keigyq/
- Text: «Schwarz-rot, lang, mit Pony: die Perücke für die Vampirin 🧛‍♀️ Von Widmann – macht aus jedem schwarzen Outfit einen Halloween-Look. CHF 24…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG VERSAND:** Lieferzeit-Zusage kürzer als die ehrliche Angabe 10–20 Werktage: «weizer Lager, meist in 2–3 Werktagen bei dir Gratis Vers»  
  → Vorschlag: nur stehen lassen, wenn das Produkt ab CH-Lager kommt; sonst Caption korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### WARNUNG · Facebook album · 2026-11-26 16:07 UTC · 2 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122155926693350792 · Zwilling: https://www.instagram.com/p/DgNf7UVCNjN/
- Text: «Kaffeebecher in Gelb oder Dunkelblau? ☕ Der Kaffeebecher ist aus Edelstahl und fasst 300 ml. Er kommt ohne Henkel aus, das Design ist schli…»
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «ck Week bis 30.11.: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### WARNUNG · Facebook bild · 2026-10-27 07:20 UTC · 2 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122149125927350792 · Zwilling: https://www.instagram.com/p/De_TqrLCINz/
- Text: «Untot und blutverschmiert 🧟 Kostüm «Priester Zombie» von Widmann – für alle, die an Halloween auffallen wollen. CHF 35.90 Noch rechtzeitig…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG VERSAND:** Lieferzeit-Zusage kürzer als die ehrliche Angabe 10–20 Werktage: «weizer Lager, meist in 2–3 Werktagen bei dir Gratis Vers»  
  → Vorschlag: nur stehen lassen, wenn das Produkt ab CH-Lager kommt; sonst Caption korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### WARNUNG · Pinterest pin · 2026-11-27 04:47 UTC · 1 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645586716288/
- Text: «Kaffeebecher in Gelb oder Dunkelblau? ☕ Der Kaffeebecher ist aus Edelstahl und fasst 300 ml. Er kommt ohne Henkel aus, das Design ist schli…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «ck Week bis 30.11.: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### WARNUNG · Facebook bild · 2026-10-28 07:30 UTC · 1 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122149359501350792 · Zwilling: https://www.instagram.com/p/DfB5nhuilNe/
- Text: «Der Auftritt für den Grafen 🦇 Kostüm «Vampir» von Widmann in Erwachsenengrösse. Das Bild zeigt es mit Zubehör – was genau im Lieferumfang …»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG VERSAND:** Lieferzeit-Zusage kürzer als die ehrliche Angabe 10–20 Werktage: «weizer Lager, meist in 2–3 Werktagen bei dir Gratis Vers»  
  → Vorschlag: nur stehen lassen, wenn das Produkt ab CH-Lager kommt; sonst Caption korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### WARNUNG · Facebook bild · 2026-10-26 16:41 UTC · 1 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122149007373350792 · Zwilling: https://www.instagram.com/p/De9vCzBiq0U/
- Text: «Für kleine Hexen 🧙‍♀️ Kleid und Hut von Widmann – fertig für die Halloween-Runde. Grössen stehen auf der Produktseite. CHF 38.90 Bestell j…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG VERSAND:** Lieferzeit-Zusage kürzer als die ehrliche Angabe 10–20 Werktage: «weizer Lager, meist in 2–3 Werktagen bei dir Gratis Vers»  
  → Vorschlag: nur stehen lassen, wenn das Produkt ab CH-Lager kommt; sonst Caption korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### WARNUNG · Instagram video · 2026-12-03 08:05 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DgejbNOAILN/ · Zwilling: https://facebook.com/reel/1184131037457079
- Text: «Nahtloser Bodysuit 👀 «Nahtloser Bodysuit mit Bauchkontrolle» — Dieser hochwertige Bodysuit formt deine Silhouette diskret und effektiv. CH…»
- Produkt: Nahtloser Bodysuit mit Bauchkontrolle (ACTIVE, https://luxestyle.ch/products/nahtloser-bodysuit-mit-bauchkontrolle-981185, SKU CJ-CJLS292395501AZ) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-03 07:06 UTC gepostet: https://www.instagram.com/reel/DgejbNOAILN/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-03 08:05 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1184131037457079 · Zwilling: https://www.instagram.com/reel/DgejbNOAILN/
- Text: «Nahtloser Bodysuit 👀 «Nahtloser Bodysuit mit Bauchkontrolle» — Dieser hochwertige Bodysuit formt deine Silhouette diskret und effektiv. CH…»
- Produkt: Nahtloser Bodysuit mit Bauchkontrolle (ACTIVE, https://luxestyle.ch/products/nahtloser-bodysuit-mit-bauchkontrolle-981185, SKU CJ-CJLS292395501AZ) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-03 07:05 UTC gepostet: https://www.facebook.com/reel/1184131037457079/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-02 10:05 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DgcM0PEBgTx/ · Zwilling: https://facebook.com/reel/2285891921987515
- Text: «Gemüsebrett mit Sieb 👀 «Faltbares Gemüsebrett mit Sieb» — Für die Zubereitung von Gemüse und das Abspülen von Zutaten bietet das faltbare …»
- Produkt: Faltbares Gemüsebrett mit Sieb (ACTIVE, https://luxestyle.ch/products/faltbares-gemusebrett-mit-sieb-f6e204, SKU CJ-B4A69B3D-937D-4929-8895-7) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-02 09:11 UTC gepostet: https://www.instagram.com/reel/DgcM0PEBgTx/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-02 10:05 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/2285891921987515 · Zwilling: https://www.instagram.com/reel/DgcM0PEBgTx/
- Text: «Gemüsebrett mit Sieb 👀 «Faltbares Gemüsebrett mit Sieb» — Für die Zubereitung von Gemüse und das Abspülen von Zutaten bietet das faltbare …»
- Produkt: Faltbares Gemüsebrett mit Sieb (ACTIVE, https://luxestyle.ch/products/faltbares-gemusebrett-mit-sieb-f6e204, SKU CJ-B4A69B3D-937D-4929-8895-7) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-02 09:10 UTC gepostet: https://www.facebook.com/reel/2285891921987515/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram bild · 2026-12-01 17:31 UTC · n/a Aufrufe
- Post: https://www.instagram.com/stories/luxestyle.ch/4042661120975569964 · Zwilling: https://facebook.com/122108214291350792/posts/2358096701618041
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Facebook bild · 2026-12-01 17:31 UTC · n/a Aufrufe
- Post: https://facebook.com/122108214291350792/posts/2358096701618041 · Zwilling: https://www.instagram.com/stories/luxestyle.ch/4042661120975569964
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: FB-API POST /{post-id} message=… [Q1]

### WARNUNG · Instagram bild · 2026-12-01 08:40 UTC · n/a Aufrufe
- Post: https://www.instagram.com/stories/luxestyle.ch/4042393488955299834
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Facebook bild · 2026-12-01 08:40 UTC · n/a Aufrufe
- Post: https://facebook.com/122108214291350792/posts/1140820931893878
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: FB-API POST /{post-id} message=… [Q1]

### WARNUNG · Instagram bild · 2026-12-01 04:57 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DgZEQyyilB2/
- Text: «Nordisches Kristallpendel · CHF 45.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür ehrlich angeschrieben …»
- Produkt: Nordisches Kristallpendel (ACTIVE, https://luxestyle.ch/products/nordisches-kristallpendel-462272, SKU CJSN137950901AZ) — Zuordnung: erste Zeile
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-01 03:58 UTC gepostet: https://www.instagram.com/p/DgZEQyyilB2/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Instagram bild · 2026-12-01 00:19 UTC · n/a Aufrufe
- Post: https://www.instagram.com/stories/luxestyle.ch/4042141361624672500
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Facebook bild · 2026-12-01 00:19 UTC · n/a Aufrufe
- Post: https://facebook.com/122108214291350792/posts/1738500691027827
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: FB-API POST /{post-id} message=… [Q1]

### WARNUNG · Instagram bild · 2026-11-30 15:47 UTC · n/a Aufrufe
- Post: https://www.instagram.com/stories/luxestyle.ch/4041883269800313967
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Facebook bild · 2026-11-30 15:47 UTC · n/a Aufrufe
- Post: https://facebook.com/122108214291350792/posts/1025168553254437
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: FB-API POST /{post-id} message=… [Q1]

### WARNUNG · Instagram bild · 2026-11-30 13:10 UTC · n/a Aufrufe · GEPLANT (ERROR (The media could not be fetched from this URI: https://cdn.shopify.com/s/files/1/0943/6856/3585/files/eb0e98e3-bc81-4f60-934b-03b8412da873.jpg?v=1795710245&format=pjpg&width=1080.Please check the limitations section in our development document for more information: https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-user/media#creating))
- Post: (geplant, Metricool 447623332)
- Text: «Eleganter Off-Shoulder-Maxi mit offenem Rücken · CHF 55.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür e…»
- Produkt: Eleganter Off-Shoulder-Maxi mit offenem Rücken (ACTIVE, https://luxestyle.ch/products/eleganter-off-shoulder-maxi-mit-offenem-rucken-614800, SKU CJ-CJLY375180801AZ) — Zuordnung: erste Zeile
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-30 12:22 UTC gepostet: (geplant, Metricool 447554379)  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Instagram bild · 2026-11-30 06:15 UTC · n/a Aufrufe
- Post: https://www.instagram.com/stories/luxestyle.ch/4041595290103975969
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Facebook bild · 2026-11-30 06:15 UTC · n/a Aufrufe
- Post: https://facebook.com/122108214291350792/posts/1952100889087684
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: FB-API POST /{post-id} message=… [Q1]

### WARNUNG · Instagram bild · 2026-11-30 06:13 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DgWoP7biIzA/
- Text: «Bodycon-Set mit Rüschenärmeln · CHF 28.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür ehrlich angeschrie…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-30 05:14 UTC gepostet: https://www.instagram.com/p/DgWoP7biIzA/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Pinterest pin · 2026-11-30 04:46 UTC · 0 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645586968346/
- Text: «Rot, Blau, Schwarz, Dunkelgrau oder Silber? 💳 Das Kartenetui ist aus einer Aluminiumlegierung, schlicht und minimalistisch. Darin haben de…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «bis morgen, 30.11.: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### WARNUNG · Instagram bild · 2026-11-29 20:38 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DgVmcfAioRl/
- Text: «Grosse Formen, grosser Auftritt: Die Statement-Ohrringe «Retro» verleihen jedem Look den gewissen Wow-Effekt. Statement-Ohrringe «Retro» · …»
- Produkt: Statement-Ohrringe «Retro» · geometrisch & oversized (ACTIVE, https://luxestyle.ch/products/statement-ohrringe-retro-geometrisch-oversized, SKU CJLX291650701AZ) — Zuordnung: Ledger kimi-grosse-formen-grosser-auftritt-d-15
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-29 19:39 UTC gepostet: https://www.instagram.com/p/DgVmcfAioRl/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook bild · 2026-11-29 17:00 UTC · n/a Aufrufe
- Post: https://facebook.com/122108214291350792/posts/122156664609350792 · Zwilling: https://www.instagram.com/p/DgVOH0LiMFj/
- Text: «Rot, Blau, Schwarz, Dunkelgrau oder Silber? 💳 Das Kartenetui ist aus einer Aluminiumlegierung, schlicht und minimalistisch. Darin haben de…»
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «bis morgen, 30.11.: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: FB-API POST /{post-id} message=… [Q1]

### WARNUNG · Instagram bild · 2026-11-29 17:00 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DgVOH0LiMFj/ · Zwilling: https://facebook.com/122108214291350792/posts/122156664609350792
- Text: «Rot, Blau, Schwarz, Dunkelgrau oder Silber? 💳 Das Kartenetui ist aus einer Aluminiumlegierung, schlicht und minimalistisch. Darin haben de…»
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «bis morgen, 30.11.: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Instagram bild · 2026-11-29 16:11 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DgVHx26iKJ3/
- Text: «Press-on-Nägel mit Schneeflocken-Glitzer · CHF 16.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür ehrlich…»
- Produkt: Press-on-Nägel mit Schneeflocken-Glitzer (ACTIVE, https://luxestyle.ch/products/press-on-nagel-mit-schneeflocken-glitzer-614800, SKU CJYD375154101AZ) — Zuordnung: erste Zeile
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-29 14:25 UTC gepostet: (geplant, Metricool 446397470)  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook album · 2026-11-29 16:06 UTC · 0 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122156664609350792 · Zwilling: https://www.instagram.com/p/DgVOH0LiMFj/
- Text: «Rot, Blau, Schwarz, Dunkelgrau oder Silber? 💳 Das Kartenetui ist aus einer Aluminiumlegierung, schlicht und minimalistisch. Darin haben de…»
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «bis morgen, 30.11.: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### WARNUNG · Instagram bild · 2026-11-29 16:04 UTC · n/a Aufrufe
- Post: https://www.instagram.com/stories/luxestyle.ch/4041169496156474428
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Facebook bild · 2026-11-29 16:04 UTC · n/a Aufrufe
- Post: https://facebook.com/122108214291350792/posts/1848492453011857
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: FB-API POST /{post-id} message=… [Q1]

### WARNUNG · Instagram bild · 2026-11-29 07:50 UTC · n/a Aufrufe
- Post: https://www.instagram.com/stories/luxestyle.ch/4040918275340458552
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Facebook bild · 2026-11-29 07:50 UTC · n/a Aufrufe
- Post: https://facebook.com/122108214291350792/posts/1720470983020158
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: FB-API POST /{post-id} message=… [Q1]

### WARNUNG · Instagram bild · 2026-11-29 07:49 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DgUOcRLCsYg/
- Text: «Titanium-Kochgeschirr-Set für Outdoor · CHF 61.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür ehrlich an…»
- Produkt: Titanium-Kochgeschirr-Set für Outdoor (ACTIVE, https://luxestyle.ch/products/titanium-kochgeschirr-set-fur-outdoor-601900, SKU CJ-2611161456261601900) — Zuordnung: erste Zeile
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-29 06:50 UTC gepostet: https://www.instagram.com/p/DgUOcRLCsYg/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Instagram bild · 2026-11-28 19:48 UTC · n/a Aufrufe
- Post: https://www.instagram.com/stories/luxestyle.ch/4040555100363049169
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Facebook bild · 2026-11-28 19:48 UTC · n/a Aufrufe
- Post: https://facebook.com/122108214291350792/posts/2093684454657877
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: FB-API POST /{post-id} message=… [Q1]

### WARNUNG · Facebook bild · 2026-11-28 17:00 UTC · n/a Aufrufe
- Post: https://facebook.com/122108214291350792/posts/122156414337350792 · Zwilling: https://www.instagram.com/p/DgSpF06DTWY/
- Text: «Warmlicht, Farblicht oder ganz ohne Licht: welche nimmst du? 🎄 Die Weihnachtsgirlande ist aus PVC und mit Kiefernzapfen, roten Beeren und …»
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «ck Week bis 30.11.: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: FB-API POST /{post-id} message=… [Q1]

### WARNUNG · Instagram bild · 2026-11-28 17:00 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DgSpF06DTWY/ · Zwilling: https://facebook.com/122108214291350792/posts/122156414337350792
- Text: «Warmlicht, Farblicht oder ganz ohne Licht: welche nimmst du? 🎄 Die Weihnachtsgirlande ist aus PVC und mit Kiefernzapfen, roten Beeren und …»
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «ck Week bis 30.11.: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Facebook album · 2026-11-28 16:04 UTC · 0 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122156414337350792 · Zwilling: https://www.instagram.com/p/DgSpF06DTWY/
- Text: «Warmlicht, Farblicht oder ganz ohne Licht: welche nimmst du? 🎄 Die Weihnachtsgirlande ist aus PVC und mit Kiefernzapfen, roten Beeren und …»
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «ck Week bis 30.11.: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### WARNUNG · Instagram bild · 2026-11-28 15:23 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DgSdfKfiJra/
- Text: «Wasserdichter Multifunktionskamera-Rucksack · CHF 37.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür ehrl…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-28 14:23 UTC gepostet: https://www.instagram.com/p/DgSdfKfiJra/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Instagram bild · 2026-11-28 10:49 UTC · n/a Aufrufe
- Post: https://www.instagram.com/stories/luxestyle.ch/4040284105827996484
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Facebook bild · 2026-11-28 10:49 UTC · n/a Aufrufe
- Post: https://facebook.com/122108214291350792/posts/1528138479204080
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: FB-API POST /{post-id} message=… [Q1]

### WARNUNG · Instagram bild · 2026-11-28 07:49 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DgRphq3jUIx/
- Text: «Neu bei LuxeStyle 🇨🇭 Mary-Jane-Ballerina «Dolce» · Lack, mit Riemchen · CHF 34.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferun…»
- Produkt: Mary-Jane-Ballerina «Dolce» · Lack, mit Riemchen (ACTIVE, https://luxestyle.ch/products/mary-jane-ballerina-dolce-lack-mit-riemchen, SKU CJYD292379001AZ) — Zuordnung: Ledger kimi-glanzauftritt-garantiert-der-mar-15
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-28 06:49 UTC gepostet: https://www.instagram.com/p/DgRphq3jUIx/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Pinterest pin · 2026-11-28 04:46 UTC · 0 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645586796815/
- Text: «Fünf Wichtel für deine Weihnachtsdeko 🎄 Die Weihnachts-Plüschfiguren im 5er-Set sind aus Stoff. Jede Figur trägt eine andere Mütze und hat…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «. 🖤 Black Friday: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### WARNUNG · Instagram bild · 2026-11-28 01:36 UTC · n/a Aufrufe
- Post: https://www.instagram.com/stories/luxestyle.ch/4040005289075455227
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Facebook bild · 2026-11-28 01:36 UTC · n/a Aufrufe
- Post: https://facebook.com/122108214291350792/posts/1689286756171845
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: FB-API POST /{post-id} message=… [Q1]

### WARNUNG · Instagram bild · 2026-11-28 01:34 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DgQ-vCLis3n/
- Text: «Zeit für wilden Glamour: Diese Plateau-Pumps im Leo-Look mit zartem Knöchelriemen sind der Hingucker schlechthin. Plateau-Pumps «Wild» · CH…»
- Produkt: Plateau-Pumps «Wild» · Leoparden-Print, Knöchelriemen (ACTIVE, https://luxestyle.ch/products/plateau-pumps-wild-leoparden-print-knochelriemen, SKU CJYD292367701AZ) — Zuordnung: Ledger kimi-zeit-f-r-wilden-glamour-diese-pl-15
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-28 00:35 UTC gepostet: https://www.instagram.com/p/DgQ-vCLis3n/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook bild · 2026-11-27 17:00 UTC · n/a Aufrufe
- Post: https://facebook.com/122108214291350792/posts/122156186031350792 · Zwilling: https://www.instagram.com/p/DgQEsKDCokn/
- Text: «Fünf Wichtel für deine Weihnachtsdeko 🎄 Die Weihnachts-Plüschfiguren im 5er-Set sind aus Stoff. Jede Figur trägt eine andere Mütze und hat…»
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «. 🖤 Black Friday: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: FB-API POST /{post-id} message=… [Q1]

### WARNUNG · Instagram bild · 2026-11-27 17:00 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DgQEsKDCokn/ · Zwilling: https://facebook.com/122108214291350792/posts/122156186031350792
- Text: «Fünf Wichtel für deine Weihnachtsdeko 🎄 Die Weihnachts-Plüschfiguren im 5er-Set sind aus Stoff. Jede Figur trägt eine andere Mütze und hat…»
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «. 🖤 Black Friday: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Instagram bild · 2026-11-27 16:48 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DgQCc6Nip3r/
- Text: «Samtiges Retro-Feeling für deinen Look – die «Velours» Cap sitzt dank verstellbarem Riemen immer perfekt. Samt-Cap «Velours» · CHF 19.90 Kl…»
- Produkt: Samt-Cap «Velours» · Retro Baseball-Mütze, verstellbar (ACTIVE, https://luxestyle.ch/products/samt-cap-velours-retro-baseball-mutze-verstellbar, SKU CJMZ292572201AZ) — Zuordnung: Ledger kimi-samtiges-retro-feeling-f-r-deine-15
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-27 15:49 UTC gepostet: https://www.instagram.com/p/DgQCc6Nip3r/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook album · 2026-11-27 16:07 UTC · 0 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122156186031350792 · Zwilling: https://www.instagram.com/p/DgQEsKDCokn/
- Text: «Fünf Wichtel für deine Weihnachtsdeko 🎄 Die Weihnachts-Plüschfiguren im 5er-Set sind aus Stoff. Jede Figur trägt eine andere Mütze und hat…»
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «. 🖤 Black Friday: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### WARNUNG · Instagram bild · 2026-11-27 15:10 UTC · n/a Aufrufe
- Post: https://www.instagram.com/stories/luxestyle.ch/4039690406937023234
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Facebook bild · 2026-11-27 15:10 UTC · n/a Aufrufe
- Post: https://facebook.com/122108214291350792/posts/1192320713460271
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: FB-API POST /{post-id} message=… [Q1]

### WARNUNG · Instagram bild · 2026-11-27 04:35 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DgOuiH0Cub1/
- Text: «Statement-Piece gefällig? Oversized-Sonnenbrille «Street» · CHF 19.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werkta…»
- Produkt: Oversized-Sonnenbrille «Street» · getönt, Square-Style (3 Farben) (ACTIVE, https://luxestyle.ch/products/oversized-sonnenbrille-street-getont-square-style-3-farben, SKU CJCF291677701AZ) — Zuordnung: Ledger kimi-statement-piece-gef-llig-die-ove-15
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-27 03:35 UTC gepostet: https://www.instagram.com/p/DgOuiH0Cub1/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Instagram bild · 2026-11-27 04:35 UTC · n/a Aufrufe
- Post: https://www.instagram.com/stories/luxestyle.ch/4039370793883810280
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Facebook bild · 2026-11-27 04:35 UTC · n/a Aufrufe
- Post: https://facebook.com/122108214291350792/posts/1659198315935220
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: FB-API POST /{post-id} message=… [Q1]

### WARNUNG · Instagram bild · 2026-11-26 19:52 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DgNyr0oiFM9/
- Text: «Ohrringe «Duo» · CHF 29.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür ehrlich angeschrieben · 30 Tage R…»
- Produkt: Ohrringe «Duo» · 2-fach tragbar, Zirkonia in Silber-Optik (ACTIVE, https://luxestyle.ch/products/ohrringe-duo-2-fach-tragbar-zirkonia-in-silber-optik, SKU CJLX291638001AZ) — Zuordnung: Ledger kimi-ein-paar-zwei-looks-die-ohrringe-15
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-26 18:52 UTC gepostet: https://www.instagram.com/p/DgNyr0oiFM9/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook bild · 2026-11-26 17:00 UTC · n/a Aufrufe
- Post: https://facebook.com/122108214291350792/posts/122155926693350792 · Zwilling: https://www.instagram.com/p/DgNf7UVCNjN/
- Text: «Kaffeebecher in Gelb oder Dunkelblau? ☕ Der Kaffeebecher ist aus Edelstahl und fasst 300 ml. Er kommt ohne Henkel aus, das Design ist schli…»
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «ck Week bis 30.11.: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: FB-API POST /{post-id} message=… [Q1]

### WARNUNG · Instagram bild · 2026-11-26 17:00 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DgNf7UVCNjN/ · Zwilling: https://facebook.com/122108214291350792/posts/122155926693350792
- Text: «Kaffeebecher in Gelb oder Dunkelblau? ☕ Der Kaffeebecher ist aus Edelstahl und fasst 300 ml. Er kommt ohne Henkel aus, das Design ist schli…»
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «ck Week bis 30.11.: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Instagram bild · 2026-11-26 16:23 UTC · n/a Aufrufe
- Post: https://www.instagram.com/stories/luxestyle.ch/4039002380464299068
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Facebook bild · 2026-11-26 16:23 UTC · n/a Aufrufe
- Post: https://facebook.com/122108214291350792/posts/1119123547602844
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: FB-API POST /{post-id} message=… [Q1]

### WARNUNG · Instagram bild · 2026-11-26 13:49 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DgNJQ9pCJI8/
- Text: «Offenes Armband «Metallic» · CHF 14.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür ehrlich angeschrieben…»
- Produkt: Offenes Armband «Metallic» · verstellbarer Cuff (4 Farben) (ACTIVE, https://luxestyle.ch/products/offenes-armband-metallic-verstellbarer-cuff-4-farben, SKU CJSL291703201AZ) — Zuordnung: Ledger kimi-minimalistisch-verstellbar-wunde-15
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-26 12:51 UTC gepostet: https://www.instagram.com/p/DgNJQ9pCJI8/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Instagram video · 2026-11-26 10:05 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DgMv0A7B1TQ/ · Zwilling: https://facebook.com/reel/1680426963717124
- Text: «Dreifach LED-Makeup-Spiegel mit USB-Ladefunktion ab CHF 38.90 · Gratis Versand ab CHF 50 · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/dre…»
- Produkt: Dreifach LED-Makeup-Spiegel mit USB-Ladefunktion (ACTIVE, https://luxestyle.ch/products/dreifach-led-makeup-spiegel-mit-usb-ladefunkti-605600, SKU CJYD219847201AZ) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-26 09:10 UTC gepostet: https://www.instagram.com/reel/DgMv0A7B1TQ/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-11-26 10:05 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1680426963717124 · Zwilling: https://www.instagram.com/reel/DgMv0A7B1TQ/
- Text: «Dreifach LED-Makeup-Spiegel mit USB-Ladefunktion ab CHF 38.90 · Gratis Versand ab CHF 50 · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/dre…»
- Produkt: Dreifach LED-Makeup-Spiegel mit USB-Ladefunktion (ACTIVE, https://luxestyle.ch/products/dreifach-led-makeup-spiegel-mit-usb-ladefunkti-605600, SKU CJYD219847201AZ) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-26 09:08 UTC gepostet: https://www.facebook.com/reel/1680426963717124/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram bild · 2026-11-26 06:48 UTC · n/a Aufrufe
- Post: https://www.instagram.com/stories/luxestyle.ch/4038713227336327979
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Facebook bild · 2026-11-26 06:48 UTC · n/a Aufrufe
- Post: https://facebook.com/122108214291350792/posts/1132723009367868
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: FB-API POST /{post-id} message=… [Q1]

### WARNUNG · Instagram bild · 2026-11-26 06:47 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DgMY9TnCEZ0/
- Text: «Herz-Muschel-Anhänger · CHF 14.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür ehrlich angeschrieben · 30…»
- Produkt: Herz-Muschel-Anhänger · Titanstahl, wasserfest (Stahl/Roségold/Gold) (ACTIVE, https://luxestyle.ch/products/herz-muschel-anhanger-titanstahl-wasserfest-stahl-rosegold-gold, SKU CJLX291705301AZ) — Zuordnung: Ledger kimi-ein-herz-aus-muschelglanz-das-je-15
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-26 05:48 UTC gepostet: https://www.instagram.com/p/DgMY9TnCEZ0/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Instagram bild · 2026-11-25 23:09 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DgLkcbbih2p/
- Text: «Dein Herz schlägt für den Mond – diese zarte Herz-Mond-Kette umschmeichelt dein Schlüsselbein wie ein leiser Liebesbeweis. Herz-Mond-Halske…»
- Produkt: Herz-Mond-Halskette · zarte Schlüsselbein-Kette (Silber-Optik) (ACTIVE, https://luxestyle.ch/products/herz-mond-halskette-zarte-schlusselbein-kette-silber-optik, SKU CJLX291744001AZ) — Zuordnung: Ledger kimi-dein-herz-schl-gt-f-r-den-mond-d-15
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-25 22:10 UTC gepostet: https://www.instagram.com/p/DgLkcbbih2p/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook bild · 2026-11-25 18:00 UTC · n/a Aufrufe
- Post: https://facebook.com/122108214291350792/posts/122155692567350792 · Zwilling: https://www.instagram.com/p/DgLCN9uCEQ2/
- Text: «Black Week bei LuxeStyle 🖤 15 % auf alles ab CHF 80 – automatisch im Warenkorb, kein Code nötig. Nur bis Montag, 30. November. Mode, Techn…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-25 17:10 UTC gepostet: https://www.facebook.com/122102579637350792/posts/122155692591350792  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram bild · 2026-11-25 18:00 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DgLCN9uCEQ2/ · Zwilling: https://facebook.com/122108214291350792/posts/122155692567350792
- Text: «Black Week bei LuxeStyle 🖤 15 % auf alles ab CHF 80 – automatisch im Warenkorb, kein Code nötig. Nur bis Montag, 30. November. Mode, Techn…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-25 17:11 UTC gepostet: https://www.instagram.com/p/DgLCN9uCEQ2/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Instagram bild · 2026-11-25 16:58 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DgK5-yeiEgG/
- Text: «Verwandle jeden Raum in ein Meer aus warmem Sonnenuntergangslicht – 16 Farben, stufenlos dimmbar. Sonnenuntergang-Projektionslampe · CHF 24…»
- Produkt: Sonnenuntergang-Projektionslampe · 16 Farben, dimmbar (ACTIVE, https://luxestyle.ch/products/sunset-projection-lamp-16-colors-adjustable, SKU LX-LAMP-WHITE) — Zuordnung: Ledger kimi-verwandle-jeden-raum-in-ein-meer-15
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-25 15:59 UTC gepostet: https://www.instagram.com/p/DgK5-yeiEgG/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Instagram bild · 2026-11-25 16:48 UTC · n/a Aufrufe
- Post: https://www.instagram.com/stories/luxestyle.ch/4038290459973227569
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Facebook bild · 2026-11-25 16:48 UTC · n/a Aufrufe
- Post: https://facebook.com/122108214291350792/posts/1137322895573577
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: FB-API POST /{post-id} message=… [Q1]

### WARNUNG · Instagram bild · 2026-11-25 10:49 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DgKPvmNjXWe/
- Text: «Neu bei LuxeStyle 🇨🇭 Thermo-Isolierbecher · Edelstahl, hält warm & kalt (Suppe & Kaffee) · CHF 16.90 Kleiner Schweizer Shop aus Belp, kei…»
- Produkt: Thermo-Isolierbecher · Edelstahl, hält warm & kalt (Suppe & Kaffee) (ACTIVE, https://luxestyle.ch/products/thermo-isolierbecher-edelstahl-halt-warm-kalt-suppe-kaffee, SKU CJYD291498201AZ) — Zuordnung: Ledger kimi-geniesse-deine-suppe-oder-deinen-15
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-25 09:49 UTC gepostet: https://www.instagram.com/p/DgKPvmNjXWe/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Instagram bild · 2026-11-25 06:38 UTC · n/a Aufrufe
- Post: https://www.instagram.com/stories/luxestyle.ch/4037983436081357460
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Facebook bild · 2026-11-25 06:38 UTC · n/a Aufrufe
- Post: https://facebook.com/122108214291350792/posts/1769104184686817
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: FB-API POST /{post-id} message=… [Q1]

### WARNUNG · Instagram bild · 2026-11-25 04:38 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DgJlSVjij_s/
- Text: «Rechteckig, Unisex Armbanduhr «Rettangolo» · CHF 39.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür ehrli…»
- Produkt: Armbanduhr «Rettangolo» – Rechteckig, Unisex (ACTIVE, https://luxestyle.ch/products/armbanduhr-rettangolo-rechteckig-unisex, SKU CJNS291439601AZ) — Zuordnung: Ledger kimi-edles-design-trifft-auf-zeitlose-15
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-25 03:38 UTC gepostet: https://www.instagram.com/p/DgJlSVjij_s/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Instagram bild · 2026-11-24 21:32 UTC · n/a Aufrufe
- Post: https://www.instagram.com/stories/luxestyle.ch/4037708344793383110
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Facebook bild · 2026-11-24 21:32 UTC · n/a Aufrufe
- Post: https://facebook.com/122108214291350792/posts/1711660407183180
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: FB-API POST /{post-id} message=… [Q1]

### WARNUNG · Instagram bild · 2026-11-24 12:30 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DgH2wQqCM9D/
- Text: «Schneemann, Elch oder Weihnachtsmann: wer sitzt bei dir mit am Tisch? 🎄 Der weihnachtliche Stuhlbezug aus Fleece kommt über die Rückenlehn…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-23 17:00 UTC gepostet: (geplant, Metricool 427963400)  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook bild · 2026-11-22 17:00 UTC · n/a Aufrufe
- Post: https://facebook.com/122108214291350792/posts/122154980013350792 · Zwilling: https://www.instagram.com/p/DgDMUNDCrB5/
- Text: «Was liegt bei dir unter dem Baum, bevor die Geschenke kommen? 🎄 Die Christbaumdecke mit goldenen Pailletten-Schneeflocken liegt rund um de…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-22 16:04 UTC gepostet: https://www.facebook.com/122102579637350792/posts/122154980043350792  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram bild · 2026-11-22 17:00 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DgDMUNDCrB5/ · Zwilling: https://facebook.com/122108214291350792/posts/122154980013350792
- Text: «Was liegt bei dir unter dem Baum, bevor die Geschenke kommen? 🎄 Die Christbaumdecke mit goldenen Pailletten-Schneeflocken liegt rund um de…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-22 16:05 UTC gepostet: https://www.instagram.com/p/DgDMUNDCrB5/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Instagram bild · 2026-11-16 14:00 UTC · n/a Aufrufe · GEPLANT (PENDING (Pending))
- Post: (geplant, Metricool 428827820)
- Text: «Krallenpflege für Hund und Katze 🐾 Entdecke den elektrischen Krallenschleifer und prüfe die Anwendungshinweise im Shop. Gewöhne dein Tier …»
- **WARNUNG FORMAT:** Bild 513×498 — Breite unter 1080  
  → Vorschlag: unscharf: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Pinterest bild · 2026-11-14 20:00 UTC · n/a Aufrufe
- Post: https://www.pinterest.es/pin/1111333645585728818
- Text: «bworld Rennrad mit Radfahrer: Gliedmassen und Kopf sind beweglich, für Kinder ab 4 Jahren. CHF 25.90, ab Schweizer Lager. Gratis Versand ab…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG FORMAT:** Bild 424×484 — Breite unter 1080  
  → Vorschlag: unscharf: löschen und sauber neu posten. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### WARNUNG · Facebook bild · 2026-11-14 19:30 UTC · n/a Aufrufe
- Post: https://facebook.com/122108214291350792/posts/1135077642457526
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: FB-API POST /{post-id} message=… [Q1]

### WARNUNG · Instagram bild · 2026-11-14 19:30 UTC · n/a Aufrufe
- Post: https://www.instagram.com/stories/luxestyle.ch/4030399378929278711
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Facebook bild · 2026-11-13 17:00 UTC · n/a Aufrufe
- Post: https://facebook.com/122108214291350792/posts/2328213768002859
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: FB-API POST /{post-id} message=… [Q1]

### WARNUNG · Instagram bild · 2026-11-13 17:00 UTC · n/a Aufrufe
- Post: https://www.instagram.com/stories/luxestyle.ch/4029600117769811437
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Facebook bild · 2026-11-12 18:00 UTC · n/a Aufrufe
- Post: https://facebook.com/122108214291350792/posts/122152805589350792 · Zwilling: https://www.instagram.com/p/Dfpjy_liBHC/
- Text: «Fürs Wichteln oder den Adventstisch noch eine Idee gesucht? 🦌 Der Kerzenhalter aus Eisen ist als Hirsch beziehungsweise Elch gestaltet, mi…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-12 17:09 UTC gepostet: https://www.facebook.com/122102579637350792/posts/122152805613350792  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram bild · 2026-11-12 18:00 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/Dfpjy_liBHC/ · Zwilling: https://facebook.com/122108214291350792/posts/122152805589350792
- Text: «Fürs Wichteln oder den Adventstisch noch eine Idee gesucht? 🦌 Der Kerzenhalter aus Eisen ist als Hirsch beziehungsweise Elch gestaltet, mi…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-12 17:11 UTC gepostet: https://www.instagram.com/p/Dfpjy_liBHC/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook bild · 2026-11-12 12:30 UTC · n/a Aufrufe
- Post: https://facebook.com/122108214291350792/posts/1160757549758550
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: FB-API POST /{post-id} message=… [Q1]

### WARNUNG · Instagram bild · 2026-11-12 12:30 UTC · n/a Aufrufe
- Post: https://www.instagram.com/stories/luxestyle.ch/4028738486185832383
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Facebook video · 2026-11-12 10:00 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1436435851997086 · Zwilling: https://www.instagram.com/reel/DfosgS9Dmrr/
- Text: «Wellen aus Licht an der Wand. 🌊 Die Projektionsleuchte wirft sanfte Wasserwellen an Wand und Decke, die Lichtfarbe wählst du per Fernbedie…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-12 09:06 UTC gepostet: https://www.facebook.com/reel/1436435851997086/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-11-12 10:00 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DfosgS9Dmrr/ · Zwilling: https://facebook.com/reel/1436435851997086
- Text: «Wellen aus Licht an der Wand. 🌊 Die Projektionsleuchte wirft sanfte Wasserwellen an Wand und Decke, die Lichtfarbe wählst du per Fernbedie…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-12 09:07 UTC gepostet: https://www.instagram.com/reel/DfosgS9Dmrr/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-11-11 20:00 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1441367000897943 · Zwilling: https://www.instagram.com/reel/DfnMYppDaGx/
- Text: «Eine Rose im Glascover mit warmem LED-Licht. 🌹 In sechs Farben wählbar, passend für Dekoration, Partys oder Hochzeiten. Betrieb mit AAA-Ba…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-11 19:06 UTC gepostet: https://www.facebook.com/reel/1441367000897943/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-11-11 20:00 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DfnMYppDaGx/ · Zwilling: https://facebook.com/reel/1441367000897943
- Text: «Eine Rose im Glascover mit warmem LED-Licht. 🌹 In sechs Farben wählbar, passend für Dekoration, Partys oder Hochzeiten. Betrieb mit AAA-Ba…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-11 19:07 UTC gepostet: https://www.instagram.com/reel/DfnMYppDaGx/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook bild · 2026-11-11 12:15 UTC · n/a Aufrufe
- Post: https://facebook.com/122108214291350792/posts/122152554969350792 · Zwilling: https://www.instagram.com/p/DfmWjVnDWbs/
- Text: «Wichtelgeschenk für sie gesucht, das unter CHF 20 bleibt? 🍪 Ein nachgebildeter Keks auf brauner Spange (4 g, Kunstharz), wahlweise als Her…»
- Produkt: Haarspange Keks (ACTIVE, https://luxestyle.ch/products/schokoladen-ohrring-haarstecker-609700, SKU CJJT298338704DW) — Zuordnung: erste Zeile
- (+ 2 Hinweise, siehe Hinweis-Liste)
- **WARNUNG PREIS:** veraltet: Caption CHF 20.00, Shop CHF 15.90 («Haarspange Keks», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: FB-API POST /{post-id} message=… [Q1]

### WARNUNG · Instagram bild · 2026-11-11 12:15 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DfmWjVnDWbs/ · Zwilling: https://facebook.com/122108214291350792/posts/122152554969350792
- Text: «Wichtelgeschenk für sie gesucht, das unter CHF 20 bleibt? 🍪 Ein nachgebildeter Keks auf brauner Spange (4 g, Kunstharz), wahlweise als Her…»
- Produkt: Haarspange Keks (ACTIVE, https://luxestyle.ch/products/schokoladen-ohrring-haarstecker-609700, SKU CJJT298338704DW) — Zuordnung: erste Zeile
- (+ 2 Hinweise, siehe Hinweis-Liste)
- **WARNUNG PREIS:** veraltet: Caption CHF 20.00, Shop CHF 15.90 («Haarspange Keks», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Facebook bild · 2026-11-10 12:30 UTC · n/a Aufrufe
- Post: https://facebook.com/122108214291350792/posts/1702365811464870
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: FB-API POST /{post-id} message=… [Q1]

### WARNUNG · Instagram bild · 2026-11-10 12:30 UTC · n/a Aufrufe
- Post: https://www.instagram.com/stories/luxestyle.ch/4027288926552636904
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Facebook bild · 2026-11-09 16:00 UTC · n/a Aufrufe
- Post: https://facebook.com/122108214291350792/posts/1158068536959635
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: FB-API POST /{post-id} message=… [Q1]

### WARNUNG · Instagram bild · 2026-11-09 16:00 UTC · n/a Aufrufe
- Post: https://www.instagram.com/stories/luxestyle.ch/4026671048136770884
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Facebook video · 2026-11-07 18:00 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/908936765536062
- Text: «Wassersäulen, die leuchten. 🎶 Der LED-Wasser-Speaker lässt farbige Fontänen sprudeln, mit zwei Lautsprechern und 3.5-mm-Anschluss. Im Vide…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-07 17:09 UTC gepostet: https://www.facebook.com/reel/908936765536062/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-11-07 18:00 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/Dfcrxn_GvhT/
- Text: «Wassersäulen, die leuchten. 🎶 Der LED-Wasser-Speaker lässt farbige Fontänen sprudeln, mit zwei Lautsprechern und 3.5-mm-Anschluss. Im Vide…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-07 17:09 UTC gepostet: https://www.instagram.com/reel/Dfcrxn_GvhT/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook bild · 2026-11-07 11:00 UTC · n/a Aufrufe
- Post: https://facebook.com/122108214291350792/posts/122151676791350792 · Zwilling: https://www.instagram.com/p/Dfb7AZuCAtQ/
- Text: «Wichteln steht an und du suchst etwas für einen gemütlichen Sofaabend? 🛋️ Übergrosser Kapuzenpullover mit Taschen, der dich warm einpackt …»
- Produkt: XXL Hoodie-Decke mit Taschen für Sie & Ihn (ACTIVE, https://luxestyle.ch/products/xxl-hoodie-decke-mit-taschen-fur-sie-ihn-059264, SKU CJ-CJSY1589450-Short pink-On) — Zuordnung: erste Zeile
- (+ 2 Hinweise, siehe Hinweis-Liste)
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-10-06 04:14 UTC gepostet: https://www.facebook.com/122102579637350792/posts/122143775343350792  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Facebook video · 2026-11-06 10:00 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/4144146969049814 · Zwilling: https://www.instagram.com/reel/DfZPoGfEY3s/
- Text: «Funkelnd, leicht und zeitlos: das Tennisarmband mit Zirkon. ✨ Folge uns für neue Geschenkideen. Link in Bio: luxestyle.ch»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-06 09:04 UTC gepostet: https://www.facebook.com/reel/4144146969049814/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-11-06 10:00 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DfZPoGfEY3s/ · Zwilling: https://facebook.com/reel/4144146969049814
- Text: «Funkelnd, leicht und zeitlos: das Tennisarmband mit Zirkon. ✨ Folge uns für neue Geschenkideen. Link in Bio: luxestyle.ch»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-06 09:06 UTC gepostet: https://www.instagram.com/reel/DfZPoGfEY3s/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-11-05 18:00 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1651496333243305
- Text: «Wasser, das zu schweben scheint. 💧 Beim Anti-Gravitations-Duftbefeuchter scheinen die Tropfen langsam nach oben zu fliessen, dazu befeucht…»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-05 17:11 UTC gepostet: https://www.facebook.com/reel/1651496333243305/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-11-05 18:00 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DfXilV7nPDy/
- Text: «Wasser, das zu schweben scheint. 💧 Beim Anti-Gravitations-Duftbefeuchter scheinen die Tropfen langsam nach oben zu fliessen, dazu befeucht…»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-05 17:14 UTC gepostet: https://www.instagram.com/reel/DfXilV7nPDy/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook bild · 2026-11-04 18:00 UTC · n/a Aufrufe
- Post: https://facebook.com/122108214291350792/posts/122151029157350792 · Zwilling: https://www.instagram.com/p/DfU9OUFirl-/
- Text: «Wichteln im Büro und noch eine Idee für ihn, der pendelt? 🎒 Schlicht und einfarbig aus Polyester, mit USB-Schnittstelle (ohne Kabel) und i…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-04 17:07 UTC gepostet: https://www.facebook.com/122102579637350792/posts/122151029181350792  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram bild · 2026-11-04 18:00 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DfU9OUFirl-/ · Zwilling: https://facebook.com/122108214291350792/posts/122151029157350792
- Text: «Wichteln im Büro und noch eine Idee für ihn, der pendelt? 🎒 Schlicht und einfarbig aus Polyester, mit USB-Schnittstelle (ohne Kabel) und i…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-04 17:08 UTC gepostet: https://www.instagram.com/p/DfU9OUFirl-/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-11-04 10:00 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/2924566081262394 · Zwilling: https://www.instagram.com/reel/DfUGxW7kYzw/
- Text: «Die Wasserwellen-Lampe taucht den Raum in warmes, bewegtes Licht. 🌊✨ Ein ruhiger Akzent für dein Zuhause. Folge uns für neue Ideen. Link i…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-04 09:04 UTC gepostet: https://www.facebook.com/reel/2924566081262394/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-11-04 10:00 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DfUGxW7kYzw/ · Zwilling: https://facebook.com/reel/2924566081262394
- Text: «Die Wasserwellen-Lampe taucht den Raum in warmes, bewegtes Licht. 🌊✨ Ein ruhiger Akzent für dein Zuhause. Folge uns für neue Ideen. Link i…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-04 09:12 UTC gepostet: https://www.instagram.com/reel/DfUGxW7kYzw/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook bild · 2026-10-26 07:10 UTC · 0 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122148913683350792 · Zwilling: https://www.instagram.com/p/De8tuEIjcBl/
- Text: «Das Gebiss, das aus jedem Outfit einen Vampir macht 🧛 Graf-Dracula-Gebiss in Weiss, verkauft im Bündel zu 10 Stück – genug für die ganze G…»
- (+ 2 Hinweise, siehe Hinweis-Liste)
- **WARNUNG VERSAND:** Lieferzeit-Zusage kürzer als die ehrliche Angabe 10–20 Werktage: «weizer Lager, meist in 2–3 Werktagen bei dir Gratis Vers»  
  → Vorschlag: nur stehen lassen, wenn das Produkt ab CH-Lager kommt; sonst Caption korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

</details>

## Hinweise (gesammelt)

333 Hinweise in 254 Beiträgen — kein Handlungsdruck, aber Muster für die Motoren. Dazu 0 Beiträge mit generischen Reichweiten-Hashtags () — die Bild-Queue ersetzt sie seit 23.09. durch Sach-Tags; bestehende Posts deswegen nicht anfassen.

<details><summary>Liste</summary>

| Plattform | Datum | Aufrufe | Klasse | Hinweis | Post |
|---|---|---:|---|---|---|
| TikTok | 2026-11-15 | 273 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «F 19.90 Schweiz: ab Schweizer Lager · Lieferdatum beim» | https://www.tiktok.com/@luxestyle.ch/video/7708352119962733856 |
| TikTok | 2026-11-10 | 270 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «F 45.90 Schweiz: ab Schweizer Lager · Lieferdatum beim» | https://www.tiktok.com/@luxestyle.ch/video/7706590233550277921 |
| TikTok | 2026-11-11 | 265 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «ktage, der Panda ab Schweizer Lager Versand CHF 7, ab C» | https://www.tiktok.com/@luxestyle.ch/video/7706868169293434144 |
| TikTok | 2026-11-06 | 264 | FORMAT | Bild 800×800 — Breite unter 1080 (Medium 1/2) | https://www.tiktok.com/@luxestyle.ch/video/7705106204585954592 |
| TikTok | 2026-11-06 | 264 | FORMAT | Bild 800×800 — Breite unter 1080 (Medium 2/2) | https://www.tiktok.com/@luxestyle.ch/video/7705106204585954592 |
| TikTok | 2026-11-10 | 259 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «eeignet Schweiz: ab Schweizer Lager · Lieferdatum beim» | https://www.tiktok.com/@luxestyle.ch/video/7706466549053361440 |
| TikTok | 2026-11-17 | 254 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 1/3) | https://www.tiktok.com/@luxestyle.ch/video/7709156775815056672 |
| TikTok | 2026-11-17 | 254 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 2/3) | https://www.tiktok.com/@luxestyle.ch/video/7709156775815056672 |
| TikTok | 2026-11-17 | 254 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 3/3) | https://www.tiktok.com/@luxestyle.ch/video/7709156775815056672 |
| TikTok | 2026-11-23 | 254 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 1/4) | https://www.tiktok.com/@luxestyle.ch/video/7711414095441906977 |
| TikTok | 2026-11-23 | 254 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 2/4) | https://www.tiktok.com/@luxestyle.ch/video/7711414095441906977 |
| TikTok | 2026-11-23 | 254 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 3/4) | https://www.tiktok.com/@luxestyle.ch/video/7711414095441906977 |
| TikTok | 2026-11-23 | 254 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 4/4) | https://www.tiktok.com/@luxestyle.ch/video/7711414095441906977 |
| TikTok | 2026-11-10 | 252 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «F 26.90 Schweiz: ab Schweizer Lager · Lieferdatum beim» | https://www.tiktok.com/@luxestyle.ch/video/7706528046089506081 |
| TikTok | 2026-11-08 | 248 | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.tiktok.com/@luxestyle.ch/video/7705754377784479008 |
| TikTok | 2026-11-11 | 246 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «F 35.90 Schweiz: ab Schweizer Lager · Lieferdatum beim» | https://www.tiktok.com/@luxestyle.ch/video/7706960660818775329 |
| TikTok | 2026-11-20 | 245 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 1/3) | https://www.tiktok.com/@luxestyle.ch/video/7710253723938835744 |
| TikTok | 2026-11-20 | 245 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 2/3) | https://www.tiktok.com/@luxestyle.ch/video/7710253723938835744 |
| TikTok | 2026-11-20 | 245 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 3/3) | https://www.tiktok.com/@luxestyle.ch/video/7710253723938835744 |
| TikTok | 2026-11-19 | 241 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 1/4) | https://www.tiktok.com/@luxestyle.ch/video/7709931161593629985 |
| TikTok | 2026-11-19 | 241 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 2/4) | https://www.tiktok.com/@luxestyle.ch/video/7709931161593629985 |
| TikTok | 2026-11-19 | 241 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 3/4) | https://www.tiktok.com/@luxestyle.ch/video/7709931161593629985 |
| TikTok | 2026-11-19 | 241 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 4/4) | https://www.tiktok.com/@luxestyle.ch/video/7709931161593629985 |
| TikTok | 2026-11-22 | 238 | FORMAT | Bild 864×1080 — Breite unter 1080 | https://www.tiktok.com/@luxestyle.ch/video/7711043114382675232 |
| TikTok | 2026-11-24 | 228 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 1/4) | https://www.tiktok.com/@luxestyle.ch/video/7711785685035846951 |
| TikTok | 2026-11-24 | 228 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 2/4) | https://www.tiktok.com/@luxestyle.ch/video/7711785685035846951 |
| TikTok | 2026-11-24 | 228 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 3/4) | https://www.tiktok.com/@luxestyle.ch/video/7711785685035846951 |
| TikTok | 2026-11-24 | 228 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 4/4) | https://www.tiktok.com/@luxestyle.ch/video/7711785685035846951 |
| TikTok | 2026-11-18 | 223 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 1/3) | https://www.tiktok.com/@luxestyle.ch/video/7709559779290533152 |
| TikTok | 2026-11-18 | 223 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 2/3) | https://www.tiktok.com/@luxestyle.ch/video/7709559779290533152 |
| TikTok | 2026-11-18 | 223 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 3/3) | https://www.tiktok.com/@luxestyle.ch/video/7709559779290533152 |
| TikTok | 2026-11-27 | 215 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 1/4) | https://www.tiktok.com/@luxestyle.ch/video/7712900274079239457 |
| TikTok | 2026-11-27 | 215 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 2/4) | https://www.tiktok.com/@luxestyle.ch/video/7712900274079239457 |
| TikTok | 2026-11-27 | 215 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 3/4) | https://www.tiktok.com/@luxestyle.ch/video/7712900274079239457 |
| TikTok | 2026-11-27 | 215 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 4/4) | https://www.tiktok.com/@luxestyle.ch/video/7712900274079239457 |
| TikTok | 2026-11-05 | 208 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «F 19.90 Schweiz: ab Schweizer Lager · Lieferdatum beim» | https://www.tiktok.com/@luxestyle.ch/video/7704735970611973408 |
| TikTok | 2026-11-05 | 208 | FORMAT | Bild 974×1067 — Breite unter 1080 (Medium 1/2) | https://www.tiktok.com/@luxestyle.ch/video/7704735970611973408 |
| TikTok | 2026-11-05 | 208 | FORMAT | Bild 1072×1080 — Breite unter 1080 (Medium 2/2) | https://www.tiktok.com/@luxestyle.ch/video/7704735970611973408 |
| TikTok | 2026-11-28 | 194 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 1/4) | https://www.tiktok.com/@luxestyle.ch/video/7713270302779641127 |
| TikTok | 2026-11-28 | 194 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 2/4) | https://www.tiktok.com/@luxestyle.ch/video/7713270302779641127 |
| TikTok | 2026-11-28 | 194 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 3/4) | https://www.tiktok.com/@luxestyle.ch/video/7713270302779641127 |
| TikTok | 2026-11-28 | 194 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 4/4) | https://www.tiktok.com/@luxestyle.ch/video/7713270302779641127 |
| TikTok | 2026-11-29 | 191 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 1/4) | https://www.tiktok.com/@luxestyle.ch/video/7713641661846310177 |
| TikTok | 2026-11-29 | 191 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 2/4) | https://www.tiktok.com/@luxestyle.ch/video/7713641661846310177 |
| TikTok | 2026-11-29 | 191 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 3/4) | https://www.tiktok.com/@luxestyle.ch/video/7713641661846310177 |
| TikTok | 2026-11-29 | 191 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 4/4) | https://www.tiktok.com/@luxestyle.ch/video/7713641661846310177 |
| TikTok | 2026-11-26 | 181 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 1/2) | https://www.tiktok.com/@luxestyle.ch/video/7712528044447042849 |
| TikTok | 2026-11-26 | 181 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 2/2) | https://www.tiktok.com/@luxestyle.ch/video/7712528044447042849 |
| TikTok | 2026-11-04 | 163 | FORMAT | Bild 899×900 — Breite unter 1080 (Medium 1/2) | https://www.tiktok.com/@luxestyle.ch/video/7704364538862308641 |
| TikTok | 2026-11-04 | 163 | FORMAT | Bild 800×800 — Breite unter 1080 (Medium 2/2) | https://www.tiktok.com/@luxestyle.ch/video/7704364538862308641 |
| TikTok | 2026-11-07 | 133 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «eeignet Schweiz: ab Schweizer Lager · Lieferdatum beim» | https://www.tiktok.com/@luxestyle.ch/video/7705383335169658144 |
| TikTok | 2026-11-07 | 133 | FORMAT | Bild 958×926 — Breite unter 1080 (Medium 1/2) | https://www.tiktok.com/@luxestyle.ch/video/7705383335169658144 |
| TikTok | 2026-11-07 | 133 | FORMAT | Bild 932×915 — Breite unter 1080 (Medium 2/2) | https://www.tiktok.com/@luxestyle.ch/video/7705383335169658144 |
| Pinterest | 2026-11-12 | 114 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DfmWjVnDWbs/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645585520882/ |
| Instagram | 2026-11-10 | 79 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «hren · CHF 26.90 Ab Schweizer Lager · Lieferdatum beim» | https://www.instagram.com/reel/Dfjwjw9Co7L/ |
| Facebook | 2026-10-05 | 75 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) | https://www.facebook.com/122102579637350792/posts/122143702881350792 |
| Instagram | 2026-11-13 | 54 | FORMAT | Bild 720×831 — Breite unter 1080 (Medium 1/2) | https://www.instagram.com/p/DfrgKNZiF-m/ |
| Instagram | 2026-11-13 | 54 | FORMAT | Bild 720×892 — Breite unter 1080 (Medium 2/2) | https://www.instagram.com/p/DfrgKNZiF-m/ |
| Instagram | 2026-11-08 | 46 | FORMAT | Bild 910×903 — Breite unter 1080 (Medium 1/2) | https://www.instagram.com/p/DfefwCPCPMy/ |
| Instagram | 2026-10-31 | 45 | FORMAT | Bild 720×720 — Breite unter 1080 (Medium 1/2) | https://www.instagram.com/p/DfKl5_fiKxd/ |
| Instagram | 2026-10-31 | 45 | FORMAT | Bild 720×720 — Breite unter 1080 (Medium 2/2) | https://www.instagram.com/p/DfKl5_fiKxd/ |
| Instagram | 2026-11-11 | 42 | FORMAT | Bild 720×720 — Breite unter 1080 (Medium 1/2) | https://www.instagram.com/p/DfmWjVnDWbs/ |
| Instagram | 2026-11-11 | 42 | FORMAT | Bild 720×720 — Breite unter 1080 (Medium 2/2) | https://www.instagram.com/p/DfmWjVnDWbs/ |
| Instagram | 2026-10-29 | 42 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «CHF 19.90 🇨🇭 Ab Schweizer Lager: kommt nach Hallowe» | https://www.instagram.com/p/DfEfiMfik--/ |
| Instagram | 2026-11-12 | 39 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/Dfpjy_liBHC/ |
| Instagram | 2026-10-28 | 38 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «CHF 26.90 🇨🇭 Ab Schweizer Lager: kommt nach Hallowe» | https://www.instagram.com/p/DfC3fbFimqy/ |
| Instagram | 2026-11-11 | 37 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «Werktage. Nr. 4 ab Schweizer Lager, das Lieferdatum st» | https://www.instagram.com/p/Dfm3hybik4g/ |
| Instagram | 2026-11-02 | 37 | FORMAT | Bild 974×1067 — Breite unter 1080 (Medium 1/2) | https://www.instagram.com/p/DfPzMzQjZWv/ |
| Instagram | 2026-11-02 | 37 | FORMAT | Bild 1079×1087 — Breite unter 1080 (Medium 2/2) | https://www.instagram.com/p/DfPzMzQjZWv/ |
| Instagram | 2026-11-15 | 36 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «ktseite. Artikel ab Schweizer Lager: das Lieferdatum st» | https://www.instagram.com/p/DfxD0rljRxX/ |
| Instagram | 2026-11-15 | 33 | FORMAT | Bild 720×720 — Breite unter 1080 (Medium 1/2) | https://www.instagram.com/p/DfwhWf3DeS1/ |
| Instagram | 2026-11-15 | 33 | FORMAT | Bild 720×720 — Breite unter 1080 (Medium 2/2) | https://www.instagram.com/p/DfwhWf3DeS1/ |
| Instagram | 2026-11-10 | 33 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «3451 · CHF 45.90 Ab Schweizer Lager · Lieferdatum beim» | https://www.instagram.com/p/DfkaAekDZzD/ |
| Instagram | 2026-11-10 | 33 | FORMAT | Bild 720×720 — Breite unter 1080 (Medium 1/2) | https://www.instagram.com/p/DfkaAekDZzD/ |
| Instagram | 2026-10-30 | 33 | FORMAT | Bild 1000×1000 — Breite unter 1080 | https://www.instagram.com/p/DfIICZiiK-5/ |
| Instagram | 2026-10-30 | 33 | FORMAT | Bild 720×720 — Breite unter 1080 (Medium 1/2) | https://www.instagram.com/p/DfHe3yXiJmd/ |
| Instagram | 2026-10-30 | 33 | FORMAT | Bild 720×720 — Breite unter 1080 (Medium 2/2) | https://www.instagram.com/p/DfHe3yXiJmd/ |
| Instagram | 2026-11-07 | 32 | FORMAT | Bild 720×720 — Breite unter 1080 (Medium 2/2) | https://www.instagram.com/p/Dfb7AZuCAtQ/ |
| Instagram | 2026-10-27 | 32 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «g vor Samstag: 🇨🇭 Versand ab Schweizer Lager, meist in 2» | https://www.instagram.com/p/De_TqrLCINz/ |
| Instagram | 2026-10-29 | 31 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «CHF 47.90 🇨🇭 Ab Schweizer Lager: kommt nach Hallowe» | https://www.instagram.com/p/DfFbHVPDebx/ |
| Instagram | 2026-10-24 | 31 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/De4UMgvDRsl/ |
| Instagram | 2026-10-27 | 30 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «t für Samstag: 🇨🇭 Versand ab Schweizer Lager, meist in 2» | https://www.instagram.com/p/DfAU7Keigyq/ |
| Instagram | 2026-10-25 | 30 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/De6_2-_jcxn/ |
| Instagram | 2026-10-26 | 29 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «amstag klappt: 🇨🇭 Versand ab Schweizer Lager, meist in 2» | https://www.instagram.com/p/De9vCzBiq0U/ |
| Instagram | 2026-11-01 | 28 | FORMAT | Bild 1000×1000 — Breite unter 1080 (Medium 1/2) | https://www.instagram.com/p/DfMhdfhCnTb/ |
| Instagram | 2026-11-01 | 28 | FORMAT | Bild 720×720 — Breite unter 1080 (Medium 2/2) | https://www.instagram.com/p/DfMhdfhCnTb/ |
| Instagram | 2026-11-03 | 27 | FORMAT | Bild 720×720 — Breite unter 1080 (Medium 1/2) | https://www.instagram.com/p/DfRwLoNjYvW/ |
| Instagram | 2026-11-03 | 27 | FORMAT | Bild 720×720 — Breite unter 1080 (Medium 2/2) | https://www.instagram.com/p/DfRwLoNjYvW/ |
| Instagram | 2026-10-26 | 27 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «.90 · 10 Stück 🇨🇭 Versand ab Schweizer Lager, meist in 2» | https://www.instagram.com/p/De8tuEIjcBl/ |
| Instagram | 2026-10-26 | 27 | FORMAT | Bild 908×903 — Breite unter 1080 | https://www.instagram.com/p/De8tuEIjcBl/ |
| Pinterest | 2026-11-13 | 27 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DfosgS9Dmrr/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645585600899/ |
| Instagram | 2026-11-05 | 26 | FORMAT | Bild 958×926 — Breite unter 1080 (Medium 1/2) | https://www.instagram.com/p/DfW5ymJCil5/ |
| Instagram | 2026-11-05 | 26 | FORMAT | Bild 932×915 — Breite unter 1080 (Medium 2/2) | https://www.instagram.com/p/DfW5ymJCil5/ |
| Instagram | 2026-10-23 | 26 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/De1vaw9CKCq/ |
| Instagram | 2026-10-28 | 25 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «te. CHF 55.90 🇨🇭 Versand ab Schweizer Lager, meist in 2» | https://www.instagram.com/p/DfB5nhuilNe/ |
| Instagram | 2026-11-26 | 23 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgNyr0oiFM9/ |
| Instagram | 2026-11-04 | 22 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DfU9OUFirl-/ |
| Pinterest | 2026-11-12 | 21 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «Werktage. Nr. 4 ab Schweizer Lager, das Lieferdatum st» | https://www.pinterest.com/pin/1111333645585520885/ |
| Pinterest | 2026-11-12 | 21 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/Dfm3hybik4g/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645585520885/ |
| Instagram | 2026-11-30 | 20 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgYFqb5lZPx/ |
| Instagram | 2026-11-11 | 20 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «ktage, der Panda ab Schweizer Lager. Versand CHF 7, ab» | https://www.instagram.com/reel/DfmAeS9Afbe/ |
| Instagram | 2026-11-25 | 19 | FORMAT | Bild 1024×1024 — Breite unter 1080 | https://www.instagram.com/p/DgLkcbbih2p/ |
| Instagram | 2026-11-28 | 18 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgTHJ9yCCRT/ |
| Pinterest | 2026-11-15 | 18 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DfuYIc7gPGV/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645585762664/ |
| Instagram | 2026-12-01 | 16 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgZEQyyilB2/ |
| Instagram | 2026-11-29 | 16 | DOPPEL | gleiche Warengruppe «ohrringe» 72 h nach https://www.instagram.com/p/DgNyr0oiFM9/ (Raster wirkt doppelt) | https://www.instagram.com/p/DgVmcfAioRl/ |
| Instagram | 2026-11-24 | 16 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgI_hZMiihx/ |
| Instagram | 2026-11-26 | 14 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgMY9TnCEZ0/ |
| Instagram | 2026-11-29 | 13 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgUOcRLCsYg/ |
| Instagram | 2026-11-27 | 13 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgOuiH0Cub1/ |
| Instagram | 2026-11-25 | 13 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgKPvmNjXWe/ |
| Instagram | 2026-11-27 | 12 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgQCc6Nip3r/ |
| Instagram | 2026-11-26 | 11 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgNJQ9pCJI8/ |
| Instagram | 2026-12-01 | 9 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgaarpGiAVj/ |
| Facebook | 2026-11-07 | 9 | FORMAT | Bild 899×900 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2) | https://www.facebook.com/122102579637350792/posts/122151676791350792 |
| Facebook | 2026-11-07 | 9 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 2/2) | https://www.facebook.com/122102579637350792/posts/122151676791350792 |
| Instagram | 2026-11-28 | 8 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgSdfKfiJra/ |
| Instagram | 2026-11-28 | 8 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgRphq3jUIx/ |
| Instagram | 2026-11-25 | 8 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgJlSVjij_s/ |
| Facebook | 2026-11-13 | 8 | FORMAT | Bild 810×935 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2) | https://www.facebook.com/122102579637350792/posts/122152968393350792 |
| Facebook | 2026-11-13 | 8 | FORMAT | Bild 749×928 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 2/2) | https://www.facebook.com/122102579637350792/posts/122152968393350792 |
| Pinterest | 2026-11-12 | 7 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «ktage, der Panda ab Schweizer Lager. Versand CHF 7, ab» | https://www.pinterest.com/pin/1111333645585521258/ |
| Pinterest | 2026-11-12 | 7 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DfmAeS9Afbe/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645585521258/ |
| Facebook | 2026-11-12 | 5 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) | https://www.facebook.com/122102579637350792/posts/122152805613350792 |
| Pinterest | 2026-11-12 | 5 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DfnMYppDaGx/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645585521108/ |
| Facebook | 2026-11-08 | 4 | FORMAT | Bild 910×903 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2) | https://www.facebook.com/122102579637350792/posts/122151902703350792 |
| Pinterest | 2026-11-05 | 4 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DfUGxW7kYzw/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645584942016/ |
| Pinterest | 2026-11-04 | 4 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DfRwLoNjYvW/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645584858020/ |
| Facebook | 2026-11-11 | 3 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2) | https://www.facebook.com/122102579637350792/posts/122152554969350792 |
| Facebook | 2026-11-11 | 3 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 2/2) | https://www.facebook.com/122102579637350792/posts/122152554969350792 |
| Facebook | 2026-11-10 | 3 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «3451 · CHF 45.90 Ab Schweizer Lager · Lieferdatum beim» | https://www.facebook.com/122102579637350792/posts/122152413699350792 |
| Facebook | 2026-11-10 | 3 | FORMAT | Bild 896×896 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2) | https://www.facebook.com/122102579637350792/posts/122152413699350792 |
| Facebook | 2026-11-10 | 3 | FORMAT | Bild 896×489 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 2/2) | https://www.facebook.com/122102579637350792/posts/122152413699350792 |
| Facebook | 2026-10-27 | 3 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «t für Samstag: 🇨🇭 Versand ab Schweizer Lager, meist in 2» | https://www.facebook.com/122102579637350792/posts/122149221183350792 |
| Facebook | 2026-10-06 | 3 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) | https://www.facebook.com/122102579637350792/posts/122143921845350792 |
| Pinterest | 2026-11-25 | 3 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgI_hZMiihx/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586563142/ |
| Pinterest | 2026-11-13 | 3 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/Dfpjy_liBHC/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645585600451/ |
| Pinterest | 2026-11-10 | 3 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DfhM84LDRo7/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645585366316/ |
| Pinterest | 2026-11-08 | 3 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/Dfb7AZuCAtQ/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645585201186/ |
| Pinterest | 2026-11-07 | 3 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DfaHBaADcge/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645585109379/ |
| Facebook | 2026-11-15 | 2 | FORMAT | Bild 750×750 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2) | https://www.facebook.com/122102579637350792/posts/122153363619350792 |
| Facebook | 2026-11-15 | 2 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 2/2) | https://www.facebook.com/122102579637350792/posts/122153363619350792 |
| Facebook | 2026-11-11 | 2 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «ktage, der Panda ab Schweizer Lager. Versand CHF 7, ab» | https://www.facebook.com/reel/1020905711027186/ |
| Facebook | 2026-11-03 | 2 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2) | https://www.facebook.com/122102579637350792/posts/122150671701350792 |
| Facebook | 2026-11-03 | 2 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 2/2) | https://www.facebook.com/122102579637350792/posts/122150671701350792 |
| Facebook | 2026-10-27 | 2 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «g vor Samstag: 🇨🇭 Versand ab Schweizer Lager, meist in 2» | https://www.facebook.com/122102579637350792/posts/122149125927350792 |
| Pinterest | 2026-11-29 | 2 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgTHJ9yCCRT/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586881921/ |
| Pinterest | 2026-11-25 | 2 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgH2wQqCM9D/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586563145/ |
| Pinterest | 2026-11-25 | 2 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgJlSVjij_s/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586563143/ |
| Pinterest | 2026-11-23 | 2 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgDMUNDCrB5/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586406453/ |
| Pinterest | 2026-11-11 | 2 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «hren · CHF 26.90 Ab Schweizer Lager · Lieferdatum beim» | https://www.pinterest.com/pin/1111333645585443687/ |
| Pinterest | 2026-11-11 | 2 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/Dfjwjw9Co7L/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645585443687/ |
| Pinterest | 2026-11-07 | 2 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DfZPoGfEY3s/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645585110327/ |
| Facebook | 2026-11-15 | 1 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «ktseite. Artikel ab Schweizer Lager: das Lieferdatum st» | https://www.facebook.com/122102579637350792/posts/122153422575350792 |
| Facebook | 2026-11-11 | 1 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «Werktage. Nr. 4 ab Schweizer Lager, das Lieferdatum st» | https://www.facebook.com/122102579637350792/posts/122152600473350792 |
| Facebook | 2026-11-04 | 1 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) | https://www.facebook.com/122102579637350792/posts/122151029181350792 |
| Facebook | 2026-10-30 | 1 | FORMAT | Bild 1000×1000 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) | https://www.facebook.com/122102579637350792/posts/122149890765350792 |
| Facebook | 2026-10-28 | 1 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «CHF 26.90 🇨🇭 Ab Schweizer Lager: kommt nach Hallowe» | https://www.facebook.com/122102579637350792/posts/122149460091350792 |
| Facebook | 2026-10-28 | 1 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «te. CHF 55.90 🇨🇭 Versand ab Schweizer Lager, meist in 2» | https://www.facebook.com/122102579637350792/posts/122149359501350792 |
| Facebook | 2026-10-26 | 1 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «amstag klappt: 🇨🇭 Versand ab Schweizer Lager, meist in 2» | https://www.facebook.com/122102579637350792/posts/122149007373350792 |
| Facebook | 2026-10-06 | 1 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) | https://www.facebook.com/122102579637350792/posts/122143842081350792 |
| Pinterest | 2026-11-27 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgNf7UVCNjN/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586716288/ |
| Pinterest | 2026-11-27 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgNyr0oiFM9/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586716284/ |
| Pinterest | 2026-11-27 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgMY9TnCEZ0/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586716282/ |
| Pinterest | 2026-11-25 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgIWW9DiPuy/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586563151/ |
| Pinterest | 2026-11-25 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgH4AiPCMye/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586563148/ |
| Pinterest | 2026-11-22 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgA_KbCHL02/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586321122/ |
| Pinterest | 2026-11-20 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/Df2pCebjIRK/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586153444/ |
| Pinterest | 2026-11-16 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DfwhWf3DeS1/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645585846170/ |
| Pinterest | 2026-11-15 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/Dft8g1YjeOX/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645585762270/ |
| Pinterest | 2026-11-05 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DfU9OUFirl-/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645584941425/ |
| Facebook | 2026-11-10 | 0 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «hren · CHF 26.90 Ab Schweizer Lager · Lieferdatum beim» | https://www.facebook.com/reel/1704177608010716/ |
| Facebook | 2026-11-05 | 0 | FORMAT | Bild 958×926 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2) | https://www.facebook.com/122102579637350792/posts/122151208125350792 |
| Facebook | 2026-11-05 | 0 | FORMAT | Bild 932×915 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 2/2) | https://www.facebook.com/122102579637350792/posts/122151208125350792 |
| Facebook | 2026-11-02 | 0 | FORMAT | Bild 974×1067 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2) | https://www.facebook.com/122102579637350792/posts/122150523675350792 |
| Facebook | 2026-11-01 | 0 | FORMAT | Bild 1000×1000 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2) | https://www.facebook.com/122102579637350792/posts/122150225715350792 |
| Facebook | 2026-11-01 | 0 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 2/2) | https://www.facebook.com/122102579637350792/posts/122150225715350792 |
| Facebook | 2026-10-31 | 0 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2) | https://www.facebook.com/122102579637350792/posts/122150077461350792 |
| Facebook | 2026-10-31 | 0 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 2/2) | https://www.facebook.com/122102579637350792/posts/122150077461350792 |
| Facebook | 2026-10-30 | 0 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2) | https://www.facebook.com/122102579637350792/posts/122149835727350792 |
| Facebook | 2026-10-30 | 0 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 2/2) | https://www.facebook.com/122102579637350792/posts/122149835727350792 |
| Facebook | 2026-10-29 | 0 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «CHF 47.90 🇨🇭 Ab Schweizer Lager: kommt nach Hallowe» | https://www.facebook.com/122102579637350792/posts/122149659741350792 |
| Facebook | 2026-10-29 | 0 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «CHF 19.90 🇨🇭 Ab Schweizer Lager: kommt nach Hallowe» | https://www.facebook.com/122102579637350792/posts/122149574103350792 |
| Facebook | 2026-10-26 | 0 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «.90 · 10 Stück 🇨🇭 Versand ab Schweizer Lager, meist in 2» | https://www.facebook.com/122102579637350792/posts/122148913683350792 |
| Facebook | 2026-10-26 | 0 | FORMAT | Bild 908×903 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) | https://www.facebook.com/122102579637350792/posts/122148913683350792 |
| Facebook | 2026-10-17 | 0 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) | https://www.facebook.com/122102579637350792/posts/122147008701350792 |
| Facebook | 2026-10-09 | 0 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) | https://www.facebook.com/122102579637350792/posts/122144834175350792 |
| Facebook | 2026-10-09 | 0 | FORMAT | Bild 750×750 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) | https://www.facebook.com/122102579637350792/posts/122144664459350792 |
| Facebook | 2026-10-08 | 0 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) | https://www.facebook.com/122102579637350792/posts/122144562639350792 |
| Facebook | 2026-10-08 | 0 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) | https://www.facebook.com/122102579637350792/posts/122144398905350792 |
| Facebook | 2026-10-07 | 0 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) | https://www.facebook.com/122102579637350792/posts/122144260167350792 |
| Facebook | 2026-10-07 | 0 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) | https://www.facebook.com/122102579637350792/posts/122144135127350792 |
| Facebook | 2026-10-06 | 0 | FORMAT | Bild 899×900 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) | https://www.facebook.com/122102579637350792/posts/122143775343350792 |
| Facebook | 2026-11-05 | n/a | FORMAT | Bild 958×926 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2) | https://facebook.com/122108214291350792/posts/122151208125350792 |
| Facebook | 2026-11-05 | n/a | FORMAT | Bild 932×915 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 2/2) | https://facebook.com/122108214291350792/posts/122151208125350792 |
| Instagram | 2026-11-05 | n/a | FORMAT | Bild 958×926 — Breite unter 1080 (Medium 1/2) | https://www.instagram.com/p/DfW5ymJCil5/ |
| Instagram | 2026-11-05 | n/a | FORMAT | Bild 932×915 — Breite unter 1080 (Medium 2/2) | https://www.instagram.com/p/DfW5ymJCil5/ |
| Facebook | 2026-11-08 | n/a | FORMAT | Bild 910×903 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2) | https://facebook.com/122108214291350792/posts/122151902703350792 |
| Instagram | 2026-11-08 | n/a | FORMAT | Bild 910×903 — Breite unter 1080 (Medium 1/2) | https://www.instagram.com/p/DfefwCPCPMy/ |
| Facebook | 2026-11-10 | n/a | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «3451 · CHF 45.90 Ab Schweizer Lager · Lieferdatum beim» | https://facebook.com/122108214291350792/posts/122152413699350792 |
| Facebook | 2026-11-10 | n/a | FORMAT | Bild 896×896 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2) | https://facebook.com/122108214291350792/posts/122152413699350792 |
| Facebook | 2026-11-10 | n/a | FORMAT | Bild 896×489 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 2/2) | https://facebook.com/122108214291350792/posts/122152413699350792 |
| Instagram | 2026-11-10 | n/a | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «3451 · CHF 45.90 Ab Schweizer Lager · Lieferdatum beim» | https://www.instagram.com/p/DfkaAekDZzD/ |
| Instagram | 2026-11-10 | n/a | FORMAT | Bild 896×896 — Breite unter 1080 (Medium 1/2) | https://www.instagram.com/p/DfkaAekDZzD/ |
| Instagram | 2026-11-10 | n/a | FORMAT | Bild 896×489 — Breite unter 1080 (Medium 2/2) | https://www.instagram.com/p/DfkaAekDZzD/ |
| Facebook | 2026-11-13 | n/a | FORMAT | Bild 810×935 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2) | https://facebook.com/122108214291350792/posts/122152968393350792 |
| Facebook | 2026-11-13 | n/a | FORMAT | Bild 749×928 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 2/2) | https://facebook.com/122108214291350792/posts/122152968393350792 |
| Instagram | 2026-11-13 | n/a | FORMAT | Bild 810×935 — Breite unter 1080 (Medium 1/2) | https://www.instagram.com/p/DfrgKNZiF-m/ |
| Instagram | 2026-11-13 | n/a | FORMAT | Bild 749×928 — Breite unter 1080 (Medium 2/2) | https://www.instagram.com/p/DfrgKNZiF-m/ |
| Pinterest | 2026-11-04 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645584908875 |
| Pinterest | 2026-11-05 | n/a | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «onaten geeignet. Ab Schweizer Lager, Gratis Versand ab» | https://www.pinterest.es/pin/1111333645584992381 |
| Pinterest | 2026-11-05 | n/a | FORMAT | Bild 958×926 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645584992381 |
| Pinterest | 2026-11-06 | n/a | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «en und draussen. Ab Schweizer Lager.» | https://www.pinterest.es/pin/1111333645585075187 |
| Pinterest | 2026-11-07 | n/a | FORMAT | Bild 899×900 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645585165201 |
| Facebook | 2026-11-04 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) | https://facebook.com/122108214291350792/posts/122151029157350792 |
| Instagram | 2026-11-04 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.instagram.com/p/DfU9OUFirl-/ |
| Facebook | 2026-11-07 | n/a | FORMAT | Bild 899×900 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2) | https://facebook.com/122108214291350792/posts/122151676791350792 |
| Facebook | 2026-11-07 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 2/2) | https://facebook.com/122108214291350792/posts/122151676791350792 |
| Instagram | 2026-11-07 | n/a | FORMAT | Bild 899×900 — Breite unter 1080 (Medium 1/2) | https://www.instagram.com/p/Dfb7AZuCAtQ/ |
| Instagram | 2026-11-07 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 (Medium 2/2) | https://www.instagram.com/p/Dfb7AZuCAtQ/ |
| Instagram | 2026-11-11 | n/a | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «Werktage. Nr. 4 ab Schweizer Lager, das Lieferdatum st» | https://www.instagram.com/p/Dfm3hybik4g/ |
| Facebook | 2026-11-11 | n/a | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «Werktage. Nr. 4 ab Schweizer Lager, das Lieferdatum st» | https://facebook.com/122108214291350792/posts/122152600473350792 |
| Facebook | 2026-11-11 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2) | https://facebook.com/122108214291350792/posts/122152554969350792 |
| Facebook | 2026-11-11 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 2/2) | https://facebook.com/122108214291350792/posts/122152554969350792 |
| Instagram | 2026-11-11 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 (Medium 1/2) | https://www.instagram.com/p/DfmWjVnDWbs/ |
| Instagram | 2026-11-11 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 (Medium 2/2) | https://www.instagram.com/p/DfmWjVnDWbs/ |
| Facebook | 2026-11-12 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) | https://facebook.com/122108214291350792/posts/122152805589350792 |
| Instagram | 2026-11-12 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.instagram.com/p/Dfpjy_liBHC/ |
| Instagram | 2026-11-15 | n/a | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «ktseite. Artikel ab Schweizer Lager: das Lieferdatum st» | https://www.instagram.com/p/DfxD0rljRxX/ |
| Facebook | 2026-11-15 | n/a | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «ktseite. Artikel ab Schweizer Lager: das Lieferdatum st» | https://facebook.com/122108214291350792/posts/122153422575350792 |
| Pinterest | 2026-11-09 | n/a | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «hat. CHF 35.90, ab Schweizer Lager. Gratis Versand ab» | https://www.pinterest.es/pin/1111333645585334490 |
| Pinterest | 2026-11-09 | n/a | FORMAT | Bild 910×903 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645585334490 |
| Facebook | 2026-11-10 | n/a | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «hren · CHF 26.90 Ab Schweizer Lager · Lieferdatum beim» | https://facebook.com/reel/1704177608010716 |
| Instagram | 2026-11-10 | n/a | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «hren · CHF 26.90 Ab Schweizer Lager · Lieferdatum beim» | https://www.instagram.com/reel/Dfjwjw9Co7L/ |
| Facebook | 2026-11-11 | n/a | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «ktage, der Panda ab Schweizer Lager. Versand CHF 7, ab» | https://facebook.com/reel/1020905711027186 |
| Instagram | 2026-11-11 | n/a | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «ktage, der Panda ab Schweizer Lager. Versand CHF 7, ab» | https://www.instagram.com/reel/DfmAeS9Afbe/ |
| YouTube | 2026-11-11 | n/a | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «ktage, der Panda ab Schweizer Lager. Versand CHF 7, ab» | https://www.youtube.com/shorts/XfE1-B8iqb8 |
| Facebook | 2026-11-15 | n/a | FORMAT | Bild 750×750 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2) | https://facebook.com/122108214291350792/posts/122153363619350792 |
| Facebook | 2026-11-15 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 2/2) | https://facebook.com/122108214291350792/posts/122153363619350792 |
| Instagram | 2026-11-15 | n/a | FORMAT | Bild 750×750 — Breite unter 1080 (Medium 1/2) | https://www.instagram.com/p/DfwhWf3DeS1/ |
| Instagram | 2026-11-15 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 (Medium 2/2) | https://www.instagram.com/p/DfwhWf3DeS1/ |
| Pinterest | 2026-11-10 | n/a | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «hren. CHF 45.90, ab Schweizer Lager. Gratis Versand ab» | https://www.pinterest.es/pin/1111333645585411436 |
| Pinterest | 2026-11-10 | n/a | FORMAT | Bild 896×896 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645585411436 |
| Pinterest | 2026-11-12 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645585570374 |
| Pinterest | 2026-11-13 | n/a | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «ile). CHF 30.90, ab Schweizer Lager. Gratis Versand ab» | https://www.pinterest.es/pin/1111333645585648112 |
| Pinterest | 2026-11-13 | n/a | FORMAT | Bild 810×935 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645585648112 |
| Pinterest | 2026-11-14 | n/a | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «hren. CHF 25.90, ab Schweizer Lager. Gratis Versand ab» | https://www.pinterest.es/pin/1111333645585728818 |
| Pinterest | 2026-11-16 | n/a | FORMAT | Bild 1000×1500 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645585894050 |
| Pinterest | 2026-11-17 | n/a | FORMAT | Bild 1000×1500 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645585969787 |
| Pinterest | 2026-11-18 | n/a | FORMAT | Bild 1000×1500 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645586046686 |
| Pinterest | 2026-11-19 | n/a | FORMAT | Bild 1000×1500 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645586122186 |
| Pinterest | 2026-11-20 | n/a | FORMAT | Bild 1000×1500 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645586199993 |
| Pinterest | 2026-11-22 | n/a | FORMAT | Bild 1000×1500 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645586374437 |
| Pinterest | 2026-11-23 | n/a | FORMAT | Bild 1000×1500 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645586455105 |
| Pinterest | 2026-11-24 | n/a | FORMAT | Bild 1000×1500 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645586533213 |
| TikTok | 2026-11-21 | n/a | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 1/4) | (geplant, Metricool 436692567) |
| TikTok | 2026-11-21 | n/a | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 2/4) | (geplant, Metricool 436692567) |
| TikTok | 2026-11-21 | n/a | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 3/4) | (geplant, Metricool 436692567) |
| TikTok | 2026-11-21 | n/a | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 4/4) | (geplant, Metricool 436692567) |
| Pinterest | 2026-11-21 | n/a | FORMAT | Bild 1000×1500 — Breite unter 1080 | (geplant, Metricool 436692585) |
| Pinterest | 2026-11-25 | n/a | FORMAT | Bild 1000×1500 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645586606714 |
| Pinterest | 2026-11-26 | n/a | FORMAT | Bild 1000×1500 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645586681630 |
| Pinterest | 2026-11-27 | n/a | FORMAT | Bild 1000×1500 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645586761839 |
| Pinterest | 2026-11-28 | n/a | FORMAT | Bild 1000×1500 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645586843417 |
| Pinterest | 2026-11-29 | n/a | FORMAT | Bild 1000×1500 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645586932054 |
| Instagram | 2026-11-24 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 440859498) |
| Instagram | 2026-11-24 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.instagram.com/p/DgI_hZMiihx/ |
| Instagram | 2026-11-25 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.instagram.com/p/DgJlSVjij_s/ |
| Instagram | 2026-11-25 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.instagram.com/p/DgKPvmNjXWe/ |
| Pinterest | 2026-11-25 | n/a | FORMAT | Bild 790×790 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645586586680 |
| Pinterest | 2026-11-27 | n/a | FORMAT | Bild 1000×1500 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645586765888 |
| Pinterest | 2026-11-26 | n/a | FORMAT | Bild 1000×1500 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645586685733 |
| Pinterest | 2026-11-28 | n/a | FORMAT | Bild 1000×1500 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645586847152 |
| Instagram | 2026-11-25 | n/a | FORMAT | Bild 1024×1024 — Breite unter 1080 | https://www.instagram.com/p/DgLkcbbih2p/ |
| Instagram | 2026-11-26 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.instagram.com/p/DgMY9TnCEZ0/ |
| Instagram | 2026-11-26 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.instagram.com/p/DgNJQ9pCJI8/ |
| Instagram | 2026-11-26 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.instagram.com/p/DgNyr0oiFM9/ |
| Instagram | 2026-11-27 | n/a | FORMAT | Bild 750×750 — Breite unter 1080 | https://www.instagram.com/p/DgOuiH0Cub1/ |
| Pinterest | 2026-11-27 | n/a | FORMAT | Bild 1000×1000 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645586739916 |
| Instagram | 2026-11-27 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.instagram.com/p/DgQCc6Nip3r/ |
| Instagram | 2026-11-28 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.instagram.com/p/DgRphq3jUIx/ |
| Instagram | 2026-11-28 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.instagram.com/p/DgSdfKfiJra/ |
| Instagram | 2026-11-28 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.instagram.com/p/DgTHJ9yCCRT/ |
| Instagram | 2026-11-29 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.instagram.com/p/DgUOcRLCsYg/ |
| Pinterest | 2026-11-29 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645586910317 |
| Pinterest | 2026-11-30 | n/a | FORMAT | Bild 1000×1500 — Breite unter 1080 | (geplant, Metricool 446943481) |
| Pinterest | 2026-11-30 | n/a | FORMAT | Bild 1000×1500 — Breite unter 1080 | (geplant, Metricool 446943574) |
| Instagram | 2026-11-30 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.instagram.com/p/DgYFqb5lZPx/ |
| Instagram | 2026-12-01 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.instagram.com/p/DgZEQyyilB2/ |
| Instagram | 2026-12-01 | n/a | FORMAT | Bild 800×808 — Breite unter 1080 | (geplant, Metricool 449140365) |
| Instagram | 2026-12-01 | n/a | FORMAT | Bild 800×808 — Breite unter 1080 | (geplant, Metricool 449228178) |
| Instagram | 2026-12-01 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.instagram.com/p/DgaarpGiAVj/ |
| Pinterest | 2026-12-03 | n/a | FORMAT | Bild 900×1200 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645587216354 |
| Pinterest | 2026-12-02 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/Dgah9yYp20j/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587117193/ |
| Pinterest | 2026-12-02 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgaarpGiAVj/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587116349/ |
| Pinterest | 2026-12-02 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgaT_P-CGQ3/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587116350/ |
| Pinterest | 2026-12-01 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgXqHYvisk0/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587044144/ |
| Pinterest | 2026-12-01 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgZEQyyilB2/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587044143/ |
| Pinterest | 2026-12-01 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgWoP7biIzA/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587044141/ |
| Pinterest | 2026-12-01 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgYFqb5lZPx/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587044142/ |
| Pinterest | 2026-11-30 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgVOH0LiMFj/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586968346/ |
| Pinterest | 2026-11-30 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgVmcfAioRl/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586968345/ |
| Pinterest | 2026-11-30 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgUOcRLCsYg/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586968342/ |
| Pinterest | 2026-11-30 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgVHx26iKJ3/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586968344/ |
| Pinterest | 2026-11-29 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgSpF06DTWY/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586881926/ |
| Pinterest | 2026-11-29 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgSduDtiP7B/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586881923/ |
| Pinterest | 2026-11-29 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgSdfKfiJra/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586881920/ |
| Pinterest | 2026-11-29 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgRphq3jUIx/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586881918/ |
| Pinterest | 2026-11-28 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgQEsKDCokn/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586796815/ |
| Pinterest | 2026-11-28 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgQ-vCLis3n/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586796814/ |
| Pinterest | 2026-11-28 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgQCc6Nip3r/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586796813/ |
| Pinterest | 2026-11-27 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgMv0A7B1TQ/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586716551/ |
| Pinterest | 2026-11-27 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgNJjodDVNe/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586716287/ |
| Pinterest | 2026-11-27 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgOuiH0Cub1/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586716285/ |
| Pinterest | 2026-11-27 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgNJQ9pCJI8/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586716283/ |
| Pinterest | 2026-11-26 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgLGVw1MQhp/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586639829/ |
| Pinterest | 2026-11-26 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgKLDwFhH2H/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586639385/ |
| Pinterest | 2026-11-26 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgKkbdmjSN9/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586638122/ |
| Pinterest | 2026-11-26 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgLkcbbih2p/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586638121/ |
| Pinterest | 2026-11-26 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgK5-yeiEgG/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586638117/ |
| Pinterest | 2026-11-26 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgKPvmNjXWe/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586638116/ |
| Pinterest | 2026-11-25 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgIg5ebCokG/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586563840/ |
| Pinterest | 2026-11-25 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgHmRgOj--s/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586563409/ |
| Pinterest | 2026-11-25 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgItj4-EyCB/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586563362/ |
| Pinterest | 2026-11-24 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgGIxIMEVYf/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586488021/ |
| Pinterest | 2026-11-24 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgF4_78ADJJ/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586487736/ |
| Pinterest | 2026-11-24 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgFQ3QejYQi/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586487285/ |
| Pinterest | 2026-11-23 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgDj-JsDr5m/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586407000/ |
| Pinterest | 2026-11-20 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/Df4JbXMFFpv/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586153932/ |
| Pinterest | 2026-11-17 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/Dfz9umbEZMH/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645585925164/ |
| Pinterest | 2026-11-17 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DfzospyCESH/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645585924943/ |
| Pinterest | 2026-11-16 | 0 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «ktseite. Artikel ab Schweizer Lager: das Lieferdatum st» | https://www.pinterest.com/pin/1111333645585846171/ |
| Pinterest | 2026-11-16 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DfxD0rljRxX/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645585846171/ |

</details>

## Facebook ohne Direktlink

Auf Facebook ist ein Link in der Beschreibung klickbar; «Link in Bio» verschenkt dort den Klick. 123 Beiträge ohne `luxestyle.ch/products/…`. Vorschlag: künftige FB-Beiträge mit Produktlink (Poster), bestehende nur bei Beiträgen mit Reichweite nachtragen — Weg: FB-API POST /{post-id} message=… [Q1]

<details><summary>Liste</summary>

- 2026-11-04 09:04 UTC · 211 Aufrufe · https://www.facebook.com/reel/2924566081262394/ · «Die Wasserwellen-Lampe taucht den Raum in warmes, bewegtes …» · App: Metricool
- 2026-11-05 17:11 UTC · 95 Aufrufe · https://www.facebook.com/reel/1651496333243305/ · «Wasser, das zu schweben scheint. 💧 Beim Anti-Gravitations-…» · App: Metricool
- 2026-11-07 17:09 UTC · 87 Aufrufe · https://www.facebook.com/reel/908936765536062/ · «Wassersäulen, die leuchten. 🎶 Der LED-Wasser-Speaker lässt…» · App: Metricool
- 2026-11-11 19:06 UTC · 53 Aufrufe · https://www.facebook.com/reel/1441367000897943/ · «Eine Rose im Glascover mit warmem LED-Licht. 🌹 In sechs Fa…» · App: Metricool
- 2026-11-12 09:06 UTC · 22 Aufrufe · https://www.facebook.com/reel/1436435851997086/ · «Wellen aus Licht an der Wand. 🌊 Die Projektionsleuchte wir…» · App: Metricool
- 2026-11-14 14:03 UTC · 12 Aufrufe · https://www.facebook.com/reel/2152756682106461/ · «Wichtelgeschenk für sie gesucht? 🎁 Geflochtenes Leder in S…» · App: Metricool
- 2026-11-07 10:02 UTC · 9 Aufrufe · https://www.facebook.com/122102579637350792/posts/122151676791350792 · «Wichteln steht an und du suchst etwas für einen gemütlichen…» · App: Metricool
- 2026-11-06 09:04 UTC · 9 Aufrufe · https://www.facebook.com/reel/4144146969049814/ · «Funkelnd, leicht und zeitlos: das Tennisarmband mit Zirkon.…» · App: Metricool
- 2026-11-13 11:15 UTC · 8 Aufrufe · https://www.facebook.com/122102579637350792/posts/122152968393350792 · «Ein Plüschtier für Kinder ab 3 Jahren? 🐧 Der Plüsch Kaiser…» · App: Metricool
- 2026-11-17 19:04 UTC · 6 Aufrufe · https://www.facebook.com/reel/1810576186820157/ · «Zucchini wird zu Spiralen. 🥒 Der 3-in-1 Gemüsehobel hobelt…» · App: Metricool
- 2026-11-18 09:06 UTC · 5 Aufrufe · https://www.facebook.com/reel/1170411215638982/ · «Knoblauch und Zwiebeln per Druck hacken: der Knoblauch- und…» · App: Metricool
- 2026-11-14 10:02 UTC · 5 Aufrufe · https://www.facebook.com/122102579637350792/posts/122153165379350792 · «Wichtelgeschenk für ein Kind ab 4 Jahren gesucht? 🎁 Radfah…» · App: Metricool
- 2026-11-12 17:09 UTC · 5 Aufrufe · https://www.facebook.com/122102579637350792/posts/122152805613350792 · «Fürs Wichteln oder den Adventstisch noch eine Idee gesucht?…» · App: Metricool
- 2026-11-21 19:31 UTC · 4 Aufrufe · https://www.facebook.com/reel/1127606873213670/ · «Wasser, das zu schweben scheint. 💧 Beim Anti-Gravitations-…» · App: Metricool
- 2026-11-08 10:02 UTC · 4 Aufrufe · https://www.facebook.com/122102579637350792/posts/122151902703350792 · «Wichteln in Sicht und noch kein Geschenk für sie? 🎁 Ein Ho…» · App: Metricool
- 2026-11-06 17:09 UTC · 4 Aufrufe · https://www.facebook.com/122102579637350792/posts/122151516747350792 · «Noch ein Wichtelgeschenk für ein Kind ab 3 gesucht? 🏗️ Der…» · App: Metricool
- 2026-11-11 11:15 UTC · 3 Aufrufe · https://www.facebook.com/122102579637350792/posts/122152554969350792 · «Wichtelgeschenk für sie gesucht, das unter CHF 20 bleibt? �…» · App: Metricool
- 2026-11-10 17:07 UTC · 3 Aufrufe · https://www.facebook.com/122102579637350792/posts/122152413699350792 · «Wichteln in der Familie und ein Kind ab 2 Jahren auf der Li…» · App: Metricool
- 2026-11-09 11:15 UTC · 3 Aufrufe · https://www.facebook.com/122102579637350792/posts/122152122969350792 · «Wichteln steht an und das Geschenk für sie fehlt noch? 🎁 M…» · App: Metricool
- 2026-10-27 16:50 UTC · 3 Aufrufe · https://www.facebook.com/122102579637350792/posts/122149221183350792 · «Schwarz-rot, lang, mit Pony: die Perücke für die Vampirin �…» · App: Metricool
- 2026-11-26 16:07 UTC · 2 Aufrufe · https://www.facebook.com/122102579637350792/posts/122155926693350792 · «Kaffeebecher in Gelb oder Dunkelblau? ☕ Der Kaffeebecher is…» · App: Metricool
- 2026-11-22 19:31 UTC · 2 Aufrufe · https://www.facebook.com/reel/1159321203228440/ · «Wassersäulen, die leuchten. 🎶 Der LED-Wasser-Speaker lässt…» · App: Metricool
- 2026-11-15 10:02 UTC · 2 Aufrufe · https://www.facebook.com/122102579637350792/posts/122153363619350792 · «Die Wichtelrunde steht an und dir fehlt noch eine Idee? 🎁 …» · App: Metricool
- 2026-11-11 08:03 UTC · 2 Aufrufe · https://www.facebook.com/reel/1020905711027186/ · «11.11. und noch keine Geschenkidee? 🎁 Fünf Geschenke bis C…» · App: Metricool
- 2026-11-03 11:15 UTC · 2 Aufrufe · https://www.facebook.com/122102579637350792/posts/122150671701350792 · «Fürs Wichteln noch ein Geschenk für Sie gesucht? 🎁 Edelsta…» · App: Metricool
- 2026-10-27 07:20 UTC · 2 Aufrufe · https://www.facebook.com/122102579637350792/posts/122149125927350792 · «Untot und blutverschmiert 🧟 Kostüm «Priester Zombie» von W…» · App: Metricool
- 2026-11-23 19:31 UTC · 1 Aufrufe · https://www.facebook.com/reel/1119757074237666/ · «Eine Rose, die leuchtet. 🌹 Eine Rose im Glascover mit warm…» · App: Metricool
- 2026-11-17 16:04 UTC · 1 Aufrufe · https://www.facebook.com/122102579637350792/posts/122153862027350792 · «Schwalbe oder Schmetterling? ☕ Die Retro-Keramiktasse mit T…» · App: Metricool
- 2026-11-16 15:04 UTC · 1 Aufrufe · https://www.facebook.com/122102579637350792/posts/122153622417350792 · «Weinrot, Dunkelgrün oder Kaffeefarbe: Welche Farbe passt an…» · App: Metricool
- 2026-11-15 15:03 UTC · 1 Aufrufe · https://www.facebook.com/122102579637350792/posts/122153422575350792 · «Wann kommt meine Bestellung? Ehrlich erklärt: so liefern wi…» · App: Metricool
- 2026-11-11 16:03 UTC · 1 Aufrufe · https://www.facebook.com/122102579637350792/posts/122152600473350792 · «5 Geschenke bis CHF 30, jedes mit Preis und Lieferzeit. 1. …» · App: Metricool
- 2026-11-04 17:07 UTC · 1 Aufrufe · https://www.facebook.com/122102579637350792/posts/122151029181350792 · «Wichteln im Büro und noch eine Idee für ihn, der pendelt? �…» · App: Metricool
- 2026-10-30 17:31 UTC · 1 Aufrufe · https://www.facebook.com/122102579637350792/posts/122149890765350792 · «24 Türchen für Erwachsene 🎄 Charm-Armband-Adventskalender:…» · App: Metricool
- 2026-10-28 16:31 UTC · 1 Aufrufe · https://www.facebook.com/122102579637350792/posts/122149460091350792 · «Verhülle dich wie Dracula 🧛 Schwarzer Umhang von Widmann. …» · App: Metricool
- 2026-10-28 07:30 UTC · 1 Aufrufe · https://www.facebook.com/122102579637350792/posts/122149359501350792 · «Der Auftritt für den Grafen 🦇 Kostüm «Vampir» von Widmann …» · App: Metricool
- 2026-10-26 16:41 UTC · 1 Aufrufe · https://www.facebook.com/122102579637350792/posts/122149007373350792 · «Für kleine Hexen 🧙‍♀️ Kleid und Hut von Widmann – fertig f…» · App: Metricool
- 2026-11-29 16:06 UTC · 0 Aufrufe · https://www.facebook.com/122102579637350792/posts/122156664609350792 · «Rot, Blau, Schwarz, Dunkelgrau oder Silber? 💳 Das Kartenet…» · App: Metricool
- 2026-11-28 16:04 UTC · 0 Aufrufe · https://www.facebook.com/122102579637350792/posts/122156414337350792 · «Warmlicht, Farblicht oder ganz ohne Licht: welche nimmst du…» · App: Metricool
- 2026-11-27 16:07 UTC · 0 Aufrufe · https://www.facebook.com/122102579637350792/posts/122156186031350792 · «Fünf Wichtel für deine Weihnachtsdeko 🎄 Die Weihnachts-Plü…» · App: Metricool
- 2026-11-25 17:10 UTC · 0 Aufrufe · https://www.facebook.com/122102579637350792/posts/122155692591350792 · «Black Week bei LuxeStyle 🖤 15 % auf alles ab CHF 80 – auto…» · App: Metricool
- 2026-11-24 19:31 UTC · 0 Aufrufe · https://www.facebook.com/reel/1167074269356113/ · «Funkelnd, leicht und zeitlos. ✨ Das Tennisarmband mit dekor…» · App: Metricool
- 2026-11-24 16:07 UTC · 0 Aufrufe · https://www.facebook.com/122102579637350792/posts/122155461849350792 · «Vier Alpakas für deinen Weihnachtsbaum. 🦙 Im Set sind 4 An…» · App: Metricool
- 2026-11-23 16:04 UTC · 0 Aufrufe · https://www.facebook.com/122102579637350792/posts/122155212573350792 · «Schneemann, Elch oder Weihnachtsmann: wer sitzt bei dir mit…» · App: Metricool
- 2026-11-22 16:04 UTC · 0 Aufrufe · https://www.facebook.com/122102579637350792/posts/122154980043350792 · «Was liegt bei dir unter dem Baum, bevor die Geschenke komme…» · App: Metricool
- 2026-11-20 16:04 UTC · 0 Aufrufe · https://www.facebook.com/122102579637350792/posts/122154525537350792 · «Ein Tannenbaum, der leuchtet und zugleich eine Musikbox ist…» · App: Metricool
- 2026-11-19 16:05 UTC · 0 Aufrufe · https://www.facebook.com/122102579637350792/posts/122154278445350792 · «Schminklicht zum Mitnehmen ✨ Der LED-Schminkspiegel ist tra…» · App: Metricool
- 2026-11-18 16:05 UTC · 0 Aufrufe · https://www.facebook.com/122102579637350792/posts/122154064431350792 · «Rot oder Grün: welche Farbe hängst du auf? 🎄 Der Weihnacht…» · App: Metricool
- 2026-11-10 11:05 UTC · 0 Aufrufe · https://www.facebook.com/reel/1704177608010716/ · «Ein Bagger, dessen Aufsatz um 360° schwenkt 🏗️ JCB Mikroba…» · App: Metricool
- 2026-11-05 11:15 UTC · 0 Aufrufe · https://www.facebook.com/122102579637350792/posts/122151208125350792 · «Fürs Wichteln oder als kleines Mitbringsel noch etwas Weich…» · App: Metricool
- 2026-11-02 17:03 UTC · 0 Aufrufe · https://www.facebook.com/122102579637350792/posts/122150523675350792 · «Wichteln mit Kindern ab 3 Jahren und Budget unter CHF 20? �…» · App: Metricool
- 2026-11-01 10:30 UTC · 0 Aufrufe · https://www.facebook.com/122102579637350792/posts/122150225715350792 · «LED-Fahrradrucksack mit Blinker – Funk-Fernbedienung und wa…» · App: Metricool
- 2026-10-31 16:31 UTC · 0 Aufrufe · https://www.facebook.com/122102579637350792/posts/122150077461350792 · «LED Solar-Lichterkette XL – 8 Leuchtmodi, wetterfest für Ga…» · App: Metricool
- 2026-10-30 11:31 UTC · 0 Aufrufe · https://www.facebook.com/122102579637350792/posts/122149835727350792 · «Rugged Smartwatch X5 – 5 ATM wasserdicht, GPS und Bluetooth…» · App: Metricool
- 2026-10-29 17:31 UTC · 0 Aufrufe · https://www.facebook.com/122102579637350792/posts/122149668453350792 · «Relaxed Fit Hoodie «Cosy» – mit Fell-Panel und Kordelzug. F…» · App: Metricool
- 2026-10-29 16:20 UTC · 0 Aufrufe · https://www.facebook.com/122102579637350792/posts/122149659741350792 · «Kapuzenrobe mit Gruselfaktor 💀 Kostüm «Screaming Souls» vo…» · App: Metricool
- 2026-10-29 07:40 UTC · 0 Aufrufe · https://www.facebook.com/122102579637350792/posts/122149574103350792 · «Gänsehaut garantiert 👻 Gruselpuppe, 50 cm, weiss, von Widm…» · App: Metricool
- 2026-10-26 07:10 UTC · 0 Aufrufe · https://www.facebook.com/122102579637350792/posts/122148913683350792 · «Das Gebiss, das aus jedem Outfit einen Vampir macht 🧛 Graf…» · App: Metricool
- 2026-11-05 12:15 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/122151208125350792 · «Fürs Wichteln oder als kleines Mitbringsel noch etwas Weich…»
- 2026-11-06 18:00 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/122151516747350792 · «Noch ein Wichtelgeschenk für ein Kind ab 3 gesucht? 🏗️ Der…»
- 2026-11-08 11:00 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/122151902703350792 · «Wichteln in Sicht und noch kein Geschenk für sie? 🎁 Ein Ho…»
- 2026-11-10 18:00 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/122152413699350792 · «Wichteln in der Familie und ein Kind ab 2 Jahren auf der Li…»
- 2026-11-13 12:15 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/122152968393350792 · «Ein Plüschtier für Kinder ab 3 Jahren? 🐧 Der Plüsch Kaiser…»
- 2026-11-14 11:00 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/122153165379350792 · «Wichtelgeschenk für ein Kind ab 4 Jahren gesucht? 🎁 Radfah…»
- 2026-11-04 18:00 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/122151029157350792 · «Wichteln im Büro und noch eine Idee für ihn, der pendelt? �…»
- 2026-11-07 11:00 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/122151676791350792 · «Wichteln steht an und du suchst etwas für einen gemütlichen…»
- 2026-11-09 12:15 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/122152122969350792 · «Wichteln steht an und das Geschenk für sie fehlt noch? 🎁 M…»
- 2026-11-04 10:00 UTC · n/a Aufrufe · https://facebook.com/reel/2924566081262394 · «Die Wasserwellen-Lampe taucht den Raum in warmes, bewegtes …»
- 2026-11-06 10:00 UTC · n/a Aufrufe · https://facebook.com/reel/4144146969049814 · «Funkelnd, leicht und zeitlos: das Tennisarmband mit Zirkon.…»
- 2026-11-11 17:00 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/122152600473350792 · «5 Geschenke bis CHF 30, jedes mit Preis und Lieferzeit. 1. …»
- 2026-11-09 16:00 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/1158068536959635 · «»
- 2026-11-10 12:30 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/1702365811464870 · «»
- 2026-11-12 12:30 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/1160757549758550 · «»
- 2026-11-13 17:00 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/2328213768002859 · «»
- 2026-11-14 19:30 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/1135077642457526 · «»
- 2026-11-05 18:00 UTC · n/a Aufrufe · https://facebook.com/reel/1651496333243305 · «Wasser, das zu schweben scheint. 💧 Beim Anti-Gravitations-…»
- 2026-11-07 18:00 UTC · n/a Aufrufe · https://facebook.com/reel/908936765536062 · «Wassersäulen, die leuchten. 🎶 Der LED-Wasser-Speaker lässt…»
- 2026-11-11 12:15 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/122152554969350792 · «Wichtelgeschenk für sie gesucht, das unter CHF 20 bleibt? �…»
- 2026-11-12 18:00 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/122152805589350792 · «Fürs Wichteln oder den Adventstisch noch eine Idee gesucht?…»
- 2026-11-15 16:00 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/122153422575350792 · «Wann kommt meine Bestellung? Ehrlich erklärt: so liefern wi…»
- 2026-11-11 20:00 UTC · n/a Aufrufe · https://facebook.com/reel/1441367000897943 · «Eine Rose im Glascover mit warmem LED-Licht. 🌹 In sechs Fa…»
- 2026-11-10 12:00 UTC · n/a Aufrufe · https://facebook.com/reel/1704177608010716 · «Ein Bagger, dessen Aufsatz um 360° schwenkt 🏗️ JCB Mikroba…»
- 2026-11-11 09:00 UTC · n/a Aufrufe · https://facebook.com/reel/1020905711027186 · «11.11. und noch keine Geschenkidee? 🎁 Fünf Geschenke bis C…»
- 2026-11-14 15:00 UTC · n/a Aufrufe · https://facebook.com/reel/2152756682106461 · «Wichtelgeschenk für sie gesucht? 🎁 Geflochtenes Leder in S…»
- 2026-11-15 11:00 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/122153363619350792 · «Die Wichtelrunde steht an und dir fehlt noch eine Idee? 🎁 …»
- 2026-11-12 10:00 UTC · n/a Aufrufe · https://facebook.com/reel/1436435851997086 · «Wellen aus Licht an der Wand. 🌊 Die Projektionsleuchte wir…»
- 2026-11-16 16:00 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/122153622417350792 · «Weinrot, Dunkelgrün oder Kaffeefarbe: Welche Farbe passt an…»
- 2026-11-17 17:00 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/122153862027350792 · «Schwalbe oder Schmetterling? ☕ Die Retro-Keramiktasse mit T…»
- 2026-11-18 17:00 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/122154064431350792 · «Rot oder Grün: welche Farbe hängst du auf? 🎄 Der Weihnacht…»
- 2026-11-19 17:00 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/122154278445350792 · «Schminklicht zum Mitnehmen ✨ Der LED-Schminkspiegel ist tra…»
- 2026-11-20 17:00 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/122154525537350792 · «Ein Tannenbaum, der leuchtet und zugleich eine Musikbox ist…»
- 2026-11-13 09:00 UTC · n/a Aufrufe · (geplant, Metricool 426612259) · «Acht Kristallspitzen in einer Holzbox. 💎 Natur pur, für de…»
- 2026-11-22 17:00 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/122154980013350792 · «Was liegt bei dir unter dem Baum, bevor die Geschenke komme…»
- 2026-11-23 17:00 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/122155212573350792 · «Schneemann, Elch oder Weihnachtsmann: wer sitzt bei dir mit…»
- 2026-11-17 20:00 UTC · n/a Aufrufe · https://facebook.com/reel/1810576186820157 · «Zucchini wird zu Spiralen. 🥒 Der 3-in-1 Gemüsehobel hobelt…»
- 2026-11-18 10:00 UTC · n/a Aufrufe · https://facebook.com/reel/1170411215638982 · «Knoblauch und Zwiebeln per Druck hacken: der Knoblauch- und…»
- 2026-11-21 20:30 UTC · n/a Aufrufe · https://facebook.com/reel/1127606873213670 · «Wasser, das zu schweben scheint. 💧 Beim Anti-Gravitations-…»
- 2026-11-22 20:30 UTC · n/a Aufrufe · https://facebook.com/reel/1159321203228440 · «Wassersäulen, die leuchten. 🎶 Der LED-Wasser-Speaker lässt…»
- 2026-11-23 20:30 UTC · n/a Aufrufe · https://facebook.com/reel/1119757074237666 · «Eine Rose, die leuchtet. 🌹 Eine Rose im Glascover mit warm…»
- 2026-11-24 20:30 UTC · n/a Aufrufe · https://facebook.com/reel/1167074269356113 · «Funkelnd, leicht und zeitlos. ✨ Das Tennisarmband mit dekor…»
- 2026-11-21 17:00 UTC · n/a Aufrufe · (geplant, Metricool 436691726) · «Erst puzzeln, dann Schmuck verstauen 🧩 Dieses Schmuckkästc…»
- 2026-11-24 17:00 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/122155461849350792 · «Vier Alpakas für deinen Weihnachtsbaum. 🦙 Im Set sind 4 An…»
- 2026-11-24 21:32 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/1711660407183180 · «»
- 2026-11-25 18:00 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/122155692567350792 · «Black Week bei LuxeStyle 🖤 15 % auf alles ab CHF 80 – auto…»
- 2026-11-25 06:38 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/1769104184686817 · «»
- 2026-11-25 16:48 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/1137322895573577 · «»
- 2026-11-26 17:00 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/122155926693350792 · «Kaffeebecher in Gelb oder Dunkelblau? ☕ Der Kaffeebecher is…»
- 2026-11-27 17:00 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/122156186031350792 · «Fünf Wichtel für deine Weihnachtsdeko 🎄 Die Weihnachts-Plü…»
- 2026-11-28 17:00 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/122156414337350792 · «Warmlicht, Farblicht oder ganz ohne Licht: welche nimmst du…»
- 2026-11-29 17:00 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/122156664609350792 · «Rot, Blau, Schwarz, Dunkelgrau oder Silber? 💳 Das Kartenet…»
- 2026-11-26 06:48 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/1132723009367868 · «»
- 2026-11-26 16:23 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/1119123547602844 · «»
- 2026-11-27 04:35 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/1659198315935220 · «»
- 2026-11-27 15:10 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/1192320713460271 · «»
- 2026-11-28 01:36 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/1689286756171845 · «»
- 2026-11-28 10:49 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/1528138479204080 · «»
- 2026-11-28 19:48 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/2093684454657877 · «»
- 2026-11-29 07:50 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/1720470983020158 · «»
- 2026-11-29 16:04 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/1848492453011857 · «»
- 2026-11-30 06:15 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/1952100889087684 · «»
- 2026-11-30 15:47 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/1025168553254437 · «»
- 2026-12-01 00:19 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/1738500691027827 · «»
- 2026-12-01 08:40 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/1140820931893878 · «»
- 2026-12-01 17:31 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/2358096701618041 · «»

</details>

## Nicht prüfbar

- Preis ohne sichere Produktzuordnung (150): https://www.instagram.com/p/DgWoP7biIzA/ · https://www.instagram.com/p/DgVOH0LiMFj/ · https://www.instagram.com/p/DgSpF06DTWY/ · https://www.instagram.com/p/DgSdfKfiJra/ · https://www.instagram.com/p/DgQEsKDCokn/ · https://www.instagram.com/p/DgNf7UVCNjN/ · https://www.instagram.com/p/DgLCN9uCEQ2/ · https://www.instagram.com/p/DgIWW9DiPuy/ · https://www.instagram.com/p/DgH2wQqCM9D/ · https://www.instagram.com/p/DgFQ3QejYQi/ · https://www.instagram.com/p/DgDMUNDCrB5/ · https://www.instagram.com/p/DfzospyCESH/ · https://www.instagram.com/reel/DfuYIc7gPGV/ · https://www.instagram.com/p/Dfpjy_liBHC/ · https://www.instagram.com/p/Dfm3hybik4g/ · https://www.instagram.com/reel/DfmAeS9Afbe/ · https://www.instagram.com/p/DfkaAekDZzD/ · https://www.instagram.com/reel/Dfjwjw9Co7L/ · https://www.instagram.com/p/DfhM84LDRo7/ · https://www.instagram.com/p/DfU9OUFirl-/ · https://www.instagram.com/p/DfMhdfhCnTb/ · https://www.instagram.com/p/DfKl5_fiKxd/ · https://www.instagram.com/p/DfIICZiiK-5/ · https://www.instagram.com/p/DfHe3yXiJmd/ · https://www.instagram.com/p/DfFjLOiiv54/ …
- Medien nicht messbar (0): —
- TikTok/YouTube: Format und Ton werden an der hochgeladenen Datei gemessen (Repo `social/reels/` bzw. Metricool-Medium), nicht an der Plattform-Fassung.

## Was per API ginge — Quellen (abgerufen 23.09.2026)

- **[Q1] Facebook-Seitenbeiträge** — https://developers.facebook.com/docs/pages-api/posts : Update per `POST /{page_post_id}`, Löschen per `DELETE /{page_post_id}`, Recht `pages_manage_posts`; «An app can only update a Page post if the post was made using that app.» Die Video-Referenz (https://developers.facebook.com/docs/graph-api/reference/video/) dokumentiert kein Update/Delete — Reels über ihren Seitenbeitrag.
- **[Q2] Instagram-Media** — https://developers.facebook.com/docs/instagram-platform/reference/instagram-media : Updating = nur `comment_enabled` (Caption NICHT änderbar). Deleting = `DELETE /<IG_MEDIA_ID>` nur «Instagram API with Facebook login», **Facebook User access token**, Rechte `instagram_basic` + `instagram_manage_contents`; «Non-ad posts, Stories, Reels and entire carousel albums are supported.» Unser Zugang ist ein Seiten-Token → Löschen aus dieser Umgebung laut Doku nicht vorgesehen.
- **[Q3] Metricool** — OpenAPI (`/tmp/mc_swagger.json`): `DELETE /v2/scheduler/posts/{id}` und `PATCH /v2/scheduler/posts/{id}` betreffen **geplante** Beiträge; veröffentlichte TikTok-/YouTube-Posts lassen sich darüber nicht zurückholen.

## Prüfen / erneut laufen lassen

```
/opt/node22/bin/node automation/social_qualitaet_wache.mjs            # voller Lauf, schreibt diesen Bericht
LIMIT=10 DRY=1 /opt/node22/bin/node automation/social_qualitaet_wache.mjs   # Stichprobe, schreibt nichts
MEDIEN=0 /opt/node22/bin/node automation/social_qualitaet_wache.mjs   # nur Texte/Preise/Produkte (schnell)
```
