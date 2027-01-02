# Zwei bis drei grosse Fotos je Artikel zum genauen Lesen: zweibild.py galidx.json ziel.png kante je_zeile von bis plätze(0,1)
import json,sys,io,urllib.request,subprocess
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
A=json.load(open(sys.argv[1]));z=sys.argv[2];k,j,a,b=map(int,sys.argv[3:7]);S=[int(x) for x in sys.argv[7].split(',')]
W=sys.argv[8].split(',') if len(sys.argv)>8 else None
J=[(i,A[i],s) for i in range(a,min(b,len(A))) if not W or str(i) in W for s in S if s<len(A[i][2])]
ids=['gid://shopify/MediaImage/'+x[1][2][x[2]] for x in J]
js="import {g} from '../tk/g.mjs';import fs from 'fs';const I=JSON.parse(fs.readFileSync(0,'utf8'));const O={};for(let i=0;i<I.length;i+=100){const {n}=await g('query($i:[ID!]!){n:nodes(ids:$i){...on MediaImage{id image{url}}}}',{i:I.slice(i,i+100)});for(const x of n)if(x)O[x.id]=x.image?.url}console.log(JSON.stringify(O))"
U=json.loads(subprocess.run(['/opt/node22/bin/node','--input-type=module','-e',js],input=json.dumps(ids),capture_output=True,text=True).stdout)
def l(i):
    u=U.get(i)
    try:im=Image.open(io.BytesIO(urllib.request.urlopen(u+('&' if '?' in u else '?')+f'width={k*2}',timeout=25).read())).convert('RGB');im.thumbnail((k,k));return im
    except Exception:return Image.new('RGB',(k,k),'#eee')
with ThreadPoolExecutor(16) as e:B=list(e.map(l,ids))
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11);hh=k+14;Z=Image.new('RGB',(j*(k+4),-(-len(J)//j)*hh),'white');d=ImageDraw.Draw(Z)
for n,(x,im) in enumerate(zip(J,B)):
    X,Y=n%j*(k+4),n//j*hh;Z.paste(im,(X,Y+13));d.text((X,Y),f'{x[0]}.{x[2]} {x[1][1][:k//7]}',fill='blue',font=F)
Z.save(z);print(Z.size,len(J))
