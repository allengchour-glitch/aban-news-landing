# Einzelne Galeriebilder gross nebeneinander: python3 bildzoom.py ziel.png kante handle:ziffern,ziffern ...
import json,sys,subprocess,io,urllib.request,os
from PIL import Image,ImageDraw
Z,K=sys.argv[1],int(sys.argv[2]);A=[]
for a in sys.argv[3:]:
    h,z=a.split(':');A.append((h,z.split(',')))
js="import {g} from '../tk/g.mjs';for(const h of process.argv.slice(1)){const {p}=await g('query($h:String!){p:productByHandle(handle:$h){media(first:60){nodes{id preview{image{url}}}}}}',{h});console.log(JSON.stringify([h,p.media.nodes.map(m=>[m.id.split('/').pop(),m.preview.image.url])]))}"
o=subprocess.run(['node','--input-type=module','-e',js]+[h for h,_ in A],capture_output=True,text=True).stdout
M={json.loads(l)[0]:json.loads(l)[1] for l in o.splitlines() if l.startswith('[')}
B=[]
for h,z in A:
    for i,u in M.get(h,[]):
        for x in z:
            if i.endswith(x):
                d=urllib.request.urlopen(urllib.request.Request(u+('&' if '?' in u else '?')+f'width={K}',headers={'User-Agent':'Mozilla/5.0'})).read()
                m=Image.open(io.BytesIO(d)).convert('RGB');m.thumbnail((K,K));B.append((i[-5:],m))
n=min(4,len(B));R=(len(B)+n-1)//n;S=Image.new('RGB',(n*(K+6),R*(K+20)),'white');D=ImageDraw.Draw(S)
for j,(i,m) in enumerate(B): x,y=(j%n)*(K+6),(j//n)*(K+20);S.paste(m,(x,y));D.text((x,y+K+2),i,fill='red')
S.save(Z);print(S.size,len(B))
