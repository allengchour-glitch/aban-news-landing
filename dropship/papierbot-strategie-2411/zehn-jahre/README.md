# Zehn-Jahre-Stichprobe für den Codex-Papierbot (29.11.2026)

**Frage des Besitzers:** «alle Charts 10 Jahre genau studieren und verbessern, damit nicht lange Papier getradet werden muss».
Nur Papiergeld, nur Lesen von öffentlichen Kursen, keine Schlüssel, keine Orders.

## Methode
- `holen.mjs`: je Quartalsmonat (Jan, Apr, Jul, Okt) der erste ~8 Tage 1-Minuten-Kerzen aus den Binance-Monatsarchiven (HTTP-Range auf den ZIP-Anfang). 414 Fenster, 13 Märkte, 2017 bis Oktober 2026. Binance liefert Daten erst ab Aug 2017.
- `fenster.mjs`: spielt ein Fenster durch die Arena des Papierbots (`tools/trading/aban-paper/app`, Handel nach den Regeln des Bots, Gebühr 0,05 % je Seite, Spread 2 Basispunkte, Kerzenweg O-L-H-C bzw. O-H-L-C).
- `lauf.mjs`: verteilt die Fenster. Hier **6 Märkte** (BTC, ETH, BNB, XRP, ADA, LTC), **je Quartal zwei einzelne Tage** (Tag 1 und Tag 5 des Fensters, jeder mit frischer Arena), 34 Quartale von Juli 2018 bis Oktober 2026 = **68 Tage** je Profil. Alle drei Profile des Bots.
- Ergebnisse: `ergebnis-2bps.jsonl` (eine Zeile je Tag und Profil).

## GEMESSEN (68 Tage, 6 Märkte, 2 Basispunkte Spread)
| Profil | Trades | Treffer | Netto (Papier-USDT) | Gebühren | Netto je Trade | Jahre im Plus |
|---|---|---|---|---|---|---|
| scalping-aggressiv-v1 (Vorgabe) | 933 | 35 % | -180,8 | 93,4 | -0,19 | 1 von 9 |
| scalping-v1 | 106 | 20 % | -57,4 | 10,6 | -0,54 | 1 von 9 |
| scalping-risiko-v1 | 807 | 34 % | -505,5 | 242,4 | -0,63 | 1 von 9 |

Beim Vorgabeprofil verteilt sich der Verlust so: 2018 -15,9 · 2019 -37,2 · 2020 +1,6 · 2021 -104,4 · 2022 -10,7 · 2023 -4,8 · 2024 -5,4 · 2025 -3,0 · 2026 -1,0. An 28 von 68 Tagen gab es keinen Trade; der Bot handelt fast nur an unruhigen Tagen (2021: 534 von 933 Trades). Selbst vor Gebühren liegt das Vorgabeprofil im Minus (Netto -180,8 nach 93,4 Gebühren, also rund -87 brutto).

## Deutung (meine, nicht bewiesen)
Kein Profil erwirtschaftet in der Stichprobe Gewinn, in 8 von 9 Jahren verliert jedes. Zwei bis vier Wochen weiteres Papiertraden würden daran nichts ändern: das Ergebnis sieht man schon an diesen 68 Tagen, und es deckt sich mit der früheren 10-Jahres-Tagesrechnung (Scalping verliert nach Kosten).

## Grenzen
- Stichprobe: 68 Tage, nicht die ganzen zehn Jahre (eine vollständige Minuten-Wiedergabe von 9 Jahren in 6 bis 13 Märkten braucht rund 40 Rechenstunden auf dieser Maschine, nicht gemacht).
- Spread fest 2 Basispunkte für alle Märkte (echte Spreads bei kleineren Coins sind höher: das macht das Ergebnis eher schlechter).
- Keine Börsen-Latenz, keine Teilausführungen. Kerzenweg in der Minute ist eine Annahme.
- Ein Verbesserungsversuch (Parameter ändern) wurde NICHT gemacht: bei 68 Tagen und einem Verlust in 8 von 9 Jahren wäre jede Einstellung, die «gewinnt», zufällig gewählt (Überanpassung).
