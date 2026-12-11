# LuxeStyle · SEO-Tagesprotokoll · 11.12.2026

Auftrag und Prioritäten sind in [CODEX-SEO-AUFTRAG-1112.md](../../../docs/CODEX-SEO-AUFTRAG-1112.md) festgehalten. Die Zuteilung vom 07.12. wurde vor dem Eingriff geprüft. Keine der 80 behandelten oder 86 Kontrollkollektionen erhielt einen neuen Link, Text oder Indexierungsstatus. [Versuchszuteilung](../../kollektionstexte-1207/zuteilung.json)

| Bereich | Was Codex gemacht hat | Ergebnis / Status |
| --- | --- | --- |
| Startseite und Fusszeile | Dem Menü `footer` zwei interne Verweise ergänzt. Die 15 früheren Menüobjekte wurden mit unveränderten IDs, Zielen und relativer Reihenfolge zurückgelesen. Die zwei neuen französischen Titel wurden separat geschrieben und geprüft. | **Live.** Auf der DE-Startseite ging die Zahl der Fusszeilenlinks von 38 auf 40. «Selbst gestalten» und «Ratgeber» je 0 → 1. Auf der FR-Startseite sind beide französischen Titel mit /fr/-Ziel bestätigt. [DE](https://luxestyle.ch/) · [FR](https://luxestyle.ch/fr) |
| Kaufweg Keramik-Tasse | Vorher-/Nachher-Diff am veröffentlichten Gestaltungsratgeber `698444710273`. Im vorhandenen Keramik-Tassen-Abschnitt zwei Sprunglinks zur Druckvorschau ergänzt. Varianten im Admin und auf den Zielseiten gegengeprüft. | **Live.** Redaktionelle Links 13 → 15. Jede Druckvorschau 0 → 1. Geprüfte Varianten: 325 ml, CHF 22.90 (`55777979629953`), und 444 ml, CHF 25.90 (`55777979662721`). Beide HTTP 200, ACTIVE, vorausgewählt und kaufbar. [Geänderter Ratgeber](https://luxestyle.ch/pages/selbst-gestalten) |
| Ratgeber | Zwei Texte mit Schweizer Suchabsicht und echten Variantenlinks erstellt. Fotogeschenke verlinkt drei Produkte und eine Kollektion. Modellwahl verlinkt vier Produkte und eine Kollektion. | **Entwürfe.** [Fotogeschenke](SEO-FOTOGESCHENKE-20261211.md) · [Sternenhimmel-Projektor](SEO-STERNENHIMMEL-20261211.md) |
| Position 41–100 | Datenzugang für die Schweizer Top-30 geprüft. HYPD zeigte keine ausgewählte Search-Console-Property. Die Windsor-Domain-Property ist verbunden, aber der konkrete Datenabruf wird durch das Kontolimit des Free-Tarifs blockiert. | Positionen und aktuelle Testliste unbekannt. Keine Produktänderung auf Basis alter Berichte oder Markt-Schätzwerte. |
| Strukturierte Daten | Drei öffentlich gerenderte JSON-LD-Blöcke des eigenständigen Produkts `tasse-zum-selbstgestalten` und den sichtbaren Judge.me-Zustand geprüft. | Keine öffentlich sichtbare Bewertung. Beide Angebote ohne eigene Rückgaberegel und Versanddetails. Die sichtbare Rückgabeseite schliesst selbst gestaltete Artikel vom freiwilligen 30-Tage-Rückgaberecht aus. Für die beiden Angebote liegt unten ein enger Korrekturvorschlag. [Tasse](https://luxestyle.ch/products/tasse-zum-selbstgestalten) · [Rückgabe](https://luxestyle.ch/policies/refund-policy#selbst-gestaltete-artikel) |
| Indexierung | Geänderten Gestaltungsratgeber öffentlich mit eigener Canonical-URL, ohne Noindex im primären Head und in der XML-Seiten-Sitemap geprüft. Die erneute IndexNow-Meldung auf genau diese Seite beschränkt. | IndexNow HTTP 200 um 16:42:26 Schweizer Zeit, im Register bestätigt. Google-Indexierung der Änderung bleibt unbekannt. `smartwatches-anruf` steht in der Sitemap, wurde in diesem Lauf nicht erneut gemeldet. [Sitemap](https://luxestyle.ch/sitemap.xml) · [IndexNow-Register](../../_indexnow_gemeldet.tsv) |
| Kataloghygiene | Drei klar identifizierte Kollektionen begrenzt geprüft. Sichtbare Artikel und native Mitglieder gezählt, redaktionelle Beschreibung und Canonical abgeglichen. | Drei HTTP-200-Ziele mit eigener Canonical-URL. Schweizer Lager hat 13 sichtbare Artikel, 25 Mitglieder und 178 Zeichen. Personalisierte Armbänder haben 14 / 66 / 2’385. Schmuck-Sets haben 35 / 36 / 1’616. Schweizer Lager hat eine eigenständige Suchabsicht, die beiden anderen liegen über 400 Zeichen. Keine belastbare Grundlage für Noindex oder Zusammenlegung. [Schweizer Lager](https://luxestyle.ch/collections/blitzversand-highlights) · [Armbänder](https://luxestyle.ch/collections/personalisierte-armbaender) · [Schmuck-Sets](https://luxestyle.ch/collections/schmuck-sets) |

## Messung und Versuch

Die Linkzahlen gelten für die geprüften Quellabschnitte. Der Selbsttest prüfte die Erkennung eines Varianten-Sprunglinks, die Ablehnung eines identischen Pfads auf fremdem Host sowie die Trennung von Hauptinhalt und Fusszeile. Beide neuen Fusszeilenlinks sind zusätzlich im öffentlichen Ratgeber-Blog bestätigt. Die HTML-Links belegen weder eine Rankingänderung noch Käufe.

Die öffentliche französische Fassung des Gestaltungsratgebers liefert weiter HTTP 200 mit 14 redaktionellen Links. Die zwei neuen redaktionellen Links gehören zum Auftragsmarkt CH/de. Shopify markiert die bisherige französische Body-Übersetzung seit dem DE-Eingriff intern als veraltet und zeigt weiterhin den bisherigen französischen Inhalt. Die zwei neuen französischen Fusszeilenübersetzungen meldet Shopify als aktuell.

Für den Produktversuch ist das Messfenster 11.11.–08.12.2026 für Schweizer Websuche vorgesehen. Nach einem erfolgreichen Property-Abruf sind nur verifizierte kanonische Produkt-URLs nach Impressionen im Positionsband 41–100 zu sortieren. Bei den ersten 30 Seiten die Suchanfragen mit der tatsächlichen Ausführung abgleichen. Fünf vergleichbare Paare aus Kategorie, Ausgangsimpressionen und Position bilden, die Varianten einer Paarung getrennt zuweisen und vorher die Zuteilung und Basisdaten festhalten. Je Testseite sind erst danach Titel, Meta-Beschreibung und ein belegter Textblock von mindestens 150 Wörtern vorzubereiten. Primäre Messgrösse sind organische Klicks pro Seite, Impressionen und CTR zeigen die Entwicklung ergänzend. Ein späterer Vergleich braucht gleich lange Messfenster und genügend Beobachtungen.

## Quellen für die Entwürfe

Die CH/de-Werte der vorhandenen HYPD-Recherche lauten 1’300 für «Tasse bedrucken», 320 für «Fototasse» und 260 für «Stofftasche bedrucken». Die gezielte HYPD-Recherche lieferte für «Sternenhimmel Projektor» 720 und für «Sternenprojektor» 210. Dies sind geschätzte monatliche Markt-Suchzahlen. Verwandte Begriffe können sich überschneiden. Bei der Modellwahl bleiben zwei Widersprüche im Shop offen benannt. Die USB-Auswahl des Kinderzimmer-Projektors widerspricht der allgemeinen Akku-Angabe. Die Auswahl «1 Bild» belegt die höhere Musterzahl des Bluetooth-Produkts nicht. Preise und Varianten vor einer Veröffentlichung erneut prüfen.

## Enger Vorschlag für die Rückgabedaten

Für `/products/tasse-zum-selbstgestalten`, Angebote `55792263233921` und `55792263266689`, die vorhandene `Offer` je um diese produktbezogene Ausnahme ergänzen:

```json
{
  "hasMerchantReturnPolicy": {
    "@type": "MerchantReturnPolicy",
    "applicableCountry": ["CH", "LI"],
    "returnPolicyCategory": "https://schema.org/MerchantReturnNotPermitted"
  }
}
```

Der Vorschlag betrifft die freiwillige Rückgabe nach der publizierten Richtlinie. Ansprüche bei Mängeln richten sich weiter nach dem sichtbaren Rückgabetext. Vor einem Theme-Eingriff den Shop- und Merchant-Stand vergleichen. Nach einem späteren Diff beide Angebote und ein Standardprodukt öffentlich im Rich Results Test gegenprüfen. `aggregateRating`, `review` und lieferbezogene Werte bleiben an echte Nachweise gebunden. [Google Merchant Listings](https://developers.google.com/search/docs/appearance/structured-data/merchant-listing#merchant-return-policy-properties)

## Kaufwege aus Schweizer Lager

| Bereich | Was Codex gemacht hat | Ergebnis / Status |
| --- | --- | --- |
| Schweizer Lager | Auf der Kollektion «Ab Schweizer Lager» die Aussage «das genaue Lieferdatum» durch Richtwerte mit Verweis auf die Versandseite ersetzt. Deutsch und Französisch erklären jetzt den kostenlosen Schweizer Versand ab CHF 50 nach Rabatt. Im Einleitungstext je zwei direkte, lokalisierte Variantenlinks ergänzt. | **Live DE/FR.** Beide Fassungen HTTP 200 mit der eigenen Canonical-URL und je einem redaktionellen Link pro Artikel. Beide Artikel waren mit dem korrekten Produktbild, Originalvariante und aktivem Kaufknopf kaufbar. Die französische Kollektion trägt weiter `noindex, follow`. [DE](https://luxestyle.ch/collections/blitzversand-highlights) · [FR](https://luxestyle.ch/fr/collections/blitzversand-highlights) |
| Suche und Linkvorschau | Bei beiden Taschen den Codehinweis aus der deutschen Suchbeschreibung entfernt und Schweizer Lager sowie die Versandbedingung präzisiert. | **Live.** Jeweils in `description` und `og:description` öffentlich zurückgelesen. CHF 25.90 für die Umhängetasche, CHF 24.90 für die Holo-Hüfttasche. Shop-Preise und Rabatt-Einstellungen wurden dabei nicht bearbeitet. [Umhängetasche](https://luxestyle.ch/products/umhangetasche-17-5x5x34-cm-fgack14511?variant=55970880094593) · [Holo-Hüfttasche](https://luxestyle.ch/products/hufttasche-holo-silber-fgabo36015?variant=55970877178241) |
| Französische Umhängetasche | Nach dem Handybefund mit deutschem Produkttext nur die vier fehlenden französischen Textfelder ergänzt. Die Holo-Hüfttasche war im echten französischen Kaufweg bereits übersetzt. | **Live.** Shopify bestätigte alle vier FR-Felder. Die öffentliche Mobilprüfung bestätigte FR-Titel, Text, Metadaten, Originalbild, Variante und CHF 25.90 am aktiven Kaufknopf. Die automatisch erzeugte Detailtabelle nennt weiterhin 34 cm als Einzelmass. Titel und Text zeigen die vollständigen drei Masse. [FR-Umhängetasche](https://luxestyle.ch/fr/products/umhangetasche-17-5x5x34-cm-fgack14511?variant=55970880094593) |
| Organische Auffindbarkeit | Nach Canonical-, Robots- und Besitzprüfung die drei geänderten deutschen URLs gemeinsam bei IndexNow gemeldet. | HTTP 200 um 16:54:30 Schweizer Zeit. Alle drei Zeilen wurden im Register frisch zurückgelesen. Die Aufnahme in einen Suchindex und die Verkaufswirkung bleiben offen. [IndexNow-Register](../../_indexnow_gemeldet.tsv) |

Die Kollektion steht ausserhalb der 80 behandelten und 86 Kontrollkollektionen. Für beide Taschen waren der aktive Artikel, der passende Variantenpreis in CHF, ein eigenes Produktfoto, aktives Tracking mit `DENY` sowie positiver Bestand an einer aktiven Shopify-Location in der Schweiz bestätigt. Die Verkaufslinks nutzen die geprüfte Variante ohne interne UTM-Parameter. Im leeren Warenkorb führt der gerenderte Link «Weiter einkaufen» zur lokalisierten Katalogseite. Das leere Attribut im Roh-HTML sitzt beim initialen Aufruf in einem inerten Template. Der Übergang nach Entfernen des letzten Artikels wurde hier nicht getestet. [Versuchszuteilung](../../kollektionstexte-1207/zuteilung.json)

## Anzeigenalternative · Fototassen

| Bereich | Was Codex gemacht hat | Ergebnis / Status |
| --- | --- | --- |
| Google-Suche | Die bestehende CH/de-Nachfrage ausgewertet und eine Kampagne mit zwei responsiven Suchanzeigen vorbereitet. Sechs Exact-Keywords, zwei Zusatzlinks, eine Varianten-Zielseite mit Editor-Sprung und getrennte UTM-Kennzeichnung ausgearbeitet. | **Dateientwurf, nicht gestartet.** 17 Titel und acht Beschreibungen innerhalb der Anzeigenlimits geprüft. Fokus «Foto oder Text» und «persönliches Geschenk». Beide Varianten waren kaufbar und führten mobil in den richtigen Editor. [Anzeigenentwurf](ADS-ENTWURF-FOTOTASSE-20261211.md) |
| Kosten und Messung | Das Google-Konto gezielt auf vorhandene Kampagnen, dieselbe exakte Anzeigen-URL und primäre Website-Kaufaktionen gelesen. Die Shopify-Stückkosten für beide Tassen geprüft. | «Kauf» ist aktiv konfiguriert. Ein echter Kauf-Event, belegte Stückkosten und separates Testbudget fehlen als Startnachweise. CHF 21 ist ein Gesamtbudgetvorschlag für einen eigenständigen Test. |

## Startprüfung nach Freigabe · Fototassen

| Bereich | Was Codex gemacht hat | Ergebnis / Status |
| --- | --- | --- |
| CHF-Testbudget | Die Betreiberfreigabe für höchstens CHF 21 aufgenommen. Google-Dokumentation, Anlagemöglichkeiten und vorhandene Kampagnenbudgets im verbundenen CHF-Konto geprüft. | **Kein Start.** Google unterstützt Gesamtbudgets für neue Suchkampagnen, die verfügbaren Anlagetools unterstützen hier nur Tagesbudget. Die freigegebene Gesamtsumme wurde nicht ausgebucht oder aktiviert. |
| Kaufmessung | Auto-Tagging, Google-Ads-Kaufziel und das im Shop ausgelieferte Kaufpixel abgeglichen. | Das Custom-Pixel-Ziel passt zur primären Ads-Aktion. Im gezielten Abfragefenster der letzten 30 abgeschlossenen Tage keine Google-Ads-Kaufzeile. Empfang eines echten Kaufs mit dynamischem CHF-Wert offen. |
| Lieferkosten | Beide Shopify-SKUs mit den Printful-Variantenbelegen abgeglichen und den öffentlichen Printful-Preis für die Schweiz gelesen. | 325 ml öffentlich CHF 6.65 inkl. MWST, Versand ab CHF 10.09. Kontospezifischer Endpreis und 444-ml-Preis offen. [Aktualisierte Startprüfung](ADS-ENTWURF-FOTOTASSE-20261211.md#freigabe-und-startprüfung--11122026) |

## Digitale Geschenke und französischer Kaufweg

Der zuletzt belegte konkrete Auftrag von Claude auf diesem Arbeitszweig ist der [SEO-Auftrag vom 11.12.](../../../docs/CODEX-SEO-AUFTRAG-1112.md). Der weiter geführte Arbeitsschritt verbindet korrekte Suchbeschreibungen und direkte Kaufwege.

| Bereich | Was Codex gemacht hat | Ergebnis / Status |
| --- | --- | --- |
| Last-Minute-Ratgeber | Die Suchbeschreibung korrigiert, die zuvor Geschenke bis zum Vortag versprach. In DE und FR im Einstieg je drei Direktlinks zur digitalen Geschenkkarte ergänzt. | **Live.** Die sechs mobilen Zielaufrufe zeigten den gewählten Betrag CHF 25, 50 oder 100, die richtige Varianten-ID, Sprache, das Originalbild und einen aktiven Kaufknopf. Je sichtbarem Einstieg stieg die Zahl der klar bezeichneten Betragslinks von 0 auf 3. Die korrigierte Such- und Linkvorschau-Beschreibung ist öffentlich zurückgelesen. [DE](https://luxestyle.ch/pages/last-minute-geschenkideen-2026) · [FR](https://luxestyle.ch/fr/pages/last-minute-geschenkideen-2026) |
| Kaufweg auf Französisch | Die vier fehlenden FR-Textfelder für das Kissen und die Bezeichnung «Finition et couleur» ergänzt. | **Live.** Unabhängiger Mobil-Read bestätigte die französischen Felder und die Auswahlbeschriftung bei CHF 32.90 mit dem schwarzen Originalfoto und aktivem Kaufknopf. Die Variante trägt weiterhin ihre ursprüngliche Bezeichnung. [Französische Produktseite](https://luxestyle.ch/fr/products/kissen-119616?variant=68122728366471) |
| Suchauffindbarkeit | Beide kanonischen, geänderten Ratgeber-URLs nach Prüfung und Deduplizierung bei IndexNow gemeldet. | HTTP 200 um 17.49 Uhr Zürich. Beide Registerzeilen frisch zurückgelesen. Suchindex-Aufnahme und Kaufwirkung bleiben offen. [IndexNow-Register](../../_indexnow_gemeldet.tsv) |

Das digitale Gutscheinprodukt war vor dem Eingriff und im mobilen Rücklesetest kaufbar. Der allgemeine Paketversandtext im Roh-HTML wird auf der Geschenkkartenseite durch das bestehende Theme ausgeblendet. Die Gutscheinbedingungen und das Theme blieben ausserhalb des Eingriffs.

## Mobiler Kaufweg und klare Preisangaben

| Bereich | Was Codex gemacht hat | Ergebnis / Status |
| --- | --- | --- |
| Thermo-Strumpfhose auf der Startseite | Produkttitel und Suchbeschreibung präzisiert. «Farbe» zu «Ausführung» geändert, da dieselbe Auswahl Stärke, Futter, Fussform und Packungsgrösse enthält. Den französischen Auswahltext «Version» ergänzt. | **Live.** Die Startseite zeigt «mit oder ohne Fleece» ab CHF 14.90. Der Einstieg mit 80 g ist ohne Fleece. Die geprüfte Einzelvariante mit 220 g Fleece kostet CHF 17.90. Alle 79 Varianten und Optionswerte, Preise, Fotos und Tags wurden nach der Änderung nativ identisch zurückgelesen. Mobiler FR-80-g-Kaufweg mit richtigem Preis und aktivem Knopf bestätigt. [Produkt](https://luxestyle.ch/products/thermo-strumpfhose-mit-fleece-futter-065536) |
| Mobiler Warenkorb und Kasse | Einen Projektor A für CHF 35.90 in einen isolierten Testwarenkorb gelegt und korrekt wieder entfernt. Mit einer separaten anonymen Sitzung die erste Kassenseite erreicht. | Richtige Variante im Korb, Kassenseite HTTP 200, Land Schweiz. E-Mail- und Adressfelder blieben leer. Keine Bestellung und keine Zahlung. Die Zahlungsdarstellung blieb im abgeschirmten Browser ungeprüft. Die Leerung des zweiten Testkorbs war wegen eines Laufzeitfehlers unbestätigt, der isolierte Kontext wurde geschlossen. Die zwei eigenen Testinteraktionen sind bei der Auswertung von Warenkorb- und Kassenbesuchen zu berücksichtigen. |
| Versand und Zwischensumme | Im Testkorb zugleich CHF 42.90 inklusive Versand und das als «Geschätzter Gesamtbetrag» bezeichnete Warenangebot CHF 35.90 gesehen. Die Quelle im Live-Theme und die zwei Sprachwerte lokal als Diff geprüft. | **Entwurf.** DE «Zwischensumme (ohne Versand)», FR «Sous-total hors livraison». Der geprüfte Diff ändert zwei Sprachwerte. Kein Theme-Release. [Sprachdiff](WARENKORB-ZWISCHENSUMME-20261211.patch) |
| Geschenke unter CHF 50 | Den ersten mobilen Ergebnisausschnitt des Startseiten-Links und die Variante mit Preis- und Verfügbarkeitsfilter verglichen. | Dieselben 24 sichtbaren Produktkarten von CHF 22.90 bis CHF 49.90. Beide Filter aktiv und in Pagination erhalten. CHF 95.90 war der allgemeine Bereichshinweis des Preisfilters. Keine teure Karte in der Stichprobe. |
| Suche | Die kanonische deutsche Thermo-Seite mit korrigierter Beschreibung nach Robots- und Besitzabgleich einmal bei IndexNow gemeldet. | HTTP 200 um 18.02.38 Uhr Zürich. Registereintrag frisch bestätigt. Indexaufnahme und Wirkung offen. [Register](../../_indexnow_gemeldet.tsv) |

Die Bezeichnung des Warenkorbbetrags ist eine beobachtete Unklarheit. Die Probe belegt keinen Ausfall eines Zahlungsanbieters und keine Ursache für Kaufabbrüche.

## Google Merchant Center und CSV-Abgleich

| Bereich | Was Codex gemacht hat | Ergebnis / Status |
| --- | --- | --- |
| Fünf Produktprobleme-Exporte | Alle Originaldateien positionsgebunden gelesen, überlappende Export-Kontexte dedupliziert und die Ziele getrennt geprüft. | 89 Kontexte für kostenlose Einträge betrafen 49 Artikel-IDs im Export vom 10.12. CSS-Kontingent und personalisierte Anzeigen separat erfasst. [Auswertung](MERCHANT-CSV-PRUEFUNG-20261211.md) |
| Schneidebrett | Deutsche Inhalte im französischen Shop-Ziel und im konkreten Merchant-Angebot festgestellt. Französische Texte und drei Formate aus den Shopify-Quellen ergänzt. | **Live in Shopify und Google bestätigt.** «Planche à découper en bois, double face», CHF 103.90, korrektes Bild und Kaufknopf. In der Schweiz als kostenloser Eintrag freigegeben. [Kaufweg](https://luxestyle.ch/fr/products/kochbrett-aus-massivholz-doppelseitig-629600?variant=67948186075527) |
| Futterspender | Französischen Kaufweg für die beiden aktuellen Varianten lokalisiert und die falschen Alternativtexte an zwei Originalbildern korrigiert. Den alten Variantenlink mit der neuen weissen Auswahl abgeglichen. | **Shop live.** «Blanc» korrekt und kaufbar für CHF 80.90. Der alte Link fällt auf Schwarz zurück. Aktueller Merchant-Zustand dieser alten und neuen Ressource bleibt unbestätigt. [Weisse Variante](https://luxestyle.ch/fr/products/automatischer-haustierfa-tterer-mit-doppelscha-635700?variant=68513500823943) |
| Weiter offene Bildfälle | Teetasse, Heizhandschuhe und das erreichbare Originalbild des grünen Hundegeschirrs gezielt gegengeprüft. | Bei den kostenlosen Einträgen bleibt für beanstandete Teetassen- und Handschuhvarianten die Beschaffung eines passenden sauberen Originals offen. Ein erreichbares Geschirrfoto im Shop belegt keine erfolgte Neuberechnung in Google. |

## Kostenlose Sichtbarkeit und französischer Kaufweg

| Bereich | Was Codex gemacht hat | Ergebnis / Status |
| --- | --- | --- |
| Futter- und Wasserspender-Set | Die im Merchantexport wegen Bildüberlagerung beanstandete Variante mit einem vorhandenen Originalbild derselben Ausführung aus der Shopify-Galerie verknüpft. Die irreführende Option «Anzug», den abgeschnittenen Titel und die unbelegte 2,1-l-Futterangabe korrigiert. Texte und Auswahlen zusätzlich auf Französisch ergänzt. | **Live DE/FR.** Hauptbild zeigt beide Spender ohne Textbalken. Die geprüfte Variante bleibt CHF 51.90 mit aktivem Kaufknopf. Native Rücklesung bestätigte die drei ursprünglichen Varianten-IDs, SKUs, Preise, Bestandsregeln und die unveränderten Fotos der beiden anderen Varianten. Das frühere Foto bleibt in der Galerie. [Set](https://luxestyle.ch/products/futter-und-wasserspender-fur-katze-und-h-156992?variant=68462148845959) |
| Google-Status und organische Suche | Die korrigierte kanonische DE-Produktseite einmal bei IndexNow gemeldet. Den Merchant-Produktabruf begrenzt gegengeprüft. | IndexNow HTTP 200 um 18.24.28 Uhr Zürich und im Register bestätigt. Das exakte Set-Angebot erschien in der gezielten Merchant-Stichprobe nicht. Aktuelles Google-Bild und Free-Listings-Freigabe bleiben offen. [IndexNow-Register](../../_indexnow_gemeldet.tsv) |
| Französisches Spiralnotizbuch | Nur die fehlende französische Produktbeschreibung ergänzt. Editor-Skripte, Shopify-IDs und Integritätswerte vor dem Write auf Identität geprüft. | **Live und mobil bestätigt.** CHF 28.90 mit richtiger Variante und echten Produktbildern. Vorderseite, Rückseite und leere Anfangsansicht des vorhandenen Editors sind sichtbar. Der Test hat kein Motiv hochgeladen und keine Bestellung ausgelöst. [FR-Notizbuch](https://luxestyle.ch/fr/products/spiral-notizbuch-selbst-gestalten?variant=55893188411777) |
| Weitere Gratisquellen | Bestehenden Search-Console-Zugang und Voraussetzungen für zusätzliche Portale gelesen. | HYPD hat weiterhin keine ausgewählte Search-Console-Property. Für ein Google-Unternehmensprofil fehlt der Beleg eines besuchbaren Standorts oder persönlicher Dienstleistungen beim Kunden. Toppreise verlangt Händlernachweise. Ein unverbindliches Formular belegt keine Gratislistung. [Search-Console-Auswahl](https://app.hypd.ai/sources?select=search-console) · [Google-Eignung](https://support.google.com/business/answer/3038177?hl=de) · [Toppreise-Anmeldung](https://www.toppreise.ch/haendleranmeldung) |

Die bestehende Kopfzeile verlinkt die digitale Geschenkkarte bereits auf Deutsch und Französisch. Die Prüfung löste keine Kosten, Kampagnen, Registrierungen oder Kundenansprache aus.

## Shopsuche und französische Fototasse

| Bereich | Was Codex gemacht hat | Ergebnis / Status |
| --- | --- | --- |
| Fototasse in der Shopsuche | Erste mobile Ergebnisse für «Fototasse», «Tasse bedrucken», «Tasse mit Foto», «tasse photo» und «mug personnalisé» geprüft. | Die personalisierbare [Fototasse](https://luxestyle.ch/products/tasse-zum-selbstgestalten) stand für alle fünf Begriffe auf Rang 1. |
| Französische Fototasse | Die fehlende französische Produktbeschreibung ergänzt. Original-Editor, Varianten, Bilder und Preise geprüft. | **Live und mobil bestätigt.** Die Variante mit 444 ml zeigt CHF 25.90, die französische Beschreibung und den bestehenden Editor. [FR-Fototasse](https://luxestyle.ch/fr/products/tasse-zum-selbstgestalten?variant=55792263266689#lspod-start) |
| Suchboost «Stofftasche bedrucken» | Für den personalisierbaren Bio-Baumwollbeutel genau diesen Begriff in Shopify Search & Discovery hinterlegt und in Shopify zurückgelesen. | **Gespeichert.** Bei der mobilen Gegenprobe um 18:42 Uhr lag der Beutel weiterhin auf Rang 2 hinter einer fertig bedruckten Tasche. [Shop-Suche](https://luxestyle.ch/search?q=Stofftasche%20bedrucken&options%5Bprefix%5D=last) |
| Name und SEO der Stofftasche | Den Shopify-Titel und die deutschen SEO-Felder mit der Produktbeschreibung abgeglichen und eine Korrektur für den Bio-Baumwollbeutel vorbereitet. | **Entwurf.** Der aktuelle Titel verwendet noch «Jutebeutel». Die Beschreibung nennt Bio-Baumwolle. [Produkt](https://luxestyle.ch/products/bio-jutebeutel-selbst-gestalten?variant=55777965539713) |

## Bio-Baumwollbeutel · Korrektur und Gegenprobe

| Bereich | Was Codex gemacht hat | Ergebnis / Status |
| --- | --- | --- |
| DE-Titel und SEO | «Jutebeutel bedrucken · Bio-Baumwollbeutel selbst gestalten» anhand der Materialangaben korrigiert. Meta-Titel und -Beschreibung auf den personalisierbaren Bio-Baumwollbeutel ausgerichtet. | **Live.** Neuer Titel «Stofftasche bedrucken · Bio-Baumwollbeutel selbst gestalten». Shopify bestätigt denselben Handle, dieselben Varianten, Bilder, Preise und den Suchboost. [DE-Produkt](https://luxestyle.ch/products/bio-jutebeutel-selbst-gestalten?variant=55777965539713) |
| Französische Produktseite | Den zuvor deutsch angezeigten Beschreibungstext übersetzt und die vorhandenen französischen Titel- und SEO-Übersetzungen mit unverändertem Wortlaut bestätigt. | **Live und mobil bestätigt.** Neuer französischer Text, CHF 32.90, Oyster-Variante, Produktfoto und Editor geprüft. Der Abschnitt mit dem Editor ist zur deutschen Vorlage identisch. [FR-Produkt](https://luxestyle.ch/fr/products/bio-jutebeutel-selbst-gestalten?variant=55777965539713#lspod-start) |
| Interne Shopsuche | Mobil dieselbe Suchanfrage und den Kontrollbegriff nochmals geöffnet. | Um 18:49 Uhr stand der Beutel für «Stofftasche bedrucken» und den Kontrollbegriff «Stoffbeutel selbst gestalten» weiterhin auf Rang 2. Beide Ergebnislisten zeigen den neuen Titel. [Shop-Suche](https://luxestyle.ch/search?q=Stofftasche%20bedrucken&options%5Bprefix%5D=last) |
| Verbliebene Anzeige | Bild-Alternativtexte und automatisch angezeigte Produktdetails separat geprüft. | Einige Alternativtexte enthalten weiterhin «Jutebeutel». Die französische Produktdetailanzeige enthält «Catégorie T-SHIRT» und «Poids 130 g». Die Bedeutung des 130-g-Werts wurde nicht geprüft. [Materialangaben von Printful](https://www.printful.com/fr/personnaliser/sacs/tote-bags/tote-bag-ecologique-econscious-ec8000) |

## Einkaufstasche · Kategorie und Bildtexte

| Bereich | Was Codex gemacht hat | Ergebnis / Status |
| --- | --- | --- |
| Klassifizierung | Den Produkttyp «T-SHIRT» in «Taschen» geändert, die Shopify-Kategorie «Bekleidung» durch «Einkaufstaschen» ersetzt und den französischen Produkttyp «Sacs» ergänzt. Sieben bestehende Kollektionen und die Produktdaten vor und nach dem Write abgeglichen. | **Live auf DE und FR.** Die Spezifikationen zeigen «Taschen» beziehungsweise «Sacs», die strukturierten Produktdaten «Einkaufstaschen» beziehungsweise «Sacs de courses». Die zwei Varianten kosten weiterhin je CHF 32.90. [DE-Produkt](https://luxestyle.ch/products/bio-jutebeutel-selbst-gestalten?variant=55777965539713) |
| Hauptbild | Den Alternativtext des Hauptbilds korrigiert und die französische Übersetzung ergänzt. Bild-ID, URL und Galerieposition zurückgelesen. | **Live auf der DE-Suchkarte und der FR-Produktseite geprüft.** «Beiger Bio-Baumwollbeutel ohne Aufdruck» und «Sac fourre-tout beige en coton bio, sans impression». Die Bilddatei und ihre URL sind identisch. [FR-Produkt](https://luxestyle.ch/fr/products/bio-jutebeutel-selbst-gestalten?variant=55777965539713) |
| Übrige Galerie | Alle 16 Motive gesichtet und die 15 übrigen Alternativtexte zur Korrektur vorbereitet. Produktfotos, Vorlagen und Beispielmotive anhand der Bilder unterschieden. | **Entwurf.** Die Shopify-Verbindung verlangt eine Bestätigung für die Änderung mehrerer Bilddateien. |
| Gewichtsangabe | «130 g» auf die sichtbare Spezifikation und das gespeicherte Gewicht der beigen Variante zurückgeführt. | Die Anzeige entspricht 4,6 Unzen, gerundet auf 130 g. Für die schwarze Variante fehlt ein belegter Gewichtsersatz. |

## Einkaufstasche · Alternativtexte der Galerie

| Bereich | Was Codex gemacht hat | Ergebnis / Status |
| --- | --- | --- |
| Galerie DE und FR | Die 15 übrigen Galerie-Alternativtexte nach Freigabe passend zum tatsächlichen Bildmotiv korrigiert und auf Französisch ergänzt. Vorlagen, Beispielmotive und kaufbare Farbvarianten sprachlich gekennzeichnet. | Shopify bestätigt alle 15 deutschen und 15 französischen Werte. Das bereits korrigierte Hauptbild, die Bild-URLs, die Reihenfolge, die Variantenbild-Zuordnungen und die Preise entsprechen der Gegenprobe vor der Änderung. |
| Mobile Produktseiten | Beide Farbvarianten auf Deutsch und Französisch geöffnet und die Bildtexte anhand der Dateinamen geprüft. | In allen vier Aufrufen kostet die gewählte Tasche CHF 32.90. In den deutschen Aufrufen sind alle 16 Galeriedateien vorhanden und beide Variantenbilder tragen den erwarteten Alternativtext. Die französischen Aufrufe bestätigen zusammen alle 16 erwarteten Bildtexte und den eingebundenen Editor. In den geprüften Galerie-Alternativtexten erscheint kein «Jutebeutel». [FR Beige](https://luxestyle.ch/fr/products/bio-jutebeutel-selbst-gestalten?variant=55777965539713) · [FR Schwarz](https://luxestyle.ch/fr/products/bio-jutebeutel-selbst-gestalten?variant=67668293124487) |

## Projektoren · Französische Produktangaben und USB-Abgleich

| Bereich | Was Codex gemacht hat | Ergebnis / Status |
| --- | --- | --- |
| Sternenlicht-Projektor für Schlafzimmer | A als USB-Modell und D als Akku-Modell mobil auf Deutsch und Französisch geprüft. Die bislang deutsch angezeigten Werte für Kategorie und Material auf Französisch ergänzt. | **Live bestätigt.** «Catégorie Électronique» und «Matière Plastique». Das Modell D zeigt die erwartete Variante und CHF 49.90. Shopify zeigt Modell A weiterhin mit CHF 35.90. [FR-Akku-Modell](https://luxestyle.ch/fr/products/sternenlicht-projektor-fur-schlafzimmer-732544?variant=68122445382023) |
| Aurora Borealis Sternenlicht-Projektor | Die sichtbaren Stromangaben mit der einzigen angebotenen Variante abgeglichen und einen Ein-Zeilen-Diff vorbereitet. | **Belegter Widerspruch, Korrekturentwurf.** «Weiss-USB» ist für CHF 40.90 kaufbar. Die Beschreibung nennt USB, die Detailzeile nennt Batterie/Akku. Vorgeschlagene Detailangabe «Stromversorgung USB». [Aurora-Produkt](https://luxestyle.ch/products/aurora-borealis-sternenlicht-projektor-365824?variant=55889757471105) |

## Aurora Borealis · USB-Detailangabe

| Bereich | Was Codex gemacht hat | Ergebnis / Status |
| --- | --- | --- |
| Stromversorgung | Nach Freigabe die Detailzeile des Aurora Borealis Sternenlicht-Projektors von «Batterie/Akku» auf «USB» korrigiert. Vorzustand, Varianten-ID und Foto gesichert. | **Live mobil bestätigt.** Beide Sprachpfade zeigen «Stromversorgung USB», das passende Foto und die Variante «Weiss-USB» für CHF 40.90. Die französische Seite verwendet für den Fliesstext den deutschen Produkttext. [Aurora-Produkt](https://luxestyle.ch/products/aurora-borealis-sternenlicht-projektor-365824?variant=55889757471105) |

## Kurzübergabe an Claude · 11. Dezember 2026

| Bereich | Stand | Nächster Schritt |
| --- | --- | --- |
| Merchant Center | Der Betreiber hat das Gesuch zum CSS-Anzeigenkontingent am 11.12. eingereicht. Google bestätigte den Versand. Bei der nächsten Gmail-Abfrage war keine Fallnummer sichtbar. Der Screenshot meldete 27’286 betroffene Produkte. In der Live-Stichprobe blieb das betroffene CH-Angebot für kostenlose Einträge freigegeben. | Google-Antwort oder Fallnummer im bestehenden Eingang abgleichen und das wirksame CSS-Kontingent sowie den Anzeigenstatus danach neu prüfen. [Merchant-Prüfung](MERCHANT-CSV-PRUEFUNG-20261211.md) |
| GA4-Trichter | Der gespeicherte v2-Code stimmt mit dem öffentlich ausgelieferten Custom-Pixel überein. Zuletzt geprüft um 20:11 Uhr Zürich. Shopify führte Analytics, Marketing und Datenverkauf als Zwecke. In der frischen Berner Sitzung war Analytics ohne Auswahl erlaubt, ein Banner erschien nicht. Acht lokale Code-Tests waren grün. | Für die Live-Abnahme den aktuellen Pixelstatus, Analytics als einzigen erforderlichen Zweck und die Banner-Auswahl in der Schweiz prüfen. Danach Ablehnung und Einwilligung in getrennten Sitzungen mit Pixel Helper und GA4 testen. Die Kaufmessung separat abgleichen. [Pixel v2](../../pixel/lx_trichter_v2.js) |
| Shopify-Kaufwege | Die französische Fototasse hat die geprüfte Beschreibung. Die Stofftasche ist als Einkaufstasche klassifiziert, mit DE-/FR-Produktangaben und Bildtexten für alle 16 Galeriebilder. Beim Schlafzimmer-Projektor sind französische Kategorie und Material live. Beim Aurora-Projektor ist USB als Stromversorgung auf beiden Sprachpfaden bestätigt. | Für den nächsten geprüften Textschritt den separaten Kinderzimmer-Projektor frisch abgleichen. Im heutigen Ratgeber ist die widersprüchliche USB- und Akku-Angabe bereits als offen belegt. [Ratgeberentwurf](SEO-STERNENHIMMEL-20261211.md) |

## Schweizer Lager · Halskette und passender Taschenlink

| Bereich | Was Codex gemacht hat | Ergebnis / Status |
| --- | --- | --- |
| Französischer Kaufweg | Für die goldfarbene Widmann-Halskette vier französische Texte ergänzt. Die Beschreibung verlinkt die bereits geprüfte französische Ausführung der Umhängetasche. | **Live, mobil geprüft.** «Collier couleur or» kostet CHF 26.90. Das Originalfoto lädt. Kaufbutton und Link zur Umhängetasche für CHF 25.90 stimmen. [FR-Halskette](https://luxestyle.ch/fr/products/goldene-halskette-fga92967?variant=55970817147265) |
| Warenkorb | Preise und Einstand der beiden Artikel ab Schweizer Lager im Admin verglichen. | Beide Einzelartikel ergeben zusammen CHF 52.80. Versand und Zahlungsgebühren sind für die vollständige Kalkulation eines Werbetests separat einzurechnen. |

## Neuer Auftrag für Claude Code · Unterkategorie Taschen und Accessoires

| Bereich | Was Codex gemacht hat | Ergebnis / Status |
| --- | --- | --- |
| Unterkategorie Schweizer Lager | Den Pilotvorschlag mit DE-/FR-Kauftexten, zehn konkreten Bildquellen, Produkt- und Variantenlinks, Aufbau, QA und Schutz des SEO-Versuchs erstellt. | **Für Claude Code bereit.** Zuerst getrennte Theme-Vorschau und Abnahme. [Ausführlicher Umsetzungsvorschlag](CLAUDE-AUFTRAG-UNTERKATEGORIE-TASCHEN-20261211.md) |
| Klickbarer Seitenentwurf | Vier echte Produktbilder, vier Produktvarianten und die getrennt verlinkte Kombination aus Tasche und Halskette im HTML aufgebaut. Lauf bei 360, 390, 430 und 1’280 Pixel Breite geprüft. | **Entwurf lokal geprüft.** Die Bilder laden, die Links sind den vier geprüften Varianten zugeordnet und die Fragen lassen sich öffnen. [HTML-Vorschau](UNTERKATEGORIE-TASCHEN-VORSCHAU-20261211.html) |
