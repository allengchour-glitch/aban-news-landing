#!/bin/bash
# schreib.sh <name> : Texte, Namen, Auswahl, Kategorien, Titelbild, Bilder loesen – der Reihe nach
cd /tmp/claude-0/s/427061884732/scratchpad/gmc; export LIVE=1; N=/opt/node22/bin/node; n=$1
echo "Texte $($N textneu.mjs ${n}_txt.json | tail -1)"; echo "Namen $($N kleinfix.mjs ${n}_tit.json | tail -3 | tr '\n' ' ')"
[ -s ${n}_kat.json ] && echo "Kategorien $($N katsetzen.mjs ${n}_kat.json | tail -1)"; [ -s ${n}_ti.json ] && echo "Titelbild $($N titelbild.mjs ${n}_ti.json | tail -1)"
[ -s ${n}_weg.json ] && echo "Bilder $($N bildweg.mjs ${n}_weg.json | grep -c geloest)"; echo FERTIG
