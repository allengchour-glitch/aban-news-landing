#!/bin/sh
# alle Prüfungen ohne Browser nebeneinander
cd "$(dirname "$0")" || exit 1; T=$(mktemp -d); P=""
for a in "stand pruefen" "daten-test" "gang-test" "regeln-test"; do set -- $a; node "$1.mjs" $2 >"$T/$1" 2>&1 & P="$P $!"; done
R=0; for p in $P; do wait "$p" || R=1; done
for f in "$T"/*; do echo "$(basename "$f"): $(tail -n 1 "$f")"; [ $R = 0 ] || grep "FALSCH\|rror\|veraltet" "$f" | head -n 30; done; rm -r "$T"; exit $R
