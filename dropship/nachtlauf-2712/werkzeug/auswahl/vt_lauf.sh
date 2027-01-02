#!/bin/bash
# Lese- und Umstell-Runde alle 6 Minuten, höchstens 5 Stunden
cd /tmp/claude-0/s/427061884732/scratchpad/gmc; export SHOPIFY_SHOP=au3j0y-hq.myshopify.com
for i in $(seq 1 50); do
 python3 hl/vt_wahl.py vt_jetzt.json
 LIVE=1 node erstwahl.mjs vt_jetzt.json | tail -1; [ -f erstwahl-teurer.json ] && python3 -c "
import json,os
p='hl/vt_teurer.json';a=json.load(open(p)) if os.path.exists(p) else []
a+=json.load(open('erstwahl-teurer.json'));json.dump(a,open(p,'w'),ensure_ascii=False)"; rm -f erstwahl-teurer.json
 date -u +%H:%M; ps aux | grep -q "[g]alocr.py hl/vt_o" || { python3 hl/vt_wahl.py vt_jetzt.json; LIVE=1 node erstwahl.mjs vt_jetzt.json | tail -1; echo FERTIG; break; }
 sleep 360
done
