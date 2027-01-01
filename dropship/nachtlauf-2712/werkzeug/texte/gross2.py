# python3 gross2.py liste.json(Handles) ziel.png groesse spalten [i,i,i]: gross mit Nummer und Titel
import sys,json,urllib.request,io,textwrap
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
B='/tmp/claude-0/s/427061884732/scratchpad/';L=json.load(open(sys.argv[1]));z,s,sp=sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);I=[int(x) for x in sys.argv[5].split(',')] if len(sys.argv)>5 else list(range(len(L)));L=[x if isinstance(x,str) else (x['h'] if isinstance(x,dict) else x[0]) for x in L];W={L[i] for i in I};A={};T={}
for l in open(B+'bildmodell/aktiv.jsonl',encoding='utf8'):
    p=json.loads(l)
    if p['handle'] in W and p.get('featuredMedia'):A[p['handle']]=p['featuredMedia']['image']['url'];T[p['handle']]=p['title']
for l in open(B+'gmc/seo.jsonl',encoding='utf8'):
    p=json.loads(l)
    if p['handle'] in W:T[p['handle']]=p['title']
def hol(h):
    try:return urllib.request.urlopen(urllib.request.Request(A[h]+'&width=700',headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read()
    except Exception:return None
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',12);hh=s+34;C=Image.new('RGB',(sp*(s+6),-(-len(I)//sp)*hh),'white');D=ImageDraw.Draw(C)
with ThreadPoolExecutor(8) as P:R=list(P.map(hol,[L[i] for i in I]))
for k,(i,b) in enumerate(zip(I,R)):
    x,y=k%sp*(s+6),k//sp*hh
    if b:im=Image.open(io.BytesIO(b)).convert('RGB');im.thumbnail((s,s));C.paste(im,(x,y))
    for q,t in enumerate(textwrap.wrap(f'{i} '+T.get(L[i],L[i]),int(s/6.6))[:2]):D.text((x+1,y+s+1+q*15),t,fill='red' if q==0 else 'black',font=F)
C.save(z);print(C.size)
