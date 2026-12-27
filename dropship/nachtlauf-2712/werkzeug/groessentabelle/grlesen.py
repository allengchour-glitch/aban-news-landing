# OCR der Tafelbilder: python3 grlesen.py ordner ocr.jsonl  (fortsetzbar)
import sys,json,glob,os
from rapidocr import RapidOCR
import numpy as np,cv2,time
Z,O=sys.argv[1:3];TH=int(sys.argv[3]) if len(sys.argv)>3 else 2;TEIL=[int(x) for x in sys.argv[4].split('/')] if len(sys.argv)>4 else (0,1)
F=set()
for o in glob.glob(O.replace('.jsonl','*.jsonl')):
    for l in open(o,encoding='utf8'):F.add(json.loads(l)['f'])
E=RapidOCR(params={'EngineConfig.onnxruntime.intra_op_num_threads':TH,'EngineConfig.onnxruntime.inter_op_num_threads':1,'Global.use_cls':False,'Global.log_level':'error'})
t0=time.time();n=0
with open(O,'a',encoding='utf8') as A:
    L=sorted(os.listdir(Z))
    for i,f in enumerate(L):
        if i%TEIL[1]!=TEIL[0] or f in F:continue
        im=cv2.imdecode(np.fromfile(f'{Z}/{f}',dtype=np.uint8),cv2.IMREAD_COLOR)
        if im is None:A.write(json.dumps({'f':f,'fehler':1})+'\n');continue
        h,w=im.shape[:2];s=1.0
        if w<900:s=900/w
        elif max(h,w)>2200:s=2200/max(h,w)
        if s!=1:im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC if s>1 else cv2.INTER_AREA)
        r=E(im)
        z=[] if r.boxes is None else [[t,round(float(c),3)]+[round(float(v)/s,1) for v in (b[:,0].min(),b[:,1].min(),b[:,0].max(),b[:,1].max())] for b,t,c in zip(r.boxes,r.txts,r.scores)]
        A.write(json.dumps({'f':f,'w':w,'h':h,'z':z},ensure_ascii=False)+'\n');A.flush();n+=1
print(n,'Bilder',round(time.time()-t0),'s')
