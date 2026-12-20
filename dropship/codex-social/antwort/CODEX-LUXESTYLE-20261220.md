# R479 · 20.12.2026 · Verkaufsweg

Manueller Anschluss an R478. Keine Auslösung eines zusätzlichen Werbe- oder Automationslaufs.

## Wo der Kaufweg endet

Eingegrenzte ShopifyQL-Abfrage in Shop 94368563585 (CHF, Zürich) vom 17. bis 19.12. am 19.12. kurz vor Tagesende. Sechs exakte Einstiegs-URLs, fünf Ergebniszeilen. Das sind Sitzungen aller Quellen, keine Zuordnung zu Google. Je zurückgegebener Zeile meldet Shopify weder Warenkorbzugänge noch erreichte oder abgeschlossene Checkouts. Der Besuch einer bestimmten Produktseite erklärt den Abbruch nicht. 22 Sitzungen sind zu wenig für eine Wirkungsprognose.

| Einstieg | DE | FR | Sitzungen mit Warenkorb | Checkout erreicht | Checkout abgeschlossen |
|---|---:|---:|---:|---:|---:|
| ActiveBand | 10 | 1 | 0 | 0 | 0 |
| Senioren-Smartwatch | 6 | unbekannt | 0 in DE | 0 in DE | 0 in DE |
| Berner Sennenhund | 4 | 1 | 0 | 0 | 0 |

Google Ads hat für beide Shopping-Tests vom 17.–19.12. keine Zeilen mit positiven all_conversions je Aktion zurückgegeben. Ob Kaufereignisse technisch korrekt ankommen, bleibt unbekannt. Keine Änderung an Werbung, Ausschlüssen, Budget, Preisen, Shop-Einstellungen, Theme oder Sperrtags.

## Live ergänzt

- [ActiveBand FR](https://luxestyle.ch/fr/products/fitness-tracker-activeband-herzfrequenz-schrit-635800?variant=56052115964289) · 15443496927617, sechs Varianten zu je CHF 35.90. Vier fehlende Text- und Suchfelder, Auswahlbezeichnung und sechs Foto-Bezeichnungen hinzugefügt. Vorher deutsche Begriffe auf FR. Jetzt unterscheiden sich die drei Geflechtfarben, die beiden schwarzen Rillenbänder nach Gehäuse und die weisse Ausführung mit Schnalle. Keine neue Material- oder medizinische Zusage. CONTINUE, Tracking aus. rueckhol-0907 bleibt unverändert, keine neue Social-Ausspielung.
- [Berner Sennenhund FR](https://luxestyle.ch/fr/products/plusch-berner-sennenhund-70-cm-fga41665?variant=55970888876417) · 15470023541121, Variante 55970888876417, CHF 91.90. Vier französische Text- und Suchfelder ergänzt. Warnhinweis für Kleinteile und Altersgrenze übernommen. fortura-41665, ch-lager, Profil CH-Lager, CH-Bestand positiv, Tracking aktiv, DENY. Keine Termin- oder Bestandszusage.

Vorher Shop und Marke 6227837 mit sechs Kanälen, Quellen-Digests, leere FR-Felder, unveränderte Produkte, Fotos und Preise geprüft. Shopify meldet 15 von 15 Ergänzungen ohne Fehler, frisch identisch zurückgelesen. DE-Quellen und Handles unverändert. Zwei bestehende Produktziele bleiben zwei. 14 direkte Variantenaufrufe in DE und FR auf 390 px mit Canonical, Bildquelle, Preis, Auswahl, Formular-ID und aktivem Kaufknopf bestätigt. Acht zusätzliche Wechsel über die sichtbaren Fotoknöpfe des ActiveBand in DE und FR bestanden, einschliesslich URL- und Bildwechsel. Keine Ware in den Warenkorb gelegt und keine künstliche Bestellung.

Merchant Center 5797470070 separat vor und nach der Korrektur gelesen. Bei beiden geprüften FR-Angeboten sind Titel und Beschreibung französisch, Preis und Foto unverändert, FREE_LISTINGS CH zugelassen. Andere Angebote nicht hochrechnen. FR noindex beibehalten. Keine IndexNow-Meldung.

## Noch nicht umgesetzt

[ActiveBand DE](https://luxestyle.ch/products/fitness-tracker-activeband-herzfrequenz-schrit-635800?variant=56052115964289) hat einen abgeschnittenen SEO-Titel mit dem letzten Wort «und», eine abgeschnittene Beschreibung, englische Farben sowie die Angabe «Bildschirmgrösse 1» ohne Einheit. Für das Überschreiben dieses einzelnen Produkts wurde eine Bestätigung angefragt. Vorschlag für die Suchvorschau

**ActiveBand Fitness-Tracker mit Schrittzähler und Pulsmessung**

Wähle dein ActiveBand mit Metallgeflecht, schwarzem Rillenband oder weissem Armband. Das Display zeigt Schritte, Herzfrequenz und Benachrichtigungen.

## Weiter

1. Nach Bestätigung DE-Text, Variantenfotos und Preis nochmals aktuell prüfen. Nur Beschreibung und SEO dieses Produkts anpassen. FR-Digests nachlesen.
2. Warenkorbzugänge pro Einstieg nach sieben ganzen Tagen vom 21.–27.12. gegen die sieben Tage vor der Änderung vom 13.–19.12. vergleichen. Bei wenig Daten offenlassen.
3. Kaufmessung im vorhandenen Ads-Abruf prüfen. Keine Freigabe für mehr Werbekosten oder neue Ausschlüsse.

<details><summary>Abfrage für die Vergleichszeiträume</summary>

```
FROM sessions SHOW sessions, sessions_with_cart_additions, sessions_that_reached_checkout, sessions_that_completed_checkout WHERE landing_page_path IN ('/products/smartwatch-fur-senioren-mit-gps-und-4g-180352', '/fr/products/smartwatch-fur-senioren-mit-gps-und-4g-180352', '/products/fitness-tracker-activeband-herzfrequenz-schrit-635800', '/fr/products/fitness-tracker-activeband-herzfrequenz-schrit-635800', '/products/plusch-berner-sennenhund-70-cm-fga41665', '/fr/products/plusch-berner-sennenhund-70-cm-fga41665') GROUP BY landing_page_path SINCE 2026-12-17 UNTIL 2026-12-19 LIMIT 6
```

</details>
