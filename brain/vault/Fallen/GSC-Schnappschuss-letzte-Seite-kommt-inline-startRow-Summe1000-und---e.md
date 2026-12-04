---
tags: [falle, teuer-gelernt]
quelle: Verbesserungsrunde 04.12.2026 12:25 UTC
gelernt: 2026-12-04
---
# GSC-Schnappschuss: letzte Seite kommt inline, startRow Summe−1000 und --ende

Der Harness legt nur grosse Antworten als Datei ab: die letzte, kleine Seite der Search-Console-Abfrage (122 von 3122 Zeilen) kam inline und liess sich tools/gsc_schnappschuss.py nicht übergeben. Der Konnektor meldet hasMore=true schon bei rowCount == rowLimit. Rezept: dieselbe Abfrage ab startRow = Summe − 1000 wiederholen (gross, also Datei), die Dateien mit datei@startRow übergeben (Überlappung wird abgeschnitten, nichts doppelt gezählt) und --ende=<Summe> nennen: python3 tools/gsc_schnappschuss.py a b c d@2122 --ende=3122. Selbsttest 16, 9 von 9 Mutanten erkannt.

Verwandt: [[Hypothese-mit-Datum]]
