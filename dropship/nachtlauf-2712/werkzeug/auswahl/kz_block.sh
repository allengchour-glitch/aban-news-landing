#!/bin/bash
# Block kodierter Auswahl frisch vorbereiten: bash hl/kz_block.sh name von bis [min] [max]
cd /tmp/claude-0/s/427061884732/scratchpad/gmc; K=$1
python3 hl/kz_teil.py hl/kz1.jsonl hl/kz1_l.json hl/$K.jsonl $2 $3 ${4:-7} ${5:-12}
python3 -c "
import json
json.dump([json.loads(l)['h'] for l in open('hl/$K.jsonl')],open('hl/${K}_h.json','w'))"
node hl/livetit.mjs hl/${K}_h.json hl/${K}_live.json
python3 hl/kz_frisch.py $K
python3 hl/kz_bild.py hl/$K.jsonl kz | tail -1
../ocrv/bin/python3 hl/kz_vor.py hl/$K.jsonl kz hl/$K.json | tail -1
rm -f hl/${K}_?.png hl/${K}_??.png; ../ocrv/bin/python3 hl/kz_tafel.py hl/$K.json kz hl/${K}_ 0 400 104 | cut -c1-80
