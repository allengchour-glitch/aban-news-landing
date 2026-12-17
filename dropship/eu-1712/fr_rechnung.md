# Verkauf nach Frankreich: Rechnung pro Bestellung (17.12.2026)

**Fazit für den Betreiber**
1. **Frankreich rechnet sich etwa gleich wie Deutschland.** Mit MWST im Preis und Versand EUR 5.90 bleiben pro Bestellung rund **CHF 10.15** (Median über 20 Produkte). Deutschland bringt bei denselben 20 Produkten **CHF 10.85**, Österreich **CHF 9.95**, die Schweiz heute **CHF 16.00**.
2. **Die CJ-Fracht nach Frankreich ist fast gleich wie nach Deutschland** (Median CHF 10.55 statt 10.00 inkl. EUR 5 Abgaben). Die Lieferung dauert 7–15 Tage, wie nach Deutschland und schneller als nach Österreich.
3. **Gleiche Regeln wie für DE:** Preis = CH-Preis ÷ 0.9326 × 1.20, MWST im Preis, kein «gleicher Endpreis» (dann liegen 9 von 20 Produkten unter CHF 5). Gut sind Mode und Kleider ab CHF 25. Uhren und Schmuck unter CHF 20 bringen in FR nur CHF 5–7. Schwere Ware wie das Nackenkissen lohnt sich nicht.
4. **Lohnt FR? Ja, aber erst als zweites Land nach DE**, über denselben Steuervertreter (IOSS gilt EU-weit). Für FR kommen eigene Pflichten dazu, die Geld kosten und hier **noch nicht eingerechnet** sind: Recycling-Abgaben für Verpackung, Kleider und Elektrogeräte mit einem Bevollmächtigten in FR, das Triman-Logo und ein Shop vollständig auf Französisch. Diese Kosten zuerst als Angebot holen, dann entscheiden.

---

## 1. Grundlagen (gleich wie `dropship/AUSLAND-DE-AT-1712.md`, nur TVA 20 %)

| Posten | Wert | Quelle |
|---|---|---|
| Kurs | 1 EUR = CHF 0.9326; 1 USD = CHF 0.87126 | EZB 16.12.2026 via frankfurter.dev, wie AUSLAND-DE-AT-1712.md §1 [belegt] |
| Produkte | **20** aktive CJ-Produkte: der verlangte **Kern von 15** (5 Mode, 5 Top-Seller/Top-Besuch, 3 Schmuck, 2 Uhren) plus 5 weitere mit ¹ (Jacke, Nackenkissen, K68, Geburtsstein-Armband, Mechanikuhr) | Auswahl aus `dropship/ausland-1712/cj_linien.json` |
| Variante | jeweils Variante 1 (leichteste) mit **derselben vid** und demselben EK wie in cj_linien.json | wie oben |
| CJ-Fracht FR | 20 Aufrufe `freightCalculate` CN→FR, 17.12.2026 14:34–14:36 UTC, Hauptkonto (Punkte reichten, CJ_KONTO=2 nicht nötig), alle code 200 | `dropship/eu-1712/cj_linien_fr.json` [belegt, Anbieter-API] |
| Linienwahl | günstigste brauchbare Linie (höchstens 25 Tage, ohne DHL Official) nach **Fracht + max(CJ-Aufschlag, EUR 5)** = vorsichtige Rechnung wie DE/AT | Logik aus AUSLAND-DE-AT-1712.md §1. Selbst nachgerechnet: alle 35 Werte für Fracht CH/DE/AT und Marge CH/DE/AT stimmen mit §5 dort auf 0.01 überein |
| TVA FR | **20 %** vom Bruttopreis inkl. Versand, mit Steuervertreter (IOSS) von uns abgeführt | Vorgabe; Satz: STEUER-ZOLL.md §1 nennt AT 20 %, FR-Normalsatz 20 % [Drittquelle, nicht neu abgerufen] |
| Versand für Kundin | **EUR 5.90, gratis ab EUR 60** (Bruttopreis des Artikels), für DE, AT und FR gleich | Empfehlung AUSLAND-DE-AT-1712.md §6 |
| Retouren | 8 %: Marge = Nettoerlös × (1 − 0.08) − EK − Fracht − 3 % Zahlung − Steuervertreter | wie DE/AT (nach PRÜFER-Korrektur) |
| Zahlungsgebühr | 3 % vom Kundenbetrag | Vorgabe |
| Steuervertreter (IOSS) | EUR 1.25 je Bestellung (EAS «Starter» bei 20 Bestellungen im Monat, **über alle EU-Länder zusammen**) | STEUER-ZOLL.md §1 [Drittquelle] |
| CH heute | Preis + CHF 4.90 unter CHF 50, keine MWST, 5 % Retouren, CJ-Fracht CH | wie AUSLAND-DE-AT-1712.md |

**Preisregel FR (gleicher Nettopreis):** FR-Preis brutto = CH-Preis ÷ 0.9326 × 1.20. Beispiel: CHF 34.90 → EUR 37.42 netto → **EUR 44.91**. Ungerundet gerechnet; bei Rundung auf ,90 ändert sich die Marge um höchstens ±CHF 0.10.

Nicht eingerechnet (wie bei DE/AT): Shopify-Umrechnungsgebühr 2 % + 0,2 % für Auslandskarten, rund **CHF 0.85–0.95 je Bestellung** (`dropship/de-test-1712/kosten_shopify_eur.md`, [belegt], gilt für FR genauso). Ebenfalls nicht eingerechnet sind die Fixkosten in §5.

---

## 2. Ergebnis: Median je Gruppe (CHF je Bestellung, 20 Bestellungen im Monat)
DE, AT und FR rechnen alle mit gleichem Nettopreis, MWST im Preis und Versand EUR 5.90 / gratis ab 60.

| Gruppe | n | Preis CH | Marge CH | DE | AT | **FR** | FR gleicher Endpreis | Fracht FR | Fracht DE |
|---|---|---|---|---|---|---|---|---|---|
| Mode | 5 | 34.90 | 23.64 | 18.38 | 17.06 | **17.82** | 12.68 | 10.73 | 10.13 |
| Top-Seller/Top-Besuch | 8 | 41.40 | 18.81 | 14.76 | 12.63 | **13.67** | 6.61 | 12.82 | 11.96 |
| Schmuck | 4 | 17.90 | 13.45 | 6.89 | 9.06 | **7.01** | 4.45 | 8.38 | 8.57 |
| Uhren | 3 | 23.90 | 11.62 | 5.63 | 5.19 | **5.44** | 2.31 | 9.18 | 9.15 |
| **Alle 20** | 20 | 32.40 | 15.99 | 10.84 | 9.97 | **10.15** | 6.07 | 10.55 | 10.01 |
| Kern 15 (ohne ¹) | 15 | 29.90 | 16.45 | 12.51 | 10.74 | **11.67** | 7.27 | 10.38 | 9.88 |

| Kennzahl (alle 20) | CH | DE | AT | FR |
|---|---|---|---|---|
| Produkte unter CHF 5 | 0 | 1 (Armbanduhr koreanisch 4.62) | 1 (Nackenkissen 3.37) | **1** (Armbanduhr koreanisch 4.80) |
| Verlust | 0 | 0 | 0 | 0 |
| FR mit gleichem Endpreis unter CHF 5 | – | – | – | **9 von 20**, 1 Verlust (Nackenkissen −0.49) |
| FR mit Versand EUR 4.90 / gratis ab 50 (Median) | – | – | – | 9.06 |
| Optimistisch: CJ-Linienpreis enthält schon alle Abgaben (Median) | – | 14.55 | – | 13.94 |

*Die Werte unterscheiden sich von AUSLAND-DE-AT-1712.md §2 (DE-Median 9.44 über 35 Produkte), weil hier nur 20 Produkte drin sind, mit mehr Mode und ohne Beauty, Haushalt und Akku.*

**Warum FR knapp unter DE liegt:** Die TVA ist 1 Punkt höher, also werden auch die 3 % Zahlungsgebühr auf einen höheren Bruttobetrag fällig, und die Fracht ist im Median rund CHF 0.55 teurer. Die Linie Eub Special Line, die nach DE Schmuck und Uhren billig fährt, bietet CJ nach FR nicht an. Gegenüber AT ist FR besser bei Mode und Top-Sellern, weil die Fracht günstiger ist, und schlechter bei Schmuck, weil die Eub Special Line nach AT leichten Schmuck sehr billig fährt (Kreuz-Halskette USD 2.09).

---

## 3. Alle 20 Produkte (CHF; sortiert nach FR-Marge)
Fracht FR = vorsichtige Rechnung inkl. EUR 5 Abgaben. DE/AT aus `cj_linien.json`, gleiche Variante, gleicher Versand EUR 5.90 / gratis ab 60. ¹ = Zusatz zum Kern 15.

| Produkt | Gruppe | Preis CH | FR-Preis brutto (EUR) | Fracht FR (CHF) | Linie FR, Tage | Marge CH | DE | AT | **FR** | FR gleicher Endpreis |
|---|---|---|---|---|---|---|---|---|---|---|
| Armbanduhr koreanisch | Uhren | 16.90 | 21.75 | 9.52 | Liquid Line, 7-11 | 10.99 | 4.62 | 5.15 | **4.80** | 2.31 |
| Mechanikuhr antik ¹ | Uhren | 23.90 | 30.75 | 9.18 | Ordinary E, 7-15 | 11.62 | 5.63 | 5.19 | **5.44** | 1.92 |
| Nackenkissen ¹ | Top | 42.90 | 55.20 | 26.66 | Ordinary E, 7-15 | 6.35 | 9.43 | 3.37 | **5.83** | −0.49 |
| Armband Coeur | Schmuck | 16.90 | 21.75 | 8.35 | Liquid Line, 7-11 | 12.55 | 5.93 | 8.29 | **6.12** | 3.63 |
| Abendkleid Aurora | Top | 26.90 | 34.61 | 12.39 | Ordinary E, 7-15 | 11.27 | 7.26 | 5.57 | **6.47** | 2.51 |
| Stern-Ohrringe | Schmuck | 18.90 | 24.32 | 8.37 | Liquid Line, 7-11 | 13.38 | 6.71 | 9.00 | **6.87** | 4.09 |
| Rizinusöl-Wickel | Top | 16.90 | 21.75 | 9.00 | Ordinary E, 7-15 | 12.80 | 7.11 | 7.13 | **6.96** | 4.47 |
| Kreuz-Halskette | Schmuck | 15.90 | 20.46 | 8.46 | Liquid Line, 7-11 | 13.52 | 7.08 | 9.13 | **7.15** | 4.81 |
| Herrenshirt Breeze | Mode | 24.90 | 32.04 | 10.17 | Ordinary E, 7-15 | 15.53 | 10.01 | 8.78 | **9.53** | 5.86 |
| Armband Geburtsstein ¹ | Schmuck | 24.90 | 32.04 | 8.39 | Liquid Line, 7-11 | 16.66 | 9.82 | 12.04 | **9.96** | 6.29 |
| Jacke Farbblock ¹ | Top | 39.90 | 51.34 | 15.54 | Ordinary E, 7-15 | 15.52 | 11.67 | 9.19 | **10.34** | 4.46 |
| Wide-Leg-Hose Largo | Mode | 29.90 | 38.47 | 12.59 | Ordinary E, 7-15 | 16.45 | 12.51 | 10.74 | **11.67** | 7.27 |
| Leinen-Set Provence | Top | 39.90 | 51.34 | 12.64 | Ordinary E, 7-15 | 22.09 | 17.86 | 16.06 | **16.99** | 11.12 |
| Etuikleid Lumea | Mode | 34.90 | 44.91 | 11.29 | Ordinary E, 7-15 | 23.64 | 18.38 | 17.06 | **17.82** | 12.68 |
| K68-Signaldetektor ¹ | Top | 64.90 | 83.51 | 13.29 | Euro Sensitive F, 12-20 | 24.69 | 18.63 | 17.56 | **18.31** | 8.75 |
| Sommerkleid Marguerite | Mode | 34.90 | 44.91 | 10.38 | Ordinary E, 7-15 | 24.98 | 19.28 | 17.97 | **18.73** | 13.59 |
| Abendkleid Sirène | Top | 49.90 | 64.21 | 11.40 | Ordinary E, 7-15 | 30.63 | 20.82 | 19.51 | **20.27** | 16.98 |
| Boho-Resort-Set | Top | 44.90 | 57.77 | 12.99 | Ordinary E, 7-15 | 26.54 | 22.43 | 20.52 | **21.49** | 14.88 |
| Blazer Pailletten | Mode | 44.90 | 57.77 | 10.73 | Ordinary E, 7-15 | 31.35 | 25.63 | 24.17 | **24.99** | 18.37 |
| Herrenuhr Carré | Uhren | 39.90 | 51.34 | 8.78 | Liquid Line, 7-11 | 32.17 | 24.68 | 26.48 | **24.99** | 19.12 |

**Linien nach FR** (`cj_linien_fr.json`): CJ bot je Produkt 14–28 Linien an, davon 12–24 brauchbar. Gewählt wurde 13× **CJPacket Ordinary E** (7–15 Tage), 6× **CJPacket Liquid Line** (7–11 Tage, bei Schmuck und Uhren; der Name passt nicht zur Ware, CJ bot die Linie aber an [Anbieter]) und 1× **Euro Sensitive F** (12–20 Tage, K68). Die CJ-Aufschläge nach FR sind USD 0, 3.20, 4.00 oder 5.80. Die 5.80 entsprechen etwa den EUR 3 Zoll + EUR 2 Gebühr. Ohne Aufschlag sind nur **Ordinary I** (4–10 Tage) und die beiden Pure-Electricity-Linien. Ob bei Ordinary I trotzdem Abgaben anfallen, ist offen (wie bei DE, §3 dort). Darum rechnen wir vorsichtig immer mit mindestens EUR 5. `taxesFee` und `clearanceOperationFee` waren bei allen Linien 0.

---

## 4. Empfehlung FR

| Frage | Empfehlung | Warum |
|---|---|---|
| Lohnt FR? | **Ja, als zweites EU-Land nach DE**, nicht gleichzeitig | Marge pro Bestellung fast gleich wie DE (Median 10.15 statt 10.84), Lieferzeit gleich. Die FR-eigenen Pflichten (§5) kosten aber zusätzlich Geld und Arbeit, und die Shop-Texte müssen ganz auf Französisch sein. |
| Preis | **CH-Preis ÷ 0.9326 × 1.20, auf ,90 gerundet** | mit gleichem Endpreis wie in CH liegen 9 von 20 Produkten unter CHF 5 |
| Versand | **EUR 5.90, gratis ab EUR 60** (wie DE/AT) | Median 10.15 statt 9.06 mit 4.90 / gratis ab 50 |
| Sortiment | **Ja:** Mode/Kleider ab CHF 25, Top-Seller ab CHF 30, Uhren ab CHF 30. **Mit Vorsicht:** Schmuck und Wickel unter CHF 20 (CHF 6–7). **Nein:** Nackenkissen und andere schwere Ware, Uhren unter CHF 20 | Tabelle §3 |
| Steuervertreter | **derselbe wie für DE/AT** (IOSS gilt EU-weit, eine Nummer) | kein zweiter Vertrag nötig. Die EUR 1.25 je Bestellung sinken mit mehr Bestellungen insgesamt. |

## 5. Was für FR dazukommt (nicht eingerechnet, Angebot einholen)
Diese Punkte sind **[unsicher]**. Sie stammen aus allgemeinem Wissen und wurden am 17.12. nicht neu abgerufen. Vor dem Entscheid prüfen.
1. **Recycling-Abgaben (REP/EPR) in Frankreich** für Verpackung, **Textilien** (Kleider sind unser bestes Sortiment) und Elektrogeräte (Uhren mit Batterie, K68). Firmen aus dem Ausland, die online nach FR verkaufen, brauchen dafür nach unserem Wissen einen **Bevollmächtigten in FR**. Angebot einholen: Kosten pro Jahr plus Abgabe pro Stück.
2. **Triman-Logo und Hinweise zur Mülltrennung** auf Verpackung bzw. Website. Wie das bei Dropshipping aus China geht, ist zu klären.
3. **Französisch:** Produktseiten, Kasse, AGB, Widerrufsbelehrung (14 Tage) und Gewährleistung (garantie légale) müssen vollständig auf Französisch sein. Der Shop hat FR-Übersetzungen, aber viele sind veraltet (Journal 16.12., FR-OUTDATED-1612).
4. **Wie DE/AT:** EU-Vertreter für Produktsicherheit (GPSR), Shopify-Umrechnungsgebühr ~CHF 0.90 je Bestellung, CJ-Steuerfelder in `cj_order_engine.py` (seit 17.12. FR-Zweig hinter Schalter `_markt_fr_aktiv.txt` + IOSS-Datei, beides fehlt bewusst; Prüfer 17.12.).

Je EUR 100 Fixkosten pro Jahr kommen bei 5 / 20 / 50 Bestellungen im Monat rund CHF 1.55 / 0.39 / 0.16 je Bestellung dazu (Rechnung wie AUSLAND-DE-AT-1712.md §1).

Rechenweg: Das Skript liegt im Arbeitsordner der Sitzung (`fr_calc.py`) und ist nicht im Repo. Grundlage sind `dropship/eu-1712/cj_linien_fr.json` (FR) und `dropship/ausland-1712/cj_linien.json` (CH/DE/AT). Im Shop wurde nichts geändert, kein Markt aktiviert und nichts committet.
