# Uhren, die beim Lieferanten Messgeräte sind (23.12.2026)

**Frage:** Folgeaufgabe 32 — welche aktiven Uhren/Armbänder verkauft CJ als Blutzucker-, Harnsäure- oder Blutfett-Messgerät?

**Gemessen:** 1'555 aktive Produkte gegen 3'777 CJ-Namen (Suche `product/list` nach Messwörtern, Abgleich über die Produkt-SKU).
179 Treffer: 24 mit Blutzucker/Harnsäure/Blutfett, 155 nur mit Blutdruck oder EKG. Keine der 24 steht in der Verkaufsauswertung der letzten 365 Tage.

**Getan:** die 24 auf Entwurf, Tags `medizinprodukt-pruefen` und `medizin-zweck-stoffwechselwerte`; zurückgelesen 24 von 24. Grund wie beim Fall StepGo:
ein Messversprechen ohne Zulassung; die Verpackung/App zeigt es auch dann, wenn unser Text schweigt.
Rückweg: `entwurf.py --zurueck` (vorher: `vorher.json`).

**Neuware:** Blutzucker sperrt das Datenblatt-Tor seit 22.12.; neu dazu die Regel `stoffwechselwerte` (Harnsäure, Blutfett; nur im CJ-Namen). Selbsttest 245/245. `--mutation` nicht gelaufen.

**Grenzen:** Gefunden wird nur, was die CJ-Suche unter diesen Wörtern zurückgab. Produkte, deren CJ-Name nicht in der Suche war, sind ungeprüft.
Die Zusatzbilder der 155 Blutdruck-/EKG-Uhren sind nicht gesichtet → Folgeaufgabe 53.
