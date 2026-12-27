# Name gegen Titelbild im ganzen Katalog: python3 passt2.py ziel.json n  -> [[handle, z_alle, z_gruppe, titel, gruppe]] (schlechteste zuerst); geaenderte Namen werden neu gerechnet
import sys,json,glob,os,collections;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from modell import *
R='/tmp/claude-0/s/427061884732/scratchpad/';B=R+'bildmodell/'
T0={json.loads(l)['id'].split('/')[-1]:json.loads(l)['title'] for l in open(B+'aktiv.jsonl',encoding='utf8')}
TJ=json.load(open(R+'gmc/titel_jetzt.json'));ENT={x[0] for f in glob.glob(R+'gmc/marke_entwurf*.json') for x in json.load(open(f))}
def lade(d):
    I=[];V=[]
    for f in sorted(glob.glob(B+d+'/*.npy')):I+=json.load(open(f.replace('.npy','.ids.json')));V.append(np.load(f).astype(np.float32))
    return {i:k for k,i in enumerate(I)},np.concatenate(V)
bi,bv=lade('vek');ti,tv=lade('vek_t');P=[]
for l in open(R+'gmc/frisch.jsonl',encoding='utf8'):
    p=json.loads(l);i=p['id'].split('/')[-1]
    if p['handle'] in ENT or i not in bi:continue
    c=((p.get('category') or {}).get('fullName') or '-').split(' > ');P.append((i,p['handle'],TJ.get(p['handle'],p['title']),' > '.join(c[:2])))
neu=[k for k,(i,h,t,c) in enumerate(P) if i not in ti or T0.get(i)!=t];print('Artikel',len(P),'neu rechnen',len(neu),flush=True)
X=bv[[bi[p[0]] for p in P]];X/=np.linalg.norm(X,axis=1,keepdims=True)
Y=np.zeros((len(P),768),np.float32);alt=[k for k in range(len(P)) if k not in set(neu)];Y[alt]=tv[[ti[P[k][0]] for k in alt]]
if neu:
    t=Text();t.s=sitzung('text_int8.onnx',2)
    for a in range(0,len(neu),2000):Y[neu[a:a+2000]]=t([P[k][2] for k in neu[a:a+2000]]);print(a,flush=True)
Y/=np.linalg.norm(Y,axis=1,keepdims=True);np.save(B+'y2.npy',Y.astype(np.float16));json.dump([p[1] for p in P],open(B+'y2.ids.json','w'))
s=(X*Y).sum(1);rng=np.random.default_rng(3)
def z(I):
    k=rng.choice(I,min(1500,len(I)),replace=False);m1=Y[I]@X[k].T;m2=X[I]@Y[k].T;return ((s[I]-m1.mean(1))/m1.std(1)+(s[I]-m2.mean(1))/m2.std(1))/2
za=np.concatenate([z(np.arange(a,min(a+8000,len(P)))) if False else None or 0*np.arange(1.) for a in [0]]) if False else None
k=rng.choice(len(P),3000,replace=False);m1a=np.zeros(len(P));s1=np.zeros(len(P));m2a=np.zeros(len(P));s2=np.zeros(len(P))
for a in range(0,len(P),4000):
    e=slice(a,a+4000);q=Y[e]@X[k].T;m1a[e]=q.mean(1);s1[e]=q.std(1);q=X[e]@Y[k].T;m2a[e]=q.mean(1);s2[e]=q.std(1)
za=((s-m1a)/s1+(s-m2a)/s2)/2
G=collections.defaultdict(list)
for j,p in enumerate(P):G[p[3]].append(j)
zg=np.full(len(P),9.)
for c,L in G.items():
    if len(L)>=60:zg[L]=z(np.array(L))
print('alle: Median',round(float(np.median(za)),2),{q:int((za<q).sum()) for q in (0,.5,1,1.5,2,2.5)},'gruppe Median',round(float(np.median(zg)),2),{q:int((zg<q).sum()) for q in (-1,-.5,0,.5)})
o=np.argsort(za)[:int(sys.argv[2])];g=set(neu);json.dump([[P[j][1],round(float(za[j]),2),round(float(zg[j]),2),P[j][2],P[j][3],j in g] for j in o],open(sys.argv[1],'w'),ensure_ascii=False)
