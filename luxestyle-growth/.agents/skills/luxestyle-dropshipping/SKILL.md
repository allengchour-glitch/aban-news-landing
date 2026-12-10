---
name: luxestyle-dropshipping
description: Organische Kaufnachfrage in der Schweiz und in Liechtenstein anhand von 30 abgeschlossenen Tagen untersuchen und einen belegten Kaufweg verbessern.
---

# Organische Nachfrage für LuxeStyle

Verwende diesen Ablauf, wenn der Betreiber nach organischen Käufern, Dropshipping-Produkten mit Kaufnachfrage oder einem 30-Tage-Vergleich fragt.

1. Lege den Zeitraum auf die letzten 30 abgeschlossenen Kalendertage in Europe/Zurich fest. Verifiziere Shopdomain, Währung, beide Länder und Datenstand. Shop- und Marketingdaten bleiben privat. Veröffentliche im öffentlichen Repository nur reproduzierbare Schritte, öffentliche Produktlinks und bestätigte Änderungen.
2. Lies in Shopify Analytics anonymisierte Bestellungen und Nettoumsatz nach `traffic_type` und `referring_channel`. Frage für organischen Traffic zusätzlich Produkte und ihre Kanäle ab. Zeilen nach Produkt können zur gleichen Bestellung gehören. Behandle direkte Zugriffe, fehlende Zuordnung und bezahlte Kanäle separat.
3. Nutze den offiziellen [last30days-Skill](https://github.com/mvanhorn/last30days-skill/tree/25debda4f47f1ed9b5e8d65858a7fe7322492413/skills/last30days). Lies die mitgelieferte Laufzeitanleitung der geprüften Version. Für kostenlose Recherche nur frei erreichbare Quellen und ein isoliertes Profil verwenden. Prüfe das tatsächlich ausgegebene Zeitfenster. Dokumentiere Quellen, Datum, regionale Zuordnung, Relevanz und Erfassungsgrenzen. Ein Beitrag, ein Suchklick oder eine Impression belegt keinen Kauf.
4. Wähle einen Artikel mit beobachteter Nachfrage. Prüfe DE- und FR-Einstieg, ausgewählte Variante, Originalbild, CHF-Preis, Kaufbarkeit, Bestandspolitik und sichtbare Produktlinks. Verifiziere im Bio-Regal zusätzlich die Übereinstimmung mit dem veröffentlichten Medium und die aktuellen Sperrtags. Halte Sprachwechsel, falsche Vorauswahl oder fehlende Links am tatsächlichen Einstieg fest.
5. Korrigiere innerhalb der erteilten Freigaben einen belegten Fehler. Sichere den Vorzustand privat und prüfe den Diff. Lies nach der Änderung den öffentlichen Kaufweg samt Variante und Preis zurück. Bei zeitlich unterschiedlichen Cache-Antworten dokumentiere, welche Sprachversion tatsächlich sichtbar war.
6. Stelle einen späteren Vergleich mit derselben Attribution und denselben Liefermärkten zusammen. Bezeichne ihn als Folgemessung. Die Zahl der Bestellungen allein weist keine Ursache nach. Ein neuer Zeitplan, Kundenkontakt, Werbeausgaben oder eine Veröffentlichung benötigen den dafür vorgesehenen Auftrag.

Der bestehende engere Kanal- oder Produktentscheid gilt bei jeder Ausführung. Stand des geprüften Upstream-Skills: Version 4.10.0, Commit vom 9. Dezember 2026.

## ShopifyQL-Beispiel

Für einen neuen Lauf beide Datumsgrenzen ersetzen. Die Gesamtsumme einschliesslich der Zahl verschiedener Kunden mit der gleichen Abfrage ohne `GROUP BY` direkt aus Shopify lesen.

[Geprüfte ShopifyQL-Abfrage](organic.sql)

## Beispiel für die öffentliche Stichprobe

Der [Rechercheplan](rechercheplan.json) rekonstruiert die ausgeführte Suchphrase «Swiss online shopping» mit Reddit und Hacker News. Der Wortlaut zur Relevanzgewichtung ist ein Beispiel. Nach der Laufzeitprüfung des Upstream-Skills den Python-Einstieg in einem frischen Profil ohne Zugangsdaten ausführen. Für das obige Beispielfenster gelten die Argumente `--as-of 2026-12-09 --days 29 --quick --search reddit,hackernews --subreddits Switzerland,ecommerce --emit=compact --plan -`. Den Inhalt von `rechercheplan.json` als Standardeingabe übergeben. Die Version zählt beide Datumsgrenzen mit. Private Rohdaten gehören ausserhalb des Repositories. Mit `LAST30DAYS_ENGINE=python` lässt sich der Python-Pfad ohne nativen Binärdownload wählen.
