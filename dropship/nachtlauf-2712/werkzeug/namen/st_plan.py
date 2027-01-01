import json,glob,re
from collections import Counter,defaultdict
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/';A=json.load(open(B+'st_idx.json'));T={}
for f in sorted(glob.glob(B+'st_t[1-9].txt')):
    for l in open(f,encoding='utf8'):
        if '|' not in l: continue
        i,t=l.rstrip('\n').split('|');assert int(i) not in T,(f,i);T[int(i)]=t.strip()
# Materialkorrekturen aus den Lieferantendaten
K={270:'Slipper für Herren aus Leder mit gestreifter Sohle',273:'Baby-Strampler aus Baumwolle mit Lätzchen und Ananas',316:'Biker-Stiefeletten für Herren aus Leder mit Ringriemen',336:'Umhängetasche aus Leder für 14-Zoll-Laptop, braun',183:'Brusttasche für Herren mit zwei Fächern im Vintage-Look'}
T.update(K)
print(len(T),'zu lang/kurz',[(i,len(t),t) for i,t in T.items() if not 24<=len(t)<=60]);assert not any('ß' in t for t in T.values())
D=[t for t,n in Counter(t.lower() for t in T.values()).items() if n>1];print('doppelt in Liste',D)
W=defaultdict(list)
for l in open(B+'frisch6.jsonl',encoding='utf8'):
    d=json.loads(l);W[d['title'].strip().lower()].append(d['handle'])
# heute schon vergebene Namen
import os
for f in ('nx_q.json','ny_q.json','en1_q.json','dp1_q.json','fb_q.json','uf_q.json'):
    if os.path.exists(B+f):
        for h,q in json.load(open(B+f)).items():
            if q.get('t'): W[q['t'].lower()].append(h)
n=0
for i,t in sorted(T.items()):
    x=[h for h in W.get(t.lower(),[]) if h!=A[i][1]]
    if x: n+=1;print('  gibt es schon',i,t,x[:2])
print('fehlt',[i for i in range(len(A)) if i not in T])
json.dump([{'h':A[i][1],'t':t} for i,t in sorted(T.items())],open(B+'st_tit.json','w'),ensure_ascii=False);json.dump(T,open(B+'st_T.json','w'),ensure_ascii=False)
