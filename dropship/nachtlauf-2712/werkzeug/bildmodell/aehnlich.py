# Aehnliche Titelbilder zu einer Handle-Liste: python3 aehnlich.py liste.json ziel.png [n] [min]
import sys,json,os,glob;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image,ImageDraw,ImageFont
Q,Z=sys.argv[1:3];N=int(sys.argv[3]) if len(sys.argv)>3 else 11;MIN=float(sys.argv[4]) if len(sys.argv)>4 else .80
A={}
for l in open('aktiv.jsonl',encoding='utf8'):
    p=json.loads(l);A[p['id'].split('/')[-1]]=p
I=[];X=[]
for f in sorted(glob.glob('vek/*.npy')):
    I+=json.load(open(f.replace('.npy','.ids.json')));X.append(np.load(f).astype(np.float32))
X=np.concatenate(X);X/=np.linalg.norm(X,axis=1,keepdims=True);H={A[i]['handle']:k for k,i in enumerate(I) if i in A}
L=[h for h in json.load(open(Q)) if h in H];F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',9);G=130;B=Image.new('RGB',((N+1)*(G+4),len(L)*(G+30)),'white');d=ImageDraw.Draw(B);aus={}
for r,h in enumerate(L):
    s=X@X[H[h]];o=np.argsort(-s)[:N+1];aus[h]=[]
    for c,k in enumerate(o):
        if s[k]<MIN:break
        p=A[I[k]];f=f"bilder/{I[k]}.jpg";aus[h].append([p['handle'],round(float(s[k]),3)])
        for e in (f.replace('.jpg','.img'),f):
            if os.path.exists(e):
                im=Image.open(e).convert('RGB');im.thumbnail((G,G));B.paste(im,(c*(G+4),r*(G+30)+26));break
        d.text((c*(G+4)+2,r*(G+30)),f'{r}.{c} {s[k]:.2f}',fill='red',font=F);d.text((c*(G+4)+2,r*(G+30)+12),p['title'][:24],fill='black',font=F)
B.save(Z);json.dump(aus,open(Z.replace('.png','.json'),'w'));print(B.size)
