# Lieferantenfoto je Ausführung als Bildtafel: python3 cjvarbild.py ziel.png kante pid pid …   (je verschiedenem Bild eine Kachel, darunter der Schlüssel)
import json,sys,subprocess,io,urllib.request,textwrap
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
z,s,P=sys.argv[1],int(sys.argv[2]),sys.argv[3:]
js="import {cjToken} from '../cjw/lib/cj_token.mjs';const T=await cjToken(),o=[];for(const p of process.argv.slice(1)){for(let i=0;i<6;i++){const r=await(await fetch('https://developers.cjdropshipping.com/api2.0/v1/product/query?pid='+p,{headers:{'CJ-Access-Token':T}})).json().catch(()=>({}));await new Promise(x=>setTimeout(x,900));if(r.code===1600200)continue;if(r.data)o.push([r.data.productNameEn,r.data.variants.map(v=>[v.variantKey,v.variantImage])]);break}}console.log(JSON.stringify(o))"
D=json.loads(subprocess.run(['node','--input-type=module','-e',js,*P],capture_output=True,text=True).stdout)
def h(u):
    try: im=Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=25).read())).convert('RGB');im.thumbnail((s,s));return im
    except Exception: return Image.new('RGB',(s,s),'#eee')
R=[]
for n,V in D:
    G={}
    for k,u in V: G.setdefault(u or '',[]).append(k or '')
    R.append((n,list(G.items())))
with ThreadPoolExecutor(16) as e: B=dict(zip([u for _,g in R for u,_ in g],e.map(h,[u for _,g in R for u,_ in g])))
n=12;f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',10);H=[14+((len(g)+n-1)//n)*(s+40) for _,g in R];S=Image.new('RGB',(n*(s+4),sum(H)),'white');d=ImageDraw.Draw(S);y=0
for (t,g),hh in zip(R,H):
    d.text((2,y),t[:120],fill='blue',font=f)
    for i,(u,k) in enumerate(g):
        X,Y=(i%n)*(s+4),y+14+(i//n)*(s+40);S.paste(B[u],(X,Y));d.text((X,Y+s),'\n'.join(textwrap.wrap(' / '.join(k),int(s/5.6))[:3]),fill='red',font=f,spacing=1)
    y+=hh
S.save(z);print(S.size)
