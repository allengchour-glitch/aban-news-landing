# python3 zeig.py <gruppe> <typen,komma|*> <n je zeile> ziel.png [schwelle]
import sys,json,os,glob;import numpy as np
from PIL import Image,ImageDraw,ImageFont
B='/tmp/claude-0/s/427061884732/scratchpad/bildmodell/';gr,typ,n,ziel=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4]
P=json.load(open(B+'prompts.json'));Z=np.load(B+'prompts.npy');A={json.loads(l)['id'].split('/')[-1]:json.loads(l) for l in open(B+'aktiv.jsonl',encoding='utf8')}
I=[];V=[]
for f in sorted(glob.glob(B+'vek/*.npy')):
    I+=json.load(open(f.replace('.npy','.ids.json')));V.append(np.load(f).astype(np.float32))
V=np.concatenate(V);S=V@Z.T
# je Bild den Durchschnitt abziehen, je Frage normieren
S=S-S.mean(1,keepdims=True);S=(S-S.mean(0))/S.std(0)
T=None if typ=='*' else set(typ.split(','));m=np.array([T is None or A[i]['productType'] in T for i in I]);print('Bilder',m.sum())
K=[k for k,(g,_) in enumerate(P) if g==gr];F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11);s=int(os.environ.get('S','92'));C=Image.new('RGB',(150+n*(s+2),len(K)*(s+4)),'white');D=ImageDraw.Draw(C);aus={}
ix=np.where(m)[0]
for r,k in enumerate(K):
    o=ix[np.argsort(-S[ix,k])[:n]];D.text((2,r*(s+4)+4),P[k][1][:24],fill='black',font=F);D.text((2,r*(s+4)+18),P[k][1][24:48],fill='black',font=F);D.text((2,r*(s+4)+32),f'{r}: {S[o[0],k]:.1f}..{S[o[-1],k]:.1f}',fill='red',font=F);aus[r]=[(I[j],round(float(S[j,k]),2)) for j in o]
    for c,j in enumerate(o):
        im=Image.open(B+'bilder/'+I[j]+'.img').convert('RGB');im.thumbnail((s,s));C.paste(im,(150+c*(s+2),r*(s+4)))
C.save(ziel);json.dump(aus,open(ziel.replace('.png','.json'),'w'));print(C.size)
