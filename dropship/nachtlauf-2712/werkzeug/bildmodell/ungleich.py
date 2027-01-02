# Zeigt die erste Ausführung einen anderen Artikel als das Titelfoto? python3 skripte/ungleich.py aus.json [schon.json]
# vergleicht die gespeicherten Bildzahlen (vek/, neuvek_*.npz gegen erst_*.npz) und dazu den Namen mit beiden Fotos
import sys,json,glob,os;sys.path.insert(0,'skripte')
from modell import *
B='/tmp/claude-0/s/427061884732/scratchpad/bildmodell/';A={}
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
VE={}
for q in glob.glob(B+'erst_*.npz'):
    z=np.load(q)
    for h,v in zip(z['h'],z['v']):VE[str(h)]=v
N=json.load(open(B+'../gmc/hl/neue_namen.json'));S=set(json.load(open(sys.argv[2]))) if len(sys.argv)>2 else set();O=[]
for l in open(B+'../gmc/hl/vp.jsonl',encoding='utf8'):
    d=json.loads(l);h=d['h']
    if h not in VE or h in S or not d['f']:continue
    u=d['f'].split('?')[0];a=A.get(h);v=VU.get(u)
    if v is None and a and a[1]==u:v=VI.get(a[0])
    if v is None:continue
    e=next((x[4] for x in d['v'] if x[2] and x[4]),None)
    a1,a2=norm(np.asarray(v,'f4')[None])[0],norm(np.asarray(VE[h],'f4')[None])[0]
    O.append({'h':h,'t':N.get(h,d['t']),'f':d['f'],'e':e,'c':round(float(a1@a2),3),'ty':d['ty']})
O.sort(key=lambda x:x['c']);json.dump(O,open(sys.argv[1],'w'),ensure_ascii=False)
import collections;print(len(O),[O[i]['c'] for i in range(0,len(O),max(1,len(O)//12))]);print(collections.Counter(x['ty'] for x in O[:400]).most_common(8))
