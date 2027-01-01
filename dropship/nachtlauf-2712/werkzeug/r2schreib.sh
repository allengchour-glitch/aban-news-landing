#!/bin/bash
cd /tmp/claude-0/s/427061884732/scratchpad/gmc; export LIVE=1; N=/opt/node22/bin/node
echo "Texte $($N textneu.mjs r2_txt.json | tail -1)"; echo "Namen $($N kleinfix.mjs r2_tit.json | tail -4 | tr '\n' ' ')"; echo "Kategorien $($N katsetzen.mjs r2_kat.json | tail -1)"
until [ -s r2_weg.json ] && [ -s r2_ti.json ]; do sleep 5; done
echo "Titelbild $($N titelbild.mjs r2_ti.json | tail -1)"; echo "Bilder $($N bildweg.mjs r2_weg.json | grep -c geloest)"; echo FERTIG
