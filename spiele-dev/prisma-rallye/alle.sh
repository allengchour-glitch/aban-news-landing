#!/bin/sh
# alle Prüfungen ohne Browser nebeneinander
cd "$(dirname "$0")" || exit 1; T=$(mktemp -d); P=""
for a in "strecke" "regeln" "rennen" "profil" "laeufe 1" "laeufe 2" "laeufe 3" "laeufe 4" "laeufe 5" "laeufe 6"; do set -- $a; node "$1-test.cjs" $2 >"$T/$1$2" 2>&1 & P="$P $!"; done
R=0; for p in $P; do wait "$p" || R=1; done
for f in "$T"/*; do echo "$(basename "$f"): $(tail -n 3 "$f")"; [ $R = 0 ] || grep -i "rot\|fehlt\|schlecht" "$f"; done; rm -r "$T"; exit $R
