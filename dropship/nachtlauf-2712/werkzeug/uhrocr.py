# Zifferblatt-Text gross lesen: uhrocr.py uhr_gal.jsonl ziel.jsonl  (je Uhr bis 3 Bilder, Mitte 78 %, 1300 px); fortsetzbar
import sys,json,time,urllib.request,os
from concurrent.futures import ThreadPoolExecutor
import numpy as np,cv2
from rapidocr import RapidOCR
L=[json.loads(x) for x in open(sys.argv[1])];Z=sys.argv[2];t,v=[int(x) for x in (sys.argv[3] if len(sys.argv)>3 else '0/1').split('/')];F=set()
if os.path.exists(Z):F={json.loads(x)['h'] for x in open(Z)}
L=[x for i,x in enumerate(L) if i%v==t and x['h'] not in F]
E=RapidOCR(params={'EngineConfig.onnxruntime.intra_op_num_threads':1,'EngineConfig.onnxruntime.inter_op_num_threads':1,'Global.use_cls':False,'Global.log_level':'error'})
def hol(u):
    for k in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=30) as r:return r.read()
        except Exception:time.sleep(1.5*(k+1))
n=0;t0=time.time()
with open(Z,'a',encoding='utf8') as A,ThreadPoolExecutor(3) as P:
    for x in L:
        z=[]
        for b in P.map(hol,x['m'][:1]):
            if not b:continue
            im=cv2.imdecode(np.frombuffer(b,np.uint8),cv2.IMREAD_COLOR)
            if im is None:continue
            h,w=im.shape[:2];q=int(min(h,w)*.78);y,xx=(h-q)//2,(w-q)//2;im=im[y:y+q,xx:xx+q];im=cv2.resize(im,(1000,1000),interpolation=cv2.INTER_CUBIC)
            r=E(im)
            if r.boxes is not None:z+=[[a,round(float(c),2)] for a,c in zip(r.txts,r.scores)]
        A.write(json.dumps({'h':x['h'],'z':z},ensure_ascii=False)+'\n');n+=1
        if n%20==0:A.flush()
print('ENDE',n,round(time.time()-t0))
