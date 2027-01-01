# Erste N Artikel mehrerer Kategorien (Reihenfolge wie im Shop) als Bildtafel: python3 katerste.py ziel.png N kante kategorie …   (ziel.json: [[kategorie, nr, Adresse, Name, Preis, lieferbar]])
import json,sys,subprocess,io,urllib.request,textwrap
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
z=sys.argv[1];N=int(sys.argv[2]);s=int(sys.argv[3]);K=sys.argv[4:]
js="import {g} from '../tk/g.mjs';const o=[];for(const h of process.argv.slice(2)){const r=await g('query($h:String!,$n:Int!){k:collectionByHandle(handle:$h){title products(first:$n){nodes{handle title status totalInventory priceRangeV2{minVariantPrice{amount}} variants(first:30){nodes{availableForSale}} featuredMedia{preview{image{url}}}}}}}',{h,n:+process.argv[1]+12});let n=0;for(const p of r.k?.products.nodes||[])if(p.status==='ACTIVE'&&n<+process.argv[1])o.push([h,n++,p.handle,p.title,p.priceRangeV2.minVariantPrice.amount,p.variants.nodes.some(v=>v.availableForSale),p.featuredMedia?.preview?.image?.url||''])}console.log(JSON.stringify(o))"
L=json.loads(subprocess.run(['node','--input-type=module','-e',js,str(N),*K],capture_output=True,text=True).stdout);json.dump([x[:6] for x in L],open(z.replace('.png','.json'),'w'),ensure_ascii=False)
def h(x):
    try: return Image.open(io.BytesIO(urllib.request.urlopen(x[6]+('&' if '?' in x[6] else '?')+f'width={s*2}',timeout=20).read())).convert('RGB')
    except Exception: return Image.new('RGB',(s,s),'#eee')
with ThreadPoolExecutor(16) as e: B=list(e.map(h,L))
n=12;hh=s+36;F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',9);rows=sum((sum(1 for x in L if x[0]==k)+n-1)//n for k in K);S=Image.new('RGB',(n*(s+4),rows*hh+16*len(K)),'white');d=ImageDraw.Draw(S);y=0
for k in K:
    d.text((2,y+2),k,fill='blue',font=F);y+=16;T=[(x,b) for x,b in zip(L,B) if x[0]==k]
    for i,(x,im) in enumerate(T):
        im.thumbnail((s,s));X,Y=(i%n)*(s+4),y+(i//n)*hh;S.paste(im,(X,Y));d.text((X,Y+s),'\n'.join(textwrap.wrap(f"{x[1]} {x[3]} {float(x[4]):.0f}"+('' if x[5] else ' AUS'),21)[:3]),fill='black' if x[5] else 'red',font=F,spacing=1)
    y+=((len(T)+n-1)//n)*hh
S.save(z);print(len(L),S.size)
