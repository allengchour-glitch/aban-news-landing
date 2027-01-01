# Variantenfotos eines Artikels aus dem Shop mit Auswahlname: varbild.py ziel.png kante je_zeile handle
import json,sys,subprocess,io,urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
z,s,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);h=sys.argv[4]
js="import {g} from '../tk/g.mjs';const {p}=await g('query($h:String!){p:productByHandle(handle:$h){variants(first:100){nodes{title sku image{id url} media(first:1){nodes{id ... on MediaImage{image{url}}}}}}}}',{h:process.argv[1]});console.log(JSON.stringify(p.variants.nodes))"
V=json.loads(subprocess.run(['/opt/node22/bin/node','--input-type=module','-e',js,h],capture_output=True,text=True).stdout);
import os
if os.environ.get('EINZEL'):
    s0=set();W0=[]
    for v in V:
        k=v['title'].split(' / ')[0]
        if k not in s0:s0.add(k);W0.append(v)
    V=W0
if os.environ.get('BILDER'):
    s1=set();W1=[]
    for v in V:
        k=(v.get('image') or {}).get('url')
        if k and k not in s1:s1.add(k);W1.append(v)
    V=W1
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',10);hh=s+14
W=Image.new('RGB',(n*(s+4),-(-len(V)//n)*hh),'white');d=ImageDraw.Draw(W)
def lad(v):
    u=(v.get('image') or {}).get('url') or next((m['image']['url'] for m in v['media']['nodes'] if m.get('image')),None)
    if not u:return None
    try:im=Image.open(io.BytesIO(urllib.request.urlopen(u+('&' if '?' in u else '?')+'width=300',timeout=20).read())).convert('RGB');im.thumbnail((s,s));return im
    except Exception:return None
with ThreadPoolExecutor(12) as X:
    for i,(v,im) in enumerate(zip(V,X.map(lad,V))):
        x,y=i%n*(s+4),i//n*hh
        if im:W.paste(im,(x,y))
        d.text((x+1,y+s),f"{i} {v['title']}"[:int(s/5.5)],fill='red',font=F)
W.save(z);print(W.size,len(V))
