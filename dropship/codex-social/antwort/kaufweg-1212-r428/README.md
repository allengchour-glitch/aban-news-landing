# LuxeStyle · 12. Dezember 2026 · R428

Diese Version verfeinert die fünf Vorschläge aus R427. Entwurf, keine Shopify-Änderung. Sie enthält keine Theme- oder Werbefreigabe. Der separate Vorschlag für og:image aus R427 bleibt unangetastet.

## Was die Kundschaft sehen würde

- **Ratgeber für Hoodies 1015890444679**. Ein Variantenfoto pro Auswahl, zuerst das ganze Set. Die Verknüpfungen öffnen den grauen Hoodie mit blauer Hose zu CHF 39.90, den einzelnen weissen Hoodie zu CHF 28.90 oder die einzelne blaue Hose zu CHF 28.90, jeweils in M. Unter dem Preis steht der tatsächliche Name aus dem Menü. Alle vier Angebote zu CHF 27.90 waren bei der Kontrolle XS-Einzelteile.
- **Ratgeber für T-Shirts 1015785816455**. Die Fotos der beiden Damenmodelle führen direkt zu Gelb-Grün in M für CHF 20.90 und Schwarz in M für CHF 25.90. Grösse nach Körper- oder Kleidermassen unterscheiden. Pflege nach Etikett. Die FAQ und ihre strukturierten Daten entsprechen einander.
- **Preppy 15493919900033**. Unter «Farbe» wählt man auch die Ausführung. Auf der französischen Produktseite heissen die Felder zurzeit «Farbe» und «Grösse». Die Hinweise verwenden diese Texte. Optionen selbst unverändert. Die vorhandene allgemeine Servicezeile im deutschen Original ist unangetastet und kein aktueller Lieferzeitbeleg.
- **Wickel 16592643817863**. Der überarbeitete französische Einstieg unterscheidet «Enveloppement abdominal · Velcros» von «Set ventre + cou · Velcros» und nennt den fehlenden Ölinhalt. Nur französischer Inhalt.
- **Campingschrank 15493190222209**. Wie R427, nur den abgebrochenen deutschen Suchtext durch Masse, Fächer und Farbauswahl ersetzen. SEO-Titel erhalten.

Die fünf Diff-Dateien vergleichen die aktuellen Shopify-Felder mit den Vorschlägen. `entwurf.json` enthält diese fünf Entwürfe mit IDs und Stand. Die vier HTML-Dateien sind vollständige Artikelinhalte für Shopify. Ihre Links sind relativ zur Shop-Domain. Die separate interaktive HTML-Datei für den Inhaber enthält lokale Fotokopien und echte Shoplinks, keine Kundendaten, externen Skripte oder Kaufaktionen. Kein Upload des Werkzeugs in Shopify.

## Prüfstand und Wiederholung

Shop und Marke bestätigt. Öffentliche Seiten beider Ratgeber und der acht Auswahlen am 12.12.2026 kontrolliert. Fünf Bildschirmbreiten je Artikel und Sprache im lokal geladenen Shop mit den fünf vorhandenen Stylesheets, ohne externe Skripte. 320, 375, 390, 768 und 1440 Pixel. Alle 50 angezeigten Bildlinks führten in der Prüfung zur richtigen Variante. Bildfläche über den Link erreichbar, Preis sichtbar, keine horizontale Überschreitung der geprüften Produktzeile. Prüfung der lokalen Vorschau mit 64 Kombinationen aus Sprache, Auswahl und Bildschirmbreite. Kein Live-Checkout, keine Aussage über die Auslieferung nach Shopify-Speicherung oder tatsächliche Käufe.

Bei einem regulären Nachtest zuerst die aktuellen Daten mit `ziele.json` vergleichen. Dafür die bereits gelesenen 200-HTML-Antworten der Produktseiten in Reihenfolge der Liste als 0de.html, 0fr.html bis 7fr.html lokal in einem Ordner ablegen. Die Sprachpfade haben für FR ein vorangestelltes /fr, die Varianten bleiben identisch. Dann `python3 abgleich.py ORDNER` verwenden. Es braucht Python und lxml. Das Skript ist lokal und liest keine Kundendaten. 0 bedeutet Übereinstimmung der statischen Angaben, 1 bedeutet Abweichung, 2 bedeutet mindestens ein unbekanntes Ergebnis. Fehlende Seiten, fremde Canonicals, fehlende Währung oder fehlende Sprache bleiben unbekannt. Der Test prüft die Vorauswahl, Galerie, Optionsnamen, CHF-Preis und den Zustand der Schaltfläche im HTML. Sichtbarkeit und Funktion nach Ausführung der Shop-Skripte gesondert prüfen. Ein abweichender Linkvorschau-Tag ist kein Beleg für ein falsches Galeriebild.

Setpreisprüfung und Bildzuordnung wie in R427. `python3 setpreis.py set.json hoodie.de.html de` prüft mit dem aktuellen Admin-Produkt inklusive aller Varianten. FR entsprechend. Bei neuen Fotos erst neu zuordnen. Dieser Test prüft nur das Preppy-Produkt.

Vor dem Schreiben die konkrete Bestätigungsliste beachten. Bei einer ausdrücklichen Entscheidung den neuesten Eintrag, Bilder, Bildrechte für den jeweiligen Kontext, Variante, Preis und Sprachfassungen erneut abgleichen. Es gelten weiterhin die Grenzen für Werberechte und Social. SEO-Felder erhalten, Übersetzungs-Digests nach DE frisch lesen. Rendern, Bildnavigation und Auswahl öffentlich DE und FR zurücklesen, auch nach Shopify-HTML-Bereinigung. Keine Änderung der Indexierung, Optionen, Preise, Werbung oder Zeitpläne. Bei bereits beantworteter Frage nicht erneut fragen.
