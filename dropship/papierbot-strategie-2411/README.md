# Papierbot-Strategie 24.11.2026 (nur Spielgeld, nichts Echtes)

Auftrag des Besitzers: 1000 Papiergeld, freie Grösse, «deine beste Strategie», Daten aus dem Netz analysieren. **Auslegung (meine, nicht bestätigt).**

## Ergebnis in einem Satz
Keine Strategie mit Handel im Minutentakt hält die Gebühren; die einzige belegte Regel ist «Bitcoin nur über dem 100-Tage-Schnitt, sonst Cash» (wenige Trades im Jahr).

## GEMESSEN (24.11.2026)
- **Minutenprofil (13 Märkte, 1 Tag, Spread 2 bp angenommen):** aktuelles Profil `scalping-aggressiv-v1` 3 Trades, Netto +0,01; lockeres Profil (Spread 8 bp, Volumen 0, Kosten/ATR 2, Netto-RR 1) 810 Trades, 25 % Treffer, Gebühren 81, Netto −129 USDT. Mehr Trades = mehr Verlust.
- **Tageskerzen 2019–2025, 30 Coins, 0 Lücken** (`daten_holen.mjs`, `backtest.mjs`, Kosten 0,15 % je Seite; Stress 0,30 %). Je Kalenderjahr: Bitcoin halten +302/+58/−65/+154/+112/−7 % (2020–2025); Bitcoin über SMA100 sonst Cash +166/+74/−21/+81/+56/+3 %, Verlauf +1050 % bei max. Rückgang 39 % (halten: +751 %, 77 %). Stress 0,30 %: +902 %. SMA 50 bis 200 verhalten sich ähnlich (`empfindlichkeit.mjs`).
- **Kontrollen:** Zufalls-Signal −98 %; Signal mit Zukunftsdaten absurd gut (Messgerät erkennt Mogeln).
- **Verworfen:** Long/Short je Coin (+102 % bei 79 % Rückgang), Querschnitts-Momentum und Donchian 50/20 (riesige Zahlen nur durch 2021 und die heute gelisteten Coins, 2025 −44 bzw. −53 %: Survivorship-Verdacht).

## Recherche (Behauptungen, nur Suchauszüge gelesen, Unteragent Sonnet)
Zeitreihen-Trend halten laut mehreren Preprints (Zarattini/Pagani/Barbon SSRN 5209907, Autoren bei einer Vermögensverwaltung); Querschnitts-Momentum schwach (Replikation CTREND: Sharpe 0,01); Funding-Carry komprimiert, 2025 evtl. negativ; Fear&Greed ohne belastbare Studie; zur Short-Seite nichts Sauberes.

## Ungemessen
Nur Bitcoin und 7 Jahre (wenige Zyklen); Gebühr/Rutschen angenommen; Funding und Short nicht getestet; Wirkung live unbekannt. Signal am 23.11.2026: Schluss 61 270,93 unter dem 100-Tage-Schnitt → **Cash**.

## Papier-Lauf
`node btc_trend_papier.mjs ledger.json` (einmal täglich nach 00:05 UTC, ein Lauf je Datum), Test `btc_trend_papier.test.mjs`. Läuft noch nirgends automatisch; Ablage und Zeitplan entscheidet der Besitzer. Der Minuten-Nachrechner `nachrechner_minutenprofil.mjs` hat feste Arbeitspfade (Paket entpackt, Kerzendateien).

## Nachtrag: dieselbe Regel unverändert auf 30 Coins einzeln (GEMESSEN 24.11., `je_coin.mjs`, ab 2020, Kosten 0,15 % je Seite)
- Kleinerer maximaler Rückgang als Halten: **24 von 30** Coins. Höhere Rendite als Halten: **19 von 30**.
- Der Schutz vor Einbrüchen ist also breit belegt, ein Renditevorteil nicht: bei den grossen Gewinnern (BNB, SOL, TRX, XRP, ETH, LINK) liegt Halten klar vorn. Survivorship: nur heute gelistete Coins.
- Folge: Die Regel ist ein Risikoschutz, kein Gewinnversprechen. Funding-Daten, 4h/1h-Kerzen und Short sind weiter ungemessen.

## Nachtrag 2: Funding-Carry (GEMESSEN 24.11., Binance-Archiv `data.binance.vision`, Perp USDT-M, alle 8-h-Zahlungen)
Summe der Funding-Sätze je Jahr (Short-Perp bekommt es bei positivem Satz), Anteil negativer Zahlungen:
- **BTC:** 2020 +17,2 %, 2021 +30,6 %, 2022 +4,2 %, 2023 +7,9 %, 2024 +12,0 %, **2025 +5,1 %, 2026 (bis Oktober) +2,6 %** (rund 3,2 % aufs Jahr). 7 bis 25 % der Zahlungen negativ.
- **ETH:** 2024 +13,0 %, 2025 +4,9 %, 2026 +1,7 %. **SOL:** 2022 −38 %, 2025 +0,4 %, 2026 −0,5 % (Carry dort unbrauchbar).
- **Deutung (meine):** Der Carry ist stark geschrumpft. Bei Delta-neutral (Spot + Short-Perp) bindet er rund das Doppelte an Kapital und kostet vier Handelsseiten; 2025/26 bleibt netto etwa 1 bis 2,5 % aufs Kapital, bei Börsen-, Basis- und Liquidationsrisiko. Deckt sich mit der Recherche (Carry komprimiert). Für den Papierbot nicht umgesetzt, kein Beleg für einen Vorteil.
- **Weiter ungemessen:** Kerzen unter einem Tag, Short, On-Chain-Daten.

## Papier-Lauf v2 (24.11.2026, nur Spielgeld)
`papier_lauf_v2.mjs` führt zwei getrennte Ledger: **A** die Bitcoin-Regel unverändert, jetzt mit Begründung, Abstand zum 100-Tage-Schnitt und Risiko bis Trendbruch je Entscheid; **B** ein Korb aus bis zu 30 Coins (Trend über SMA100 + Bitcoin-Filter, Gewicht ~ 1/Schwankung, je Coin höchstens 25 %). Test `papier_lauf_v2.test.mjs` (Mutationsprobe 8 von 8). Starter `BTC-TREND-PAPIER-V2.sh` (Prüfsumme, Rücknahme `zurueck`). Backtest-Zahlen des Korbs: siehe Nachricht 24.11. (2025 −25 % gegen +3 % der Bitcoin-Regel, Survivorship-Verzerrung): der Korb ist ein Vorwärtstest, kein Beleg. EOS ist nicht mehr handelbar und wird ausgelassen.

## Papier-Lauf v3: fünf Bots (24.11.2026, nur Spielgeld)
`papier_lauf_v3.mjs` (braucht `papier_lauf_v2.mjs`): 1 Bitcoin-Trend, 2 Korb, 3 Donchian 50/20 long (bis 5 Coins), 4 Momentum 30 Tage Top 5 (nur wenn Bitcoin über SMA200), 5 Rückkehr zum Mittel (Kauf unter dem unteren Bollinger-Band 20/2, Verkauf über SMA20, Bitcoin über SMA200). Je Bot eigenes Ledger und 1000 Papier-USDT, Kosten 0,15 % je Seite auf Umschichtungen. Test `papier_lauf_v3.test.mjs` (Mutationsprobe 9 von 9 nach Nachbesserung zweier zu grober Tests). Starter `BTC-TREND-PAPIER-V3.sh`, Rücknahme `zurueck2`. Bots 3 bis 5 sind Lern-Experimente: Bot 3 hatte im Backtest 2025 −44 %, Bot 4 −53 %, Bot 5 wurde nicht rückgetestet; keiner gilt als Beleg.

## Handy-Steuerung per Telegram (25.11.2026)
Dateien: `steuerung.mjs` (Logik, getestet), `telegram_steuerung.mjs` (Long-Polling, nimmt nur den privaten Chat des Besitzers an), Starter `BTC-TREND-PAPIER-STEUERUNG.sh` (Prüfsummen fest, Token wird am Server getippt). Befehle: `/status`, `/pause <bot|alle>`, `/weiter <bot|alle>`, `/reset <bot>` mit `/ja` (5 Minuten gültig, Ledger wird gesichert, nicht gelöscht), `/nein`. `papier_lauf_v3.mjs` liest `steuerung.json` und überspringt pausierte Bots (offene Positionen bleiben stehen).
**GEMESSEN:** Test 40 Prüfungen grün, Mutationsprobe 14 von 14 erkannt, echter Lauf von v3 mit Pause für Korb und Bitcoin-Trend: beide nicht geschrieben, die anderen drei gelaufen.
**Ungemessen:** echter Telegram-Betrieb auf Hetzner, Zustellzeit. Nicht enthalten: neue Bot-Typen per Handy (der Lauf kennt fünf feste Strategien). Nur Papiergeld, keine Orders, keine Börsenschlüssel.
**Vorsilbe b (29.11.):** `/bstatus`, `/bpause`, `/bweiter`, `/breset`, `/bja`, `/bnein` tun dasselbe wie die Befehle ohne b. Grund: am selben Telegram-Konto lesen auch das Krypto-Cockpit (`/weiter`) und der Steuerbot mit; so mischen sich die Befehle nicht. **Grenze (GEMESSEN am Code):** Telegram liefert jede Nachricht nur einem Abnehmer. Liest das PC-Cockpit denselben Bot gleichzeitig (`telegram_schleife`), kann es Befehle für Hetzner wegnehmen und umgekehrt. Sicher ist nur ein Abnehmer je Bot.
