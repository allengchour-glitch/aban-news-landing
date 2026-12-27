#!/bin/bash
# Schranke: hoechstens ZWEI Shopify-Waechter zugleich (21.09.2026, gemessen 09:44: drei
# Reiniger hielten den Eimer bei 15/2000, ein vierter starb mit «12x gedrosselt»).
# Aufruf:  bash automation/shopify_schranke.sh <befehl …>
# Nimmt Platz 1 oder 2 (flock ohne Warten); ist keiner frei, stellt er sich in die Reihe
# und nimmt den ERSTEN frei werdenden Platz. Der Platz haengt am Datei-Deskriptor und wird per `exec` an den Befehl
# VERERBT — der Kernel gibt ihn beim Prozessende frei, keine PID-Datei, keine Ruine.
#
# ⚠️ WARUM EINE EIGENE DATEI (teuer gelernt 21.09.2026, 10:11–16:20): dieselbe Logik stand
# sechs Stunden lang INLINE in zwei `bash -c "…"`-Strings des Aufsehers. Die inneren
# Anfuehrungszeichen um `exec $((6+_s))>…` schlossen den aeusseren String; `$_s` und
# `$((6+_s))` wurden von der AEUSSEREN Shell expandiert (leer bzw. 6), und der Rest der
# Zeile wurde als Dateiname ausgefuehrt: «line 412: /tmp/shopify_slot_.lock; flock …:
# No such file or directory». Folge: KEINER der 49 Tages-Waechter und keiner der 13
# Reiniger startete — 89 Fehlermeldungen im Aufseher-Log, die niemand las, waehrend die
# Sandbox-Probe des Bausteins (3 Prozesse / 2 Plaetze) gruen war. Ein Test des Bausteins
# ist kein Test des Einbaus. Eine Datei hat keine Quoting-Ebenen.
# Deskriptoren 21/22 — NICHT 7/8: die vier Produkttext-Werkzeuge halten ihr gemeinsames
# Schloss auf Deskriptor 8 (TXTLOCK im Aufseher), und `exec 8>` haette es hier stillschweigend
# ersetzt = freigegeben (gemessen 21.09. beim Nachlesen, nicht im Betrieb).
# Zwei Reihen (21.09., 16:40 gemessen): mit EINER Reihe hielten zwei Katalog-Scanner
# (textbild_fix, cj_verfuegbarkeit, je 20–40 min) beide Plaetze, und 25 leichte
# Tages-Waechter warteten dahinter — bei stuendlichem Container-Neustart waeren sie nie
# drangekommen. Darum: SCHRANKE_NAME=reiniger_slot SCHRANKE_PLAETZE=1 fuer die schweren
# Reiniger (EIN Scanner zugleich, ~100 Punkte/s = Nachlauf des Eimers), Standard
# shopify_slot mit 2 Plaetzen fuer die Tages-Waechter. Hoechstens drei Prozesse am Eimer.
_NAME="${SCHRANKE_NAME:-shopify_slot}"; _N="${SCHRANKE_PLAETZE:-2}"
for _s in $(seq 1 "$_N"); do
  eval "exec $((20+_s))>/tmp/${_NAME}_${_s}.lock"
  if flock -n $((20+_s)); then _SLOT=$_s; break; fi
done
if [ -z "${_SLOT:-}" ]; then
  # Warten OHNE Frist: 25 Waechter standen um 16:22 in der Reihe, ein 15-min-Timeout haette
  # die meisten mit exit 0 entlassen und der Aufseher haette sie zwei Minuten spaeter erneut
  # gestartet (Zaehler-/Anspruchs-Rauschen). Ein Wartender haelt nichts; die Reihe rueckt
  # nach, sobald ein Platz frei wird; der stuendliche Container-Neustart ist die Obergrenze.
  # ⚠️ DEADLOCK 23.09.2026 (gemessen 19:40–20:10): «Ein Wartender haelt nichts» stimmt NICHT, wenn der Aufrufer die
  # Produkttext-Sperre (Deskriptor 8, TXTLOCK des Aufsehers) schon genommen hat. liechtenstein_raus hielt fd 8 und
  # wartete hier auf einen Platz; produkttexte_du_form hielt Platz 1 und wartete je Produkt auf fd 8 → beide standen,
  # dahinter sechs Tages-Waechter bis zu 3 h. Und «der stuendliche Neustart ist die Obergrenze» galt an diesem Tag
  # nicht (Container 3 h durchgelaufen). Darum: (1) wer fd 8 haelt, wartet NIE auf einen Platz (naechster Aufseher-
  # Lauf versucht es wieder); (2) alle anderen warten hoechstens 45 Minuten.
  # ⚠️ 19.10.2026 (GEMESSEN: /tmp/startseite_gewicht.log «START 20:12 / Schranke 45 min voll / FERTIG 20:57», dropship/_startseite_gewicht.tsv
  # letzte echte Zeile 14.10.): «exit 0» hiess für den Aufseher «sauber beendet» — der NACH-Wrapper (fixer_keepalive.sh, `… schranke.sh python3 X.py && echo FERTIG`)
  # schrieb FERTIG für einen Lauf, der NIE stattfand (10 von 12 Wächtern der NACH-Liste, 14 falsche FERTIG-Zeilen am 18.10. 20:56–20:59). Nicht gelaufen = Exit 75 (EX_TEMPFAIL).
  if [ -e "/proc/$$/fd/8" ]; then
    echo "$(date -u +%H:%M) Schranke voll, Aufrufer haelt die Text-Sperre — kein Warten (Deadlock-Schutz): $*"
    exit 75
  fi
  # ⚠️ 27.12.2026 (GEMESSEN 20:28 UTC): bis hier wartete JEDER nur auf Platz 1. shopify_slot_1 hielt ein 25-min-Lauf, dahinter 31–34
  # Waechter — shopify_slot_2 war die ganze Zeit FREI, der Shopify-Eimer voll (Median 1998 von 2000). Seit dem 24.12. erreichten taeglich
  # nur 22–32 statt 70 Waechter ihr FERTIG. Jetzt: die Wartenden stehen in EINER Reihe (Reihen-Sperre auf fd 20 — ausserhalb der Plaetze 21…, der Kernel weckt sie
  # nacheinander); wer vorne steht, versucht reihum ALLE Plaetze. Die Frist gilt fuer Reihe und Platz zusammen.
  _ENDE=$(( $(date +%s) + ${SCHRANKE_WARTE:-2700} ))
  exec 20>"/tmp/${_NAME}_reihe.lock"
  if flock -w "${SCHRANKE_WARTE:-2700}" 20; then
    while [ -z "${_SLOT:-}" ]; do
      for _s in $(seq 1 "$_N"); do
        if flock -n $((20+_s)); then _SLOT=$_s; break; fi
      done
      [ -n "${_SLOT:-}" ] || [ "$(date +%s)" -ge "$_ENDE" ] && break
      sleep "${SCHRANKE_TAKT:-2}" 20>&-   # sleep erbt die Reihe nicht: stirbt der Wartende, rueckt der naechste sofort nach
    done
  fi
  exec 20>&-   # Reihe frei fuer den naechsten; der Befehl selbst darf sie nicht erben
  if [ -z "${_SLOT:-}" ]; then
    echo "$(date -u +%H:%M) Schranke 45 min voll — naechster Lauf: $*"
    exit 75
  fi
fi
# Nur den EIGENEN Platz vererben: die beim Suchen geoeffneten Deskriptoren der anderen Plaetze schliessen.
for _s in $(seq 1 "$_N"); do [ "$_s" = "$_SLOT" ] || eval "exec $((20+_s))>&-"; done
exec "$@"
