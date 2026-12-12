# LuxeStyle · Zwei redaktionelle Entwürfe vom 12.12.2026

Stand R424, noch keine Veröffentlichung. Vor der Anwendung ausdrückliche Freigabe für die zwei Artikel und den Bildwechsel prüfen. Keine Änderung an Preisen, Rabatten, Kampagnen, Handles oder Indexierung.

## Das soll sich ändern

- Im Ratgeber «Jumpsuits Damen» führten alle fünf Produktempfehlungen zu Baby- oder Hundeartikeln. Auf dem Titelbild sind drei Babybodys. Der Entwurf zeigt einen Neckholder, einen Jumpsuit mit Pailletten und einen mit Bindedetail. Das Foto für das Titelbild gehört zum ersten Modell. Die deutsche FAQ samt JSON-LD bleibt unverändert. Die französische Fassung enthält einen eigenen kurzen Ratgeber.
- Bei «Geschenke unter CHF 30» lag ein Rouge für CHF 38.90 über der Grenze. Das abgebildete Etui mit Schiebemechanik ist ein anderes Modell. Vorgesehen sind die weisse Tasse in 325 ml für CHF 22.90 mit direktem Editor-Einstieg, das schwarze Kartenetui für CHF 16.90 und die Ladestation für CHF 18.90 mit Hinweis zur Prüfung der Smartwatch. Der externe Editor 6.4.0 zeigt auf FR teilweise deutsche Beschriftungen. Die Tasse ist erst nach Gestaltung bestellbar.
- Die vier HTML-Dateien sind Artikeltexte. Die gleichnamigen JSON-Dateien enthalten Titel, Kurztext und Suchfelder. Die separate PDF zeigt die neue Produktauswahl und die zugehörigen Fotos. Sie ist eine Vorschau der Auswahl. Das Shop-Layout bestimmt die spätere Darstellung.

## Sichere Übernahme

1. Beide Artikel im Shop luxestyle.ch in CHF lesen und sichern. In vergleich.json stehen die bisherigen Artikel-IDs, Änderungszeiten und SHA-256 der deutschen HTML-Texte in UTF-8. Bei Abweichung einen neuen Vergleich erstellen und zwischenzeitliche Bearbeitungen erhalten.
2. Produkt und Variante, Verfügbarkeit, CHF-Preis, Bildzuordnung und Nutzungsrechte prüfen. Die vorgeschlagenen Bilder in vergleich.json stammen vom jeweiligen Variantenfoto. Kein Ersetzen von Bildern ohne entsprechenden Änderungsumfang. Die öffentlich prüfbaren Produktseiten in FR haben weiterhin noindex.
3. DE- und FR-Entwurf mit dem aktuellen Artikel, Suchfeldern, Titelbild und Übersetzungen vergleichen. Kein zweiter Artikel. Die deutschen Suchfelder sind global.title_tag und global.description_tag. Für FR die aktuell angebotenen Schlüssel und Digests nach der DE-Änderung lesen. Keine Übersetzungen aus früheren Digests übernehmen.
4. Nur freigegebene Felder nach Prüfung des konkreten Diffs übernehmen. Bei unklarem Ergebnis zuerst nachlesen. In beiden Sprachen Admin und öffentliche Mobilansicht mit Titel, Kurztext, Suchfeldern, FAQ, Foto, Links, Preis und Kaufbarkeit kontrollieren. Bei der Tasse den Einstieg #lspod-start testen. Kein Probeauftrag.
