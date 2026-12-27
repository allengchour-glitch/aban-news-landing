# KI-Sichtbarkeits-Monitor

Der Generator baut private Monatsberichte. Die Verkaufsseite
`ki-sichtbarkeit-monitor.html` bezieht den vorhandenen Abolink aus
`js/checkout-config.js`. Der Generator kann die Zuordnung privater Aufträge
zu bezahlten Stripe-Abos vor dem Lauf lesen. Er verschickt keine Berichte.
Der Zeitplan in `.github/workflows/sichtbarkeit-monitor.yml`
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
`true` haben. Die lokale ID darf nicht mit `sub_` beginnen. Bei weiteren
Feldern, widersprüchlichen Angaben, doppelten oder unsicheren IDs stoppt
der gesamte Lauf vor der ersten Modellanfrage. Der folgende Aufruf ist
nur für manuell geprüfte Aufträge ohne Stripe-Felder vorgesehen.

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

## Stripe-Abos vor dem Monatslauf prüfen

Für diesen Modus in einer privaten Python-Umgebung das geprüfte SDK mit
`python3 -m pip install 'stripe==17.1.0'` einschliesslich Abhängigkeiten
verwenden. Erforderlich ist ein separat bereitgestellter, eingeschränkter
Live-Schlüssel in `STRIPE_READ_ONLY_KEY`. Er braucht ausschliesslich
Leserechte für Checkout-Sitzungen, Zahlungslinks, Positionen, Preise,
Abos, Kunden und Rechnungen. Die Rechte vorab separat prüfen. Das
Schlüsselpräfix allein belegt keine Beschränkung auf Lesezugriffe.
Ausführliche SDK-Protokolle ausgeschaltet lassen.

Im privaten Ordner braucht jeder Eintrag zusätzlich `stripe_abo` mit der
eindeutigen Stripe-Abo-ID und eine zum Kundenkonto passende `email`.
Die Zuordnung zur Firma vorab prüfen. Für manuell geprüfte Aufträge
ohne Stripe einen getrennten Ordner verwenden.

```bash
# Aus monitor/ ausführen. Nur lesen, keine Modellanfragen oder Berichtsdateien.
python3 -B generate_report.py --datenordner "$HOME/privat/monitor-stripe" --stripe pruefen

# Prüft erneut und kann danach kostenpflichtige Modellanfragen auslösen.
python3 -B generate_report.py --datenordner "$HOME/privat/monitor-stripe" --stripe berichte
```

Der Abgleich verlangt den konfigurierten Zahlungslink, einen abgeschlossenen
bezahlten Checkout, dasselbe Produkt zum Monatspreis von 9 EUR und ein
aktives, unpausiertes Abo mit bezahlter Rechnung für die laufende Periode.
Bei Gutschriften nach Zahlung, mehrdeutigen Positionen, einem Lesefehler
oder einer Drosselung stoppt der Lauf. Nach Klärung denselben Befehl
wiederholen. Die Modi `pruefen` und `berichte` prüfen alle Zuordnungen erneut. Die Messung
gilt weiterhin je Kalendermonat und Firmenprofil mit derselben Abo-ID.

Der Abgleich importiert keine neuen Abos und erkennt Rückerstattungen und
Zahlungsstreitfälle nicht vollständig. Für den laufenden Betrieb fehlen
der Nachweis am echten Konto, signierte Zahlungs- und Aboereignisse
und ein privater Test der Zustellung.

## Einen Monatsbericht zur privaten Prüfung bereitstellen

Im Arbeitsordner `ausgabe/` können ältere Berichte, Entwürfe und Dateien
entfernter Abos liegen. Für die Übergabe eine einzelne lokale `id` aus
der aktuellen Aboliste wählen. Nur eine neutrale interne Kennung verwenden.
Die Kennung steht beim Aufruf in der Befehlszeile.

```bash
# Aus monitor/ mit der lokalen ID des Auftrags ausführen.
python3 -B generate_report.py --datenordner "$HOME/privat/monitor-stripe" --stripe uebergabe --auftrag beispiel-kanzlei
```

Der Aufruf prüft Monat, Firmenprofil und Abo-Zuordnung. Die HTML-Datei
muss bytegenau zum Bericht aus der gespeicherten Messung passen. Der
Generator prüft die lokalen Zuordnungen auf Eindeutigkeit und fragt für
den gewählten Auftrag Checkout und Abo erneut lesend bei Stripe ab.
Er ruft kein Modell auf und ändert weder Verlauf noch Originalbericht.

Nur bei Erfolg gibt er den relativen Pfad zu einer einzelnen Prüfkopie
unter `uebergabe-…/bericht-YYYYMM.html` im privaten Datenordner aus.
Jeder erfolgreiche Aufruf erzeugt einen eigenen Ordner. Ausschliesslich
die im aktuellen Lauf ausgewiesene Kopie prüfen. Frühere Kopien bleiben
erhalten und belegen keine aktuelle Berechtigung. Die Datei enthält
Firmenangaben. Sie bleibt privat. Umfang, Lücken, Empfänger und
geschützten Zustellweg vor einer getrennten Freigabe kontrollieren.
Der Befehl verschickt nichts und erzeugt keinen öffentlichen Link.

Bei fehlender oder abweichender Datei zuerst die Zuordnung klären.
Mit `--stripe berichte` lässt sich der Bericht aus einer passenden
Monatsmessung wiederherstellen. Bei fehlenden Messungen können dabei
Kosten entstehen, auch für andere Aufträge der Liste. Anschliessend
die Einzelübergabe erneut ausführen.

## Was beim nächsten Start passiert

- Der Generator speichert je Abo das letzte bekannte Ergebnis mit Monat
  und Vergleich vor der HTML-Ausgabe. Aus dieser Messung baut er im selben
  Kalendermonat auch eine fehlende Datei ohne neue Anbieteranfrage.
  Ein Abbruch vor dem Speichern kann eine erneute Anfrage erfordern.
- Bei Konflikten die Zuordnung und den vorhandenen Bericht prüfen. Ein
  Bericht ohne passenden Prüfstand darf nicht still überschrieben werden.
  Fehlt im alten Verlauf der Monat, entfällt der zeitliche Vergleich.
  Für den Vergleich müssen Profil, Anbieter und Prüfumfang übereinstimmen.
  Bei erkennbar unvollständigen Messungen entfällt der Vergleich.
- Nennt ein Anbieter die Firma und bricht die nächste Anfrage ab, bleibt
  der Treffer erhalten. Der Bericht zeigt je Anbieter, wie viele Fragen
  beantwortet wurden und in wie vielen Antworten die Firma vorkam.
  Beim erneuten Start im selben Monat bleibt die Lücke sichtbar. Die
  gespeicherte Messung erspart weitere Modellanfragen. Der Stripe-Modus
  prüft die Berechtigung bei jedem Start erneut.
- Ohne Treffer liefern nur vollständige Antworten aller angefragten
  Anbieter ein negatives Ergebnis. Bei einer Lücke bleibt der Status
  unbekannt und der letzte bekannte Stand erhalten. Ein erneuter Start
  kann dann wieder kostenpflichtige Anfragen auslösen.
- `live_check.py` nutzt je nach Einrichtung Perplexity, OpenAI oder Gemini
  mit höchstens fünf Fragen je Anbieter. Ohne diese Zugänge kann ein
  Anthropic-Schlüssel eine Stellvertreterprüfung ermöglichen. Ohne Zugänge
  bleiben Fragevorlagen und Prüfpunkte für die Website. API-Antworten
  können von den Antworten der Weboberflächen abweichen.
