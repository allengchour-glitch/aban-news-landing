#!/bin/bash
# such_boost_lauf.sh — Tageslauf der Such-Boosts für den Aufseher (fixer_keepalive.sh), 01.12.2026.
#
# ANLASS (gemessen 01.12.): der Aufseher rief den Lauf als Kette «Selbsttest && scharf && sleep 3600 && --messen; echo FERTIG» auf.
#  (1) `echo FERTIG` stand NACH dem Semikolon und kam auch, wenn der scharfe Lauf mit «Throttled» abbrach (27.11., 29.11., 01.12.:
#      je ~3 Minuten, Traceback, dann FERTIG) — absturz_nachholen() liest «FERTIG nach dem Fehler» als «sauber beendet» und holte nie nach.
#  (2) Die Messung hing an «sleep 3600» im selben Prozess; der Container startet ~stündlich neu, die Kette erreichte --messen nie
#      (dropship/SUCH-BOOSTS.md «Stand» 22.10., Ampel «Such-Boosts seit 40 T nicht gemessen»).
# JETZT: dieses Skript schreibt FERTIG nur bei Erfolg, sonst «ABBRUCH … Error» (der Aufseher holt dann bis zu 3× je Tag nach); die Messung ist
# ein eigener Schritt (such_boost_messen_lauf.sh), den der Aufseher erst ≥ 70 min nach einem sauberen Tageslauf startet.
# Aufruf: bash automation/such_boost_lauf.sh   (Ausgabe → /tmp/such_boost.log durch den Aufseher; eigener flock dort)
cd "$(dirname "$0")/.." || exit 1
echo "START $(date -u +%FT%TZ) (Aufseher)"
python3 -u automation/such_boost.py --selbsttest > /dev/null || { echo "ABBRUCH Selbsttest rot (Error: Kanarien zuerst reparieren)"; exit 1; }
SCHARF=1 timeout 1500 python3 -u automation/such_boost.py
rc=$?
if [ "$rc" -ne 0 ]; then
  echo "ABBRUCH rc=$rc (Error: Tageslauf nicht abgeschlossen — der Aufseher holt bis zu 3x je Tag nach)"
  exit "$rc"
fi
echo "FERTIG $(date -u +%FT%TZ)"
