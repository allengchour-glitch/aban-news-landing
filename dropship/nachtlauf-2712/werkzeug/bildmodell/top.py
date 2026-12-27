# python3 top.py gruppe[,gruppe] kategorie_regex ziel.png n [groesse]: je Frage die n aehnlichsten Titelbilder dieser Warengruppe; schreibt ziel.json (Handles)
import sys,json,re,glob,textwrap,numpy as np
from PIL import Image,ImageDraw,ImageFont
B='/tmp/claude-0/s/427061884732/scratchpad/bildmodell/';G=sys.argv[1].split(',');K=re.compile(sys.argv[2]);z=sys.argv[3];n=int(sys.argv[4]);s=int(sys.argv[5]) if len(sys.argv)>5 else 130
A={}
for l in open(B+'aktiv.jsonl',encoding='utf8'):
    p=json.loads(l);A[p['id'].split('/')[-1]]=p
P=json.load(open(B+'prompts.json'));Z=np.load(B+'prompts.npy');I=[i for i,(g,_) in enumerate(P) if g in G];Q=Z[I]
ids=[];V=[]
for f in sorted(glob.glob(B+'vek/*.ids.json')):
    d=json.load(open(f));v=np.load(f.replace('.ids.json','.npy'))
    k=[j for j,x in enumerate(d) if x in A and K.search((A[x].get('category') or {}).get('fullName','')+' '+A[x]['title'])]
    if k:ids+=[d[j] for j in k];V.append(v[k])
V=np.concatenate(V).astype('f4');V/=np.linalg.norm(V,axis=1,keepdims=True);Q=Q/np.linalg.norm(Q,axis=1,keepdims=True);S=V@Q.T
S=S-S.mean(1,keepdims=True)*0.6;S=(S-S.mean(0))/S.std(0)
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11);hh=s+30;C=Image.new('RGB',(150+n*(s+4),len(I)*hh),'white');D=ImageDraw.Draw(C);out=[];seen=set()
for r,i in enumerate(I):
    o=np.argsort(-S[:,r]);D.multiline_text((2,r*hh+4),'\n'.join(textwrap.wrap(P[i][1],22)),fill='blue',font=F);c=0
    for j in o:
        if ids[j] in seen:continue
        seen.add(ids[j]);x=150+c*(s+4);y=r*hh
        try:im=Image.open(B+'bilder/'+ids[j]+'.img').convert('RGB');im.thumbnail((s,s));C.paste(im,(x,y))
        except Exception:pass
        D.text((x+1,y+s+1),f"{len(out)} {S[j,r]:.1f}",fill='red',font=F);D.text((x+1,y+s+14),A[ids[j]]['title'][:20],fill='black',font=F);out.append(A[ids[j]]['handle']);c+=1
        if c==n:break
C.save(z);json.dump(out,open(z.replace('.png','.json'),'w'));print(len(ids),C.size,len(out))
