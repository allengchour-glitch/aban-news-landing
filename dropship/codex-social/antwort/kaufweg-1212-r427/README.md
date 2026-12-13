# LuxeStyle · Kaufweg im Shop · 12.12.2026

Stand 21.34 Uhr Zürich. Vorschlag zur Prüfung. Fünf bestehende Shopify-Einträge, keine veröffentlichten Änderungen. Der Theme-Vorschlag ist separat. Dieser Ordner autorisiert weder Importe noch Werbeausspielung. Keine Bestellung.

## Die fünf Einträge

| Shopify | Befund | Vorschlag |
|---|---|---|
| [Wickel 16592643817863](https://luxestyle.ch/fr/products/rizinusol-wickel-wiederverwendbar-bauch-nacken) | Beide französischen Suchfelder veraltet. Der Titel suggeriert zwei Teile. | Nur FR. Gleich am Anfang Einzelstück oder Duo und fehlendes Öl erklären. 66048961905031 schwarz mit Klett CHF 16.90, 66048961970567 Set mit Klett CHF 22.90. Die französische Seite bleibt noindex. |
| [Schrank 15493190222209](https://luxestyle.ch/products/faltbarer-outdoor-campingschrank-mit-tisch-602400) | Deutscher Suchtext endet mit «Jetzt –10% mit Code…». | Nur die Beschreibung ersetzen, gleichen SEO-Titel beibehalten. Armeegrün 68462115127687 CHF 79.90. Masszeichnung zeigt 40 × 40 × 58 cm. |
| [Preppy 15493919900033](https://luxestyle.ch/products/hoodie-set-mit-geradem-bein-im-preppy-stil-609200) | 90 Varianten, 15 unterschiedliche Variantenbilder. 10 Fotos zeigen Sets, 2 Hoodies, 3 Hosen. Vier Ausführungen zu CHF 27.90 zeigen ausschliesslich Einzelteile in XS. | DE/FR den Umfang je Auswahl erklären. Keine Preis-, Bestands- oder Optionsänderung. Optionen «pants» und «wide leg pants» werden anhand der Fotos erklärt. Vor Umbenennung Auswirkungen auf Varianten und externe Zuordnung prüfen. |
| [SEO-HOODIE 1015890444679](https://luxestyle.ch/blogs/ratgeber/hoodies-kaufen-damen-guide) | 8 redaktionelle Links zu 4 Produkten. Zweimal Herrenmodell, zweimal Set ab CHF 27.90. Kein direkter Link zu einer bestätigten Auswahl für diesen Setpreis. Titelbild zeigt Pullover ohne sichtbare Kapuze. | Drei Varianten von einem Produkt in M. Weiss 56080812999041 CHF 28.90, grauer Hoodie mit blauer Hose 56080811032961 CHF 39.90, Hose 56080813785473 CHF 28.90. |
| [SEO-SHIRT 1015785816455](https://luxestyle.ch/blogs/ratgeber/t-shirts-kaufen-damen-ratgeber) | 0 von 5 bisherigen Zielen als Damen-T-Shirt bestätigt, 4 Herrenartikel, 1 Outdoor-Shirt. | 2 von 2 im Entwurf. 15503164506497 / 56123446165889 Gelb-Grün M CHF 20.90 und 15500261785985 / 56107210211713 Schwarz M CHF 25.90. FR-Produktnamen sind noch deutsch. |

Änderungen je Eintrag stehen in den fünf Diff-Dateien. `entwurf.json` enthält vollständige Textvorschläge und die damaligen Zeitstempel. Die Produktbilder für die Ratgeber sind Vorschläge aus den jeweiligen Varianten, keine externe Werbefreigabe. Vor einer Veröffentlichung Freigabe der konkreten Liste, Nutzung der Bilder im Ratgeber, aktuelle Identitäten, Daten, Digests und Diff prüfen. DE vor FR, dann neue Digests lesen. Keine Änderungen an Handles oder Indexierungsregeln. Bei Abweichung nur die betroffene Änderung neu vorbereiten. Öffentlich DE und FR gegenlesen. Keine erneute Freigabefrage zu bereits bestätigtem Umfang.

## Wiederholbare Kontrolle

Die bestehende Linkzielprüfung erkennt Erreichbarkeit. Der zusätzliche lokale Test vergleicht für genau dieses gemischte Angebot den Preis und die Auswahl mit 15 manuell geprüften Fotos. Nur im ohnehin fälligen SEO-Schritt einsetzen. Keine Massensuche, kein Zeitplan, keine Netzwerkanfragen im Test.

1. Aktuelle Antwort zum Produkt als `set.json` mit Schlüssel `product` bereitstellen. Benötigt werden id, handle, onlineStoreUrl, status, variantsCount.count und vollständig variants.nodes mit id, title, price, availableForSale und media(first:1).nodes.preview.image.url. Shop und Währung separat verifizieren. Das Skript prüft keine Lagerorte.
2. Öffentliche Seite in DE und FR lokal lesen. Dann `python3 setpreis.py set.json de.html de` und `python3 setpreis.py set.json fr.html fr`. Python 3 mit lxml. Die Dateinamen sind Beispiele für die neu gelesenen Seiten. Der Entwurf lässt sich mit hoodie.de.html und hoodie.fr.html prüfen.
3. Exit 0 bestätigt die geprüften Preisangaben im Text. Exit 1 zeigt einen Widerspruch. Exit 2 bedeutet unbekannt, etwa bei fehlender Variante, unvollständiger Quelle, neuem Bild, uneindeutigem Text oder fehlendem Modul. Geänderte Referenzen erst nach Sichtprüfung aufnehmen. Vor Änderungen immer die betroffene Seite selbst prüfen. Keine automatische Preisänderung.
4. Gegenprobe vom 12.12. auf den öffentlichen Seiten je zwei unzutreffende Setpreise, in den Entwürfen je drei passende Varianten. 15 lokale Fälle einschliesslich Preisfehler, falscher Variante mit gleichem Preis, neuer URL, Sprache, fehlenden Daten und inaktiver Auswahl bestanden. Die Prüfung ergänzt die manuelle Kontrolle des Kaufwegs.

Die acht Produktauswahlen in `ziele.json` haben in DE und FR den erwarteten ersten Galerieeintrag, die gewählte Varianten-ID, den CHF-Preis und den passenden Canonical. Mit dem Kontrollbeispiel Weiss XS 56080812933505 wurden insgesamt 18 Smartphone-Ansichten mit den geladenen Shop-Styles bei 390 × 844 ohne JavaScript geprüft. Knöpfe nach Scrollen sichtbar und aktiv. Kein Warenkorb oder Checkout ausgeführt. Das ist keine Messung des Kaufabschlusses.

## Separater Vorschlag für geteilte Links

Die drei geprüften M-Links zeigen beim Teilen über og:image ein einheitliches Bild. Das Vorschaubild zur Hose 56080813785473 ist bei 370 Pixeln bytegleich mit dem grauen Hoodie 56080813195649. SHA-256 eb3a9a1adc4340f2d9a5185098d0d83fafe54b41d5671d5955a7dba1b664d6ea. Auf der Produktseite selbst stimmt das erste Bild. Das Verhalten einzelner Plattform-Caches bleibt offen.

`variantenfoto.patch` bezieht sich auf snippets/meta-tags.liquid im Theme 214565814663, MD5 4059cb2855cb4d2cb167371ba604803e. Er wählt nur bei expliziter Variante deren Bild, dann das bisherige Seitenbild oder Logo. Canonical, og:url und Preise bleiben gleich. Vorher und nachher mit `node test-foto.cjs original.liquid entwurf.liquid` geprüft. LiquidJS 10.31.0 mit simuliertem image_url und Testmassen. 16 Fälle lokal bestanden. Ausserhalb des geprüften Bildabschnitts ist die Datei bytegleich. Nur ein technischer Entwurf. Vor einem separaten Theme-Entscheid in einer Vorschau auf wirklich gerenderte Tags prüfen. Keine Theme-Änderung und keine Veröffentlichung.
