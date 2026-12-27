# Erste Artikel mehrerer Kategorien als Bildtafel: python3 kollblatt.py ziel.png proKategorie kategorie...
import json,sys,subprocess,io,urllib.request,textwrap
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
z,n=sys.argv[1],int(sys.argv[2]);H=sys.argv[3:];s=100
js="import {g} from '../tk/g.mjs';import fs from 'fs';const [n,...H]=JSON.parse(fs.readFileSync(0,'utf8'));const O=[];for(const h of H){const {c}=await g('query($h:String!,$n:Int!){c:collectionByHandle(handle:$h){handle title productsCount{count} products(first:$n,sortKey:COLLECTION_DEFAULT,filters:null){nodes{handle title status featuredMedia{preview{image{url}}} priceRangeV2{minVariantPrice{amount}} hasOutOfStockVariants totalInventory}}}}'.replace(',filters:null',''),{h,n});O.push(c||{handle:h,title:'FEHLT',products:{nodes:[]}})}process.stdout.write(JSON.stringify(O),()=>process.exit(0))"
K=json.loads(subprocess.run(['/opt/node22/bin/node','--input-type=module','-e',js],input=json.dumps([n]+H),capture_output=True,text=True).stdout)
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',9);W=Image.new('RGB',(n*(s+4),len(K)*(s+48)),'white');d=ImageDraw.Draw(W)
def lad(u):
    try:im=Image.open(io.BytesIO(urllib.request.urlopen(u+('&' if '?' in u else '?')+'width=240').read())).convert('RGB');im.thumbnail((s,s));return im
    except Exception:return None
with ThreadPoolExecutor(12) as X:
    for r,k in enumerate(K):
        P=[p for p in k['products']['nodes'] if p['status']=='ACTIVE'];y=r*(s+48);d.text((2,y),f"{r} {k['handle']} «{k['title']}» {(k.get('productsCount') or {}).get('count')}",fill='blue',font=F)
        for c,(p,im) in enumerate(zip(P,X.map(lad,[(p['featuredMedia'] or {}).get('preview',{}).get('image',{}).get('url','') for p in P]))):
            if im:W.paste(im,(c*(s+4),y+12))
            d.text((c*(s+4),y+13+s),'\n'.join(textwrap.wrap(p['title'],20)[:3]),fill='black',font=F,spacing=0)
W.save(z);print(W.size)
