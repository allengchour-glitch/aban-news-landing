#!/bin/bash
# Massbilder laufend laden und lesen, solange der Sammelabruf neue Texte bringt (höchstens 5 Stunden je Start)
cd /tmp/claude-0/s/427061884732/scratchpad/gmc
E=$((SECONDS+18000))
while [ $SECONDS -lt $E ]; do
  cat hl/cjl_probe.jsonl hl/cjl_mode.jsonl $(ls hl/gtb_html.jsonl 2>/dev/null) > hl/gr3_alle.jsonl
  python3 grladen.py hl/gr3_alle.jsonl tafeln3 >> hl/grlauf.log 2>&1
  timeout 3000 ../ocrv/bin/python grlesen.py tafeln3 gr3_ocr.jsonl 3 >> hl/grlauf.log 2>&1
  sleep 60
done
