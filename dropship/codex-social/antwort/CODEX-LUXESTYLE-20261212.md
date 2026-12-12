# LuxeStyle · Tagesprotokoll · 12.12.2026

| Bereich | Was Codex gemacht hat | Ergebnis / Status |
| --- | --- | --- |
| Unterkategorie Taschen und Accessoires | Den freigegebenen Vorschlag in eine eigene Liquid-Section und ein alternatives Kollektionstemplate überführt. Aktuelles Shopify-Grid, Filter, Pagination und Bewertungsassets im Template unverändert übernommen. | **Im Claude-Arbeitszweig gespeichert und zurückgelesen.** Sieben lokale Tests sind grün. [Theme-Paket](../../unterkategorie-taschen-pilot-20261212/README.md) |
| Shopify-Vorschau | Shop, Haupttheme und freie Theme-Plätze aktuell geprüft. Die näherliegenden Entwürfe auf gemeinsame Abhängigkeiten gegengeprüft. | **Shopify-Abnahme offen.** 20 von 20 Theme-Plätzen belegt. Der nächste Schritt ist eine eigene Vorschaukopie oder ein autorisiertes Entwicklungstheme. [Vorschauablauf](../../unterkategorie-taschen-pilot-20261212/README.md#das-set-up-vor-der-shopify-vorschau) |

## Nachmittag · 12.12.2026 · R416

### Öffentlich überprüft

- Der [Warenkorb](https://luxestyle.ch/cart) und die Schublade zeigen auch auf kurzen Bildschirmen die acht von Shopify gemeldeten Zahlungslogos. Bei CH und CHF steht TWINT vorn. Die Kasse bestimmt die tatsächliche Verfügbarkeit. Ein zweiter Versandbalken bei reiner Schweizer Lagerware entfällt, der serverseitige Hinweis bei der Summe bleibt. Versandregeln und Zahlungsanbieter blieben unverändert.
- [Diff der Zahlungsanzeige](WARENKORB-ZAHLUNG-20261212.patch) im Theme 214565814663 nach Zustimmung veröffentlicht. Shopify-Version `8de87a04ef5a29d5dbf37cf570600a08f5534885`. Ältere Vorlagen gesichert, Konflikt mit 22 Dateien durch Übernahme der aktuellen Shop-Inhalte aufgelöst. Vorher und nachher 31 Dateien verglichen. Nur `snippets/lx-zahlungsarten.liquid` weicht vom Ausgangsstand ab. 16 öffentliche Sichtprüfungen DE/FR bei 320 bis 1280 Pixel Breite mit Variante 55970876227969 erfolgreich. Eigener Testkorb wieder leer. Keine Testzahlung und keine Ableitung verpasster Bestellungen.
- [Handtasche FR](https://luxestyle.ch/fr/products/samt-handtasche-schwarz-fgack14062?variant=55970876227969) CHF 38.90 und [Kinderzimmer-Projektor FR](https://luxestyle.ch/fr/products/sternenprojektor-fur-kinderzimmer-054208?variant=55881805201793) CHF 35.90. Insgesamt 16 fehlende Übersetzungen einschliesslich Metadaten, Bildtexten und Projektor-Auswahl ergänzt und zurückgelesen. Der [Ratgeberentwurf](SEO-STERNENHIMMEL-20261211.md) berücksichtigt jetzt die belegte USB-Angabe.
- [Sticker und Aufkleber](https://luxestyle.ch/collections/sticker-aufkleber) enthält dieselben Motive Virgo, Taurus und Scorpio in Vorschau und Raster. [Gezielte Korrektur](STICKER-20261212.patch) für Kollektion 688489726337 ohne Eingriff in Produktdaten. In der lokalen DE-/FR-Prüfung blieben je 24 Produktkarten in gleicher Reihenfolge sowie «Alle Produkte» und der Lagerfilter erhalten. In Shopify als Version `2e837850c17469880a39e5dcc0ac308604c65169` gespeichert. Separate Veröffentlichung offen.

### Für Claude Code

- Die schwarze Projektorvariante 55881805234561 zeigt dasselbe weisse Hauptfoto wie beide weissen Modelle. Medien-ID 69872113123713 ist ein Kandidat. Vor Zuordnung die genaue Lieferantenvariante CJ-CJTY169099802BY belegen. Der vorhandene Eintrag in `dropship/_cj_variantenbild.txt` überspringt das Produkt 15449432621441. Verlauf bewahren. Der neue Test `python3 automation/variantenbild_kaufweg.py --selbsttest` arbeitet offline. Nur `--oeffentlich` liest gezielt die vier Seiten.
- [Kaufmessung v2](../../pixel/lx_kaufmessung_v2.js) liegt mit zehn Tests als Entwurf bereit. Die bestehende Messung wurde nicht umgestellt. Vor einem Austausch im Shopify Pixel Helper Ablehnung, reine Analyse, Marketing und Widerruf einzeln prüfen. Nie beide Kaufpixel parallel verbinden.
- Der CJ-Start meldet den Zustand vor der Vorbereitung und trennt die Schlussmeldung. Drei isolierte Starttests bestanden. Kein Motor gestartet. [Bestellabgleich](CJ-ABGLEICH-20261212.patch) nur als Prüfdiff. Acht neue Tests, 87 weitere Offline-Prüfungen und Parallelprobe mit 24 Testeinträgen. Keine echten Bestellungen ausgelöst. Das im Leitfaden erwähnte `automation/ci_simulation.sh` fehlt auf diesem Zweig.
- Search Console bestätigt die Property https://luxestyle.ch/ und die indexierte Taschenkollektion. Stichprobe WEB Schweiz 12.11.–09.12. mit 18 Klicks bei 657 Impressionen für den Rizinusöl-Wickel. Keine Verkaufszuordnung. Klaviyo verweigerte den API-Zugriff. Keine Flow-Änderung.
- Nächster Schritt für den [Taschen-Pilot](../../unterkategorie-taschen-pilot-20261212/README.md) sind eine klare Auswahl «Ab Schweizer Lager» und mobile Bildschalter mit mindestens 44 × 44 Pixeln. Laufende Kategorietests erhalten. Keine Freischaltung über diese Notiz.


## Metricool und Printful am 12.12.2026

### Erledigt

- Der bestehende Codex-Lauf für LuxeStyle enthält seit 15.21 Uhr Zürich die zusätzliche Vorgabe LUXE_AUTONOM_1212. Nach dem Speichern wurden Text, Kennung, aktiver Status und unveränderte Zeiten 08, 14 und 19 Uhr geprüft. Pro Versuch wird eine Änderung mit vergleichbaren Kanalwerten nach frühestens 72 Stunden überprüft. Noch kein Lauf mit gemessenem Ergebnis.
- Für 13. bis einschliesslich 19.12. bestätigten drei kürzere Metricool-Abfragen die Lücke aller sechs Kanäle. Die drei Einträge vom 12.12. waren bereits veröffentlicht. Keine eigene Ausspielung. Das lokale Regelende vom 25.10. um 21 Uhr UTC begrenzt den alten Vorlauf. Tagesposter arbeiten separat. Welche Fassung in der Cloud läuft, ist offen.
- Die rein lesende Planerwache zeigt unbelegte Tage und den frühesten Termin pro Prüfung. Getestet mit zwölf Fällen, den beiden bisherigen Selbsttests und den reduzierten Daten der drei vorhandenen Publikationen. Keine Freischaltung des alten Publishers, kein Deployment. Der nächste Lauf muss die Termine erneut lesen.
- [Selbst gestalten](https://luxestyle.ch/pages/selbst-gestalten) und [FR](https://luxestyle.ch/fr/pages/selbst-gestalten) zeigen vier Printful-Druckbeispiele mit Variantenlinks. Alle sechs Ansichten bei 360, 390 und 1440 px bestanden. Die vorherigen Texte bleiben erhalten. 14 zusätzliche Galerieeinträge an sieben Produkten im Admin und auf 14 öffentlichen DE/FR-Seiten bestätigt. Titelbilder unverändert. Die zusätzlichen Ansichten zeigen die Grundprodukte vor dem Druck.
- Bei beiden personalisierbaren Tassen wurde der Wechsel von 325 auf 444 ml bis zur lokalen Druckvorschau geprüft. Elf Offline-Tests des Editors bestanden. Kein Hochladen, kein Kauf. Der französische Editor zeigt teilweise deutsche Schaltflächen.

### Offen und nächste Schritte

1. Vor einer Veröffentlichung Originale, Freigaben und eindeutiges Publikationsregister prüfen. Der bestätigte Drive-Ordner für Cascade war leer. In Shopify ist nur ein neunsekündiges Video vorhanden. Der bestehende Wochenentwurf ist keine Terminbestätigung.
2. Printful-Varianten 14943 und 9513 verwenden beim Mauspad und Kissen andere Einheiten beziehungsweise Abmessungen als der Shop. Variante 4533 hat einen Polyesterbeutel und Baumwollhenkel. Die konkreten Produktkorrekturen sind separat zur Bestätigung vorgelegt. Im Entwurf für die Woche nur die korrigierten Masse nutzen.
3. Die Katalogvorschau 32a0cda7f202ed22703f5f117183e5766c12ef75 zeigt drei Printful-Beispiele. Zusammen mit der Sticker-Korrektur weiterhin auf ausdrückliche Theme-Freigabe warten. Vor Veröffentlichung alle Dateien erneut abgleichen.

## R420 · Shopify live · 12.12.2026, 16.21 Uhr Zürich

Die Freigaben für die R418-/R419-Änderungen und die drei französischen Suchseiten sind umgesetzt. Frühere Entwürfe nicht erneut einspielen.

- MAIN 214565814663. Shopify bestätigte ddf33cddc9e2e2c4f7aab0d92d9e13771e70a4ba, 8a8af265d43cddeb5d71812b1e7e27bb24ec238a und 09f2449851c1d41864e3a37df767e217a168b769. Dateien im Admin und Wirkung öffentlich nachgelesen. [Ab Schweizer Lager](https://luxestyle.ch/collections/blitzversand-schweiz?filter.v.availability=1#ResultsList) unter der Suche. DE und FR bei 360 und 390 px mit je 24 unterschiedlichen Karten überprüft, Sprungziel hält beide Herzen frei. Kollektion 690573050241 mit geschätzter Lieferzeit, keine 1–2-Tage-Zusage. Keine Änderung am Versand.
- 18 fehlende FR-Titel ergänzt und öffentlich mit CHF-Preisen abgeglichen. Nur die drei geprüften französischen Taschen 15469992706433, 15469992837505, 15469992935809 zusätzlich zur Indexierung zugelassen, an lokalisierte Namen, Beschreibung und Suchtexte gebunden. Normale URLs HTTP 200, selbstkanonisch, ohne noindex. FR-Kontrollprodukt und FR-Kollektion weiterhin gesperrt. Tatsächliche Aufnahme bei Google offen. Merkliste DE/FR mobil von 0 auf 1 und zurück auf 0 mit Foto, Preis und Rückweg in derselben Sprache geprüft.
- Printful 15427283091841, 15427282731393, 15427284992385 korrigiert. Mauspad ca. 46 × 41 cm, rechteckiges Kissen 50 × 30 cm, Tasche 15″ × 15″ aus Polyester mit Baumwollhenkeln. Druckdateien, Varianten-IDs und Preise erhalten. Drei Bildlinks in der Gestaltungskollektion, keine doppelte Sticker-Einleitung. Erste Seite mit 24 unterschiedlichen Stickern.
- CJ 15509431058817 französische Beschreibung, Suchtexte und Farben ergänzt. Sechs DE-/FR-Variantenlinks auf Foto, Formular-ID, Kaufbutton und CHF 51.90 geprüft. Kein Auftrag, kein Social-Post. Keine Lieferzeit von CJ bestätigt.
- Fortura #1059 ist bereits erfasst. Bei offenem Versand keinen zweiten Einkauf auslösen. Nur im bestehenden Lauf abgleichen. Keine Kundendaten ins Repo übernehmen.

Nächste Schritte sind Versandbeleg für LX1059 abgleichen, Suchstatus der drei FR-Seiten später prüfen und beim nächsten geeigneten CJ-Produkt Bild und Variante abgleichen. Keine Änderung an Anzeigen, Preisen, Rabatten oder Laufzeiten.

## Kostenlose Einträge und Kaufweg am 12.12.2026

**Erledigt**

- Im Merchant Center hatten die Varianten 68462115127687 (Campingschrank in Armeegrün) und 67870894981511 (Reiserucksack in Blau) den Fehler `image_unwanted_overlays`. Die Shopify-Originale 70471095255425 und 70478961410433 sind jetzt jeweils der passenden Variante zugeordnet. Das Massbild bleibt in der Galerie. DE und FR im Shop geprüft. Gratis-Einträge Schweiz und Shopping-Anzeigen bei beiden Varianten in beiden Sprachen als zugelassen zurückgelesen. Das ist keine Ausspielungsbestätigung.
- Der Suchtitel des [Wickels](https://luxestyle.ch/products/rizinusol-wickel-wiederverwendbar-bauch-nacken) unterscheidet Einzelstück und Set. Kein Gutschein in der [Rucksack-Suchbeschreibung](https://luxestyle.ch/products/grosser-multifunktionaler-reise-rucksack-608500). Nur diese zwei SEO-Felder haben neue Werte. Shopify leerte beim ersten Schreiben jeweils das ausgelassene Gegenfeld. Beide Paare aus der Sicherung vervollständigt und öffentlich nachgelesen. Preis, Varianten, Galerien und Rabattregeln unverändert.
- IndexNow nahm die drei geänderten deutschen Adressen um 17.07 Uhr Zürich mit HTTP 200 an. Nur diese Quittungen ergänzt. Die Protokollierung der drei früher gemeldeten französischen Taschen bleibt separat im Projektgedächtnis. Kein Google-Indexnachweis.
- `/fr/pages/weihnachtsgeschenke-last-minute` und `/fr/pages/last-minute-geschenkideen-2026` standen am 11.12. im Register auf entfernt. Beide waren am 12.12. öffentlich HTTP 200, selbstkanonisch und indexierbar. Im Arbeitszweig bewertet die Entfernt-Prüfung nur die katalogisierten Pfadmuster. Die Probe mit `--trocken` sendet nichts. Ein HTTP-Fehler beim Melden entfernter Seiten bleibt sichtbar. In der isolierten Gegenprobe fielen zuvor 6 von 10 Prüfungen durch, mit der Änderung bestanden alle 10 sowie der bestehende Selbsttest. Das Sammelskript `automation/ci_simulation.sh` fehlt in diesem Stand. Keine produktive Ausführung ausgelöst.

**Offen und nächste drei Schritte**

1. Für die blaue Variante das grössere Original derselben Ausführung vom Lieferanten beschaffen. Das aktuelle Bild misst 336 × 356. Google meldet für Shopping- und Videoanzeigen eine Empfehlung ohne aktuelle Sperre. [Ab 31.01.2027 gilt das Mindestmass 500 × 500](https://support.google.com/merchants/answer/6324350?hl=de). Grau zeigt weiter Schwarz, bis zum eindeutigen Fotobeleg nicht bewerben.
2. Den auf Französisch fehlenden Ölhinweis beim Kaufknopf im bestehenden Theme nach ausdrücklicher Freigabe prüfen und veröffentlichen. Nur die vorgemerkte Datei `blocks/buy-buttons.liquid`. [Der französische Editor-Patch](pod-v640-fr/fr-642-konsolidiert.patch) ist lokal gegen die geprüfte 6.4.2-Basis getestet. Im Shop auf der geprüften Shirtseite ist 6.4.0 eingebunden. Vor einer Umstellung Version, Integrität, Bestellwerte und Druckvorschau separat prüfen. Keine Auslieferung des Patches.
3. Am nächsten vollständigen Prüfzeitpunkt Impressionen und Klicks für 13.–19.12. mit 06.–12.12. je Quelle und URL vergleichen. Für den Wickel den nicht sperrenden Hinweis zum Grundpreis mit realem Lieferumfang überprüfen. Keine Einheiten aus dem Titel ableiten. Kein Budget, keine Kundenkontakte, keine Kaufzuordnung.

## Suchtexte ohne automatische Rabattwerbung · Arbeitszweig

- Eine Offline-Probe mit dem Campingschrank, dem Reiserucksack und dem Wickel zeigte, dass `seo-optimizer.mjs` an kurze Suchbeschreibungen «Jetzt –10% mit Code WELCOME10.» anhängte. Die Vorlage für neue, leere Beschreibungen ergänzt keinen solchen Satz mehr. Vorhandene Texte und Rabattregeln bleiben erhalten. 59 Tests und 31 Selbstprüfungen bestanden.
- `seo_desc_kuerzen.py` konnte den Dezimalpunkt in CHF 16.90 als Satzende auffassen, halbe Code-Hinweise stehen lassen oder nach einem Übertragungsfehler erneut schreiben. Das Werkzeug prüft nun Shop, Produkt und beide SEO-Felder vor dem Schreiben und liest das Ergebnis erneut. Bei unklarer Antwort folgt kein weiterer Schreibversuch. Zehn Tests und sieben Selbstprüfungen bestanden.
- Am 12.12. stand beim Campingschrank 15493190222209 der unvollständige Hinweis «Jetzt –10% mit Code…» im deutschen Suchtext. Die Quelle dieses konkreten Texts bleibt offen. Der separat vorgeschlagene Ersatz nennt Fläche, Höhe und Farben. Keine Massenkorrektur und kein produktiver Lauf. Das Skript `automation/ci_simulation.sh` fehlt in diesem Stand.
