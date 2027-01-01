# python3 galerie.py ziel.png groesse handle : alle Bilder eines Produkts (aus bilder.mjs-Abfrage) nebeneinander
import sys,subprocess,json,urllib.request,io
from PIL import Image,ImageDraw
z,s,h=sys.argv[1],int(sys.argv[2]),sys.argv[3]
js="import {g} from '../tk/g.mjs';const {p}=await g('query($h:String!){p:productByHandle(handle:$h){media(first:25){nodes{id ... on MediaImage{image{url}}}}}}',{h:process.argv[1]});console.log(JSON.stringify(p.media.nodes.map(m=>[m.id,m.image?.url])))"
r=subprocess.run(['/opt/node22/bin/node','--input-type=module','-e',js,h],capture_output=True,text=True);L=[x for x in json.loads(r.stdout) if x[1]]
sp=min(6,len(L));C=Image.new('RGB',(sp*(s+4),-(-len(L)//sp)*(s+18)),'white');D=ImageDraw.Draw(C)
for i,(m,u) in enumerate(L):
    im=Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u+'&width=600',headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read())).convert('RGB');im.thumbnail((s,s));C.paste(im,(i%sp*(s+4),i//sp*(s+18)));D.text((i%sp*(s+4)+2,i//sp*(s+18)+s+2),f"{i} {m.split('/')[-1]}",fill='red')
C.save(z);print(C.size,len(L))
