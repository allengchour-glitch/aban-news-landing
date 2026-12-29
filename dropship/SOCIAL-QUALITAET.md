# Social-Qualität — Stand 2026-12-29 00:15 UTC

Erzeugt von `automation/social_qualitaet_wache.mjs` — **nur lesend**: kein Post, keine Caption, kein Profil und keine Planung wurde geändert. Jede Aktion unten ist ein **Vorschlag**.

## Gelesen

- Instagram: 100 Beiträge (letzte 100, mit Aufrufen/Reichweite aus Insights)
- Facebook: 93 Seitenbeiträge + 0 Reels ohne Seitenbeitrag (letzte 60 Tage; Profil-/Titelbildwechsel ausgenommen)
- Metricool-Planer: 443 Einträge (−30/+7 Tage) · Pinterest-Analyse: 77 Pins
- Geprüft: 713 Beiträge, 1043 Medien (ffprobe/ebur128/Tesseract)
- Shopify live: Gratisversand CH ab CHF ? Warenkorb nach Rabatt (öffentliche Aussage «ab CHF 50» ist damit gedeckt) · Standard CHF ? · Kanarienvogel Suche: ok (sku: und title: liefern 0 für Unsinn)
- ACHTUNG, nicht lesbar: Shopify-Produkte: [{"message":"Shopify antwortet nicht"}]

## Zusammenfassung

**14 Fehler · 132 Warnungen · 212 Hinweise** — Fehler/Warnungen in 141 von 713 Beiträgen.

Vorgeschlagene Aktionen (nichts davon ausgeführt):

- Facebook: 13 × Caption korrigieren · 53 × löschen/neu posten — beides per API möglich, sobald freigegeben [Q1]
- Instagram: 13 × Caption in der App korrigieren (API kann es nicht [Q2]) · 54 × löschen/neu posten (nur App/PC oder Facebook-User-Token [Q2])
- TikTok/YouTube/Pinterest: 8 × in der jeweiligen App (Metricool löscht nur Geplantes [Q3])
- Schutzregel: 1 Beiträge über 500 Aufrufe → nie löschen, nur Caption

| Klasse | Instagram | Facebook | Pinterest | TikTok | YouTube | Summe |
|---|---:|---:|---:|---:|---:|---:|
| CODE | 5 | 5 | 1 | 1 | · | 12 |
| DIREKTLINK | · | · | 77 | · | · | 77 |
| DOPPEL | 52 | 44 | · | · | · | 96 |
| ENGLISCH | 1 | · | · | · | · | 1 |
| FORMAT | 22 | 27 | 76 | 4 | · | 129 |
| PREIS | 2 | 2 | · | · | · | 4 |
| TEXT | 7 | 7 | · | · | · | 14 |
| TON | 2 | 10 | · | 3 | · | 15 |
| VERSAND | · | 9 | 1 | · | · | 10 |

Produkt zugeordnet: 25 von 713 Beiträgen (Link 20, Titel 5).

Dazu: 53 Facebook-Beiträge ohne Direktlink (Liste unten) · 485 Beiträge mit Preis, aber ohne sichere Produktzuordnung · 0 Beiträge mit nicht messbaren Medien.

## Befunde (Fehler zuerst, dann nach Aufrufen; Hinweise stehen gesammelt weiter unten)

### FEHLER · TikTok video · 2026-12-26 20:05 UTC · 8459 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7723691196832353575
- Text: «Wasserwellen-Lampe 👀 Licht, das Wellen macht: Die Wasserwellen-Lampe wirft sanfte Wellen an Wand und Decke, mit Fernbedienung und 16 Licht…»
- **FEHLER TON:** Video ohne Tonspur  
  → Vorschlag: NICHT löschen (8459 Aufrufe > 500, Hausregel) — Caption korrigieren. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · Facebook reel · 2026-11-16 18:07 UTC · 59 Aufrufe
- Post: https://www.facebook.com/reel/1130119220008240/
- Text: «Licht im Detail. Entdecke den Sternenlicht-Projektor und prüfe die gewünschte Ausführung auf der Produktseite: https://luxestyle.ch/product…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Facebook reel · 2026-11-14 14:03 UTC · 15 Aufrufe
- Post: https://www.facebook.com/reel/2152756682106461/
- Text: «Wichtelgeschenk für sie gesucht? 🎁 Geflochtenes Leder in Schwarz, Blau oder Braun mit Hufeisen-Schnalle aus Edelstahl, Länge 20 oder 22 cm…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Instagram reel · 2026-11-24 19:31 UTC · 13 Aufrufe
- Post: https://www.instagram.com/reel/DgItj4-EyCB/ · Zwilling: https://www.facebook.com/reel/1167074269356113/
- Text: «Funkelnd, leicht und zeitlos. ✨ Das Tennisarmband mit dekorativem Besatz gibt es in Weiss oder Gold und in vier Grössen. Shop: luxestyle.ch…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Facebook reel · 2026-11-18 09:06 UTC · 13 Aufrufe
- Post: https://www.facebook.com/reel/1170411215638982/
- Text: «Knoblauch und Zwiebeln per Druck hacken: der Knoblauch- und Zwiebelhacker arbeitet mit einem einfachen Druckmechanismus. Er zerkleinert Zwi…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Facebook reel · 2026-11-17 19:04 UTC · 13 Aufrufe
- Post: https://www.facebook.com/reel/1810576186820157/
- Text: «Zucchini wird zu Spiralen. 🥒 Der 3-in-1 Gemüsehobel hobelt, schneidet und zerkleinert, mit Saugfuss für mehr Stabilität und drei Edelstahl…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Facebook reel · 2026-11-21 19:31 UTC · 4 Aufrufe
- Post: https://www.facebook.com/reel/1127606873213670/
- Text: «Wasser, das zu schweben scheint. 💧 Beim Anti-Gravitations-Duftbefeuchter scheinen die Tropfen langsam nach oben zu fliessen, dazu befeucht…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-05 17:11 UTC gepostet: https://www.facebook.com/reel/1651496333243305/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Facebook reel · 2026-11-23 19:31 UTC · 2 Aufrufe
- Post: https://www.facebook.com/reel/1119757074237666/
- Text: «Eine Rose, die leuchtet. 🌹 Eine Rose im Glascover mit warmem LED-Licht, in sechs Farben wählbar. Betrieb mit AAA-Batterie (nicht enthalten…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Facebook reel · 2026-11-22 19:31 UTC · 2 Aufrufe
- Post: https://www.facebook.com/reel/1159321203228440/
- Text: «Wassersäulen, die leuchten. 🎶 Der LED-Wasser-Speaker lässt farbige Fontänen sprudeln, mit zwei Lautsprechern und 3.5-mm-Anschluss. Im Vide…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-07 17:09 UTC gepostet: https://www.facebook.com/reel/908936765536062/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · TikTok video · 2026-12-29 20:05 UTC · n/a Aufrufe · GEPLANT (PENDING (Pending))
- Post: (geplant, Metricool 485712390)
- Text: «Damen-Smartwatch 👀 Telefonieren am Handgelenk: Damen-Smartwatch mit AMOLED-Display, Bluetooth-Telefonie und Schrittzähler. 🔗 luxestyle.ch…»
- **FEHLER TON:** Video ohne Tonspur  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: Metricool-API DELETE /v2/scheduler/posts/{id} [Q3]

### FEHLER · TikTok video · 2026-12-28 20:05 UTC · n/a Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7724433819964656929
- Text: «Sonnenaufgangs-Wecker 👀 Wach auf wie bei einem Sonnenaufgang: Lichtwecker, Bluetooth-Lautsprecher und 24 Einschlafgeräusche in einem Gerät…»
- **FEHLER TON:** Video ohne Tonspur  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · Pinterest bild · 2026-12-20 19:40 UTC · n/a Aufrufe
- Post: https://www.pinterest.es/pin/1111333645588578448
- Text: «📦 Lieferzeit Schweiz: 10–20 Werktage · Direktversand ab Lieferantenlager · Versand nur in die Schweiz und nach Liechtenstein Elegante Henk…»
- **FEHLER VERSAND:** Liechtenstein erwähnt (Markt = nur CH seit 22.09.): «in die Schweiz und nach Liechtenstein Elegante Henkeltasche au»  
  → Vorschlag: Caption korrigieren. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### FEHLER · Facebook reel · 2026-11-24 19:31 UTC · 0 Aufrufe
- Post: https://www.facebook.com/reel/1167074269356113/ · Zwilling: https://www.instagram.com/reel/DgItj4-EyCB/
- Text: «Funkelnd, leicht und zeitlos. ✨ Das Tennisarmband mit dekorativem Besatz gibt es in Weiss oder Gold und in vier Grössen. Shop: luxestyle.ch…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Facebook reel · 2026-11-10 11:05 UTC · 0 Aufrufe
- Post: https://www.facebook.com/reel/1704177608010716/
- Text: «Ein Bagger, dessen Aufsatz um 360° schwenkt 🏗️ JCB Mikrobagger 8010 CTS, Massstab 1:16, ab 3 Jahren · CHF 26.90 Ab Schweizer Lager · Liefe…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

<details><summary>127 Beiträge nur mit Warnungen (aufklappen)</summary>

### WARNUNG · Instagram reel · 2026-12-27 21:51 UTC · 485 Aufrufe
- Post: https://www.instagram.com/reel/Dhd7qYfJGUw/
- Text: «Geschenk unter CHF 20 👀 «5-in-1 Manicure- und Pedicure-Set kabellos» — Nägel feilen und polieren, ohne KabelDas 5-in-1-Set ist ein kabello…»
- Produkt: 5-in-1 Manicure- und Pedicure-Set kabellos (ACTIVE, https://luxestyle.ch/products/5-in-1-manicure-und-pedicure-set-kabellos-432576, SKU CJ-CJYD161928501AZ) — Zuordnung: Link im Text
- **WARNUNG PREIS:** veraltet: Caption CHF 20.00, Shop CHF 15.90 («5-in-1 Manicure- und Pedicure-Set kabellos», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Facebook reel · 2026-12-28 17:16 UTC · 224 Aufrufe
- Post: https://www.facebook.com/reel/30013297481628243/ · Zwilling: https://www.instagram.com/reel/DhgBEe0qhfv/
- Text: «2-in-1 Auto Becherwärmer 👀 «2-in-1 Auto Becherwärmer & Kühler» — Dieses innovative 2-in-1 Gerät ist dein smarter Begleiter für unterwegs u…»
- Produkt: Auto-Becherhalter zum Kühlen und Wärmen, 12 V (ACTIVE, https://luxestyle.ch/products/2-in-1-auto-becherwarmer-kuhler-276928, SKU CJ-CJYD177130301AZ) — Zuordnung: Link im Text
- **WARNUNG TON:** übersteuert: True Peak +1.1 dBTP  
  → Vorschlag: Ton verzerrt: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · TikTok bild · 2026-11-29 18:00 UTC · 196 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7713641661846310177
- Text: «Fünf Farben, ein Kartenetui: Welche passt zu dir? Kartenetui aus Aluminiumlegierung im schlichten, minimalistischen Stil. Für Kreditkarten …»
- (+ 4 Hinweise, siehe Hinweis-Liste)
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «bis morgen, 30.11.: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### WARNUNG · Instagram karussell · 2026-11-26 16:09 UTC · 28 Aufrufe
- Post: https://www.instagram.com/p/DgNf7UVCNjN/ · Zwilling: https://www.facebook.com/122102579637350792/posts/122155926693350792
- Text: «Kaffeebecher in Gelb oder Dunkelblau? ☕ Der Kaffeebecher ist aus Edelstahl und fasst 300 ml. Er kommt ohne Henkel aus, das Design ist schli…»
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «ck Week bis 30.11.: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Instagram bild · 2026-11-29 15:11 UTC · 27 Aufrufe
- Post: https://www.instagram.com/p/DgVHx26iKJ3/
- Text: «Press-on-Nägel mit Schneeflocken-Glitzer · CHF 16.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür ehrlich…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-29 14:25 UTC gepostet: (geplant, Metricool 446397470)  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Instagram karussell · 2026-11-27 16:08 UTC · 26 Aufrufe
- Post: https://www.instagram.com/p/DgQEsKDCokn/ · Zwilling: https://www.facebook.com/122102579637350792/posts/122156186031350792
- Text: «Fünf Wichtel für deine Weihnachtsdeko 🎄 Die Weihnachts-Plüschfiguren im 5er-Set sind aus Stoff. Jede Figur trägt eine andere Mütze und hat…»
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «. 🖤 Black Friday: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Instagram karussell · 2026-11-28 16:05 UTC · 25 Aufrufe
- Post: https://www.instagram.com/p/DgSpF06DTWY/ · Zwilling: https://www.facebook.com/122102579637350792/posts/122156414337350792
- Text: «Warmlicht, Farblicht oder ganz ohne Licht: welche nimmst du? 🎄 Die Weihnachtsgirlande ist aus PVC und mit Kiefernzapfen, roten Beeren und …»
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «ck Week bis 30.11.: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Facebook reel · 2026-12-27 21:50 UTC · 23 Aufrufe
- Post: https://www.facebook.com/reel/1025999683435503/ · Zwilling: https://www.instagram.com/reel/Dhd7qYfJGUw/
- Text: «Geschenk unter CHF 20 👀 «5-in-1 Manicure- und Pedicure-Set kabellos» — Nägel feilen und polieren, ohne KabelDas 5-in-1-Set ist ein kabello…»
- Produkt: 5-in-1 Manicure- und Pedicure-Set kabellos (ACTIVE, https://luxestyle.ch/products/5-in-1-manicure-und-pedicure-set-kabellos-432576, SKU CJ-CJYD161928501AZ) — Zuordnung: Link im Text
- **WARNUNG PREIS:** veraltet: Caption CHF 20.00, Shop CHF 15.90 («5-in-1 Manicure- und Pedicure-Set kabellos», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### WARNUNG · Instagram karussell · 2026-11-29 16:07 UTC · 23 Aufrufe
- Post: https://www.instagram.com/p/DgVOH0LiMFj/
- Text: «Rot, Blau, Schwarz, Dunkelgrau oder Silber? 💳 Das Kartenetui ist aus einer Aluminiumlegierung, schlicht und minimalistisch. Darin haben de…»
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «bis morgen, 30.11.: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Instagram reel · 2026-12-28 17:17 UTC · 19 Aufrufe
- Post: https://www.instagram.com/reel/DhgBEe0qhfv/
- Text: «2-in-1 Auto Becherwärmer 👀 «2-in-1 Auto Becherwärmer & Kühler» — Dieses innovative 2-in-1 Gerät ist dein smarter Begleiter für unterwegs u…»
- Produkt: Auto-Becherhalter zum Kühlen und Wärmen, 12 V (ACTIVE, https://luxestyle.ch/products/2-in-1-auto-becherwarmer-kuhler-276928, SKU CJ-CJYD177130301AZ) — Zuordnung: Link im Text
- **WARNUNG TON:** übersteuert: True Peak +1.1 dBTP  
  → Vorschlag: Ton verzerrt: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Pinterest pin · 2026-11-30 04:46 UTC · 5 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645586968346/
- Text: «Rot, Blau, Schwarz, Dunkelgrau oder Silber? 💳 Das Kartenetui ist aus einer Aluminiumlegierung, schlicht und minimalistisch. Darin haben de…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «bis morgen, 30.11.: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### WARNUNG · Facebook album · 2026-11-14 10:02 UTC · 5 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122153165379350792
- Text: «Wichtelgeschenk für ein Kind ab 4 Jahren gesucht? 🎁 Radfahrer mit Rennrad und Helm, Gliedmassen und Kopf sind beweglich, die Hände greifen…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG FORMAT:** Bild 424×484 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2)  
  → Vorschlag: unscharf: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]
- **WARNUNG FORMAT:** Bild 408×467 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 2/2)  
  → Vorschlag: unscharf: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Facebook album · 2026-11-26 16:07 UTC · 2 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122155926693350792 · Zwilling: https://www.instagram.com/p/DgNf7UVCNjN/
- Text: «Kaffeebecher in Gelb oder Dunkelblau? ☕ Der Kaffeebecher ist aus Edelstahl und fasst 300 ml. Er kommt ohne Henkel aus, das Design ist schli…»
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «ck Week bis 30.11.: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### WARNUNG · Facebook album · 2026-11-29 16:06 UTC · 1 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122156664609350792 · Zwilling: https://www.instagram.com/p/DgVOH0LiMFj/
- Text: «Rot, Blau, Schwarz, Dunkelgrau oder Silber? 💳 Das Kartenetui ist aus einer Aluminiumlegierung, schlicht und minimalistisch. Darin haben de…»
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «bis morgen, 30.11.: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### WARNUNG · Facebook album · 2026-11-27 16:07 UTC · 1 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122156186031350792 · Zwilling: https://www.instagram.com/p/DgQEsKDCokn/
- Text: «Fünf Wichtel für deine Weihnachtsdeko 🎄 Die Weihnachts-Plüschfiguren im 5er-Set sind aus Stoff. Jede Figur trägt eine andere Mütze und hat…»
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «. 🖤 Black Friday: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### WARNUNG · Pinterest bild · 2026-12-30 14:40 UTC · n/a Aufrufe · GEPLANT (PENDING (Pending))
- Post: (geplant, Metricool 479577050)
- Text: «Für deine Notizen und Zeichnungen im Alltag bietet dieses Notizbuch eine feste Schreibunterlage. Das Papier der Innenseiten misst 19 mal 13…»
- **WARNUNG FORMAT:** Bild 690×600 — Breite unter 1080  
  → Vorschlag: unscharf: löschen und sauber neu posten. Weg: Metricool-API DELETE /v2/scheduler/posts/{id} [Q3]

### WARNUNG · Instagram video · 2026-12-28 18:15 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DhgBEe0qhfv/ · Zwilling: https://facebook.com/reel/30013297481628243
- Text: «2-in-1 Auto Becherwärmer 👀 «2-in-1 Auto Becherwärmer & Kühler» — Dieses innovative 2-in-1 Gerät ist dein smarter Begleiter für unterwegs u…»
- Produkt: Auto-Becherhalter zum Kühlen und Wärmen, 12 V (ACTIVE, https://luxestyle.ch/products/2-in-1-auto-becherwarmer-kuhler-276928, SKU CJ-CJYD177130301AZ) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-28 17:17 UTC gepostet: https://www.instagram.com/reel/DhgBEe0qhfv/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-28 18:15 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/30013297481628243 · Zwilling: https://www.instagram.com/reel/DhgBEe0qhfv/
- Text: «2-in-1 Auto Becherwärmer 👀 «2-in-1 Auto Becherwärmer & Kühler» — Dieses innovative 2-in-1 Gerät ist dein smarter Begleiter für unterwegs u…»
- Produkt: Auto-Becherhalter zum Kühlen und Wärmen, 12 V (ACTIVE, https://luxestyle.ch/products/2-in-1-auto-becherwarmer-kuhler-276928, SKU CJ-CJYD177130301AZ) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-28 17:16 UTC gepostet: https://www.facebook.com/reel/30013297481628243/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-28 12:15 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DhfX70SusDH/ · Zwilling: https://facebook.com/reel/1217423357607047
- Text: «Schlüsselanhänger 👀 «Fidget Spinner Schlüsselanhänger» — Dieser innovative Schlüsselanhänger kombiniert den beliebten Fidget Spinner mit p…»
- Produkt: Schlüsselanhänger mit drehbarem Fingerring (ACTIVE, https://luxestyle.ch/products/fidget-spinner-schlusselanhanger-der-stresskil-693888, SKU CJ-CJKY1553485-Black-1pc) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-28 11:17 UTC gepostet: https://www.instagram.com/reel/DhfX70SusDH/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-28 12:15 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1217423357607047 · Zwilling: https://www.instagram.com/reel/DhfX70SusDH/
- Text: «Schlüsselanhänger 👀 «Fidget Spinner Schlüsselanhänger» — Dieser innovative Schlüsselanhänger kombiniert den beliebten Fidget Spinner mit p…»
- Produkt: Schlüsselanhänger mit drehbarem Fingerring (ACTIVE, https://luxestyle.ch/products/fidget-spinner-schlusselanhanger-der-stresskil-693888, SKU CJ-CJKY1553485-Black-1pc) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-28 11:16 UTC gepostet: https://www.facebook.com/reel/1217423357607047/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-27 22:49 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/Dhd7qYfJGUw/ · Zwilling: https://facebook.com/reel/1025999683435503
- Text: «Geschenk unter CHF 20 👀 «5-in-1 Manicure- und Pedicure-Set kabellos» — Nägel feilen und polieren, ohne KabelDas 5-in-1-Set ist ein kabello…»
- Produkt: 5-in-1 Manicure- und Pedicure-Set kabellos (ACTIVE, https://luxestyle.ch/products/5-in-1-manicure-und-pedicure-set-kabellos-432576, SKU CJ-CJYD161928501AZ) — Zuordnung: Link im Text
- **WARNUNG PREIS:** veraltet: Caption CHF 20.00, Shop CHF 15.90 («5-in-1 Manicure- und Pedicure-Set kabellos», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-27 21:51 UTC gepostet: https://www.instagram.com/reel/Dhd7qYfJGUw/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-27 22:49 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1025999683435503 · Zwilling: https://www.instagram.com/reel/Dhd7qYfJGUw/
- Text: «Geschenk unter CHF 20 👀 «5-in-1 Manicure- und Pedicure-Set kabellos» — Nägel feilen und polieren, ohne KabelDas 5-in-1-Set ist ein kabello…»
- Produkt: 5-in-1 Manicure- und Pedicure-Set kabellos (ACTIVE, https://luxestyle.ch/products/5-in-1-manicure-und-pedicure-set-kabellos-432576, SKU CJ-CJYD161928501AZ) — Zuordnung: Link im Text
- **WARNUNG PREIS:** veraltet: Caption CHF 20.00, Shop CHF 15.90 («5-in-1 Manicure- und Pedicure-Set kabellos», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: FB-API POST /{post-id} message=… [Q1]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-27 21:50 UTC gepostet: https://www.facebook.com/reel/1025999683435503/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-27 20:15 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/Dhdp-fcP5_A/ · Zwilling: https://facebook.com/reel/1223370560213799
- Text: «Schutzhaube fur Kinder 👀 «Schutzhaube fur Kinder» — Die Schutzhaube ist aus hochwertigem PVC-Material gefertigt und bietet eine transparen…»
- Produkt: Schutzhaube für Kinder (ACTIVE, https://luxestyle.ch/products/schutzhaube-fur-kinder-71880d, SKU CJ-CJYDYDYD00711-No yellow-4) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-27 19:15 UTC gepostet: https://www.instagram.com/reel/Dhdp-fcP5_A/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-27 20:15 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1223370560213799 · Zwilling: https://www.instagram.com/reel/Dhdp-fcP5_A/
- Text: «Schutzhaube fur Kinder 👀 «Schutzhaube fur Kinder» — Die Schutzhaube ist aus hochwertigem PVC-Material gefertigt und bietet eine transparen…»
- Produkt: Schutzhaube für Kinder (ACTIVE, https://luxestyle.ch/products/schutzhaube-fur-kinder-71880d, SKU CJ-CJYDYDYD00711-No yellow-4) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-27 19:15 UTC gepostet: https://www.facebook.com/reel/1223370560213799/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-27 12:15 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DhczDEBBN61/ · Zwilling: https://facebook.com/reel/1241341558231432
- Text: «Seitenhalter 👀 «Magnetischer Seitenhalter für Monitor & Handy» — Dieser magnetische Seitenhalter für Monitor und Handy ist als Erweiterung…»
- Produkt: Magnetischer Seitenhalter für Monitor & Handy · Aluminium (ACTIVE, https://luxestyle.ch/products/doppeldisplay-halter-bcc975, SKU CJ-CJJJJTJT10054-Black 2pcs) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-27 11:15 UTC gepostet: https://www.instagram.com/reel/DhczDEBBN61/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-27 12:15 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1241341558231432 · Zwilling: https://www.instagram.com/reel/DhczDEBBN61/
- Text: «Seitenhalter 👀 «Magnetischer Seitenhalter für Monitor & Handy» — Dieser magnetische Seitenhalter für Monitor und Handy ist als Erweiterung…»
- Produkt: Magnetischer Seitenhalter für Monitor & Handy · Aluminium (ACTIVE, https://luxestyle.ch/products/doppeldisplay-halter-bcc975, SKU CJ-CJJJJTJT10054-Black 2pcs) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-27 11:15 UTC gepostet: https://www.facebook.com/reel/1241341558231432/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-26 20:15 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DhbFL5eBON9/ · Zwilling: https://facebook.com/reel/2320646038500824
- Text: «Ladestation 👀 «Ladestation mit integrierter Leuchte für Smartphones» — Auf dem Nachttisch oder Schreibtisch spendet diese Leuchte dezentes…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-12-26 19:16 UTC gepostet: https://www.instagram.com/reel/DhbFL5eBON9/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-26 20:15 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/2320646038500824 · Zwilling: https://www.instagram.com/reel/DhbFL5eBON9/
- Text: «Ladestation 👀 «Ladestation mit integrierter Leuchte für Smartphones» — Auf dem Nachttisch oder Schreibtisch spendet diese Leuchte dezentes…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-12-26 19:15 UTC gepostet: https://www.facebook.com/reel/2320646038500824/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-26 12:15 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DhaOUSbsoOf/ · Zwilling: https://facebook.com/reel/1890267478828407
- Text: «Faltbarer Taschenrechner 👀 «Faltbarer Taschenrechner mit Schreibfeld» — Für schnelle Berechnungen am Schreibtisch oder unterwegs. CHF 29.9…»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-26 11:16 UTC gepostet: https://www.instagram.com/reel/DhaOUSbsoOf/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-26 12:15 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1890267478828407 · Zwilling: https://www.instagram.com/reel/DhaOUSbsoOf/
- Text: «Faltbarer Taschenrechner 👀 «Faltbarer Taschenrechner mit Schreibfeld» — Für schnelle Berechnungen am Schreibtisch oder unterwegs. CHF 29.9…»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-26 11:15 UTC gepostet: https://www.facebook.com/reel/1890267478828407/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-25 20:15 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DhYgYvAhA-_/ · Zwilling: https://facebook.com/reel/1712119080418955
- Text: «Gemüseschneider 👀 «Multifunktionaler Gemüseschneider 5-in-1» — Dieser innovative Gemüseschneider ist ein vielseitiges Küchenwerkzeug, das …»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-25 19:15 UTC gepostet: https://www.instagram.com/reel/DhYgYvAhA-_/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-25 20:15 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1712119080418955 · Zwilling: https://www.instagram.com/reel/DhYgYvAhA-_/
- Text: «Gemüseschneider 👀 «Multifunktionaler Gemüseschneider 5-in-1» — Dieser innovative Gemüseschneider ist ein vielseitiges Küchenwerkzeug, das …»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-25 19:15 UTC gepostet: https://www.facebook.com/reel/1712119080418955/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Facebook video · 2026-12-25 12:15 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1235062455510705 · Zwilling: (geplant, Metricool 474353641)
- Text: «Computerrucksack 👀 «Computerrucksack mit USB-Ladefunktion» — An Reisen oder im Büro hält dieser Rucksack dein Notebook sicher und organisi…»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-25 11:15 UTC gepostet: https://www.facebook.com/reel/1235062455510705/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-24 20:15 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DhV7p7lhJFx/ · Zwilling: https://facebook.com/reel/1725466865936546
- Text: «Keramiktasse 👀 «Keramiktasse mit Mittelfinger-Design» — Für den Kaffeemorgen mit Humor oder als Scherzartikel unter Freunden ist diese Tas…»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-24 19:17 UTC gepostet: https://www.instagram.com/reel/DhV7p7lhJFx/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-24 20:15 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1725466865936546 · Zwilling: https://www.instagram.com/reel/DhV7p7lhJFx/
- Text: «Keramiktasse 👀 «Keramiktasse mit Mittelfinger-Design» — Für den Kaffeemorgen mit Humor oder als Scherzartikel unter Freunden ist diese Tas…»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-24 19:15 UTC gepostet: https://www.facebook.com/reel/1725466865936546/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-24 12:15 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DhVEqp7StwI/ · Zwilling: https://facebook.com/reel/1177305221692295
- Text: «Untersetzer mit Halter 👀 «Diamond Painting Untersetzer mit Halter» — Erstelle mit diesem DIY-Diamantpuzzle-Set eine exklusive Butterfly-De…»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-24 11:16 UTC gepostet: https://www.instagram.com/reel/DhVEqp7StwI/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-24 12:15 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1177305221692295 · Zwilling: https://www.instagram.com/reel/DhVEqp7StwI/
- Text: «Untersetzer mit Halter 👀 «Diamond Painting Untersetzer mit Halter» — Erstelle mit diesem DIY-Diamantpuzzle-Set eine exklusive Butterfly-De…»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-24 11:15 UTC gepostet: https://www.facebook.com/reel/1177305221692295/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-23 20:15 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DhTW53yuO07/ · Zwilling: https://facebook.com/reel/1516905680371301
- Text: «Katzenbürste 👀 «Selbstreinigende Katzenbürste aus Stahl» — Diese innovative Bürste wurde speziell für Katzen entwickelt und ist ein Must-h…»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-23 19:17 UTC gepostet: https://www.instagram.com/reel/DhTW53yuO07/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-23 20:15 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1516905680371301 · Zwilling: https://www.instagram.com/reel/DhTW53yuO07/
- Text: «Katzenbürste 👀 «Selbstreinigende Katzenbürste aus Stahl» — Diese innovative Bürste wurde speziell für Katzen entwickelt und ist ein Must-h…»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-23 19:15 UTC gepostet: https://www.facebook.com/reel/1516905680371301/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-23 12:15 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DhSf4jrgbZc/ · Zwilling: https://facebook.com/reel/3804198473082904
- Text: «Fitness-Ring für zuhause 👀 «Fitness-Ring für Ganzkörpertraining» — Für effektives Muskeltraining zu Hause brauchst du kein teures Studio-A…»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-23 11:16 UTC gepostet: https://www.instagram.com/reel/DhSf4jrgbZc/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-23 12:15 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/3804198473082904 · Zwilling: https://www.instagram.com/reel/DhSf4jrgbZc/
- Text: «Fitness-Ring für zuhause 👀 «Fitness-Ring für Ganzkörpertraining» — Für effektives Muskeltraining zu Hause brauchst du kein teures Studio-A…»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-23 11:15 UTC gepostet: https://www.facebook.com/reel/3804198473082904/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-22 20:15 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DhQyAzNN055/ · Zwilling: https://facebook.com/reel/1181285714315536
- Text: «Eierkocher 👀 «Eierkocher für 7+ Eier, 350 W, schwarz-rot» — Am Morgen bereitest du damit Eier zum Frühstück in verschiedenen Zubereitungsa…»
- **WARNUNG ENGLISCH:** Englischer Lieferantentext im Video: free, use, non, easy, clean  
  → Vorschlag: englischer Bildtext: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Pinterest bild · 2026-12-22 17:10 UTC · n/a Aufrufe
- Post: https://www.pinterest.es/pin/1111333645588733058
- Text: «Die schwarze Jeansjacke im Hip-Hop-Stil ist ein Must-have für den Herbst. Sie ist aus Polyester gefertigt und bietet eine lockere Passform …»
- **WARNUNG FORMAT:** Bild 703×721 — Breite unter 1080  
  → Vorschlag: unscharf: löschen und sauber neu posten. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### WARNUNG · Instagram video · 2026-12-22 12:15 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DhP7E9BN-nv/ · Zwilling: https://facebook.com/reel/2356100854964093
- Text: «Penguin Tower für Kinder 👀 «Penguin Tower» — Für spielerische Balanceübungen. CHF 20.90 · Gratis Versand ab CHF 50 nach Rabatt · Klarna & …»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-22 11:16 UTC gepostet: https://www.instagram.com/reel/DhP7E9BN-nv/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-22 12:15 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/2356100854964093 · Zwilling: https://www.instagram.com/reel/DhP7E9BN-nv/
- Text: «Penguin Tower für Kinder 👀 «Penguin Tower» — Für spielerische Balanceübungen. CHF 20.90 · Gratis Versand ab CHF 50 nach Rabatt · Klarna & …»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-22 11:15 UTC gepostet: https://www.facebook.com/reel/2356100854964093/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-21 20:15 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DhONP8nOXXZ/ · Zwilling: https://facebook.com/reel/1724114906056194
- Text: «Gemüseschneider 👀 «Gemüseschneider mit Drehfunktion» — Für schnelles Zerkleinern von Gemüse und Käse in der heimischen Küche. CHF 26.90 · …»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-21 19:17 UTC gepostet: https://www.instagram.com/reel/DhONP8nOXXZ/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-21 20:15 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1724114906056194 · Zwilling: https://www.instagram.com/reel/DhONP8nOXXZ/
- Text: «Gemüseschneider 👀 «Gemüseschneider mit Drehfunktion» — Für schnelles Zerkleinern von Gemüse und Käse in der heimischen Küche. CHF 26.90 · …»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-21 19:15 UTC gepostet: https://www.facebook.com/reel/1724114906056194/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-21 12:15 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DhNWSbOIUBJ/ · Zwilling: https://facebook.com/reel/1949765833134722
- Text: «Gesichtsmassagegerät 👀 «Gesichtsmassagegerät mit Mikrostrom» — Für die tägliche Gesichtspflege zu Hause bringt dieses Massagegerät Mikrost…»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-21 11:16 UTC gepostet: https://www.instagram.com/reel/DhNWSbOIUBJ/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-21 12:15 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1949765833134722 · Zwilling: https://www.instagram.com/reel/DhNWSbOIUBJ/
- Text: «Gesichtsmassagegerät 👀 «Gesichtsmassagegerät mit Mikrostrom» — Für die tägliche Gesichtspflege zu Hause bringt dieses Massagegerät Mikrost…»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-21 11:15 UTC gepostet: https://www.facebook.com/reel/1949765833134722/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-20 20:15 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DhLoahkgY-n/ · Zwilling: https://facebook.com/reel/2279963335893480
- Text: «Wärmendes Dreieckstuch 👀 «Wärmendes Dreieckstuch» — An kalten Wintertagen hält dieses gestrickte Dreieckstuch den Nacken und die Schultern…»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-20 19:15 UTC gepostet: https://www.instagram.com/reel/DhLoahkgY-n/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-20 20:15 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/2279963335893480 · Zwilling: https://www.instagram.com/reel/DhLoahkgY-n/
- Text: «Wärmendes Dreieckstuch 👀 «Wärmendes Dreieckstuch» — An kalten Wintertagen hält dieses gestrickte Dreieckstuch den Nacken und die Schultern…»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-20 19:15 UTC gepostet: https://www.facebook.com/reel/2279963335893480/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-20 12:15 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DhKxlGBCPx2/ · Zwilling: https://facebook.com/reel/1167103722889073
- Text: «Gemüsepresse 👀 «Gemüsepresse aus Edelstahl mit 2 Einsätzen» — Für die Zubereitung von Kartoffelpüree, Obst- und Gemüsemus oder Babynahrung…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-12-20 11:17 UTC gepostet: https://www.instagram.com/reel/DhKxlGBCPx2/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-20 12:15 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1167103722889073 · Zwilling: https://www.instagram.com/reel/DhKxlGBCPx2/
- Text: «Gemüsepresse 👀 «Gemüsepresse aus Edelstahl mit 2 Einsätzen» — Für die Zubereitung von Kartoffelpüree, Obst- und Gemüsemus oder Babynahrung…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-12-20 11:15 UTC gepostet: https://www.facebook.com/reel/1167103722889073/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Facebook video · 2026-12-19 20:15 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/925258994011240
- Text: «Was im Set steckt: Rizinusöl-Wickel · Bauch & Nacken ab CHF 16.90 · Set Bauch + Nacken CHF 22.90 · Rizinusöl nicht enthalten Wiederverwendb…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-12-19 19:15 UTC gepostet: https://www.facebook.com/reel/925258994011240/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-19 12:15 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DhIMs0VhuOr/ · Zwilling: https://facebook.com/reel/1177035998142082
- Text: «Vollautomatische Diamant-Mechanik-Uhr, hohles Zifferblatt CHF 52.90 · Gratis Versand ab CHF 50 nach Rabatt · Klarna & TWINT 🇨🇭 🔗 luxesty…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-12-19 11:16 UTC gepostet: https://www.instagram.com/reel/DhIMs0VhuOr/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-19 12:15 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1177035998142082 · Zwilling: https://www.instagram.com/reel/DhIMs0VhuOr/
- Text: «Vollautomatische Diamant-Mechanik-Uhr, hohles Zifferblatt CHF 52.90 · Gratis Versand ab CHF 50 nach Rabatt · Klarna & TWINT 🇨🇭 🔗 luxesty…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-12-19 11:15 UTC gepostet: https://www.facebook.com/reel/1177035998142082/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-18 20:15 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DhGe1FtPEF7/ · Zwilling: https://facebook.com/reel/1958113988507277
- Text: «Wanduhr für jeden Tag 👀 «Wanduhr mit Notenschlüssel und Klaviertasten» — Für Musikliebhaberinnen, die das Wohnzimmer oder den Übungsraum m…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-12-18 19:16 UTC gepostet: https://www.instagram.com/reel/DhGe1FtPEF7/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-18 20:15 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1958113988507277 · Zwilling: https://www.instagram.com/reel/DhGe1FtPEF7/
- Text: «Wanduhr für jeden Tag 👀 «Wanduhr mit Notenschlüssel und Klaviertasten» — Für Musikliebhaberinnen, die das Wohnzimmer oder den Übungsraum m…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-12-18 19:15 UTC gepostet: https://www.facebook.com/reel/1958113988507277/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-18 12:15 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DhFn51CT8wX/ · Zwilling: https://facebook.com/reel/2722282298220589
- Text: «Nachtlicht Rosenbouquet 👀 «Nachtlicht Rosenbouquet für Muttertag» — Für den Muttertag, ein zartes Nachtlicht. CHF 22.90 · Gratis Versand a…»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-18 11:16 UTC gepostet: https://www.instagram.com/reel/DhFn51CT8wX/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-18 12:15 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/2722282298220589 · Zwilling: https://www.instagram.com/reel/DhFn51CT8wX/
- Text: «Nachtlicht Rosenbouquet 👀 «Nachtlicht Rosenbouquet für Muttertag» — Für den Muttertag, ein zartes Nachtlicht. CHF 22.90 · Gratis Versand a…»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-18 11:15 UTC gepostet: https://www.facebook.com/reel/2722282298220589/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-18 06:05 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DhE9naaBG6z/ · Zwilling: https://facebook.com/reel/29573170618992186
- Text: «Wandleuchte 👀 «Wandleuchte mit Farbwechsel» — Für stimmungsvolles Licht an Wänden und Fassaden setzt du diese Leuchte gezielt in Innenräum…»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-18 05:06 UTC gepostet: https://www.instagram.com/reel/DhE9naaBG6z/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-18 06:05 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/29573170618992186 · Zwilling: https://www.instagram.com/reel/DhE9naaBG6z/
- Text: «Wandleuchte 👀 «Wandleuchte mit Farbwechsel» — Für stimmungsvolles Licht an Wänden und Fassaden setzt du diese Leuchte gezielt in Innenräum…»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-18 05:05 UTC gepostet: https://www.facebook.com/reel/29573170618992186/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Facebook video · 2026-12-17 20:15 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1867438931148261
- Text: «Siliconeform für Duftkerzen DIY CHF 16.90 · Gratis Versand ab CHF 50 nach Rabatt · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/siliconefor…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-12-17 19:15 UTC gepostet: https://www.facebook.com/reel/1867438931148261/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-17 12:15 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DhDDHKsThS3/ · Zwilling: https://facebook.com/reel/2557791987964427
- Text: «Miniatur Tonrad – 16 cm × 11 cm × 9 cm CHF 50.90 · Gratis Versand ab CHF 50 nach Rabatt · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/mini…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-12-17 11:16 UTC gepostet: https://www.instagram.com/reel/DhDDHKsThS3/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-17 12:15 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/2557791987964427 · Zwilling: https://www.instagram.com/reel/DhDDHKsThS3/
- Text: «Miniatur Tonrad – 16 cm × 11 cm × 9 cm CHF 50.90 · Gratis Versand ab CHF 50 nach Rabatt · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/mini…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-12-17 11:15 UTC gepostet: https://www.facebook.com/reel/2557791987964427/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-16 18:05 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DhBHZTOhpuu/ · Zwilling: https://facebook.com/reel/1708071367645077
- Text: «Mini-Tischstaubsauger · 17,5 × 6,7 cm CHF 28.90 · Gratis Versand ab CHF 50 nach Rabatt · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/mini-…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-12-16 17:15 UTC gepostet: https://www.instagram.com/reel/DhBHZTOhpuu/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-16 18:05 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1708071367645077 · Zwilling: https://www.instagram.com/reel/DhBHZTOhpuu/
- Text: «Mini-Tischstaubsauger · 17,5 × 6,7 cm CHF 28.90 · Gratis Versand ab CHF 50 nach Rabatt · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/mini-…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-12-16 17:14 UTC gepostet: https://www.facebook.com/reel/1708071367645077/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-15 21:36 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/Dg-5389wKIM/ · Zwilling: https://facebook.com/reel/2057066611648015
- Text: «Vielseitiger Wärmeschal 👀 «Vielseitiger Wärmeschal 190 × 70 cm» — Für kühle Abende hält der Schal dich warm. CHF 16.90 · Gratis Versand ab…»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-15 20:38 UTC gepostet: https://www.instagram.com/reel/Dg-5389wKIM/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-15 21:36 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/2057066611648015 · Zwilling: https://www.instagram.com/reel/Dg-5389wKIM/
- Text: «Vielseitiger Wärmeschal 👀 «Vielseitiger Wärmeschal 190 × 70 cm» — Für kühle Abende hält der Schal dich warm. CHF 16.90 · Gratis Versand ab…»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-15 20:37 UTC gepostet: https://www.facebook.com/reel/2057066611648015/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-15 10:05 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/Dg9q6FfOTSB/ · Zwilling: https://facebook.com/reel/2698838210534111
- Text: «Behandlungsinstrument 👀 «Rotierendes Puls-Behandlungsinstrument mit Farblicht» — Für gezielte Gesichtspflege mit Massage und Farblicht. CH…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-12-15 09:11 UTC gepostet: https://www.instagram.com/reel/Dg9q6FfOTSB/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-15 10:05 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/2698838210534111 · Zwilling: https://www.instagram.com/reel/Dg9q6FfOTSB/
- Text: «Behandlungsinstrument 👀 «Rotierendes Puls-Behandlungsinstrument mit Farblicht» — Für gezielte Gesichtspflege mit Massage und Farblicht. CH…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-12-15 09:08 UTC gepostet: https://www.facebook.com/reel/2698838210534111/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-13 20:08 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/Dg5mJSETff8/ · Zwilling: https://facebook.com/reel/1241660731758020
- Text: «Wimpern 👀 «Wimpern mit Magnet-Technologie, wiederverwendbar» — Für einen natürlichen Look am Morgen ohne Extra-Produkte im Badezimmer. CHF…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-12-13 19:09 UTC gepostet: https://www.instagram.com/reel/Dg5mJSETff8/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-13 20:08 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1241660731758020 · Zwilling: https://www.instagram.com/reel/Dg5mJSETff8/
- Text: «Wimpern 👀 «Wimpern mit Magnet-Technologie, wiederverwendbar» — Für einen natürlichen Look am Morgen ohne Extra-Produkte im Badezimmer. CHF…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-12-13 19:09 UTC gepostet: https://www.facebook.com/reel/1241660731758020/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-12 10:18 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/Dg19vwhzElZ/ · Zwilling: https://facebook.com/reel/1946600169839446
- Text: «Projektor-Nachtlampe 👀 «Projektor-Nachtlampe für Kinderzimmer, USB-aufladbar, 12 Folien» — Für ruhige Schlafenszeiten im Kinderzimmer sorg…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-12-12 09:19 UTC gepostet: https://www.instagram.com/reel/Dg19vwhzElZ/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-12 10:18 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1946600169839446 · Zwilling: https://www.instagram.com/reel/Dg19vwhzElZ/
- Text: «Projektor-Nachtlampe 👀 «Projektor-Nachtlampe für Kinderzimmer, USB-aufladbar, 12 Folien» — Für ruhige Schlafenszeiten im Kinderzimmer sorg…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-12-12 09:18 UTC gepostet: https://www.facebook.com/reel/1946600169839446/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-11 17:05 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/Dg0IC2iwKrx/ · Zwilling: https://facebook.com/reel/1153409953978738
- Text: «Adapter mit USB-Ladung 👀 «Infrarot-Wasserhahn-Adapter mit USB-Ladung» — Für hygienisches Händewaschen ohne direktes Berühren des Wasserhah…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-12-11 16:10 UTC gepostet: https://www.instagram.com/reel/Dg0IC2iwKrx/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-11 17:05 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1153409953978738 · Zwilling: https://www.instagram.com/reel/Dg0IC2iwKrx/
- Text: «Adapter mit USB-Ladung 👀 «Infrarot-Wasserhahn-Adapter mit USB-Ladung» — Für hygienisches Händewaschen ohne direktes Berühren des Wasserhah…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-12-11 16:10 UTC gepostet: https://www.facebook.com/reel/1153409953978738/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-10 10:05 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/Dgwy7j_go7Q/ · Zwilling: https://facebook.com/reel/1002391575827348
- Text: «Weihnachtslichterkette 👀 «Weihnachtslichterkette mit roten Blumen und Früchten» — Für gemütliche Festtagsstimmung im Raum sorgt diese Lich…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-12-10 09:10 UTC gepostet: https://www.instagram.com/reel/Dgwy7j_go7Q/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Instagram video · 2026-12-09 18:05 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DgvFyI_g0Pz/ · Zwilling: https://facebook.com/reel/4522621264669999
- Text: «USB-Ladeventilator 👀 «Tragbarer USB-Ladeventilator, faltbar, Mini» — Für den schnellen Frischluftschub unterwegs ist der kompakte Mini‑Ven…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-12-09 17:14 UTC gepostet: https://www.instagram.com/reel/DgvFyI_g0Pz/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-09 18:05 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/4522621264669999 · Zwilling: https://www.instagram.com/reel/DgvFyI_g0Pz/
- Text: «USB-Ladeventilator 👀 «Tragbarer USB-Ladeventilator, faltbar, Mini» — Für den schnellen Frischluftschub unterwegs ist der kompakte Mini‑Ven…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-12-09 17:13 UTC gepostet: https://www.facebook.com/reel/4522621264669999/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-09 07:05 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/Dgt5Pqmg8zE/ · Zwilling: https://facebook.com/reel/1682113996882994
- Text: «Mini-Getränkekühler 👀 «Mini-Getränkekühler & Tassenwärmer, 400 ml» — Für kalte Getränke im Sommer oder warmen Kaffee im Winter. CHF 43.90 …»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-12-09 06:05 UTC gepostet: https://www.instagram.com/reel/Dgt5Pqmg8zE/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-09 07:05 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1682113996882994 · Zwilling: https://www.instagram.com/reel/Dgt5Pqmg8zE/
- Text: «Mini-Getränkekühler 👀 «Mini-Getränkekühler & Tassenwärmer, 400 ml» — Für kalte Getränke im Sommer oder warmen Kaffee im Winter. CHF 43.90 …»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-12-09 06:05 UTC gepostet: https://www.facebook.com/reel/1682113996882994/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-08 12:05 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/Dgr3Al1ifw9/ · Zwilling: https://facebook.com/reel/2583087015526973
- Text: «Reiseadapter 👀 «Reiseadapter mit USB und Universalsteckdose» — Für Reisen in verschiedene Länder brauchst du einen Adapter, der Stecker au…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-12-08 11:07 UTC gepostet: https://www.instagram.com/reel/Dgr3Al1ifw9/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-08 12:05 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/2583087015526973 · Zwilling: https://www.instagram.com/reel/Dgr3Al1ifw9/
- Text: «Reiseadapter 👀 «Reiseadapter mit USB und Universalsteckdose» — Für Reisen in verschiedene Länder brauchst du einen Adapter, der Stecker au…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-12-08 11:06 UTC gepostet: https://www.facebook.com/reel/2583087015526973/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-07 23:43 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DgqiCukNO8O/ · Zwilling: https://facebook.com/reel/1703109218142810
- Text: «3-Teilig 👀 «Weihnachtsstrumpf-Set 3-Teilig» — Für die festliche Geschenkverteilung am Weihnachtsmorgen bieten grosse Strümpfe viel Platz f…»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-07 22:45 UTC gepostet: https://www.instagram.com/reel/DgqiCukNO8O/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Instagram video · 2026-12-06 18:05 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DgnXE-phCHT/ · Zwilling: https://facebook.com/reel/1895609531449127
- Text: «Bausteine für Kinder 👀 «Bausteine für Kindergärten» — Für kreatives Spielen und die Entwicklung der Feinmotorik eignen sich diese Baustein…»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-06 17:11 UTC gepostet: https://www.instagram.com/reel/DgnXE-phCHT/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-06 18:05 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1895609531449127 · Zwilling: https://www.instagram.com/reel/DgnXE-phCHT/
- Text: «Bausteine für Kinder 👀 «Bausteine für Kindergärten» — Für kreatives Spielen und die Entwicklung der Feinmotorik eignen sich diese Baustein…»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-06 17:11 UTC gepostet: https://www.facebook.com/reel/1895609531449127/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-06 08:05 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DgmRydShU_S/ · Zwilling: https://facebook.com/reel/1476374477213735
- Text: «Schulterstützkissen 👀 «Schulterstützkissen für schwangere Frauen» — Es hat eine einheitliche Grösse und ist abnehmbar sowie waschbar. CHF …»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-12-06 07:06 UTC gepostet: https://www.instagram.com/reel/DgmRydShU_S/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-06 08:05 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1476374477213735 · Zwilling: https://www.instagram.com/reel/DgmRydShU_S/
- Text: «Schulterstützkissen 👀 «Schulterstützkissen für schwangere Frauen» — Es hat eine einheitliche Grösse und ist abnehmbar sowie waschbar. CHF …»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-12-06 07:05 UTC gepostet: https://www.facebook.com/reel/1476374477213735/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-05 10:36 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/Dgj-bYLh2DH/ · Zwilling: https://facebook.com/reel/1173111368601599
- Text: «Brieftasche mit Schloss 👀 «Matte PU-Leder Brieftasche mit Schloss» — Für den geordneten Transport von Dokumenten und Wertsachen. CHF 16.90…»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-05 09:38 UTC gepostet: https://www.instagram.com/reel/Dgj-bYLh2DH/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-05 10:36 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1173111368601599 · Zwilling: https://www.instagram.com/reel/Dgj-bYLh2DH/
- Text: «Brieftasche mit Schloss 👀 «Matte PU-Leder Brieftasche mit Schloss» — Für den geordneten Transport von Dokumenten und Wertsachen. CHF 16.90…»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-05 09:37 UTC gepostet: https://www.facebook.com/reel/1173111368601599/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-04 21:25 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DgijwvlPIDE/ · Zwilling: https://facebook.com/reel/2041701423453074
- Text: «Tierhülle mit Knopf 👀 «Tierhülle mit Knopf» — Für kalte Wintertage hält dieser Hundekleidungs-Overall dein Tier warm.Der Overall besteht a…»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-04 20:26 UTC gepostet: https://www.instagram.com/reel/DgijwvlPIDE/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-04 21:25 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/2041701423453074 · Zwilling: https://www.instagram.com/reel/DgijwvlPIDE/
- Text: «Tierhülle mit Knopf 👀 «Tierhülle mit Knopf» — Für kalte Wintertage hält dieser Hundekleidungs-Overall dein Tier warm.Der Overall besteht a…»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-04 20:25 UTC gepostet: https://www.facebook.com/reel/2041701423453074/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-03 18:05 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DgfpCrchlJQ/ · Zwilling: https://facebook.com/reel/2972546943099374
- Text: «Verstellbares Armband 👀 «Verstellbares Armband mit Süsswasserperlen» — Für den Alltag, wenn du dein Outfit dezent akzentuieren möchtest, i…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-12-03 17:14 UTC gepostet: https://www.instagram.com/reel/DgfpCrchlJQ/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-03 18:05 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/2972546943099374 · Zwilling: https://www.instagram.com/reel/DgfpCrchlJQ/
- Text: «Verstellbares Armband 👀 «Verstellbares Armband mit Süsswasserperlen» — Für den Alltag, wenn du dein Outfit dezent akzentuieren möchtest, i…»
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-12-03 17:15 UTC gepostet: https://www.facebook.com/reel/2972546943099374/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-03 08:05 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DgejbNOAILN/ · Zwilling: https://facebook.com/reel/1184131037457079
- Text: «Nahtloser Bodysuit 👀 «Nahtloser Bodysuit mit Bauchkontrolle» — Dieser hochwertige Bodysuit formt deine Silhouette diskret und effektiv. CH…»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-03 07:06 UTC gepostet: https://www.instagram.com/reel/DgejbNOAILN/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-03 08:05 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1184131037457079 · Zwilling: https://www.instagram.com/reel/DgejbNOAILN/
- Text: «Nahtloser Bodysuit 👀 «Nahtloser Bodysuit mit Bauchkontrolle» — Dieser hochwertige Bodysuit formt deine Silhouette diskret und effektiv. CH…»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-03 07:05 UTC gepostet: https://www.facebook.com/reel/1184131037457079/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-02 10:05 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DgcM0PEBgTx/ · Zwilling: https://facebook.com/reel/2285891921987515
- Text: «Gemüsebrett mit Sieb 👀 «Faltbares Gemüsebrett mit Sieb» — Für die Zubereitung von Gemüse und das Abspülen von Zutaten bietet das faltbare …»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-02 09:11 UTC gepostet: https://www.instagram.com/reel/DgcM0PEBgTx/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-02 10:05 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/2285891921987515 · Zwilling: https://www.instagram.com/reel/DgcM0PEBgTx/
- Text: «Gemüsebrett mit Sieb 👀 «Faltbares Gemüsebrett mit Sieb» — Für die Zubereitung von Gemüse und das Abspülen von Zutaten bietet das faltbare …»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-02 09:10 UTC gepostet: https://www.facebook.com/reel/2285891921987515/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-01 18:35 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/Dgah9yYp20j/ · Zwilling: https://facebook.com/reel/1868604404277345
- Text: «Dumpling-Maschine 👀 «Elektrische Dumpling-Maschine» — Für die schnelle Zubereitung von Teigtaschen in der eigenen Küche. CHF 33.90 · Grati…»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-01 17:36 UTC gepostet: https://www.instagram.com/reel/Dgah9yYp20j/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-01 18:35 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1868604404277345 · Zwilling: https://www.instagram.com/reel/Dgah9yYp20j/
- Text: «Dumpling-Maschine 👀 «Elektrische Dumpling-Maschine» — Für die schnelle Zubereitung von Teigtaschen in der eigenen Küche. CHF 33.90 · Grati…»
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-01 17:36 UTC gepostet: https://www.facebook.com/reel/1868604404277345/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram bild · 2026-12-01 17:31 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DgaarpGiAVj/
- Text: «Transparente Acryl-Tischlampe mit Touch-Steuerung · CHF 37.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafü…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-12-01 16:33 UTC gepostet: https://www.instagram.com/p/DgaarpGiAVj/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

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

### WARNUNG · Instagram bild · 2026-12-01 12:23 UTC · n/a Aufrufe · GEPLANT (ERROR (The media could not be fetched from this URI: https://cdn.shopify.com/s/files/1/0943/6856/3585/files/1a9f1610-685d-4498-bb65-7a47f9990e6e_water.jpg?v=1795875923&format=pjpg&width=1080.Please check the limitations section in our development document for more information: https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-user/media#creating))
- Post: (geplant, Metricool 449228178)
- Text: «Fell-Schnüffelmatte für Hunde · CHF 16.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür ehrlich angeschrie…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-12-01 11:16 UTC gepostet: (geplant, Metricool 449140365)  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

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
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-12-01 03:58 UTC gepostet: https://www.instagram.com/p/DgZEQyyilB2/  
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

### WARNUNG · Instagram bild · 2026-11-30 19:50 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DgYFqb5lZPx/
- Text: «Minimalistische Tischlampe mit Stoffabdeckung · CHF 171.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür e…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-30 18:51 UTC gepostet: https://www.instagram.com/p/DgYFqb5lZPx/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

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
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-30 12:22 UTC gepostet: (geplant, Metricool 447554379)  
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

### WARNUNG · Instagram bild · 2026-11-29 20:38 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DgVmcfAioRl/
- Text: «Grosse Formen, grosser Auftritt: Die Statement-Ohrringe «Retro» verleihen jedem Look den gewissen Wow-Effekt. Statement-Ohrringe «Retro» · …»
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
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-29 14:25 UTC gepostet: (geplant, Metricool 446397470)  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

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
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-29 06:50 UTC gepostet: https://www.instagram.com/p/DgUOcRLCsYg/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook album · 2026-11-28 16:04 UTC · 0 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122156414337350792 · Zwilling: https://www.instagram.com/p/DgSpF06DTWY/
- Text: «Warmlicht, Farblicht oder ganz ohne Licht: welche nimmst du? 🎄 Die Weihnachtsgirlande ist aus PVC und mit Kiefernzapfen, roten Beeren und …»
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «ck Week bis 30.11.: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

</details>

## Hinweise (gesammelt)

212 Hinweise in 194 Beiträgen — kein Handlungsdruck, aber Muster für die Motoren. Dazu 0 Beiträge mit generischen Reichweiten-Hashtags () — die Bild-Queue ersetzt sie seit 23.09. durch Sach-Tags; bestehende Posts deswegen nicht anfassen.

<details><summary>Liste</summary>

| Plattform | Datum | Aufrufe | Klasse | Hinweis | Post |
|---|---|---:|---|---|---|
| TikTok | 2026-11-29 | 196 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 1/4) | https://www.tiktok.com/@luxestyle.ch/video/7713641661846310177 |
| TikTok | 2026-11-29 | 196 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 2/4) | https://www.tiktok.com/@luxestyle.ch/video/7713641661846310177 |
| TikTok | 2026-11-29 | 196 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 3/4) | https://www.tiktok.com/@luxestyle.ch/video/7713641661846310177 |
| TikTok | 2026-11-29 | 196 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 4/4) | https://www.tiktok.com/@luxestyle.ch/video/7713641661846310177 |
| Pinterest | 2026-12-05 | 60 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DghWazPShfM/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587341238/ |
| Instagram | 2026-11-26 | 24 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgNyr0oiFM9/ |
| Instagram | 2026-11-28 | 22 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgTHJ9yCCRT/ |
| Instagram | 2026-11-24 | 22 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgI_hZMiihx/ |
| Pinterest | 2026-12-07 | 22 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgnXE-phCHT/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587513002/ |
| Pinterest | 2026-11-29 | 22 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgRphq3jUIx/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586881918/ |
| Instagram | 2026-11-30 | 21 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgYFqb5lZPx/ |
| Instagram | 2026-11-25 | 19 | FORMAT | Bild 1024×1024 — Breite unter 1080 | https://www.instagram.com/p/DgLkcbbih2p/ |
| Instagram | 2026-11-26 | 18 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgNJQ9pCJI8/ |
| Instagram | 2026-12-01 | 17 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgZEQyyilB2/ |
| Pinterest | 2026-12-05 | 17 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgijwvlPIDE/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587341151/ |
| Instagram | 2026-12-01 | 16 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgaarpGiAVj/ |
| Instagram | 2026-11-29 | 16 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgUOcRLCsYg/ |
| Instagram | 2026-11-28 | 14 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgRphq3jUIx/ |
| Instagram | 2026-11-26 | 14 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgMY9TnCEZ0/ |
| Instagram | 2026-11-25 | 14 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgKPvmNjXWe/ |
| Instagram | 2026-11-28 | 13 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgSdfKfiJra/ |
| Instagram | 2026-11-27 | 13 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgQCc6Nip3r/ |
| Instagram | 2026-11-27 | 13 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgOuiH0Cub1/ |
| Pinterest | 2026-12-03 | 12 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgcM0PEBgTx/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587190288/ |
| Pinterest | 2026-12-11 | 11 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/Dgwy7j_go7Q/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587822708/ |
| Pinterest | 2026-12-04 | 11 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgejbNOAILN/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587267281/ |
| Facebook | 2026-11-07 | 9 | FORMAT | Bild 899×900 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2) | https://www.facebook.com/122102579637350792/posts/122151676791350792 |
| Facebook | 2026-11-07 | 9 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 2/2) | https://www.facebook.com/122102579637350792/posts/122151676791350792 |
| Pinterest | 2026-12-02 | 9 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/Dgah9yYp20j/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587117193/ |
| Instagram | 2026-11-25 | 8 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgJlSVjij_s/ |
| Facebook | 2026-11-13 | 8 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «6 cm · CHF 30.90 Ab Schweizer Lager · Lieferdatum beim» | https://www.facebook.com/122102579637350792/posts/122152968393350792 |
| Facebook | 2026-11-13 | 8 | FORMAT | Bild 810×935 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2) | https://www.facebook.com/122102579637350792/posts/122152968393350792 |
| Facebook | 2026-11-13 | 8 | FORMAT | Bild 749×928 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 2/2) | https://www.facebook.com/122102579637350792/posts/122152968393350792 |
| Pinterest | 2026-12-17 | 7 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DhBcKBRkSrL/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588291240/ |
| Pinterest | 2026-12-06 | 7 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/Dgj-bYLh2DH/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587428910/ |
| Pinterest | 2026-11-30 | 7 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgVHx26iKJ3/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586968344/ |
| Pinterest | 2026-12-18 | 6 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DhEA_KqkS_R/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588366516/ |
| Pinterest | 2026-12-09 | 6 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgttbrdCHER/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587666968/ |
| Facebook | 2026-11-14 | 5 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «hrer · CHF 25.90 Ab Schweizer Lager · Lieferdatum beim» | https://www.facebook.com/122102579637350792/posts/122153165379350792 |
| Facebook | 2026-11-12 | 5 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) | https://www.facebook.com/122102579637350792/posts/122152805613350792 |
| Pinterest | 2026-12-21 | 5 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DhLvWoDjRXk/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588612425/ |
| Pinterest | 2026-12-16 | 5 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/Dg-5389wKIM/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588217623/ |
| Pinterest | 2026-12-13 | 5 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/Dg19vwhzElZ/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587985438/ |
| Pinterest | 2026-12-01 | 5 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgXqHYvisk0/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587044144/ |
| Pinterest | 2026-11-30 | 5 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgVOH0LiMFj/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586968346/ |
| Facebook | 2026-11-08 | 4 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «rind · CHF 35.90 Ab Schweizer Lager · Lieferdatum beim» | https://www.facebook.com/122102579637350792/posts/122151902703350792 |
| Facebook | 2026-11-08 | 4 | FORMAT | Bild 910×903 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2) | https://www.facebook.com/122102579637350792/posts/122151902703350792 |
| Facebook | 2026-11-06 | 4 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «CTS · CHF 26.90 Ab Schweizer Lager · Lieferdatum beim» | https://www.facebook.com/122102579637350792/posts/122151516747350792 |
| Pinterest | 2026-12-23 | 4 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DhQ47mFFl9-/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588779192/ |
| Pinterest | 2026-12-15 | 4 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/Dg5mJSETff8/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588142182/ |
| Pinterest | 2026-12-12 | 4 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgzC33Nvzhf/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587899482/ |
| Pinterest | 2026-12-11 | 4 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/Dgy4Ij_l86t/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587822499/ |
| Pinterest | 2026-12-04 | 4 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgfpCrchlJQ/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587267079/ |
| Pinterest | 2026-11-30 | 4 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgVmcfAioRl/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586968345/ |
| Pinterest | 2026-11-30 | 4 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgUOcRLCsYg/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586968342/ |
| Facebook | 2026-11-11 | 3 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2) | https://www.facebook.com/122102579637350792/posts/122152554969350792 |
| Facebook | 2026-11-11 | 3 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 2/2) | https://www.facebook.com/122102579637350792/posts/122152554969350792 |
| Facebook | 2026-11-10 | 3 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «3451 · CHF 45.90 Ab Schweizer Lager · Lieferdatum beim» | https://www.facebook.com/122102579637350792/posts/122152413699350792 |
| Facebook | 2026-11-10 | 3 | FORMAT | Bild 896×896 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2) | https://www.facebook.com/122102579637350792/posts/122152413699350792 |
| Facebook | 2026-11-10 | 3 | FORMAT | Bild 896×489 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 2/2) | https://www.facebook.com/122102579637350792/posts/122152413699350792 |
| Pinterest | 2026-12-12 | 3 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/Dg0IC2iwKrx/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587899750/ |
| Pinterest | 2026-12-05 | 3 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgitV62lZs4/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587340828/ |
| Pinterest | 2026-12-03 | 3 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgdiYBFFXMF/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587189838/ |
| Pinterest | 2026-11-29 | 3 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgTHJ9yCCRT/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586881921/ |
| Facebook | 2026-11-15 | 2 | FORMAT | Bild 750×750 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2) | https://www.facebook.com/122102579637350792/posts/122153363619350792 |
| Facebook | 2026-11-15 | 2 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 2/2) | https://www.facebook.com/122102579637350792/posts/122153363619350792 |
| Facebook | 2026-11-03 | 2 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2) | https://www.facebook.com/122102579637350792/posts/122150671701350792 |
| Facebook | 2026-11-03 | 2 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 2/2) | https://www.facebook.com/122102579637350792/posts/122150671701350792 |
| Pinterest | 2026-12-24 | 2 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DhTdtkvDlCR/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588856361/ |
| Pinterest | 2026-12-13 | 2 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/Dg1y3ssEeth/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587984679/ |
| Pinterest | 2026-12-10 | 2 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/Dgt5Pqmg8zE/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587746342/ |
| Pinterest | 2026-12-10 | 2 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgwSrFEDHhY/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587744963/ |
| Pinterest | 2026-12-09 | 2 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/Dgr3Al1ifw9/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587668059/ |
| Pinterest | 2026-12-08 | 2 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgqtX73F2Xh/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587589084/ |
| Pinterest | 2026-11-29 | 2 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgSdfKfiJra/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586881920/ |
| Facebook | 2026-11-15 | 1 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «ktseite. Artikel ab Schweizer Lager: das Lieferdatum st» | https://www.facebook.com/122102579637350792/posts/122153422575350792 |
| Facebook | 2026-11-04 | 1 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) | https://www.facebook.com/122102579637350792/posts/122151029181350792 |
| Facebook | 2026-10-30 | 1 | FORMAT | Bild 1000×1000 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) | https://www.facebook.com/122102579637350792/posts/122149890765350792 |
| Pinterest | 2026-12-22 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DhOUI2QDb9G/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588695256/ |
| Pinterest | 2026-12-19 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DhGe1FtPEF7/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588446361/ |
| Pinterest | 2026-12-19 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DhE9naaBG6z/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588446223/ |
| Pinterest | 2026-12-19 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DhFn51CT8wX/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588446068/ |
| Pinterest | 2026-12-19 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DhGlv38l4q5/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588445814/ |
| Pinterest | 2026-12-15 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/Dg6_fI9DXmz/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588141992/ |
| Pinterest | 2026-12-15 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/Dg4YwZSjYD2/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588141989/ |
| Pinterest | 2026-12-10 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgvFyI_g0Pz/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587745813/ |
| Pinterest | 2026-12-08 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgqiCukNO8O/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587589975/ |
| Pinterest | 2026-12-07 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgmRydShU_S/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587513208/ |
| Pinterest | 2026-12-07 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgnQUBBCAKs/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587512550/ |
| Pinterest | 2026-12-01 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgWoP7biIzA/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587044141/ |
| Pinterest | 2026-11-29 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgSpF06DTWY/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586881926/ |
| Facebook | 2026-11-10 | 0 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «hren · CHF 26.90 Ab Schweizer Lager · Lieferdatum beim» | https://www.facebook.com/reel/1704177608010716/ |
| Facebook | 2026-11-05 | 0 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «hbär · CHF 20.90 Ab Schweizer Lager · Lieferdatum beim» | https://www.facebook.com/122102579637350792/posts/122151208125350792 |
| Facebook | 2026-11-05 | 0 | FORMAT | Bild 958×926 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2) | https://www.facebook.com/122102579637350792/posts/122151208125350792 |
| Facebook | 2026-11-05 | 0 | FORMAT | Bild 932×915 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 2/2) | https://www.facebook.com/122102579637350792/posts/122151208125350792 |
| Facebook | 2026-11-02 | 0 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «5 cm · CHF 19.90 Ab Schweizer Lager · Lieferdatum beim» | https://www.facebook.com/122102579637350792/posts/122150523675350792 |
| Facebook | 2026-11-02 | 0 | FORMAT | Bild 974×1067 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2) | https://www.facebook.com/122102579637350792/posts/122150523675350792 |
| Facebook | 2026-11-01 | 0 | FORMAT | Bild 1000×1000 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2) | https://www.facebook.com/122102579637350792/posts/122150225715350792 |
| Facebook | 2026-11-01 | 0 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 2/2) | https://www.facebook.com/122102579637350792/posts/122150225715350792 |
| Facebook | 2026-10-31 | 0 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2) | https://www.facebook.com/122102579637350792/posts/122150077461350792 |
| Facebook | 2026-10-31 | 0 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 2/2) | https://www.facebook.com/122102579637350792/posts/122150077461350792 |
| Facebook | 2026-10-30 | 0 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2) | https://www.facebook.com/122102579637350792/posts/122149835727350792 |
| Facebook | 2026-10-30 | 0 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 2/2) | https://www.facebook.com/122102579637350792/posts/122149835727350792 |
| Pinterest | 2026-11-29 | n/a | FORMAT | Bild 1000×1500 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645586932054 |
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
| Pinterest | 2026-12-04 | n/a | FORMAT | Bild 1000×1500 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645587299967 |
| Pinterest | 2026-12-04 | n/a | FORMAT | Bild 1000×1500 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645587309188 |
| Pinterest | 2026-12-05 | n/a | FORMAT | Bild 1000×1500 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645587347658 |
| Pinterest | 2026-12-05 | n/a | FORMAT | Bild 1000×1500 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645587372708 |
| Pinterest | 2026-12-07 | n/a | FORMAT | Bild 1000×1500 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645587547299 |
| Pinterest | 2026-12-09 | n/a | FORMAT | Bild 1000×1500 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645587699644 |
| Pinterest | 2026-12-11 | n/a | FORMAT | Bild 1000×1500 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645587856648 |
| Pinterest | 2026-12-13 | n/a | FORMAT | Bild 1000×1500 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645588023540 |
| Pinterest | 2026-12-17 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645588315538 |
| Pinterest | 2026-12-17 | n/a | FORMAT | Bild 750×750 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645588325222 |
| Pinterest | 2026-12-19 | n/a | FORMAT | Bild 1066×1066 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645588493807 |
| Pinterest | 2026-12-19 | n/a | FORMAT | Bild 1000×1000 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645588502914 |
| Pinterest | 2026-12-20 | n/a | FORMAT | Bild 1067×1067 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645588566933 |
| Pinterest | 2026-12-20 | n/a | FORMAT | Bild 720×959 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645588586420 |
| Pinterest | 2026-12-21 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645588659367 |
| Pinterest | 2026-12-16 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645588240499 |
| Pinterest | 2026-12-16 | n/a | FORMAT | Bild 1000×1000 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645588250207 |
| Pinterest | 2026-12-22 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645588723107 |
| Pinterest | 2026-12-17 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645588342288 |
| Pinterest | 2026-12-18 | n/a | FORMAT | Bild 749×670 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645588392251 |
| Pinterest | 2026-12-19 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645588472688 |
| Pinterest | 2026-12-19 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645588483517 |
| Pinterest | 2026-12-20 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645588556522 |
| Pinterest | 2026-12-18 | n/a | FORMAT | Bild 723×706 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645588422082 |
| Pinterest | 2026-12-22 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645588753572 |
| Pinterest | 2026-12-23 | n/a | FORMAT | Bild 800×802 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645588813486 |
| Pinterest | 2026-12-23 | n/a | FORMAT | Bild 1066×1066 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645588824260 |
| Pinterest | 2026-12-21 | n/a | FORMAT | Bild 900×1200 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645588638445 |
| Pinterest | 2026-12-23 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645588832885 |
| Pinterest | 2026-12-24 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645588884301 |
| Pinterest | 2026-12-24 | n/a | FORMAT | Bild 734×734 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645588894325 |
| Pinterest | 2026-12-24 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645588904843 |
| Pinterest | 2026-12-25 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645588979488 |
| Pinterest | 2026-12-24 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645588912500 |
| Pinterest | 2026-12-26 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645589040464 |
| Pinterest | 2026-12-26 | n/a | FORMAT | Bild 790×984 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645589050963 |
| Pinterest | 2026-12-27 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645589139974 |
| Pinterest | 2026-12-27 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645589157458 |
| Pinterest | 2026-12-25 | n/a | FORMAT | Bild 1000×1000 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645588968046 |
| Pinterest | 2026-12-25 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645588988778 |
| Pinterest | 2026-12-28 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645589243719 |
| Pinterest | 2026-12-29 | n/a | FORMAT | Bild 723×707 — Breite unter 1080 | (geplant, Metricool 479574352) |
| Pinterest | 2026-12-30 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 479577896) |
| Pinterest | 2026-12-31 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 479580318) |
| Pinterest | 2027-01-01 | n/a | FORMAT | Bild 1042×1042 — Breite unter 1080 | (geplant, Metricool 479583564) |
| Pinterest | 2027-01-01 | n/a | FORMAT | Bild 877×877 — Breite unter 1080 | (geplant, Metricool 479584770) |
| Pinterest | 2027-01-02 | n/a | FORMAT | Bild 790×790 — Breite unter 1080 | (geplant, Metricool 479586963) |
| Pinterest | 2027-01-03 | n/a | FORMAT | Bild 1024×1024 — Breite unter 1080 | (geplant, Metricool 479589169) |
| Pinterest | 2027-01-03 | n/a | FORMAT | Bild 1001×1001 — Breite unter 1080 | (geplant, Metricool 479589890) |
| Pinterest | 2027-01-03 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 479590336) |
| Pinterest | 2027-01-03 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 479591101) |
| Pinterest | 2027-01-04 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 479591524) |
| Pinterest | 2027-01-04 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 479592157) |
| Pinterest | 2026-12-25 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645588959067 |
| Pinterest | 2026-12-26 | n/a | FORMAT | Bild 750×750 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645589062736 |
| Pinterest | 2026-12-28 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645589211669 |
| Pinterest | 2026-12-29 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 479613239) |
| Pinterest | 2026-12-30 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 479614093) |
| Pinterest | 2026-12-31 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 479614654) |
| Pinterest | 2027-01-02 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 479616802) |
| Pinterest | 2027-01-02 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 479617336) |
| Pinterest | 2027-01-04 | n/a | FORMAT | Bild 750×750 — Breite unter 1080 | (geplant, Metricool 479617846) |
| Pinterest | 2027-01-04 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 479618506) |
| Pinterest | 2026-12-28 | n/a | FORMAT | Bild 1000×1000 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645589234366 |
| Pinterest | 2027-01-01 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 481609838) |
| Instagram | 2027-01-03 | n/a | DOPPEL | gleiche Warengruppe «diffuser» 48 h nach (geplant, Metricool 488852007) (Raster wirkt doppelt) | (geplant, Metricool 488862683) |
| Pinterest | 2026-12-30 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 489558382) |
| Pinterest | 2026-12-31 | n/a | FORMAT | Bild 750×1000 — Breite unter 1080 | (geplant, Metricool 489560622) |
| Pinterest | 2026-12-29 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 489747483) |
| Pinterest | 2026-12-28 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645589223011 |
| Pinterest | 2026-12-27 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DhaOUSbsoOf/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645589103301/ |
| Pinterest | 2026-12-27 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DhbFL5eBON9/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645589103250/ |
| Pinterest | 2026-12-27 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DhbMLFPiOJ5/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645589102577/ |
| Pinterest | 2026-12-26 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DhYgYvAhA-_/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645589013508/ |
| Pinterest | 2026-12-26 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DhYnYI7CHat/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645589013090/ |
| Pinterest | 2026-12-25 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DhV7p7lhJFx/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588935761/ |
| Pinterest | 2026-12-25 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DhVEqp7StwI/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588934914/ |
| Pinterest | 2026-12-25 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DhWCfOxlxYJ/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588934727/ |
| Pinterest | 2026-12-24 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DhSf4jrgbZc/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588857048/ |
| Pinterest | 2026-12-24 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DhTW53yuO07/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588856712/ |
| Pinterest | 2026-12-23 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DhQyAzNN055/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588779468/ |
| Pinterest | 2026-12-23 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DhP7E9BN-nv/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588779461/ |
| Pinterest | 2026-12-22 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DhNWSbOIUBJ/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588696423/ |
| Pinterest | 2026-12-22 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DhONP8nOXXZ/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588695643/ |
| Pinterest | 2026-12-21 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DhKxlGBCPx2/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588612641/ |
| Pinterest | 2026-12-21 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DhLoahkgY-n/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588612573/ |
| Pinterest | 2026-12-20 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DhIMs0VhuOr/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588527637/ |
| Pinterest | 2026-12-20 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DhJKjQ5lvzI/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588527166/ |
| Pinterest | 2026-12-18 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DhDDHKsThS3/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588367249/ |
| Pinterest | 2026-12-17 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DhBHZTOhpuu/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588291659/ |
| Pinterest | 2026-12-16 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/Dg9q6FfOTSB/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588217880/ |
| Pinterest | 2026-12-16 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/Dg9lSWdjc1l/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588217390/ |
| Pinterest | 2026-12-15 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/Dg7GGraqdom/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588142222/ |
| Pinterest | 2026-12-02 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgaarpGiAVj/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587116349/ |
| Pinterest | 2026-12-02 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgaT_P-CGQ3/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587116350/ |
| Pinterest | 2026-12-01 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgZEQyyilB2/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587044143/ |
| Pinterest | 2026-12-01 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgYFqb5lZPx/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587044142/ |
| Pinterest | 2026-11-29 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgSduDtiP7B/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586881923/ |

</details>

## Facebook ohne Direktlink

Auf Facebook ist ein Link in der Beschreibung klickbar; «Link in Bio» verschenkt dort den Klick. 53 Beiträge ohne `luxestyle.ch/products/…`. Vorschlag: künftige FB-Beiträge mit Produktlink (Poster), bestehende nur bei Beiträgen mit Reichweite nachtragen — Weg: FB-API POST /{post-id} message=… [Q1]

<details><summary>Liste</summary>

- 2026-11-04 09:04 UTC · 211 Aufrufe · https://www.facebook.com/reel/2924566081262394/ · «Die Wasserwellen-Lampe taucht den Raum in warmes, bewegtes …» · App: Metricool
- 2026-11-05 17:11 UTC · 97 Aufrufe · https://www.facebook.com/reel/1651496333243305/ · «Wasser, das zu schweben scheint. 💧 Beim Anti-Gravitations-…» · App: Metricool
- 2026-11-07 17:09 UTC · 87 Aufrufe · https://www.facebook.com/reel/908936765536062/ · «Wassersäulen, die leuchten. 🎶 Der LED-Wasser-Speaker lässt…» · App: Metricool
- 2026-11-11 19:06 UTC · 54 Aufrufe · https://www.facebook.com/reel/1441367000897943/ · «Eine Rose im Glascover mit warmem LED-Licht. 🌹 In sechs Fa…» · App: Metricool
- 2026-11-12 09:06 UTC · 25 Aufrufe · https://www.facebook.com/reel/1436435851997086/ · «Wellen aus Licht an der Wand. 🌊 Die Projektionsleuchte wir…» · App: Metricool
- 2026-11-14 14:03 UTC · 15 Aufrufe · https://www.facebook.com/reel/2152756682106461/ · «Wichtelgeschenk für sie gesucht? 🎁 Geflochtenes Leder in S…» · App: Metricool
- 2026-11-18 09:06 UTC · 13 Aufrufe · https://www.facebook.com/reel/1170411215638982/ · «Knoblauch und Zwiebeln per Druck hacken: der Knoblauch- und…» · App: Metricool
- 2026-11-17 19:04 UTC · 13 Aufrufe · https://www.facebook.com/reel/1810576186820157/ · «Zucchini wird zu Spiralen. 🥒 Der 3-in-1 Gemüsehobel hobelt…» · App: Metricool
- 2026-11-07 10:02 UTC · 9 Aufrufe · https://www.facebook.com/122102579637350792/posts/122151676791350792 · «Wichteln steht an und du suchst etwas für einen gemütlichen…» · App: Metricool
- 2026-11-06 09:04 UTC · 9 Aufrufe · https://www.facebook.com/reel/4144146969049814/ · «Funkelnd, leicht und zeitlos: das Tennisarmband mit Zirkon.…» · App: Metricool
- 2026-11-13 11:15 UTC · 8 Aufrufe · https://www.facebook.com/122102579637350792/posts/122152968393350792 · «Ein Plüschtier für Kinder ab 3 Jahren? 🐧 Der Plüsch Kaiser…» · App: Metricool
- 2026-11-14 10:02 UTC · 5 Aufrufe · https://www.facebook.com/122102579637350792/posts/122153165379350792 · «Wichtelgeschenk für ein Kind ab 4 Jahren gesucht? 🎁 Radfah…» · App: Metricool
- 2026-11-12 17:09 UTC · 5 Aufrufe · https://www.facebook.com/122102579637350792/posts/122152805613350792 · «Fürs Wichteln oder den Adventstisch noch eine Idee gesucht?…» · App: Metricool
- 2026-11-21 19:31 UTC · 4 Aufrufe · https://www.facebook.com/reel/1127606873213670/ · «Wasser, das zu schweben scheint. 💧 Beim Anti-Gravitations-…» · App: Metricool
- 2026-11-08 10:02 UTC · 4 Aufrufe · https://www.facebook.com/122102579637350792/posts/122151902703350792 · «Wichteln in Sicht und noch kein Geschenk für sie? 🎁 Ein Ho…» · App: Metricool
- 2026-11-06 17:09 UTC · 4 Aufrufe · https://www.facebook.com/122102579637350792/posts/122151516747350792 · «Noch ein Wichtelgeschenk für ein Kind ab 3 gesucht? 🏗️ Der…» · App: Metricool
- 2026-11-11 11:15 UTC · 3 Aufrufe · https://www.facebook.com/122102579637350792/posts/122152554969350792 · «Wichtelgeschenk für sie gesucht, das unter CHF 20 bleibt? �…» · App: Metricool
- 2026-11-10 17:07 UTC · 3 Aufrufe · https://www.facebook.com/122102579637350792/posts/122152413699350792 · «Wichteln in der Familie und ein Kind ab 2 Jahren auf der Li…» · App: Metricool
- 2026-11-09 11:15 UTC · 3 Aufrufe · https://www.facebook.com/122102579637350792/posts/122152122969350792 · «Wichteln steht an und das Geschenk für sie fehlt noch? 🎁 M…» · App: Metricool
- 2026-11-26 16:07 UTC · 2 Aufrufe · https://www.facebook.com/122102579637350792/posts/122155926693350792 · «Kaffeebecher in Gelb oder Dunkelblau? ☕ Der Kaffeebecher is…» · App: Metricool
- 2026-11-23 19:31 UTC · 2 Aufrufe · https://www.facebook.com/reel/1119757074237666/ · «Eine Rose, die leuchtet. 🌹 Eine Rose im Glascover mit warm…» · App: Metricool
- 2026-11-22 19:31 UTC · 2 Aufrufe · https://www.facebook.com/reel/1159321203228440/ · «Wassersäulen, die leuchten. 🎶 Der LED-Wasser-Speaker lässt…» · App: Metricool
- 2026-11-15 10:02 UTC · 2 Aufrufe · https://www.facebook.com/122102579637350792/posts/122153363619350792 · «Die Wichtelrunde steht an und dir fehlt noch eine Idee? 🎁 …» · App: Metricool
- 2026-11-03 11:15 UTC · 2 Aufrufe · https://www.facebook.com/122102579637350792/posts/122150671701350792 · «Fürs Wichteln noch ein Geschenk für Sie gesucht? 🎁 Edelsta…» · App: Metricool
- 2026-11-29 16:06 UTC · 1 Aufrufe · https://www.facebook.com/122102579637350792/posts/122156664609350792 · «Rot, Blau, Schwarz, Dunkelgrau oder Silber? 💳 Das Kartenet…» · App: Metricool
- 2026-11-27 16:07 UTC · 1 Aufrufe · https://www.facebook.com/122102579637350792/posts/122156186031350792 · «Fünf Wichtel für deine Weihnachtsdeko 🎄 Die Weihnachts-Plü…» · App: Metricool
- 2026-11-17 16:04 UTC · 1 Aufrufe · https://www.facebook.com/122102579637350792/posts/122153862027350792 · «Schwalbe oder Schmetterling? ☕ Die Retro-Keramiktasse mit T…» · App: Metricool
- 2026-11-16 15:04 UTC · 1 Aufrufe · https://www.facebook.com/122102579637350792/posts/122153622417350792 · «Weinrot, Dunkelgrün oder Kaffeefarbe: Welche Farbe passt an…» · App: Metricool
- 2026-11-15 15:03 UTC · 1 Aufrufe · https://www.facebook.com/122102579637350792/posts/122153422575350792 · «Wann kommt meine Bestellung? Ehrlich erklärt: so liefern wi…» · App: Metricool
- 2026-11-04 17:07 UTC · 1 Aufrufe · https://www.facebook.com/122102579637350792/posts/122151029181350792 · «Wichteln im Büro und noch eine Idee für ihn, der pendelt? �…» · App: Metricool
- 2026-10-30 17:31 UTC · 1 Aufrufe · https://www.facebook.com/122102579637350792/posts/122149890765350792 · «24 Türchen für Erwachsene 🎄 Charm-Armband-Adventskalender:…» · App: Metricool
- 2026-11-28 16:04 UTC · 0 Aufrufe · https://www.facebook.com/122102579637350792/posts/122156414337350792 · «Warmlicht, Farblicht oder ganz ohne Licht: welche nimmst du…» · App: Metricool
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
- 2026-11-29 17:00 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/122156664609350792 · «Rot, Blau, Schwarz, Dunkelgrau oder Silber? 💳 Das Kartenet…»
- 2026-11-29 07:50 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/1720470983020158 · «»
- 2026-11-29 16:04 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/1848492453011857 · «»
- 2026-11-30 06:15 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/1952100889087684 · «»
- 2026-11-30 15:47 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/1025168553254437 · «»
- 2026-12-01 00:19 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/1738500691027827 · «»
- 2026-12-01 08:40 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/1140820931893878 · «»
- 2026-12-01 17:31 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/2358096701618041 · «»

</details>

## Nicht prüfbar

- Preis ohne sichere Produktzuordnung (485): https://www.instagram.com/p/DhgVx_DCIMf/ · https://www.instagram.com/reel/DhbFL5eBON9/ · https://www.instagram.com/reel/DhaOUSbsoOf/ · https://www.instagram.com/p/DhYnYI7CHat/ · https://www.instagram.com/reel/DhYgYvAhA-_/ · https://www.instagram.com/p/DhWCfOxlxYJ/ · https://www.instagram.com/reel/DhV7p7lhJFx/ · https://www.instagram.com/reel/DhVEqp7StwI/ · https://www.instagram.com/p/DhTdtkvDlCR/ · https://www.instagram.com/reel/DhTW53yuO07/ · https://www.instagram.com/reel/DhSf4jrgbZc/ · https://www.instagram.com/p/DhQ47mFFl9-/ · https://www.instagram.com/reel/DhP7E9BN-nv/ · https://www.instagram.com/p/DhOUI2QDb9G/ · https://www.instagram.com/reel/DhONP8nOXXZ/ · https://www.instagram.com/reel/DhNWSbOIUBJ/ · https://www.instagram.com/p/DhLvWoDjRXk/ · https://www.instagram.com/reel/DhLoahkgY-n/ · https://www.instagram.com/reel/DhKxlGBCPx2/ · https://www.instagram.com/p/DhJKjQ5lvzI/ · https://www.instagram.com/reel/DhIMs0VhuOr/ · https://www.instagram.com/p/DhGlv38l4q5/ · https://www.instagram.com/reel/DhGe1FtPEF7/ · https://www.instagram.com/reel/DhFn51CT8wX/ · https://www.instagram.com/reel/DhE9naaBG6z/ …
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
