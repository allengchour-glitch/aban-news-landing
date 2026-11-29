# Hero-Produkte (Betreiber 29.11.2026 «zeige mir 10 hero produkten … 3 ne 10 ne 1 denke nicht 2 auch ned»)

Vorgeschlagen wurden 10 nach Zahlen (Bestellungen/Warenkörbe CH, 30–90 T). Gestrichen: 1 Rizinusöl-Wickel, 2 LED Wasserwellen Projektionsleuchte, 3 Polygel-Set, 10 BRUDER Krone Big Pack → **6 Hero-Produkte**:
Mini-Projektor YG300 · Thermo-Strumpfhose · Dreifach-LED-Makeup-Spiegel · Smartwatch Damen Bluetooth-Telefonie · Magnetisches kabelloses Handy-Ladegerät · Kurze Kapuzenjacke mit Fellkragen.

**Umsetzung (Live-Theme 214565814663, Marke `LX-HERO-PINS-2911`, Sicherungen `*.vor-hero-2911` hier):**
- `sections/luxe-edit-home.liquid`: neue Einstellung `home_hero_products` (bis 6 Produkte); die Pins stehen ganz vorne in «Trends entdecken» (erste Startseiten-Produktreihe nach den Einkaufswelten), danach die wechselnde Pool-Auswahl (alle 4 h). Die Chargenmarke `rueckhol-0907` (> 10'000 Produkte) sperrt Pins NICHT (sie steht in `lx_trend_stops` und hätte Thermo-Strumpfhose und Smartwatch ausgeblendet); alle anderen Sperr-Tags und «nicht-…bewerben» gelten weiter.
- `templates/index.json`: `home_hero_products` = die 6 Handles (Reihenfolge = Anzeige).
- Mini-Projektor: Titelbild getauscht (vorher Lieferanten-Infografik «Product Analysis», jetzt sauberes Produktfoto, MediaImage 77488688628103 auf Position 1; vorher Position 3).
- Gemessen: Startseite zeigt 18 Karten, die ersten 6 = Hero-Produkte (3 von 3 Abrufen), Handy-Screenshot geprüft.
- Wechseln: Handles in `home_hero_products` ändern (Theme-Editor oder per API). Rückweg: Einstellung leeren oder die Sicherungen zurückspielen.
- Ehrlich dabei: alle 6 sind Direktversand aus Asien (10–20 Werktage); die Produktseiten zeigen «Lieferung vor Weihnachten nicht garantiert».

## Ausbau auf 9 Hero-Produkte (29.11. ~21:30 UTC)
Betreiber: «hm die sind gut aber das sind nur 1 bestellung» → Beleg gewechselt auf Bewertungen (Shop hat nur 26 Bestellungen in 90 T; mehr als 1 nur Rizinusöl-Wickel 5 und LED Wasserwellen 2, beide vom Betreiber gestrichen). Bulk-Export aller aktiven Produkte mit `reviews.rating_count` (2'099 mit Bewertungen). Vorschlag 1 NIBOSI Herrenuhr (8 Bew., 4,88), 2 Winter-Hausschuhe (8, 5,0), 3 Wireless Gamepad (8, 5,0), 4 Liebespaar-Statue (12, 5,0) → Betreiber «3 nein» → 1, 2, 4 dabei.
Reihenfolge (home_hero_products, Limit im Schema 6 → 10): Mini-Projektor · Thermo-Strumpfhose · NIBOSI Herrenuhr · Dreifach-LED-Makeup-Spiegel · Winter-Hausschuhe · Smartwatch Damen · Magnetisches Handy-Ladegerät · Kurze Kapuzenjacke · Liebespaar-Statue. Startseite: 21 Karten (9 Hero + 12 wechselnde). Sicherungen `*.vor-hero9-2911`. Reserve: Winter-Fleece-Ski-Handschuhe (608600), Augenbrauen-Epilierer (5121f6), Bondi-Blue-Katzenpullover, wasserdichte Digitaluhr.
