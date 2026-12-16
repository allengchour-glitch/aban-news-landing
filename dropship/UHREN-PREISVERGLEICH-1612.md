# Uhren-Preisvergleich 16.12.2026

Anlass: `dropship/VERKAUFSKLASSE-1612B.md`. In den Top-20 Produktseiten der letzten 7 Tage standen 8 Uhren ohne Warenkorb. Der Traffic kam grossteils aus dem bezahlten Uhren-Test. Frage: Liegt es am Preis?
Werkzeug: `automation/uhren_preisvergleich.py`. Benchmarks: `dropship/_uhren_benchmark.json`. Ledger: `dropship/_uhren_preisvergleich.tsv`.

## Ergebnis

**Keine Uhr ist zu teuer.** Keine Uhr liegt über 1.25 × Benchmark. Darum wurde **kein Preis geändert**. Es gibt auch keine Sicherung, weil nichts geschrieben wurde. Das Ledger enthält 8 Zeilen mit «geprüft, keine Senkung». Der Preis ist also nicht der Grund für die fehlenden Warenkörbe.

## Liste (ShopifyQL, 14 Tage, nur Menschen, CH/LI, DE+FR+Kollektionspfad, ≥3 Sitzungen, 0 Warenkörbe)

| Uhr | Sitz. | Preis | EK | Boden | Benchmark | Preis/BM | Entscheid |
|---|---|---|---|---|---|---|---|
| Herren-Uhr mit Automatikwerk | 15 | 43.90 | 24.24 | 32.90 | 63.87 | 0.69 | bleibt (günstiger als der Markt) |
| Quarzuhr Chronograph + Kalender | 12 | 35.90 | 18.65 | 26.90 | 39.77 | 0.90 | bleibt |
| Quarz-Armbanduhr quadratisch | 10 | 33.90 | 16.62 | 24.90 | — | — | kein belastbarer Benchmark |
| Herrenuhr «Executive» | 8 | 39.90 | 9.70 | 17.90 | — | — | kein belastbarer Benchmark |
| Quarzuhr sechs Zeiger | 5 | 34.90 | 17.50 | 25.90 | — | — | kein belastbarer Benchmark |
| Mahagoni-Automatik-Taschenuhr | 5 | 43.90 | 22.94 | 31.90 | — | — | kein belastbarer Benchmark |
| Armbanduhr «Rettangolo» | 3 | 17.90 | 9.73 | 17.90 | — | — | steht schon auf dem Boden |
| Herrenuhr mit Mondphase | 3 | 25.90–26.90 | 15.45 | 23.90 | — | — | kein belastbarer Benchmark |

- **Boden** = max(EK + 8 auf .90 aufgerundet, Formel aus `preisfehler_varianten.boden_variante`). Der EK ist `inventoryItem.unitCost`.
- **Merchant-Center «price competitiveness»** (Konto 5797470070): Alle 750 Zeilen gelesen. Für **keine** der 8 Uhren gibt es dort einen Benchmark. Google ordnet No-Name-Uhren keinem Vergleichsprodukt zu.
- **Google Shopping CH** (HYPD `shopping_top_products`): Belastbare Treffer gab es nur für zwei Abfragen.
  - Automatik-Skelett: 12 No-Name-Uhren zwischen 43.40 und 107.30, Median 63.87.
  - Chronograph/Kalender: BENYAR 36.03, Raitown 39.77, Affute 42.39.
  - Die Abfragen nach Taschenuhr, Mondphase und rechteckig lieferten immer dieselbe allgemeine Liste mit Damenuhren und Grosshandel. Dieser Datenquelle traue ich nicht, darum gibt es für diese Uhren keinen Benchmark.
- Eine **Plausibilitätsprobe** ohne festen Benchmark: Selbst das günstigste vergleichbare No-Name-Angebot für Herren-Quarzuhren kostet 36.03. Mal 1.25 ergibt das 45.04, und unsere teuerste Uhr der Liste kostet 43.90. Auch mit diesem tiefsten Wert wäre also keine Uhr über der Schwelle.
- Nicht in der Liste ist die «Sport-Chronograph-Uhr 693120» (11 Sitzungen, 1 Warenkorb). Sie fällt durch das Kriterium «0 Warenkörbe».

## Gemeldet (nichts geschrieben)

- Rettangolo: Der Preis 17.90 ist gleich dem Boden. Tiefer geht es nicht, egal was der Benchmark sagt.
- Fünf Uhren haben keinen belastbaren Benchmark. Für den Bericht reicht die Plausibilitätsprobe oben. Eine Senkung bräuchte einen echten Benchmark.

## Skript wöchentlich (noch NICHT im Cron)

```
python3 automation/uhren_preisvergleich.py --selbsttest   # 11 Fälle, darunter die Boden-Kanarie
python3 automation/uhren_preisvergleich.py --liste        # Kandidaten; fehlende Benchmarks in dropship/_uhren_benchmark.json eintragen
python3 automation/uhren_preisvergleich.py                # Trockenlauf (Standard)
python3 automation/uhren_preisvergleich.py --scharf       # senkt nur, wenn Ziel ≥ Boden; Sicherung, Rücklesen, Ledger
```

Das Skript fasst keine Produkte an, die heute schon in `_preisfehler_varianten.tsv` stehen. Es hebt nie einen Preis an. Ohne EK, mit Streichpreis oder ohne Status ACTIVE meldet es nur. Google Ads bleibt unberührt.

## Folgerung / offen

- Am Preis liegt es nicht. Übrig bleiben die Merkmale aus VERKAUFSKLASSE-1612B: kein Faktenblock (wird nachgetragen), 0 Bewertungen und Lieferung erst nach Weihnachten. Dazu kommt die Qualität des bezahlten Traffics, also welche Suchbegriffe ihn auslösen.
- Ein Preis unter dem Markt kann auch Misstrauen wecken. Die Automatik-Uhr kostet 0.69 × Markt. Ob das so ist, lässt sich nicht messen. Preise werden nie angehoben.
- Die Wirkung des Faktenblocks am 23.12. nachmessen (siehe 1612B §7).
