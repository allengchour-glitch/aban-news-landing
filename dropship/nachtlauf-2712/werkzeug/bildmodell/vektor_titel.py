# Titelvektoren (deutsch) rechnen, fortsetzbar: python3 vektor_titel.py aktiv.jsonl vek_t
import sys,json,os,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from modell import *
Q,Z=sys.argv[1:3];os.makedirs(Z,exist_ok=True);P=[json.loads(l) for l in open(Q,encoding='utf8')]
VOR=['Herrenmode','Damenmode','Taschen','Damenschuhe','Herrenschuhe','Kinderschuhe','Sportschuhe','Schuhe','Uhren','Schmuck','Baby & Kinder','Mode'];P.sort(key=lambda p:(VOR.index(p['productType']) if p['productType'] in VOR else 99))
F=set()
for f in os.listdir(Z):
    if f.endswith('.ids.json'):F|=set(json.load(open(Z+'/'+f)))
P=[p for p in P if p['id'].split('/')[-1] not in F];print('offen',len(P),flush=True);T=Text();T.s=sitzung('text_int8.onnx',1);t=time.time();teil=len([f for f in os.listdir(Z) if f.endswith('.npy')])
for k in range(0,len(P),2000):
    S=P[k:k+2000];V=T([p['title'] for p in S]);np.save(f'{Z}/{teil:04d}.npy',V.astype(np.float16));json.dump([p['id'].split('/')[-1] for p in S],open(f'{Z}/{teil:04d}.ids.json','w'));teil+=1;print(k+len(S),round((time.time()-t)/60,1),'min',flush=True)
