# Erstes Ausführungsfoto trägt fremde Schrift: eine gleich teure Ausführung mit sauberem Foto nach vorn. python3 hl/em_plan.py plan.json blatt.json
# LISTE=em12.jsonl für eine andere Artikelliste; schon angesehene (hl/em_ja.json) fallen weg. braucht hl/et2_mehr.json (Artikel), hl/em.jsonl (Fotos der anderen Ausführungen), hl/em_ocr_*.jsonl (gelesener Text), hl/vp.jsonl (Ausführungen)
import json,re,glob,sys,collections
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/hl/';R={}
import os
LISTE=os.environ.get('LISTE','em.jsonl')
for f in glob.glob(B+'em_ocr_*.jsonl')+glob.glob(B+'em12_ocr_*.jsonl'):
    for l in open(f,encoding='utf8'):
        try:d=json.loads(l)
        except Exception:continue
        R[d['i']]=d['z']
nam=lambda u:(u or '').split('?')[0].split('/')[-1]
def txt(z):
    s=' '.join(a for a,c in z if c>.6);b=re.sub(r'(?i)\b\d+([.,]\d+)?\s*(mm|cm|m|inch|inches|in|g|kg|ml|l|oz|w|v|mah)\b','',s);return len(re.findall(r'[A-Za-z]',b)),len(re.findall(r'[\u4e00-\u9fff]',s))
E={x['h']:x for x in json.load(open(B+'et2_mehr.json'))} if LISTE=='em.jsonl' else {json.loads(l)['h']:{'fak':1} for l in open(B+LISTE,encoding='utf8')}
G=set(json.load(open(B+'em_ja.json'))['gesehen'])
E={h:x for h,x in E.items() if h not in G};N=json.load(open(B+'neue_namen.json'));V={}
for l in open(B+'vp.jsonl',encoding='utf8'):
    d=json.loads(l)
    if d['h'] in E:V[d['h']]=d
C=collections.Counter();P=[]
for l in open(B+LISTE,encoding='utf8'):
    d=json.loads(l);h=d['h'];x=E.get(h);v=V.get(h)
    if not x or not v:C['weg']+=1;continue
    K=[y for y in v['v'] if y[2] and y[4]]
    if not K:C['nichts']+=1;continue
    if 'elbst gestalten' in d['t'] or 'elbst-gestalten' in h:C['gestalten']+=1;continue
    e=K[0];wahl=None;offen=0
    for m in d['m']:
        if m['i'] not in R:offen+=1;continue
        n,c=txt(R[m['i']])
        if n<12 and c<2:
            y=next((y for y in K if nam(y[4])==m['i'] and y[1]<=e[1]*1.1),None)
            if y:wahl=(m,y,n);break
    if not wahl:C['noch nicht gelesen' if offen else 'keine saubere']+=1;continue
    m,y,n=wahl;P.append({'h':h,'b':m['i'],'mehr':.1,'t':N.get(h,v['t']),'f':e[4],'e':m['u'],'von':' / '.join(e[0]),'zu':' / '.join(y[0]),'fak':x['fak'],'ty':v['ty']});C['plan']+=1
P.sort(key=lambda a:-a['fak']);print(C);json.dump([{'h':a['h'],'b':a['b'],'mehr':a['mehr']} for a in P],open(sys.argv[1],'w'));json.dump(P,open(sys.argv[2],'w'),ensure_ascii=False)
