#!/bin/bash
# such_boost_messen_lauf.sh — Messschritt der Such-Boosts (Enter-Suche je Familie → dropship/SUCH-BOOSTS.md), 01.12.2026.
# Eigener Schritt statt «sleep 3600» im Tageslauf (siehe such_boost_lauf.sh): der Aufseher startet ihn, sobald der Tageslauf sauber
# FERTIG gemeldet hat und sein Log ≥ 70 min alt ist (der Such-Index zieht Boosts erst nach > 30 min nach, gemessen 12.10.2026).
# FERTIG nur bei Erfolg, sonst «ABBRUCH … Error» (→ absturz_nachholen, bis zu 3× je Tag).
cd "$(dirname "$0")/.." || exit 1
echo "START $(date -u +%FT%TZ) (Aufseher)"
timeout 900 python3 -u automation/such_boost.py --messen
rc=$?
if [ "$rc" -ne 0 ]; then
  echo "ABBRUCH rc=$rc (Error: Messung nicht abgeschlossen)"
  exit "$rc"
fi
echo "FERTIG $(date -u +%FT%TZ)"
