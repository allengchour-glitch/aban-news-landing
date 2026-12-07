---
tags: [falle, teuer-gelernt]
quelle: Routine-Runde 07.12.2026 00:25 UTC, GEDAECHTNIS-JOURNAL.md 07.12. 🧯
gelernt: 2026-12-07
---
# Erfundener Schalter startet ein Schreib-Skript scharf

07.12.2026: python3 automation/google_behalten.py --ampel und --help liefen den vollen Tageslauf (Schalter sind Umgebungsvariablen, Standard scharf; 138 von 675 Skripten mit __main__ in automation/ sind solche Schreiber, nur 9 pruefen Argumente). Regel: beim Erkunden DRY=1 voranstellen, nie einen Schalter vermuten; Kopf lesen (head -60). Das Skript lehnt fremde Argumente jetzt mit Exit 2 ab. Ein Test fuer ein Schreib-Skript darf auch im Fehlerfall nie scharf laufen (DRY=1 plus Wegwerf-Dateien fuer Bericht und Stand) - die Mutationsprobe der ersten Test-Fassung startete den echten Lauf.

Verwandt: [[Hypothese-mit-Datum]]
