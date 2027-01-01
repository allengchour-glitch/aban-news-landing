# Je Wert der ERSTEN Auswahl ein Bild: python3 varein.py ziel.png kante handle…
import json,sys,subprocess,io,urllib.request
from PIL import Image,ImageDraw,ImageFont
Z,K=sys.argv[1],int(sys.argv[2]);H=sys.argv[3:]
js="import {g} from '../tk/g.mjs';for(const h of process.argv.slice(1)){const {p}=await g('query($h:String!){p:productByHandle(handle:$h){title options{name optionValues{name}} variants(first:150){nodes{selectedOptions{name value} price media(first:1){nodes{id preview{image{url}}}}}}}}',{h});console.log(JSON.stringify([h,p]))}"
o=subprocess.run(['node','--input-type=module','-e',js]+H,capture_output=True,text=True).stdout
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11) if __import__('os').path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf') else None
R=[]
for l in o.splitlines():
    if not l.startswith('['): continue
    h,p=json.loads(l);s=[];g=set()
    for v in p['variants']['nodes']:
        a=v['selectedOptions'][0]['value']
        if a in g: continue
        g.add(a);m=v['media']['nodes'];s.append((a,v['price'],m[0]['preview']['image']['url'] if m else None,m[0]['id'][-5:] if m else '-'))
    R.append((p['title'],[x['name']+': '+', '.join(y['name'] for y in x['optionValues']) for x in p['options']],s))
W=12;rows=sum((len(s)+W-1)//W for _,_,s in R);S=Image.new('RGB',(W*(K+4),rows*(K+34)+len(R)*18),'white');D=ImageDraw.Draw(S);y=0
for t,op,s in R:
    print('##',t,'|',' ‖ '.join(op)[:500]);D.text((2,y+2),t[:150],fill='blue',font=F);y+=18
    for i,(a,pr,u,z) in enumerate(s):
        x=(i%W)*(K+4);yy=y+(i//W)*(K+34)
        if u:
            try:
                m=Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u+('&' if '?' in u else '?')+f'width={K*2}',headers={'User-Agent':'Mozilla/5.0'})).read())).convert('RGB');m.thumbnail((K,K));S.paste(m,(x,yy))
            except Exception as e: D.text((x,yy),str(e)[:20],fill='red')
        D.text((x,yy+K+2),a[:20],fill='black',font=F);D.text((x,yy+K+16),a[20:40]+' '+z,fill='black',font=F)
    y+=((len(s)+W-1)//W)*(K+34)
S.save(Z);print(S.size)
