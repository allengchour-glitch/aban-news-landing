# OCR der Titelbilder auf Markenwoerter: markocr.py teil/von  -> mo/ocr_<teil>.jsonl (fortsetzbar)
import sys,json,time,glob,urllib.request,ssl,os
from concurrent.futures import ThreadPoolExecutor
import numpy as np,cv2
from rapidocr import RapidOCR
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/mo/';t,v=[int(x) for x in sys.argv[1].split('/')];L=json.load(open(B+'liste.json'));F=set()
for o in glob.glob(B+'ocr_*.jsonl'):
    for l in open(o,encoding='utf8'):
        try:F.add(json.loads(l)['i'])
        except Exception:pass
L=[x for i,x in enumerate(L) if i%v==t and x[0] not in F]
E=RapidOCR(params={'EngineConfig.onnxruntime.intra_op_num_threads':1,'EngineConfig.onnxruntime.inter_op_num_threads':1,'Global.use_cls':False,'Global.log_level':'error'})
def hol(x):
    u=x[3];u+=('&' if '?' in u else '?')+'width=800'
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=30) as r:return x,r.read()
        except Exception as e:time.sleep(1.5*(k+1))
    return x,None
n=0;t0=time.time()
with open(B+f'ocr_{t}.jsonl','a',encoding='utf8') as A,ThreadPoolExecutor(4) as P:
    for a in range(0,len(L),24):
        for x,b in P.map(hol,L[a:a+24]):
            z=None
            if b:
                im=cv2.imdecode(np.frombuffer(b,np.uint8),cv2.IMREAD_COLOR)
                if im is not None:
                    r=E(im);z=[] if r.boxes is None else [[q,round(float(c),2)] for q,c in zip(r.txts,r.scores)]
            A.write(json.dumps({'i':x[0],'h':x[1],'k':x[2],'z':z},ensure_ascii=False)+'\n');n+=1
        A.flush()
print('ENDE',n,round(time.time()-t0),'s')
