# Galerie eines Artikels neben dem Foto der Ausführung beim Lieferanten: galgegen.py ziel.png handle=lieferantenbild.jpg …
import json,subprocess,sys,io,urllib.request
from PIL import Image,ImageDraw
js="import {g} from '../tk/g.mjs';const {p}=await g('query($h:String!){p:productByHandle(handle:$h){title media(first:12){nodes{id ... on MediaImage{image{url}}}}}}',{h:process.argv[1]});console.log(JSON.stringify([p.title,p.media.nodes.map(m=>[m.id.split('/').pop(),m.image?.url])]))"
Z=[];K=190
for a in sys.argv[2:]:
    h,_,b=a.partition('=');t,M=json.loads(subprocess.run(['/opt/node22/bin/node','--input-type=module','-e',js,h],capture_output=True,text=True).stdout);R=[]
    for i,(k,u) in enumerate(M):
        if not u:continue
        im=Image.open(io.BytesIO(urllib.request.urlopen(u+('&' if '?' in u else '?')+f'width={K}').read())).convert('RGB');im.thumbnail((K,K));R.append((f'{i} {k}',im))
    if b:
        im=Image.open(b).convert('RGB');im.thumbnail((K,K));R.append(('LIEFERANT',im))
    Z.append((h,t,R))
S=Image.new('RGB',(max(len(r) for _,_,r in Z)*(K+4),len(Z)*(K+34)),'white');d=ImageDraw.Draw(S)
for y,(h,t,R) in enumerate(Z):
    d.text((2,y*(K+34)),f'{h} | {t}'.encode('latin-1','replace').decode('latin-1'),fill='blue')
    for i,(n,im) in enumerate(R):S.paste(im,(i*(K+4),y*(K+34)+14));d.text((i*(K+4),y*(K+34)+K+16),n,fill='red')
S.save(sys.argv[1]);print(S.size)
