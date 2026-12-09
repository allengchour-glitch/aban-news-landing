#!/usr/bin/env bash
# uw_fortsetzen_test.sh — Gegenprobe zur Aufseher-Funktion uw_fortsetzen (09.12.2026).
#   bash automation/uw_fortsetzen_test.sh [pfad/zu/fixer_keepalive.sh]     → Exit = Zahl der Fehlschläge
# Anlass: Der Waffen-Voll-Lauf vom 08.12. 21:10 UTC starb im Container-Neustart, der Aufseher setzte ihn NICHT fort, weil der Wächter vorab
# «FERTIG: 0 aus dem Google-Kanal …» (Zubehör-Teil) druckt und das Tor jede Zeile ^FERTIG als «Lauf beendet» las. Beendet heisst nur die
# Schlusszeile «FERTIG waffen-guard <modus>» des Aufruf-Blocks. Die Funktionen werden aus der Datei geschnitten (nichts Echtes wird berührt).
set -u
SRC="${1:-$(dirname "$0")/fixer_keepalive.sh}"
T=$(mktemp -d); trap 'rm -rf "$T"; rm -f /tmp/_fortgesetzt_uwtest$$_*' EXIT
for f in letzter_lauf uw_fortsetzen; do
  awk -v f="$f" '$0 ~ "^" f "\\(\\) \\{" {p=1} p{print} p && /^\}/ {p=0}' "$SRC"
done > "$T/fn.sh"
grep -q "^uw_fortsetzen()" "$T/fn.sh" || { echo "FEHLT: uw_fortsetzen in $SRC"; exit 99; }
. "$T/fn.sh"
FAIL=0
fall() {   # fall NAME ERWARTET(0=setzt fort,1=nicht) LOGTEXT [ohne-ckpt]
  local name="$1" erw="$2" text="$3" ohne="${4:-}"
  local log="$T/uwtest$$_$name.log" ck="$T/ckpt_$name.json"
  printf '%s\n' "$text" > "$log"; touch -d '3 days ago' "$log"
  [ -n "$ohne" ] || echo '{"seite":50}' > "$ck"
  UW_CKPT="$ck" uw_fortsetzen "$log" >/dev/null; local rc=$?
  if [ "$rc" = "$erw" ]; then echo "OK    $name (rc=$rc)"; else echo "FEHL  $name: erwartet $erw, bekam $rc"; FAIL=$((FAIL+1)); fi
}
BASIS="START 2026-12-08T21:10:43Z waffen-guard voll
Zu ändern: 0 von 19 (der Rest wurde bereits am 12.08. aus dem Kanal genommen)
FERTIG: 0 aus dem Google-Kanal · 0 auf DRAFT (nach Schweizer Recht verbotene Ware)
  … Seite 50 · bis Produkt-ID 15448946147713 · 56 s in diesem Start"
fall A_gestorben_mit_Vorab_FERTIG 0 "$BASIS"
fall B_wirklich_fertig 1 "$BASIS
FERTIG waffen-guard voll"
fall C_ohne_Zwischenstand 1 "$BASIS" ohne
fall D_PAUSE_beendet 1 "$BASIS
PAUSE: Shopify nicht erreichbar"
echo "Fehlschläge: $FAIL"; exit $FAIL
