# Vorschlag für Kategorie-Schlagwörter aus den ähnlichsten, schon einsortierten Artikeln: python3 heimat_knn.py heimatlos.json aktiv.jsonl titelregeln.json menu.json ziel.json
import sys,json,glob,collections;sys.path.insert(0,'/tmp/claude-0/s/427061884732/scratchpad/bildmodell/skripte');import numpy as np
B='/tmp/claude-0/s/427061884732/scratchpad/bildmodell/';HL,AK,RG,MN,Z=sys.argv[1:6]
L=json.load(open(HL));A={};
for l in open(AK,encoding='utf8'):
    d=json.loads(l)
    if 'handle' in d:A[d['id'].split('/')[-1]]=d
M=json.load(open(MN));R={x['h']:x for x in json.load(open(RG))}
TAG={}
for h,x in M.items():
    if h in R and any(' > ' in p and not p.startswith(('🎁',)) for p in x['pfade']):
        for c,rel,w in R[h]['r']:
            if c=='TAG' and rel=='EQUALS' and (w.startswith('sort-') or w.startswith('such-') or len(R[h]['r'])==1):TAG.setdefault(w.lower(),(h,x['blatt'],x['pfade'][0]))
I=[];V=[]
for f in sorted(glob.glob(B+'vek/*.npy')):I+=json.load(open(f.replace('.npy','.ids.json')));V.append(np.load(f).astype(np.float32))
V=np.concatenate(V);V-=V.mean(0);V/=np.linalg.norm(V,axis=1,keepdims=True);P={i:k for k,i in enumerate(I)}
HH={x['h'] for x in L};ID={d['handle']:i for i,d in A.items()}
g=[k for k,i in enumerate(I) if i in A and A[i]['handle'] not in HH and any(t.lower() in TAG for t in A[i]['tags'])];G=V[g]
def ober(d):return ' > '.join(((d.get('category') or {}).get('fullName') or '').split(' > ')[:2])
OB=np.array([ober(A[I[k]]) for k in g]);O=[];ohne=0
for x in L:
    i=ID.get(x['h'])
    if i not in P:ohne+=1;continue
    s=G@V[P[i]];o=ober(A[i]);s=s+0.10*(OB==o);top=np.argsort(-s)[:12];C=collections.Counter()
    for r,j in enumerate(top):
        for t in {t.lower() for t in A[I[g[j]]]['tags']}:
            if t in TAG:C[t]+=1
    O.append({'h':x['h'],'t':x['t'],'id':i,'k':x['k'],'v':[(t,n,TAG[t][0],TAG[t][1]) for t,n in C.most_common(8)],'s':round(float(s[top[0]]),2),'n':A[I[g[top[0]]]]['title']})
json.dump(O,open(Z,'w'),ensure_ascii=False);print(len(O),'ohne Foto-Vektor',ohne,'Schlagwörter',len(TAG))
K=collections.Counter()
for x in O:
    b=[v for v in x['v'] if v[3] and v[1]>=5];K[b[0][0] if b else '-']+=1
print(K.most_common(60))
