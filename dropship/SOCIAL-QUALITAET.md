# Social-Qualität — Stand 2026-12-23 12:27 UTC

Erzeugt von `automation/social_qualitaet_wache.mjs` — **nur lesend**: kein Post, keine Caption, kein Profil und keine Planung wurde geändert. Jede Aktion unten ist ein **Vorschlag**.

## Gelesen

- Instagram: 0 Beiträge (letzte 100, mit Aufrufen/Reichweite aus Insights)
- Facebook: 0 Seitenbeiträge + 0 Reels ohne Seitenbeitrag (letzte 60 Tage; Profil-/Titelbildwechsel ausgenommen)
- Metricool-Planer: 482 Einträge (−30/+7 Tage) · Pinterest-Analyse: 92 Pins
- Geprüft: 574 Beiträge, 705 Medien (ffprobe/ebur128/Tesseract)
- Shopify live: Gratisversand CH ab CHF ? Warenkorb nach Rabatt (öffentliche Aussage «ab CHF 50» ist damit gedeckt) · Standard CHF ? · Kanarienvogel Suche: ok (sku: und title: liefern 0 für Unsinn)
- ACHTUNG, nicht lesbar: Instagram: kein Meta-Token/IG-ID (/tmp/meta_page_token, /tmp/meta_ig_id) · Facebook: kein Meta-Token · Shopify-Produkte: [{"message":"Shopify antwortet nicht"}]

## Zusammenfassung

**9 Fehler · 56 Warnungen · 197 Hinweise** — Fehler/Warnungen in 65 von 574 Beiträgen.

Vorgeschlagene Aktionen (nichts davon ausgeführt):

- Facebook: 21 × Caption korrigieren · 2 × löschen/neu posten — beides per API möglich, sobald freigegeben [Q1]
- Instagram: 21 × Caption in der App korrigieren (API kann es nicht [Q2]) · 7 × löschen/neu posten (nur App/PC oder Facebook-User-Token [Q2])
- TikTok/YouTube/Pinterest: 14 × in der jeweiligen App (Metricool löscht nur Geplantes [Q3])
- Schutzregel: 0 Beiträge über 500 Aufrufe → nie löschen, nur Caption

| Klasse | Facebook | Instagram | Pinterest | TikTok | YouTube | Summe |
|---|---:|---:|---:|---:|---:|---:|
| CODE | 4 | 4 | 3 | 4 | · | 15 |
| DIREKTLINK | · | · | 92 | · | · | 92 |
| DOPPEL | · | 5 | · | · | · | 5 |
| ENGLISCH | · | 1 | · | · | · | 1 |
| FORMAT | · | 19 | 65 | 22 | · | 106 |
| TEXT | 17 | 17 | · | · | · | 34 |
| TON | 2 | 1 | · | 2 | 2 | 7 |
| VERSAND | · | · | 2 | · | · | 2 |

Produkt zugeordnet: 0 von 574 Beiträgen (—).

Dazu: 26 Facebook-Beiträge ohne Direktlink (Liste unten) · 356 Beiträge mit Preis, aber ohne sichere Produktzuordnung · 6 Beiträge mit nicht messbaren Medien.

## Befunde (Fehler zuerst, dann nach Aufrufen; Hinweise stehen gesammelt weiter unten)

### FEHLER · TikTok video · 2026-11-23 13:00 UTC · 262 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7711336362770697505
- Text: «Eine Rose, die leuchtet. 🌹 Eine Rose im Glascover mit warmem LED-Licht, in sechs Farben wählbar. Betrieb mit AAA-Batterie (nicht enthalten…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-11-24 13:00 UTC · 13 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7711707348577815841
- Text: «Funkelnd, leicht und zeitlos. ✨ Das Tennisarmband mit dekorativem Besatz gibt es in Weiss oder Gold und in vier Grössen. Shop: luxestyle.ch…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · Pinterest bild · 2026-12-20 19:40 UTC · n/a Aufrufe
- Post: https://www.pinterest.es/pin/1111333645588578448
- Text: «📦 Lieferzeit Schweiz: 10–20 Werktage · Direktversand ab Lieferantenlager · Versand nur in die Schweiz und nach Liechtenstein Elegante Henk…»
- **FEHLER VERSAND:** Liechtenstein erwähnt (Markt = nur CH seit 22.09.): «in die Schweiz und nach Liechtenstein Elegante Henkeltasche au»  
  → Vorschlag: Caption korrigieren. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### FEHLER · Facebook video · 2026-11-24 20:30 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1167074269356113 · Zwilling: https://www.instagram.com/reel/DgItj4-EyCB/
- Text: «Funkelnd, leicht und zeitlos. ✨ Das Tennisarmband mit dekorativem Besatz gibt es in Weiss oder Gold und in vier Grössen. Shop: luxestyle.ch…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Instagram video · 2026-11-24 20:30 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DgItj4-EyCB/ · Zwilling: https://facebook.com/reel/1167074269356113
- Text: «Funkelnd, leicht und zeitlos. ✨ Das Tennisarmband mit dekorativem Besatz gibt es in Weiss oder Gold und in vier Grössen. Shop: luxestyle.ch…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · YouTube video · 2026-11-24 13:00 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/JJTCor-K_AE
- Text: «Funkelnd, leicht und zeitlos. ✨ Das Tennisarmband mit dekorativem Besatz gibt es in Weiss oder Gold und in vier Grössen. Farben, Grössen, a…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

### FEHLER · Facebook video · 2026-11-23 20:30 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1119757074237666 · Zwilling: https://www.instagram.com/reel/DgGIxIMEVYf/
- Text: «Eine Rose, die leuchtet. 🌹 Eine Rose im Glascover mit warmem LED-Licht, in sechs Farben wählbar. Betrieb mit AAA-Batterie (nicht enthalten…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · YouTube video · 2026-11-23 13:00 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/ffb5OLzHhBY
- Text: «Eine Rose, die leuchtet. 🌹 Eine Rose im Glascover mit warmem LED-Licht, in sechs Farben wählbar. Betrieb mit AAA-Batterie (nicht enthalten…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

### FEHLER · Pinterest bild · 2026-11-23 12:29 UTC · n/a Aufrufe
- Post: https://www.pinterest.es/pin/1111333645586424229
- Text: «📦 Lieferzeit Schweiz: 10–20 Werktage · Direktversand ab Lieferantenlager · Versand nur in die Schweiz und nach Liechtenstein Robuste Cargo…»
- **FEHLER VERSAND:** Liechtenstein erwähnt (Markt = nur CH seit 22.09.): «in die Schweiz und nach Liechtenstein Robuste Cargo-Hose im Am»  
  → Vorschlag: Caption korrigieren. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

<details><summary>56 Beiträge nur mit Warnungen (aufklappen)</summary>

### WARNUNG · TikTok bild · 2026-11-27 18:00 UTC · 219 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7712900274079239457
- Text: «Ein Bommel oder zwei: welche Wichtel hängst du auf? Weihnachts-Plüschfiguren im 5er-Set, aus Stoff, mit Schlaufe zum Aufhängen. Zwei Modell…»
- (+ 4 Hinweise, siehe Hinweis-Liste)
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «. 🖤 Black Friday: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### WARNUNG · TikTok bild · 2026-11-28 18:00 UTC · 199 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7713270302779641127
- Text: «Warmlicht, Farblicht oder ohne Licht? Wisch durch. 🎄 Weihnachtsgirlande aus PVC mit Kiefernzapfen, roten Beeren und roten Schleifen. Erhäl…»
- (+ 4 Hinweise, siehe Hinweis-Liste)
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «ck Week bis 30.11.: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### WARNUNG · TikTok bild · 2026-11-29 18:00 UTC · 196 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7713641661846310177
- Text: «Fünf Farben, ein Kartenetui: Welche passt zu dir? Kartenetui aus Aluminiumlegierung im schlichten, minimalistischen Stil. Für Kreditkarten …»
- (+ 4 Hinweise, siehe Hinweis-Liste)
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «bis morgen, 30.11.: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### WARNUNG · TikTok bild · 2026-11-26 18:00 UTC · 184 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7712528044447042849
- Text: «Gelb oder Dunkelblau: Welcher Kaffeebecher wäre deiner? Kaffeebecher aus Edelstahl, 300 ml, ohne Henkel, minimalistisches Design. Sechs Aus…»
- (+ 2 Hinweise, siehe Hinweis-Liste)
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «ck Week bis 30.11.: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### WARNUNG · Pinterest pin · 2026-11-27 04:47 UTC · 26 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645586716288/
- Text: «Kaffeebecher in Gelb oder Dunkelblau? ☕ Der Kaffeebecher ist aus Edelstahl und fasst 300 ml. Er kommt ohne Henkel aus, das Design ist schli…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «ck Week bis 30.11.: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### WARNUNG · Pinterest pin · 2026-11-30 04:46 UTC · 5 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645586968346/
- Text: «Rot, Blau, Schwarz, Dunkelgrau oder Silber? 💳 Das Kartenetui ist aus einer Aluminiumlegierung, schlicht und minimalistisch. Darin haben de…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «bis morgen, 30.11.: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### WARNUNG · Pinterest pin · 2026-11-28 04:46 UTC · 1 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645586796815/
- Text: «Fünf Wichtel für deine Weihnachtsdeko 🎄 Die Weihnachts-Plüschfiguren im 5er-Set sind aus Stoff. Jede Figur trägt eine andere Mütze und hat…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «. 🖤 Black Friday: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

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
- Post: https://www.instagram.com/stories/luxestyle.ch/4039370793883810280
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Facebook bild · 2026-11-27 04:35 UTC · n/a Aufrufe
- Post: https://facebook.com/122108214291350792/posts/1659198315935220
- Text: «»
- **WARNUNG TEXT:** Beitrag ohne Text  
  → Vorschlag: Caption ergänzen. Weg: FB-API POST /{post-id} message=… [Q1]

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

### WARNUNG · Instagram bild · 2026-11-24 23:07 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DgI_hZMiihx/
- Text: «🍂 Herbst-Favorit Lässiger Kapuzenpullover für Damen · CHF 24.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, d…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-24 21:31 UTC gepostet: (geplant, Metricool 440859498)  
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

</details>

## Hinweise (gesammelt)

197 Hinweise in 181 Beiträgen — kein Handlungsdruck, aber Muster für die Motoren. Dazu 0 Beiträge mit generischen Reichweiten-Hashtags () — die Bild-Queue ersetzt sie seit 23.09. durch Sach-Tags; bestehende Posts deswegen nicht anfassen.

<details><summary>Liste</summary>

| Plattform | Datum | Aufrufe | Klasse | Hinweis | Post |
|---|---|---:|---|---|---|
| TikTok | 2026-11-23 | 255 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 1/4) | https://www.tiktok.com/@luxestyle.ch/video/7711414095441906977 |
| TikTok | 2026-11-23 | 255 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 2/4) | https://www.tiktok.com/@luxestyle.ch/video/7711414095441906977 |
| TikTok | 2026-11-23 | 255 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 3/4) | https://www.tiktok.com/@luxestyle.ch/video/7711414095441906977 |
| TikTok | 2026-11-23 | 255 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 4/4) | https://www.tiktok.com/@luxestyle.ch/video/7711414095441906977 |
| TikTok | 2026-11-24 | 228 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 1/4) | https://www.tiktok.com/@luxestyle.ch/video/7711785685035846951 |
| TikTok | 2026-11-24 | 228 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 2/4) | https://www.tiktok.com/@luxestyle.ch/video/7711785685035846951 |
| TikTok | 2026-11-24 | 228 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 3/4) | https://www.tiktok.com/@luxestyle.ch/video/7711785685035846951 |
| TikTok | 2026-11-24 | 228 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 4/4) | https://www.tiktok.com/@luxestyle.ch/video/7711785685035846951 |
| TikTok | 2026-11-27 | 219 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 1/4) | https://www.tiktok.com/@luxestyle.ch/video/7712900274079239457 |
| TikTok | 2026-11-27 | 219 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 2/4) | https://www.tiktok.com/@luxestyle.ch/video/7712900274079239457 |
| TikTok | 2026-11-27 | 219 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 3/4) | https://www.tiktok.com/@luxestyle.ch/video/7712900274079239457 |
| TikTok | 2026-11-27 | 219 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 4/4) | https://www.tiktok.com/@luxestyle.ch/video/7712900274079239457 |
| TikTok | 2026-11-28 | 199 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 1/4) | https://www.tiktok.com/@luxestyle.ch/video/7713270302779641127 |
| TikTok | 2026-11-28 | 199 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 2/4) | https://www.tiktok.com/@luxestyle.ch/video/7713270302779641127 |
| TikTok | 2026-11-28 | 199 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 3/4) | https://www.tiktok.com/@luxestyle.ch/video/7713270302779641127 |
| TikTok | 2026-11-28 | 199 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 4/4) | https://www.tiktok.com/@luxestyle.ch/video/7713270302779641127 |
| TikTok | 2026-11-29 | 196 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 1/4) | https://www.tiktok.com/@luxestyle.ch/video/7713641661846310177 |
| TikTok | 2026-11-29 | 196 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 2/4) | https://www.tiktok.com/@luxestyle.ch/video/7713641661846310177 |
| TikTok | 2026-11-29 | 196 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 3/4) | https://www.tiktok.com/@luxestyle.ch/video/7713641661846310177 |
| TikTok | 2026-11-29 | 196 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 4/4) | https://www.tiktok.com/@luxestyle.ch/video/7713641661846310177 |
| TikTok | 2026-11-26 | 184 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 1/2) | https://www.tiktok.com/@luxestyle.ch/video/7712528044447042849 |
| TikTok | 2026-11-26 | 184 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 2/2) | https://www.tiktok.com/@luxestyle.ch/video/7712528044447042849 |
| Pinterest | 2026-12-05 | 47 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DghWazPShfM/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587341238/ |
| Pinterest | 2026-11-28 | 37 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgQ-vCLis3n/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586796814/ |
| Pinterest | 2026-11-27 | 26 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgNf7UVCNjN/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586716288/ |
| Pinterest | 2026-11-29 | 22 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgRphq3jUIx/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586881918/ |
| Pinterest | 2026-12-07 | 20 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgnXE-phCHT/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587513002/ |
| Pinterest | 2026-12-03 | 12 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgcM0PEBgTx/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587190288/ |
| Pinterest | 2026-12-05 | 11 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgijwvlPIDE/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587341151/ |
| Pinterest | 2026-12-04 | 9 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgejbNOAILN/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587267281/ |
| Pinterest | 2026-11-28 | 9 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgQCc6Nip3r/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586796813/ |
| Pinterest | 2026-12-02 | 8 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/Dgah9yYp20j/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587117193/ |
| Pinterest | 2026-11-23 | 8 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgDj-JsDr5m/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586407000/ |
| Pinterest | 2026-11-23 | 8 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgDMUNDCrB5/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586406453/ |
| Pinterest | 2026-12-17 | 7 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DhBcKBRkSrL/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588291240/ |
| Pinterest | 2026-11-30 | 7 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgVHx26iKJ3/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586968344/ |
| Pinterest | 2026-12-18 | 6 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DhEA_KqkS_R/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588366516/ |
| Pinterest | 2026-12-09 | 6 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgttbrdCHER/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587666968/ |
| Pinterest | 2026-12-06 | 6 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/Dgj-bYLh2DH/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587428910/ |
| Pinterest | 2026-11-25 | 6 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgIWW9DiPuy/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586563151/ |
| Pinterest | 2026-12-11 | 5 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/Dgwy7j_go7Q/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587822708/ |
| Pinterest | 2026-11-30 | 5 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgVOH0LiMFj/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586968346/ |
| Pinterest | 2026-11-25 | 5 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgH2wQqCM9D/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586563145/ |
| Pinterest | 2026-12-11 | 4 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/Dgy4Ij_l86t/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587822499/ |
| Pinterest | 2026-11-30 | 4 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgVmcfAioRl/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586968345/ |
| Pinterest | 2026-11-25 | 4 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgJlSVjij_s/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586563143/ |
| Pinterest | 2026-12-13 | 3 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/Dg19vwhzElZ/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587985438/ |
| Pinterest | 2026-12-12 | 3 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/Dg0IC2iwKrx/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587899750/ |
| Pinterest | 2026-12-05 | 3 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgitV62lZs4/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587340828/ |
| Pinterest | 2026-12-04 | 3 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgfpCrchlJQ/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587267079/ |
| Pinterest | 2026-12-03 | 3 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgdiYBFFXMF/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587189838/ |
| Pinterest | 2026-11-30 | 3 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgUOcRLCsYg/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586968342/ |
| Pinterest | 2026-11-29 | 3 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgTHJ9yCCRT/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586881921/ |
| Pinterest | 2026-11-25 | 3 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgH4AiPCMye/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586563148/ |
| Pinterest | 2026-11-25 | 3 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgI_hZMiihx/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586563142/ |
| Pinterest | 2026-11-24 | 3 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgFQ3QejYQi/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586487285/ |
| Pinterest | 2026-12-12 | 2 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgzC33Nvzhf/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587899482/ |
| Pinterest | 2026-12-10 | 2 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/Dgt5Pqmg8zE/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587746342/ |
| Pinterest | 2026-12-10 | 2 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgwSrFEDHhY/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587744963/ |
| Pinterest | 2026-12-08 | 2 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgqtX73F2Xh/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587589084/ |
| Pinterest | 2026-11-29 | 2 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgSdfKfiJra/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586881920/ |
| Pinterest | 2026-11-27 | 2 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgNyr0oiFM9/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586716284/ |
| Pinterest | 2026-11-26 | 2 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgKLDwFhH2H/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586639385/ |
| Pinterest | 2026-11-26 | 2 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgK5-yeiEgG/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586638117/ |
| Pinterest | 2026-11-25 | 2 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgItj4-EyCB/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586563362/ |
| Pinterest | 2026-12-19 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DhGe1FtPEF7/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588446361/ |
| Pinterest | 2026-12-19 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DhE9naaBG6z/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588446223/ |
| Pinterest | 2026-12-19 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DhFn51CT8wX/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588446068/ |
| Pinterest | 2026-12-19 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DhGlv38l4q5/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588445814/ |
| Pinterest | 2026-12-15 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/Dg6_fI9DXmz/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588141992/ |
| Pinterest | 2026-12-15 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/Dg4YwZSjYD2/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588141989/ |
| Pinterest | 2026-12-13 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/Dg1y3ssEeth/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587984679/ |
| Pinterest | 2026-12-10 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgvFyI_g0Pz/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587745813/ |
| Pinterest | 2026-12-09 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/Dgr3Al1ifw9/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587668059/ |
| Pinterest | 2026-12-08 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgqiCukNO8O/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587589975/ |
| Pinterest | 2026-12-07 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgmRydShU_S/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587513208/ |
| Pinterest | 2026-12-07 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgnQUBBCAKs/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587512550/ |
| Pinterest | 2026-12-01 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgXqHYvisk0/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587044144/ |
| Pinterest | 2026-12-01 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgWoP7biIzA/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587044141/ |
| Pinterest | 2026-11-29 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgSpF06DTWY/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586881926/ |
| Pinterest | 2026-11-28 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgQEsKDCokn/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586796815/ |
| Pinterest | 2026-11-27 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgOuiH0Cub1/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586716285/ |
| Pinterest | 2026-11-27 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgMY9TnCEZ0/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586716282/ |
| Pinterest | 2026-11-26 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgKkbdmjSN9/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586638122/ |
| Pinterest | 2026-11-26 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgLkcbbih2p/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586638121/ |
| Pinterest | 2026-11-23 | n/a | FORMAT | Bild 1000×1500 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645586455105 |
| Pinterest | 2026-11-24 | n/a | FORMAT | Bild 1000×1500 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645586533213 |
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
| Pinterest | 2026-12-23 | n/a | FORMAT | Bild 800×802 — Breite unter 1080 | (geplant, Metricool 471678080) |
| Pinterest | 2026-12-23 | n/a | FORMAT | Bild 1066×1066 — Breite unter 1080 | (geplant, Metricool 472428927) |
| Pinterest | 2026-12-21 | n/a | FORMAT | Bild 900×1200 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645588638445 |
| Pinterest | 2026-12-23 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 473580428) |
| Pinterest | 2026-12-24 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 473581822) |
| Pinterest | 2026-12-24 | n/a | FORMAT | Bild 734×734 — Breite unter 1080 | (geplant, Metricool 473582623) |
| Pinterest | 2026-12-24 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 473583873) |
| Pinterest | 2026-12-25 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 474945527) |
| Pinterest | 2026-12-24 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 475100739) |
| Pinterest | 2026-12-26 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 475886852) |
| Pinterest | 2026-12-26 | n/a | FORMAT | Bild 790×984 — Breite unter 1080 | (geplant, Metricool 476031648) |
| Pinterest | 2026-12-27 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 477177718) |
| Pinterest | 2026-12-27 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 477494764) |
| Pinterest | 2026-12-25 | n/a | FORMAT | Bild 1000×1000 — Breite unter 1080 | (geplant, Metricool 477601010) |
| Pinterest | 2026-12-25 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 477601569) |
| Pinterest | 2026-12-28 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 479404800) |
| Pinterest | 2026-12-29 | n/a | FORMAT | Bild 723×707 — Breite unter 1080 | (geplant, Metricool 479574352) |
| Pinterest | 2026-12-25 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 479595106) |
| Pinterest | 2026-12-26 | n/a | FORMAT | Bild 750×750 — Breite unter 1080 | (geplant, Metricool 479595895) |
| Pinterest | 2026-12-28 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 479597246) |
| Pinterest | 2026-12-28 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 479597838) |
| Pinterest | 2026-12-29 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 479613239) |
| Pinterest | 2026-12-28 | n/a | FORMAT | Bild 1000×1000 — Breite unter 1080 | (geplant, Metricool 481608958) |
| Pinterest | 2026-12-22 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DhNWSbOIUBJ/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588696423/ |
| Pinterest | 2026-12-22 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DhONP8nOXXZ/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588695643/ |
| Pinterest | 2026-12-22 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DhOUI2QDb9G/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588695256/ |
| Pinterest | 2026-12-21 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DhKxlGBCPx2/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588612641/ |
| Pinterest | 2026-12-21 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DhLoahkgY-n/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588612573/ |
| Pinterest | 2026-12-21 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DhLvWoDjRXk/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588612425/ |
| Pinterest | 2026-12-20 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DhIMs0VhuOr/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588527637/ |
| Pinterest | 2026-12-20 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DhJKjQ5lvzI/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588527166/ |
| Pinterest | 2026-12-18 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DhDDHKsThS3/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588367249/ |
| Pinterest | 2026-12-17 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DhBHZTOhpuu/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588291659/ |
| Pinterest | 2026-12-16 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/Dg9q6FfOTSB/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588217880/ |
| Pinterest | 2026-12-16 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/Dg-5389wKIM/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588217623/ |
| Pinterest | 2026-12-16 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/Dg9lSWdjc1l/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588217390/ |
| Pinterest | 2026-12-15 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/Dg7GGraqdom/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588142222/ |
| Pinterest | 2026-12-15 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/Dg5mJSETff8/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588142182/ |
| Pinterest | 2026-12-02 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgaarpGiAVj/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587116349/ |
| Pinterest | 2026-12-02 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgaT_P-CGQ3/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587116350/ |
| Pinterest | 2026-12-01 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgZEQyyilB2/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587044143/ |
| Pinterest | 2026-12-01 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgYFqb5lZPx/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587044142/ |
| Pinterest | 2026-11-29 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgSduDtiP7B/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586881923/ |
| Pinterest | 2026-11-27 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgMv0A7B1TQ/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586716551/ |
| Pinterest | 2026-11-27 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgNJjodDVNe/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586716287/ |
| Pinterest | 2026-11-27 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgNJQ9pCJI8/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586716283/ |
| Pinterest | 2026-11-26 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgLGVw1MQhp/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586639829/ |
| Pinterest | 2026-11-26 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgKPvmNjXWe/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586638116/ |
| Pinterest | 2026-11-25 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgIg5ebCokG/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586563840/ |
| Pinterest | 2026-11-25 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgHmRgOj--s/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586563409/ |
| Pinterest | 2026-11-24 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgGIxIMEVYf/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586488021/ |
| Pinterest | 2026-11-24 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgF4_78ADJJ/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586487736/ |

</details>

## Facebook ohne Direktlink

Auf Facebook ist ein Link in der Beschreibung klickbar; «Link in Bio» verschenkt dort den Klick. 26 Beiträge ohne `luxestyle.ch/products/…`. Vorschlag: künftige FB-Beiträge mit Produktlink (Poster), bestehende nur bei Beiträgen mit Reichweite nachtragen — Weg: FB-API POST /{post-id} message=… [Q1]

<details><summary>Liste</summary>

- 2026-11-23 17:00 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/122155212573350792 · «Schneemann, Elch oder Weihnachtsmann: wer sitzt bei dir mit…»
- 2026-11-23 20:30 UTC · n/a Aufrufe · https://facebook.com/reel/1119757074237666 · «Eine Rose, die leuchtet. 🌹 Eine Rose im Glascover mit warm…»
- 2026-11-24 20:30 UTC · n/a Aufrufe · https://facebook.com/reel/1167074269356113 · «Funkelnd, leicht und zeitlos. ✨ Das Tennisarmband mit dekor…»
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

- Preis ohne sichere Produktzuordnung (356): https://facebook.com/122108214291350792/posts/122155212573350792 · (geplant, Metricool 427963400) · https://www.tiktok.com/@luxestyle.ch/video/7711414095441906977 · https://www.tiktok.com/@luxestyle.ch/video/7711785685035846951 · https://www.tiktok.com/@luxestyle.ch/video/7711416333551848736 · https://www.youtube.com/shorts/qX9cUphmq8Q · https://www.instagram.com/reel/DgF4_78ADJJ/ · https://facebook.com/reel/2046068790130057 · https://facebook.com/122108214291350792/posts/122155461849350792 · https://www.instagram.com/p/DgIWW9DiPuy/ · https://www.instagram.com/p/DgH2wQqCM9D/ · https://www.tiktok.com/@luxestyle.ch/video/7711425315788049697 · https://www.youtube.com/shorts/TTZYshF_rew · https://www.tiktok.com/@luxestyle.ch/video/7711460717295062304 · https://www.instagram.com/reel/DgHmRgOj--s/ · https://facebook.com/reel/3724514894371132 · https://www.tiktok.com/@luxestyle.ch/video/7711662302600236321 · https://www.youtube.com/shorts/oL6SNRxYtAA · https://www.tiktok.com/@luxestyle.ch/video/7711787381690518823 · https://www.instagram.com/p/DgH4AiPCMye/ · https://www.youtube.com/shorts/E_6pVFgs8pg · https://www.tiktok.com/@luxestyle.ch/video/7711790249768308001 · https://www.instagram.com/reel/DgIg5ebCokG/ · https://facebook.com/reel/2423587991713335 · https://www.tiktok.com/@luxestyle.ch/video/7711832059358072097 …
- Medien nicht messbar (6): https://www.instagram.com/reel/DgGIxIMEVYf/ (Messung gescheitert: kein Bild-/Videostrom lesbar) · https://www.youtube.com/shorts/TTZYshF_rew (Download gescheitert) · https://www.instagram.com/p/DgNf7UVCNjN/ (Messung gescheitert: kein Bild-/Videostrom lesbar) · https://www.instagram.com/p/DgSpF06DTWY/ (Messung gescheitert: kein Bild-/Videostrom lesbar) · https://www.youtube.com/shorts/cUewMmy14t4 (Download gescheitert) · https://facebook.com/reel/1167103722889073 (Download gescheitert)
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
