#!/bin/bash
# test_token_muster_gate.sh — Gegenprobe + Mutationsprobe für token_staged_entfernen() in automation/lib/git_aufloesen.sh (08.12.2026).
# Kein Netz; schreibt nur in ein Temp-Repo. Die Attrappen werden zur Laufzeit aus Teilen gebaut, damit diese Datei selbst kein Token-Muster trägt
# (GitHub Push Protection würde sie sonst blocken — genau der Anlass dieses Tors).
# Aufruf: bash automation/test_token_muster_gate.sh      Exit 0 = alles grün, sonst 1
set -u
HIER="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
LIB="$HIER/lib/git_aufloesen.sh"
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
fehler=0
n=0

lauf() {   # $1 = Lib-Datei → «entfernte Dateien|verbleibend gestagt»
  local d
  d=$(mktemp -d -p "$T")
  (
    cd "$d" && git init -q . && git config user.email t@t && git config user.name t
    echo ok > sauber.txt
    printf 'x = "shp%s_%s"\n' at 0123456789abcdef0123456789abcdef > token.py            # Shopify-Muster, zusammenhängend (aus Teilen gebaut)
    printf 'k = "shp" "at_%s"\n' 0123456789abcdef0123456789abcdef > gesplittet.py        # gesplittet: trägt KEIN zusammenhängendes Muster
    printf 'g = "gsk_%s"\n' abcdefghijklmnopqrstuvwxyz0123 > groq.py                      # Groq-Muster
    printf 'd = "disk-%s"\n' abcdefghijklmnopqrstuvwxyz0123 > disk.py                     # «disk-…» ist KEIN sk--Schlüssel (Zeichen davor ist ein Buchstabe)
    printf 'o = "sk-%s"\n' abcdefghijklmnopqrstuvwxyz0123 > openai.py                     # OpenAI-Muster
    git add -A
    # shellcheck disable=SC1090
    . "$1"
    entfernt=$(token_staged_entfernen | sort | tr '\n' ' ')
    echo "${entfernt}|$(git diff --cached --name-only | sort | tr '\n' ' ')"
  )
}

ERWARTET="groq.py openai.py token.py |disk.py gesplittet.py sauber.txt "

pruefe() {   # $1 = Name, $2 = Ist, $3 = Soll
  n=$((n + 1))
  if [ "$2" = "$3" ]; then
    echo "✓ $1"
  else
    echo "✗ $1 — erwartet «$3», war «$2»"
    fehler=$((fehler + 1))
  fi
}

ist=$(lauf "$LIB")
pruefe "Gegenprobe: Muster raus, Gesplittetes/«disk-»/Sauberes bleibt im Index" "$ist" "$ERWARTET"

# Mutationsprobe: JEDE Schutzbedingung einzeln ausbauen — der Test MUSS dann rot werden (Ist ungleich Soll).
mutante() {   # $1 = Name, $2 = sed-Ausdruck
  local M="$T/lib_mutant.sh" erg
  sed -E "$2" "$LIB" > "$M"
  if cmp -s "$LIB" "$M"; then
    n=$((n + 1)); echo "✗ Mutante «$1»: Stelle nicht gefunden (Test veraltet)"; fehler=$((fehler + 1)); return
  fi
  erg=$(lauf "$M")
  n=$((n + 1))
  if [ "$erg" != "$ERWARTET" ]; then
    echo "✓ Mutante «$1» wird erkannt"
  else
    echo "✗ Mutante «$1» NICHT erkannt"; fehler=$((fehler + 1))
  fi
}
mutante "Shopify-Muster ausgebaut" 's/shp\(at\|ss\|ca\|pa\)_\[0-9a-fA-F\]\{32\}\|//'
mutante "Groq-Muster ausgebaut" 's/gsk_\[A-Za-z0-9\]\{20,\}\|//'
mutante "OpenAI-Muster ausgebaut" 's/\(\^\|\[\^A-Za-z0-9\]\)sk-\[A-Za-z0-9\]\{20,\}\|//'
mutante "Wortgrenze vor sk- ausgebaut (disk-… wird Fehlalarm)" 's/\(\^\|\[\^A-Za-z0-9\]\)sk-/sk-/'
mutante "Datei bleibt im Index (git reset entfernt)" 's/git reset -q -- "\$f" 2>\/dev\/null/true/'
mutante "Schneller Weg dreht sich um (return 0 bei Treffer)" 's/grep -Eq "\$m" \|\| return 0/grep -Eq "$m" \&\& return 0/'

echo "TOKEN-GATE: $((n - fehler)) von $n Prüfungen grün"
[ "$fehler" -eq 0 ]
