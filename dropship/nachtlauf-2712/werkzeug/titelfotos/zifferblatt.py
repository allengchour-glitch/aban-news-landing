# Ausschnitt aus dem Foto jeder Ausführung, vergrössert: zifferblatt.py handle ziel.png x0 y0 x1 y1 (Anteile 0..1) kante je_zeile
import sys,json,subprocess,io,urllib.request
from PIL import Image,ImageDraw,ImageFont
h,z=sys.argv[1:3];x0,y0,x1,y1=map(float,sys.argv[3:7]);k,j=int(sys.argv[7]),int(sys.argv[8])
js="import {g} from '../tk/g.mjs';const {p}=await g('query($h:String!){p:productByHandle(handle:$h){variants(first:60){nodes{title media(first:1){nodes{... on MediaImage{image{url}}}}}}}}',{h:process.argv[1]});console.log(JSON.stringify(p.variants.nodes.map(v=>[v.title,v.media.nodes[0]?.image?.url])))"
L=json.loads(subprocess.run(['/opt/node22/bin/node','--input-type=module','-e',js,h],capture_output=True,text=True).stdout);S={}
for t,u in L:
    if u and u not in S:S[u]=t
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13);n=len(S);W=Image.new('RGB',(j*(k+4),-(-n//j)*(k+20)),'white');d=ImageDraw.Draw(W)
for i,(u,t) in enumerate(S.items()):
    im=Image.open(io.BytesIO(urllib.request.urlopen(u,timeout=30).read())).convert('RGB');w,hh=im.size;im=im.crop((int(x0*w),int(y0*hh),int(x1*w),int(y1*hh)));im=im.resize((k,int(k*im.height/im.width))) if im.width>=im.height else im.resize((int(k*im.width/im.height),k))
    x,y=i%j*(k+4),i//j*(k+20);W.paste(im,(x,y));d.text((x+2,y+k+2),t[:44],fill='red',font=F)
W.save(z);print(W.size,n)
