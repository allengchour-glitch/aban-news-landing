# Gleiches Titelfoto, zwei Artikel: python3 skripte/doppelt.py schwelle aus.json  (Bildzahlen aus vek/ und neuvek_*.npz, nur aktive Artikel aus vp.jsonl)
import sys,json,glob;sys.path.insert(0,'skripte')
from modell import *
B='/tmp/claude-0/s/427061884732/scratchpad/bildmodell/';G=float(sys.argv[1]);A={}
for l in open(B+'aktiv.jsonl',encoding='utf8'):
    p=json.loads(l)
    if 'handle' in p:A[p['handle']]=(p['id'].split('/')[-1],(((p.get('featuredMedia') or {}).get('image') or {}).get('url') or '').split('?')[0])
VI={}
for f in sorted(glob.glob(B+'vek/*.ids.json')):
    d=json.load(open(f));v=np.load(f.replace('.ids.json','.npy'))
    for j,x in enumerate(d):VI[x]=v[j]
VU={}
for f in glob.glob(B+'neuvek_*.npz'):
    z=np.load(f)
    for u,v in zip(z['u'],z['v']):VU[str(u).split('?')[0]]=v
H=[];M=[];D=[]
for l in open(B+'../gmc/hl/vp.jsonl',encoding='utf8'):
    d=json.loads(l);u=(d['f'] or '').split('?')[0];v=VU.get(u);a=A.get(d['h'])
    if v is None and a and a[1]==u:v=VI.get(a[0])
    if v is None:continue
    H.append(d['h']);M.append(np.asarray(v,'f4'));D.append((d['t'],d['ty'],d['v'][0][1] if d['v'] else 0,d['v'][0][3] if d['v'] else '',len(d['v']),d['f']))
M=norm(np.stack(M));print(len(H));O=[]
for k in range(0,len(H),2000):
    S=M[k:k+2000]@M.T
    for i,j in zip(*np.where(S>G)):
        i+=k
        if i<j:O.append((float(S[i-k,j]),int(i),int(j)))
O.sort(reverse=True);json.dump([{'c':round(c,4),'a':H[i],'b':H[j],'ta':D[i][0],'tb':D[j][0],'pa':D[i][2],'pb':D[j][2],'sa':D[i][3],'sb':D[j][3],'na':D[i][4],'nb':D[j][4],'fa':D[i][5],'fb':D[j][5],'ty':D[i][1]==D[j][1]} for c,i,j in O],open(sys.argv[2],'w'),ensure_ascii=False)
print(len(O),sum(x[0]>.99 for x in O),sum(x[0]>.995 for x in O),sum(x[0]>.999 for x in O))
