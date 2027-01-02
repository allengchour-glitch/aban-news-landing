# Widerspruch zwischen Name und Titelfoto je Merkmal: python3 widerspruch.py ziel.json [nur-regeln]
# Regeln in regeln_wi.txt: name | Titel muss | Titel darf nicht | Kategorie | Behauptung;… | Gegenteil;…
import sys,json,glob,os,re;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from modell import *
R='/tmp/claude-0/s/427061884732/scratchpad/';B=R+'bildmodell/'
I=[];V=[]
for d in ('vek','vek_neu'):
    for f in sorted(glob.glob(B+d+'/*.npy')):I+=json.load(open(f.replace('.npy','.ids.json')));V.append(np.load(f).astype(np.float32))
V=norm(np.concatenate(V));K={i:k for k,i in enumerate(I)}   # spätere (neue Fotos) überschreiben alte
NN=json.load(open(R+'gmc/hl/neue_namen.json'));NN=NN if isinstance(NN,dict) else {x[0]:x[1] for x in NN}
P=[]
for l in open(R+'gmc/hl/aktopt_neu.jsonl',encoding='utf8'):
    p=json.loads(l)
    if 'handle' not in p:continue
    i=p['id'].split('/')[-1]
    if i in K:P.append((i,p['handle'],NN.get(p['handle'],p['title']),(p.get('category') or {}).get('fullName') or '',((p.get('featuredMedia') or {}).get('image') or {}).get('url')))
print('Artikel',len(P),flush=True)
T=Text();T.s=sitzung('text_int8.onnx',4);VO=['a photo of {}','a product photo of {}','{}','{} on a white background']
def vek(S):E=norm(T([v.format(s) for s in S for v in VO]));return E.reshape(len(S),len(VO),-1).mean(1)
O={};nur=sys.argv[2].split(',') if len(sys.argv)>2 else None
for z in open(B+'skripte/regeln_wi.txt',encoding='utf8'):
    z=z.rstrip('\n')
    if not z.strip() or z[0]=='#':continue
    t=[x.strip() for x in re.split(r' \| ?| ?\| (?=)',z)] if False else [x.strip() for x in z.split(' | ')]
    if len(t)!=6:print('Regel kaputt',len(t),z[:80]);continue
    n,ja,nein,kat,a,b=t
    if nur and n not in nur:continue
    RJ=re.compile(ja);RN=re.compile(nein) if nein else None;RK=re.compile(kat) if kat else None
    L=[p for p in P if RJ.search(p[2]) and not(RN and RN.search(p[2])) and not(RK and not RK.search(p[3]))]
    if not L:print(n,0);continue
    X=V[[K[p[0]] for p in L]];A=norm(vek(a.split(';')));C=norm(vek(b.split(';')))
    d=(X@C.T).max(1)-(X@A.T).max(1);o=np.argsort(-d)
    O[n]=[[L[j][1],round(float(d[j])*100,2),L[j][2],L[j][4],b.split(';')[int((X[j]@C.T).argmax())]] for j in o if d[j]>0][:400]
    print(n,len(L),'| >0',int((d>0).sum()),'| >1',int((d>.01).sum()),'| >2',int((d>.02).sum()),'| >3',int((d>.03).sum()),flush=True)
json.dump(O,open(sys.argv[1],'w'),ensure_ascii=False)
