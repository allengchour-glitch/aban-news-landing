# FOTOTASSE-CH · Kaufweg und Anzeigenprüfung

Im ersten bestehenden LuxeStyle-Lauf des Zürcher Tages die Fototasse einmal prüfen. Zuerst den heutigen Tagesblock auf FOTOTASSE-CH lesen. Liegt ein Ergebnis einschliesslich UNBEKANNT vor, im selben Tageslauf übernehmen. Kein weiterer Lauf, kein zusätzlicher Bericht und keine Änderung der übrigen Aufgaben. Nur die Prüfungen aus diesem Auftrag ausführen. Die übrigen Freigaben und Grenzen des Inhabers bleiben bestehen.

## Kaufweg

- Shop-ID 94368563585, luxestyle.ch, CHF, Marke 6227837, Europe/Zurich und Kanalidentitäten gemäss Hauptauftrag frisch prüfen. Bei Abweichung stoppen. Produkt 15427282633089 gezielt in Shopify lesen. Status ACTIVE, aktuelles Bild, Varianten und Preis, Storefront und vorhandene Sperren prüfen. 55792263233921 gehört zu 325 ml, Printful 1320. 55792263266689 gehört zu 444 ml, Printful 4830. Bei geändertem Produkt keine alten Werte übernehmen.
- [pruefen.py](fototasse/pruefen.py) und [formular.py](fototasse/formular.py) aus demselben Stand dieses Übergabezweigs holen. Vor Ausführung die beiden SHA-256 in [pruefsummen.txt](fototasse/pruefsummen.txt) und die unveränderte Funktion prüfen. Bei Abweichung Code manuell bewerten. In einem eigenen Ordner ohne Shop-Zugangsdaten mit Python 3, lxml, Playwright und Chromium ausführen. Keine Installation im Lauf.

```sh
cd fototasse
sha256sum -c pruefsummen.txt && python3 -B pruefen.py
```

- Das Programm liest höchstens vier öffentliche Variantenseiten und drei feste Dateien. Es vergleicht Preis, Währung, URL, Auswahl, Formular, Pflichtkarte, Druckformat und Skriptintegrität. Der Formularversuch läuft mit isolierten Daten und lokalem Warenkorb. Kein Kundenfoto, echter Upload, Werbeklick, Checkout oder Kauf. Ein Erfolg beweist die geprüften Fälle, keinen erfolgten Verkauf.
- Abweichung 1 am betreffenden Objekt gezielt gegenprüfen. Unterschied zwischen neuer korrekter Fassung und Defekt messen, keine Prüfsumme automatisch ersetzen. Bei 2, unklarer Ausgabe, Auth-, Quota- oder Netzfehler, fehlendem Browser, Dateien oder Zugriff UNBEKANNT mit Grund. Keine Wiederholung einer gedrosselten Abfrage. Abweichung oder unbekannt sperren die eigene Startempfehlung. Kein automatischer Eingriff in den Shop, keine Änderung an bestehenden Anzeigen.
- [Release und Rückweg vom 12.12.2026](https://github.com/allengchour-glitch/aban-news-landing/blob/46d10c81ffdcc44386d4fe4cd78dadb278aedcbe/dropship/codex-social/antwort/CODEX-LUXESTYLE-20261212.md#r426--fototasse-am-12122026). Der Shopify-CDN-Hash unterscheidet sich vom Quell-Hash. Der französische Henkelentwurf für ein anderes Produkt ist separat.

## Google Ads und Printful

Nur anhand vorhandener Tageswerte und eng begrenzter Leseabfragen. Bei gleichem Tagesbefund keine Wiederholung. Keine Abfragen von Kunden oder Einzelbestellungen für diese Prüfung.

1. Prüfe vorhandene Händlerbelege für je eine Printful-Tasse 1320 und 4830 mit Druck, tatsächlichem Versand in die Schweiz und Steuern. Fehlende Positionskosten bleiben offen. Öffentliche Ab-Preise, fremde Artikel, Gratisversand und pauschale Lieferzeiten taugen nicht als Kostenbeleg. Pro Ausführung die tatsächliche Einnahme inklusive bezahltem Versand minus sämtliche variablen Kosten rechnen. Bei zwei zusätzlichen Bestellungen entfielen vom CHF-21-Test je CHF 10.50 auf Werbung. Das ist ein Szenario. Keine Annahme über Käufe oder Klickgebote.
2. Im Google-Ads-Konto 7198263241 CHF den aktuellen Stand einer Fototassen-Kampagne und des Website-Ziels 7840141331 prüfen. Im vorhandenen Tagesabruf höchstens eine kleine Abfrage zum letzten abgeschlossenen Tag für dieses Ziel. Fehlende Zeile als unbekannt behandeln. Ein Tag-Aufruf, eine freigegebene Aktion, ein aggregierter Wert oder ein USD-Ersatzwert belegen keinen einzeln bestätigten dynamischen CHF-Kauf. Keine Werte an Google senden. Wirksame Einwilligung und korrekte Kaufmessung getrennt nachweisen.
3. Ein festes Gesamtbudget CHF 21 für genau sieben Zürcher Kalendertage muss in der verwendeten Oberfläche möglich und geprüft sein. Tagesbudgets gelten nicht als Ersatz. Keine vorhandene Testkampagne für dasselbe Produkt, wirtschaftlich vertretbarer manueller CPC, nur Google-Suche ohne Partner oder Display, Deutsch, Präsenz Schweiz, ausschliesslich das Kaufziel dieser Kampagne und korrekte Anzeigenziele bleiben Prüfpunkte. Wenn bereits ein Test existiert, dessen Zustand dokumentieren, keine Kopie. Bei fehlendem Nachweis offenlassen. Keine Erstellung, Aktivierung, Verlängerung, Budget-, Ziel- oder Pixeländerung.
4. Unter FOTOTASSE-CH in der bestehenden Tagestabelle Datum, Ergebnis der vier Kaufwege und der Formularprüfung, Quellenstand, offene Kosten, Kaufmessung und Gesamtbudget dokumentieren. Bei neuen Befunden den konkreten nächsten Schritt nennen. Nur bei geänderter Lage oder Handlungsbedarf eine Meldung im bestehenden Bericht. Selbst wenn alle Prüfungen bestehen, nur die Startbereitschaft melden. Kein automatischer Werbestart.
