# python3 neublatt.py job.json ziel.png groesse spalten von bis : Titelbild mit NEUEM Titel aus dem Auftrag
import sys,json,urllib.request,io,textwrap
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
B='/tmp/claude-0/s/427061884732/scratchpad/';J=json.load(open(sys.argv[1]));z,s,sp,a,b=sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6]);J=J[a:b];W={j['h'] for j in J};A={}
for l in open(B+'bildmodell/aktiv.jsonl',encoding='utf8'):
    p=json.loads(l)
    if p['handle'] in W and p.get('featuredMedia'):A[p['handle']]=p['featuredMedia']['image']['url']
def hol(h):
    try:return urllib.request.urlopen(urllib.request.Request(A[h]+'&width=400',headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read()
    except Exception:return None
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',10);hh=s+26;C=Image.new('RGB',(sp*(s+4),-(-len(J)//sp)*hh),'white');D=ImageDraw.Draw(C)
with ThreadPoolExecutor(12) as P:R=list(P.map(hol,[j['h'] for j in J]))
for k,(j,r) in enumerate(zip(J,R)):
    x,y=k%sp*(s+4),k//sp*hh
    if r:
        try:im=Image.open(io.BytesIO(r)).convert('RGB');im.thumbnail((s,s));C.paste(im,(x,y))
        except Exception:pass
    for q,t in enumerate(textwrap.wrap(f"{a+k} {j['t']}",int(s/5.4))[:2]):D.text((x+1,y+s+1+q*12),t,fill='red' if q==0 else 'black',font=F)
C.save(z);print(C.size)
