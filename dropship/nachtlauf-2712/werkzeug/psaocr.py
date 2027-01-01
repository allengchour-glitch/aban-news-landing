# Prüfnormen auf Galeriebildern lesen: psaocr.py teil/von -> psa_o_<teil>.jsonl
import sys,json,time,urllib.request,re
from concurrent.futures import ThreadPoolExecutor
import numpy as np,cv2
from rapidocr import RapidOCR
t,v=[int(x) for x in sys.argv[1].split('/')];O=json.load(open('psa_b.json'));L=[(o['h'],i,u) for o in O for i,u in enumerate(o['b'])][t::v]
E=RapidOCR(params={'EngineConfig.onnxruntime.intra_op_num_threads':1,'EngineConfig.onnxruntime.inter_op_num_threads':1,'Global.use_cls':False,'Global.log_level':'error'})
def hol(x):
    u=x[2];u+=('&' if '?' in u else '?')+'width=1000'
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=30) as r:return x,r.read()
        except Exception:time.sleep(1.5*(k+1))
    return x,None
t0=time.time()
with open(f'psa_o_{t}.jsonl','w',encoding='utf8') as A,ThreadPoolExecutor(4) as P:
    for a in range(0,len(L),16):
        for x,b in P.map(hol,L[a:a+16]):
            z=None
            if b:
                im=cv2.imdecode(np.frombuffer(b,np.uint8),cv2.IMREAD_COLOR)
                if im is not None:r=E(im);z=[] if r.boxes is None else list(r.txts)
            A.write(json.dumps({'h':x[0],'i':x[1],'z':z},ensure_ascii=False)+'\n')
        A.flush()
print('ENDE',len(L),round(time.time()-t0),'s')
