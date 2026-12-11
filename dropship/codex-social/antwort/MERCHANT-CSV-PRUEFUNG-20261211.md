# Merchant Center und fünf CSV-Exporte · 11.12.2026

LuxeStyle CH ist in HYPD mit Zeitzone Europe/Zurich lesbar. Die Kontoprüfung lieferte eine leere Liste für Kontoprobleme. Kontoweite Aussage und Produktprüfung sind getrennt.

## Lieferstand

| Bereich | Geprüfter Befund | Status |
| --- | --- | --- |
| Schneidebrett aus Holz | Die französische Merchant-Liste zeigte einen deutschen Titel und «Griff Mittel». Shopify erhielt die fehlenden französischen Texte und Formatnamen. Das mobile Ziel zeigt «Avec poignée · moyen», dieselbe Variante, das Originalfoto und CHF 103.90. | **Google bestätigt.** Der exakte französische Merchant-Eintrag enthält «Planche à découper en bois, double face» und ist für kostenlose Einträge in der Schweiz freigegeben. Letzte Aktualisierung 18.10.29 Uhr Zürich. [Produkt](https://luxestyle.ch/fr/products/kochbrett-aus-massivholz-doppelseitig-629600?variant=67948186075527) |
| Futterspender | Fehlende FR-Texte und Auswahlwerte für zwei aktuelle Varianten ergänzt. Bei den zwei gebundenen Fotos den falsch kodierten Hinweis auf eine Doppelschale durch zutreffende Alternativtexte ersetzt. | **Shop live geprüft.** Schwarz und Weiss bleiben kaufbar zu CHF 80.90. Das weisse Originalfoto, die aktive Schaltfläche und die französische Auswahl wurden bestätigt. Der genaue Merchant-Stand der aktuellen und der alten Varianten ist offen. [Weisse Variante](https://luxestyle.ch/fr/products/automatischer-haustierfa-tterer-mit-doppelscha-635700?variant=68513500823943) |
| Bildfehler | Bereits eingereichte Farbvarianten der Teetasse und der schwarze Heizhandschuh erscheinen im aktuellen Ablehnungs-Ausschnitt wegen `image_unwanted_overlays` für kostenlose Einträge in CH/LI. Die Originale in Shopify überprüft. | Bei der Teetasse liegt für Farbton 2 kein sicher passendes sauberes Original vor. Beim Handschuh zeigt das saubere Detailfoto einen einzelnen Handschuh, das Paarfoto hat einen Textbalken. Die nächste belegbare Korrektur braucht ein sauberes Original des vollständigen Artikels. [Teetasse](https://luxestyle.ch/products/tassen-fur-heissen-tee-619300?variant=56066845606273) · [Handschuh](https://luxestyle.ch/products/intelligente-usb-heizhandschuhe-fur-den-winter-636200?variant=56052971897217) |

Nur französische Quellenfelder und zwei Bild-Alternativtexte geändert. Native Nachmessung bestätigte alle fünf Varianten-IDs, Preise und zugehörigen Foto-URLs. Die Google-Übernahme ist am exakten Schneidebrett-Eintrag belegt. Die mobile Shop-Prüfung ist ein Kaufbarkeitsbeleg, kein Verkaufsbeleg.

## Was die CSVs zeigen

Alle fünf Originaldateien tragen das Datum 10.12.2026. Die zwei Spalten namens «Titel» wurden nach Position getrennt gelesen. Der Produkttitel steht in Spalte 2 und der Fehlertitel in Spalte 8. Zwei Dateien enthalten dieselben 812 Fehlerkontexte. Die Summen nach Sprache, Feedlabel, Angebot, Land und Ziel wurden dedupliziert.

| Exportzeit | Zeilen |
| --- | ---: |
| 21.45.57 | 41’322 |
| 21.54.52 | 812 |
| 21.55.59 | 134 |
| 21.56.39 | 127 |
| 21.58.54 | 812 |

Die Exporte enthalten zusammen 42’083 unterschiedliche Fehlerkontexte. Davon betreffen **89 Kontexte 49 eindeutige Artikel-IDs in kostenlosen Einträgen**. Die häufigsten sind 40 nicht verfügbare Produktseiten, 22 Bildüberlagerungen, neun nicht anzeigbare Bilder, vier nicht verarbeitete Bilder, drei fehlende Titel und zwei fehlende Produktbilder. Die restlichen neun Kontexte sind Richtlinienmeldungen. Die CSVs liefern für diese Gruppen einen historischen Ausschnitt. Die 20’531 CSS-Kontexte stehen für Anzeigenziele, jeweils mit Shopping-Anzeigen und dynamischem Remarketing in der Exportansicht. Die gezielte Merchant-Stichprobe bestätigte zwei Beispiele mit CSS-Sperre in CH und zugleich Freigabe für kostenlose Einträge. 

## Gezielt offen

- **Alte Futterspender-Variante `68485853086087`.** Der CSV meldete «Produkttitel fehlt». Der alte Link lädt im Shop mittlerweile Schwarz. Weiss hat eine neue Varianten-ID. Deshalb sind der alte und der neue weisse Eintrag in Merchant anhand ihrer vollständigen Produktressourcen getrennt zu verifizieren. Die hier gelesenen Produktseiten lieferten keinen verlässlichen aktuellen Treffer für diese Ressourcen.
- **Grünes Hundegeschirr mit Leine.** Die aktuell gebundene Variantenaufnahme liefert HTTP 200, und die ursprüngliche grüne Variante war zu CHF 21.90 kaufbar. Der historische CSV-Fehler «Bild kann nicht angezeigt werden» ist damit im aktuellen Shop nicht reproduziert. Google-Verarbeitung bleibt offen.
- **Fototasse.** Shop-Preis, Verfügbarkeit, Währung, Varianten-URL und strukturierte Angebote passen für CHF 22.90 und CHF 25.90. Zwei aktive Shop-Produkte verwenden in diesen Grössen dieselben Printful-Modelle. Vor einem Eingriff sind die tatsächlichen Merchant-Ressourcen und das Bestehen beider Einträge zu bestätigen.
- **Produktseitenfehler.** Die Live-Stichprobe mit zwölf abgelehnten Angeboten enthielt acht Bildüberlagerungen und vier Seitenfehler. Ein DRAFT- oder absichtlich ausgeschlossener Artikel bleibt in der jeweiligen Quelle geschützt. Es folgt keine Katalogquote aus dieser Stichprobe.

## Neues CSS-Anzeigenkontingent · 11. Dezember 2026

| Bereich | Was Codex gemacht hat | Ergebnis / Status |
| --- | --- | --- |
| CSS-Produktkontingent | Das Konto LuxeStyle CH 5797470070 verifiziert und den aktuellen Screenshot mit einer gezielten Live-Stichprobe von zehn Angeboten abgeglichen. | Die Oberfläche meldet 27’286 betroffene Produkte (15,3 %). Bei einem Angebot bestätigt Google in CH `item_limit_reached_ads_css` für Shopping und weitere Anzeigenziele bei gleichzeitig freigegebenen kostenlosen Einträgen. Die Stichprobe belegt keine Katalogquote. [Google-Hilfe](https://support.google.com/merchants/answer/12658070?hl=de) |
| Kontingentanfrage | Den Text für ein Gesuch zur Erhöhung des Anzeigenkontingents in CSS-Ländern vorbereitet. Der Text bittet Google auch um das tatsächlich wirksame Limit der Schweizer Anzeigen. | **Vorbereitet.** Das Google-Formular verlangt Anmeldung. Die verfügbare Merchant-Verbindung liefert Diagnosedaten ohne Formularzugriff. [Google-Formular](https://support.google.com/merchants/contact/additional_items?hl=de) |
| Einreichung durch den Betreiber | Die Google-Bestätigungsseite aus dem Chat geprüft. Sie zeigt «Ihre E-Mail wurde gesendet». | **Eingereicht am 11. Dezember 2026.** Google hat den Versand bestätigt. In der gezielten Gmail-Abfrage war noch keine passende Fallnummer sichtbar. Die Entscheidung über das Produktkontingent steht aus. |

## HYPD · kostenloser französischer Eintrag für Wasser- und Futterspender

| Bereich | Was Codex gemacht hat | Ergebnis / Status |
| --- | --- | --- |
| HYPD-Quellen | Die ausgewählten Quellen des bestehenden Zugangs geprüft. | Merchant Center, Google Ads, GA4, Meta und Microsoft sind ausgewählt. Search Console ist verbunden, aber ohne ausgewählte Website. [LuxeStyle in Search Console auswählen](https://app.hypd.ai/sources?select=search-console&utm_source=mcp&utm_content=none_selected) |
| Kostenloser französischer Eintrag | Den exakten HYPD-Eintrag für den rosa Wasserspender geprüft. Sein deutscher Titel führte das Produkt als Futtermaschine. In Shopify 13 französische Texte für den einen Artikel ergänzt, einschliesslich Titel, Beschreibung, SEO und Farbauswahl. Fotos und Kaufbarkeit frisch geprüft. | **Im Shop live.** Das mobile Ziel zeigt «Rose / Distributeur d’eau» für CHF 24.90. Der separate rosa Futterspender liegt bei CHF 28.90. Beide Fotos und Varianten-IDs stimmen. [Rosa Wasserspender](https://luxestyle.ch/fr/products/automatische-futtermaschine-fur-hunde-1-8-l-bd40ba?variant=68513422639495) |
| Merchant-Übernahme | Denselben französischen Eintrag nach der Änderung gezielt über HYPD nachgelesen. | **Gratis-Einträge CH weiterhin freigegeben.** Der alte Titel ist dort noch vorhanden. Übernahme durch Google steht aus. Der französische Shop-Pfad lieferte weiterhin `noindex, follow`. |
