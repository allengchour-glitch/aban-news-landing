#!/bin/bash
# Auswertung aller gelesenen Massbilder: bash hl/gr_runde.sh  -> gr_neu.json (nur Artikel ohne eigene Tabelle) und hl/x_plaus_neu.json
cd /tmp/claude-0/s/427061884732/scratchpad/gmc
cat gr_ocr.jsonl gr2_ocr.jsonl gr3_ocr.jsonl > alle_ocr.jsonl
cat hl/cjl_probe.jsonl hl/cjl_mode.jsonl $(ls hl/gtb_html.jsonl 2>/dev/null) > hl/gr3_alle.jsonl
python3 -c "
import json
I=set(json.load(open('hl/alle_gr_ids.json')))
for l in open('hl/gr3_alle.jsonl'):I.add(json.loads(l)['id'])
I.discard(None);json.dump(sorted(I),open('hl/alle_gr_ids.json','w'));print('Artikel',len(I))"
node hl/mode_bau.mjs hl/alle_gr_ids.json hl/mode_alle.jsonl | tail -1
python3 grauswert.py alle_ocr.jsonl hl/mode_alle.jsonl alle_tab.json | tail -3 | cut -c1-260
python3 grhtml.py alle_tab.json hl/mode_alle.jsonl alle_html.json | tail -1 | cut -c1-300
python3 -c "
import json,re
g=json.load(open('alle_html.json'));S={re.split(r'[\s|]',l)[0] for l in open('grsetzen-ledger.txt')}
n={h:v for h,v in g.items() if h not in S};json.dump(n,open('gr_neu.json','w'),ensure_ascii=False);print('Tabellen',len(g),'neu',len(n),'schon',len(S))"
python3 hl/grplaus.py gr_neu.json; cp x_plaus.json hl/x_plaus_neu.json
