---
tags: [falle, teuer-gelernt]
quelle: Routine-Runde 08.12.2026, GH013 beim Push
gelernt: 2026-12-08
---
# Attrappen-Token blockieren den ganzen Push (GitHub Push Protection)

Ein zusammenhängendes Token-Muster (shpat_ + 32 Hex, sk-, AIza, gsk_) in Testdaten lässt die Push Protection den GANZEN Push ablehnen. Fixtures aus Teilen bauen. Tor in den Committern: token_staged_entfernen in automation/lib/git_aufloesen.sh (autocommit.sh, git_sichern.sh), Log /tmp/token_muster_gesperrt.log, Keepalive-Zeile TOKEN-MUSTER. Ein Tor als 'if cmd | cut; then' feuert immer (Exit-Code der Pipe): erst HITS=$(...), dann [ -n "$HITS" ].

Verwandt: [[Hypothese-mit-Datum]]
