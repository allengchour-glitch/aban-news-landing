import json,collections
L=json.load(open('hl/knn_s.json'));R=json.load(open('titelregeln.json'));ALLE={w.lower() for x in R for c,r,w in x['r'] if c=='TAG'}
A=[json.loads(l) for l in open('hl/aktiv.jsonl',encoding='utf8') if '"handle"' in l]
T=collections.Counter();P=collections.defaultdict(collections.Counter)
for d in A:
    t={y.lower() for y in d['tags'] if y.startswith(('sort-','kat-','basteln','diamond-painting','kostueme'))}
    for a in t:
        T[a]+=1
        for b in t:
            if a!=b:P[a][b]+=1
def begleiter(t):return [b for b,n in P[t].items() if n>=0.85*T[t] and T[b]>T[t]] if T[t]>=8 else []
O={};gesehen=collections.Counter()
for z in open('hl/zuordnung.txt'):
    z=z.strip()
    if not z:continue
    i,t=z.split(':',1);ts=[x[1:] if x.startswith('!') else (x if x=='basteln' else 'sort-'+x) for x in t.split()]
    for x in ts:
        if x.lower() not in ALLE:print('unbekannt',x)
    for k in i.split(','):
        k=int(k);gesehen[k]+=1;p=[]
        for x in ts:
            p.append(x)
            for b in begleiter(x):
                if b not in p:p.append(b)
        O[k]=p
print('doppelt',[k for k,n in gesehen.items() if n>1]);print('offen',[i for i in range(len(L)) if i not in O and 'Smoking' not in L[i]['k']])
W={157,191,199,586}
J=[{'h':L[k]['h'],'plus':v,'minus':[]} for k,v in sorted(O.items()) if k not in W];json.dump(J,open('hl/tag1.json','w'));print(len(J));print({t:begleiter(t) for t in sorted({x for v in O.values() for x in v})[:400:9]})
