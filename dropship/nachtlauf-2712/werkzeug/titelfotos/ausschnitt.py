# Bestimmte Ausführungen vergrössert zeigen: ausschnitt.py handle ziel.png von bis x0 y0 x1 y1 kante je_zeile
import sys,json,subprocess,io,urllib.request
from PIL import Image,ImageDraw,ImageFont
h,z=sys.argv[1:3];a,b=int(sys.argv[3]),int(sys.argv[4]);x0,y0,x1,y1=map(float,sys.argv[5:9]);k,j=int(sys.argv[9]),int(sys.argv[10])
js="import {g} from '../tk/g.mjs';const {p}=await g('query($h:String!){p:productByHandle(handle:$h){variants(first:250){nodes{title media(first:1){nodes{... on MediaImage{image{url}}}}}}}}',{h:process.argv[1]});console.log(JSON.stringify(p.variants.nodes.map(v=>[v.title,v.media.nodes[0]?.image?.url])))"
S={}
for t,u in json.loads(subprocess.run(['/opt/node22/bin/node','--input-type=module','-e',js,h],capture_output=True,text=True).stdout):
    if u and u not in S:S[u]=t
L=list(S.items())[a:b];F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13);W=Image.new('RGB',(j*(k+4),-(-len(L)//j)*(k+20)),'white');d=ImageDraw.Draw(W)
for i,(u,t) in enumerate(L):
    im=Image.open(io.BytesIO(urllib.request.urlopen(u,timeout=30).read())).convert('RGB');w,hh=im.size;im=im.crop((int(x0*w),int(y0*hh),int(x1*w),int(y1*hh)));s=min(k/im.width,k/im.height);im=im.resize((int(im.width*s),int(im.height*s)));x,y=i%j*(k+4),i//j*(k+20);W.paste(im,(x,y));d.text((x+2,y+k+2),t[:44],fill='red',font=F)
W.save(z);print(W.size,len(L),'von',len(S))
