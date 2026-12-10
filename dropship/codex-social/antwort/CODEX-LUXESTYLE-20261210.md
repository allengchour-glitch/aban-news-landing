# LuxeStyle · 10. Dezember 2026

| Bereich | Was Codex gemacht hat | Ergebnis / Status |
| --- | --- | --- |
| Bio-Regal | Die Weihnachtslichterkette an die erste Stelle gesetzt und die Reihenfolge der bisherigen 45 Einträge erhalten. Französischen Titel, Beschreibung und Suchangaben ergänzt. | Die Zugänge `/ig`, `/tt`, `/fr/ig` und `/fr/tt` führten per HTTP 301 zum erreichbaren Regal (HTTP 200). Die dort verlinkte Ausführung kostete beim Abgleich CHF 16.90. [Französisches Regal](https://luxestyle.ch/fr/ig) · [Lichterkette](https://luxestyle.ch/fr/products/weihnachtslichterkette-mit-roten-blumen-und-fr-664064) |
| Französische Rizinusöl-Kollektion | Drei fehlende französische Felder ergänzt und direkte Links für zwei khakifarbene Ausführungen des Wickels eingefügt. | Um 11.37 Uhr Zürich waren die Texte, die Open-Graph-Angaben und die Variantenlinks öffentlich lesbar. Der einzelne Bauchwickel mit Knöpfen kostete CHF 17.90, das Set für Bauch und Nacken CHF 22.90. Der Kaufknopf im Ratgeber führte bereits vor der Änderung zu einem kaufbaren Produkt. [Kollektion](https://luxestyle.ch/fr/collections/rizinusoel) · [Bauchwickel](https://luxestyle.ch/fr/products/rizinusol-wickel-wiederverwendbar-bauch-nacken?variant=66048961347975) · [Set](https://luxestyle.ch/fr/products/rizinusol-wickel-wiederverwendbar-bauch-nacken?variant=66048961446279) |
| Themenrecherche | Mit last30days v4.10.0 Reddit und Hacker News für den Zeitraum 10. November bis 9. Dezember 2026 auf passende Hinweise zu Dropshipping mit Schweiz-Bezug geprüft. | Die Stichprobe lieferte auf beiden Quellen keinen relevanten Treffer. Suchnachfrage und Verkaufswirkung bleiben offen. |
| BRUDER Bauset JCB 4CX | Die deutsche Meta-Beschreibung und `og:description` korrigiert. | Beide Beschreibungen wurden nach der Änderung um 12.01 Uhr Zürich auf der öffentlichen Seite bestätigt. Der geprüfte Preis betrug CHF 48.90. [Bauset](https://luxestyle.ch/products/bruder-bauset-jcb-4cx-baggerlader-mit-spie-fga01685) |
| Weihnachtslichterkette | Die falsche Angabe «0,2 K» im deutschen Produkttext entfernt. | Die Gegenprüfung nach 12.04 Uhr Zürich bestätigte die deutsche Korrektur bei CHF 16.90. Die französische Produktseite antwortete mit HTTP 200. Der Abgleich der Inhaltsprüfsummen bestätigte die vorhandene Übersetzung. [Deutsch](https://luxestyle.ch/products/weihnachtslichterkette-mit-roten-blumen-und-fr-664064) · [Französisch](https://luxestyle.ch/fr/products/weihnachtslichterkette-mit-roten-blumen-und-fr-664064) |
| Französische Jackenseite | Vier fehlende französische Felder ergänzt und die beiden Ausführungen um 12.05 Uhr Zürich im Admin und im öffentlichen Shop geprüft. | S kostete CHF 39.90, M CHF 41.90. Bei beiden war «Ajouter au panier» aktiv. Die kanonische französische Seite lieferte bei zwei Prüfungen `noindex, follow` und ist damit für die Indexierung ausgeschlossen. [Grösse S](https://luxestyle.ch/fr/products/gefutterte-jacke-mit-farbblocken-639300?variant=67737638044039) · [Grösse M](https://luxestyle.ch/fr/products/gefutterte-jacke-mit-farbblocken-639300?variant=67737638076807) |
| IndexNow | Die deutschen Produktseiten des BRUDER-Bausets und der Lichterkette gemeinsam gemeldet. | IndexNow bestätigte den Empfang der beiden URLs um 12.06.40 Uhr Zürich mit HTTP 200. Ob eine Suchmaschine die Seiten indexiert, ist offen. Die französische Jackenseite war wegen `noindex` von der Meldung ausgenommen. |
| Französische Variantenwahl der Jacke | Sechs französische Felder der Variantenwahl im Admin und auf der öffentlichen Produktseite geprüft. | Für Grösse S waren vier Farben zu CHF 39.90 ausgewiesen. Kaki foncé in Grösse M kostete CHF 41.90. [Grösse S](https://luxestyle.ch/fr/products/gefutterte-jacke-mit-farbblocken-639300?variant=67737638044039) · [Kaki foncé, Grösse M](https://luxestyle.ch/fr/products/gefutterte-jacke-mit-farbblocken-639300?variant=67737638076807) |
| Indexierung der französischen Jacke | Einen Drei-Zeilen-Patch gegen die frisch gelesene Datei `layout/theme.liquid` des MAIN-Themes 214565814663 geprüft (81’585 Bytes, MD5 `57fe6cdbd4f1035728684f8acd058d11`). Die Theme-Arbeitskopie enthielt einen älteren Stand (67’920 Bytes, MD5 `b544c0a3c37711d83dd605ca816567ae`). | Von 60 gerenderten Liquid-Kombinationen änderte sich genau die französische Jackenseite. Vorwärts- und Rückpatch passten exakt. Fünf der sechs offenen Dateien wichen vom Live-Stand ab. Nur `snippets/lxh-hero.liquid` war identisch. Um 12.56 Uhr Zürich meldete die FR-Jacke öffentlich `noindex, follow`. Der französische Rizinuswickel war ebenfalls für die Indexierung gesperrt, die deutsche Jackenseite frei. Die Prüfung erfolgte ohne Theme-Commit, Veröffentlichung oder IndexNow-Meldung für die FR-Jacke. Nur den Einzelpatch im aktuellen Codeeditor übernehmen. Danach FR-Jacke, DE-Jacke und Rizinuswickel öffentlich prüfen. Die FR-Jacke erst bei bestätigter öffentlicher Freigabe einmalig an IndexNow melden. [Geprüfter Patch](./JACKE-FR-INDEX-20261210.patch) |

## Nachmittagslauf

| Bereich | Was Codex gemacht hat | Ergebnis / Status |
| --- | --- | --- |
| Französische Variantenwahl des Handmassagegeräts | «Couleur», «Blanc» und «Rose» ergänzt. Um 14.00 Uhr Zürich beide Varianten öffentlich mit ihrem Produktfoto und Kaufknopf abgeglichen. | Beide Ausführungen zeigten CHF 30.90. [Blanc](https://luxestyle.ch/fr/products/elektrisches-hand-massagegerat-mit-warme-834816?variant=68480294125959) · [Rose](https://luxestyle.ch/fr/products/elektrisches-hand-massagegerat-mit-warme-834816?variant=68480294158727) |
| Metricool | Die Auslieferung am 10.12. und die Planung bis einschliesslich 17.12. für alle sechs Kanäle geprüft. | Am 10.12. meldete Metricool sechs bestehende Veröffentlichungen, davon zwei auf Instagram, eine auf Facebook, zwei auf TikTok und eine auf YouTube. Für Pinterest und Threads fehlte ein aktiver Termin. Vom 11. bis 17.12. fehlten aktive Termine auf allen sechs Kanälen. |
| YouTube um 16.05 Uhr Zürich | Beim bestehenden Termin vom 10.12. (UUID `2036676452274228991`) Video und deutsche Zielseite geprüft. Das Video dauert 10.92 Sekunden bei 25 Bildern pro Sekunde und zeigt CHF 30.90. | Zum Prüfzeitpunkt terminiert. Für die Angabe «Magnetfeld-Impulstherapie» auf der Zielseite liegt im Lauf kein Nachweis vor. Redaktionelle Prüfung vor Auslieferung offen. Die Planung stammt aus einem früheren Lauf. [Deutsche Zielseite](https://luxestyle.ch/products/elektrisches-hand-massagegerat-mit-warme-834816?variant=68480294125959) |
| Cascade Modell 1 | Drei Zeilen der bestehenden Textspur an den 18-Sekunden-Schnittplan angepasst. Fünf Textvarianten mit libass auf ihre Bildgrenzen geprüft. | Alle sechs Produktlinks öffneten Modell 1 zu CHF 26.90. Für die Montage fehlen die drei Originalaufnahmen und der zugehörige Rechtenachweis. [Schnittplan und Kanalentwürfe](./MASTER-CASCADE-R390.md) |
| Geschenkberatung auf Französisch | Auf drei bestehenden Seiten je vier fehlende französische Felder ergänzt. Titel, Seiteninhalt, Suchmaschinentitel und Beschreibung im Admin und öffentlich zurückgelesen. | Der [Gutscheinratgeber](https://luxestyle.ch/fr/pages/geschenkkarte-schweiz) führt mit zwei französischen Kaufbuttons zur Karte. Die Varianten zu CHF 25, 50 und 100 öffneten jeweils den passenden Betrag im französischen Kaufformular. Auf den beiden Weihnachtsratgebern führten alle 15 geprüften Links in den französischen Shop. [Geschenkideen](https://luxestyle.ch/fr/pages/last-minute-geschenkideen-2026) · [Weihnachtsratgeber](https://luxestyle.ch/fr/pages/weihnachtsgeschenke-last-minute) |
| Auffindbarkeit der Geschenkratgeber | Alle drei französischen URLs auf HTTP 200, eigenen kanonischen Link, Sprache und Indexierbarkeit geprüft. Nach Abgleich des Melderegisters einmalig gemeinsam bei IndexNow eingereicht. | IndexNow bestätigte den Empfang am 10.12. um 14.28.39 Uhr Zürich mit HTTP 200. Die tatsächliche Indexierung und die Kaufwirkung sind offen. |
| Organisches Pinterest-Motiv | Das eigene Druckmotiv des Stickers «Hoi» mit dem aktuellen Shopbild abgeglichen und die kaufbare Variante zu CHF 4.90 geprüft. | In den geprüften Pinlisten und Planungstagen fand sich kein entsprechender Eintrag. Die frühere Verwendung auf dem gesamten Kanal ist offen. Der Pin liegt als Freigabeentwurf vor. |

## Fortsetzung um 15 Uhr

| Bereich | Was Codex gemacht hat | Ergebnis / Status |
|---|---|---|
| Bio-Regal zum TikTok-Termin um 18.05 Uhr | «Link in Bio» im Video mit dem Profilziel abgeglichen. Den dort fehlenden Weinglashalter ergänzt und oben platziert. Drei Standbilder gegen das aktuelle Produktfoto geprüft. | Alle vier DE-/FR-Kurzlinks zeigen den Weinglashalter zuerst. Auf der Zielseite stimmen CHF 36.90, Ausführung und Kaufknopf. Die bisherige Reihenfolge der 46 anderen Artikel ist bestätigt. [TikTok-Bio](https://luxestyle.ch/tt) · [Französische Bio](https://luxestyle.ch/fr/tt) · [Weinglashalter](https://luxestyle.ch/products/wein-glashalter-zum-aufhangen-holz-151808?variant=68479879905671) |
| Französische Spielzeugseiten | Fehlenden französischen Titel, Beschreibung und beide Suchfelder auf zwei aktiven Produktseiten aus dem Weihnachtskaufweg ergänzt. Die Alterswarnung zu Kleinteilen und Erstickungsgefahr auf Französisch geprüft. | Beim Alligator stimmen die vorgewählte Ausführung und CHF 28.90, beim Wolf die Ausführung und CHF 30.90. Beide Kaufbuttons aktiv. Die französischen Produktseiten weisen Suchmaschinen per `noindex, follow` an, sie aus dem Index zu lassen. [Alligator](https://luxestyle.ch/fr/products/plusch-alligator-fga88595?variant=55971000287617) · [Wolf](https://luxestyle.ch/fr/products/liegender-pluschwolf-fga87797?variant=55971000091009) |
| Suchzugang zu den Geschenkratgebern | Sitemap und gegenseitige Sprachlinks an den drei überarbeiteten Seitenpaaren geprüft. | Französisch und Deutsch sind in der Shopify-Sitemap enthalten. Der Google-Indexstatus bleibt offen, solange in der verbundenen Search Console keine Website ausgewählt ist. [Sitemap](https://luxestyle.ch/sitemap.xml) |
| Metricool | Den Kalender am 10.12. und die sieben folgenden Kalendertage gelesen. | Um 14.58 Uhr Zürich waren sechs Einträge veröffentlicht, YouTube um 16.05 Uhr und TikTok um 18.05 Uhr terminiert. Vom 11. bis 17.12. waren alle sechs Kanäle ohne aktive Termine. [Kalender](https://app.metricool.com/planning/calendar?blogId=6227837) |

## Organische Kundengewinnung

| Bereich | Was Codex gemacht hat | Ergebnis / Status |
|---|---|---|
| Organischer Einstieg für Initialenschmuck | Einen im ChatGPT-Landeseitenbericht erfassten 404-Link auf die passende Kollektion «Personalisierte Ketten» umgeleitet. | Der alte Produktpfad leitet auf Deutsch und Französisch per HTTP 301 auf die jeweilige Sprachfassung weiter. Beide Seiten laden und zeigen 14 verschiedene Schmuckartikel. Die Herz-Halskette mit Buchstaben ist für CHF 18.90 kaufbar. Der alte Artikel bleibt im Entwurf. [Alter Einstieg](https://luxestyle.ch/products/halskette-mit-initialen-kupfer-kreuzkette-609400) · [Französischer Einstieg](https://luxestyle.ch/fr/products/halskette-mit-initialen-kupfer-kreuzkette-609400) |
| Mobiler Wickel-Kaufweg | Im isolierten Gastbrowser einen deutschen Bauchwickel zu CHF 17.90 und ein französisches Set zu CHF 22.90 bis zur leeren Kasse geprüft. | Varianten und Preise stimmen im Warenkorb. Vor der Kasse zeigt der Shop CHF 7.00 Versand in der Schweiz sowie geschätzte Gesamtbeträge von CHF 24.90 beziehungsweise CHF 29.90. Die Kasse öffnet sich in der passenden Sprache. Kein Kauf ausgelöst. |
| Nächster konkreter Kaufwegfehler | Geprüft, welche Ausführung der Ratgeber mit «Bauch und Nacken» tatsächlich öffnet. Den minimalen Diff mit Set-Link und drei direkten Varianten vorbereitet. | Der alte Link öffnet nur den Bauchwickel. Das geprüfte Set für CHF 22.90 enthält gemäss Produktangaben beide Teile. Die Ratgeberänderung wartet auf die Bestätigung des konkreten Eingriffs. [Ratgeber](https://luxestyle.ch/blogs/ratgeber/rizinusoel-wickel-anwendung-anleitung) · [Set](https://luxestyle.ch/products/rizinusol-wickel-wiederverwendbar-bauch-nacken?variant=66048961446279) |

## SEO und kostenlose Google-Produkteinträge

| Bereich | Was Codex gemacht hat | Ergebnis / Status |
|---|---|---|
| Suchratgeber zum Rizinusöl-Wickel | Den Hauptlink auf das Set und die drei Auswahllinks auf die jeweiligen Varianten korrigiert. Deutsch und Französisch in Shopify und öffentlich geprüft. | Alle sechs Produktziele öffnen die richtige Variante mit aktivem Kaufknopf. Bauchwickel CHF 17.90, Nackenwickel CHF 16.90, Set CHF 22.90. IndexNow nahm die deutsche Ratgeberadresse um 15.20.43 Uhr Zürich mit HTTP 200 an. Die französische Adresse trägt `noindex, follow`. [Deutsch](https://luxestyle.ch/blogs/ratgeber/rizinusoel-wickel-anwendung-anleitung) · [Französisch](https://luxestyle.ch/fr/blogs/ratgeber/rizinusoel-wickel-anwendung-anleitung) |
| Französische Nachtlichtseite | Vier fehlende Produkt- und Suchfelder sowie die sichtbare Farbauswahl ergänzt. Die Originalfotos und drei Varianten auf der öffentlichen Seite abgeglichen. | «Rose», «Violet» und «Blanc» öffnen jeweils die richtige Ausführung zu CHF 35.90 mit aktivem Kaufknopf. [Weisse Variante](https://luxestyle.ch/fr/products/sternen-nachtlicht-mit-vase-und-schleierkraut-638900?variant=67676279472519) |
| Französische Sportuhrseite | Fehlenden französischen Produkttitel, Beschreibung, Suchfelder und Farbauswahl ergänzt. Die französische Beschreibung nennt die am Produkt belegten Merkmale. Wasserdichtigkeit und Masse in der deutschen Vorlage bleiben abzuklären. | «Blanc / Or rose», CHF 18.90 und die korrekte Formular-ID öffentlich abgeglichen. Beide neu lokalisierten Produktseiten tragen weiterhin `noindex, follow`. [Sportuhr](https://luxestyle.ch/fr/products/multifunktionale-sport-armbanduhr-mit-doppeldi-072384?variant=67790129758599) |
| Google Merchant Center | Die beiden vorhandenen französischen Angebote gegen Shop, Preis und Datenquelle geprüft. | Beide Angebote sind für kostenlose Einträge in CH zugelassen. Um 15.22 Uhr Zürich führte Google noch die deutschen Texte. Die Übernahme der französischen Daten ist offen. Windsor blockiert die aktuelle Datenquellenprüfung durch sein Kontolimit. [Merchant Center](https://merchants.google.com/mc/products?accountId=5797470070) |
| Historische Merchant-Angebote | Die drei im November dokumentierten Altangebote unter den vollständigen Ressourcen einzeln geprüft. Eine aktuelle Zeile aus derselben Quelle erfolgreich als Gegenkontrolle gelesen. | Die drei Altressourcen liefern heute HTTP 404. Die Shopify-Produkte sind weiterhin Entwürfe. Zeitpunkt und Ursache des Verschwindens bleiben offen. |
| Französische Indexfreigabe | Die FR-Jacke und zwei FR-Plüschseiten öffentlich geprüft. Den engen Patch für die Jacke mit dem aktuellen Haupttheme verglichen. | Die drei Produktseiten tragen weiterhin `noindex, follow`. Der Shopify-Connector sperrt Änderungen an Dateien des Hauptthemes. Der Einzelpatch für die Jacke liegt für den Shopify-Codeeditor bereit. [Patch](./JACKE-FR-INDEX-20261210.patch) |

## Rücklesung der französischen Merchant-Angebote

| Bereich | Was Codex gemacht hat | Ergebnis / Status |
|---|---|---|
| Google Merchant Center | Beide Schweizer Angebote nach der Shopify-Synchronisierung erneut direkt gelesen. | Die französischen Titel und Beschreibungen sind für Nachtlicht und Sportuhr übernommen. Beide bleiben für kostenlose Produkteinträge in CH zugelassen. Die Uhr führt «Blanc / Or rose» bei CHF 18.90. Beim Nachtlicht zu CHF 35.90 stand im separaten Farbfeld zunächst weiter «Weiss». [Merchant Center](https://merchants.google.com/mc/products?accountId=5797470070) |
| Farbfeld des Nachtlichts | Das Shopify-Variantenfeld `mm-google-shopping.color` als Quelle des deutschen Werts identifiziert. Ausschliesslich den fehlenden französischen Feldwert «Blanc» ergänzt. | Shopify zeigt für Französisch «Blanc» und im deutschen Quellfeld «Weiss». Ausführung, CHF 35.90 und aktiver Kaufknopf sind öffentlich bestätigt. Google zeigt um 15.45 Uhr Zürich für das französische Angebot «Blanc». [Variante](https://luxestyle.ch/fr/products/sternen-nachtlicht-mit-vase-und-schleierkraut-638900?variant=67676279472519) |
| Produkttypen | Die fehlenden französischen Bezeichnungen für die beiden Produkttypen ergänzt und in Shopify zurückgelesen. | Shopify führt «Éclairage» für das Nachtlicht und «Montres» für die Sportuhr. Die Merchant-Rücklesung um 15.45 Uhr Zürich bestätigt beide Werte sowie die Freigabe für kostenlose Einträge in der Schweiz. |


## Weihnachtskaufweg

| Bereich | Was Codex gemacht hat | Ergebnis / Status |
|---|---|---|
| Digitale Geschenkkarte | Die vorhandene Karte im Weihnachtsregal auf Position 1 gesetzt. Vorher war sie auf Deutsch und Französisch ausserhalb der ersten 30 sichtbaren Produktkarten. | Beide öffentlichen Sprachfassungen zeigen die Karte zuerst. Die Betragssprünge zu CHF 25, CHF 50 und CHF 100 öffnen jeweils den richtigen Betrag mit aktivem Kaufknopf. Die Kollektion enthält weiterhin 433 Artikel. Die Vergleichsprobe der ersten 31 übrigen Shopify-Einträge bestätigt ihre bisherige Reihenfolge. [Weihnachtsregal](https://luxestyle.ch/collections/weihnachten-2026) · [Französisches Weihnachtsregal](https://luxestyle.ch/fr/collections/weihnachten-2026) |
| Organische Auffindbarkeit | Die neu sortierte deutsche Weihnachtsseite nach öffentlicher Prüfung bei IndexNow gemeldet. | IndexNow bestätigte den Empfang um 15.51.44 Uhr Zürich mit HTTP 200. Die französische Sammlung trägt `noindex, follow`. Der vorhandene 30-Tage-Bericht vom 09.12. erfasst für das Weihnachtsregal acht ChatGPT-Sitzungen, davon eine mit Warenkorb. Die Verkaufswirkung der heutigen Platzierung ist offen. |
| Organischer Einstieg für ein Herzarmband | Eine bestehende Weiterleitung von einem nicht kaufbaren Herzarmband auf die allgemeine Damenmode geprüft. Die engere Zielgruppe «Personalisierte Armbänder» enthält tatsächlich 14 Angebote. | Der Wechsel der bestehenden Weiterleitung ist vorbereitet und wartet auf die Bestätigung. Beim geprüften Beispielartikel öffnet sich die richtige Ausführung zu CHF 24.90 mit aktivem Kaufknopf. [Personalisierte Armbänder](https://luxestyle.ch/collections/personalisierte-armbaender) |

## Reparierter Einstieg für personalisierte Armbänder

| Bereich | Was Codex gemacht hat | Ergebnis / Status |
|---|---|---|
| Weiterleitung des Herzarmbands | Nach Bestätigung des Inhabers das Ziel der vorhandenen Shopify-Weiterleitung von allgemeiner Damenmode auf «Personalisierte Armbänder» geändert. | Beide alten Links führten um 16.13 Uhr Zürich per HTTP 301 zur passenden Sprache. Beide Kollektionen zeigten 14 Produkte. Das geprüfte Buchstaben-Armband öffnete die richtige Variante zu CHF 24.90 mit aktivem Kaufknopf. Der ursprüngliche Artikel ist ein Shop-Entwurf. [Alter Link Deutsch](https://luxestyle.ch/products/personalisiertes-herz-armband-fur-damen-604000) · [Alter Link Französisch](https://luxestyle.ch/fr/products/personalisiertes-herz-armband-fur-damen-604000) |
| Bestehende Social-Termine | Den fälligen YouTube-Termin und den vorhandenen TikTok-Termin gezielt in Metricool gelesen. | YouTube meldete den Termin um 16.05 Uhr als veröffentlicht, mit eigener Video-ID. Beim TikTok-Termin um 18.05 Uhr war die Auslieferung um 16.12 Uhr noch offen. [Veröffentlichter YouTube-Short](https://www.youtube.com/shorts/va9UIWx3-tE) |

## Klickliste für Hetzner

Die Karte «Hetzner-Agent in der Konsole prüfen» führt unter «Ruhen» zwei lesende Statusabfragen auf. Die Ergebnisse zeigen den Timerzustand und den letzten Dienstlauf. Auf GitHub wartet der mobile Shop-Prüfauftrag. Zehn alte Pinterest-Aufträge sind vor einer Wiederaufnahme zu prüfen. [Klickliste im Repo](../../betreiber-seite/items.json) · [Mobiler Prüfauftrag](https://github.com/allengchour-glitch/aban-news-landing/commit/3d9baf71dc1e847ade06bc26996315fad4270f3d)

**Klickliste neu veröffentlichen.** Die gebaute Fassung ist zur Veröffentlichung auf der bestehenden privaten Claude-Seite vorbereitet. Dort bleibt die vorhandene Haken-Datenbank massgebend.

## TikTok-Auslieferung und Hetzner-Prüfung

| Bereich | Was Codex gemacht hat | Ergebnis / Status |
|---|---|---|
| TikTok Weinglashalter | Den bestehenden Termin um 18.05 Uhr über die stabile Metricool-UUID `3595653066223471449` bis zur Auslieferung verfolgt. | Um 18.14 Uhr Zürich meldete TikTok `PUBLISHED` mit Video-ID `7717724573214510375`. Die öffentliche TikTok-Seite bestätigte HTTP 200, Status 0 und die passende Caption. Der Kaufweg über die Bio war bereits eingerichtet. [Öffentlicher Beitrag](https://www.tiktok.com/@luxestyle.ch/video/7717724573214510375) · [Bio-Regal](https://luxestyle.ch/tt) |
| Elektronik-Filter | Die Shop-Filter auf Elektronik und Smartwatches geprüft. | Beide Seiten beginnen mit «Verfügbarkeit». «Kategorie» steht zuletzt. Die Änderung der Sortierung liegt in Shopify «Search & Discovery». Der Preisfilter zeigt auf Desktop und Mobil korrekt «Preis». [Elektronik](https://luxestyle.ch/collections/elektronik-technik) |
| Hetzner-Warteschlange | Die 16 offenen Dateien geprüft und den bestehenden Stauhelfer mit einem festen Snapshot im Trockenlauf getestet. Eine Sperre für den alten Pinterest-Browser-Publisher als Patch vorbereitet und mit denselben 16 Dateien geprüft. | Der Stauhelfer würde elf Dateien verwerfen, darunter eine Storefront-Prüfung. Der Patch hält alle zehn Pinterest-Dateien vor dem Claim an und lässt die sechs Leseaufträge zur bestehenden Prüfung durch. Das Ergebnis beruht auf einer isolierten Prüfung. Der Patch ist zur Übernahme vorbereitet. Für den Herzarmband-Test liegt weiterhin keine Hetzner-Quittung vor. [Geprüfter Patch](./HETZNER-PINTEREST-SPERRE-20261210.patch) |


## Mehr Suchbesucher und kürzere Kaufwege

| Bereich | Was Codex gemacht hat | Ergebnis / Status |
|---|---|---|
| Personalisierte Armbänder | Die korrigierte deutsche Altadresse geprüft und einmalig an IndexNow gemeldet. Der Altpfad führt per HTTP 301 zur kanonischen deutschen Kollektion, die HTTP 200 liefert und indexierbar ist. | Empfang am 10.12. um 18.46.10 Uhr Zürich mit HTTP 200 bestätigt. Ob Suchmaschinen die neue Weiterleitung bereits verarbeitet haben, ist offen. [Alter Link](https://luxestyle.ch/products/personalisiertes-herz-armband-fur-damen-604000) · [Kollektion](https://luxestyle.ch/collections/personalisierte-armbaender) |
| Google-Suche | Den Search-Console-Zugang geprüft und den vorhandenen Seitenreport gemäss seinem Messzeitraum eingeordnet. | Bei HYPD muss eine verbundene Website ausgewählt werden. Windsor verweigert die Abfrage bei neun verbundenen Konten und einem Free-Limit von eins. Der vorhandene Report vom 08.12. erfasst 47 Klicks und 878 Einblendungen auf der deutschen Rizinuswickel-Seite vom 08.11.–05.12. Daraus lässt sich die Wirkung der heutigen Korrekturen noch nicht messen. [Property auswählen](https://app.hypd.ai/sources?select=search-console&utm_source=mcp&utm_content=none_selected) |
| Kostenlose Google-Produkteinträge | Den blauen Reise-Rucksack gezielt in Merchant, Shopify und der öffentlichen Produktgalerie verglichen. | Das deutsche Angebot `CHF_99383214465` für Variante `67870894981511` ist für `FREE_LISTINGS` in CH und LI wegen `image_unwanted_overlays` abgelehnt. Das aktuelle Bild enthält Werbetext und einen roten Massbalken. Der Rucksack ist öffentlich zu CHF 98.90 kaufbar. Galerieposition 9 zeigt denselben blauen Rucksack ohne diese Overlays und misst 336 × 356 Pixel. [Variante](https://luxestyle.ch/products/grosser-multifunktionaler-reise-rucksack-608500?variant=67870894981511) · [Bildkandidat](https://cdn.shopify.com/s/files/1/0943/6856/3585/files/e61c0c98-a410-433f-952d-960b7913ce76.jpg?v=1786424119) |
| Suchtext der Postauto-Tasse | Die beiden aktiven Tassenvarianten zu CHF 16.90 und CHF 19.90 sowie Produktfoto, Metadaten und die Shopify-Einstellung von WELCOME10 abgeglichen. | Der deutsche Suchtext lässt «nach Rabatt» in der Versandangabe weg. Die französische Seite zeigt deutsche Metadaten. WELCOME10 ist als 10-Prozent-Code aktiv. Suchtextkorrektur vorbereitet. [Tasse Deutsch](https://luxestyle.ch/products/tasse-postauto-horn) · [Tasse Französisch](https://luxestyle.ch/fr/products/tasse-postauto-horn) |
| Yoga-Rückenstab | Die vorhandene Shop-Weiterleitung und die beiden Sprachpfade erneut geprüft. | DE und FR leiten weiterhin auf «Reise & Outdoor». Die passende Yoga-Kollektion ist in beiden Sprachen erreichbar. Das geprüfte Produkt «Yoga-Pilz» ist zu CHF 48.90 kaufbar. Die Einzelfreigabe für das bestehende Weiterleitungsziel steht aus. [Zielkollektion](https://luxestyle.ch/collections/yoga-pilates-zubehoer) |

### Einzelauftrag für Merchant

1. Für Produkt `15493858328961`, Variante `67870894981511`, SKU `CJYD215788804DW`, prüfen, ob Galerieposition 9 genau dem Lieferantenoriginal entspricht und für die kostenlose Produktanzeige verwendet werden darf.
2. Nach positivem Abgleich die Bildquelle für genau dieses Angebot korrigieren. Die vorhandene deutsche Datenquelle im LuxeStyle-Merchant-Konto verwenden.
3. Das synchronisierte Hauptbild und anschliessend `FREE_LISTINGS` in CH und LI erneut prüfen. Erst die Freigabe je Land gilt als behobener Merchant-Fehler.

### Suchtext zur Freigabe

- **Deutsch:** «Glänzende Keramiktasse mit ‹Postauto Horn›-Motiv in zwei Grössen. Gratisversand in der Schweiz ab CHF 50 nach Rabatt. Auch nach Liechtenstein.»
- **Französisch:** *Mug en céramique « Postauto Horn »*. Beschreibung *Mug en céramique brillante avec le motif « Postauto Horn », en deux tailles. Livraison en Suisse et au Liechtenstein.*

## Abendlauf um 19 Uhr

| Bereich | Was Codex gemacht hat | Ergebnis / Status |
|---|---|---|
| Postauto-Horn-Tasse | Die zwei fehlenden französischen Felder für Such- und Linkvorschau im bestätigten LuxeStyle-Shop ergänzt. | Shopify und frische öffentliche Aufrufe bestätigen den französischen Titel und die Beschreibung. Beide Varianten sind zu CHF 16.90 bzw. CHF 19.90 mit Foto und aktivem Kaufknopf sichtbar. Die französische Seite trägt weiterhin `noindex, follow`. [Produktseite](https://luxestyle.ch/fr/products/tasse-postauto-horn) |
| Metricool | Die Marke mit sechs Kanälen und acht lokale Tagesfenster bis Ende 17.12. geprüft. | Heute aus bestehenden Terminen veröffentlicht: Instagram 2, Facebook 1, TikTok 3, YouTube 2. Für Threads und Pinterest gab es heute keinen Eintrag. Ab 19.04 Uhr heute bis und mit 17.12. fehlen weitere Termine auf allen sechs Kanälen. Im gelesenen Fenster gab es keine Kanal-Doppelung. [YouTube](https://www.youtube.com/shorts/va9UIWx3-tE) · [TikTok](https://www.tiktok.com/@luxestyle.ch/video/7717724573214510375) |
| Tageszahlen und Klaviyo | Die vorhandene Tagesmessung für 03.–09.12. berücksichtigt. | TikTok 5’799 Views und 29 Interaktionen, Instagram 1’964 Views, Facebook 772 Views. Für Pinterest, YouTube, Threads und die Interaktionen auf Instagram und Facebook ist das Fenster nur teilweise belegt. Klaviyo blockierte die Placed-Order-Metriksuche im früheren Lauf mit `UNAUTHORIZED`. Ein aktueller Flow-Report fehlt. Das sichtbare E-Mail-Feld der französischen Startseite heisst «Adresse e-mail». Der Formularversand und die Zuordnung zu Klaviyo wurden nicht geprüft. |
| Cascade Modell 1 | Den privaten Drive-Eingang, den unveränderten Medienbestand und das heutige Variantenfoto geprüft. Die Aufnahmeprüfung um Reflexionen von Kamera und Personen ergänzt. | Der Eingang war leer. Die Variante ist für CHF 26.90 kaufbar. Im Foto sind Reflexionen zu sehen. Für den professionellen Master fehlen die drei Originalaufnahmen sowie die Schnitt- und Werberechte. [Referenzfoto](https://cdn.shopify.com/s/files/1/0943/6856/3585/files/ec5377d7-40ed-42d4-8e8b-07c4873e3d91.jpg?v=1790745331) |
| BFS-UID | Den bezeichneten Gmail-Verlauf geprüft. | Der Verlauf enthält die Ausgangsnachricht. Eine BFS-Antwort zur UID lag um 19.04 Uhr Zürich nicht darin vor. |

Zur Verkaufsfreigabe steht eine bestehende Weiterleitung an. Der alte Yoga-Rückenstab-Link soll auf Deutsch und Französisch die Yoga- und Pilates-Kollektion öffnen. Beide Sprachfassungen der Kollektion waren erreichbar. [Zielkollektion](https://luxestyle.ch/collections/yoga-pilates-zubehoer)

## Klickliste zu Kaufmessung und Microsoft

Die Karte «Google-Kaufmessung prüfen» führt zuerst zum Abgleich der vorhandenen Shopify-Pixel und des Kaufziels. Die Google-Ads-Kaufaktion ist aktiv und verwendet den übermittelten Wert. Im öffentlichen Code einer der Uhren-Produktseiten steht eine andere Ads-Kennung als in der Google-Ads-Kaufaktion. Welches Ziel bei einem echten Checkout angesprochen wird, ist noch offen. Die alte Einfüge-Anleitung ist aus dieser Karte entfernt.

Die Karte «Microsoft Ads: Kontonummer abgleichen» nennt die dokumentierte Abweichung zwischen Guthaben- und Werbekonto. HYPD liefert aktuell kein ausgewähltes Microsoft-Konto. Der Begründungstext bleibt für ein ausdrücklich angezeigtes Formular verfügbar.

Die beiden Karten behalten ihre IDs und Positionen. Die Fassung mit 13 Punkten wurde bei 390 Pixeln Breite geprüft. Die Veröffentlichung der privaten Claude-Seite und die dynamische Google-Indexliste erfordern weiterhin Claudes Zugriff. [Klickliste im Repo](../../betreiber-seite/items.json)

## Klickliste zur offenen Printful-Sendung

Die Karte zu Bestellung #1033 prüft vor einer Verlustmeldung die aktuelle Sendung, neuere Kundenantworten und eine allfällige bestehende Meldung. Der vorbereitete Meldetext bleibt in der Karte. Aktueller Status und Zugang zu Printful waren in diesem Lauf nicht bestätigt. Es wurde keine Meldung abgesendet. Die drei überarbeiteten Karten und ihre 13 Punkte wurden mobil geprüft. [Klickliste im Repo](../../betreiber-seite/items.json)

## Klickliste zur Index-Runde und zu Trustpilot

Ohne geladene Links liess sich die Index-Karte im Browser als erledigt markieren. Die Vorlage zeigt in diesem Fall jetzt einen Hinweis ohne Haken. Eine geladene Runde zeigt das Datum der Linkliste und verwendet weiterhin ihre datierte Karten-ID. Der mobile Test prüfte fehlende Links, fehlerhafte Eingaben, einen alten Haken, die neue Runde und einen unterbrochenen Abruf mit einer nachgebildeten Datenbank.

Die Trustpilot-Karte verweist auf die offizielle Seite des automatischen Feedback-Dienstes. Trustpilot beschreibt dort das Kopieren der Adresse. Eine Erneuerung im konkreten Konto ist offen. Die überarbeitete Karte hält die Adresse aus Chat und Repository heraus. [Offizielle Trustpilot-Hilfe](https://help.trustpilot.com/s/article/Automatic-Feedback-Service-FAQ?language=en_US)

Der neue Bau ist bereit. Die Veröffentlichung im privaten Claude-Artifact und der Zustand seiner Haken bleiben offen.

## Kunden aus der Suche und der Romandie

| Bereich | Was Codex gemacht hat | Ergebnis / Status |
|---|---|---|
| Schweizer Lager auf Französisch | Drei fehlende französische Texte ergänzt. Die Einleitung sowie Such- und Linkvorschau fielen zuvor auf Deutsch zurück. | Der französische Text ist in Shopify und im öffentlichen Shop bestätigt. Die vorhandene französische Überschrift bleibt sichtbar. Beide Sprachen verlinken dieselbe kaufbare Hüfttasche zu CHF 24.90. Auswahl, Foto und aktiver Kaufknopf stimmen. Die FR-Kollektion trägt weiterhin `noindex, follow`. [Schweizer Lager FR](https://luxestyle.ch/fr/collections/blitzversand-highlights) · [Hüfttasche FR](https://luxestyle.ch/fr/products/hufttasche-holo-silber-fgabo36015?variant=55970877178241) |
| Alter Link zur Initialen-Halskette | Den bereits korrigierten deutschen Altpfad und die indexierbare Zielkollektion erneut geprüft. Die geänderte Adresse einmal an IndexNow gemeldet. | Altpfad HTTP 301, Ziel HTTP 200 mit eigenem Canonical. IndexNow nahm die Meldung am 10.12. um 20.04.40 Uhr Zürich mit HTTP 200 an. Die Verarbeitung durch Suchmaschinen und die Kaufwirkung sind offen. [Altadresse](https://luxestyle.ch/products/halskette-mit-initialen-kupfer-kreuzkette-609400) · [Personalisierte Ketten](https://luxestyle.ch/collections/personalisierte-ketten) |

## Klarere Produktwahl auf Französisch

| Bereich | Was Codex gemacht hat | Ergebnis / Status |
|---|---|---|
| Gaming-Maus A867RGB | Die fehlenden französischen Beschriftungen für die Version und beide Ausführungen ergänzt. Auch den französischen Produkttitel sowie die Such- und Vorschaudaten ergänzt. | Shopify und die öffentlichen FR-Variantenziele zeigen «Version», «A867RGB – version gaming» und «A867RGB – programmation de macros». Beide Links wählen die korrekte Modellvariante zu CHF 18.90 bzw. CHF 19.90 mit demselben Produktfoto und aktivem Kaufknopf. Auf Deutsch steht die bisherige Auswahl «Farbe». [Gaming CHF 18.90](https://luxestyle.ch/fr/products/glowing-gaming-maus-933376?variant=55889750360449) · [Makro CHF 19.90](https://luxestyle.ch/fr/products/glowing-gaming-maus-933376?variant=55889750393217) |
| Thermo-Strumpfhose | Vier fehlende FR-Felder für Titel, Beschreibung und Suchvorschau ergänzt. Die Beschreibung erklärt das Futter je gewählter Ausführung. | 80 g ohne Fleece zu CHF 14.90, 220 g mit Fleece zu CHF 17.90 und 300 g mit dickem Fleece zu CHF 19.90. Alle sechs DE-/FR-Aufrufe lieferten die passende vorausgewählte Formular-ID, das gemeinsame Galeriefoto und einen aktiven Kaufknopf. Die ergänzte FR-Beschreibung ist öffentlich sichtbar. [80 g](https://luxestyle.ch/fr/products/thermo-strumpfhose-mit-fleece-futter-065536?variant=55889679319425) · [220 g](https://luxestyle.ch/fr/products/thermo-strumpfhose-mit-fleece-futter-065536?variant=55889679384961) · [300 g](https://luxestyle.ch/fr/products/thermo-strumpfhose-mit-fleece-futter-065536?variant=55889679450497) |

Beide französischen Produktseiten tragen weiterhin `noindex, follow`. Die deutsche Futter-Tabelle und der deutsche Optionsname warten auf die jeweilige gezielte Korrektur. Besucher- und Kaufwirkung der neuen Texte sind offen.

## Französische Kaufwege für Hüfttasche und Wickel

| Bereich | Was Codex gemacht hat | Ergebnis / Status |
|---|---|---|
| Hüfttasche Holo aus Schweizer Lager | Vier fehlende französische Felder ergänzt. Der neue Text beschreibt die silberne Tasche anhand des echten Fotos und nennt den Lagerstandort aus den vorhandenen Produktdaten. | Auf der französischen Seite sind Titel, Beschreibung und Suchvorschau öffentlich sichtbar. Der Link aus der Lagerkollektion und beide Produktsprachfassungen öffnen die richtige Variante mit Foto, CHF 24.90 und aktivem Kaufknopf. Die französische Produktseite trägt weiter `noindex, follow`. [FR-Kaufweg](https://luxestyle.ch/fr/products/hufttasche-holo-silber-fgabo36015?variant=55970877178241) |
| Wickel-Ratgeber | Den Hauptlink auf Mobilgrösse tatsächlich geöffnet und den vorausgewählten Kaufweg geprüft. | Der Ratgeber öffnet das khakifarbene Set zu CHF 22.90. Beide geprüften Varianten stimmen. Die vorhandene französische Variantenwahl ist verständlich. [Ratgeber](https://luxestyle.ch/fr/blogs/ratgeber/rizinusoel-wickel-anwendung-anleitung) |
| Zugängliche Wickelfotos | Drei fehlende französische Bildbeschreibungen für Bauchwickel, Nackenwickel und Set ergänzt. Die Originalfotos und ihre Variantenbindung wurden verglichen. | Die drei passenden Bildtexte sind in Shopify und öffentlich bestätigt. Beide Sprachen öffnen die richtige Variante mit aktivem Kaufknopf. Bauch CHF 17.90, Nacken CHF 16.90, Set CHF 22.90. [FR-Set](https://luxestyle.ch/fr/products/rizinusol-wickel-wiederverwendbar-bauch-nacken?variant=66048961446279) |

Die französischen Bildtexte beschreiben die gezeigten Produkte. Zusätzliche Kunden oder Käufe sind durch diese Änderungen noch nicht belegt.

## Pinterest-Entwurf zur Freigabe

**Sticker «Hoi» mit Herz | LuxeStyle**

Das «Hoi» trägt ein kleines rotes Herz im «o». Der Sticker misst 7,6 × 7,6 cm und kostet CHF 4.90 pro Stück.

Der Button «Sticker ansehen» führt zur geprüften Ausführung. [Ziel mit Pinterest-Kennung](https://luxestyle.ch/products/pod-sticker-text-hoi?variant=55792133964161&utm_source=pinterest&utm_medium=organic_social&utm_campaign=luxe_sticker_hoi_202612&utm_content=original_hoi_55792133964161)

Der Entwurf gilt für das Board «Geschenkideen Schweiz» (ID `1111333714239114020`) und das einzelne [eigene Druckmotiv](https://cdn.shopify.com/s/files/1/0943/6856/3585/files/Sticker-Hoi.jpg?v=1781963759) mit SHA-256 `a9d0983e598fb45d5248bd20147779a0b726d02e10f48d9b786ebaa09d71c183`. Der Alternativtext lautet «Schwarzer Schriftzug ‹Hoi› mit rotem Herz im ‹o› auf weissem Hintergrund.» Zur Freigabe stehen dieser Pin und die erste Aufnahme dieses einen Motivs ins Pinterest-Publikationsregister der Marke 6227837. Die frühere Nutzung ausserhalb der geprüften Zeiträume ist offen. Der Pin ist ein Entwurf.

## Nächste Schritte im regulären Lauf

1. Bei einer Änderung an der Lichterkette Preis und Zielvariante erneut vom Bio-Regal aus prüfen.
2. Sobald Suchdaten für die Zeit nach der Änderung vorliegen, die französische Kollektion auf organische Klicks prüfen.
3. Die Kaufwirkung mit den verfügbaren Shopdaten auswerten und den gemessenen Zeitraum festhalten.
4. Für die Freigabe der FR-Jacke im Live-Codeeditor nur die drei zusätzlichen Zeilen des Patches übernehmen. Danach die öffentliche französische Jackenseite und eine Kontrollseite direkt auf ihre Robots-Angabe prüfen. Erst nach dieser Gegenprobe die Jackenseite an IndexNow melden.
