#!/bin/sh
# Alle Level gleichzeitig lösen und nachspielen: sh alle.sh [id …]
cd "$(dirname "$0")" || exit 1
ids="$*"; [ -n "$ids" ] || ids=$(node -e 'console.log(require("../../../js/tempel-zwei/kampagne/level.js").level.map(l=>l.id).join(" "))')
printf '%s\n' $ids | xargs -P "$(nproc)" -I{} sh -c 'timeout 100 node zeigen.cjs {} > /tmp/tz-{}.txt 2>&1 || echo "{} ZEIT" >> /tmp/tz-{}.txt'
for i in $ids; do head -${ZEILEN:-1} /tmp/tz-$i.txt; done
