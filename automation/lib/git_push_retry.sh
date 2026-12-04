#!/usr/bin/env bash
# Push mit Wiederholung: bei Ablehnung (anderer Lauf war schneller) neu aufsetzen und noch einmal pushen.
# Aufruf: bash automation/lib/git_push_retry.sh [Versuche] [Pause-Sekunden]   (Vorgabe 5 und 3)
# Exit 0 = gepusht, 1 = nach allen Versuchen nicht. Bricht nie still ab: der Aufrufer sieht den Exit-Code.
set -u
VERSUCHE="${1:-5}"; PAUSE="${2:-3}"
for ((i = 1; i <= VERSUCHE; i++)); do
  if git push; then exit 0; fi
  git pull --rebase --autostash origin main || true
  sleep "$PAUSE"
done
echo "::error::git push nach ${VERSUCHE} Versuchen nicht möglich" >&2
exit 1
