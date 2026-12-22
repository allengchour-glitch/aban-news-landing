# Social-Qualität — Stand 2026-12-22 00:01 UTC

Erzeugt von `automation/social_qualitaet_wache.mjs` — **nur lesend**: kein Post, keine Caption, kein Profil und keine Planung wurde geändert. Jede Aktion unten ist ein **Vorschlag**.

## Gelesen

- Instagram: 100 Beiträge (letzte 100, mit Aufrufen/Reichweite aus Insights)
- Facebook: 99 Seitenbeiträge + 0 Reels ohne Seitenbeitrag (letzte 60 Tage; Profil-/Titelbildwechsel ausgenommen)
- Metricool-Planer: 474 Einträge (−30/+7 Tage) · Pinterest-Analyse: 87 Pins
- Geprüft: 760 Beiträge, 1110 Medien (ffprobe/ebur128/Tesseract)
- Shopify live: Gratisversand CH ab CHF 50 Warenkorb nach Rabatt (öffentliche Aussage «ab CHF 50» ist damit gedeckt) · Standard CHF 4.9 · Kanarienvogel Suche: ok (sku: und title: liefern 0 für Unsinn)

## Zusammenfassung

**199 Fehler · 179 Warnungen · 256 Hinweise** — Fehler/Warnungen in 331 von 760 Beiträgen.

Vorgeschlagene Aktionen (nichts davon ausgeführt):

- Facebook: 54 × Caption korrigieren · 56 × löschen/neu posten — beides per API möglich, sobald freigegeben [Q1]
- Instagram: 53 × Caption in der App korrigieren (API kann es nicht [Q2]) · 79 × löschen/neu posten (nur App/PC oder Facebook-User-Token [Q2])
- TikTok/YouTube/Pinterest: 89 × in der jeweiligen App (Metricool löscht nur Geplantes [Q3])
- Schutzregel: 0 Beiträge über 500 Aufrufe → nie löschen, nur Caption

| Klasse | Instagram | Facebook | Pinterest | TikTok | YouTube | Summe |
|---|---:|---:|---:|---:|---:|---:|
| CODE | 8 | 8 | 3 | 4 | · | 23 |
| DIREKTLINK | · | · | 87 | · | · | 87 |
| DOPPEL | 64 | 43 | · | · | · | 107 |
| ENGLISCH | 1 | · | · | · | · | 1 |
| FORMAT | 42 | 28 | 66 | 23 | · | 159 |
| PREIS | 48 | 40 | 19 | 27 | 19 | 153 |
| PRODUKT | 8 | 4 | 6 | 3 | · | 21 |
| TEXT | 17 | 17 | · | · | · | 34 |
| TON | 9 | 13 | · | 3 | 3 | 28 |
| VERSAND | 1 | 18 | 2 | · | · | 21 |

Produkt zugeordnet: 512 von 760 Beiträgen (Titel 113, Link 375, Ledger 24).

Dazu: 85 Facebook-Beiträge ohne Direktlink (Liste unten) · 77 Beiträge mit Preis, aber ohne sichere Produktzuordnung · 0 Beiträge mit nicht messbaren Medien.

## Befunde (Fehler zuerst, dann nach Aufrufen; Hinweise stehen gesammelt weiter unten)

### FEHLER · Instagram reel · 2026-12-13 19:09 UTC · 1171 Aufrufe
- Post: https://www.instagram.com/reel/Dg5mJSETff8/
- Text: «Wimpern 👀 «Wimpern mit Magnet-Technologie, wiederverwendbar» — Für einen natürlichen Look am Morgen ohne Extra-Produkte im Badezimmer. CHF…»
- Produkt: Wimpern mit Magnet-Technologie, wiederverwendbar (ACTIVE, https://luxestyle.ch/products/wimpern-mit-magnet-technologie-wiederverwendba-646208, SKU CJPF128837202BY) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 19.90–20.90 («Wimpern mit Magnet-Technologie, wiederverwendbar», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Instagram reel · 2026-12-11 16:10 UTC · 863 Aufrufe
- Post: https://www.instagram.com/reel/Dg0IC2iwKrx/
- Text: «Adapter mit USB-Ladung 👀 «Infrarot-Wasserhahn-Adapter mit USB-Ladung» — Für hygienisches Händewaschen ohne direktes Berühren des Wasserhah…»
- Produkt: Infrarot-Wasserhahn-Adapter mit USB-Ladung (ACTIVE, https://luxestyle.ch/products/infrarot-wasserhahn-adapter-mit-usb-ladung-c03dad, SKU CJ-42597F24-5420-41C8-A53A-5) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 25.90, Shop CHF 28.90 («Infrarot-Wasserhahn-Adapter mit USB-Ladung», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Instagram reel · 2026-11-25 09:11 UTC · 455 Aufrufe
- Post: https://www.instagram.com/reel/DgKLDwFhH2H/
- Text: «Dreifach-Ladegerät 👀 «Dreifach-Ladegerät» — Das Dreifach-Ladegerät ist ein vielseitiges Zubehör für dein Smartphone. ab CHF 14.90 · Gratis…»
- Produkt: Dreifach-Ladegerät (ACTIVE, https://luxestyle.ch/products/dreifach-ladegerat-366912, SKU CJ-CJJT160595101AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 14.90 (ab), Shop CHF 18.90–21.90 («Dreifach-Ladegerät», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Facebook reel · 2026-10-25 11:15 UTC · 293 Aufrufe
- Post: https://www.facebook.com/reel/1631976381761052/
- Text: «Charger Nachtlicht 👀 «3-in-1 Faltbares Wireless Charger Nachtlicht» — Dieses multifunktionale Gadget ist Ladestation, Handyhalter und Lese…»
- Produkt: 3-in-1 Faltbares Wireless Charger Nachtlicht (ACTIVE, https://luxestyle.ch/products/3-in-1-faltbares-wireless-charger-nachtlicht-265408, SKU CJ-CJCD154096301AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 17.90 (ab), Shop CHF 22.90–23.90 («3-in-1 Faltbares Wireless Charger Nachtlicht», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · TikTok video · 2026-11-23 13:00 UTC · 262 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7711336362770697505
- Text: «Eine Rose, die leuchtet. 🌹 Eine Rose im Glascover mit warmem LED-Licht, in sechs Farben wählbar. Betrieb mit AAA-Batterie (nicht enthalten…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · Facebook reel · 2026-11-24 17:40 UTC · 261 Aufrufe
- Post: https://www.facebook.com/reel/2423587991713335/ · Zwilling: https://www.instagram.com/reel/DgIg5ebCokG/
- Text: «Lenkrad-Tisch 👀 «Lenkrad-Tisch für unterwegs» — Dieser multifunktionale Lenkrad-Tisch ist dein idealer Begleiter für unterwegs. CHF 19.90 …»
- Produkt: Lenkrad-Tisch für unterwegs (ACTIVE, https://luxestyle.ch/products/lenkrad-tisch-fur-unterwegs-8f43ff, SKU CJ-CJQCNBFX00015-black) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 19.90, Shop CHF 24.90 («Lenkrad-Tisch für unterwegs», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · TikTok video · 2026-12-02 08:05 UTC · 256 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7714599354279021857
- Text: «Metall-Holzplatten-Griff 👀 «Metall-Holzplatten-Griff mit Schnellclip» — Für das schnelle Befestigen von Holz‑ oder Metallplatten im Werkst…»
- Produkt: Metall-Holzplatten-Griff mit Schnellclip (ACTIVE, https://luxestyle.ch/products/metall-holzplatten-griff-mit-schnellclip-b72717, SKU CJ-291D5EAB-AD94-4D5F-A904-9) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 33.90, Shop CHF 34.90 («Metall-Holzplatten-Griff mit Schnellclip», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-11-23 18:05 UTC · 255 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7711416333551848736
- Text: «Rock mit Pailletten rosa CHF 30.90 · Gratis Versand ab CHF 50 · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/rock-mit-pailletten-rosa-fgssc…»
- Produkt: Rock mit Pailletten rosa (ACTIVE, https://luxestyle.ch/products/rock-mit-pailletten-rosa-fgssck4741, SKU fortura-CK4741S) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 30.90, Shop CHF 32.90 («Rock mit Pailletten rosa», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-11-26 10:05 UTC · 244 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7712404450601651489
- Text: «Bondi Blue Katzenpullover für Katzen ab CHF 16.90 · Gratis Versand ab CHF 50 · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/bondi-blue-petp…»
- Produkt: Bondi Blue Katzenpullover für Katzen (ACTIVE, https://luxestyle.ch/products/bondi-blue-petpullover-fur-katzen-760576, SKU CJYD195271801AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90 (ab), Shop CHF 18.90–21.90 («Bondi Blue Katzenpullover für Katzen», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-12-09 18:05 UTC · 243 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7717353656248470817
- Text: «USB-Nachtlicht 👀 «Sprachgesteuertes USB-Nachtlicht mit Dimmfunktion» — Für den Weg ins Badezimmer oder als sanfte Orientierung bei Nacht. …»
- Produkt: Sprachgesteuertes USB-Nachtlicht mit Dimmfunktion (ACTIVE, https://luxestyle.ch/products/sprachgesteuertes-usb-nachtlicht-mit-dimmfunkt-384640, SKU CJ-1625684088470384640) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 20.90 («Sprachgesteuertes USB-Nachtlicht mit Dimmfunktion», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-12-06 21:05 UTC · 242 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7716285092598943015
- Text: «Verstellbarer Messbecher 👀 «Verstellbarer Messbecher mit Drehmechanismus» — Für das präzise Abmessen von klebrigen Zutaten wie Honig oder …»
- Produkt: Verstellbarer Messbecher mit Drehmechanismus (ACTIVE, https://luxestyle.ch/products/verstellbarer-messbecher-mit-drehmechanismus-315712, SKU CJ-1600698227555315712) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 24.90, Shop CHF 27.90 («Verstellbarer Messbecher mit Drehmechanismus», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-12-14 21:06 UTC · 241 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7719253731782479137
- Text: «Kaffeebereiter 👀 «Kaffeebereiter mit Filter und Tragetasche» — Für frisch gebrühten Kaffee oder Tee unterwegs oder im Büro. CHF 28.90 · Gr…»
- Produkt: Kaffeebereiter mit Filter und Tragetasche (ACTIVE, https://luxestyle.ch/products/kaffeebereiter-mit-filter-und-tragetasche-d67829, SKU CJJJJTCF05842-Blue-Standard) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 28.90, Shop CHF 30.90 («Kaffeebereiter mit Filter und Tragetasche», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-11-27 10:05 UTC · 237 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7712775631217364257
- Text: «Multifunktionaler Vertikal-Spiralschneider CHF 27.90 · Gratis Versand ab CHF 50 · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/multifunktio…»
- Produkt: Multifunktionaler Vertikal-Spiralschneider (ACTIVE, https://luxestyle.ch/products/multifunktionaler-vertikal-spiralschneider-58cc21, SKU CJ-D278DA96-FA77-4E57-B6A4-C) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 27.90, Shop CHF 29.90 («Multifunktionaler Vertikal-Spiralschneider», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-12-07 23:43 UTC · 236 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7716696765617032481
- Text: «Wusstest du das schon? 👀 «Weihnachtsüberraschungs-Set mit Geschenkbox» — Für die festliche Weihnachtszeit bietet das Set eine kreative Mög…»
- Produkt: Weihnachtsüberraschungs-Set mit Geschenkbox (ACTIVE, https://luxestyle.ch/products/weihnachtsuberraschungs-set-mit-geschenkbox-697984, SKU CJYD187890101AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 24.90, Shop CHF 27.90–31.90 («Weihnachtsüberraschungs-Set mit Geschenkbox», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-11-25 18:05 UTC · 236 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7712158985285029153
- Text: «Handyhalterung 👀 «Magnetische Handyhalterung fürs Auto» — Diese magnetische Handyhalterung fürs Auto bietet zuverlässigen Halt für dein Sm…»
- Produkt: Magnetische Handyhalterung fürs Auto (ACTIVE, https://luxestyle.ch/products/magnetische-handyhalterung-furs-auto-333952, SKU CJ-CJYD195670501AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 15.90 (ab), Shop CHF 19.90–41.90 («Magnetische Handyhalterung fürs Auto», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-12-05 21:05 UTC · 235 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7715913937383968033
- Text: «Gesichtsmassagegerät 👀 «Gesichtsmassagegerät mit Negativ- und Positiv-Ionen» — Für die tägliche Hautpflege zu Hause unterstützt das Gerät …»
- Produkt: Gesichtsmassagegerät mit Negativ- und Positiv-Ionen (ACTIVE, https://luxestyle.ch/products/gesichtsmassagegerat-mit-negativ-und-positiv-i-952832, SKU CJ-1384075557720952832) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 18.90 («Gesichtsmassagegerät mit Negativ- und Positiv-Ionen», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · Facebook reel · 2026-12-11 16:10 UTC · 234 Aufrufe
- Post: https://www.facebook.com/reel/1153409953978738/ · Zwilling: https://www.instagram.com/reel/Dg0IC2iwKrx/
- Text: «Adapter mit USB-Ladung 👀 «Infrarot-Wasserhahn-Adapter mit USB-Ladung» — Für hygienisches Händewaschen ohne direktes Berühren des Wasserhah…»
- Produkt: Infrarot-Wasserhahn-Adapter mit USB-Ladung (ACTIVE, https://luxestyle.ch/products/infrarot-wasserhahn-adapter-mit-usb-ladung-c03dad, SKU CJ-42597F24-5420-41C8-A53A-5) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 25.90, Shop CHF 28.90 («Infrarot-Wasserhahn-Adapter mit USB-Ladung», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · TikTok video · 2026-11-22 13:00 UTC · 229 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7710964953187994912
- Text: «Wassersäulen, die leuchten. 🎶 Der LED-Wasser-Speaker lässt farbige Fontänen sprudeln, mit zwei Lautsprechern und 3.5-mm-Anschluss. Auch in…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-12-07 07:05 UTC · 228 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7716439306276965665
- Text: «Dumpling-Former 👀 «Doppelter Dumpling-Former» — Für schnelles Formen von Dumplings und Teigtaschen zu Hause. CHF 23.90 · Gratis Versand ab…»
- Produkt: Doppelter Dumpling-Former · 460 g (ACTIVE, https://luxestyle.ch/products/doppelter-dumpling-former-460-g-486272, SKU CJ-1539489956098486272) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 23.90, Shop CHF 26.90 («Doppelter Dumpling-Former · 460 g», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-12-14 10:05 UTC · 225 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7719083839758388519
- Text: «Radtasche für Lenker mit Handyfach CHF 25.90 · Gratis Versand ab CHF 50 nach Rabatt · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/radtasch…»
- Produkt: Radtasche für Lenker mit Handyfach (ACTIVE, https://luxestyle.ch/products/radtasche-fur-lenker-mit-handyfach-7f4da0, SKU CJYDYDYD01212-5.8inch) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 25.90, Shop CHF 28.90 («Radtasche für Lenker mit Handyfach», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-11-26 21:05 UTC · 223 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7712573971178327329
- Text: «Fächer für Rave wild XL 64 cm CHF 21.90 · Gratis Versand ab CHF 50 · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/facher-fur-rave-wild-xl-6…»
- Produkt: Fächer für Rave wild XL 64 cm (ACTIVE, https://luxestyle.ch/products/facher-fur-rave-wild-xl-64-cm-fgabo18601, SKU fortura-BO18601) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 21.90, Shop CHF 25.90 («Fächer für Rave wild XL 64 cm», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-11-23 18:48 UTC · 223 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7711425315788049697
- Text: «Perücke Valentina neon orange CHF 24.90 · Gratis Versand ab CHF 50 · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/perucke-valentina-neon-or…»
- Produkt: Perücke Valentina neon orange (ACTIVE, https://luxestyle.ch/products/perucke-valentina-neon-orange-fga974975, SKU fortura-974975) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 24.90, Shop CHF 27.90 («Perücke Valentina neon orange», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-12-10 18:05 UTC · 221 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7717724573214510375
- Text: «Wein-Glashalter 👀 «Wein-Glashalter zum Aufhängen, Holz» — Für Picknicks im Freien oder gemütliche Abende auf dem Balkon hält dieses Tablet…»
- Produkt: Wein-Glashalter zum Aufhängen, Holz (ACTIVE, https://luxestyle.ch/products/wein-glashalter-zum-aufhangen-holz-151808, SKU CJ-1419961647644151808) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 36.90, Shop CHF 37.90 («Wein-Glashalter zum Aufhängen, Holz», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-12-08 12:05 UTC · 219 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7716888048058780961
- Text: «Seifenblumenstrauss 👀 «Seifenblumenstrauss» CHF 25.90 · Gratis Versand ab CHF 50 nach Rabatt · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/product…»
- Produkt: Seifenblumenstrauss – Rose im Geschenkkarton (ACTIVE, https://luxestyle.ch/products/seifenblumenstrauss-rose-im-geschenkkarton-484032, SKU CJZS113481601AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 25.90, Shop CHF 28.90 («Seifenblumenstrauss – Rose im Geschenkkarton», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-12-05 18:05 UTC · 218 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7715869009266085153
- Text: «Flanell-Bodysuit mit Kapuze für Babys ab CHF 16.90 · Gratis Versand ab CHF 50 nach Rabatt · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/fl…»
- Produkt: Flanell-Bodysuit mit Kapuze für Babys (ACTIVE, https://luxestyle.ch/products/flanell-bodysuit-mit-kapuze-fur-babys-c6d390, SKU CJ-CJWJYEYE04646-Old leopard) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90 (ab), Shop CHF 20.90–22.90 («Flanell-Bodysuit mit Kapuze für Babys», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · Facebook reel · 2026-12-17 19:15 UTC · 214 Aufrufe
- Post: https://www.facebook.com/reel/1867438931148261/
- Text: «Siliconeform für Duftkerzen DIY CHF 16.90 · Gratis Versand ab CHF 50 nach Rabatt · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/siliconefor…»
- Produkt: Siliconeform für Duftkerzen DIY (ACTIVE, https://luxestyle.ch/products/siliconeform-fur-duftkerzen-diy-317952, SKU CJSD162934501AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 17.90 («Siliconeform für Duftkerzen DIY», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · TikTok video · 2026-11-24 21:05 UTC · 209 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7711832059358072097
- Text: «Lava-Lampe mit 17 Farben 👀 «Quallen-Lava-Lampe mit 17 Farben» — Die Quallen-Lava-Lampe ist ein faszinierendes Trend-Produkt, das mit seine…»
- Produkt: Quallen-Lava-Lampe mit 17 Farben (DRAFT, nicht im Onlineshop, SKU CJ-CJJT192756902BY) — Zuordnung: Link im Text
- **FEHLER PRODUKT:** Beworbenes Produkt «Quallen-Lava-Lampe mit 17 Farben» ist DRAFT, nicht im Onlineshop (Zuordnung: Link im Text)  
  → Vorschlag: Produkt nicht kaufbar: löschen und sauber neu posten. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-12-13 18:05 UTC · 208 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7718837070541655329
- Text: «Schmetterlingsbrosche aus Kupfer CHF 16.90 · Gratis Versand ab CHF 50 nach Rabatt · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/schmetterl…»
- Produkt: Schmetterlingsbrosche aus Kupfer (ACTIVE, https://luxestyle.ch/products/schmetterlingsbrosche-aus-kupfer-6f8e38, SKU CJ-A121454A-6ECE-4A42-92FC-8) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 20.90 («Schmetterlingsbrosche aus Kupfer», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-12-10 10:05 UTC · 206 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7717599630443253025
- Text: «Karo Tote Alltag Schultertasche Herren CHF 31.90 · Gratis Versand ab CHF 50 nach Rabatt · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/karo…»
- Produkt: Karo Tote Alltag Schultertasche Herren (ACTIVE, https://luxestyle.ch/products/karo-tote-alltag-schultertasche-herren-833792, SKU CJ-1790336324092833792) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 31.90, Shop CHF 32.90 («Karo Tote Alltag Schultertasche Herren», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-12-15 10:05 UTC · 201 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7719455007732518183
- Text: «Plüsch-Tiertragetasche für kleine Haustiere CHF 23.90 · Gratis Versand ab CHF 50 nach Rabatt · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products…»
- Produkt: Plüsch-Tiertragetasche für kleine Haustiere (ACTIVE, https://luxestyle.ch/products/plusch-tiertragetasche-fur-kleine-haustiere-646400, SKU CJYD381386401AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 23.90, Shop CHF 26.90 («Plüsch-Tiertragetasche für kleine Haustiere», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · Facebook reel · 2026-11-26 18:20 UTC · 200 Aufrufe
- Post: https://www.facebook.com/reel/1108590102215564/
- Text: «Latex Maske Schweinekopf CHF 31.90 · Gratis Versand ab CHF 50 · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/latex-maske-schweinekopf-fgabo…»
- Produkt: Latex Maske Schweinekopf (ACTIVE, https://luxestyle.ch/products/latex-maske-schweinekopf-fgabo97519, SKU fortura-BO97519) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 31.90, Shop CHF 32.90 («Latex Maske Schweinekopf», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · TikTok video · 2026-12-10 07:05 UTC · 194 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7717552459257810215
- Text: «Eier-Aufbewahrungsbox 👀 «Eier-Aufbewahrungsbox mit Schublade» — Für die Küche brauchst du eine praktische Lösung, um Eier sicher und platz…»
- Produkt: Eier-Aufbewahrungsbox mit Schublade (ACTIVE, https://luxestyle.ch/products/eier-aufbewahrungsbox-mit-schublade-510272, SKU CJCF115499101AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 17.90, Shop CHF 22.90 («Eier-Aufbewahrungsbox mit Schublade», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-12-09 10:05 UTC · 192 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7717228482782072103
- Text: «Eieröffner 👀 «Eieröffner aus Edelstahl mit Eiertrenner» — Für sauberes und schnelles Öffnen von Eiern sorgt dieser Küchenhelfer mit integr…»
- Produkt: Eieröffner aus Edelstahl mit Eiertrenner (ACTIVE, https://luxestyle.ch/products/eieroffner-aus-edelstahl-mit-eiertrenner-945344, SKU CJ-1419900185189945344) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 18.90 («Eieröffner aus Edelstahl mit Eiertrenner», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · TikTok video · 2026-12-14 07:05 UTC · 186 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7719038149552524577
- Text: «Personalisierter Nagelring mit Ziersteinen CHF 16.90 · Gratis Versand ab CHF 50 nach Rabatt · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/…»
- Produkt: Personalisierter Nagelring mit Ziersteinen (DRAFT, nicht im Onlineshop, SKU CJ-CD626882-DE39-487A-8BDA-4) — Zuordnung: Link im Text
- **FEHLER PRODUKT:** Beworbenes Produkt «Personalisierter Nagelring mit Ziersteinen» ist DRAFT, nicht im Onlineshop (Zuordnung: Link im Text)  
  → Vorschlag: Produkt nicht kaufbar: löschen und sauber neu posten. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · Facebook reel · 2026-12-01 17:36 UTC · 167 Aufrufe
- Post: https://www.facebook.com/reel/1868604404277345/ · Zwilling: https://www.instagram.com/reel/Dgah9yYp20j/
- Text: «Dumpling-Maschine 👀 «Elektrische Dumpling-Maschine» — Für die schnelle Zubereitung von Teigtaschen in der eigenen Küche. CHF 33.90 · Grati…»
- Produkt: Elektrische Dumpling-Maschine (ACTIVE, https://luxestyle.ch/products/elektrische-dumpling-maschine-542976, SKU CJCF170057401AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 33.90, Shop CHF 34.90–39.90 («Elektrische Dumpling-Maschine», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Instagram reel · 2026-11-24 17:41 UTC · 151 Aufrufe
- Post: https://www.instagram.com/reel/DgIg5ebCokG/
- Text: «Lenkrad-Tisch 👀 «Lenkrad-Tisch für unterwegs» — Dieser multifunktionale Lenkrad-Tisch ist dein idealer Begleiter für unterwegs. CHF 19.90 …»
- Produkt: Lenkrad-Tisch für unterwegs (ACTIVE, https://luxestyle.ch/products/lenkrad-tisch-fur-unterwegs-8f43ff, SKU CJ-CJQCNBFX00015-black) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 19.90, Shop CHF 24.90 («Lenkrad-Tisch für unterwegs», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Instagram reel · 2026-12-05 09:38 UTC · 139 Aufrufe
- Post: https://www.instagram.com/reel/Dgj-bYLh2DH/
- Text: «Brieftasche mit Schloss 👀 «Matte PU-Leder Brieftasche mit Schloss» — Für den geordneten Transport von Dokumenten und Wertsachen. CHF 16.90…»
- Produkt: Matte PU-Leder Brieftasche mit Schloss (ACTIVE, https://luxestyle.ch/products/matte-pu-leder-brieftasche-mit-schloss-c4e1a8, SKU CJBHNSNS08802-Pink) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 17.90 («Matte PU-Leder Brieftasche mit Schloss», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Instagram reel · 2026-11-25 17:46 UTC · 137 Aufrufe
- Post: https://www.instagram.com/reel/DgLGVw1MQhp/
- Text: «Kleiner Cartoon-Dampfer 👀 «Kleiner Cartoon-Dampfer» — Dieser kleine, tragbare Dampfer ist ideal für den Einsatz zu Hause. CHF 15.90 · Grat…»
- Produkt: Kleiner Cartoon-Dampfer (ACTIVE, https://luxestyle.ch/products/kleiner-cartoon-dampfer-953088, SKU CJ-CJJT130154801AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 15.90, Shop CHF 17.90 («Kleiner Cartoon-Dampfer», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Instagram reel · 2026-11-18 09:09 UTC · 136 Aufrufe
- Post: https://www.instagram.com/reel/Df4JbXMFFpv/ · Zwilling: https://www.facebook.com/reel/1170411215638982/
- Text: «Knoblauch und Zwiebeln per Druck hacken: der Knoblauch- und Zwiebelhacker arbeitet mit einem einfachen Druckmechanismus. Er zerkleinert Zwi…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Instagram reel · 2026-11-17 19:07 UTC · 136 Aufrufe
- Post: https://www.instagram.com/reel/Df2pCebjIRK/ · Zwilling: https://www.facebook.com/reel/1810576186820157/
- Text: «Zucchini wird zu Spiralen. 🥒 Der 3-in-1 Gemüsehobel hobelt, schneidet und zerkleinert, mit Saugfuss für mehr Stabilität und drei Edelstahl…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Facebook reel · 2026-11-25 09:08 UTC · 133 Aufrufe
- Post: https://www.facebook.com/reel/1046219018530122/ · Zwilling: https://www.instagram.com/reel/DgKLDwFhH2H/
- Text: «Dreifach-Ladegerät 👀 «Dreifach-Ladegerät» — Das Dreifach-Ladegerät ist ein vielseitiges Zubehör für dein Smartphone. ab CHF 14.90 · Gratis…»
- Produkt: Dreifach-Ladegerät (ACTIVE, https://luxestyle.ch/products/dreifach-ladegerat-366912, SKU CJ-CJJT160595101AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 14.90 (ab), Shop CHF 18.90–21.90 («Dreifach-Ladegerät», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Instagram reel · 2026-12-01 17:36 UTC · 132 Aufrufe
- Post: https://www.instagram.com/reel/Dgah9yYp20j/
- Text: «Dumpling-Maschine 👀 «Elektrische Dumpling-Maschine» — Für die schnelle Zubereitung von Teigtaschen in der eigenen Küche. CHF 33.90 · Grati…»
- Produkt: Elektrische Dumpling-Maschine (ACTIVE, https://luxestyle.ch/products/elektrische-dumpling-maschine-542976, SKU CJCF170057401AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 33.90, Shop CHF 34.90–39.90 («Elektrische Dumpling-Maschine», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Instagram reel · 2026-12-12 09:19 UTC · 126 Aufrufe
- Post: https://www.instagram.com/reel/Dg19vwhzElZ/
- Text: «Projektor-Nachtlampe 👀 «Projektor-Nachtlampe für Kinderzimmer, USB-aufladbar, 12 Folien» — Für ruhige Schlafenszeiten im Kinderzimmer sorg…»
- Produkt: Projektor-Nachtlampe für Kinderzimmer, USB-aufladbar, 12 Folien (ACTIVE, https://luxestyle.ch/products/projektor-nachtlampe-fur-kinderzimmer-usb-aufl-804480, SKU CJ-1512084357622804480) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 37.90, Shop CHF 38.90 («Projektor-Nachtlampe für Kinderzimmer, USB-aufladbar, 12 Fo…», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Instagram reel · 2026-12-06 07:06 UTC · 121 Aufrufe
- Post: https://www.instagram.com/reel/DgmRydShU_S/
- Text: «Schulterstützkissen 👀 «Schulterstützkissen für schwangere Frauen» — Es hat eine einheitliche Grösse und ist abnehmbar sowie waschbar. CHF …»
- Produkt: Schulterstützkissen für schwangere Frauen (ACTIVE, https://luxestyle.ch/products/schulterstutzkissen-fur-schwangere-frauen-487232, SKU CJZT110039201AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 25.90, Shop CHF 28.90 («Schulterstützkissen für schwangere Frauen», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Facebook reel · 2026-12-15 20:37 UTC · 97 Aufrufe
- Post: https://www.facebook.com/reel/2057066611648015/ · Zwilling: https://www.instagram.com/reel/Dg-5389wKIM/
- Text: «Vielseitiger Wärmeschal 👀 «Vielseitiger Wärmeschal 190 × 70 cm» — Für kühle Abende hält der Schal dich warm. CHF 16.90 · Gratis Versand ab…»
- Produkt: Vielseitiger Wärmeschal 190 × 70 cm (ACTIVE, https://luxestyle.ch/products/vielseitiger-warmeschal-190-70-cm-610880, SKU CJ-1723221132863610880) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 18.90 («Vielseitiger Wärmeschal 190 × 70 cm», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Facebook reel · 2026-12-12 09:18 UTC · 62 Aufrufe
- Post: https://www.facebook.com/reel/1946600169839446/ · Zwilling: https://www.instagram.com/reel/Dg19vwhzElZ/
- Text: «Projektor-Nachtlampe 👀 «Projektor-Nachtlampe für Kinderzimmer, USB-aufladbar, 12 Folien» — Für ruhige Schlafenszeiten im Kinderzimmer sorg…»
- Produkt: Projektor-Nachtlampe für Kinderzimmer, USB-aufladbar, 12 Folien (ACTIVE, https://luxestyle.ch/products/projektor-nachtlampe-fur-kinderzimmer-usb-aufl-804480, SKU CJ-1512084357622804480) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 37.90, Shop CHF 38.90 («Projektor-Nachtlampe für Kinderzimmer, USB-aufladbar, 12 Fo…», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Facebook reel · 2026-11-16 18:07 UTC · 58 Aufrufe
- Post: https://www.facebook.com/reel/1130119220008240/
- Text: «Licht im Detail. Entdecke den Sternenlicht-Projektor und prüfe die gewünschte Ausführung auf der Produktseite: https://luxestyle.ch/product…»
- Produkt: Sternenlicht-Projektor für Schlafzimmer (ACTIVE, https://luxestyle.ch/products/sternenlicht-projektor-fur-schlafzimmer-732544, SKU CJSN139239101AZ) — Zuordnung: Link im Text
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · TikTok video · 2026-12-18 06:05 UTC · 57 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7720505519647051041
- Text: «Osterkranz 👀 «Osterkranz mit Eiern 36 × 36 cm» — Für die Frühlingsdekoration an deiner Haustür oder im Wohnbereich nutzt du diese künstlic…»
- Produkt: Osterkranz mit Eiern 36 × 36 cm (ACTIVE, https://luxestyle.ch/products/osterkranz-mit-eiern-36-36-cm-429376, SKU CJ-1482283232115429376) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 19.90, Shop CHF 23.90 («Osterkranz mit Eiern 36 × 36 cm», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · Instagram karussell · 2026-11-25 12:50 UTC · 54 Aufrufe
- Post: https://www.instagram.com/p/DgKkbdmjSN9/
- Text: «Nahtloser Body Shaper mit Rundhals und Bauchkontrolle · CHF 28.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, …»
- Produkt: Nahtloser Body Shaper mit Rundhals und Bauchkontrolle (DRAFT, nicht im Onlineshop, SKU CJ-CJLS280080701AZ) — Zuordnung: erste Zeile
- **FEHLER PRODUKT:** Beworbenes Produkt «Nahtloser Body Shaper mit Rundhals und Bauchkontrolle» ist DRAFT, nicht im Onlineshop (Zuordnung: erste Zeile)  
  → Vorschlag: Produkt nicht kaufbar: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Instagram karussell · 2026-11-13 11:16 UTC · 54 Aufrufe
- Post: https://www.instagram.com/p/DfrgKNZiF-m/ · Zwilling: https://www.facebook.com/122102579637350792/posts/122152968393350792
- Text: «Ein Plüschtier für Kinder ab 3 Jahren? 🐧 Der Plüsch Kaiserpinguin ist 26 cm gross und ab 3 Jahren empfohlen – nicht geeignet für Kinder un…»
- Produkt: Plüsch Kaiserpinguin 26 cm (ACTIVE, https://luxestyle.ch/products/plusch-kaiserpinguin-26-cm-fga17842, SKU fortura-17842) — Zuordnung: erste Zeile
- (+ 2 Hinweise, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 30.90, Shop CHF 32.90 («Plüsch Kaiserpinguin 26 cm», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Instagram reel · 2026-12-15 09:11 UTC · 52 Aufrufe
- Post: https://www.instagram.com/reel/Dg9q6FfOTSB/
- Text: «Behandlungsinstrument 👀 «Rotierendes Puls-Behandlungsinstrument mit Farblicht» — Für gezielte Gesichtspflege mit Massage und Farblicht. CH…»
- Produkt: Rotierendes Puls-Behandlungsinstrument mit Farblicht (ACTIVE, https://luxestyle.ch/products/rotierendes-puls-behandlungsinstrument-mit-far-707264, SKU CJMB199691601AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 35.90, Shop CHF 36.90 («Rotierendes Puls-Behandlungsinstrument mit Farblicht», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Facebook reel · 2026-11-25 17:46 UTC · 49 Aufrufe
- Post: https://www.facebook.com/reel/3315392165333852/ · Zwilling: https://www.instagram.com/reel/DgLGVw1MQhp/
- Text: «Kleiner Cartoon-Dampfer 👀 «Kleiner Cartoon-Dampfer» — Dieser kleine, tragbare Dampfer ist ideal für den Einsatz zu Hause. CHF 15.90 · Grat…»
- Produkt: Kleiner Cartoon-Dampfer (ACTIVE, https://luxestyle.ch/products/kleiner-cartoon-dampfer-953088, SKU CJ-CJJT130154801AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 15.90, Shop CHF 17.90 («Kleiner Cartoon-Dampfer», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Pinterest pin · 2026-12-05 04:55 UTC · 44 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645587341238/
- Text: «Leopard Jumpsuit 👀 «Nahtloser Leopard Jumpsuit für Yoga & Fitness» — Dieser nahtlose Einteiler im Leoparden-Look ist ideal für dein Traini…»
- Produkt: Nahtloser Leopard Jumpsuit für Yoga & Fitness (DRAFT, nicht im Onlineshop, SKU CJ-CJLT296705101AZ) — Zuordnung: Link im Text
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PRODUKT:** Beworbenes Produkt «Nahtloser Leopard Jumpsuit für Yoga & Fitness» ist DRAFT, nicht im Onlineshop (Zuordnung: Link im Text)  
  → Vorschlag: Produkt nicht kaufbar: löschen und sauber neu posten. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### FEHLER · Instagram karussell · 2026-11-28 14:25 UTC · 34 Aufrufe
- Post: https://www.instagram.com/p/DgSduDtiP7B/
- Text: «Herren Kunstfellmantel mit Leopardenmuster · CHF 37.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür ehrli…»
- Produkt: Herren Kunstfellmantel mit Leopardenmuster (ACTIVE, https://luxestyle.ch/products/herren-kunstfellmantel-mit-leopardenmuster-614000, SKU CJ-CJYD295141901AZ) — Zuordnung: erste Zeile
- **FEHLER PREIS:** Lockpreis: Caption CHF 37.90, Shop CHF 38.90–41.90 («Herren Kunstfellmantel mit Leopardenmuster», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Instagram reel · 2026-12-15 20:38 UTC · 28 Aufrufe
- Post: https://www.instagram.com/reel/Dg-5389wKIM/
- Text: «Vielseitiger Wärmeschal 👀 «Vielseitiger Wärmeschal 190 × 70 cm» — Für kühle Abende hält der Schal dich warm. CHF 16.90 · Gratis Versand ab…»
- Produkt: Vielseitiger Wärmeschal 190 × 70 cm (ACTIVE, https://luxestyle.ch/products/vielseitiger-warmeschal-190-70-cm-610880, SKU CJ-1723221132863610880) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 18.90 («Vielseitiger Wärmeschal 190 × 70 cm», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Instagram karussell · 2026-12-02 21:38 UTC · 27 Aufrufe
- Post: https://www.instagram.com/p/DgdiYBFFXMF/
- Text: «Gusseisen Teekessel „Diamond“ 1000ml · CHF 46.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür ehrlich ang…»
- Produkt: Gusseisen Teekessel „Diamond“ 1000ml (ACTIVE, https://luxestyle.ch/products/gusseisen-teekessel-diamond-1000ml-622400, SKU CJYD234443201AZ) — Zuordnung: erste Zeile
- **FEHLER PREIS:** Lockpreis: Caption CHF 46.90, Shop CHF 47.90 («Gusseisen Teekessel „Diamond“ 1000ml», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Instagram reel · 2026-11-14 14:06 UTC · 27 Aufrufe
- Post: https://www.instagram.com/reel/DfuYIc7gPGV/ · Zwilling: https://www.facebook.com/reel/2152756682106461/
- Text: «Wichtelgeschenk für sie gesucht? 🎁 Geflochtenes Leder in Schwarz, Blau oder Braun mit Hufeisen-Schnalle aus Edelstahl, Länge 20 oder 22 cm…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Instagram karussell · 2026-12-01 15:34 UTC · 25 Aufrufe
- Post: https://www.instagram.com/p/DgaT_P-CGQ3/
- Text: «Eleganter Kerzenhalter Gold-Marmor · CHF 87.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür ehrlich anges…»
- Produkt: Eleganter Kerzenhalter Gold-Marmor (ACTIVE, https://luxestyle.ch/products/eleganter-kerzenhalter-gold-marmor-638400, SKU CJ-2602141219251638400) — Zuordnung: erste Zeile
- **FEHLER PREIS:** Lockpreis: Caption CHF 87.90, Shop CHF 89.90 («Eleganter Kerzenhalter Gold-Marmor», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Instagram reel · 2026-12-18 05:06 UTC · 22 Aufrufe
- Post: https://www.instagram.com/reel/DhE9naaBG6z/
- Text: «Wandleuchte 👀 «Wandleuchte mit Farbwechsel» — Für stimmungsvolles Licht an Wänden und Fassaden setzt du diese Leuchte gezielt in Innenräum…»
- Produkt: Wandleuchte mit Farbwechsel (ACTIVE, https://luxestyle.ch/products/wandleuchte-mit-farbwechsel-644544, SKU CJ-1713016648929644544) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 27.90, Shop CHF 29.90 («Wandleuchte mit Farbwechsel», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Facebook reel · 2026-12-05 09:37 UTC · 22 Aufrufe
- Post: https://www.facebook.com/reel/1173111368601599/ · Zwilling: https://www.instagram.com/reel/Dgj-bYLh2DH/
- Text: «Brieftasche mit Schloss 👀 «Matte PU-Leder Brieftasche mit Schloss» — Für den geordneten Transport von Dokumenten und Wertsachen. CHF 16.90…»
- Produkt: Matte PU-Leder Brieftasche mit Schloss (ACTIVE, https://luxestyle.ch/products/matte-pu-leder-brieftasche-mit-schloss-c4e1a8, SKU CJBHNSNS08802-Pink) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 17.90 («Matte PU-Leder Brieftasche mit Schloss», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Instagram bild · 2026-11-28 20:28 UTC · 22 Aufrufe
- Post: https://www.instagram.com/p/DgTHJ9yCCRT/
- Text: «Kinder-Winterschneeschuhe mit weicher Sohle · CHF 35.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür ehrl…»
- Produkt: Kinder-Winterschneeschuhe mit weicher Sohle (ACTIVE, https://luxestyle.ch/products/kinder-winterschneeschuhe-mit-weicher-sohle-615400, SKU CJ-CJYD331829004DW) — Zuordnung: erste Zeile
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 35.90, Shop CHF 36.90–38.90 («Kinder-Winterschneeschuhe mit weicher Sohle», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Instagram bild · 2026-11-24 22:08 UTC · 22 Aufrufe
- Post: https://www.instagram.com/p/DgI_hZMiihx/
- Text: «🍂 Herbst-Favorit Lässiger Kapuzenpullover für Damen · CHF 24.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, d…»
- Produkt: Lässiger Kapuzenpullover für Damen (ACTIVE, https://luxestyle.ch/products/lassiger-kapuzenpullover-fur-damen-612700, SKU CJ-CJWY276566601AZ) — Zuordnung: erste Zeile
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 24.90, Shop CHF 30.90 («Lässiger Kapuzenpullover für Damen», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-24 21:31 UTC gepostet: (geplant, Metricool 440859498)  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Instagram bild · 2026-11-30 18:51 UTC · 21 Aufrufe
- Post: https://www.instagram.com/p/DgYFqb5lZPx/
- Text: «Minimalistische Tischlampe mit Stoffabdeckung · CHF 171.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür e…»
- Produkt: Minimalistische Tischlampe mit Stoffabdeckung (DRAFT, nicht im Onlineshop, SKU CJSN149596202BY) — Zuordnung: erste Zeile
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PRODUKT:** Beworbenes Produkt «Minimalistische Tischlampe mit Stoffabdeckung» ist DRAFT, nicht im Onlineshop (Zuordnung: erste Zeile)  
  → Vorschlag: Produkt nicht kaufbar: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Instagram karussell · 2026-11-14 10:03 UTC · 20 Aufrufe
- Post: https://www.instagram.com/p/Dft8g1YjeOX/ · Zwilling: https://www.facebook.com/122102579637350792/posts/122153165379350792
- Text: «Wichtelgeschenk für ein Kind ab 4 Jahren gesucht? 🎁 Radfahrer mit Rennrad und Helm, Gliedmassen und Kopf sind beweglich, die Hände greifen…»
- Produkt: bworld Rennrad mit Radfahrer (ACTIVE, https://luxestyle.ch/products/bworld-rennrad-mit-radfahrer-fga063110, SKU fortura-063110) — Zuordnung: erste Zeile
- **FEHLER PREIS:** Lockpreis: Caption CHF 25.90, Shop CHF 28.90 («bworld Rennrad mit Radfahrer», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]
- **WARNUNG FORMAT:** Bild 424×484 — Breite unter 1080 (Medium 1/2)  
  → Vorschlag: unscharf: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]
- **WARNUNG FORMAT:** Bild 408×467 — Breite unter 1080 (Medium 2/2)  
  → Vorschlag: unscharf: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Instagram bild · 2026-12-01 16:33 UTC · 16 Aufrufe
- Post: https://www.instagram.com/p/DgaarpGiAVj/
- Text: «Transparente Acryl-Tischlampe mit Touch-Steuerung · CHF 37.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafü…»
- Produkt: Transparente Acryl-Tischlampe mit Touch-Steuerung (ACTIVE, https://luxestyle.ch/products/transparente-acryl-tischlampe-mit-touch-steuer-215104, SKU CJSN113047001AZ) — Zuordnung: erste Zeile
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 37.90, Shop CHF 38.90–39.90 («Transparente Acryl-Tischlampe mit Touch-Steuerung», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · TikTok video · 2026-11-24 18:24 UTC · 16 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7711790249768308001
- Text: «LED Nachtlicht 👀 «Ocean Wave Projektor LED Nachtlicht» — Tauche dein Zuhause in eine entspannende Unterwasserwelt mit dem Ocean Wave Proje…»
- Produkt: Ocean Wave Projektor LED Nachtlicht (ACTIVE, https://luxestyle.ch/products/ocean-wave-projektor-led-nachtlicht-33b26c, SKU CJ-CJJZLELE00014-Black upgra) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 19.90, Shop CHF 27.90–28.90 («Ocean Wave Projektor LED Nachtlicht», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · Instagram reel · 2026-11-16 18:09 UTC · 16 Aufrufe
- Post: https://www.instagram.com/reel/Dfz9umbEZMH/
- Text: «Licht im Detail. Entdecke den Sternenlicht-Projektor und prüfe die gewünschte Ausführung über den Link im Profil.»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Facebook reel · 2026-12-18 05:05 UTC · 15 Aufrufe
- Post: https://www.facebook.com/reel/29573170618992186/ · Zwilling: https://www.instagram.com/reel/DhE9naaBG6z/
- Text: «Wandleuchte 👀 «Wandleuchte mit Farbwechsel» — Für stimmungsvolles Licht an Wänden und Fassaden setzt du diese Leuchte gezielt in Innenräum…»
- Produkt: Wandleuchte mit Farbwechsel (ACTIVE, https://luxestyle.ch/products/wandleuchte-mit-farbwechsel-644544, SKU CJ-1713016648929644544) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 27.90, Shop CHF 29.90 («Wandleuchte mit Farbwechsel», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Instagram reel · 2026-11-23 19:31 UTC · 15 Aufrufe
- Post: https://www.instagram.com/reel/DgGIxIMEVYf/
- Text: «Eine Rose, die leuchtet. 🌹 Eine Rose im Glascover mit warmem LED-Licht, in sechs Farben wählbar. Betrieb mit AAA-Batterie (nicht enthalten…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · TikTok video · 2026-11-24 18:05 UTC · 14 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7711787381690518823
- Text: «LED Sensor-Lichtleiste 👀 «LED Sensor-Lichtleiste» — Diese LED Sensor-Lichtleiste ist ein vielseitiges Trend-Produkt, das für seine praktis…»
- Produkt: LED Sensor-Lichtleiste (DRAFT, nicht im Onlineshop, SKU CJ-CJJZLELE00235-Cold light ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 14.90 (ab), Shop CHF 15.90–88.90 («LED Sensor-Lichtleiste», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]
- **FEHLER PRODUKT:** Beworbenes Produkt «LED Sensor-Lichtleiste» ist DRAFT, nicht im Onlineshop (Zuordnung: Link im Text)  
  → Vorschlag: Produkt nicht kaufbar: löschen und sauber neu posten. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · Facebook reel · 2026-12-13 19:09 UTC · 13 Aufrufe
- Post: https://www.facebook.com/reel/1241660731758020/ · Zwilling: https://www.instagram.com/reel/Dg5mJSETff8/
- Text: «Wimpern 👀 «Wimpern mit Magnet-Technologie, wiederverwendbar» — Für einen natürlichen Look am Morgen ohne Extra-Produkte im Badezimmer. CHF…»
- Produkt: Wimpern mit Magnet-Technologie, wiederverwendbar (ACTIVE, https://luxestyle.ch/products/wimpern-mit-magnet-technologie-wiederverwendba-646208, SKU CJPF128837202BY) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 19.90–20.90 («Wimpern mit Magnet-Technologie, wiederverwendbar», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Instagram reel · 2026-12-03 17:14 UTC · 13 Aufrufe
- Post: https://www.instagram.com/reel/DgfpCrchlJQ/
- Text: «Verstellbares Armband 👀 «Verstellbares Armband mit Süsswasserperlen» — Für den Alltag, wenn du dein Outfit dezent akzentuieren möchtest, i…»
- Produkt: Verstellbares Armband mit hellen Perlen (ACTIVE, https://luxestyle.ch/products/verstellbares-armband-mit-susswasserperlen-375488, SKU CJSL119079801AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 18.90–23.90 («Verstellbares Armband mit hellen Perlen», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Instagram reel · 2026-11-24 19:31 UTC · 13 Aufrufe
- Post: https://www.instagram.com/reel/DgItj4-EyCB/
- Text: «Funkelnd, leicht und zeitlos. ✨ Das Tennisarmband mit dekorativem Besatz gibt es in Weiss oder Gold und in vier Grössen. Shop: luxestyle.ch…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · TikTok video · 2026-11-24 13:00 UTC · 13 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7711707348577815841
- Text: «Funkelnd, leicht und zeitlos. ✨ Das Tennisarmband mit dekorativem Besatz gibt es in Weiss oder Gold und in vier Grössen. Shop: luxestyle.ch…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

### FEHLER · Facebook reel · 2026-11-14 14:03 UTC · 13 Aufrufe
- Post: https://www.facebook.com/reel/2152756682106461/ · Zwilling: https://www.instagram.com/reel/DfuYIc7gPGV/
- Text: «Wichtelgeschenk für sie gesucht? 🎁 Geflochtenes Leder in Schwarz, Blau oder Braun mit Hufeisen-Schnalle aus Edelstahl, Länge 20 oder 22 cm…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Facebook reel · 2026-12-15 09:08 UTC · 10 Aufrufe
- Post: https://www.facebook.com/reel/2698838210534111/ · Zwilling: https://www.instagram.com/reel/Dg9q6FfOTSB/
- Text: «Behandlungsinstrument 👀 «Rotierendes Puls-Behandlungsinstrument mit Farblicht» — Für gezielte Gesichtspflege mit Massage und Farblicht. CH…»
- Produkt: Rotierendes Puls-Behandlungsinstrument mit Farblicht (ACTIVE, https://luxestyle.ch/products/rotierendes-puls-behandlungsinstrument-mit-far-707264, SKU CJMB199691601AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 35.90, Shop CHF 36.90 («Rotierendes Puls-Behandlungsinstrument mit Farblicht», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Facebook reel · 2026-11-17 19:04 UTC · 10 Aufrufe
- Post: https://www.facebook.com/reel/1810576186820157/ · Zwilling: https://www.instagram.com/reel/Df2pCebjIRK/
- Text: «Zucchini wird zu Spiralen. 🥒 Der 3-in-1 Gemüsehobel hobelt, schneidet und zerkleinert, mit Saugfuss für mehr Stabilität und drei Edelstahl…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Pinterest pin · 2026-12-02 05:06 UTC · 8 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645587117193/
- Text: «Dumpling-Maschine 👀 «Elektrische Dumpling-Maschine» — Für die schnelle Zubereitung von Teigtaschen in der eigenen Küche. CHF 33.90 · Grati…»
- Produkt: Elektrische Dumpling-Maschine (ACTIVE, https://luxestyle.ch/products/elektrische-dumpling-maschine-542976, SKU CJCF170057401AZ) — Zuordnung: Link im Text
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 33.90, Shop CHF 34.90–39.90 («Elektrische Dumpling-Maschine», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### FEHLER · Facebook album · 2026-11-13 11:15 UTC · 8 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122152968393350792 · Zwilling: https://www.instagram.com/p/DfrgKNZiF-m/
- Text: «Ein Plüschtier für Kinder ab 3 Jahren? 🐧 Der Plüsch Kaiserpinguin ist 26 cm gross und ab 3 Jahren empfohlen – nicht geeignet für Kinder un…»
- Produkt: Plüsch Kaiserpinguin 26 cm (ACTIVE, https://luxestyle.ch/products/plusch-kaiserpinguin-26-cm-fga17842, SKU fortura-17842) — Zuordnung: erste Zeile
- (+ 2 Hinweise, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 30.90, Shop CHF 32.90 («Plüsch Kaiserpinguin 26 cm», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Facebook reel · 2026-11-18 09:06 UTC · 6 Aufrufe
- Post: https://www.facebook.com/reel/1170411215638982/ · Zwilling: https://www.instagram.com/reel/Df4JbXMFFpv/
- Text: «Knoblauch und Zwiebeln per Druck hacken: der Knoblauch- und Zwiebelhacker arbeitet mit einem einfachen Druckmechanismus. Er zerkleinert Zwi…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Pinterest pin · 2026-12-06 05:00 UTC · 5 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645587428910/
- Text: «Brieftasche mit Schloss 👀 «Matte PU-Leder Brieftasche mit Schloss» — Für den geordneten Transport von Dokumenten und Wertsachen. CHF 16.90…»
- Produkt: Matte PU-Leder Brieftasche mit Schloss (ACTIVE, https://luxestyle.ch/products/matte-pu-leder-brieftasche-mit-schloss-c4e1a8, SKU CJBHNSNS08802-Pink) — Zuordnung: Link im Text
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 17.90 («Matte PU-Leder Brieftasche mit Schloss», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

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
- Post: https://www.facebook.com/reel/1127606873213670/
- Text: «Wasser, das zu schweben scheint. 💧 Beim Anti-Gravitations-Duftbefeuchter scheinen die Tropfen langsam nach oben zu fliessen, dazu befeucht…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-05 17:11 UTC gepostet: https://www.facebook.com/reel/1651496333243305/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Facebook album · 2026-11-08 10:02 UTC · 4 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122151902703350792
- Text: «Wichteln in Sicht und noch kein Geschenk für sie? 🎁 Ein Hochlandrind als Plüschtier, 25 cm gross – ein spezielles Kuscheltier, wer hat das…»
- Produkt: Plüsch Hochlandrind (ACTIVE, https://luxestyle.ch/products/plusch-hochlandrind-fga59641, SKU fortura-59641) — Zuordnung: erste Zeile
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 35.90, Shop CHF 36.90 («Plüsch Hochlandrind», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Facebook album · 2026-11-06 17:09 UTC · 4 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122151516747350792
- Text: «Noch ein Wichtelgeschenk für ein Kind ab 3 gesucht? 🏗️ Der Baggerarm ist voll funktionsfähig, der Aufsatz schwenkt um 360° und das Räumsch…»
- Produkt: JCB Mikrobagger 8010 CTS (ACTIVE, https://luxestyle.ch/products/jcb-mikrobagger-8010-cts-fga062003, SKU fortura-062003) — Zuordnung: erste Zeile
- **FEHLER PREIS:** Lockpreis: Caption CHF 26.90, Shop CHF 29.90 («JCB Mikrobagger 8010 CTS», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Pinterest pin · 2026-12-12 04:58 UTC · 3 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645587899750/
- Text: «Adapter mit USB-Ladung 👀 «Infrarot-Wasserhahn-Adapter mit USB-Ladung» — Für hygienisches Händewaschen ohne direktes Berühren des Wasserhah…»
- Produkt: Infrarot-Wasserhahn-Adapter mit USB-Ladung (ACTIVE, https://luxestyle.ch/products/infrarot-wasserhahn-adapter-mit-usb-ladung-c03dad, SKU CJ-42597F24-5420-41C8-A53A-5) — Zuordnung: Link im Text
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 25.90, Shop CHF 28.90 («Infrarot-Wasserhahn-Adapter mit USB-Ladung», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### FEHLER · Pinterest pin · 2026-11-25 04:47 UTC · 3 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645586563142/
- Text: «🍂 Herbst-Favorit Lässiger Kapuzenpullover für Damen · CHF 24.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, d…»
- Produkt: Lässiger Kapuzenpullover für Damen (ACTIVE, https://luxestyle.ch/products/lassiger-kapuzenpullover-fur-damen-612700, SKU CJ-CJWY276566601AZ) — Zuordnung: erste Zeile
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 24.90, Shop CHF 30.90 («Lässiger Kapuzenpullover für Damen», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### FEHLER · Pinterest pin · 2026-12-13 05:02 UTC · 2 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645587985438/
- Text: «Projektor-Nachtlampe 👀 «Projektor-Nachtlampe für Kinderzimmer, USB-aufladbar, 12 Folien» — Für ruhige Schlafenszeiten im Kinderzimmer sorg…»
- Produkt: Projektor-Nachtlampe für Kinderzimmer, USB-aufladbar, 12 Folien (ACTIVE, https://luxestyle.ch/products/projektor-nachtlampe-fur-kinderzimmer-usb-aufl-804480, SKU CJ-1512084357622804480) — Zuordnung: Link im Text
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 37.90, Shop CHF 38.90 («Projektor-Nachtlampe für Kinderzimmer, USB-aufladbar, 12 Fo…», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### FEHLER · Pinterest pin · 2026-12-03 04:47 UTC · 2 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645587189838/
- Text: «Gusseisen Teekessel „Diamond“ 1000ml · CHF 46.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür ehrlich ang…»
- Produkt: Gusseisen Teekessel „Diamond“ 1000ml (ACTIVE, https://luxestyle.ch/products/gusseisen-teekessel-diamond-1000ml-622400, SKU CJYD234443201AZ) — Zuordnung: erste Zeile
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 46.90, Shop CHF 47.90 («Gusseisen Teekessel „Diamond“ 1000ml», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### FEHLER · Pinterest pin · 2026-11-29 04:46 UTC · 2 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645586881921/
- Text: «Kinder-Winterschneeschuhe mit weicher Sohle · CHF 35.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür ehrl…»
- Produkt: Kinder-Winterschneeschuhe mit weicher Sohle (ACTIVE, https://luxestyle.ch/products/kinder-winterschneeschuhe-mit-weicher-sohle-615400, SKU CJ-CJYD331829004DW) — Zuordnung: erste Zeile
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 35.90, Shop CHF 36.90–38.90 («Kinder-Winterschneeschuhe mit weicher Sohle», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### FEHLER · Pinterest pin · 2026-11-26 05:17 UTC · 2 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645586639385/
- Text: «Dreifach-Ladegerät 👀 «Dreifach-Ladegerät» — Das Dreifach-Ladegerät ist ein vielseitiges Zubehör für dein Smartphone. ab CHF 14.90 · Gratis…»
- Produkt: Dreifach-Ladegerät (ACTIVE, https://luxestyle.ch/products/dreifach-ladegerat-366912, SKU CJ-CJJT160595101AZ) — Zuordnung: Link im Text
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 14.90 (ab), Shop CHF 18.90–21.90 («Dreifach-Ladegerät», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### FEHLER · Facebook reel · 2026-11-22 19:31 UTC · 2 Aufrufe
- Post: https://www.facebook.com/reel/1159321203228440/ · Zwilling: https://www.instagram.com/reel/DgDj-JsDr5m/
- Text: «Wassersäulen, die leuchten. 🎶 Der LED-Wasser-Speaker lässt farbige Fontänen sprudeln, mit zwei Lautsprechern und 3.5-mm-Anschluss. Im Vide…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]
- **WARNUNG DOPPEL:** dieselbe Caption schon am 2026-11-07 17:09 UTC gepostet: https://www.facebook.com/reel/908936765536062/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Facebook reel · 2026-11-11 08:03 UTC · 2 Aufrufe
- Post: https://www.facebook.com/reel/1020905711027186/
- Text: «11.11. und noch keine Geschenkidee? 🎁 Fünf Geschenke bis CHF 30, jedes mit Preis und Lieferzeit: LED Tulpen-Planet (CHF 28.90), Retro-Voge…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Pinterest pin · 2026-12-07 05:03 UTC · 1 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645587513208/
- Text: «Schulterstützkissen 👀 «Schulterstützkissen für schwangere Frauen» — Es hat eine einheitliche Grösse und ist abnehmbar sowie waschbar. CHF …»
- Produkt: Schulterstützkissen für schwangere Frauen (ACTIVE, https://luxestyle.ch/products/schulterstutzkissen-fur-schwangere-frauen-487232, SKU CJZT110039201AZ) — Zuordnung: Link im Text
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 25.90, Shop CHF 28.90 («Schulterstützkissen für schwangere Frauen», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### FEHLER · Pinterest pin · 2026-12-04 04:59 UTC · 1 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645587267079/
- Text: «Verstellbares Armband 👀 «Verstellbares Armband mit Süsswasserperlen» — Für den Alltag, wenn du dein Outfit dezent akzentuieren möchtest, i…»
- Produkt: Verstellbares Armband mit hellen Perlen (ACTIVE, https://luxestyle.ch/products/verstellbares-armband-mit-susswasserperlen-375488, SKU CJSL119079801AZ) — Zuordnung: Link im Text
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 18.90–23.90 («Verstellbares Armband mit hellen Perlen», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### FEHLER · Facebook reel · 2026-12-03 17:15 UTC · 1 Aufrufe
- Post: https://www.facebook.com/reel/2972546943099374/ · Zwilling: https://www.instagram.com/reel/DgfpCrchlJQ/
- Text: «Verstellbares Armband 👀 «Verstellbares Armband mit Süsswasserperlen» — Für den Alltag, wenn du dein Outfit dezent akzentuieren möchtest, i…»
- Produkt: Verstellbares Armband mit hellen Perlen (ACTIVE, https://luxestyle.ch/products/verstellbares-armband-mit-susswasserperlen-375488, SKU CJSL119079801AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 18.90–23.90 («Verstellbares Armband mit hellen Perlen», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Pinterest pin · 2026-11-26 04:47 UTC · 1 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645586638122/
- Text: «Nahtloser Body Shaper mit Rundhals und Bauchkontrolle · CHF 28.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, …»
- Produkt: Nahtloser Body Shaper mit Rundhals und Bauchkontrolle (DRAFT, nicht im Onlineshop, SKU CJ-CJLS280080701AZ) — Zuordnung: erste Zeile
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PRODUKT:** Beworbenes Produkt «Nahtloser Body Shaper mit Rundhals und Bauchkontrolle» ist DRAFT, nicht im Onlineshop (Zuordnung: erste Zeile)  
  → Vorschlag: Produkt nicht kaufbar: löschen und sauber neu posten. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### FEHLER · Facebook reel · 2026-11-23 19:31 UTC · 1 Aufrufe
- Post: https://www.facebook.com/reel/1119757074237666/ · Zwilling: https://www.instagram.com/reel/DgGIxIMEVYf/
- Text: «Eine Rose, die leuchtet. 🌹 Eine Rose im Glascover mit warmem LED-Licht, in sechs Farben wählbar. Betrieb mit AAA-Batterie (nicht enthalten…»
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · TikTok video · 2026-12-28 20:05 UTC · n/a Aufrufe · GEPLANT (PENDING (Pending))
- Post: (geplant, Metricool 479131134)
- Text: «Stapelbare Eierbox 👀 «Stapelbare Eierbox in U-Form» — Für die geordnete Aufbewahrung von Eiern in der Küche nutzt du diese Box. CHF 22.90 …»
- Produkt: Stapelbare Eierbox in U-Form (ACTIVE, https://luxestyle.ch/products/stapelbare-eierbox-in-u-form-916928, SKU CJ-1654411518273916928) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 22.90, Shop CHF 26.90 («Stapelbare Eierbox in U-Form», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Metricool-API PATCH /v2/scheduler/posts/{id} [Q3]

### FEHLER · Instagram video · 2026-12-28 18:15 UTC · n/a Aufrufe · GEPLANT (PENDING (Pending))
- Post: (geplant, Metricool 479028326) · Zwilling: (geplant, Metricool 479028334)
- Text: «Tumbler 👀 «Biss-Hundespielzeug Tumbler verstellbar» — Für aktive Hunde, die beim Fressen spielerisch gefordert werden, bietet das Tumbler-…»
- Produkt: Biss-Hundespielzeug Tumbler verstellbar (ACTIVE, https://luxestyle.ch/products/biss-hundespielzeug-tumbler-verstellbar-815488, SKU CJ-1720059339114815488) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 18.90 («Biss-Hundespielzeug Tumbler verstellbar», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Facebook video · 2026-12-28 18:15 UTC · n/a Aufrufe · GEPLANT (PENDING (Pending))
- Post: (geplant, Metricool 479028334) · Zwilling: (geplant, Metricool 479028326)
- Text: «Tumbler 👀 «Biss-Hundespielzeug Tumbler verstellbar» — Für aktive Hunde, die beim Fressen spielerisch gefordert werden, bietet das Tumbler-…»
- Produkt: Biss-Hundespielzeug Tumbler verstellbar (ACTIVE, https://luxestyle.ch/products/biss-hundespielzeug-tumbler-verstellbar-815488, SKU CJ-1720059339114815488) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 18.90 («Biss-Hundespielzeug Tumbler verstellbar», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: FB-API POST /{post-id} message=… [Q1]

### FEHLER · Instagram video · 2026-12-23 20:15 UTC · n/a Aufrufe · GEPLANT (PENDING (Pending))
- Post: (geplant, Metricool 478704245) · Zwilling: (geplant, Metricool 478704257)
- Text: «Honigglas 👀 «Durchsichtiges Glas Honigglas 450 ml» — Für die Aufbewahrung von Honig oder Sirup.Das Glas fasst 450 ml. CHF 21.90 · Gratis V…»
- Produkt: Durchsichtiges Glas Honigglas 450 ml (ACTIVE, https://luxestyle.ch/products/durchsichtiges-glas-honigglas-450-ml-372992, SKU CJ-1670697281244372992) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 21.90, Shop CHF 25.90 («Durchsichtiges Glas Honigglas 450 ml», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### FEHLER · Facebook video · 2026-12-23 20:15 UTC · n/a Aufrufe · GEPLANT (PENDING (Pending))
- Post: (geplant, Metricool 478704257) · Zwilling: (geplant, Metricool 478704245)
- Text: «Honigglas 👀 «Durchsichtiges Glas Honigglas 450 ml» — Für die Aufbewahrung von Honig oder Sirup.Das Glas fasst 450 ml. CHF 21.90 · Gratis V…»
- Produkt: Durchsichtiges Glas Honigglas 450 ml (ACTIVE, https://luxestyle.ch/products/durchsichtiges-glas-honigglas-450-ml-372992, SKU CJ-1670697281244372992) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 21.90, Shop CHF 25.90 («Durchsichtiges Glas Honigglas 450 ml», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: FB-API POST /{post-id} message=… [Q1]

### FEHLER · Pinterest bild · 2026-12-20 19:40 UTC · n/a Aufrufe
- Post: https://www.pinterest.es/pin/1111333645588578448
- Text: «📦 Lieferzeit Schweiz: 10–20 Werktage · Direktversand ab Lieferantenlager · Versand nur in die Schweiz und nach Liechtenstein Elegante Henk…»
- **FEHLER VERSAND:** Liechtenstein erwähnt (Markt = nur CH seit 22.09.): «in die Schweiz und nach Liechtenstein Elegante Henkeltasche au»  
  → Vorschlag: Caption korrigieren. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### FEHLER · YouTube video · 2026-12-19 16:05 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/G7lRYyfjjT0
- Text: «Schmuckset für jeden Tag 👀 «Schmuckset aus Titanstahl mit Schloss-Armband» — Als aufeinander abgestimmtes Set ergaenzen das Armband mit Sc…»
- Produkt: Schmuckset aus Titanstahl mit Schloss-Armband (ACTIVE, https://luxestyle.ch/products/schmuckset-aus-titanstahl-mit-schloss-armband-b9d088, SKU CJZBLXLX22380-2 Style) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 17.90–19.90 («Schmuckset aus Titanstahl mit Schloss-Armband», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

### FEHLER · Pinterest pin · 2026-12-19 04:56 UTC · 0 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645588446223/
- Text: «Wandleuchte 👀 «Wandleuchte mit Farbwechsel» — Für stimmungsvolles Licht an Wänden und Fassaden setzt du diese Leuchte gezielt in Innenräum…»
- Produkt: Wandleuchte mit Farbwechsel (ACTIVE, https://luxestyle.ch/products/wandleuchte-mit-farbwechsel-644544, SKU CJ-1713016648929644544) — Zuordnung: Link im Text
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 27.90, Shop CHF 29.90 («Wandleuchte mit Farbwechsel», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### FEHLER · Instagram video · 2026-12-18 06:05 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DhE9naaBG6z/ · Zwilling: https://facebook.com/reel/29573170618992186
- Text: «Wandleuchte 👀 «Wandleuchte mit Farbwechsel» — Für stimmungsvolles Licht an Wänden und Fassaden setzt du diese Leuchte gezielt in Innenräum…»
- Produkt: Wandleuchte mit Farbwechsel (ACTIVE, https://luxestyle.ch/products/wandleuchte-mit-farbwechsel-644544, SKU CJ-1713016648929644544) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 27.90, Shop CHF 29.90 («Wandleuchte mit Farbwechsel», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-18 05:06 UTC gepostet: https://www.instagram.com/reel/DhE9naaBG6z/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Facebook video · 2026-12-18 06:05 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/29573170618992186 · Zwilling: https://www.instagram.com/reel/DhE9naaBG6z/
- Text: «Wandleuchte 👀 «Wandleuchte mit Farbwechsel» — Für stimmungsvolles Licht an Wänden und Fassaden setzt du diese Leuchte gezielt in Innenräum…»
- Produkt: Wandleuchte mit Farbwechsel (ACTIVE, https://luxestyle.ch/products/wandleuchte-mit-farbwechsel-644544, SKU CJ-1713016648929644544) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 27.90, Shop CHF 29.90 («Wandleuchte mit Farbwechsel», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: FB-API POST /{post-id} message=… [Q1]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-18 05:05 UTC gepostet: https://www.facebook.com/reel/29573170618992186/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Facebook video · 2026-12-17 20:15 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1867438931148261
- Text: «Siliconeform für Duftkerzen DIY CHF 16.90 · Gratis Versand ab CHF 50 nach Rabatt · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/siliconefor…»
- Produkt: Siliconeform für Duftkerzen DIY (ACTIVE, https://luxestyle.ch/products/siliconeform-fur-duftkerzen-diy-317952, SKU CJSD162934501AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 17.90 («Siliconeform für Duftkerzen DIY», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: FB-API POST /{post-id} message=… [Q1]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-17 19:15 UTC gepostet: https://www.facebook.com/reel/1867438931148261/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · YouTube video · 2026-12-16 16:05 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/ZecBrgjNpjA
- Text: «Memory-Schaumkissen 👀 «U-Form Memory-Schaumkissen» — U-Form Memory‑Schaumkissen für entspannte Stunden im Wohnzimmer oder beim Lesen. CHF …»
- Produkt: U-Form Memory-Schaumkissen (ACTIVE, https://luxestyle.ch/products/u-form-memory-schaumkissen-447488, SKU CJ-1763130451440447488) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 18.90 («U-Form Memory-Schaumkissen», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

### FEHLER · Pinterest pin · 2026-12-16 04:59 UTC · 0 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645588217880/
- Text: «Behandlungsinstrument 👀 «Rotierendes Puls-Behandlungsinstrument mit Farblicht» — Für gezielte Gesichtspflege mit Massage und Farblicht. CH…»
- Produkt: Rotierendes Puls-Behandlungsinstrument mit Farblicht (ACTIVE, https://luxestyle.ch/products/rotierendes-puls-behandlungsinstrument-mit-far-707264, SKU CJMB199691601AZ) — Zuordnung: Link im Text
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 35.90, Shop CHF 36.90 («Rotierendes Puls-Behandlungsinstrument mit Farblicht», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### FEHLER · Pinterest pin · 2026-12-16 04:52 UTC · 0 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645588217623/
- Text: «Vielseitiger Wärmeschal 👀 «Vielseitiger Wärmeschal 190 × 70 cm» — Für kühle Abende hält der Schal dich warm. CHF 16.90 · Gratis Versand ab…»
- Produkt: Vielseitiger Wärmeschal 190 × 70 cm (ACTIVE, https://luxestyle.ch/products/vielseitiger-warmeschal-190-70-cm-610880, SKU CJ-1723221132863610880) — Zuordnung: Link im Text
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 18.90 («Vielseitiger Wärmeschal 190 × 70 cm», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### FEHLER · Instagram video · 2026-12-15 21:36 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/Dg-5389wKIM/ · Zwilling: https://facebook.com/reel/2057066611648015
- Text: «Vielseitiger Wärmeschal 👀 «Vielseitiger Wärmeschal 190 × 70 cm» — Für kühle Abende hält der Schal dich warm. CHF 16.90 · Gratis Versand ab…»
- Produkt: Vielseitiger Wärmeschal 190 × 70 cm (ACTIVE, https://luxestyle.ch/products/vielseitiger-warmeschal-190-70-cm-610880, SKU CJ-1723221132863610880) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 18.90 («Vielseitiger Wärmeschal 190 × 70 cm», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-15 20:38 UTC gepostet: https://www.instagram.com/reel/Dg-5389wKIM/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Facebook video · 2026-12-15 21:36 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/2057066611648015 · Zwilling: https://www.instagram.com/reel/Dg-5389wKIM/
- Text: «Vielseitiger Wärmeschal 👀 «Vielseitiger Wärmeschal 190 × 70 cm» — Für kühle Abende hält der Schal dich warm. CHF 16.90 · Gratis Versand ab…»
- Produkt: Vielseitiger Wärmeschal 190 × 70 cm (ACTIVE, https://luxestyle.ch/products/vielseitiger-warmeschal-190-70-cm-610880, SKU CJ-1723221132863610880) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 18.90 («Vielseitiger Wärmeschal 190 × 70 cm», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: FB-API POST /{post-id} message=… [Q1]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-15 20:37 UTC gepostet: https://www.facebook.com/reel/2057066611648015/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · YouTube video · 2026-12-15 20:48 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/JLikcm6pElg
- Text: «Glasteekanne 👀 «Glasteekanne mit Bambusgriff im japanischen Stil» — Für die Zubereitung von Tee auf dem Herd. CHF 35.90 · Gratis Versand a…»
- Produkt: Glasteekanne mit Bambusgriff im japanischen Stil (ACTIVE, https://luxestyle.ch/products/glasteekanne-mit-bambusgriff-im-japanischen-st-b86f0f, SKU CJJJCFHS03396-Boiling teapot) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 35.90, Shop CHF 36.90 («Glasteekanne mit Bambusgriff im japanischen Stil», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

### FEHLER · Instagram video · 2026-12-15 10:05 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/Dg9q6FfOTSB/ · Zwilling: https://facebook.com/reel/2698838210534111
- Text: «Behandlungsinstrument 👀 «Rotierendes Puls-Behandlungsinstrument mit Farblicht» — Für gezielte Gesichtspflege mit Massage und Farblicht. CH…»
- Produkt: Rotierendes Puls-Behandlungsinstrument mit Farblicht (ACTIVE, https://luxestyle.ch/products/rotierendes-puls-behandlungsinstrument-mit-far-707264, SKU CJMB199691601AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 35.90, Shop CHF 36.90 («Rotierendes Puls-Behandlungsinstrument mit Farblicht», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-15 09:11 UTC gepostet: https://www.instagram.com/reel/Dg9q6FfOTSB/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Facebook video · 2026-12-15 10:05 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/2698838210534111 · Zwilling: https://www.instagram.com/reel/Dg9q6FfOTSB/
- Text: «Behandlungsinstrument 👀 «Rotierendes Puls-Behandlungsinstrument mit Farblicht» — Für gezielte Gesichtspflege mit Massage und Farblicht. CH…»
- Produkt: Rotierendes Puls-Behandlungsinstrument mit Farblicht (ACTIVE, https://luxestyle.ch/products/rotierendes-puls-behandlungsinstrument-mit-far-707264, SKU CJMB199691601AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 35.90, Shop CHF 36.90 («Rotierendes Puls-Behandlungsinstrument mit Farblicht», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: FB-API POST /{post-id} message=… [Q1]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-15 09:08 UTC gepostet: https://www.facebook.com/reel/2698838210534111/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Pinterest pin · 2026-12-15 04:50 UTC · 0 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645588142222/
- Text: «Flüssig-Lippenstifte 👀 «6er Set matter Flüssig-Lippenstifte» — Dieses 6er Set matter Flüssig-Lippenstifte bietet eine Auswahl an hochpigme…»
- Produkt: 6er Set matter Flüssig-Lippenstifte (DRAFT, nicht im Onlineshop, SKU CJ-CJKH285858801AZ) — Zuordnung: Link im Text
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PRODUKT:** Beworbenes Produkt «6er Set matter Flüssig-Lippenstifte» ist DRAFT, nicht im Onlineshop (Zuordnung: Link im Text)  
  → Vorschlag: Produkt nicht kaufbar: löschen und sauber neu posten. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### FEHLER · Pinterest pin · 2026-12-15 04:50 UTC · 0 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645588142182/
- Text: «Wimpern 👀 «Wimpern mit Magnet-Technologie, wiederverwendbar» — Für einen natürlichen Look am Morgen ohne Extra-Produkte im Badezimmer. CHF…»
- Produkt: Wimpern mit Magnet-Technologie, wiederverwendbar (ACTIVE, https://luxestyle.ch/products/wimpern-mit-magnet-technologie-wiederverwendba-646208, SKU CJPF128837202BY) — Zuordnung: Link im Text
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 19.90–20.90 («Wimpern mit Magnet-Technologie, wiederverwendbar», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### FEHLER · YouTube video · 2026-12-14 16:05 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/ccSuRWzZ26c
- Text: «Faltbares Thermometer 👀 «Küchen-Wasserfestes Faltbares Thermometer» — Für präzise Temperaturmessung beim Kochen. CHF 16.90 · Gratis Versan…»
- Produkt: Küchen-Wasserfestes Faltbares Thermometer (ACTIVE, https://luxestyle.ch/products/kuchen-wasserfestes-faltbares-thermometer-564608, SKU CJ-1623481952378564608) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 17.90 («Küchen-Wasserfestes Faltbares Thermometer», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

### FEHLER · Instagram video · 2026-12-14 10:05 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/Dg7GGraqdom/ · Zwilling: https://facebook.com/reel/2025444848151465
- Text: «Flüssig-Lippenstifte 👀 «6er Set matter Flüssig-Lippenstifte» — Dieses 6er Set matter Flüssig-Lippenstifte bietet eine Auswahl an hochpigme…»
- Produkt: 6er Set matter Flüssig-Lippenstifte (DRAFT, nicht im Onlineshop, SKU CJ-CJKH285858801AZ) — Zuordnung: Link im Text
- **FEHLER PRODUKT:** Beworbenes Produkt «6er Set matter Flüssig-Lippenstifte» ist DRAFT, nicht im Onlineshop (Zuordnung: Link im Text)  
  → Vorschlag: Produkt nicht kaufbar: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Facebook video · 2026-12-14 10:05 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/2025444848151465 · Zwilling: https://www.instagram.com/reel/Dg7GGraqdom/
- Text: «Flüssig-Lippenstifte 👀 «6er Set matter Flüssig-Lippenstifte» — Dieses 6er Set matter Flüssig-Lippenstifte bietet eine Auswahl an hochpigme…»
- Produkt: 6er Set matter Flüssig-Lippenstifte (DRAFT, nicht im Onlineshop, SKU CJ-CJKH285858801AZ) — Zuordnung: Link im Text
- **FEHLER PRODUKT:** Beworbenes Produkt «6er Set matter Flüssig-Lippenstifte» ist DRAFT, nicht im Onlineshop (Zuordnung: Link im Text)  
  → Vorschlag: Produkt nicht kaufbar: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · YouTube video · 2026-12-13 22:05 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/0ivg5590VYc
- Text: «Serie U-Boot-Kreatur 👀 «Bauklötze Veränderbare Serie U-Boot-Kreatur» — Für Kinder, die fantasievolle Unterwasserwelten bauen wollen, biete…»
- Produkt: Bauklötze Veränderbare Serie U-Boot-Kreatur (ACTIVE, https://luxestyle.ch/products/bauklotze-veranderbare-serie-u-boot-kreatur-214784, SKU CJ-1723208663940214784) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 25.90, Shop CHF 28.90 («Bauklötze Veränderbare Serie U-Boot-Kreatur», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

### FEHLER · Instagram video · 2026-12-13 20:08 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/Dg5mJSETff8/ · Zwilling: https://facebook.com/reel/1241660731758020
- Text: «Wimpern 👀 «Wimpern mit Magnet-Technologie, wiederverwendbar» — Für einen natürlichen Look am Morgen ohne Extra-Produkte im Badezimmer. CHF…»
- Produkt: Wimpern mit Magnet-Technologie, wiederverwendbar (ACTIVE, https://luxestyle.ch/products/wimpern-mit-magnet-technologie-wiederverwendba-646208, SKU CJPF128837202BY) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 19.90–20.90 («Wimpern mit Magnet-Technologie, wiederverwendbar», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-13 19:09 UTC gepostet: https://www.instagram.com/reel/Dg5mJSETff8/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Facebook video · 2026-12-13 20:08 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1241660731758020 · Zwilling: https://www.instagram.com/reel/Dg5mJSETff8/
- Text: «Wimpern 👀 «Wimpern mit Magnet-Technologie, wiederverwendbar» — Für einen natürlichen Look am Morgen ohne Extra-Produkte im Badezimmer. CHF…»
- Produkt: Wimpern mit Magnet-Technologie, wiederverwendbar (ACTIVE, https://luxestyle.ch/products/wimpern-mit-magnet-technologie-wiederverwendba-646208, SKU CJPF128837202BY) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 19.90–20.90 («Wimpern mit Magnet-Technologie, wiederverwendbar», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: FB-API POST /{post-id} message=… [Q1]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-13 19:09 UTC gepostet: https://www.facebook.com/reel/1241660731758020/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Instagram video · 2026-12-12 10:18 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/Dg19vwhzElZ/ · Zwilling: https://facebook.com/reel/1946600169839446
- Text: «Projektor-Nachtlampe 👀 «Projektor-Nachtlampe für Kinderzimmer, USB-aufladbar, 12 Folien» — Für ruhige Schlafenszeiten im Kinderzimmer sorg…»
- Produkt: Projektor-Nachtlampe für Kinderzimmer, USB-aufladbar, 12 Folien (ACTIVE, https://luxestyle.ch/products/projektor-nachtlampe-fur-kinderzimmer-usb-aufl-804480, SKU CJ-1512084357622804480) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 37.90, Shop CHF 38.90 («Projektor-Nachtlampe für Kinderzimmer, USB-aufladbar, 12 Fo…», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-12 09:19 UTC gepostet: https://www.instagram.com/reel/Dg19vwhzElZ/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Facebook video · 2026-12-12 10:18 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1946600169839446 · Zwilling: https://www.instagram.com/reel/Dg19vwhzElZ/
- Text: «Projektor-Nachtlampe 👀 «Projektor-Nachtlampe für Kinderzimmer, USB-aufladbar, 12 Folien» — Für ruhige Schlafenszeiten im Kinderzimmer sorg…»
- Produkt: Projektor-Nachtlampe für Kinderzimmer, USB-aufladbar, 12 Folien (ACTIVE, https://luxestyle.ch/products/projektor-nachtlampe-fur-kinderzimmer-usb-aufl-804480, SKU CJ-1512084357622804480) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 37.90, Shop CHF 38.90 («Projektor-Nachtlampe für Kinderzimmer, USB-aufladbar, 12 Fo…», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: FB-API POST /{post-id} message=… [Q1]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-12 09:18 UTC gepostet: https://www.facebook.com/reel/1946600169839446/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Instagram video · 2026-12-11 17:05 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/Dg0IC2iwKrx/ · Zwilling: https://facebook.com/reel/1153409953978738
- Text: «Adapter mit USB-Ladung 👀 «Infrarot-Wasserhahn-Adapter mit USB-Ladung» — Für hygienisches Händewaschen ohne direktes Berühren des Wasserhah…»
- Produkt: Infrarot-Wasserhahn-Adapter mit USB-Ladung (ACTIVE, https://luxestyle.ch/products/infrarot-wasserhahn-adapter-mit-usb-ladung-c03dad, SKU CJ-42597F24-5420-41C8-A53A-5) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 25.90, Shop CHF 28.90 («Infrarot-Wasserhahn-Adapter mit USB-Ladung», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-11 16:10 UTC gepostet: https://www.instagram.com/reel/Dg0IC2iwKrx/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Facebook video · 2026-12-11 17:05 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1153409953978738 · Zwilling: https://www.instagram.com/reel/Dg0IC2iwKrx/
- Text: «Adapter mit USB-Ladung 👀 «Infrarot-Wasserhahn-Adapter mit USB-Ladung» — Für hygienisches Händewaschen ohne direktes Berühren des Wasserhah…»
- Produkt: Infrarot-Wasserhahn-Adapter mit USB-Ladung (ACTIVE, https://luxestyle.ch/products/infrarot-wasserhahn-adapter-mit-usb-ladung-c03dad, SKU CJ-42597F24-5420-41C8-A53A-5) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 25.90, Shop CHF 28.90 («Infrarot-Wasserhahn-Adapter mit USB-Ladung», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: FB-API POST /{post-id} message=… [Q1]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-11 16:10 UTC gepostet: https://www.facebook.com/reel/1153409953978738/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · YouTube video · 2026-12-10 16:05 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/va9UIWx3-tE
- Text: «Massagegerät mit Wärme 👀 «Elektrisches Hand-Massagegerät mit Wärme» — Bei ermüdenden Tätigkeiten am Computer oder nach handwerklicher Arbe…»
- Produkt: Elektrisches Hand-Massagegerät mit Wärme (ACTIVE, https://luxestyle.ch/products/elektrisches-hand-massagegerat-mit-warme-834816, SKU CJCC119573801AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 30.90, Shop CHF 32.90 («Elektrisches Hand-Massagegerät mit Wärme», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

### FEHLER · YouTube video · 2026-12-10 07:05 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/Q7ts5Z0CE_E
- Text: «Schneidbrett-Set 👀 «Mehrzweck-Schneidbrett-Set 9 in 1» CHF 28.90 · Gratis Versand ab CHF 50 nach Rabatt · Klarna & TWINT 🇨🇭 🔗 https://l…»
- Produkt: Mehrzweck-Schneidbrett-Set 9 in 1 (ACTIVE, https://luxestyle.ch/products/mehrzweck-schneidbrett-set-9-in-1-371a83, SKU CJJJCFCF01521-Green) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 28.90, Shop CHF 30.90 («Mehrzweck-Schneidbrett-Set 9 in 1», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

### FEHLER · YouTube video · 2026-12-08 17:49 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/37DooUJ0Sd0
- Text: «Klebe-BH-Einlagen 👀 «Klebe-BH-Einlagen mit Push-up-Effekt» — Für mehr Halt und Form unter rückenfreien oder tief ausgeschnittenen Outfits …»
- Produkt: Klebe-BH-Einlagen mit Push-up-Effekt (ACTIVE, https://luxestyle.ch/products/klebe-bh-einlagen-mit-push-up-effekt-623900, SKU CJ-2408270949171623900) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 17.90 («Klebe-BH-Einlagen mit Push-up-Effekt», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

### FEHLER · YouTube video · 2026-12-07 08:05 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/q1r4gr0fQ1s
- Text: «Ärmelloses Printkleid mit Rüschen, hoher Taille CHF 16.90 · Gratis Versand ab CHF 50 nach Rabatt · Klarna & TWINT 🇨🇭 🔗 https://luxestyle…»
- Produkt: Ärmelloses Printkleid mit Rüschen, hoher Taille (ACTIVE, https://luxestyle.ch/products/armelloses-printkleid-mit-ruschen-hoher-taille-2ae168, SKU CJ-CJNSSYLY04847-White-M) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 19.90–21.90 («Ärmelloses Printkleid mit Rüschen, hoher Taille», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

### FEHLER · YouTube video · 2026-12-06 18:34 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/LSnoLkGzMws
- Text: «Armbanduhr mit Quarzwerk 👀 «Herren-Armbanduhr mit Quarzwerk, wasserdicht» — Für den Alltag und kleine Abenteuer zeigt dir diese Uhr zuverl…»
- Produkt: Herren-Armbanduhr mit Quarzwerk (ACTIVE, https://luxestyle.ch/products/herren-armbanduhr-mit-quarzwerk-wasserdicht-997440, SKU CJNS184620201AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 35.90, Shop CHF 36.90 («Herren-Armbanduhr mit Quarzwerk», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

### FEHLER · YouTube video · 2026-12-06 16:05 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/l8i_-N3fECw
- Text: «Baby-Kleid mit langen Ärmeln – Baumwolle, 52–66 cm CHF 16.90 · Gratis Versand ab CHF 50 nach Rabatt · Klarna & TWINT 🇨🇭 🔗 https://luxest…»
- Produkt: Baby-Kleid mit langen Ärmeln – Baumwolle, 52–66 cm (ACTIVE, https://luxestyle.ch/products/baby-kleid-mit-langen-armeln-baumwolle-52-66-c-8fc975, SKU CJ-CJWJYEYE03644-Red lark-66) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 18.90 («Baby-Kleid mit langen Ärmeln – Baumwolle, 52–66 cm», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

### FEHLER · Instagram video · 2026-12-06 08:05 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DgmRydShU_S/ · Zwilling: https://facebook.com/reel/1476374477213735
- Text: «Schulterstützkissen 👀 «Schulterstützkissen für schwangere Frauen» — Es hat eine einheitliche Grösse und ist abnehmbar sowie waschbar. CHF …»
- Produkt: Schulterstützkissen für schwangere Frauen (ACTIVE, https://luxestyle.ch/products/schulterstutzkissen-fur-schwangere-frauen-487232, SKU CJZT110039201AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 25.90, Shop CHF 28.90 («Schulterstützkissen für schwangere Frauen», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-06 07:06 UTC gepostet: https://www.instagram.com/reel/DgmRydShU_S/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Facebook video · 2026-12-06 08:05 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1476374477213735 · Zwilling: https://www.instagram.com/reel/DgmRydShU_S/
- Text: «Schulterstützkissen 👀 «Schulterstützkissen für schwangere Frauen» — Es hat eine einheitliche Grösse und ist abnehmbar sowie waschbar. CHF …»
- Produkt: Schulterstützkissen für schwangere Frauen (ACTIVE, https://luxestyle.ch/products/schulterstutzkissen-fur-schwangere-frauen-487232, SKU CJZT110039201AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 25.90, Shop CHF 28.90 («Schulterstützkissen für schwangere Frauen», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: FB-API POST /{post-id} message=… [Q1]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-06 07:05 UTC gepostet: https://www.facebook.com/reel/1476374477213735/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Facebook reel · 2026-12-06 07:05 UTC · 0 Aufrufe
- Post: https://www.facebook.com/reel/1476374477213735/ · Zwilling: https://www.instagram.com/reel/DgmRydShU_S/
- Text: «Schulterstützkissen 👀 «Schulterstützkissen für schwangere Frauen» — Es hat eine einheitliche Grösse und ist abnehmbar sowie waschbar. CHF …»
- Produkt: Schulterstützkissen für schwangere Frauen (ACTIVE, https://luxestyle.ch/products/schulterstutzkissen-fur-schwangere-frauen-487232, SKU CJZT110039201AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 25.90, Shop CHF 28.90 («Schulterstützkissen für schwangere Frauen», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Instagram video · 2026-12-05 10:36 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/Dgj-bYLh2DH/ · Zwilling: https://facebook.com/reel/1173111368601599
- Text: «Brieftasche mit Schloss 👀 «Matte PU-Leder Brieftasche mit Schloss» — Für den geordneten Transport von Dokumenten und Wertsachen. CHF 16.90…»
- Produkt: Matte PU-Leder Brieftasche mit Schloss (ACTIVE, https://luxestyle.ch/products/matte-pu-leder-brieftasche-mit-schloss-c4e1a8, SKU CJBHNSNS08802-Pink) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 17.90 («Matte PU-Leder Brieftasche mit Schloss», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-05 09:38 UTC gepostet: https://www.instagram.com/reel/Dgj-bYLh2DH/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Facebook video · 2026-12-05 10:36 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1173111368601599 · Zwilling: https://www.instagram.com/reel/Dgj-bYLh2DH/
- Text: «Brieftasche mit Schloss 👀 «Matte PU-Leder Brieftasche mit Schloss» — Für den geordneten Transport von Dokumenten und Wertsachen. CHF 16.90…»
- Produkt: Matte PU-Leder Brieftasche mit Schloss (ACTIVE, https://luxestyle.ch/products/matte-pu-leder-brieftasche-mit-schloss-c4e1a8, SKU CJBHNSNS08802-Pink) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 16.90, Shop CHF 17.90 («Matte PU-Leder Brieftasche mit Schloss», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: FB-API POST /{post-id} message=… [Q1]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-05 09:37 UTC gepostet: https://www.facebook.com/reel/1173111368601599/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Instagram video · 2026-12-04 10:05 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DghWazPShfM/ · Zwilling: https://facebook.com/reel/3481083135384771
- Text: «Leopard Jumpsuit 👀 «Nahtloser Leopard Jumpsuit für Yoga & Fitness» — Dieser nahtlose Einteiler im Leoparden-Look ist ideal für dein Traini…»
- Produkt: Nahtloser Leopard Jumpsuit für Yoga & Fitness (DRAFT, nicht im Onlineshop, SKU CJ-CJLT296705101AZ) — Zuordnung: Link im Text
- **FEHLER PRODUKT:** Beworbenes Produkt «Nahtloser Leopard Jumpsuit für Yoga & Fitness» ist DRAFT, nicht im Onlineshop (Zuordnung: Link im Text)  
  → Vorschlag: Produkt nicht kaufbar: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Facebook video · 2026-12-04 10:05 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/3481083135384771 · Zwilling: https://www.instagram.com/reel/DghWazPShfM/
- Text: «Leopard Jumpsuit 👀 «Nahtloser Leopard Jumpsuit für Yoga & Fitness» — Dieser nahtlose Einteiler im Leoparden-Look ist ideal für dein Traini…»
- Produkt: Nahtloser Leopard Jumpsuit für Yoga & Fitness (DRAFT, nicht im Onlineshop, SKU CJ-CJLT296705101AZ) — Zuordnung: Link im Text
- **FEHLER PRODUKT:** Beworbenes Produkt «Nahtloser Leopard Jumpsuit für Yoga & Fitness» ist DRAFT, nicht im Onlineshop (Zuordnung: Link im Text)  
  → Vorschlag: Produkt nicht kaufbar: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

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

### FEHLER · YouTube video · 2026-12-02 05:05 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/ZwEgEgJkz6Y
- Text: «Wusstest du das schon? 👀 «Wassergetriebene Rotationsreinigungsbürste» — Alle Teile, inklusive der drehbaren Köpfe, sind demontierbar. CHF …»
- Produkt: Wassergetriebene Rotationsreinigungsbürste (ACTIVE, https://luxestyle.ch/products/wassergetriebene-rotationsreinigungsburste-3c3f9f, SKU CJJZGJSD00112-Black2pcs) — Zuordnung: Link im Text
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
- Produkt: Elektrische Dumpling-Maschine (ACTIVE, https://luxestyle.ch/products/elektrische-dumpling-maschine-542976, SKU CJCF170057401AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 33.90, Shop CHF 34.90–39.90 («Elektrische Dumpling-Maschine», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-01 17:36 UTC gepostet: https://www.instagram.com/reel/Dgah9yYp20j/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Facebook video · 2026-12-01 18:35 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1868604404277345 · Zwilling: https://www.instagram.com/reel/Dgah9yYp20j/
- Text: «Dumpling-Maschine 👀 «Elektrische Dumpling-Maschine» — Für die schnelle Zubereitung von Teigtaschen in der eigenen Küche. CHF 33.90 · Grati…»
- Produkt: Elektrische Dumpling-Maschine (ACTIVE, https://luxestyle.ch/products/elektrische-dumpling-maschine-542976, SKU CJCF170057401AZ) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 33.90, Shop CHF 34.90–39.90 («Elektrische Dumpling-Maschine», Zuordnung: Link im Text)  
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

### FEHLER · Instagram bild · 2026-11-25 13:49 UTC · n/a Aufrufe
- Post: https://www.instagram.com/p/DgKkbdmjSN9/
- Text: «Nahtloser Body Shaper mit Rundhals und Bauchkontrolle · CHF 28.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, …»
- Produkt: Nahtloser Body Shaper mit Rundhals und Bauchkontrolle (DRAFT, nicht im Onlineshop, SKU CJ-CJLS280080701AZ) — Zuordnung: erste Zeile
- **FEHLER PRODUKT:** Beworbenes Produkt «Nahtloser Body Shaper mit Rundhals und Bauchkontrolle» ist DRAFT, nicht im Onlineshop (Zuordnung: erste Zeile)  
  → Vorschlag: Produkt nicht kaufbar: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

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
- **FEHLER PREIS:** Lockpreis: Caption CHF 19.90, Shop CHF 24.90 («Lenkrad-Tisch für unterwegs», Zuordnung: Link im Text)  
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
- **FEHLER PREIS:** Lockpreis: Caption CHF 24.90, Shop CHF 30.90 («Lässiger Kapuzenpullover für Damen», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-24 21:31 UTC gepostet: (geplant, Metricool 440859498)  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Instagram bild · 2026-11-24 21:31 UTC · n/a Aufrufe · GEPLANT (ERROR (The media could not be fetched from this URI: https://cdn.shopify.com/s/files/1/0943/6856/3585/files/11e72b51-a5ec-48f7-8caf-6a65c92e6bfa.jpg?v=1783210233&format=pjpg.Please check the limitations section in our development document for more information: https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-user/media#creating))
- Post: (geplant, Metricool 440859498)
- Text: «🍂 Herbst-Favorit Lässiger Kapuzenpullover für Damen · CHF 24.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, d…»
- Produkt: Lässiger Kapuzenpullover für Damen (ACTIVE, https://luxestyle.ch/products/lassiger-kapuzenpullover-fur-damen-612700, SKU CJ-CJWY276566601AZ) — Zuordnung: erste Zeile
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 24.90, Shop CHF 30.90 («Lässiger Kapuzenpullover für Damen», Zuordnung: erste Zeile)  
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
- **FEHLER PREIS:** Lockpreis: Caption CHF 19.90, Shop CHF 24.90 («Lenkrad-Tisch für unterwegs», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-24 17:41 UTC gepostet: https://www.instagram.com/reel/DgIg5ebCokG/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### FEHLER · Facebook video · 2026-11-24 18:39 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/2423587991713335 · Zwilling: https://www.instagram.com/reel/DgIg5ebCokG/
- Text: «Lenkrad-Tisch 👀 «Lenkrad-Tisch für unterwegs» — Dieser multifunktionale Lenkrad-Tisch ist dein idealer Begleiter für unterwegs. CHF 19.90 …»
- Produkt: Lenkrad-Tisch für unterwegs (ACTIVE, https://luxestyle.ch/products/lenkrad-tisch-fur-unterwegs-8f43ff, SKU CJ-CJQCNBFX00015-black) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 19.90, Shop CHF 24.90 («Lenkrad-Tisch für unterwegs», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: FB-API POST /{post-id} message=… [Q1]
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-24 17:40 UTC gepostet: https://www.facebook.com/reel/2423587991713335/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · YouTube video · 2026-11-24 16:05 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/E_6pVFgs8pg
- Text: «Handstaubsauger 👀 «Kabelloser Handstaubsauger für Auto & Zuhause» — Dieser kabellose Handstaubsauger ist ein echtes Trend-Produkt und idea…»
- Produkt: Kabelloser Handstaubsauger für Auto & Zuhause (ACTIVE, https://luxestyle.ch/products/kabelloser-handstaubsauger-fur-auto-zuhause-3da44c, SKU CJ-CJQCQCCZ00034-7903black-W) — Zuordnung: Link im Text
- **FEHLER PREIS:** Lockpreis: Caption CHF 14.90 (ab), Shop CHF 20.90–24.90 («Kabelloser Handstaubsauger für Auto & Zuhause», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

### FEHLER · YouTube video · 2026-11-24 13:00 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/JJTCor-K_AE
- Text: «Funkelnd, leicht und zeitlos. ✨ Das Tennisarmband mit dekorativem Besatz gibt es in Weiss oder Gold und in vier Grössen. Farben, Grössen, a…»
- Produkt: Tennisarmband mit dekorativem Besatz (ACTIVE, https://luxestyle.ch/products/dreifachklinken-tennisarmband-mit-zirkon-613400, SKU CJSL271600801AZ) — Zuordnung: Link im Text
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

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

### FEHLER · YouTube video · 2026-11-22 13:00 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/Gt0FkdqJfRo
- Text: «Wassersäulen, die leuchten. 🎶 Der LED-Wasser-Speaker lässt farbige Fontänen sprudeln, mit zwei Lautsprechern und 3.5-mm-Anschluss. Im Vide…»
- Produkt: LED-Wasser-Speaker mit 3D-Ton (ACTIVE, https://luxestyle.ch/products/led-wasser-speaker-mit-3d-ton-e17c58, SKU CJ-CJXFBXYS00001-Black) — Zuordnung: Link im Text
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

### FEHLER · Facebook reel · 2026-11-10 11:05 UTC · 0 Aufrufe
- Post: https://www.facebook.com/reel/1704177608010716/
- Text: «Ein Bagger, dessen Aufsatz um 360° schwenkt 🏗️ JCB Mikrobagger 8010 CTS, Massstab 1:16, ab 3 Jahren · CHF 26.90 Ab Schweizer Lager · Liefe…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER TON:** stumm: -70 LUFS  
  → Vorschlag: stumm: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### FEHLER · Facebook album · 2026-11-05 11:15 UTC · 0 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122151208125350792
- Text: «Fürs Wichteln oder als kleines Mitbringsel noch etwas Weiches gesucht? 🧸 Der graue Plüsch Waschbär (14 cm) wird zu einem speziellen Freund…»
- Produkt: Plüsch Waschbär (ACTIVE, https://luxestyle.ch/products/plusch-waschbar-fga41332, SKU fortura-41332) — Zuordnung: erste Zeile
- (+ 2 Hinweise, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 20.90, Shop CHF 24.90 («Plüsch Waschbär», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### FEHLER · Facebook album · 2026-11-02 17:03 UTC · 0 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122150523675350792
- Text: «Wichteln mit Kindern ab 3 Jahren und Budget unter CHF 20? 🐼 Der Plüsch Panda ist 15 cm gross und für Kinder ab 3 Jahren empfohlen, ein Wic…»
- Produkt: Plüsch Panda 15 cm (ACTIVE, https://luxestyle.ch/products/plusch-panda-15-cm-fga25867, SKU fortura-25867) — Zuordnung: erste Zeile
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **FEHLER PREIS:** Lockpreis: Caption CHF 20.00, Shop CHF 23.90 («Plüsch Panda 15 cm», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

<details><summary>133 Beiträge nur mit Warnungen (aufklappen)</summary>

### WARNUNG · TikTok video · 2026-12-04 18:05 UTC · 221 Aufrufe
- Post: https://www.tiktok.com/@luxestyle.ch/video/7715498719277370663
- Text: «Brustgeschirr mit Leine für Katzen und kleine Hunde ab CHF 34.90 · Gratis Versand ab CHF 50 nach Rabatt · Klarna & TWINT 🇨🇭 🔗 luxestyle.…»
- Produkt: Brustgeschirr mit Leine für Katzen und kleine Hunde (ACTIVE, https://luxestyle.ch/products/brustgeschirr-mit-leine-fur-katzen-und-kleine-846976, SKU CJGX131314801AZ) — Zuordnung: Link im Text
- **WARNUNG PREIS:** veraltet: Caption CHF 34.90 (ab), Shop CHF 16.90 («Brustgeschirr mit Leine für Katzen und kleine Hunde», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: TikTok-App / Hetzner-Agent (veröffentlicht, nicht per API) [Q3]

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

### WARNUNG · Instagram karussell · 2026-11-26 16:09 UTC · 28 Aufrufe
- Post: https://www.instagram.com/p/DgNf7UVCNjN/
- Text: «Kaffeebecher in Gelb oder Dunkelblau? ☕ Der Kaffeebecher ist aus Edelstahl und fasst 300 ml. Er kommt ohne Henkel aus, das Design ist schli…»
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «ck Week bis 30.11.: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Instagram bild · 2026-11-29 15:11 UTC · 27 Aufrufe
- Post: https://www.instagram.com/p/DgVHx26iKJ3/
- Text: «Press-on-Nägel mit Schneeflocken-Glitzer · CHF 16.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür ehrlich…»
- Produkt: Press-on-Nägel mit Schneeflocken-Glitzer (ACTIVE, https://luxestyle.ch/products/press-on-nagel-mit-schneeflocken-glitzer-614800, SKU CJYD375154101AZ) — Zuordnung: erste Zeile
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-11-29 14:25 UTC gepostet: (geplant, Metricool 446397470)  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Instagram karussell · 2026-11-27 16:08 UTC · 26 Aufrufe
- Post: https://www.instagram.com/p/DgQEsKDCokn/
- Text: «Fünf Wichtel für deine Weihnachtsdeko 🎄 Die Weihnachts-Plüschfiguren im 5er-Set sind aus Stoff. Jede Figur trägt eine andere Mütze und hat…»
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «. 🖤 Black Friday: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Instagram karussell · 2026-11-28 16:05 UTC · 25 Aufrufe
- Post: https://www.instagram.com/p/DgSpF06DTWY/
- Text: «Warmlicht, Farblicht oder ganz ohne Licht: welche nimmst du? 🎄 Die Weihnachtsgirlande ist aus PVC und mit Kiefernzapfen, roten Beeren und …»
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «ck Week bis 30.11.: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Pinterest pin · 2026-11-27 04:47 UTC · 25 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645586716288/
- Text: «Kaffeebecher in Gelb oder Dunkelblau? ☕ Der Kaffeebecher ist aus Edelstahl und fasst 300 ml. Er kommt ohne Henkel aus, das Design ist schli…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «ck Week bis 30.11.: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### WARNUNG · Instagram karussell · 2026-11-29 16:07 UTC · 23 Aufrufe
- Post: https://www.instagram.com/p/DgVOH0LiMFj/
- Text: «Rot, Blau, Schwarz, Dunkelgrau oder Silber? 💳 Das Kartenetui ist aus einer Aluminiumlegierung, schlicht und minimalistisch. Darin haben de…»
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «bis morgen, 30.11.: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Instagram bild · 2026-11-25 03:38 UTC · 8 Aufrufe
- Post: https://www.instagram.com/p/DgJlSVjij_s/
- Text: «Rechteckig, Unisex Armbanduhr «Rettangolo» · CHF 39.90 Kleiner Schweizer Shop aus Belp, kein Konzern. Lieferung 10–20 Werktage, dafür ehrli…»
- Produkt: Armbanduhr «Rettangolo» – Rechteckig, Unisex (ACTIVE, https://luxestyle.ch/products/armbanduhr-rettangolo-rechteckig-unisex, SKU CJNS291439601AZ) — Zuordnung: Ledger kimi-edles-design-trifft-auf-zeitlose-15
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG PREIS:** veraltet: Caption CHF 39.90, Shop CHF 17.90 («Armbanduhr «Rettangolo» – Rechteckig, Unisex», Zuordnung: Ledger kimi-edles-design-trifft-auf-zeitlose-15)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]

### WARNUNG · Pinterest pin · 2026-11-30 04:46 UTC · 5 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645586968346/
- Text: «Rot, Blau, Schwarz, Dunkelgrau oder Silber? 💳 Das Kartenetui ist aus einer Aluminiumlegierung, schlicht und minimalistisch. Darin haben de…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «bis morgen, 30.11.: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### WARNUNG · Facebook album · 2026-11-11 11:15 UTC · 3 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122152554969350792
- Text: «Wichtelgeschenk für sie gesucht, das unter CHF 20 bleibt? 🍪 Ein nachgebildeter Keks auf brauner Spange (4 g, Kunstharz), wahlweise als Her…»
- Produkt: Haarspange Keks (ACTIVE, https://luxestyle.ch/products/schokoladen-ohrring-haarstecker-609700, SKU CJJT298338704DW) — Zuordnung: erste Zeile
- (+ 2 Hinweise, siehe Hinweis-Liste)
- **WARNUNG PREIS:** veraltet: Caption CHF 20.00, Shop CHF 15.90 («Haarspange Keks», Zuordnung: erste Zeile)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### WARNUNG · Facebook bild · 2026-10-27 16:50 UTC · 3 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122149221183350792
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
- Post: https://www.facebook.com/122102579637350792/posts/122149125927350792
- Text: «Untot und blutverschmiert 🧟 Kostüm «Priester Zombie» von Widmann – für alle, die an Halloween auffallen wollen. CHF 35.90 Noch rechtzeitig…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG VERSAND:** Lieferzeit-Zusage kürzer als die ehrliche Angabe 10–20 Werktage: «weizer Lager, meist in 2–3 Werktagen bei dir Gratis Vers»  
  → Vorschlag: nur stehen lassen, wenn das Produkt ab CH-Lager kommt; sonst Caption korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### WARNUNG · Facebook album · 2026-11-29 16:06 UTC · 1 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122156664609350792 · Zwilling: https://www.instagram.com/p/DgVOH0LiMFj/
- Text: «Rot, Blau, Schwarz, Dunkelgrau oder Silber? 💳 Das Kartenetui ist aus einer Aluminiumlegierung, schlicht und minimalistisch. Darin haben de…»
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «bis morgen, 30.11.: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### WARNUNG · Pinterest pin · 2026-11-28 04:46 UTC · 1 Aufrufe
- Post: https://www.pinterest.com/pin/1111333645586796815/
- Text: «Fünf Wichtel für deine Weihnachtsdeko 🎄 Die Weihnachts-Plüschfiguren im 5er-Set sind aus Stoff. Jede Figur trägt eine andere Mütze und hat…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «. 🖤 Black Friday: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: Pinterest-App / Hetzner-Agent (kein Pinterest-Token hier)

### WARNUNG · Facebook album · 2026-11-27 16:07 UTC · 1 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122156186031350792 · Zwilling: https://www.instagram.com/p/DgQEsKDCokn/
- Text: «Fünf Wichtel für deine Weihnachtsdeko 🎄 Die Weihnachts-Plüschfiguren im 5er-Set sind aus Stoff. Jede Figur trägt eine andere Mütze und hat…»
- **WARNUNG CODE:** Rabattaussage ohne aktiven Code/Streichpreis: «. 🖤 Black Friday: 15 % Rabatt ab CHF 80 Bestellwe»  
  → Vorschlag: belegen oder streichen. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### WARNUNG · Facebook bild · 2026-10-28 07:30 UTC · 1 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122149359501350792
- Text: «Der Auftritt für den Grafen 🦇 Kostüm «Vampir» von Widmann in Erwachsenengrösse. Das Bild zeigt es mit Zubehör – was genau im Lieferumfang …»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG VERSAND:** Lieferzeit-Zusage kürzer als die ehrliche Angabe 10–20 Werktage: «weizer Lager, meist in 2–3 Werktagen bei dir Gratis Vers»  
  → Vorschlag: nur stehen lassen, wenn das Produkt ab CH-Lager kommt; sonst Caption korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### WARNUNG · Facebook bild · 2026-10-26 16:41 UTC · 1 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122149007373350792
- Text: «Für kleine Hexen 🧙‍♀️ Kleid und Hut von Widmann – fertig für die Halloween-Runde. Grössen stehen auf der Produktseite. CHF 38.90 Bestell j…»
- (+ 1 Hinweis, siehe Hinweis-Liste)
- **WARNUNG VERSAND:** Lieferzeit-Zusage kürzer als die ehrliche Angabe 10–20 Werktage: «weizer Lager, meist in 2–3 Werktagen bei dir Gratis Vers»  
  → Vorschlag: nur stehen lassen, wenn das Produkt ab CH-Lager kommt; sonst Caption korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

### WARNUNG · Instagram video · 2026-12-22 20:15 UTC · n/a Aufrufe · GEPLANT (PENDING (Pending))
- Post: (geplant, Metricool 473369911) · Zwilling: (geplant, Metricool 473369921)
- Text: «Eierkocher 👀 «Eierkocher für 7+ Eier, 350 W, schwarz-rot» — Am Morgen bereitest du damit Eier zum Frühstück in verschiedenen Zubereitungsa…»
- Produkt: Eierkocher für 7+ Eier, 350 W, schwarz-rot (ACTIVE, https://luxestyle.ch/products/eierkocher-fur-7-eier-350-w-schwarz-rot-848128, SKU CJ-1392708963228848128) — Zuordnung: Link im Text
- **WARNUNG ENGLISCH:** Englischer Lieferantentext im Video: free, use, non, easy, clean  
  → Vorschlag: englischer Bildtext: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Pinterest bild · 2026-12-22 17:10 UTC · n/a Aufrufe · GEPLANT (PENDING (Pending))
- Post: (geplant, Metricool 470390979)
- Text: «Die schwarze Jeansjacke im Hip-Hop-Stil ist ein Must-have für den Herbst. Sie ist aus Polyester gefertigt und bietet eine lockere Passform …»
- **WARNUNG FORMAT:** Bild 703×721 — Breite unter 1080  
  → Vorschlag: unscharf: löschen und sauber neu posten. Weg: Metricool-API DELETE /v2/scheduler/posts/{id} [Q3]

### WARNUNG · Instagram video · 2026-12-21 20:15 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DhONP8nOXXZ/ · Zwilling: https://facebook.com/reel/1724114906056194
- Text: «Gemüseschneider 👀 «Gemüseschneider mit Drehfunktion» — Für schnelles Zerkleinern von Gemüse und Käse in der heimischen Küche. CHF 26.90 · …»
- Produkt: Gemüseschneider mit Drehfunktion (ACTIVE, https://luxestyle.ch/products/gemuseschneider-mit-drehfunktion-242048, SKU CJ-1377547109930242048) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-21 19:17 UTC gepostet: https://www.instagram.com/reel/DhONP8nOXXZ/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-21 20:15 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1724114906056194 · Zwilling: https://www.instagram.com/reel/DhONP8nOXXZ/
- Text: «Gemüseschneider 👀 «Gemüseschneider mit Drehfunktion» — Für schnelles Zerkleinern von Gemüse und Käse in der heimischen Küche. CHF 26.90 · …»
- Produkt: Gemüseschneider mit Drehfunktion (ACTIVE, https://luxestyle.ch/products/gemuseschneider-mit-drehfunktion-242048, SKU CJ-1377547109930242048) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-21 19:15 UTC gepostet: https://www.facebook.com/reel/1724114906056194/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-21 12:15 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DhNWSbOIUBJ/ · Zwilling: https://facebook.com/reel/1949765833134722
- Text: «Gesichtsmassagegerät 👀 «Gesichtsmassagegerät mit Mikrostrom» — Für die tägliche Gesichtspflege zu Hause bringt dieses Massagegerät Mikrost…»
- Produkt: Gesichtsmassagegerät mit Mikrostrom (ACTIVE, https://luxestyle.ch/products/gesichtsmassagegerat-mit-mikrostrom-732224, SKU CJ-1756526393367732224) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-21 11:16 UTC gepostet: https://www.instagram.com/reel/DhNWSbOIUBJ/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-21 12:15 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1949765833134722 · Zwilling: https://www.instagram.com/reel/DhNWSbOIUBJ/
- Text: «Gesichtsmassagegerät 👀 «Gesichtsmassagegerät mit Mikrostrom» — Für die tägliche Gesichtspflege zu Hause bringt dieses Massagegerät Mikrost…»
- Produkt: Gesichtsmassagegerät mit Mikrostrom (ACTIVE, https://luxestyle.ch/products/gesichtsmassagegerat-mit-mikrostrom-732224, SKU CJ-1756526393367732224) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-21 11:15 UTC gepostet: https://www.facebook.com/reel/1949765833134722/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-20 20:15 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DhLoahkgY-n/ · Zwilling: https://facebook.com/reel/2279963335893480
- Text: «Wärmendes Dreieckstuch 👀 «Wärmendes Dreieckstuch» — An kalten Wintertagen hält dieses gestrickte Dreieckstuch den Nacken und die Schultern…»
- Produkt: Wärmendes Dreieckstuch · 185 × 76 cm (ACTIVE, https://luxestyle.ch/products/warmendes-dreieckstuch-185-76-cm-603400, SKU CJYD253815201AZ) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-20 19:15 UTC gepostet: https://www.instagram.com/reel/DhLoahkgY-n/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-20 20:15 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/2279963335893480 · Zwilling: https://www.instagram.com/reel/DhLoahkgY-n/
- Text: «Wärmendes Dreieckstuch 👀 «Wärmendes Dreieckstuch» — An kalten Wintertagen hält dieses gestrickte Dreieckstuch den Nacken und die Schultern…»
- Produkt: Wärmendes Dreieckstuch · 185 × 76 cm (ACTIVE, https://luxestyle.ch/products/warmendes-dreieckstuch-185-76-cm-603400, SKU CJYD253815201AZ) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-20 19:15 UTC gepostet: https://www.facebook.com/reel/2279963335893480/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-20 12:15 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DhKxlGBCPx2/ · Zwilling: https://facebook.com/reel/1167103722889073
- Text: «Gemüsepresse 👀 «Gemüsepresse aus Edelstahl mit 2 Einsätzen» — Für die Zubereitung von Kartoffelpüree, Obst- und Gemüsemus oder Babynahrung…»
- Produkt: Gemüsepresse aus Edelstahl mit 2 Einsätzen (ACTIVE, https://luxestyle.ch/products/gemusepresse-aus-edelstahl-mit-2-einsatzen-0fe6c5, SKU CJ-D351547F-E773-4979-9CFF-8) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-20 11:17 UTC gepostet: https://www.instagram.com/reel/DhKxlGBCPx2/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-20 12:15 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1167103722889073 · Zwilling: https://www.instagram.com/reel/DhKxlGBCPx2/
- Text: «Gemüsepresse 👀 «Gemüsepresse aus Edelstahl mit 2 Einsätzen» — Für die Zubereitung von Kartoffelpüree, Obst- und Gemüsemus oder Babynahrung…»
- Produkt: Gemüsepresse aus Edelstahl mit 2 Einsätzen (ACTIVE, https://luxestyle.ch/products/gemusepresse-aus-edelstahl-mit-2-einsatzen-0fe6c5, SKU CJ-D351547F-E773-4979-9CFF-8) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-20 11:15 UTC gepostet: https://www.facebook.com/reel/1167103722889073/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Facebook video · 2026-12-19 20:15 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/925258994011240
- Text: «Was im Set steckt: Rizinusöl-Wickel · Bauch & Nacken ab CHF 16.90 · Set Bauch + Nacken CHF 22.90 · Rizinusöl nicht enthalten Wiederverwendb…»
- Produkt: Rizinusöl-Wickel wiederverwendbar · Bauch & Nacken (ACTIVE, https://luxestyle.ch/products/rizinusol-wickel-wiederverwendbar-bauch-nacken, SKU CJ-CJYD169874510JQ) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-19 19:15 UTC gepostet: https://www.facebook.com/reel/925258994011240/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-19 12:15 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DhIMs0VhuOr/ · Zwilling: https://facebook.com/reel/1177035998142082
- Text: «Vollautomatische Diamant-Mechanik-Uhr, hohles Zifferblatt CHF 52.90 · Gratis Versand ab CHF 50 nach Rabatt · Klarna & TWINT 🇨🇭 🔗 luxesty…»
- Produkt: Vollautomatische Diamant-Mechanik-Uhr, hohles Zifferblatt (ACTIVE, https://luxestyle.ch/products/vollautomatische-diamant-mechanik-uhr-hohles-z-671168, SKU CJJX199430801AZ) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-19 11:16 UTC gepostet: https://www.instagram.com/reel/DhIMs0VhuOr/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-19 12:15 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1177035998142082 · Zwilling: https://www.instagram.com/reel/DhIMs0VhuOr/
- Text: «Vollautomatische Diamant-Mechanik-Uhr, hohles Zifferblatt CHF 52.90 · Gratis Versand ab CHF 50 nach Rabatt · Klarna & TWINT 🇨🇭 🔗 luxesty…»
- Produkt: Vollautomatische Diamant-Mechanik-Uhr, hohles Zifferblatt (ACTIVE, https://luxestyle.ch/products/vollautomatische-diamant-mechanik-uhr-hohles-z-671168, SKU CJJX199430801AZ) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-19 11:15 UTC gepostet: https://www.facebook.com/reel/1177035998142082/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-18 20:15 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DhGe1FtPEF7/ · Zwilling: https://facebook.com/reel/1958113988507277
- Text: «Wanduhr für jeden Tag 👀 «Wanduhr mit Notenschlüssel und Klaviertasten» — Für Musikliebhaberinnen, die das Wohnzimmer oder den Übungsraum m…»
- Produkt: Wanduhr mit Notenschlüssel und Klaviertasten (ACTIVE, https://luxestyle.ch/products/wanduhr-mit-notenschlussel-und-klaviertasten-956992, SKU CJ-1399973825503956992) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-18 19:16 UTC gepostet: https://www.instagram.com/reel/DhGe1FtPEF7/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-18 20:15 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1958113988507277 · Zwilling: https://www.instagram.com/reel/DhGe1FtPEF7/
- Text: «Wanduhr für jeden Tag 👀 «Wanduhr mit Notenschlüssel und Klaviertasten» — Für Musikliebhaberinnen, die das Wohnzimmer oder den Übungsraum m…»
- Produkt: Wanduhr mit Notenschlüssel und Klaviertasten (ACTIVE, https://luxestyle.ch/products/wanduhr-mit-notenschlussel-und-klaviertasten-956992, SKU CJ-1399973825503956992) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-18 19:15 UTC gepostet: https://www.facebook.com/reel/1958113988507277/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-18 12:15 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DhFn51CT8wX/ · Zwilling: https://facebook.com/reel/2722282298220589
- Text: «Nachtlicht Rosenbouquet 👀 «Nachtlicht Rosenbouquet für Muttertag» — Für den Muttertag, ein zartes Nachtlicht. CHF 22.90 · Gratis Versand a…»
- Produkt: Nachtlicht Rosenbouquet für Muttertag (ACTIVE, https://luxestyle.ch/products/nachtlicht-rosenbouquet-fur-muttertag-129600, SKU CJ-1446066260575129600) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-18 11:16 UTC gepostet: https://www.instagram.com/reel/DhFn51CT8wX/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-18 12:15 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/2722282298220589 · Zwilling: https://www.instagram.com/reel/DhFn51CT8wX/
- Text: «Nachtlicht Rosenbouquet 👀 «Nachtlicht Rosenbouquet für Muttertag» — Für den Muttertag, ein zartes Nachtlicht. CHF 22.90 · Gratis Versand a…»
- Produkt: Nachtlicht Rosenbouquet für Muttertag (ACTIVE, https://luxestyle.ch/products/nachtlicht-rosenbouquet-fur-muttertag-129600, SKU CJ-1446066260575129600) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-18 11:15 UTC gepostet: https://www.facebook.com/reel/2722282298220589/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-17 12:15 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DhDDHKsThS3/ · Zwilling: https://facebook.com/reel/2557791987964427
- Text: «Miniatur Tonrad – 16 cm × 11 cm × 9 cm CHF 50.90 · Gratis Versand ab CHF 50 nach Rabatt · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/mini…»
- Produkt: Miniatur Tonrad – 16 cm × 11 cm × 9 cm (ACTIVE, https://luxestyle.ch/products/miniatur-tonrad-16-cm-11-cm-9-cm-0b238c, SKU CJ-F12971E5-1E8D-4375-9866-D) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-17 11:16 UTC gepostet: https://www.instagram.com/reel/DhDDHKsThS3/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-17 12:15 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/2557791987964427 · Zwilling: https://www.instagram.com/reel/DhDDHKsThS3/
- Text: «Miniatur Tonrad – 16 cm × 11 cm × 9 cm CHF 50.90 · Gratis Versand ab CHF 50 nach Rabatt · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/mini…»
- Produkt: Miniatur Tonrad – 16 cm × 11 cm × 9 cm (ACTIVE, https://luxestyle.ch/products/miniatur-tonrad-16-cm-11-cm-9-cm-0b238c, SKU CJ-F12971E5-1E8D-4375-9866-D) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-17 11:15 UTC gepostet: https://www.facebook.com/reel/2557791987964427/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-16 18:05 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DhBHZTOhpuu/ · Zwilling: https://facebook.com/reel/1708071367645077
- Text: «Mini-Tischstaubsauger · 17,5 × 6,7 cm CHF 28.90 · Gratis Versand ab CHF 50 nach Rabatt · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/mini-…»
- Produkt: Mini-Tischstaubsauger · 17,5 × 6,7 cm (ACTIVE, https://luxestyle.ch/products/mini-tischstaubsauger-17-5-6-7-cm-c321e0, SKU CJJZGJSD00440-White) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-16 17:15 UTC gepostet: https://www.instagram.com/reel/DhBHZTOhpuu/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-16 18:05 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1708071367645077 · Zwilling: https://www.instagram.com/reel/DhBHZTOhpuu/
- Text: «Mini-Tischstaubsauger · 17,5 × 6,7 cm CHF 28.90 · Gratis Versand ab CHF 50 nach Rabatt · Klarna & TWINT 🇨🇭 🔗 luxestyle.ch/products/mini-…»
- Produkt: Mini-Tischstaubsauger · 17,5 × 6,7 cm (ACTIVE, https://luxestyle.ch/products/mini-tischstaubsauger-17-5-6-7-cm-c321e0, SKU CJJZGJSD00440-White) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-16 17:14 UTC gepostet: https://www.facebook.com/reel/1708071367645077/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-11 07:05 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DgzC33Nvzhf/ · Zwilling: https://facebook.com/reel/1145238824803636
- Text: «Herrenarmbanduhr 👀 «Herrenarmbanduhr mit Lederband und Datumsanzeige» — Für den Alltag mit Lederband und Datumsanzeige. CHF 16.90 · Gratis…»
- Produkt: Herrenarmbanduhr mit Lederband und Datumsanzeige (ACTIVE, https://luxestyle.ch/products/herrenarmbanduhr-mit-lederband-und-datumsanzei-862208, SKU CJ-1713801159904862208) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-11 06:06 UTC gepostet: https://www.instagram.com/reel/DgzC33Nvzhf/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-11 07:05 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1145238824803636 · Zwilling: https://www.instagram.com/reel/DgzC33Nvzhf/
- Text: «Herrenarmbanduhr 👀 «Herrenarmbanduhr mit Lederband und Datumsanzeige» — Für den Alltag mit Lederband und Datumsanzeige. CHF 16.90 · Gratis…»
- Produkt: Herrenarmbanduhr mit Lederband und Datumsanzeige (ACTIVE, https://luxestyle.ch/products/herrenarmbanduhr-mit-lederband-und-datumsanzei-862208, SKU CJ-1713801159904862208) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-11 06:05 UTC gepostet: https://www.facebook.com/reel/1145238824803636/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-10 10:05 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/Dgwy7j_go7Q/ · Zwilling: https://facebook.com/reel/1002391575827348
- Text: «Weihnachtslichterkette 👀 «Weihnachtslichterkette mit roten Blumen und Früchten» — Für gemütliche Festtagsstimmung im Raum sorgt diese Lich…»
- Produkt: Weihnachtslichterkette mit roten Blumen und Früchten (ACTIVE, https://luxestyle.ch/products/weihnachtslichterkette-mit-roten-blumen-und-fr-664064, SKU CJ-1577887693944664064) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-10 09:10 UTC gepostet: https://www.instagram.com/reel/Dgwy7j_go7Q/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-10 10:05 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1002391575827348 · Zwilling: https://www.instagram.com/reel/Dgwy7j_go7Q/
- Text: «Weihnachtslichterkette 👀 «Weihnachtslichterkette mit roten Blumen und Früchten» — Für gemütliche Festtagsstimmung im Raum sorgt diese Lich…»
- Produkt: Weihnachtslichterkette mit roten Blumen und Früchten (ACTIVE, https://luxestyle.ch/products/weihnachtslichterkette-mit-roten-blumen-und-fr-664064, SKU CJ-1577887693944664064) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-10 09:08 UTC gepostet: https://www.facebook.com/reel/1002391575827348/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-09 18:05 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DgvFyI_g0Pz/ · Zwilling: https://facebook.com/reel/4522621264669999
- Text: «USB-Ladeventilator 👀 «Tragbarer USB-Ladeventilator, faltbar, Mini» — Für den schnellen Frischluftschub unterwegs ist der kompakte Mini‑Ven…»
- Produkt: Tragbarer USB-Ladeventilator, faltbar, Mini (ACTIVE, https://luxestyle.ch/products/tragbarer-usb-ladeventilator-faltbar-mini-629760, SKU CJ-1394830874448629760) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-09 17:14 UTC gepostet: https://www.instagram.com/reel/DgvFyI_g0Pz/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-09 18:05 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/4522621264669999 · Zwilling: https://www.instagram.com/reel/DgvFyI_g0Pz/
- Text: «USB-Ladeventilator 👀 «Tragbarer USB-Ladeventilator, faltbar, Mini» — Für den schnellen Frischluftschub unterwegs ist der kompakte Mini‑Ven…»
- Produkt: Tragbarer USB-Ladeventilator, faltbar, Mini (ACTIVE, https://luxestyle.ch/products/tragbarer-usb-ladeventilator-faltbar-mini-629760, SKU CJ-1394830874448629760) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-09 17:13 UTC gepostet: https://www.facebook.com/reel/4522621264669999/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-09 07:05 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/Dgt5Pqmg8zE/ · Zwilling: https://facebook.com/reel/1682113996882994
- Text: «Mini-Getränkekühler 👀 «Mini-Getränkekühler & Tassenwärmer, 400 ml» — Für kalte Getränke im Sommer oder warmen Kaffee im Winter. CHF 43.90 …»
- Produkt: Mini-Getränkekühler & Tassenwärmer, 400 ml (ACTIVE, https://luxestyle.ch/products/mini-getrankekuhler-tassenwarmer-400-ml-950080, SKU CJYD204373001AZ) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-09 06:05 UTC gepostet: https://www.instagram.com/reel/Dgt5Pqmg8zE/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-09 07:05 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1682113996882994 · Zwilling: https://www.instagram.com/reel/Dgt5Pqmg8zE/
- Text: «Mini-Getränkekühler 👀 «Mini-Getränkekühler & Tassenwärmer, 400 ml» — Für kalte Getränke im Sommer oder warmen Kaffee im Winter. CHF 43.90 …»
- Produkt: Mini-Getränkekühler & Tassenwärmer, 400 ml (ACTIVE, https://luxestyle.ch/products/mini-getrankekuhler-tassenwarmer-400-ml-950080, SKU CJYD204373001AZ) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-09 06:05 UTC gepostet: https://www.facebook.com/reel/1682113996882994/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-08 12:05 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/Dgr3Al1ifw9/ · Zwilling: https://facebook.com/reel/2583087015526973
- Text: «Reiseadapter 👀 «Reiseadapter mit USB und Universalsteckdose» — Für Reisen in verschiedene Länder brauchst du einen Adapter, der Stecker au…»
- Produkt: Reiseadapter mit USB und Universalsteckdose (ACTIVE, https://luxestyle.ch/products/reiseadapter-mit-usb-und-universalsteckdose-30c345, SKU CJ-47AA759E-CC74-4068-A235-1) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-08 11:07 UTC gepostet: https://www.instagram.com/reel/Dgr3Al1ifw9/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-08 12:05 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/2583087015526973 · Zwilling: https://www.instagram.com/reel/Dgr3Al1ifw9/
- Text: «Reiseadapter 👀 «Reiseadapter mit USB und Universalsteckdose» — Für Reisen in verschiedene Länder brauchst du einen Adapter, der Stecker au…»
- Produkt: Reiseadapter mit USB und Universalsteckdose (ACTIVE, https://luxestyle.ch/products/reiseadapter-mit-usb-und-universalsteckdose-30c345, SKU CJ-47AA759E-CC74-4068-A235-1) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-08 11:06 UTC gepostet: https://www.facebook.com/reel/2583087015526973/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-07 23:43 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DgqiCukNO8O/ · Zwilling: https://facebook.com/reel/1703109218142810
- Text: «3-Teilig 👀 «Weihnachtsstrumpf-Set 3-Teilig» — Für die festliche Geschenkverteilung am Weihnachtsmorgen bieten grosse Strümpfe viel Platz f…»
- Produkt: Weihnachtsstrumpf-Set 3-Teilig – Santa, Schneemann, Rentier (ACTIVE, https://luxestyle.ch/products/weihnachtsstrumpf-set-3-teilig-santa-schneeman-548800, SKU CJSD127013301AZ) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-07 22:45 UTC gepostet: https://www.instagram.com/reel/DgqiCukNO8O/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-07 23:43 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1703109218142810 · Zwilling: https://www.instagram.com/reel/DgqiCukNO8O/
- Text: «3-Teilig 👀 «Weihnachtsstrumpf-Set 3-Teilig» — Für die festliche Geschenkverteilung am Weihnachtsmorgen bieten grosse Strümpfe viel Platz f…»
- Produkt: Weihnachtsstrumpf-Set 3-Teilig – Santa, Schneemann, Rentier (ACTIVE, https://luxestyle.ch/products/weihnachtsstrumpf-set-3-teilig-santa-schneeman-548800, SKU CJSD127013301AZ) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-07 22:43 UTC gepostet: https://www.facebook.com/reel/1703109218142810/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-06 18:05 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DgnXE-phCHT/ · Zwilling: https://facebook.com/reel/1895609531449127
- Text: «Bausteine für Kinder 👀 «Bausteine für Kindergärten» — Für kreatives Spielen und die Entwicklung der Feinmotorik eignen sich diese Baustein…»
- Produkt: Bausteine für Kindergärten (ACTIVE, https://luxestyle.ch/products/bausteine-fur-kindergarten-874880, SKU CJ-1422790855818874880) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-06 17:11 UTC gepostet: https://www.instagram.com/reel/DgnXE-phCHT/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-06 18:05 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/1895609531449127 · Zwilling: https://www.instagram.com/reel/DgnXE-phCHT/
- Text: «Bausteine für Kinder 👀 «Bausteine für Kindergärten» — Für kreatives Spielen und die Entwicklung der Feinmotorik eignen sich diese Baustein…»
- Produkt: Bausteine für Kindergärten (ACTIVE, https://luxestyle.ch/products/bausteine-fur-kindergarten-874880, SKU CJ-1422790855818874880) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-06 17:11 UTC gepostet: https://www.facebook.com/reel/1895609531449127/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

### WARNUNG · Instagram video · 2026-12-04 21:25 UTC · n/a Aufrufe
- Post: https://www.instagram.com/reel/DgijwvlPIDE/ · Zwilling: https://facebook.com/reel/2041701423453074
- Text: «Tierhülle mit Knopf 👀 «Tierhülle mit Knopf» — Für kalte Wintertage hält dieser Hundekleidungs-Overall dein Tier warm.Der Overall besteht a…»
- Produkt: Tierhülle mit Knopf: Knitted Sweater für kleine Hunde (ACTIVE, https://luxestyle.ch/products/tierhulle-mit-knopf-knitted-sweater-fur-kleine-180224, SKU CJGD112259501AZ) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-04 20:26 UTC gepostet: https://www.instagram.com/reel/DgijwvlPIDE/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-04 21:25 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/2041701423453074 · Zwilling: https://www.instagram.com/reel/DgijwvlPIDE/
- Text: «Tierhülle mit Knopf 👀 «Tierhülle mit Knopf» — Für kalte Wintertage hält dieser Hundekleidungs-Overall dein Tier warm.Der Overall besteht a…»
- Produkt: Tierhülle mit Knopf: Knitted Sweater für kleine Hunde (ACTIVE, https://luxestyle.ch/products/tierhulle-mit-knopf-knitted-sweater-fur-kleine-180224, SKU CJGD112259501AZ) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-04 20:25 UTC gepostet: https://www.facebook.com/reel/2041701423453074/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: FB-API DELETE /{post-id} [Q1]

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
- Produkt: Faltbares Gemüsebrett mit Sieb (ACTIVE, https://luxestyle.ch/products/faltbares-gemusebrett-mit-sieb-f6e204, SKU CJJJCFCF00419-Gray 2pcs) — Zuordnung: Link im Text
- **WARNUNG DOPPEL:** dasselbe Produkt schon am 2026-12-02 09:11 UTC gepostet: https://www.instagram.com/reel/DgcM0PEBgTx/  
  → Vorschlag: Doppelpost: löschen und sauber neu posten. Weg: IG-App/PC (API-Löschen nur mit Facebook-User-Token) [Q2]

### WARNUNG · Facebook video · 2026-12-02 10:05 UTC · n/a Aufrufe
- Post: https://facebook.com/reel/2285891921987515 · Zwilling: https://www.instagram.com/reel/DgcM0PEBgTx/
- Text: «Gemüsebrett mit Sieb 👀 «Faltbares Gemüsebrett mit Sieb» — Für die Zubereitung von Gemüse und das Abspülen von Zutaten bietet das faltbare …»
- Produkt: Faltbares Gemüsebrett mit Sieb (ACTIVE, https://luxestyle.ch/products/faltbares-gemusebrett-mit-sieb-f6e204, SKU CJJJCFCF00419-Gray 2pcs) — Zuordnung: Link im Text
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

### WARNUNG · YouTube video · 2026-11-26 16:29 UTC · n/a Aufrufe
- Post: https://www.youtube.com/shorts/SjyRNk22C1I
- Text: «LED-Garagenleuchte 👀 «Deformierbare LED-Garagenleuchte, 60W» ab CHF 80.90 · Gratis Versand ab CHF 50 · Klarna & TWINT 🇨🇭 🔗 https://luxe…»
- Produkt: Deformierbare LED-Garagenleuchte · 2er- oder 3er-Pack (ACTIVE, https://luxestyle.ch/products/deformierbare-led-garagenleuchte-60w-7122ff, SKU CJ-CJJZSNTH00015-White 60W 3) — Zuordnung: Link im Text
- **WARNUNG PREIS:** veraltet: Caption CHF 80.90 (ab), Shop CHF 29.90–98.90 («Deformierbare LED-Garagenleuchte · 2er- oder 3er-Pack», Zuordnung: Link im Text)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: YouTube Studio (kein YouTube-Token hier) [Q3]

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
- **WARNUNG PREIS:** veraltet: Caption CHF 39.90, Shop CHF 17.90 («Armbanduhr «Rettangolo» – Rechteckig, Unisex», Zuordnung: Ledger kimi-edles-design-trifft-auf-zeitlose-15)  
  → Vorschlag: Caption auf den Shop-Preis korrigieren. Weg: IG-App (API ändert keine Caption) [Q2]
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

### WARNUNG · Facebook bild · 2026-10-26 07:10 UTC · 0 Aufrufe
- Post: https://www.facebook.com/122102579637350792/posts/122148913683350792
- Text: «Das Gebiss, das aus jedem Outfit einen Vampir macht 🧛 Graf-Dracula-Gebiss in Weiss, verkauft im Bündel zu 10 Stück – genug für die ganze G…»
- (+ 2 Hinweise, siehe Hinweis-Liste)
- **WARNUNG VERSAND:** Lieferzeit-Zusage kürzer als die ehrliche Angabe 10–20 Werktage: «weizer Lager, meist in 2–3 Werktagen bei dir Gratis Vers»  
  → Vorschlag: nur stehen lassen, wenn das Produkt ab CH-Lager kommt; sonst Caption korrigieren. Weg: Meta Business Suite (Post stammt von Metricool, API ändert nur eigene Posts) [Q1]

</details>

## Hinweise (gesammelt)

256 Hinweise in 226 Beiträgen — kein Handlungsdruck, aber Muster für die Motoren. Dazu 0 Beiträge mit generischen Reichweiten-Hashtags () — die Bild-Queue ersetzt sie seit 23.09. durch Sach-Tags; bestehende Posts deswegen nicht anfassen.

<details><summary>Liste</summary>

| Plattform | Datum | Aufrufe | Klasse | Hinweis | Post |
|---|---|---:|---|---|---|
| TikTok | 2026-11-23 | 255 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 1/4) | https://www.tiktok.com/@luxestyle.ch/video/7711414095441906977 |
| TikTok | 2026-11-23 | 255 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 2/4) | https://www.tiktok.com/@luxestyle.ch/video/7711414095441906977 |
| TikTok | 2026-11-23 | 255 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 3/4) | https://www.tiktok.com/@luxestyle.ch/video/7711414095441906977 |
| TikTok | 2026-11-23 | 255 | FORMAT | Bild 864×1080 — Breite unter 1080 (Medium 4/4) | https://www.tiktok.com/@luxestyle.ch/video/7711414095441906977 |
| TikTok | 2026-11-22 | 240 | FORMAT | Bild 864×1080 — Breite unter 1080 | https://www.tiktok.com/@luxestyle.ch/video/7711043114382675232 |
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
| Instagram | 2026-11-13 | 54 | FORMAT | Bild 720×831 — Breite unter 1080 (Medium 1/2) | https://www.instagram.com/p/DfrgKNZiF-m/ |
| Instagram | 2026-11-13 | 54 | FORMAT | Bild 720×892 — Breite unter 1080 (Medium 2/2) | https://www.instagram.com/p/DfrgKNZiF-m/ |
| Pinterest | 2026-12-05 | 44 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DghWazPShfM/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587341238/ |
| Instagram | 2026-11-12 | 39 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/Dfpjy_liBHC/ |
| Instagram | 2026-11-15 | 37 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «ktseite. Artikel ab Schweizer Lager: das Lieferdatum st» | https://www.instagram.com/p/DfxD0rljRxX/ |
| Instagram | 2026-11-15 | 33 | FORMAT | Bild 720×720 — Breite unter 1080 (Medium 1/2) | https://www.instagram.com/p/DfwhWf3DeS1/ |
| Instagram | 2026-11-15 | 33 | FORMAT | Bild 720×720 — Breite unter 1080 (Medium 2/2) | https://www.instagram.com/p/DfwhWf3DeS1/ |
| Pinterest | 2026-11-28 | 29 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgQ-vCLis3n/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586796814/ |
| Pinterest | 2026-11-27 | 25 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgNf7UVCNjN/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586716288/ |
| Instagram | 2026-11-26 | 24 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgNyr0oiFM9/ |
| Instagram | 2026-11-28 | 22 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgTHJ9yCCRT/ |
| Instagram | 2026-11-24 | 22 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgI_hZMiihx/ |
| Pinterest | 2026-11-29 | 22 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgRphq3jUIx/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586881918/ |
| Pinterest | 2026-11-22 | 22 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgA_KbCHL02/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586321122/ |
| Instagram | 2026-11-30 | 21 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgYFqb5lZPx/ |
| Instagram | 2026-11-29 | 19 | DOPPEL | gleiche Warengruppe «ohrringe» 72 h nach https://www.instagram.com/p/DgNyr0oiFM9/ (Raster wirkt doppelt) | https://www.instagram.com/p/DgVmcfAioRl/ |
| Instagram | 2026-11-25 | 19 | FORMAT | Bild 1024×1024 — Breite unter 1080 | https://www.instagram.com/p/DgLkcbbih2p/ |
| Instagram | 2026-11-26 | 18 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgNJQ9pCJI8/ |
| Instagram | 2026-12-01 | 17 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgZEQyyilB2/ |
| Pinterest | 2026-12-07 | 17 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgnXE-phCHT/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587513002/ |
| Instagram | 2026-12-01 | 16 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgaarpGiAVj/ |
| Instagram | 2026-11-29 | 16 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgUOcRLCsYg/ |
| Instagram | 2026-11-28 | 14 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgRphq3jUIx/ |
| Instagram | 2026-11-26 | 14 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgMY9TnCEZ0/ |
| Instagram | 2026-11-25 | 14 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgKPvmNjXWe/ |
| Instagram | 2026-11-28 | 13 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgSdfKfiJra/ |
| Instagram | 2026-11-27 | 13 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgQCc6Nip3r/ |
| Instagram | 2026-11-27 | 13 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgOuiH0Cub1/ |
| Pinterest | 2026-12-03 | 11 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgcM0PEBgTx/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587190288/ |
| Facebook | 2026-11-07 | 9 | FORMAT | Bild 899×900 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2) | https://www.facebook.com/122102579637350792/posts/122151676791350792 |
| Facebook | 2026-11-07 | 9 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 2/2) | https://www.facebook.com/122102579637350792/posts/122151676791350792 |
| Instagram | 2026-11-25 | 8 | FORMAT | Bild 720×720 — Breite unter 1080 | https://www.instagram.com/p/DgJlSVjij_s/ |
| Facebook | 2026-11-13 | 8 | FORMAT | Bild 810×935 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2) | https://www.facebook.com/122102579637350792/posts/122152968393350792 |
| Facebook | 2026-11-13 | 8 | FORMAT | Bild 749×928 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 2/2) | https://www.facebook.com/122102579637350792/posts/122152968393350792 |
| Pinterest | 2026-12-05 | 8 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgijwvlPIDE/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587341151/ |
| Pinterest | 2026-12-02 | 8 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/Dgah9yYp20j/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587117193/ |
| Pinterest | 2026-11-28 | 8 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgQCc6Nip3r/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586796813/ |
| Pinterest | 2026-11-23 | 8 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgDj-JsDr5m/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586407000/ |
| Pinterest | 2026-11-23 | 7 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgDMUNDCrB5/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586406453/ |
| Pinterest | 2026-12-04 | 6 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgejbNOAILN/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587267281/ |
| Pinterest | 2026-11-30 | 6 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgVHx26iKJ3/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586968344/ |
| Pinterest | 2026-11-25 | 6 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgIWW9DiPuy/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586563151/ |
| Facebook | 2026-11-12 | 5 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) | https://www.facebook.com/122102579637350792/posts/122152805613350792 |
| Pinterest | 2026-12-09 | 5 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgttbrdCHER/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587666968/ |
| Pinterest | 2026-12-06 | 5 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/Dgj-bYLh2DH/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587428910/ |
| Pinterest | 2026-11-30 | 5 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgVOH0LiMFj/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586968346/ |
| Pinterest | 2026-11-25 | 5 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgH2wQqCM9D/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586563145/ |
| Facebook | 2026-11-08 | 4 | FORMAT | Bild 910×903 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2) | https://www.facebook.com/122102579637350792/posts/122151902703350792 |
| Pinterest | 2026-12-17 | 4 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DhBcKBRkSrL/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588291240/ |
| Pinterest | 2026-11-30 | 4 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgVmcfAioRl/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586968345/ |
| Facebook | 2026-11-11 | 3 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2) | https://www.facebook.com/122102579637350792/posts/122152554969350792 |
| Facebook | 2026-11-11 | 3 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 2/2) | https://www.facebook.com/122102579637350792/posts/122152554969350792 |
| Facebook | 2026-11-10 | 3 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «3451 · CHF 45.90 Ab Schweizer Lager · Lieferdatum beim» | https://www.facebook.com/122102579637350792/posts/122152413699350792 |
| Facebook | 2026-11-10 | 3 | FORMAT | Bild 896×896 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2) | https://www.facebook.com/122102579637350792/posts/122152413699350792 |
| Facebook | 2026-11-10 | 3 | FORMAT | Bild 896×489 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 2/2) | https://www.facebook.com/122102579637350792/posts/122152413699350792 |
| Facebook | 2026-10-27 | 3 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «t für Samstag: 🇨🇭 Versand ab Schweizer Lager, meist in 2» | https://www.facebook.com/122102579637350792/posts/122149221183350792 |
| Pinterest | 2026-12-12 | 3 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/Dg0IC2iwKrx/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587899750/ |
| Pinterest | 2026-12-11 | 3 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/Dgy4Ij_l86t/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587822499/ |
| Pinterest | 2026-12-05 | 3 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgitV62lZs4/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587340828/ |
| Pinterest | 2026-11-30 | 3 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgUOcRLCsYg/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586968342/ |
| Pinterest | 2026-11-25 | 3 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgH4AiPCMye/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586563148/ |
| Pinterest | 2026-11-25 | 3 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgJlSVjij_s/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586563143/ |
| Pinterest | 2026-11-25 | 3 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgI_hZMiihx/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586563142/ |
| Facebook | 2026-11-15 | 2 | FORMAT | Bild 750×750 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2) | https://www.facebook.com/122102579637350792/posts/122153363619350792 |
| Facebook | 2026-11-15 | 2 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 2/2) | https://www.facebook.com/122102579637350792/posts/122153363619350792 |
| Facebook | 2026-11-11 | 2 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «ktage, der Panda ab Schweizer Lager. Versand CHF 7, ab» | https://www.facebook.com/reel/1020905711027186/ |
| Facebook | 2026-11-03 | 2 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 1/2) | https://www.facebook.com/122102579637350792/posts/122150671701350792 |
| Facebook | 2026-11-03 | 2 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) (Medium 2/2) | https://www.facebook.com/122102579637350792/posts/122150671701350792 |
| Facebook | 2026-10-27 | 2 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «g vor Samstag: 🇨🇭 Versand ab Schweizer Lager, meist in 2» | https://www.facebook.com/122102579637350792/posts/122149125927350792 |
| Pinterest | 2026-12-13 | 2 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/Dg19vwhzElZ/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587985438/ |
| Pinterest | 2026-12-12 | 2 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgzC33Nvzhf/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587899482/ |
| Pinterest | 2026-12-11 | 2 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/Dgwy7j_go7Q/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587822708/ |
| Pinterest | 2026-12-10 | 2 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/Dgt5Pqmg8zE/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587746342/ |
| Pinterest | 2026-12-10 | 2 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgwSrFEDHhY/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587744963/ |
| Pinterest | 2026-12-08 | 2 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgqtX73F2Xh/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587589084/ |
| Pinterest | 2026-12-03 | 2 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgdiYBFFXMF/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587189838/ |
| Pinterest | 2026-11-29 | 2 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgTHJ9yCCRT/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586881921/ |
| Pinterest | 2026-11-29 | 2 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgSdfKfiJra/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586881920/ |
| Pinterest | 2026-11-27 | 2 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgNyr0oiFM9/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586716284/ |
| Pinterest | 2026-11-26 | 2 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgKLDwFhH2H/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586639385/ |
| Pinterest | 2026-11-26 | 2 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgK5-yeiEgG/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586638117/ |
| Pinterest | 2026-11-25 | 2 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgItj4-EyCB/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586563362/ |
| Pinterest | 2026-11-24 | 2 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgFQ3QejYQi/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586487285/ |
| Facebook | 2026-11-15 | 1 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «ktseite. Artikel ab Schweizer Lager: das Lieferdatum st» | https://www.facebook.com/122102579637350792/posts/122153422575350792 |
| Facebook | 2026-11-11 | 1 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «Werktage. Nr. 4 ab Schweizer Lager, das Lieferdatum st» | https://www.facebook.com/122102579637350792/posts/122152600473350792 |
| Facebook | 2026-11-04 | 1 | FORMAT | Bild 800×800 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) | https://www.facebook.com/122102579637350792/posts/122151029181350792 |
| Facebook | 2026-10-30 | 1 | FORMAT | Bild 1000×1000 — Breite unter 1080 (grösste Fassung, die Facebook gespeichert hat) | https://www.facebook.com/122102579637350792/posts/122149890765350792 |
| Facebook | 2026-10-28 | 1 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «CHF 26.90 🇨🇭 Ab Schweizer Lager: kommt nach Hallowe» | https://www.facebook.com/122102579637350792/posts/122149460091350792 |
| Facebook | 2026-10-28 | 1 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «te. CHF 55.90 🇨🇭 Versand ab Schweizer Lager, meist in 2» | https://www.facebook.com/122102579637350792/posts/122149359501350792 |
| Facebook | 2026-10-26 | 1 | VERSAND | Versand «aus der Schweiz» zugesagt, Lieferant nicht zuordenbar: «amstag klappt: 🇨🇭 Versand ab Schweizer Lager, meist in 2» | https://www.facebook.com/122102579637350792/posts/122149007373350792 |
| Pinterest | 2026-12-15 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/Dg6_fI9DXmz/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588141992/ |
| Pinterest | 2026-12-15 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/Dg4YwZSjYD2/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588141989/ |
| Pinterest | 2026-12-10 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgvFyI_g0Pz/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587745813/ |
| Pinterest | 2026-12-09 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/Dgr3Al1ifw9/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587668059/ |
| Pinterest | 2026-12-08 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgqiCukNO8O/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587589975/ |
| Pinterest | 2026-12-07 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgmRydShU_S/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587513208/ |
| Pinterest | 2026-12-07 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgnQUBBCAKs/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587512550/ |
| Pinterest | 2026-12-04 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DgfpCrchlJQ/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587267079/ |
| Pinterest | 2026-11-29 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgSpF06DTWY/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586881926/ |
| Pinterest | 2026-11-28 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgQEsKDCokn/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586796815/ |
| Pinterest | 2026-11-27 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgOuiH0Cub1/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586716285/ |
| Pinterest | 2026-11-27 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgMY9TnCEZ0/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586716282/ |
| Pinterest | 2026-11-26 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgKkbdmjSN9/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586638122/ |
| Pinterest | 2026-11-26 | 1 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgLkcbbih2p/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645586638121/ |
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
| Pinterest | 2026-11-22 | n/a | FORMAT | Bild 1000×1500 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645586374437 |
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
| Pinterest | 2026-12-22 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 470390313) |
| Pinterest | 2026-12-17 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645588342288 |
| Pinterest | 2026-12-18 | n/a | FORMAT | Bild 749×670 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645588392251 |
| Pinterest | 2026-12-19 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645588472688 |
| Pinterest | 2026-12-19 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645588483517 |
| Pinterest | 2026-12-20 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645588556522 |
| Pinterest | 2026-12-18 | n/a | FORMAT | Bild 723×706 — Breite unter 1080 | https://www.pinterest.es/pin/1111333645588422082 |
| Pinterest | 2026-12-22 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 471676854) |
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
| Pinterest | 2026-12-27 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 477090941) |
| Pinterest | 2026-12-27 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 477177718) |
| Pinterest | 2026-12-27 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 477349571) |
| Pinterest | 2026-12-27 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 477494764) |
| Pinterest | 2026-12-25 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 477599961) |
| Pinterest | 2026-12-25 | n/a | FORMAT | Bild 1000×1000 — Breite unter 1080 | (geplant, Metricool 477601010) |
| Pinterest | 2026-12-25 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 477601569) |
| Pinterest | 2026-12-26 | n/a | FORMAT | Bild 1000×1000 — Breite unter 1080 | (geplant, Metricool 477602365) |
| Pinterest | 2026-12-28 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 478565341) |
| Pinterest | 2026-12-28 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 478835406) |
| Pinterest | 2026-12-28 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 479103702) |
| Pinterest | 2026-12-28 | n/a | FORMAT | Bild 800×800 — Breite unter 1080 | (geplant, Metricool 479404800) |
| Pinterest | 2026-12-20 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DhIMs0VhuOr/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588527637/ |
| Pinterest | 2026-12-20 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DhJKjQ5lvzI/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588527166/ |
| Pinterest | 2026-12-19 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DhGe1FtPEF7/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588446361/ |
| Pinterest | 2026-12-19 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DhE9naaBG6z/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588446223/ |
| Pinterest | 2026-12-19 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DhFn51CT8wX/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588446068/ |
| Pinterest | 2026-12-19 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DhGlv38l4q5/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588445814/ |
| Pinterest | 2026-12-18 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DhDDHKsThS3/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588367249/ |
| Pinterest | 2026-12-18 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DhEA_KqkS_R/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588366516/ |
| Pinterest | 2026-12-17 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/DhBHZTOhpuu/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588291659/ |
| Pinterest | 2026-12-16 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/Dg9q6FfOTSB/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588217880/ |
| Pinterest | 2026-12-16 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/Dg-5389wKIM/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588217623/ |
| Pinterest | 2026-12-16 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/Dg9lSWdjc1l/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588217390/ |
| Pinterest | 2026-12-15 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/Dg7GGraqdom/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588142222/ |
| Pinterest | 2026-12-15 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/reel/Dg5mJSETff8/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645588142182/ |
| Pinterest | 2026-12-13 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/Dg1y3ssEeth/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587984679/ |
| Pinterest | 2026-12-02 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgaarpGiAVj/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587116349/ |
| Pinterest | 2026-12-02 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgaT_P-CGQ3/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587116350/ |
| Pinterest | 2026-12-01 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgXqHYvisk0/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587044144/ |
| Pinterest | 2026-12-01 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgZEQyyilB2/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587044143/ |
| Pinterest | 2026-12-01 | 0 | DIREKTLINK | Pin verlinkt https://www.instagram.com/p/DgWoP7biIzA/ statt einer Produktseite | https://www.pinterest.com/pin/1111333645587044141/ |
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

Auf Facebook ist ein Link in der Beschreibung klickbar; «Link in Bio» verschenkt dort den Klick. 85 Beiträge ohne `luxestyle.ch/products/…`. Vorschlag: künftige FB-Beiträge mit Produktlink (Poster), bestehende nur bei Beiträgen mit Reichweite nachtragen — Weg: FB-API POST /{post-id} message=… [Q1]

<details><summary>Liste</summary>

- 2026-11-04 09:04 UTC · 211 Aufrufe · https://www.facebook.com/reel/2924566081262394/ · «Die Wasserwellen-Lampe taucht den Raum in warmes, bewegtes …» · App: Metricool
- 2026-11-05 17:11 UTC · 97 Aufrufe · https://www.facebook.com/reel/1651496333243305/ · «Wasser, das zu schweben scheint. 💧 Beim Anti-Gravitations-…» · App: Metricool
- 2026-11-07 17:09 UTC · 87 Aufrufe · https://www.facebook.com/reel/908936765536062/ · «Wassersäulen, die leuchten. 🎶 Der LED-Wasser-Speaker lässt…» · App: Metricool
- 2026-11-11 19:06 UTC · 53 Aufrufe · https://www.facebook.com/reel/1441367000897943/ · «Eine Rose im Glascover mit warmem LED-Licht. 🌹 In sechs Fa…» · App: Metricool
- 2026-11-12 09:06 UTC · 23 Aufrufe · https://www.facebook.com/reel/1436435851997086/ · «Wellen aus Licht an der Wand. 🌊 Die Projektionsleuchte wir…» · App: Metricool
- 2026-11-14 14:03 UTC · 13 Aufrufe · https://www.facebook.com/reel/2152756682106461/ · «Wichtelgeschenk für sie gesucht? 🎁 Geflochtenes Leder in S…» · App: Metricool
- 2026-11-17 19:04 UTC · 10 Aufrufe · https://www.facebook.com/reel/1810576186820157/ · «Zucchini wird zu Spiralen. 🥒 Der 3-in-1 Gemüsehobel hobelt…» · App: Metricool
- 2026-11-07 10:02 UTC · 9 Aufrufe · https://www.facebook.com/122102579637350792/posts/122151676791350792 · «Wichteln steht an und du suchst etwas für einen gemütlichen…» · App: Metricool
- 2026-11-06 09:04 UTC · 9 Aufrufe · https://www.facebook.com/reel/4144146969049814/ · «Funkelnd, leicht und zeitlos: das Tennisarmband mit Zirkon.…» · App: Metricool
- 2026-11-13 11:15 UTC · 8 Aufrufe · https://www.facebook.com/122102579637350792/posts/122152968393350792 · «Ein Plüschtier für Kinder ab 3 Jahren? 🐧 Der Plüsch Kaiser…» · App: Metricool
- 2026-11-18 09:06 UTC · 6 Aufrufe · https://www.facebook.com/reel/1170411215638982/ · «Knoblauch und Zwiebeln per Druck hacken: der Knoblauch- und…» · App: Metricool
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
- 2026-11-29 16:06 UTC · 1 Aufrufe · https://www.facebook.com/122102579637350792/posts/122156664609350792 · «Rot, Blau, Schwarz, Dunkelgrau oder Silber? 💳 Das Kartenet…» · App: Metricool
- 2026-11-27 16:07 UTC · 1 Aufrufe · https://www.facebook.com/122102579637350792/posts/122156186031350792 · «Fünf Wichtel für deine Weihnachtsdeko 🎄 Die Weihnachts-Plü…» · App: Metricool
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
- 2026-11-28 16:04 UTC · 0 Aufrufe · https://www.facebook.com/122102579637350792/posts/122156414337350792 · «Warmlicht, Farblicht oder ganz ohne Licht: welche nimmst du…» · App: Metricool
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
- 2026-11-22 17:00 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/122154980013350792 · «Was liegt bei dir unter dem Baum, bevor die Geschenke komme…»
- 2026-11-23 17:00 UTC · n/a Aufrufe · https://facebook.com/122108214291350792/posts/122155212573350792 · «Schneemann, Elch oder Weihnachtsmann: wer sitzt bei dir mit…»
- 2026-11-22 20:30 UTC · n/a Aufrufe · https://facebook.com/reel/1159321203228440 · «Wassersäulen, die leuchten. 🎶 Der LED-Wasser-Speaker lässt…»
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

- Preis ohne sichere Produktzuordnung (77): https://www.instagram.com/p/DgWoP7biIzA/ · https://www.instagram.com/p/DgVOH0LiMFj/ · https://www.instagram.com/p/DgSpF06DTWY/ · https://www.instagram.com/p/DgSdfKfiJra/ · https://www.instagram.com/p/DgQEsKDCokn/ · https://www.instagram.com/p/DgNf7UVCNjN/ · https://www.instagram.com/p/DgLCN9uCEQ2/ · https://www.instagram.com/p/DgIWW9DiPuy/ · https://www.instagram.com/p/DgH2wQqCM9D/ · https://www.instagram.com/p/DgFQ3QejYQi/ · https://www.instagram.com/p/DgDMUNDCrB5/ · https://www.instagram.com/p/DfzospyCESH/ · https://www.instagram.com/reel/DfuYIc7gPGV/ · https://www.instagram.com/p/Dfpjy_liBHC/ · https://www.facebook.com/122102579637350792/posts/122156664609350792 · https://www.facebook.com/122102579637350792/posts/122156414337350792 · https://www.facebook.com/122102579637350792/posts/122156186031350792 · https://www.facebook.com/122102579637350792/posts/122155926693350792 · https://www.facebook.com/122102579637350792/posts/122155692591350792 · https://www.facebook.com/122102579637350792/posts/122155461849350792 · https://www.facebook.com/122102579637350792/posts/122155212573350792 · https://www.facebook.com/122102579637350792/posts/122154980043350792 · https://www.facebook.com/122102579637350792/posts/122154525537350792 · https://www.facebook.com/122102579637350792/posts/122154278445350792 · https://www.facebook.com/122102579637350792/posts/122154064431350792 …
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
