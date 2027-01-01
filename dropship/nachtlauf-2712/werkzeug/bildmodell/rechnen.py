# Bildvektoren rechnen, fortsetzbar: python3 rechnen.py aktiv.jsonl bilder vek
import sys,json,os,time,queue,threading;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from modell import *
Q,B,Z=sys.argv[1:4];os.makedirs(Z,exist_ok=True)
VOR=['Taschen','Damenschuhe','Herrenschuhe','Schuhe','Sportschuhe','Kinderschuhe','Herrenmode','Damenmode','Uhren','Schmuck','Baby & Kinder','Mode','Spielzeug & Spiele','Elektronik']
P=[json.loads(l) for l in open(Q,encoding='utf8')];P.sort(key=lambda p:(VOR.index(p['productType']) if p['productType'] in VOR else 99))
fertig=set()
for f in sorted(os.listdir(Z)):
    if f.endswith('.ids.json'):fertig|=set(json.load(open(Z+'/'+f)))
I=[p['id'].split('/')[-1] for p in P];I=[i for i in I if i not in fertig];print('offen',len(I),flush=True)
q=queue.Queue(maxsize=8)
def lader():
    k=0
    while k<len(I):
        S=I[k:k+32];X=[];N=[]
        for i in S:
            f=f'{B}/{i}.img';w=0
            while not os.path.exists(f) and w<60:time.sleep(1);w+=1
            try:X.append(bildzahl(f));N.append(i)
            except Exception as e:print('Bild',i,str(e)[:80],flush=True)
        if X:q.put((N,np.stack(X)))
        k+=32
    q.put(None)
threading.Thread(target=lader,daemon=True).start()
s=sitzung('vision.onnx',4);V=[];N=[];n=0;t=time.time();teil=len([f for f in os.listdir(Z) if f.endswith('.npy')])
def sichern():
    global V,N,teil
    if not N:return
    np.save(f'{Z}/{teil:04d}.npy',np.concatenate(V).astype(np.float16));json.dump(N,open(f'{Z}/{teil:04d}.ids.json','w'));teil+=1;V=[];N=[]
while True:
    x=q.get()
    if x is None:break
    V.append(norm(s.run(['pooler_output'],{'pixel_values':x[1]})[0]));N+=x[0];n+=len(x[0])
    if len(N)>=1600:sichern();print(n,'von',len(I),round((time.time()-t)/60,1),'min',flush=True)
sichern();print('fertig',n,round((time.time()-t)/60,1),'min')
