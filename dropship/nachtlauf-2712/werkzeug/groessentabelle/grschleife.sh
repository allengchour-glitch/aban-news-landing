#!/bin/bash
# holt laufend neue Massbilder und liest sie (hoechstens 110 Minuten je Start)
cd /tmp/claude-0/s/427061884732/scratchpad/gmc
E=$((SECONDS+6600))
while [ $SECONDS -lt $E ]; do
  python3 grladen.py gr_cj.jsonl tafeln >> grschleife.log 2>&1
  timeout 1500 ../ocrv/bin/python grlesen.py tafeln gr_ocr.jsonl 2 >> grschleife.log 2>&1
  sleep 45
done
