# python3 satz.py ziel.png n groesse kategorie_regex "text prompt" ...: freie Textsuche in den Titelbildern
import sys,json,re,glob;sys.path.insert(0,'/tmp/claude-0/s/427061884732/scratchpad/bildmodell/skripte')
from modell import *
from PIL import Image,ImageDraw,ImageFont
B='/tmp/claude-0/s/427061884732/scratchpad/bildmodell/';z=sys.argv[1];n=int(sys.argv[2]);s=int(sys.argv[3]);K=re.compile(sys.argv[4]);P=sys.argv[5:];A={}
for l in open(B+'aktiv.jsonl',encoding='utf8'):
    p=json.loads(l);A[p['id'].split('/')[-1]]=p
Q=np.array(Text()(P));Q=Q/np.linalg.norm(Q,axis=1,keepdims=True);ids=[];V=[]
for f in sorted(glob.glob(B+'vek/*.ids.json')):
    d=json.load(open(f));v=np.load(f.replace('.ids.json','.npy'));k=[j for j,x in enumerate(d) if x in A and K.search((A[x].get('category') or {}).get('fullName','')+' '+A[x]['title'])]
    if k:ids+=[d[j] for j in k];V.append(v[k])
V=np.concatenate(V).astype('f4');V/=np.linalg.norm(V,axis=1,keepdims=True);S=V@Q.T
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11);hh=s+30;C=Image.new('RGB',(n*(s+4),len(P)*hh),'white');D=ImageDraw.Draw(C);out=[]
for r in range(len(P)):
    for c,j in enumerate(np.argsort(-S[:,r])[:n]):
        x,y=c*(s+4),r*hh
        try:im=Image.open(B+'bilder/'+ids[j]+'.img').convert('RGB');im.thumbnail((s,s));C.paste(im,(x,y))
        except Exception:pass
        D.text((x+1,y+s+1),f"{len(out)} {S[j,r]:.2f}",fill='red',font=F);D.text((x+1,y+s+14),A[ids[j]]['title'][:int(s/6)],fill='black',font=F);out.append(A[ids[j]]['handle'])
C.save(z);json.dump(out,open(z.replace('.png','.json'),'w'));print(len(ids),C.size)
