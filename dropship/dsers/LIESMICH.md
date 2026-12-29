# Artikel aus der App DSers (AliExpress)

Seit 29.12.2026 kommen Artikel auch über DSers in den Shop (die ersten neun in der Nacht, je eine Artikelnummer der Form «14:193» oder «136:173#Black;…»).

**Bestellen:** kein Automat. Der Betreiber löst die Bestellung in DSers aus (Shopify → Apps → DSers → Bestellungen) und zahlt bei AliExpress. Die Bestell-Ampel nennt es bei jeder Bestellung und wird nach 45 Minuten ⚠️.

**Stündlich von selbst** (`automation/dsers_pflege.py`, Aufseher): neue Artikel ins Verzeichnis `dropship/_dsers_artikel.tsv` (schützt sie vor `ohne_lieferantenref_guard.py`), nur Lagerware verkaufen,
Einkaufspreis als Streichpreis weg, Preis unter der Verlustgrenze auf den Hauspreis, «Ships From» weg, ausverkauft → Entwurf mit Tag `dsers-ausverkauft` und bei neuem Lager zurück.

**Von Hand, sobald im Keepalive «DSERS: … ungepflegt» steht** (rund 10 Minuten für neun Artikel, Vorlage = die Dateien vom 29.12.):
1. Bilderbogen ansehen: Was wird geliefert? Verbotene Ware (Liste in `dropship/codex-auftrag-2812/LIESMICH.md`) → Entwurf.
2. `dropship/massnahmen/2912-dsers.jsonl`: Auswahl auf Deutsch, Warengruppe, Gruppen-Tags, `quelle-dsers` → `SCHARF=1 python3 automation/massnahmen.py DATEI`
3. `dropship/texte-von-hand/2912-dsers.jsonl`: gelieferte Farbe in die Punkte, Markenname des Verkäufers weg → `texte_von_hand.py`
4. `dropship/dsers/2912.json`: Felder mit einem Wert weg, Google-Kategorie, deutsche Adresse, Preis, alle Kanäle → `SCHARF=1 python3 automation/dsers_pflege.py --pflege DATEI`
5. Farbe und Länge in einem Feld → `auswahl_trennen.py ID`; Hauptbild ohne Werbetext (zuschneiden, `upload_to_shopify_cdn.mjs` mit `ALS_BILD=1`), Bild der Ausführung = geliefertes Bild, fremde Farben weg (`handentscheide.py`).

Sicherungen: `dropship/dsers/sicherung.jsonl`, `dropship/massnahmen/`, `dropship/handentscheide/sicherung.jsonl`.
