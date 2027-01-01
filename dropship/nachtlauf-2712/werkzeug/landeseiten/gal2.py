import json,subprocess,sys,urllib.request,io
from PIL import Image,ImageDraw,ImageFont
js="import {g} from '../tk/g.mjs';const {p}=await g('query($h:String!){p:productByHandle(handle:$h){title options{name optionValues{name}} variants(first:60){nodes{id title price image{url}}} media(first:40){nodes{id ... on MediaImage{image{url width height}}}}}}',{h:process.argv[1]});console.log(JSON.stringify(p))"
z=sys.argv[1];F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',12);R=[]
for h in sys.argv[2:]:
    p=json.loads(subprocess.run(['/opt/node22/bin/node','--input-type=module','-e',js,h],capture_output=True,text=True,cwd='/tmp/claude-0/s/427061884732/scratchpad/gmc').stdout)
    print('##',h,p['title']);[print('  ',o['name'],[v['name'] for v in o['optionValues']]) for o in p['options']];[print('   V',v['id'].split('/')[-1],v['title'],v['price'],(v['image'] or {}).get('url','').split('/')[-1][:44]) for v in p['variants']['nodes']]
    for i,m in enumerate(p['media']['nodes']):
        if m.get('image'):R.append((i,m['image']['url'],m['id'].split('/')[-1]))
        if m.get('image'):print('   B',i,m['id'].split('/')[-1],m['image']['width'],m['image']['height'],m['image']['url'].split('/')[-1][:44])
s=int(__import__("os").environ.get("S","300"));N=1800//s;W=Image.new('RGB',(N*s,((len(R)+N-1)//N)*(s+16)),'white');d=ImageDraw.Draw(W)
for k,(i,u,m) in enumerate(R):
    im=Image.open(io.BytesIO(urllib.request.urlopen(u+'&width=600').read())).convert('RGB');im.thumbnail((s-6,s-6));W.paste(im,((k%N)*s+3,(k//N)*(s+16)+14));d.text(((k%N)*s+3,(k//N)*(s+16)),f'{i} {m[-5:]}',fill='red',font=F)
W.save(z)
