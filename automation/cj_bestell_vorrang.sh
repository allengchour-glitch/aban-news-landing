#!/bin/bash
# cj_bestell_vorrang.sh — hält die CJ-Punkte-Verbraucher kurz an (SIGSTOP), damit der Bestell-Automat Punkte bekommt.
#
# ANLASS (04.12.2026, Bestellung #1053, CHF 30.90, bezahlt 16:03 UTC): Der CJ-Punkte-Topf füllt sich nur mit ~1 Punkt/s (Tagesmenge 93'861
# / 86'400 s); GEMESSEN 16:14 UTC: Used today 157'430, Remaining 0. Grind-Runner, Kosten-Backfill, Kategorie-Füller, Lagerabgleich … ziehen jeden
# Punkt weg, sobald er nachfliesst. Der Bestell-Automat braucht für EINE Bestellung ~20 Punkte (product/query 10 + freightCalculate 10; createOrderV2
# kostet 0) und verlor das Rennen — die Variantensuche meldete «variantSku nicht gefunden» (Fehlalarm), der Lauf stand 20 Minuten, bis dieses Anhalten
# von Hand die Verbraucher 2 Minuten ruhen liess: danach war LX1053 in einem Lauf angelegt. Ohne Eingriff hätte die Bestellung bis zum Reset (00:00 UTC) gewartet.
#
#   bash automation/cj_bestell_vorrang.sh [Sekunden]    Verbraucher anhalten; automatischer Wiederanlauf nach Sekunden (Vorgabe 200, höchstens 400)
#   bash automation/cj_bestell_vorrang.sh --weiter      Verbraucher sofort wieder freigeben (liest /tmp/cj_bestell_vorrang.pids)
#   bash automation/cj_bestell_vorrang.sh --liste       zeigt nur, welche Prozesse betroffen wären
#   bash automation/cj_bestell_vorrang.sh --selbsttest  prüft Auswahl, Anhalten, Wiederanlauf und die Stundengrenze mit Attrappen
#
# Regeln: (1) Der Wächter für den Wiederanlauf wird GESTARTET, BEVOR etwas angehalten wird — ein Absturz hier lässt nichts eingefroren.
# (2) Höchstens 3 Anhalte-Läufe je Stunde (Datei /tmp/cj_bestell_vorrang.log), sonst Exit 3: Bleibt der Topf trotzdem leer, ist es ein anderes Problem,
# und der Grind soll nicht dauerhaft stehen. (3) Betroffen sind nur die unten genannten Skripte, erkannt am BASISNAMEN eines der ersten sechs Argumente —
# nie am ganzen Kommandotext (sonst träfe es die eigene Shell, die den Namen nur im Befehl trägt). Nie angehalten werden: Bestell-Runner/-Engine, Zahlungs-,
# Dispute-, Tracking-Wächter (kosten 0 Punkte), cj_takt.
# Anhalten ist kein Beenden: Zustand, Ledger und offene Verbindungen bleiben; nach dem Wiederanlauf macht jeder Prozess dort weiter (SIGCONT).
set -u
MUSTER="${CJ_VORRANG_MUSTER:-^(cj_queue_runner|cj_runner_template|cj_lager_abgleich|cj_varianten_wache|cj_versand_ch_sichtbar|cj_versand_ch_guard|cj_versand_ch_revive|cj_kosten_backfill|cj_category_fill|cj_sku_import|cj_video_index|cj_perpetual|cj_trending_import|cj_reviews_import|cj_bild_backfill|cj_variantenbild|cj_ausgelistet_sichtbar|auswahl_nachruesten|bewertungen_quote_probe)$}"
PIDDATEI="${CJ_VORRANG_PIDS:-/tmp/cj_bestell_vorrang.pids}"
LOG="${CJ_VORRANG_LOG:-/tmp/cj_bestell_vorrang.log}"
MAX_JE_STUNDE=3

liste() {
  ps -eo pid=,args= | awk -v pat="$MUSTER" -v self="$$" -v eltern="$PPID" '
    { pid = $1; if (pid == self || pid == eltern) next
      for (i = 1; i <= 6 && i <= NF; i++) { n = $i; sub(/.*\//, "", n); sub(/\.(sh|py|mjs)$/, "", n)
        if (n ~ pat) { print pid; break } } }'
}

weiter() {
  [ -f "$PIDDATEI" ] || { echo "VORRANG: nichts angehalten (keine $PIDDATEI)"; return 0; }
  n=0; for p in $(cat "$PIDDATEI"); do kill -CONT "$p" 2>/dev/null && n=$((n + 1)); done
  rm -f "$PIDDATEI"
  echo "VORRANG: $n Prozesse wieder freigegeben ($(date -u +%H:%M:%S) UTC)"
}

selbsttest() {
  T=$(mktemp -d); fehler=0
  export CJ_VORRANG_MUSTER='^(vorrangtest_[a-z]+)$' CJ_VORRANG_PIDS="$T/pids" CJ_VORRANG_LOG="$T/log"
  ( exec -a vorrangtest_a.sh sleep 90 ) & A=$!
  ( exec -a vorrangtest_b.sh sleep 90 ) & B=$!
  ( exec -a unbeteiligt.sh sleep 90 ) & C=$!
  sleep 0.5
  pr() { ps -o stat= -p "$1" 2>/dev/null | tr -d ' ' | cut -c1; }
  ok() { if [ "$1" = "$2" ]; then echo "  OK   $3"; else echo "  FEHL $3 (ist «$1», soll «$2»)"; fehler=$((fehler + 1)); fi; }
  L=$(bash "$0" --liste | tr '\n' ' ')
  ok "$( [[ " $L " == *" $A "* && " $L " == *" $B "* && " $L " != *" $C "* ]] && echo ja || echo nein)" ja "Auswahl: beide Attrappen, nicht der Unbeteiligte"
  bash "$0" 4 > "$T/aus1" 2>&1; rc=$?
  ok "$rc" 0 "Anhalten endet mit Exit 0"
  ok "$(pr $A)" T "Attrappe A angehalten"; ok "$(pr $B)" T "Attrappe B angehalten"; ok "$(pr $C)" S "Unbeteiligter läuft weiter"
  sleep 6
  ok "$(pr $A)" S "Wächter hat A nach 4 s wieder freigegeben"; ok "$(pr $B)" S "Wächter hat B wieder freigegeben"
  bash "$0" 300 > /dev/null 2>&1; ok "$(pr $A)" T "zweiter Lauf hält wieder an"
  bash "$0" --weiter > "$T/aus2" 2>&1; ok "$(pr $A)" S "--weiter gibt sofort frei"; ok "$( [ -f "$T/pids" ] && echo da || echo weg)" weg "PID-Datei aufgeräumt"
  bash "$0" 300 > /dev/null 2>&1; bash "$0" --weiter > /dev/null 2>&1
  bash "$0" 300 > "$T/aus3" 2>&1; rc=$?
  ok "$rc" 3 "vierter Lauf in einer Stunde wird abgelehnt (Exit 3)"
  ok "$(pr $A)" S "abgelehnter Lauf hält nichts an"
  kill "$A" "$B" "$C" 2>/dev/null; wait 2>/dev/null; rm -rf "$T"
  echo "SELBSTTEST $( [ "$fehler" = 0 ] && echo OK || echo "FEHLER ($fehler)")"; return "$fehler"
}

case "${1:-}" in
  --liste) liste; exit 0 ;;
  --weiter) weiter; exit 0 ;;
  --selbsttest) selbsttest; exit $? ;;
esac

SEK="${1:-200}"; case "$SEK" in ''|*[!0-9]*) SEK=200;; esac
[ "$SEK" -gt 400 ] && SEK=400; [ "$SEK" -lt 5 ] && SEK=5
JETZT=$(date +%s)
N=$( [ -f "$LOG" ] && awk -v t="$JETZT" '$1 > t - 3600' "$LOG" | wc -l || echo 0 )
if [ "$N" -ge "$MAX_JE_STUNDE" ]; then
  echo "VORRANG: abgelehnt — schon $N Anhalte-Läufe in der letzten Stunde (Grenze $MAX_JE_STUNDE); bleibt der Topf leer, liegt es an etwas anderem"
  exit 3
fi
PIDS=$(liste | tr '\n' ' ')
if [ -z "${PIDS// /}" ]; then echo "VORRANG: kein Verbraucher läuft — nichts anzuhalten"; exit 0; fi
echo "$JETZT" >> "$LOG"
# Wächter ZUERST (Regel 1): gibt nach SEK Sekunden frei, auch wenn dieses Skript nicht mehr lebt.
( setsid bash -c "sleep $SEK; for p in $PIDS; do kill -CONT \$p 2>/dev/null; done; rm -f '$PIDDATEI'" > /dev/null 2>&1 & )
echo "$PIDS" > "$PIDDATEI"
n=0; for p in $PIDS; do kill -STOP "$p" 2>/dev/null && n=$((n + 1)); done
echo "VORRANG: $n CJ-Punkte-Verbraucher angehalten für $SEK s ($(date -u +%H:%M:%S) UTC) — Wiederanlauf automatisch oder mit --weiter"
exit 0
