# Welche Artikel dürfen umgestellt werden? Titelfoto gelesen und ohne Schrift (oder erstes Foto auch mit Schrift): python3 hl/vt_wahl.py aus.json
import json,re,glob,sys,os
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/'
bu=lambda z:sum(len(re.findall(r'[A-Za-zÄÖÜäöü\u4e00-\u9fff]',t)) for t,s in z or [] if s>=.6)
T={};E={}
for f in glob.glob(B+'hl/vt_ocr_*.jsonl'):
    for l in open(f,encoding='utf8'):
        try:d=json.loads(l)
        except Exception:continue
        if d['z'] is not None:T[d['h']]=bu(d['z'])
for f in glob.glob(B+'hl/eo_ocr_*.jsonl'):
    for l in open(f,encoding='utf8'):
        try:d=json.loads(l)
        except Exception:continue
        if d['z'] is not None:E[d['h']]=bu(d['z'])
F=set(open(B+'erstwahl-ledger.txt').read().split('\n')) if os.path.exists(B+'erstwahl-ledger.txt') else set()
S=set(json.load(open(B+'hl/vt_geprueft.json'))) if os.path.exists(B+'hl/vt_geprueft.json') else set()
G=[h for h,b in T.items() if h not in F and h not in S and (b<20 or E.get(h,0)>=20)]
schrift=[h for h,b in T.items() if b>=20 and E.get(h,0)<20]
json.dump(G,open(sys.argv[1],'w'));json.dump(sorted(S|set(G)),open(B+'hl/vt_geprueft.json','w'));json.dump(schrift,open(B+'hl/vt_schrift.json','w'));print('gelesen',len(T),'jetzt',len(G),'Titel mit Schrift',len(schrift))
