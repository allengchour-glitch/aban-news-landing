# Heimat fuer Artikel ohne Menue-Kategorie: naechste Nachbarn nach Titel- und Bildvektor. python3 heim.py ohneheim.json heim.json
import json,glob,sys,collections,re,numpy as np
R='/tmp/claude-0/s/427061884732/scratchpad/';B=R+'bildmodell/'
def lade(d):
    I=[];V=[]
    for f in sorted(glob.glob(B+d+'/*.npy')):I+=json.load(open(f.replace('.npy','.ids.json')));V.append(np.load(f).astype(np.float32))
    return {i:k for k,i in enumerate(I)},np.concatenate(V)
bi,bv=lade('vek');yi={h:k for k,h in enumerate(json.load(open(B+'y2.ids.json')))};Y=np.load(B+'y2.npy').astype(np.float32)
P=json.load(open(R+'kat/voll.json'))['produkte'];O=set(json.load(open(sys.argv[1])));E=set(open(R+'kat/entwurf_h.txt').read().split('\n'))
K=json.load(open(R+'kat/koll.json'));M={x['h']:x['t'] for x in json.load(open(R+'kat/menue.json'))}
TM=collections.defaultdict(set)
for c in K:
    if c['handle'] in M:
        for r in ((c.get('ruleSet') or {}).get('rules') or []):
            if r['column']=='TAG' and r['condition'].startswith('sort-'):TM[r['condition']].add(c['handle'])
PL=collections.defaultdict(list)
for f in ('um_l.json','bplus_l.json'):
    for o in json.load(open(R+'kat/'+f)):PL[o['id']]+=o['plus']
Q=[p for p in P if p['handle'] in yi and p['id'].split('/')[-1] in bi and p['handle'] not in E]
X=np.stack([bv[bi[p['id'].split('/')[-1]]] for p in Q]);X/=np.linalg.norm(X,axis=1,keepdims=True);T=Y[[yi[p['handle']] for p in Q]];T/=np.linalg.norm(T,axis=1,keepdims=True)
tg=[[t for t in set(p['tags']+PL.get(p['id'],[])) if t in TM] for p in Q];mit=np.array([i for i,t in enumerate(tg) if t and Q[i]['handle'] not in O]);off=[i for i,p in enumerate(Q) if p['handle'] in O];print('mit',len(mit),'offen',len(off))
A=[];TT=T[mit];XX=X[mit]
for a in range(0,len(off),200):
    I=off[a:a+200];S=0.62*(T[I]@TT.T)+0.38*(X[I]@XX.T)
    N=np.argpartition(-S,14,axis=1)[:,:14]
    for r,i in enumerate(I):
        n=N[r];s=S[r][n];w=np.maximum(0,s-s.min()+0.02);V=collections.Counter()
        for j,g in zip(n,w):
            for t in tg[mit[j]]:V[t]+=g
        tot=w.sum();best=[(t,round(float(v/tot),2)) for t,v in V.most_common(6) if v/tot>=0.5];top=n[np.argmax(s)]
        A.append({'h':Q[i]['handle'],'id':Q[i]['id'],'t':Q[i]['title'],'g':(Q[i].get('g') or '').split(' > ')[-1],'v':best,'s':round(float(s.max()),2),'nb':Q[mit[top]]['title']})
json.dump(A,open(sys.argv[2],'w'),ensure_ascii=False);print('mit Vorschlag',sum(1 for a in A if a['v']))
