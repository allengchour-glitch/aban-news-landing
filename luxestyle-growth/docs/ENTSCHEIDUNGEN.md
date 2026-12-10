# Entscheidungen

## M1

Das Teilprojekt läuft separat von den produktiven Node-Werkzeugen. Der Python-Client übernimmt deren Regeln für GraphQL-Kosten und liefert Bulk-Zeilen fortlaufend. Die Kommandozeile nutzt standardmässig einen simulierten Shopify-Transport.

## M2

Die lokale Datenbank und das Archiv liegen im gewählten Arbeitsordner unter `.luxestyle-growth/`. Der Zustand einer neuen Datei wird beim Undo durch Archivieren wiederhergestellt. Bei zwischenzeitlichen Änderungen stoppt der Rückweg vor dem Überschreiben.

## M3

Die Angebotsanalyse liefert eine gemeinsame, deterministische Fokusauswahl. Der Bericht ist ein einzelnes Schreibziel. Das Lesen vieler Eingabedatensätze verbraucht das Schreiblimit nicht. Folgekanäle zählen erzeugte Inhalte oder exportierte Produkte.

## M4

Redaktionelle Vorlagen liegen im Python-Paket, damit installierte Wheels sie auch ausserhalb eines Git-Checkouts finden. Der Verweis `templates/` im Projekt führt zur selben Quelle. Fehlende Pflichtvariablen brechen das Rendering ab. HTML-Inhalte werden vor der Ausgabe maskiert.
