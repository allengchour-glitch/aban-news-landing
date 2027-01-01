# Heikle Ware am Titelfoto finden: python3 skripte/gefahrbild.py fragen.txt ziel.png n [groesse]   (je Zeile eine englische Bildbeschreibung; nur heute aktive Artikel; ziel.json = Adressen)
import sys,json,glob,textwrap;sys.path.insert(0,'skripte')
from modell import *
from PIL import Image,ImageDraw,ImageFont
B='/tmp/claude-0/s/427061884732/scratchpad/bildmodell/';Q=[x.strip() for x in open(sys.argv[1]) if x.strip()];z=sys.argv[2];n=int(sys.argv[3]);s=int(sys.argv[4]) if len(sys.argv)>4 else 96
H={};
for l in open('/tmp/claude-0/s/427061884732/scratchpad/gmc/frisch6.jsonl',encoding='utf8'): p=json.loads(l);H[p['handle']]=p['title']
A={}
for l in open(B+'aktiv.jsonl',encoding='utf8'):
    p=json.loads(l)
    if p['handle'] in H: A[p['id'].split('/')[-1]]=p['handle']
T=Text();vor=['a photo of {}','a product photo of {}','{}'];E=T([v.format(x) for x in Q for v in vor]).reshape(len(Q),len(vor),-1).mean(1);E=norm(E)
NEG=['a product photo','a piece of clothing','jewelry','a toy','a household item','a phone case','a picture','a bag','a pair of shoes','an electronic device','a cosmetic product','a person'];M=norm(T([v.format(x) for x in NEG for v in vor]).reshape(len(NEG),len(vor),-1).mean(1))
ids=[];V=[]
for f in sorted(glob.glob(B+'vek/*.ids.json')):
    d=json.load(open(f));v=np.load(f.replace('.ids.json','.npy'));k=[j for j,x in enumerate(d) if x in A]
    if k: ids+=[d[j] for j in k];V.append(v[k])
V=norm(np.concatenate(V).astype('f4'));S=V@E.T-0.5*(V@M.T).max(1,keepdims=True);print(V.shape)
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',9);hh=s+24;C=Image.new('RGB',(120+n*(s+3),len(Q)*hh),'white');D=ImageDraw.Draw(C);out=[];seen=set()
for r,q in enumerate(Q):
    D.multiline_text((2,r*hh+4),'\n'.join(textwrap.wrap(q,19)),fill='blue',font=F);c=0
    for j in np.argsort(-S[:,r]):
        if ids[j] in seen: continue
        seen.add(ids[j]);x=120+c*(s+3);y=r*hh
        try: im=Image.open(B+'bilder/'+ids[j]+'.img').convert('RGB');im.thumbnail((s,s));C.paste(im,(x,y))
        except Exception: pass
        D.text((x,y+s),str(len(out)),fill='red',font=F);D.text((x,y+s+11),H[A[ids[j]]][:18],fill='black',font=F);out.append(A[ids[j]]);c+=1
        if c==n: break
C.save(z);json.dump(out,open(z.replace('.png','.json'),'w'));print(C.size)
