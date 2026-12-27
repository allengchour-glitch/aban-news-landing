# python3 galblatt.py liste.json ziel.png groesse n i,i,i : je Artikel eine Zeile Galerie + Optionen
import sys,subprocess,json,urllib.request,io,textwrap
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
L=json.load(open(sys.argv[1]));L=[x if isinstance(x,str) else x[0] for x in L];z,s,n=sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);I=[int(x) for x in sys.argv[5].split(',')]
js="import {g} from '../tk/g.mjs';for(const h of process.argv.slice(1)){const {p}=await g('query($h:String!){p:productByHandle(handle:$h){handle title options{name optionValues{name}} media(first:14){nodes{... on MediaImage{image{url}}}}}}',{h});console.log(JSON.stringify(p))}"
r=subprocess.run(['/opt/node22/bin/node','--input-type=module','-e',js]+[L[i] for i in I],capture_output=True,text=True);P={json.loads(x)['handle']:json.loads(x) for x in r.stdout.split('\n') if x.startswith('{')}
def hol(u):
    try:return urllib.request.urlopen(urllib.request.Request(u+'&width=300',headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read()
    except Exception:return None
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11);C=Image.new('RGB',(230+n*(s+3),len(I)*(s+4)),'white');D=ImageDraw.Draw(C)
for k,i in enumerate(I):
    p=P.get(L[i]);y=k*(s+4)
    if not p:continue
    o=' / '.join(q['name']+': '+', '.join(v['name'] for v in q['optionValues'])[:70] for q in p['options'])
    D.multiline_text((2,y+2),'\n'.join(textwrap.wrap(f"{i} {p['title']}",34)[:3]+textwrap.wrap(o,38)[:5]),fill='black',font=F)
    U=[m['image']['url'] for m in p['media']['nodes'] if m.get('image')][:n]
    with ThreadPoolExecutor(8) as E:B=list(E.map(hol,U))
    for c,b in enumerate(B):
        if b:im=Image.open(io.BytesIO(b)).convert('RGB');im.thumbnail((s,s));C.paste(im,(230+c*(s+3),y))
C.save(z);print(C.size)
