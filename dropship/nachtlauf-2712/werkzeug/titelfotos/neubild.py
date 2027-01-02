# Fotos mit neuem Namen zum Gegenprüfen: neubild.py titelliste.json ziel.png kante je_zeile von bis [zufall]
import json,sys,subprocess,io,urllib.request,textwrap,random
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
L=json.load(open(sys.argv[1]));z=sys.argv[2];k,j,a,b=map(int,sys.argv[3:7])
if len(sys.argv)>7:random.seed(int(sys.argv[7]));random.shuffle(L)
L=L[a:b];js="import {g} from '../tk/g.mjs';import fs from 'fs';const H=JSON.parse(fs.readFileSync(0,'utf8'));const O={};for(let i=0;i<H.length;i+=40){const d=await g('query{'+H.slice(i,i+40).map((h,n)=>'a'+n+':productByHandle(handle:'+JSON.stringify(h)+'){handle featuredMedia{preview{image{url}}}}').join(' ')+'}');for(const x in d)if(d[x])O[d[x].handle]=d[x].featuredMedia?.preview?.image?.url}console.log(JSON.stringify(O))"
U=json.loads(subprocess.run(['/opt/node22/bin/node','--input-type=module','-e',js],input=json.dumps([x['h'] for x in L]),capture_output=True,text=True).stdout)
def h(x):
    u=U.get(x['h'])
    try:return Image.open(io.BytesIO(urllib.request.urlopen(u+('&' if '?' in u else '?')+f'width={k*2}',timeout=25).read())).convert('RGB')
    except Exception:return Image.new('RGB',(k,k),'#eee')
with ThreadPoolExecutor(16) as e:B=list(e.map(h,L))
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',10);hh=k+38;W=Image.new('RGB',(j*(k+6),-(-len(L)//j)*hh),'white');d=ImageDraw.Draw(W)
for i,(x,im) in enumerate(zip(L,B)):
    im.thumbnail((k,k));X,Y=i%j*(k+6),i//j*hh;W.paste(im,(X,Y));d.text((X,Y+k),'\n'.join(textwrap.wrap(f"{a+i} {x['t']}",k//6+1)[:3]),fill='black',font=F,spacing=1)
W.save(z);print(W.size,len(L))
