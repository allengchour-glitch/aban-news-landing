# Bildtafel mit dem aktuellen Titelbild je Artikel: python3 hblatt.py ziel.png kante spalten handles.json [von] [bis] [namen.json]   (Name aus der neuen Liste, sonst aus dem Shop)
import json,sys,subprocess,io,urllib.request,textwrap
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
z,s,n,H=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),json.load(open(sys.argv[4]));v=int(sys.argv[5]) if len(sys.argv)>5 else 0;b=int(sys.argv[6]) if len(sys.argv)>6 else len(H);N=json.load(open(sys.argv[7])) if len(sys.argv)>7 else {}
H=(list(H) if isinstance(H,dict) else H)[v:b]
js="import {g} from '../tk/g.mjs';const L=process.argv.slice(1),o=[];for(let i=0;i<L.length;i+=40){const q='query{'+L.slice(i,i+40).map((h,j)=>`a${j}:productByHandle(handle:${JSON.stringify(h)}){handle title status featuredMedia{preview{image{url(transform:{maxWidth:400})}}}}`).join(' ')+'}';const r=await g(q);o.push(...Object.values(r).filter(x=>x&&x.handle))}console.log(JSON.stringify(o))"
D={x['handle']:x for x in json.loads(subprocess.run(['node','--input-type=module','-e',js,*H],capture_output=True,text=True).stdout)}
def hol(h):
    try: im=Image.open(io.BytesIO(urllib.request.urlopen(D[h]['featuredMedia']['preview']['image']['url'],timeout=25).read())).convert('RGB');im.thumbnail((s,s));return im
    except Exception: return Image.new('RGB',(s,s),'#eee')
with ThreadPoolExecutor(16) as e: B=list(e.map(hol,H))
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',10);Z=s+40;S=Image.new('RGB',(n*(s+6),((len(H)+n-1)//n)*Z),'white');d=ImageDraw.Draw(S)
for i,h in enumerate(H):
    x,y=(i%n)*(s+6),(i//n)*Z;S.paste(B[i],(x,y));t=(N.get(h) or {}).get('t') or D.get(h,{}).get('title','fehlt');d.text((x,y+s+1),'\n'.join(textwrap.wrap(f'{i+v} {t}',int(s/5.7))[:3]),fill='red' if D.get(h,{}).get('status')=='ACTIVE' else 'gray',font=f,spacing=1)
S.save(z);print(S.size)
