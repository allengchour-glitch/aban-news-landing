# python3 nachbarn.py lupe.json "gruppe:1,2,3 gruppe2:4" typen ziel.png [n]
import sys,json,glob,io;import numpy as np
from PIL import Image,ImageDraw,ImageFont
B='/tmp/claude-0/s/427061884732/scratchpad/bildmodell/';L=json.load(open(sys.argv[1]));n=int(sys.argv[5]) if len(sys.argv)>5 else 15;T=None if sys.argv[3]=='*' else set(sys.argv[3].split(','))
A={json.loads(l)['id'].split('/')[-1]:json.loads(l) for l in open(B+'aktiv.jsonl',encoding='utf8')};I=[];V=[]
for f in sorted(glob.glob(B+'vek/*.npy')):I+=json.load(open(f.replace('.npy','.ids.json')));V.append(np.load(f).astype(np.float32))
V=np.concatenate(V);P={i:k for k,i in enumerate(I)};m=np.array([T is None or A[i]['productType'] in T for i in I]);V2=V-V[m].mean(0);V2/=np.linalg.norm(V2,axis=1,keepdims=True)
alle=set(L[int(k)][0] for g in sys.argv[2].split() for k in g.split(':')[1].split(','));gezeigt=set(alle);Z=[]
for g in sys.argv[2].split():
    name,ks=g.split(':');q=[P[L[int(k)][0]] for k in ks.split(',')];s=(V2@V2[q].T).max(1);s[~m]=-1;o=[j for j in np.argsort(-s) if I[j] not in gezeigt][:n];Z.append((name,[(I[j],float(s[j])) for j in o]));gezeigt|=set(I[j] for j in o)
s=118;F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11);C=Image.new('RGB',(80+n*(s+3),len(Z)*(s+18)),'white');D=ImageDraw.Draw(C);aus={}
for r,(name,l) in enumerate(Z):
    D.text((2,r*(s+18)+4),name[:12],fill='black',font=F);aus[r]=l
    for c,(i,v) in enumerate(l):
        im=Image.open(B+'bilder/'+i+'.img').convert('RGB');im.thumbnail((s,s));C.paste(im,(80+c*(s+3),r*(s+18)));D.text((82+c*(s+3),r*(s+18)+s+2),f'{c} {v:.2f}',fill='red',font=F)
C.save(sys.argv[4]);json.dump(aus,open(sys.argv[4].replace('.png','.json'),'w'));print(C.size,[x[0] for x in Z])
