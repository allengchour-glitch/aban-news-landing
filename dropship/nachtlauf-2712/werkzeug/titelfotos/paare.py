# einzelne Fotos gross: paare.py ziel.png kante spalten name_a.json,name_b.json  nr:foto[,foto] …      Nummern = fortlaufender Platz in den Galerie-Dateien
import json,sys,subprocess,io,urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
z,s,sp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);G=[]
for f in sys.argv[4].split(','):G+=json.load(open(f))
P=[]
for a in sys.argv[5:]:
    i,n=a.split(':')
    for k in n.split(','):
        if int(k)<len(G[int(i)][2]):P.append((int(i),int(k),G[int(i)][2][int(k)]))
js="import {g} from '../tk/g.mjs';import fs from 'fs';const I=JSON.parse(fs.readFileSync(0,'utf8'));const O={};for(let i=0;i<I.length;i+=100){const r=await g('query($i:[ID!]!){nodes(ids:$i){... on MediaImage{id image{url}}}}',{i:I.slice(i,i+100).map(x=>'gid://shopify/MediaImage/'+x)});for(const n of r.nodes)if(n?.image)O[n.id.split('/').pop()]=n.image.url}console.log(JSON.stringify(O))"
U=json.loads(subprocess.run(['/opt/node22/bin/node','--input-type=module','-e',js],input=json.dumps([p[2] for p in P]),capture_output=True,text=True).stdout)
def lad(p):
    for _ in range(3):
        try:
            u=U[p[2]];im=Image.open(io.BytesIO(urllib.request.urlopen(u+('&' if '?' in u else '?')+f'width={s*2}',timeout=25).read())).convert('RGB');im.thumbnail((s,s));return im
        except Exception:pass
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',12);W=Image.new('RGB',(sp*(s+4),-(-len(P)//sp)*(s+18)),'white');d=ImageDraw.Draw(W)
with ThreadPoolExecutor(12) as X:
    for c,(p,im) in enumerate(zip(P,X.map(lad,P))):
        x,y=c%sp*(s+4),c//sp*(s+18);d.text((x+2,y+1),f'{p[0]}:{p[1]} {G[p[0]][1][:int(s/8)]}',fill='blue',font=F)
        if im:W.paste(im,(x,y+16))
W.save(z);print(W.size,len(P))
