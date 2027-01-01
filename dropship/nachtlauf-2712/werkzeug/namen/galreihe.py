# Galerien klein, eine Zeile je Artikel: python3 galreihe.py ziel.png groesse max handle...
import json,sys,subprocess,io,urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
z,s,mx=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);H=sys.argv[4:]
js="import {g} from '../tk/g.mjs';import fs from 'fs';const H=JSON.parse(fs.readFileSync(0,'utf8'));const O=[];for(const h of H){const {p}=await g('query($h:String!){p:productByHandle(handle:$h){handle title media(first:20){nodes{id ... on MediaImage{image{url}}}}}}',{h});O.push(p)}process.stdout.write(JSON.stringify(O),()=>process.exit(0))"
P=[p for p in json.loads(subprocess.run(['/opt/node22/bin/node','--input-type=module','-e',js],input=json.dumps(H),capture_output=True,text=True).stdout) if p]
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',10);W=Image.new('RGB',(mx*(s+4),len(P)*(s+26)),'white');d=ImageDraw.Draw(W)
def lad(u):
    try:im=Image.open(io.BytesIO(urllib.request.urlopen(u+('&' if '?' in u else '?')+'width=260').read())).convert('RGB');im.thumbnail((s,s));return im
    except Exception:return None
with ThreadPoolExecutor(12) as X:
    for r,p in enumerate(P):
        M=[m for m in p['media']['nodes'] if m.get('image')][:mx];y=r*(s+26);d.text((2,y),f"{r} {p['title'][:90]}",fill='blue',font=F)
        for c,(m,im) in enumerate(zip(M,X.map(lad,[m['image']['url'] for m in M]))):
            if im:W.paste(im,(c*(s+4),y+12))
            d.text((c*(s+4),y+12+s),m['id'][-5:],fill='red',font=F)
W.save(z);print(W.size)
