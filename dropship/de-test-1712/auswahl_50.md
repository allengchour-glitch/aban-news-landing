# DE-Start: Auswahl der 50 Produkte (17.12.2026)

Die Liste steht in `auswahl_50.tsv`. Geschrieben wurde **nichts**: keine Tags, kein Katalog, keine Festpreise. Der Markt `de-test` bleibt DRAFT. Deshalb gibt es auch keine neue Sicherung.

## Ergebnis
- **50 Produkte:** 25 Mode, 12 Schmuck, 6 mechanische Uhren, 7 Accessoires (Sonnenbrillen, Schals, Cap, Gürtel, Winter-Set).
- Alle 50 stehen im Sortiment-Plan von `markt_de_sortiment.py`, sind aktiv, kommen von CJ und kosten in der Schweiz mindestens CHF 21.90. Die schwerste Variante wiegt höchstens 500 g, der höchste Variantenpreis liegt bei höchstens EUR 90 (Uhren 81, Bestellgrenze EUR 150).
- **DE-Marge je Bestellung** (schlechteste Variante, Modell unten): Median **CHF 9.40**, kleinste 5.28, grösste 20.39. Alle liegen bei mindestens CHF 5.
- **CJ-Linie nach DE:** 14 von 50 geprüft, alle 14 haben Linien mit höchstens 25 Tagen. 10 davon wurden heute neu gerechnet (10 `freightCalculate`, Konto 2, `cj_fracht_auswahl50.json`; meist CJPacket Ordinary I, 4–11 Tage), 4 stehen in `cj_linien.json`. Die übrigen 36 haben keine Einzelprüfung. Ihre Fracht ist aus dem Gewicht geschätzt.

## Wie gewählt
1. **Grundmenge:** 9'764 Plan-Produkte. Davon bleiben 8'608 mit schwerster Variante ≤ 500 g und CH-Preis ≥ 20. Ausgeschlossen wurden ausserdem Tierbekleidung, Kostüm/Cosplay, Weihnachtsware, Kinderartikel, Konsolenzubehör, Gesundheitsversprechen (Magnet, Infrarot, Kompression) und ein «Schrittzähler-Ring», den die Elektro-Regel übersehen hatte.
2. **Signal** (ShopifyQL, nur Menschen):
   - Käufe 90 Tage, Gewicht ×100
   - Warenkörbe 90 Tage, ×30 (Sitzungen nach Einstiegsseite)
   - Sitzungen auf der Produktseite 30 Tage, ×3
   - Sitzungen 90 Tage, ×1
3. **Marge:** Die Regel «DE-Marge ≥ CHF 5» gilt für die **schlechteste Variante** (höchster EK bei ihrem eigenen Preis). Damit fielen viele besuchte Kleider heraus, z. B. Abendkleid «Aurora» mit −3.72, weil der EK von CHF 18.80 bei einem Preis von 26.90 nicht reicht.
4. **Mischung:** Zuerst kommen die Produkte mit Signal, dann wird nach Marge aufgefüllt.
   - Mode: 22 mit Signal, 3 nach Marge
   - Schmuck: 12 mit Signal
   - Uhren: 3 mit Signal, 3 nach Marge
   - Accessoires: 7 ohne Signal, nach Marge und Vielfalt

## Rechenmodell (AUSLAND-DE-AT-1712.md)
- **Preis:** EUR = `ceil(CH ÷ 0.9326 × 1.19 − 0.9) + 0.9` (gleicher Nettopreis).
- **Versand:** EUR 5.90, gratis ab EUR 60.
- **Marge** = Netto × (1 − 8 % Retouren) − EK − Fracht − EUR 5 Abgaben − 3 % Zahlung − EUR 1.25 Steuervertreter.
- **Fracht:** USD 4.40 + 0.009 × Gramm. Das ist ein Fit von CJPacket Ordinary E aus `cj_linien.json`, plus `max(CJ-Aufschlag, EUR 5)`.
- **Gegenprobe:** Bei den 10 neu gerechneten Produkten lag die Schätzung 9-mal USD 0.17–0.49 zu hoch. Bei der Sonnenbrille lag sie USD 0.56 zu tief. Für diese 10 steht die echte Fracht in der Tabelle.
- **Kurse:** 1 EUR = CHF 0.9326, 1 USD = CHF 0.87126.
- **EK:** Shopify `unitCost` je Variante.

## Unsicherheiten
- **SKU-Zählung:** Gezählt wurde 1 Produkt = 1 SKU. Die 50 Produkte haben zusammen **613 Varianten** (bis 48 je Produkt). Zählt Eldris GPSR jede Variante als SKU, reicht der Tarif «bis 50 SKUs» nicht. Das sollte bei Eldris schriftlich bestätigt werden. Sonst müssen die Varianten gekürzt werden.
- **Schwaches Signal:**
  - 37 von 50 haben überhaupt ein Signal.
  - Nur 2 haben einen Kauf oder Warenkorb: Kubanische Gliederkette (1 Kauf) und Leinen-Set «Provence» (2 Warenkörbe).
  - Die meisten Mode-Signale sind 1–3 Sitzungen.
  - Die stärksten Seiten (Rizinusöl-Wickel, LED-Leuchte, Katzenhängematte, Nackenkissen) sind in DE gesperrt: Kosmetik, Elektro, Tier, Gewicht.
  - Shopify misst Sitzungen nur nach **Einstiegsseite**, nicht nach jeder besuchten Produktseite.
  - Die Käufe der letzten 90 Tage können Eigenbestellungen enthalten.
- **Fixkosten:** GPSR, LUCID und Lizenz kosten laut DE-TEST-1712.md rund CHF 1.40 je Bestellung zusätzlich. Mit diesem Abzug liegen 9 der 50 unter CHF 5:
  - Provence 6.24
  - Lino-Hose 5.43
  - Mini-Kleid 6.22
  - Noir 5.83
  - Sommerkleid 6.13
  - Langarmshirt 5.30
  - Strandkleid 5.28
  - Gliederkette 6.09
  - Fächer-Ohrringe 6.30
- **Saison:** Sommerware (Strandkleid, Sonnenbrillen, Leinen) startet im Januar schwach. Gewählt wurde sie wegen Signal oder Marge.
- **Prüfung offen:** 36 Produkte haben keine Einzelprüfung der CJ-Linie und keine Lagerprüfung. Vor dem Tagging braucht es einen Lauf `freightCalculate` + `queryByVid` (nach Punkte-Reset).
