# blaetter.sh name_h.json praefix kante je_zeile nr,nr,…  nr,nr,… : je Gruppe ein Blatt mit Foto je Ausführung
P=../ocrv/bin/python3; h=$1; z=$2; k=$3; j=$4; shift 4; n=0
for g in "$@"; do n=$((n+1)); $P varstapel.py $z$n.png $k $j $(python3 -c "
import json,sys;H=json.load(open('$h'));print(*[H[int(i)] for i in '$g'.split(',')])"); done
