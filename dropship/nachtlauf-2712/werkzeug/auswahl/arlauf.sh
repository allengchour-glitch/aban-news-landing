#!/bin/bash
# Auswahl von Hand benannter Artikel nachziehen: arlauf.sh liste.csv <läufer> [LIVE]   (Trockenlauf ist Vorgabe; eigenes Ledger ar_ledger.txt)
cd /tmp/claude-0/s/427061884732/scratchpad/gmc; L=$1; N=$2
rm -f arteil_*; split -n l/$N -d "$L" arteil_
for t in arteil_??; do
  ( cd ../wtsg && HAND_DATEI=/tmp/claude-0/s/427061884732/scratchpad/gmc/hand_neu.json LEDGER=/tmp/claude-0/s/427061884732/scratchpad/gmc/ar_ledger.txt PLAN_DIR=/tmp/claude-0/s/427061884732/scratchpad/gmc/arplan LIMIT=200 LIVE=${3:-0} MAX_VARIANTEN=100 HANDLES_DATEI=/tmp/claude-0/s/427061884732/scratchpad/gmc/$t node automation/cj_varianten_nachziehen.mjs > ../gmc/$t.log 2>&1 ) &
done; wait; rm -f arteil_??; echo FERTIG
