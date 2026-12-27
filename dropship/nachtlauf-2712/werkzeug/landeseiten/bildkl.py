# kleiner Bogen: python3 bildkl.py ziel.png groesse handle … (je 1 Titelbild)
import sys,json,subprocess,urllib.request,io,textwrap
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
z,s,H=sys.argv[1],int(sys.argv[2]),sys.argv[3:];js="import {g} from '../tk/g.mjs';const O=[];for(const h of process.argv.slice(1)){const {p}=await g('query($h:String!){p:productByHandle(handle:$h){title featuredImage{url(transform:{maxWidth:400,maxHeight:400})}}}',{h});O.push({h,t:p?.title,u:p?.featuredImage?.url})}console.log(JSON.stringify(O))"
O=json.loads(subprocess.run(['/opt/node22/bin/node','--input-type=module','-e',js]+H,capture_output=True,text=True,cwd='/tmp/claude-0/s/427061884732/scratchpad/gmc').stdout);F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11);N=max(1,1400//(s+4))
def hol(o):
    try:return Image.open(io.BytesIO(urllib.request.urlopen(o['u']).read())).convert('RGB')
    except Exception:return None
B=list(ThreadPoolExecutor(8).map(hol,O));W=Image.new('RGB',(N*(s+4),((len(O)+N-1)//N)*(s+40)),'white');d=ImageDraw.Draw(W)
for i,(o,b) in enumerate(zip(O,B)):
    x,y=(i%N)*(s+4),(i//N)*(s+40)
    if b:b.thumbnail((s,s));W.paste(b,(x,y))
    d.text((x+1,y+s+1),'\n'.join(textwrap.wrap(f"{i} {o['t']}",max(14,s//7))[:3]),fill='black',font=F)
W.save(z);print(W.size)
