#!/bin/sh
# alle Prüfungen ohne Browser nebeneinander
cd "$(dirname "$0")" || exit 1; T=$(mktemp -d); P=""
for a in "regeln" "jagd" "musik" "level 0" "level 1" "level 2" "level 3" "reserve 0" "reserve 1" "reserve 2" "reserve 3" "satz 0" "satz 1" "satz 2" "satz 3" "tage 0" "tage 1" "tage 2" "tage 3"; do node kampagne.test.cjs $a >"$T/$(echo "$a" | tr ' ' _)" 2>&1 & P="$P $!"; done
node profil.test.cjs >"$T/profil" 2>&1 & P="$P $!"; R=0; for p in $P; do wait "$p" || R=1; done
for f in "$T"/*; do echo "$(basename "$f"): $(cat "$f")"; done; rm -r "$T"; exit $R
