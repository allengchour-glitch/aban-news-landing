# Galerien zweispaltig mit Platznummer: galidx.py liste.json ziel.png kante fotos zeilen_je_spalte von bis   schreibt ziel.json [[Adresse,Titel,[Medien-Ziffern]]]
import json,sys,subprocess,io,urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
L=[x if isinstance(x,str) else x[0] for x in json.load(open(sys.argv[1]))];z=sys.argv[2];s,mx,r,a,b=map(int,sys.argv[3:8]);H=L[a:b]
js="import {g} from '../tk/g.mjs';import fs from 'fs';const H=JSON.parse(fs.readFileSync(0,'utf8'));const O={};const P=[];for(let i=0;i<H.length;i+=20)P.push(H.slice(i,i+20));await Promise.all(P.map(async p=>{let r;for(let v=0;v<9;v++)try{r=await g('{'+p.map((h,j)=>`a${j}:productByHandle(handle:${JSON.stringify(h)}){handle title media(first:14){nodes{id ... on MediaImage{image{url}}}}}`).join(' ')+'}');break}catch(e){await new Promise(z=>setTimeout(z,1500*(v+1)))}for(const x of Object.values(r||{}))if(x)O[x.handle]=x}));console.log(JSON.stringify(O))"
O=json.loads(subprocess.run(['/opt/node22/bin/node','--input-type=module','-e',js],input=json.dumps(H),capture_output=True,text=True).stdout)
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',9);hh=s+13;w=mx*(s+2)+8;sp=-(-len(H)//r);W=Image.new('RGB',(sp*w,min(r,len(H))*hh),'white');d=ImageDraw.Draw(W);J=[];A=[]
for i,h in enumerate(H):
    p=O.get(h);M=[m for m in p['media']['nodes'] if m.get('image')] if p else [];A.append([h,p['title'] if p else '',[m['id'].split('/')[-1] for m in M]])
    x,y=i//r*w,i%r*hh;d.text((x+1,y),f"{a+i} {(p or {'title':h})['title'][:int(w/5.3)]}",fill='blue',font=F)
    for c,m in enumerate(M[:mx]):J.append((x+c*(s+2),y+11,m['image']['url'],c))
def lad(j):
    for _ in range(3):
        try:im=Image.open(io.BytesIO(urllib.request.urlopen(j[2]+('&' if '?' in j[2] else '?')+'width=160',timeout=20).read())).convert('RGB');im.thumbnail((s,s));return im
        except Exception:pass
with ThreadPoolExecutor(16) as X:
    for j,im in zip(J,X.map(lad,J)):
        if im:W.paste(im,(j[0],j[1]))
        d.text((j[0]+1,j[1]),str(j[3]),fill='red',font=F)
W.save(z);json.dump(A,open(z.replace('.png','.json'),'w'),ensure_ascii=False);print(W.size,len(H))
