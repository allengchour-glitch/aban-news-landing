# KI-Sichtbarkeits-Monitor

Der Generator baut private Monatsberichte. Die Verkaufsseite
`ki-sichtbarkeit-monitor.html` bezieht den vorhandenen Abolink aus
`js/checkout-config.js`. Der Generator liest keine Zahlungen und verschickt
keine Berichte. Der Zeitplan in `.github/workflows/sichtbarkeit-monitor.yml`
ist pausiert. Der manuelle Workflow hat bei einem normalen Checkout keine
private Abodatei. Ein erfolgreicher Seitenbau bestätigt keinen Reportversand.

## Offline prüfen

```bash
cd monitor
python3 -B generate_report.py --beispiel
python3 -B -m unittest discover -p 'test_generate_report.py'
```

Das gekennzeichnete Beispiel unter `ausgabe/beispiel/` verwendet nur
`abos.example.json`. Auch bei vorhandenen Zugangsdaten ruft es keinen
Anbieter auf und ändert den Verlauf nicht.

## Privaten Lauf vorbereiten

Nur manuell geprüfte Monitor-Abos in einem privaten Ordner **ausserhalb
des Repositorys** ablegen. Vorher Abostatus, Zuordnung der Firma, Umfang
und Empfänger separat prüfen. Die Datei `abos.json` enthält wie in der
Vorlage pro Eintrag eine dauerhafte eindeutige `id`, `firma`, `branche`,
`ort`, `leistungen` und `email`. Fehlende Statusfelder belegen keine Zahlung.
Wenn angegeben, müssen `status` den Wert `active` und `paid` den Wahrheitswert
`true` haben. Bei widersprüchlichen Angaben, doppelten oder unsicheren IDs
stoppt der gesamte Lauf vor der ersten Modellanfrage.

```bash
# Aus monitor/ ausführen. Kann kostenpflichtige Anbieter aufrufen.
python3 -B generate_report.py --datenordner "$HOME/privat/ki-monitor"
```

Die Dateien `verlauf.json` und `ausgabe/<id>-<YYYYMM>.html` liegen neben
der Abodatei. Nach einem Abbruch denselben Befehl mit denselben Daten
wiederholen. Unter Linux verhindert eine Sperre parallele Läufe im selben
Datenordner. Auch beim bisherigen Aufruf ohne Option bleibt eine fehlende
`monitor/abos.json` ein Abbruchgrund. Der Seitenbau schliesst den gesamten
Ordner `monitor/` aus. Keine privaten Daten in Git ablegen.

## Was beim nächsten Start passiert

- Der Generator speichert je Abo das letzte bekannte Ergebnis mit Monat
  und Vergleich vor der HTML-Ausgabe. Aus dieser Messung baut er im selben
  Kalendermonat auch eine fehlende Datei ohne neue Anbieteranfrage.
  Ein Abbruch vor dem Speichern kann eine erneute Anfrage erfordern.
- Bei Konflikten die Zuordnung und den vorhandenen Bericht prüfen. Ein
  Bericht ohne passenden Prüfstand darf nicht still überschrieben werden.
  Fehlt im alten Verlauf der Monat, entfällt der zeitliche Vergleich.
  Ein Vergleich setzt dasselbe Firmenprofil und dieselben Anbieter voraus.
- Ein Treffer zählt auch bei einem Teilausfall. Ein negatives Ergebnis
  benötigt vollständige Antworten. Unbekannte Ergebnisse bleiben erneut
  prüfbar und ersetzen den letzten bekannten Stand nicht.
- `live_check.py` nutzt je nach Einrichtung Perplexity, OpenAI oder Gemini
  mit höchstens fünf Fragen je Anbieter. Ohne diese Zugänge kann ein
  Anthropic-Schlüssel eine Stellvertreterprüfung ermöglichen. Ohne Zugänge
  bleiben Fragevorlagen und Prüfpunkte für die Website. API-Antworten
  können von den Antworten der Weboberflächen abweichen.
