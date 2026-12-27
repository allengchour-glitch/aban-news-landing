# Vektoren der Galeriebilder: python3 galrechnen.py gal.jsonl gal galvek (fortsetzbar)
import sys,json,os,time,queue,threading;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from modell import *
Q,B,Z=sys.argv[1:4];os.makedirs(Z,exist_ok=True);F=set()
for f in sorted(os.listdir(Z)):
    if f.endswith('.ids.json'):F|=set(json.load(open(Z+'/'+f)))
I=[]
for l in open(Q,encoding='utf8'):
    for m in json.loads(l)['m']:
        if m['i'] not in F:F.add(m['i']);I.append(m['i'])
q=queue.Queue(maxsize=8)
def lader():
    for k in range(0,len(I),32):
        X=[];N=[]
        for i in I[k:k+32]:
            f=f'{B}/{i}.img';w=0
            while not os.path.exists(f) and w<40:time.sleep(1);w+=1
            try:X.append(bildzahl(f));N.append(i)
            except Exception as e:pass
        if X:q.put((N,np.stack(X)))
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
