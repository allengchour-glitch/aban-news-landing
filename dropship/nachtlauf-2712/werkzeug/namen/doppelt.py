# Gleiche Lieferantennummer in zwei aktiven Artikeln: python3 doppelt.py  → doppelt.json
import json,collections,re
B='/tmp/claude-0/s/427061884732/scratchpad/'
akt={}
for l in open(B+'gmc/frisch6.jsonl',encoding='utf8'):
    j=json.loads(l)
    if 'title' in j: akt[str(j['id']).split('/')[-1]]=(j['handle'],j['title'],j.get('tags') or [])
V=collections.defaultdict(list);P=collections.defaultdict(list)
for l in open(B+'ek_varianten.jsonl',encoding='utf8'):
    j=json.loads(l)
    if '__parentId' not in j or 'sku' not in j: continue
    p=j['__parentId'].split('/')[-1]
    if p not in akt: continue
    s=re.sub(r'^CJ-(?=CJ)','',(j.get('sku') or '').strip())
    if not s.startswith('CJ'): continue
    V[s].append(p);P[p].append((s,j['title'],j.get('price'),j['id'].split('/')[-1]))
G=collections.defaultdict(set)
for s,ps in V.items():
    if len(set(ps))>1:
        for a in set(ps):
            for b in set(ps):
                if a<b: G[(a,b)].add(s)
print('Artikelpaare mit gleicher Nummer',len(G))
R=[]
for (a,b),S in G.items():
    na,nb=len({x[0] for x in P[a]}),len({x[0] for x in P[b]})
    R.append({'a':a,'b':b,'gleich':len(S),'na':na,'nb':nb,'ha':akt[a][0],'hb':akt[b][0],'ta':akt[a][1],'tb':akt[b][1]})
voll=[r for r in R if r['gleich']==min(r['na'],r['nb'])]
beide=[r for r in R if r['gleich']==r['na']==r['nb']]
print('einer ganz im anderen enthalten',len(voll),'| beide völlig gleich',len(beide))
json.dump(R,open(B+'gmc/doppelt.json','w'),ensure_ascii=False)
for r in sorted(beide,key=lambda r:r['ta'])[:40]: print(r['gleich'],r['ta'][:52],'||',r['tb'][:52])
