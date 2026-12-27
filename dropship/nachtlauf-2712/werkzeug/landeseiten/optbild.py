# Bilder zu Auswahlwörtern: python3 optbild.py ziel.png n Wort…
import json,re,sys,subprocess,io,urllib.request,textwrap
from PIL import Image,ImageDraw,ImageFont
z,n=sys.argv[1],int(sys.argv[2]);W=sys.argv[3:];P=[]
D={w:[] for w in W}
for l in open('frisch2.jsonl',encoding='utf8'):
    d=json.loads(l)
    if not d.get('handle'):continue
    for o in d['options']:
        for v in o['optionValues']:
            if v['name'] in D and len(D[v['name']])<n:D[v['name']].append((d['handle'],d['title']))
for w in W:
    for h,t in D[w]:P.append([w,h,t])
js="import {g} from '../tk/g.mjs';const P=JSON.parse(process.argv[1]);const O=[];for(const [w,h] of P){const {p}=await g('query($h:String!){p:productByHandle(handle:$h){variants(first:100){nodes{title selectedOptions{value} media(first:1){nodes{... on MediaImage{image{url}}}}}}}}',{h});const v=p?.variants.nodes.find(x=>x.selectedOptions.some(s=>s.value===w));O.push(v?.media.nodes[0]?.image?.url||null)}console.log(JSON.stringify(O));process.exit(0)"
U=json.loads(subprocess.run(['/opt/node22/bin/node','--input-type=module','-e',js,json.dumps([[a,b] for a,b,_ in P])],capture_output=True,text=True).stdout)
s=126;N=13;F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',10);R=(len(P)+N-1)//N;I=Image.new('RGB',(N*s,R*(s+34)),'white');d=ImageDraw.Draw(I)
for i,((w,h,t),u) in enumerate(zip(P,U)):
    X,Y=(i%N)*s,(i//N)*(s+34)
    if u:
        try:
            im=Image.open(io.BytesIO(urllib.request.urlopen(u+'&width=250').read())).convert('RGB');im.thumbnail((s-4,s-4));I.paste(im,(X,Y))
        except Exception:pass
    d.text((X,Y+s-2),w[:20],fill='red',font=F);d.text((X,Y+s+10),t[:20],fill='black',font=F)
I.save(z);print(len(P),I.size)
