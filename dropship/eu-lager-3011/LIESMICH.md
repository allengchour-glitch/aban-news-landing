# EU-Lager-Korrektur (30.11.2026)

**Anlass:** PC-Sitzung meldete (Betreiber-Zitat «ja alle», unbestätigt) ein falsches Lieferversprechen. Selbst nachgemessen:
- 25 aktive CJ-Produkte mit Tag `eu-lager` + `schnelle-lieferung`; Produktseite und Warenkorb zeigten «Versand aus EU-Lager», «Auf Lager im EU-Lager», Lieferung heute+3 bis +10 Tage; 20 Beschreibungen sagten «Lieferung 2–7 Werktage» (5 schon «10–20»).
- `automation/cj_order_engine.py` bestellt fest ab China (`startCountryCode`/`fromCountryCode` = CN, Zeilen ~384/653). Es gab keinen zweiten Bestellweg ab DE. Die Kasse rechnet für diese Ware laut Journal 13.10. ohnehin 10–20 Werktage.
- Ob CJ die 25 Artikel in DE auf Lager hat und DE→CH liefert: siehe «Schritt 2» unten.

**Geändert (Live-Theme 214565814663, mit Rücklesen):** in `templates/product.json`, `product.lxszene.json`, `product.viele-varianten.json`, `cart.json` zählt der EU-Zweig nur noch für den Tag `eu-lager-de-geprueft` (kein Produkt trägt ihn); die Klausel «ab EU-Lager 2–7 Werktage» im Lieferzeit-Text ist weg. 25 Produkte: Tags `eu-lager` und `schnelle-lieferung` entfernt (alle Schreiber lesen den Tag), 20 Beschreibungen «Lieferung 2–7» → «Lieferung 10–20 Werktage». Rücklesen 25/25.

**Rücknahme:** `SCHARF=1 python3 dropship/eu-lager-3011/zurueck.py` (Sicherungen liegen hier). **Nicht zurücknehmen**, bevor Schritt 2 (CJ-Bestand DE, Fracht DE→CH) und Schritt 3 (Bestell-Engine ab DE) belegt sind.

**Offen:** Sammlungen `eu-lager-schnell` (Regel Tag eu-lager, jetzt nur noch Entwürfe) und `express-lieferung` (8 Entwürfe, Text «im Handumdrehen») sind ohne aktive Ware.

## Schritt 2 — CJ gelesen (30.11.2026 00:20 UTC, nur lesen; `eu_lager_de_messen.py`, Tabelle `CJ-DE-MESSUNG.md`)
**0 von 25 sind ab Deutschland sinnvoll lieferbar.**
- **7** haben DE-Bestand (6 Kleider/Blusen/Shirts + 1 Reinigungsset): einzige Linie DE-DHL USD 28–35 (1–5 Tage) bei Verkaufspreis CHF 14.90–15.90 → Marge ca. −CHF 10 bis −13. Nicht verkäuflich ab DE.
- **12** meldet CJ mit 1602002 «Product has been removed from shelves» (ausgelistet, aber im Shop ACTIVE): per #1019-Regel auf DRAFT + Tags `cj-entfernt`, `cj-entfernt-2026-11-30` gesetzt, Rücklesen 12/12.
- **6** ohne DE-Bestand (2× nur US, 4× nur CN; die 4 CN-Artikel trugen schon «10–20 Werktage»).
- **Schritt 3 (Bestell-Engine ab DE) entfällt:** kein Artikel erfüllt «ab DE lieferbar UND rentabel». Der Tag `eu-lager-de-geprueft` bleibt unvergeben. Kein Eingriff in `cj_order_engine.py`.
- Die Messung zuerst mit `stock/queryByVid` ergab fälschlich «kein Bestand» (leere Liste, kein Beleg für 0); richtig ist `product/query … &features=enable_inventory` → `variants[].inventories[]` (wie `cj_lager_abgleich.py`). Unbekannt ist nie 0.
