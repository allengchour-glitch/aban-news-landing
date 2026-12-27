# python3 galraster.py liste.json ziel.png groesse n spalten von bis : je Artikel Titel + n Galeriebilder, mehrspaltig
import sys,subprocess,json,urllib.request,io,textwrap
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
L=json.load(open(sys.argv[1]));L=[x if isinstance(x,str) else x['h'] for x in L];z,s,n,c,a,b=sys.argv[2],*[int(x) for x in sys.argv[3:8]];I=list(range(a,min(b,len(L))))
js="import {g} from '../tk/g.mjs';const H=process.argv.slice(1);for(let i=0;i<H.length;i+=8){const T=H.slice(i,i+8);const r=await g('query{'+T.map((h,k)=>'a'+k+':productByHandle(handle:'+JSON.stringify(h)+'){handle title status media(first:"+str(n)+"){nodes{... on MediaImage{image{url}}}}}').join(' ')+'}');for(const p of Object.values(r))if(p)console.log(JSON.stringify(p))}"
r=subprocess.run(['/opt/node22/bin/node','--input-type=module','-e',js]+[L[i] for i in I],capture_output=True,text=True);P={json.loads(x)['handle']:json.loads(x) for x in r.stdout.split('\n') if x.startswith('{')}
def hol(u):
    try:return urllib.request.urlopen(urllib.request.Request(u+'&width=200',headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read()
    except Exception:return None
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',10);w=n*(s+2)+6;hz=s+16;Z=(len(I)+c-1)//c;C=Image.new('RGB',(c*w,Z*hz),'white');D=ImageDraw.Draw(C)
U=[(k,j,m['image']['url']) for k,i in enumerate(I) if L[i] in P for j,m in enumerate(P[L[i]]['media']['nodes']) if m.get('image')]
with ThreadPoolExecutor(12) as X:B=list(X.map(lambda u:hol(u[2]),U))
for (k,j,u),d in zip(U,B):
    if d:
        try:im=Image.open(io.BytesIO(d)).convert('RGB');im.thumbnail((s,s));C.paste(im,((k%c)*w+j*(s+2),(k//c)*hz))
        except Exception:pass
for k,i in enumerate(I):
    p=P.get(L[i]);D.text(((k%c)*w,(k//c)*hz+s+1),f"{i} {(p['title'] if p else L[i])[:int(w/5.9)]}"+('' if p and p['status']=='ACTIVE' else ' [aus]'),fill='red' if p and p['status']=='ACTIVE' else 'gray',font=F)
C.save(z);print(C.size,len(I))
