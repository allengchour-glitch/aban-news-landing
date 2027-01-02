# Alle Artikel einer Kategorie ab Platz A bis B als Bildtafel: python3 katvoll.py kategorie ziel.png kante von bis
import json,sys,subprocess,io,urllib.request,textwrap
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
k,z,s,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]);import os
C=f'kv_{k}.json'
if not os.path.exists(C):
    js="import {g} from '../tk/g.mjs';const o=[];let c=null;for(;;){const r=await g('query($h:String!,$c:String){k:collectionByHandle(handle:$h){products(first:100,after:$c){pageInfo{hasNextPage endCursor} nodes{id handle title status tags priceRangeV2{minVariantPrice{amount}} featuredMedia{preview{image{url}}}}}}}',{h:process.argv[1],c});const p=(r.k||r.data.k).products;for(const x of p.nodes)o.push({i:x.id,h:x.handle,t:x.title,s:x.status,g:x.tags,p:x.priceRangeV2.minVariantPrice.amount,u:x.featuredMedia?.preview?.image?.url||''});if(!p.pageInfo.hasNextPage)break;c=p.pageInfo.endCursor}console.log(JSON.stringify(o))"
    open(C,'w').write(subprocess.run(['node','--input-type=module','-e',js,k],capture_output=True,text=True).stdout)
L=json.load(open(C));T=list(enumerate(L))[a:b]
def h(x):
    try:return Image.open(io.BytesIO(urllib.request.urlopen(x[1]['u']+('&' if '?' in x[1]['u'] else '?')+f'width={s*2}',timeout=20).read())).convert('RGB')
    except Exception:return Image.new('RGB',(s,s),'#eee')
with ThreadPoolExecutor(16) as e:B=list(e.map(h,T))
n=13;hh=s+36;F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',9);S=Image.new('RGB',(n*(s+4),-(-len(T)//n)*hh),'white');d=ImageDraw.Draw(S)
for q,(x,im) in enumerate(zip(T,B)):
    im.thumbnail((s,s));X,Y=q%n*(s+4),q//n*hh;S.paste(im,(X,Y));d.text((X,Y+s),'\n'.join(textwrap.wrap(f"{x[0]} {x[1]['t']} {float(x[1]['p']):.0f}"+('' if x[1]['s']=='ACTIVE' else ' ENTWURF'),20)[:3]),fill='black' if x[1]['s']=='ACTIVE' else 'red',font=F,spacing=1)
S.save(z);print(len(L),len(T),S.size)
