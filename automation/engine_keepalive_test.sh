#!/bin/bash
# Nur den Start bis zum ersten Verzeichniswechsel prüfen. Keine Motoren oder Netzaufrufe.
set -eu
skript="$(dirname "${BASH_SOURCE[0]}")/engine_keepalive.sh"
grep -q '^cd /home/user/aban-news-landing ' "$skript"

probe() (
  # Die Prozessliste enthält zwei CJ-Wrapper, einen Aufseher samt Fork und einen Fremdprozess.
  ps() {
    case "$1:$2" in
      -eo:args)
        printf '%s\n' 'bash /tmp/cj_runner_template.sh cj_runner2' \
          'bash /tmp/cj_runner_template.sh cj_runner3' 'python3 cj_runner.py' ;;
      -eo:pid,sid,etimes,args)
        printf '%s\n' '20 20 90 bash automation/fixer_keepalive.sh' \
          '21 20 2 bash automation/fixer_keepalive.sh' ;;
      *) return 1 ;;
    esac
  }
  case "$1" in
    leer) ps() { printf '%s\n' '1 1 20 init'; } ;;
    fehler) ps() { return 1; } ;;
  esac
  EK_SPERRE=1   # die Lauf-Sperre prüft der Teil unten
  # Am ersten Vorbereitungsschritt abbrechen, wie bei einem Zeitlimit.
  cd() { echo "Abbruch"; exit 124; }
  source <(sed -n '1,/^cd \/home\/user\/aban-news-landing /p' "$skript")
)

pruefe() {
  local ausgabe status=0
  ausgabe=$(probe "$1") || status=$?
  if [ "$status" -ne 124 ] || [ "$ausgabe" != "$2"$'\nAbbruch' ]; then
    printf 'FEHLER %s (Exit %s) erste Ausgabe %s\n' "$1" "$status" "$ausgabe" >&2
    exit 1
  fi
}

pruefe aktiv 'STAND: 2 CJ-Runner, Aufseher=1'
pruefe leer 'STAND: 0 CJ-Runner, Aufseher=0'
pruefe fehler 'STAND: unklar (Prozessliste nicht lesbar)'
echo 'SELBSTTEST Keepalive-Start 3/3 ok'

# 22.12.2026: Lauf-Sperre — zweiter Start wartet kurz, startet dann nichts; hängender Halter und freie Sperre lassen durch; kein Kind erbt sie.
export EK_WARTEN=1; EK_SPERRDATEI=$(mktemp); export EK_SPERRDATEI
trap 'rm -f "$EK_SPERRDATEI"' EXIT
soll() { if ! grep -q "$2" <<<"$3" || { [ -n "${4:-}" ] && grep -q "$4" <<<"$3"; }; then echo "FEHLER Sperre: $1: $3" >&2; exit 1; fi; }
EK_TEST=6 bash "$skript" >/dev/null & halter=$!
sleep 1
soll 'zweiter Start' 'läuft schon' "$(EK_TEST=1 bash "$skript")" 'TEST: gestartet'
soll 'Halter hängt' 'TEST: gestartet' "$(EK_HAENGT=1 EK_TEST=1 bash "$skript")"
wait "$halter"
soll 'Sperre frei' 'TEST: gestartet' "$(EK_TEST=1 bash "$skript")"
flock -n "$EK_SPERRDATEI" true || { echo 'FEHLER Sperre bleibt nach dem Lauf' >&2; exit 1; }
echo 'SELBSTTEST Lauf-Sperre 4/4 ok'
