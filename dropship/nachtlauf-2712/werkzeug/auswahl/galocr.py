# Schrift auf Galeriefotos lesen: galocr.py liste.jsonl teil/von aus_prefix [nur1]   Zeile {h,t,m:[{i,u}]}; aus: {h,i,z:[[Text,Sicherheit]]} (setzt fort, nur Text)
import sys,json,time,glob,urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np,cv2
from rapidocr import RapidOCR
Q,tv,A0=sys.argv[1:4];nur1=len(sys.argv)>4;t,v=map(int,tv.split('/'));F=set()
for o in glob.glob(A0+'_*.jsonl'):
    for l in open(o,encoding='utf8'):
        try:F.add(json.loads(l)['i'])
        except Exception:pass
L=[]
for l in open(Q,encoding='utf8'):
    d=json.loads(l)
    for m in (d['m'][:1] if nur1 else d['m']):L.append((m['i'],d['h'],m['u']))
L=[x for i,x in enumerate(L) if i%v==t and x[0] not in F]
E=RapidOCR(params={'EngineConfig.onnxruntime.intra_op_num_threads':1,'EngineConfig.onnxruntime.inter_op_num_threads':1,'Global.use_cls':False,'Global.log_level':'error'})
def hol(x):
    u=x[2]+('&' if '?' in x[2] else '?')+'width=640'
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=30) as r:return x,r.read()
        except Exception:time.sleep(1.5*(k+1))
    return x,None
n=0;t0=time.time();print(len(L),'offen',flush=True)
with open(f'{A0}_{t}.jsonl','a',encoding='utf8') as A,ThreadPoolExecutor(4) as P:
    for a in range(0,len(L),24):
        for x,b in P.map(hol,L[a:a+24]):
            z=None
            if b:
                im=cv2.imdecode(np.frombuffer(b,np.uint8),cv2.IMREAD_COLOR)
                if im is not None:
                    r=E(im);z=[] if r.boxes is None else [[q,round(float(c),2)] for q,c in zip(r.txts,r.scores)]
            A.write(json.dumps({'i':x[0],'h':x[1],'z':z},ensure_ascii=False)+'\n');n+=1
        A.flush()
        if n%480==0:print(n,round((time.time()-t0)/n,2),'s je Bild',flush=True)
print('ENDE',n,round(time.time()-t0),'s')
