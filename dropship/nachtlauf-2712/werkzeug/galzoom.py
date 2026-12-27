# python3 galzoom.py liste.json ziel.png groesse n von bis : je Artikel n Galeriebilder gross, Mitte leicht vergroessert
import sys,subprocess,json,urllib.request,io
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
L=json.load(open(sys.argv[1]));z,s,n,a,b=sys.argv[2],*map(int,sys.argv[3:7]);f=float(sys.argv[7]) if len(sys.argv)>7 else .8;L=L[a:b]
js="import {g} from '../tk/g.mjs';for(const h of process.argv.slice(1)){const {p}=await g('query($h:String!){p:productByHandle(handle:$h){handle title status media(first:14){nodes{... on MediaImage{image{url}}}}}}',{h});console.log(JSON.stringify(p))}"
r=subprocess.run(['/opt/node22/bin/node','--input-type=module','-e',js]+L,capture_output=True,text=True);P=[json.loads(x) for x in r.stdout.split('\n') if x.startswith('{')]
def hol(u):
    try:
        im=Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read())).convert('RGB');w,h=im.size;q=int(min(w,h)*f);x,y=(w-q)//2,(h-q)//2;return im.crop((x,y,x+q,y+q)).resize((s,s),Image.LANCZOS)
    except Exception:return None
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',12);sp=2;C=Image.new('RGB',(sp*(n*(s+2)+8),((len(P)+1)//sp)*(s+18)),'white');D=ImageDraw.Draw(C)
for k,p in enumerate(P):
    x0,y=(k%sp)*(n*(s+2)+8),(k//sp)*(s+18);D.text((x0,y),f"{a+k} {p['title'][:50]} [{p['status']}] {p['handle'][-6:]}",fill='red',font=F)
    U=[m['image']['url'] for m in p['media']['nodes'] if m.get('image')][:n]
    with ThreadPoolExecutor(6) as E:B=list(E.map(hol,U))
    for c,im in enumerate(B):
        if im:C.paste(im,(x0+c*(s+2),y+16))
C.save(z);print(C.size)
