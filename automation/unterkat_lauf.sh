#!/bin/bash
# unterkat_lauf.sh — Wochenmessung «Unterkategorien-Abdeckung» für den Aufseher (fixer_keepalive.sh), 01.12.2026.
#
# ANLASS (gemessen 01.12.): Ampel «UNTERKATEGORIEN: Messung seit 40 Tagen nicht erneuert». Der Aufseher startete die Messung ohne Marken
# (`nohup timeout 2400 python3 … &`), setzte den Anspruch VOR dem Start und kannte kein Nachholen: ein «dauerhaft gedrosselt» am 29.11.
# (Preislauf, Importer und Wächter halten den Eimer gemeinsam tief) kostete eine weitere Woche; vorher starben die ~12 Minuten im Container-Neustart.
# JETZT: START/FERTIG-Marken (FERTIG nur bei Erfolg, sonst «ABBRUCH … Error»), damit absturz_nachholen/still_gestorben bis zu 3×/Tag nachholen.
cd "$(dirname "$0")/.." || exit 1
echo "START $(date -u +%FT%TZ) (Aufseher)"
timeout 2400 python3 -u automation/unterkat_abdeckung.py
rc=$?
if [ "$rc" -ne 0 ]; then
  echo "ABBRUCH rc=$rc (Error: Messung nicht abgeschlossen — der Aufseher holt bis zu 3x je Tag nach)"
  exit "$rc"
fi
echo "FERTIG $(date -u +%FT%TZ)"
