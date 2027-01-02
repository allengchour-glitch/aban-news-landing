# Nächste Nachbarn zu Artikeln: python3 aehn_zu.py ziel.json anzahl handle…   (nur aktive, ohne Sperr-Tag)
import sys,json,glob,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from modell import *
R='/tmp/claude-0/s/427061884732/scratchpad/';B=R+'bildmodell/';I=[];V=[]
for d in ('vek','vek_neu'):
    for f in sorted(glob.glob(B+d+'/*.npy')):I+=json.load(open(f.replace('.npy','.ids.json')));V.append(np.load(f).astype(np.float32))
V=norm(np.concatenate(V));K={i:k for k,i in enumerate(I)};P={};HI={}
for l in open(R+'gmc/hl/aktopt_neu.jsonl',encoding='utf8'):
    p=json.loads(l);i=p['id'].split('/')[-1]
    if i in K:P[i]=p;HI[p['handle']]=i
Q=[HI[h] for h in sys.argv[3:] if h in HI];print('gefunden',len(Q),'von',len(sys.argv)-3);ids=list(P);M=V[[K[i] for i in ids]];S=(M@V[[K[i] for i in Q]].T).max(1);o=S.argsort()[::-1][:int(sys.argv[2])]
json.dump([{'h':P[ids[k]]['handle'],'t':P[ids[k]]['title'],'n':n,'s':round(float(S[k]),3),'u':(P[ids[k]].get('featuredMedia') or {}).get('preview',{}).get('image',{}).get('url')} for n,k in enumerate(o)],open(sys.argv[1],'w'),ensure_ascii=False)
for n,k in enumerate(o[:60]):print(n,round(float(S[k]),3),P[ids[k]]['handle'][:60],'|',P[ids[k]]['title'][:60])
