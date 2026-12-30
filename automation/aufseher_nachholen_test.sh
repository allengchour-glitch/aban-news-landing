#!/usr/bin/env bash
# aufseher_nachholen_test.sh — prüft die Nachhol-Regeln des Aufsehers an echten Protokollformen (30.12.2026).
# Lädt letzter_lauf, absturz_vor_fertig und absturz_nachholen aus fixer_keepalive.sh, startet nichts.
set -u
Q="$(cd "$(dirname "$0")" && pwd)/fixer_keepalive.sh"
eval "$(awk '/^(letzter_lauf|absturz_vor_fertig|absturz_nachholen)\(\) \{/{an=1} an{print} an&&/^\}/{an=0}' "${1:-$Q}")"
D=$(mktemp -d); n=0; schlecht=0
fall() { # NAME SOLL(0 = nachholen, 1 = ruhen) TEXT
  n=$((n+1)); local l="$D/aufsehertest_$$_$n.log"; printf '%b' "$3" > "$l"; touch -d '2 hours ago' "$l"
  absturz_nachholen "$l" >/dev/null 2>&1; local ist=$?
  if [ "$ist" = "$2" ]; then echo "  ok    $1"; else echo "  FEHL  $1 (soll $2, ist $ist)"; schlecht=1; fi
  rm -f "/tmp/_nachgeholt_aufsehertest_$$_$n"_*
}
TB='Traceback (most recent call last):\n  File "x.py", line 3, in <module>\n    lauf()\nRuntimeError: dauerhaft gedrosselt\n'
fall "Absturz mit Exit 1, der «Befund» heisst"       0 "START 2026-12-30T10:30:20Z k\n${TB}FERTIG kassen-sentinel (Exit 1)\n"
fall "Absturz, danach unbedingtes FERTIG"            0 "START a\n${TB}FERTIG 2026-12-30T10:39:00Z\n"
fall "Absturz, eine Zusatzzeile, dann FERTIG"        0 "START a\n${TB}(12 s)\nFERTIG a\n"
fall "Absturz ohne FERTIG (alte Regel)"              0 "START a\n${TB}"
fall "echter Befund ohne Absturz"                    1 "START a\nKASSEN-SENTINEL: 1 Sorte ohne Tarif\nFERTIG k (Exit 1)\n"
fall "abgefangener Traceback mitten im Lauf"         1 "START a\n${TB}weiter mit Artikel 2\nweiter mit Artikel 3\n3 geschrieben\nFERTIG a\n"
fall "gestern abgestürzt, heute sauber"              1 "START a\n${TB}FERTIG a\nSTART b\nalles gut\nFERTIG b\n"
fall "im selben Lauf wiederholt und sauber beendet"  1 "START a\n${TB}FERTIG a\nzweiter Teil\nfertig gerechnet\nnoch eine Zeile\nFERTIG b\n"
fall "Wort Error im Bericht"                         1 "START a\nError-Seiten: 0\nFERTIG a\n"
rm -rf "$D"; [ $schlecht = 0 ] && echo "NACHHOLEN-TEST: $n/$n" || { echo "NACHHOLEN-TEST: ROT"; exit 1; }
