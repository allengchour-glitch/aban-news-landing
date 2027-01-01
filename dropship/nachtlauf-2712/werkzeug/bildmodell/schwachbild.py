# Schwache Titelfotos finden (nur ein Ausschnitt, Tabelle, Textbild): python3 skripte/schwachbild.py ziel.png n [groesse]   schreibt ziel.json [[Adresse, Frage, Wert]]
import sys,json,glob,textwrap;sys.path.insert(0,'skripte')
from modell import *
from PIL import Image,ImageDraw,ImageFont
B='/tmp/claude-0/s/427061884732/scratchpad/bildmodell/';z=sys.argv[1];n=int(sys.argv[2]);s=int(sys.argv[3]) if len(sys.argv)>3 else 92
Q=['a close-up of a sleeve cuff','a close-up of fabric texture','a close-up of a zipper or button','a close-up of a collar without the rest of the garment','a close-up of a shoe sole','a size chart table with numbers','an infographic with a lot of text','a folded garment label','the back side of a garment','a blank white background with almost nothing','a cardboard box package','a hand holding a small piece of material']
G=['a full view of a garment','a person wearing clothes','a product photo of the whole item','a pair of shoes','a bag','a piece of jewelry','a toy','a device','home decor','a tool']
H={};F={}
for l in open('../gmc/frisch6.jsonl',encoding='utf8'): p=json.loads(l);H[p['handle']]=p['title'];F[p['handle']]=str((p.get('featuredMedia') or {}).get('id',''))
A={}
for l in open('aktiv.jsonl',encoding='utf8'):
    p=json.loads(l)
    if p['handle'] in H and str((p.get('featuredMedia') or {}).get('id',''))==F[p['handle']]: A[p['id'].split('/')[-1]]=p['handle']
print(len(A),'mit unverändertem Titelfoto')
T=Text();vor=['a photo of {}','{}'];f=lambda L:norm(T([v.format(x) for x in L for v in vor]).reshape(len(L),len(vor),-1).mean(1));E=f(Q);M=f(G);ids=[];V=[]
for x in sorted(glob.glob('vek/*.ids.json')):
    d=json.load(open(x));v=np.load(x.replace('.ids.json','.npy'));k=[j for j,y in enumerate(d) if y in A]
    if k: ids+=[d[j] for j in k];V.append(v[k])
V=norm(np.concatenate(V).astype('f4'));S=V@E.T-(V@M.T).max(1,keepdims=True);b=S.argmax(1);w=S.max(1)
for t in (0.06,0.05,0.04,0.03,0.02,0.01,0): print(t,int((w>t).sum()))
json.dump([[A[ids[j]],Q[b[j]],round(float(w[j]),4)] for j in np.argsort(-w)[:4000]],open(z.replace('.png','.json'),'w'))
ft=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',9);hh=s+24;C=Image.new('RGB',(120+n*(s+3),len(Q)*hh),'white');D=ImageDraw.Draw(C)
for r,q in enumerate(Q):
    D.multiline_text((2,r*hh+4),'\n'.join(textwrap.wrap(q,19))+f'\n{int((b[w>0.02]==r).sum())} über 0.02',fill='blue',font=ft);c=0
    for j in np.argsort(-np.where(b==r,w,-9)):
        if b[j]!=r or c==n: break
        x=120+c*(s+3);y=r*hh
        try: im=Image.open(B+'bilder/'+ids[j]+'.img').convert('RGB');im.thumbnail((s,s));C.paste(im,(x,y))
        except Exception: pass
        D.text((x,y+s),f'{w[j]:.3f}',fill='red',font=ft);D.text((x,y+s+11),H[A[ids[j]]][:18],fill='black',font=ft);c+=1
C.save(z)
