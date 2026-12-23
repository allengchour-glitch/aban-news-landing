#!/bin/sh
# alle Prüfungen ohne Browser nebeneinander
cd "$(dirname "$0")" || exit 1; T=$(mktemp -d); P=""
for a in "karten" "profil" "einsatz 1 0.8" "einsatz 2 0.8" "einsatz 3 0.8" "einsatz 4 0.8" "einsatz 5 0.8" "einsatz 6 0.8"; do set -- $a; node "$1-test.cjs" $2 $3 >"$T/$1$2" 2>&1 & P="$P $!"; done
R=0; for p in $P; do wait "$p" || R=1; done
for f in "$T"/*; do echo "$(basename "$f"): $(tail -n 3 "$f")"; [ $R = 0 ] || grep -i "rot\|fehlt\|schlecht" "$f"; done; rm -r "$T"; exit $R
