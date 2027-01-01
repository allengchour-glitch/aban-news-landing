# Alle aktiven Artikel EINER Kategorie als Bildtafel mit Nummer und Name: python3 katblatt.py kategorie ziel.png [kante] [von] [bis]   (schreibt ziel.json mit den Adressen)
import json,sys,subprocess,io,urllib.request,textwrap
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
k,z=sys.argv[1:3];s=int(sys.argv[3]) if len(sys.argv)>3 else 130;a=int(sys.argv[4]) if len(sys.argv)>4 else 0;b=int(sys.argv[5]) if len(sys.argv)>5 else 200
js="import {g} from '../tk/g.mjs';const o=[];let c=null;do{const r=await g('query($h:String!,$c:String){k:collectionByHandle(handle:$h){products(first:100,after:$c){pageInfo{hasNextPage endCursor}nodes{handle title status featuredMedia{preview{image{url}}}}}}}',{h:process.argv[1],c});for(const p of r.k.products.nodes)if(p.status==='ACTIVE')o.push([p.handle,p.title,p.featuredMedia?.preview?.image?.url||'']);c=r.k.products.pageInfo.hasNextPage?r.k.products.pageInfo.endCursor:null}while(c);console.log(JSON.stringify(o))"
L=json.loads(subprocess.run(['node','--input-type=module','-e',js,k],capture_output=True,text=True).stdout);json.dump(L,open(z.replace('.png','.json'),'w'),ensure_ascii=False);T=L[a:b]
def h(x):
    try: return Image.open(io.BytesIO(urllib.request.urlopen(x[2]+('&' if '?' in x[2] else '?')+f'width={s*2}',timeout=20).read())).convert('RGB')
    except Exception: return Image.new('RGB',(s,s),'#eee')
with ThreadPoolExecutor(16) as e: B=list(e.map(h,T))
n=12;hh=s+34;S=Image.new('RGB',(n*(s+4),((len(T)+n-1)//n)*hh),'white');d=ImageDraw.Draw(S);f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',9)
for i,(x,im) in enumerate(zip(T,B)):
    im.thumbnail((s,s));X,Y=(i%n)*(s+4),(i//n)*hh;S.paste(im,(X,Y));d.text((X,Y+s),'\n'.join(textwrap.wrap(f'{a+i} {x[1]}',26)[:3]),fill='black',font=f,spacing=1)
S.save(z);print(len(L),S.size)
