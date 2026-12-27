#!/bin/bash
# Selbsttest für automation/shopify_schranke.sh (19.10.2026): voll → Exit 75 und der Befehl läuft NICHT; frei → Befehl läuft, Exit 0.
# Mit eigenem SCHRANKE_NAME, berührt die echten Plätze nicht.  bash automation/shopify_schranke_test.sh
cd "$(dirname "$0")/.." || exit 1
N=0; F=0
chk() { N=$((N+1)); if [ "$2" != "$3" ]; then F=$((F+1)); echo "FAIL $1: erwartet «$3» bekommen «$2»"; fi; }
export SCHRANKE_NAME=schranke_selbsttest SCHRANKE_PLAETZE=2 SCHRANKE_WARTE=2
rm -f /tmp/schranke_selbsttest_*.lock /tmp/_schr_test_lief
# frei: läuft, Exit 0
bash automation/shopify_schranke.sh touch /tmp/_schr_test_lief; rc=$?
chk "frei: Exit" "$rc" 0; chk "frei: Befehl lief" "$([ -e /tmp/_schr_test_lief ] && echo ja || echo nein)" ja
rm -f /tmp/_schr_test_lief
# beide Plätze belegt: Exit 75, Befehl lief nicht
( exec 21>/tmp/schranke_selbsttest_1.lock; flock -n 21; sleep 12 ) & p1=$!
( exec 22>/tmp/schranke_selbsttest_2.lock; flock -n 22; sleep 12 ) & p2=$!
sleep 1
out=$(bash automation/shopify_schranke.sh touch /tmp/_schr_test_lief 2>&1); rc=$?
chk "voll: Exit 75" "$rc" 75; chk "voll: Befehl lief nicht" "$([ -e /tmp/_schr_test_lief ] && echo ja || echo nein)" nein
chk "voll: Meldung" "$(printf %s "$out" | grep -c 'Schranke 45 min voll')" 1
# Aufrufer hält die Text-Sperre (fd 8): kein Warten, Exit 75
out=$( exec 8>/tmp/_schr_test_txt; bash automation/shopify_schranke.sh touch /tmp/_schr_test_lief 2>&1 ); rc=$?
chk "fd 8: Exit 75" "$rc" 75; chk "fd 8: Meldung" "$(printf %s "$out" | grep -c 'Text-Sperre')" 1
# Wrapper-Muster des Aufsehers: «&& echo FERTIG» darf bei voller Schranke NICHT schreiben
f=$(bash automation/shopify_schranke.sh touch /tmp/_schr_test_lief >/dev/null 2>&1 && echo FERTIG)
chk "Wrapper: kein FERTIG bei voller Schranke" "$f" ""
kill $p1 $p2 2>/dev/null; wait $p1 $p2 2>/dev/null
# 27.12.2026 (GEMESSEN: 31–34 Waechter warteten auf Platz 1, Platz 2 war frei): wird irgendein Platz frei, rueckt der naechste nach
export SCHRANKE_TAKT=0.2 SCHRANKE_WARTE=6
( exec 21>/tmp/schranke_selbsttest_1.lock; flock -n 21; exec sleep 10 ) & p1=$!
( exec 22>/tmp/schranke_selbsttest_2.lock; flock -n 22; exec sleep 1 ) & p2=$!
sleep 0.3
rm -f /tmp/_schr_test_lief; bash automation/shopify_schranke.sh touch /tmp/_schr_test_lief >/dev/null 2>&1; rc=$?
chk "Platz 2 wird frei, Platz 1 bleibt belegt: laeuft" "$rc$([ -e /tmp/_schr_test_lief ] && echo ja)" 0ja
# drei Wartende hinter EINEM kreisenden Platz: alle kommen dran, nie zwei zugleich, die Reihe ist waehrend des Befehls frei
SP=/tmp/_schr_test_spur; : > "$SP"
for i in 1 2 3; do bash automation/shopify_schranke.sh bash -c "echo an >> $SP; [ -e /proc/\$\$/fd/20 ] && echo erbt-reihe >> $SP; [ -e /proc/\$\$/fd/21 ] && echo erbt-fremden-platz >> $SP; sleep 0.5; echo aus >> $SP" >/dev/null 2>&1 & done
sleep 4
chk "drei Wartende laufen alle, nacheinander" "$(tr '\n' ' ' < "$SP")" "an aus an aus an aus "
# ein getoeteter Wartender blockiert die Reihe nicht
( exec 22>/tmp/schranke_selbsttest_2.lock; flock -n 22; exec sleep 2 ) & p2=$!
sleep 0.2; bash automation/shopify_schranke.sh true >/dev/null 2>&1 & w=$!
sleep 0.7; kill -9 $w; wait $w 2>/dev/null
rm -f /tmp/_schr_test_lief; bash automation/shopify_schranke.sh touch /tmp/_schr_test_lief >/dev/null 2>&1
chk "getoeteter Wartender: der naechste kommt dran" "$([ -e /tmp/_schr_test_lief ] && echo ja)" ja
# die Frist gilt auch fuer den Vordersten: beide belegt -> Exit 75 nach ~SCHRANKE_WARTE
( exec 22>/tmp/schranke_selbsttest_2.lock; flock -n 22; exec sleep 8 ) & p2=$!
sleep 0.2; t0=$(date +%s); SCHRANKE_WARTE=2 bash automation/shopify_schranke.sh true >/dev/null 2>&1; rc=$?; d=$(( $(date +%s) - t0 ))
chk "Frist des Vordersten: Exit 75 nach 2-4 s" "$rc $([ $d -ge 2 ] && [ $d -le 4 ] && echo ok)" "75 ok"
kill $p1 $p2 2>/dev/null; wait 2>/dev/null
# drei Plaetze: die Reihen-Sperre darf keinen Platz-Deskriptor ueberschreiben — alle drei belegt -> der vierte laeuft NICHT
for i in 1 2 3; do ( exec 9>/tmp/schranke_selbsttest_$i.lock; flock -n 9; exec sleep 6 ) & done
sleep 0.3; rm -f /tmp/_schr_test_lief; SCHRANKE_PLAETZE=3 SCHRANKE_WARTE=1 bash automation/shopify_schranke.sh touch /tmp/_schr_test_lief >/dev/null 2>&1; rc=$?
chk "drei Plaetze belegt: Exit 75, laeuft nicht" "$rc$([ -e /tmp/_schr_test_lief ] && echo ja)" 75
wait 2>/dev/null
rm -f "$SP"
rm -f /tmp/schranke_selbsttest_*.lock /tmp/_schr_test_lief /tmp/_schr_test_txt
echo "shopify_schranke Selbsttest: $((N-F))/$N"
[ "$F" -eq 0 ]
