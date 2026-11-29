# EU-Lager-Korrektur (30.11.2026)

**Anlass:** PC-Sitzung meldete (Betreiber-Zitat «ja alle», unbestätigt) ein falsches Lieferversprechen. Selbst nachgemessen:
- 25 aktive CJ-Produkte mit Tag `eu-lager` + `schnelle-lieferung`; Produktseite und Warenkorb zeigten «Versand aus EU-Lager», «Auf Lager im EU-Lager», Lieferung heute+3 bis +10 Tage; 20 Beschreibungen sagten «Lieferung 2–7 Werktage» (5 schon «10–20»).
- `automation/cj_order_engine.py` bestellt fest ab China (`startCountryCode`/`fromCountryCode` = CN, Zeilen ~384/653). Es gab keinen zweiten Bestellweg ab DE. Die Kasse rechnet für diese Ware laut Journal 13.10. ohnehin 10–20 Werktage.
- Ob CJ die 25 Artikel in DE auf Lager hat und DE→CH liefert, ist NICHT geprüft (CJ-Punkte leer bis 00:00 UTC) → Schritt 2.

**Geändert (Live-Theme 214565814663, mit Rücklesen):** in `templates/product.json`, `product.lxszene.json`, `product.viele-varianten.json`, `cart.json` zählt der EU-Zweig nur noch für den Tag `eu-lager-de-geprueft` (kein Produkt trägt ihn); die Klausel «ab EU-Lager 2–7 Werktage» im Lieferzeit-Text ist weg. 25 Produkte: Tags `eu-lager` und `schnelle-lieferung` entfernt (alle Schreiber lesen den Tag), 20 Beschreibungen «Lieferung 2–7» → «Lieferung 10–20 Werktage». Rücklesen 25/25.

**Rücknahme:** `SCHARF=1 python3 dropship/eu-lager-3011/zurueck.py` (Sicherungen liegen hier). **Nicht zurücknehmen**, bevor Schritt 2 (CJ-Bestand DE, Fracht DE→CH) und Schritt 3 (Bestell-Engine ab DE) belegt sind.

**Offen:** Sammlungen `eu-lager-schnell` (Regel Tag eu-lager, jetzt nur noch Entwürfe) und `express-lieferung` (8 Entwürfe, Text «im Handumdrehen») sind ohne aktive Ware.
