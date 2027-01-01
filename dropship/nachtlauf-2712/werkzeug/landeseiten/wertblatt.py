# Je Auswahlwert (erste Auswahl, oder WERT=2 zweite) ein Bild: python3 wertblatt.py ziel.png groesse handle…
import json,sys,subprocess,io,urllib.request,textwrap,os
from PIL import Image,ImageDraw,ImageFont
z,s=sys.argv[1],int(sys.argv[2]);H=sys.argv[3:]
js="import {g} from '../tk/g.mjs';const O=[];for(const h of JSON.parse(process.argv[1])){const {p}=await g('query($h:String!){p:productByHandle(handle:$h){title options{name optionValues{name}} variants(first:250){nodes{selectedOptions{name value} media(first:1){nodes{... on MediaImage{id image{url}}}}}}}}',{h});const o=p.options.map(o=>[o.name,o.optionValues.map(v=>{const x=p.variants.nodes.find(y=>y.selectedOptions.some(q=>q.name===o.name&&q.value===v.name));const m=x?.media.nodes[0];return [v.name,m?.id?.slice(-5),m?.image?.url]})]);O.push([h,p.title,o])}console.log(JSON.stringify(O));process.exit(0)"
D=json.loads(subprocess.run(['/opt/node22/bin/node','--input-type=module','-e',js,json.dumps(H)],capture_output=True,text=True,cwd='/tmp/claude-0/s/427061884732/scratchpad/gmc').stdout)
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',10);N=1600//s;Z=[]
for h,t,o in D:
    print('##',h,'|',t);[print('  ',a,[x[0] for x in w]) for a,w in o]
    w=max(o,key=lambda q:len({x[2] for x in q[1]}))[1];Z.append((t,w[:N*2]))
R=sum((len(w)+N-1)//N for _,w in Z);W=Image.new('RGB',(N*s,R*(s+36)+14*len(Z)),'white');d=ImageDraw.Draw(W);Y=0
for t,w in Z:
    d.text((2,Y),t[:90],fill='blue',font=F);Y+=14
    for i,(n,m,u) in enumerate(w):
        X=(i%N)*s;y=Y+(i//N)*(s+36)
        if u:
            try:
                im=Image.open(io.BytesIO(urllib.request.urlopen(u+'&width=300').read())).convert('RGB');im.thumbnail((s-4,s-4));W.paste(im,(X,y))
            except Exception:pass
        for k,q in enumerate(textwrap.wrap(f'{n} [{m}]',s//6)[:3]):d.text((X,y+s-3+k*11),q,fill='black',font=F)
    Y+=((len(w)+N-1)//N)*(s+36)
W.save(z);print(W.size)
