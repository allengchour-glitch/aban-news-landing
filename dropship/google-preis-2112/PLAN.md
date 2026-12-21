# Google-Vergleichspreis 21.12.2026 — Plan (automatisch, `automation/google_preis_2112.py`)

Stand 2026-12-21T17:40:30Z. Quelle: HYPD merchant_center_get_price_competitiveness, Konto 5797470070, Bericht CH, 5 Seiten à 250, 1243 Zeilen (de 430, fr 419, it 394), 462 Angebote. Schwellen: Ziel ≤ 0.99 × Vergleichspreis, Senkung 5%–25%, Anker ≤ 3 ×, Deckel 20/Tag. Nur CJ-Ware; Fortura, CH-Lager, Sperrklassen, Streichpreise nie.

- Angebote mit Vergleichspreis: **462** · Klassen A 57, B 4, C 32, D 364, – 5.
- Plan: aus 5, klein 1, melden 397, ok 57, senken 2.
- Zu senken: **2** Varianten in 2 Produkten (davon Wertleiter 0), Preise zusammen CHF -14.00, Nettomarge je verkauftes Stück zusammen CHF -13.38 (Gratisversand, ohne Code, heutiger EK).

**Scharf 2026-12-21T17:40:30Z:** ok 2. Sicherung `dropship/google-preis-2112/sicherung_*.jsonl`, Ledger `dropship/google-preis-2112/ledger.tsv`, Rückweg `SCHARF=1 python3 automation/google_preis_2112.py --zurueck`.

## Bereits gesenkt (Ledger, nicht zurückgesetzt): 6 Varianten, Preise zusammen CHF -47.00

| Zeit | Produkt | Variante | Art | alt | neu | EK | Boden | Vergleich |
|---|---|---|---|---|---|---|---|---|
| 2026-12-21T17:20:41Z | bobo-bird-holz-quarzuhr-fur-damen-und-herren-7c3a5c | 67790121501063 | benchmark | 51.90 | 45.90 | 33.11 | 41.90 | 47.03 |
| 2026-12-21T17:20:41Z | bobo-bird-holz-quarzuhr-fur-damen-und-herren-7c3a5c | 67790121435527 | wertleiter | 51.90 | 45.90 | 33.11 | 41.90 | 47.03 |
| 2026-12-21T17:20:41Z | bobo-bird-holz-quarzuhr-fur-damen-und-herren-7c3a5c | 67790121468295 | wertleiter | 51.90 | 45.90 | 33.11 | 41.90 | 47.03 |
| 2026-12-21T17:20:41Z | whac-a-mole-holzspielzeug-fur-katzen-944896 | 67948226871687 | benchmark | 70.90 | 55.90 | 37.52 | 46.90 | 56.48 |
| 2026-12-21T17:40:30Z | gamesir-x2-type-c-bluetooth-gamepad-134272 | 67874178204039 | benchmark | 72.90 | 66.90 | 50.43 | 62.90 | 68.48 |
| 2026-12-21T17:40:30Z | toolkitrc-c4-uav-lipo-balance-ladegerat-616700 | 56008103592321 | benchmark | 41.90 | 33.90 | 24.48 | 32.90 | 34.94 |

## Senken (offen)

| Produkt | Variante | Art | Preis | EK | Boden | Vergleich | Ziel | Senkung | Netto/Stück |
|---|---|---|---|---|---|---|---|---|---|
| [ToolkitRC C4 UAV LiPo Balance-Ladegerät](https://luxestyle.ch/products/toolkitrc-c4-uav-lipo-balance-ladegerat-616700) | Default Title | benchmark | 41.90 | 24.48 | 32.90 | 34.94 | 33.90 | −19.1% | 15.28 → 7.63 |
| [GameSir X2 Type-C Bluetooth Gamepad](https://luxestyle.ch/products/gamesir-x2-type-c-bluetooth-gamepad-134272) | Bluetooth-Version | benchmark | 72.90 | 50.43 | 62.90 | 68.48 | 66.90 | −8.2% | 18.96 → 13.23 |

## Klasse B, aber gesperrt/gemeldet (2)

| Produkt | SKU | Preis | EK | Boden | Vergleich | Grund |
|---|---|---|---|---|---|---|
| Kabelloser Glättungskamm mit Anionen, portabel & anti-B | CJYD234406303C | 99.90 | 52.66 | 65.90 | 70.84 | Senkung 30% > 25% — Vergleichsprodukt von Hand prüfen |
| Strassbesetztes, ausziehbares Haustier-Geschirr | CJJJCWGY03012- | 25.90 | 12.7 | 20.90 | 25.55 | Senkung 3.9% < 5% |

## Klasse C (Boden über 0,99 × Vergleichspreis, unter dem Preis) — nur gemeldet (32)

| Produkt | SKU | Preis | EK | Boden | Vergleich | Grund |
|---|---|---|---|---|---|---|
| Claas Lexion 780 Terra Trac Mähdrescher | fortura-02119 | 136.90 | 89.94 | 129.90 | 75.37 | Klasse C: Boden 129.90 > 0.99 × Vergleichspreis (74.62) — nur melden |
| BRUDER Scania 560R Berge | fortura-03553 | 135.00 | 89.29 | 128.90 | 78.89 | Klasse C: Boden 128.90 > 0.99 × Vergleichspreis (78.10) — nur melden |
| Scania Super 560R Liebherr Kran-LKW mit Light & Sound M | fortura-03571 | 139.90 | 91.78 | 131.90 | 82.61 | Klasse C: Boden 131.90 > 0.99 × Vergleichspreis (81.78) — nur melden |
| Scania Super 560R Tiertransport-LKW mit 1 Rind | fortura-03548 | 103.90 | 71.02 | 102.90 | 62.02 | Klasse C: Boden 102.90 > 0.99 × Vergleichspreis (61.40) — nur melden |
| MACK Granite Feuerwehr mit Drehleiter, Wasserpumpe + L& | fortura-02821 | 151.90 | 99.13 | 142.90 | 91.40 | Klasse C: Boden 142.90 > 0.99 × Vergleichspreis (90.49) — nur melden |
| DM30 Gaming-Mikrofon für Esports | CJMK163233003C | 88.90 | 67.56 | 84.90 | 54.95 | Klasse C: Boden 84.90 > 0.99 × Vergleichspreis (54.40) — nur melden |
| Volvo A60H Dumper | fortura-02455 | 104.50 | 71.45 | 103.90 | 65.21 | Klasse C: Boden 103.90 > 0.99 × Vergleichspreis (64.56) — nur melden |
| John Deere 9620RX mit Raupenlaufwerk | fortura-04055 | 120.90 | 80.97 | 116.90 | 75.52 | Klasse C: Boden 116.90 > 0.99 × Vergleichspreis (74.77) — nur melden |
| BRUDER Mack Granite Berge | fortura-02831 | 146.90 | 95.88 | 137.90 | 92.61 | Klasse C: Boden 137.90 > 0.99 × Vergleichspreis (91.69) — nur melden |
| BRUDER MAN TGS Muell-LKW | fortura-03760 | 99.00 | 68.21 | 98.90 | 62.69 | Klasse C: Boden 98.90 > 0.99 × Vergleichspreis (62.06) — nur melden |
| Mini-Tasche für CCD-Kameras | CJYD271343204D | 22.90 | 9.7 | 17.90 | 14.86 | Klasse C: Boden 17.90 > 0.99 × Vergleichspreis (14.71) — nur melden |
| Scania Super 560R UPS Logistik-LKW mit Mitnahmestapler | fortura-03582 | 111.50 | 75.56 | 109.90 | 72.85 | Klasse C: Boden 109.90 > 0.99 × Vergleichspreis (72.12) — nur melden |
| Cat grosser Kettendozer | fortura-02452 | 102.50 | 70.27 | 101.90 | 67.17 | Klasse C: Boden 101.90 > 0.99 × Vergleichspreis (66.50) — nur melden |
| Scania Super 560R Feuerwehr mit Drehleiter, Wasserpumpe | fortura-03591 | 136.90 | 89.94 | 129.90 | 90.37 | Klasse C: Boden 129.90 > 0.99 × Vergleichspreis (89.47) — nur melden |
| Scania Super 560R Abschlepp-LKW mit Light & Sound Modul | fortura-03552 | 123.90 | 82.8 | 119.90 | 82.57 | Klasse C: Boden 119.90 > 0.99 × Vergleichspreis (81.74) — nur melden |
| RAM 250 Power Wagon und BRUDER Roadster Racing Team | fortura-02504 | 104.90 | 71.35 | 103.90 | 71.33 | Klasse C: Boden 103.90 > 0.99 × Vergleichspreis (70.62) — nur melden |
| BRUDER RAM 2500 Polizei Pickup | fortura-02507 | 124.90 | 83.35 | 119.90 | 85.17 | Klasse C: Boden 119.90 > 0.99 × Vergleichspreis (84.32) — nur melden |
| BRUDER MAN TGA Tieflader | fortura-02774 | 110.90 | 74.7 | 107.90 | 78.13 | Klasse C: Boden 107.90 > 0.99 × Vergleichspreis (77.35) — nur melden |
| Flower Knows Unicorn Relief Puder-Blush | CJCZ166564703C | 35.90 | 18.22 | 29.90 | 25.32 | Klasse C: Boden 29.90 > 0.99 × Vergleichspreis (25.07) — nur melden |
| MACK Granite Holztransport LKW, Ladekran, Greifer + 3 B | fortura-02824 | 113.90 | 76.86 | 110.90 | 80.66 | Klasse C: Boden 110.90 > 0.99 × Vergleichspreis (79.85) — nur melden |
| WORX/Vickers Elektro-Schraubendreher | CJJZGJSD00567- | 51.90 | 36.55 | 45.90 | 36.89 | Klasse C: Boden 45.90 > 0.99 × Vergleichspreis (36.52) — nur melden |
| BRUDER MAN TGS Kran-LKW | fortura-03771 | 101.90 | 69.51 | 100.90 | 74.54 | Klasse C: Boden 100.90 > 0.99 × Vergleichspreis (73.79) — nur melden |
| Prinoth Pistenraupe Leitwolf | fortura-02545 | 118.90 | 79.45 | 114.90 | 87.19 | Klasse C: Boden 114.90 > 0.99 × Vergleichspreis (86.32) — nur melden |
| Raspberry Pi 3 Model B+ Einplatinencomputer | CJ-14169891972 | 64.90 | 42.3 | 52.90 | 48.23 | Klasse C: Boden 52.90 > 0.99 × Vergleichspreis (47.75) — nur melden |
| MACK Granite Liebherr Kran-LKW | fortura-02818 | 150.90 | 98.26 | 140.90 | 114.88 | Klasse C: Boden 140.90 > 0.99 × Vergleichspreis (113.73) — nur melden |
| OneMo Kamera-Umhängetasche 7L/11L | CJYD224612101A | 112.90 | 82.09 | 105.90 | 86.73 | Klasse C: Boden 105.90 > 0.99 × Vergleichspreis (85.86) — nur melden |
| MAN TGS Abschlepp-LKW mit BRUDER Roadster und Light & S | fortura-03750 | 119.50 | 82.16 | 118.90 | 94.27 | Klasse C: Boden 118.90 > 0.99 × Vergleichspreis (93.33) — nur melden |
| OneMo Kamera-Umhängetasche 7L/11L | CJYD224612102B | 116.90 | 85.07 | 109.90 | 96.17 | Klasse C: Boden 109.90 > 0.99 × Vergleichspreis (95.21) — nur melden |
| Plüsch Bär braun 40 cm | fortura-25459 | 73.00 | 49.73 | 72.90 | 62.27 | Klasse C: Boden 72.90 > 0.99 × Vergleichspreis (61.65) — nur melden |
| Plüsch Husky mit Geschirr 62 cm | fortura-17867 | 98.00 | 63.78 | 92.90 | 87.22 | Klasse C: Boden 92.90 > 0.99 × Vergleichspreis (86.35) — nur melden |
| Milk Skin Care 5-teiliges Feuchtigkeitspflege-Set | CJ-24110608262 | 29.90 | 20.62 | 28.90 | 26.74 | Klasse C: Boden 28.90 > 0.99 × Vergleichspreis (26.47) — nur melden |
| Plüsch Hund Australian Shepherd | fortura-33514 | 88.90 | 58.05 | 84.90 | 79.71 | Klasse C: Boden 84.90 > 0.99 × Vergleichspreis (78.91) — nur melden |

## Ausgelassen (5)

| Produkt | SKU | Preis | EK | Boden | Vergleich | Grund |
|---|---|---|---|---|---|---|
| Whac-a-mole Holzspielzeug für Katzen / LuxeStyle CH |  | 69.90 | — | — | 56.48 | Variante gibt es nicht mehr |
| Interaktives Projektionsspielzeug für Hund und Katze /  |  | 27.90 | — | — | 36.02 | Variante gibt es nicht mehr |
| Pinlo Toaster / LuxeStyle CH |  | 35.90 | — | — | 50.32 | Variante gibt es nicht mehr |
| Matcha Schale und Zubehör Set / LuxeStyle CH |  | 35.90 | — | — | 59.99 | Variante gibt es nicht mehr |
| Isolierflasche Edelstahl 500 ml / LuxeStyle CH |  | 18.90 | — | — | 31.60 | Variante gibt es nicht mehr |

Klasse D (Boden ≥ Preis, schon zum Boden über dem Vergleichspreis): 364 Angebote, davon Fortura 357 — nur gezählt.

