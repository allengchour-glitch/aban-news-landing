# python3 nah.py ziel.png n groesse handle...: je Handle die n aehnlichsten Titelbilder
import sys,json,glob,numpy as np
from PIL import Image,ImageDraw,ImageFont
B='/tmp/claude-0/s/427061884732/scratchpad/bildmodell/';z=sys.argv[1];n=int(sys.argv[2]);s=int(sys.argv[3]);H=sys.argv[4:];A={};I={}
for l in open(B+'aktiv.jsonl',encoding='utf8'):
    p=json.loads(l);i=p['id'].split('/')[-1];A[i]=p;I[p['handle']]=i
ids=[];V=[]
for f in sorted(glob.glob(B+'vek/*.ids.json')):
    d=json.load(open(f));v=np.load(f.replace('.ids.json','.npy'));k=[j for j,x in enumerate(d) if x in A];ids+=[d[j] for j in k];V.append(v[k])
V=np.concatenate(V).astype('f4');V/=np.linalg.norm(V,axis=1,keepdims=True);W={x:i for i,x in enumerate(ids)}
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11);hh=s+30;C=Image.new('RGB',(n*(s+4),len(H)*hh),'white');D=ImageDraw.Draw(C);out=[]
for r,h in enumerate(H):
    if h not in I or I[h] not in W:print('fehlt',h);continue
    S=V@V[W[I[h]]]
    for c,j in enumerate(np.argsort(-S)[:n]):
        x,y=c*(s+4),r*hh
        try:im=Image.open(B+'bilder/'+ids[j]+'.img').convert('RGB');im.thumbnail((s,s));C.paste(im,(x,y))
        except Exception:pass
        D.text((x+1,y+s+1),f"{len(out)} {S[j]:.2f}",fill='red',font=F);D.text((x+1,y+s+14),A[ids[j]]['title'][:int(s/6)],fill='black',font=F);out.append(A[ids[j]]['handle'])
C.save(z);json.dump(out,open(z.replace('.png','.json'),'w'));print(C.size,len(out))
