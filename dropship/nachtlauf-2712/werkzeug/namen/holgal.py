# Galeriebilder in voller Groesse holen: python3 holgal.py ordner handle[:ziffern,…] …
import sys,json,subprocess,io,urllib.request,os
from PIL import Image
O=sys.argv[1];os.makedirs(O,exist_ok=True)
js="import {g} from '../tk/g.mjs';for(const h of process.argv.slice(1)){const {p}=await g('query($h:String!){p:productByHandle(handle:$h){media(first:80){nodes{id preview{image{url}}}}}}',{h});console.log(JSON.stringify([h,p.media.nodes.map(m=>[m.id.split('/').pop(),m.preview.image.url])]))}"
A=[a.split(':') for a in sys.argv[2:]]
o=subprocess.run(['node','--input-type=module','-e',js]+[a[0] for a in A],capture_output=True,text=True).stdout
M=dict(json.loads(l) for l in o.splitlines() if l.startswith('['))
for a in A:
    Z=a[1].split(',') if len(a)>1 else None
    for i,u in M[a[0]]:
        if Z and not any(i.endswith(z) for z in Z): continue
        d=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'})).read()
        m=Image.open(io.BytesIO(d)).convert('RGB');m.save(f'{O}/{i[-5:]}.png');print(a[0][:40],i,m.size,u.split('/')[-1].split('?')[0][:40])
