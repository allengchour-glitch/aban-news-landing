# Ausgewählte Artikel gross mit zwei Fotos: python3 zoomwahl.py liste.json ziel.png kante nummer nummer …   (liste = [[Adresse, Name, Bild]…] aus katblatt.py)
import json,sys,subprocess,io,urllib.request,textwrap
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
L=json.load(open(sys.argv[1]));z=sys.argv[2];s=int(sys.argv[3]);I=[int(x) for x in sys.argv[4:]]
js="import {g} from '../tk/g.mjs';const H=JSON.parse(process.argv[1]),o={};for(let i=0;i<H.length;i+=30){const P=H.slice(i,i+30);const r=await g('query('+P.map((_,k)=>`$a${k}:String!`).join(',')+'){'+P.map((_,k)=>`p${k}:productByHandle(handle:$a${k}){handle media(first:4){nodes{preview{image{url}}}}}`).join(' ')+'}',Object.fromEntries(P.map((h,k)=>['a'+k,h])));for(const p of Object.values(r))if(p)o[p.handle]=p.media.nodes.map(m=>m.preview?.image?.url).filter(Boolean)}console.log(JSON.stringify(o))"
U=json.loads(subprocess.run(['node','--input-type=module','-e',js,json.dumps([L[i][0] for i in I])],capture_output=True,text=True).stdout)
def h(u):
    try: im=Image.open(io.BytesIO(urllib.request.urlopen(u+('&' if '?' in u else '?')+f'width={s*2}',timeout=20).read())).convert('RGB');im.thumbnail((s,s));return im
    except Exception: return Image.new('RGB',(s,s),'#eee')
J=[(i,u) for i in I for u in (U.get(L[i][0]) or [''])[:2]]
with ThreadPoolExecutor(16) as e: B=dict(zip(J,e.map(lambda x:h(x[1]),J)))
n=6;hh=s+26;S=Image.new('RGB',(n*(2*s+10),((len(I)+n-1)//n)*hh),'white');d=ImageDraw.Draw(S);f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',10)
for k,i in enumerate(I):
    X,Y=(k%n)*(2*s+10),(k//n)*hh
    for q,u in enumerate((U.get(L[i][0]) or [''])[:2]): S.paste(B[(i,u)],(X+q*(s+2),Y))
    d.text((X,Y+s+1),'\n'.join(textwrap.wrap(f'{i} {L[i][1]}',46)[:2]),fill='black',font=f,spacing=1)
S.save(z);print(S.size)
