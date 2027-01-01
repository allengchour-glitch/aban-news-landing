# Titel gegen Titelbild: python3 passt.py typen,komma ziel.json n -> die n Artikel mit der schlechtesten Uebereinstimmung
import sys,json,glob;import numpy as np
B='/tmp/claude-0/s/427061884732/scratchpad/bildmodell/';T=set(sys.argv[1].split(','));A={json.loads(l)['id'].split('/')[-1]:json.loads(l) for l in open(B+'aktiv.jsonl',encoding='utf8')}
def lade(d):
    I=[];V=[]
    for f in sorted(glob.glob(B+d+'/*.npy')):
        g=f.replace('.npy','.ids.json')
        I+=json.load(open(g));V.append(np.load(f).astype(np.float32))
    return {i:k for k,i in enumerate(I)},np.concatenate(V)
bi,bv=lade('vek');ti,tv=lade('vek_t');I=[i for i in A if A[i]['productType'] in T and i in bi and i in ti];X=bv[[bi[i] for i in I]];Y=tv[[ti[i] for i in I]]
s=(X*Y).sum(1)
# Bezug: wie gut passt der Titel zu zufaelligen Bildern derselben Gruppe, wie gut das Bild zu zufaelligen Titeln
rng=np.random.default_rng(1);k=rng.choice(len(I),min(800,len(I)),replace=False);m1=Y@X[k].T;m2=X@Y[k].T
z=(s-m1.mean(1))/m1.std(1);z2=(s-m2.mean(1))/m2.std(1);zz=(z+z2)/2;o=np.argsort(zz)
print(len(I),'Median',round(float(np.median(zz)),2),'unter 0:',int((zz<0).sum()),'unter 0.5:',int((zz<.5).sum()),'unter 1:',int((zz<1).sum()))
json.dump([[A[I[j]]['handle'],round(float(zz[j]),2),A[I[j]]['title']] for j in o[:int(sys.argv[3])]],open(sys.argv[2],'w'),ensure_ascii=False)
