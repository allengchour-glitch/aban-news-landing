// node gross.mjs ziel.png breite handle:index[:x,y,b,h in Prozent] … : Bilder gross nebeneinander, mit Ausschnitt
import {g} from '../tk/g.mjs';import {execFileSync} from 'child_process';import fs from 'fs';
const [ziel,br,...L]=process.argv.slice(2);const J=[];
for(const x of L){const [h,i,a]=x.split(':');const {p}=await g('query($h:String!){p:productByHandle(handle:$h){media(first:30){nodes{... on MediaImage{image{url}}}}}}',{h});const u=p.media.nodes.filter(m=>m.image)[+i]?.image.url;if(u)J.push([u,a||'']);}
fs.writeFileSync(ziel+'.json',JSON.stringify(J));
execFileSync('../ocrv/bin/python3',['-c',`
import json,sys,io,urllib.request
from PIL import Image
J=json.load(open(sys.argv[1]+'.json'));b=int(sys.argv[2]);O=[]
for u,a in J:
    im=Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=40).read())).convert('RGB')
    if a:
        x,y,w,h=[float(v)/100 for v in a.split(',')];im=im.crop((int(x*im.width),int(y*im.height),int((x+w)*im.width),int((y+h)*im.height)))
    im=im.resize((b,max(1,int(im.height*b/im.width))));O.append(im)
C=Image.new('RGB',(sum(o.width+6 for o in O),max(o.height for o in O)),'white');x=0
for o in O:C.paste(o,(x,0));x+=o.width+6
C.save(sys.argv[1]);print(C.size)`,ziel,br],{stdio:'inherit'});
