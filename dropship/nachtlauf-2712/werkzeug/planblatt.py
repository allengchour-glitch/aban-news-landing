# Bild und Preis je geplanter Ausfuehrung: python3 planblatt.py ziel.png groesse plan.json …
import sys,json,urllib.request,io,textwrap
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
z,s=sys.argv[1],int(sys.argv[2]);F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11);N=1480//(s+4);A=[];rows=0;pos=[]
for f in sys.argv[3:]:
    d=json.load(open(f));ges=set();c=0;rows+=1
    for v in d['varianten']:
        k=v['bildUrl']
        t=' / '.join(v['werte'].values())
        if (k,t) in ges:continue
        ges.add((k,t))
        if c==N:rows+=1;c=0
        A.append((d['handle'],t+' '+str(v['preis']),k));pos.append((c,rows-1));c+=1
def hol(u):
    try:return Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=40).read())).convert('RGB')
    except Exception:return None
with ThreadPoolExecutor(10) as P:R=list(P.map(lambda a:hol(a[2]),A))
C=Image.new('RGB',(N*(s+4),rows*(s+34)),'white');D=ImageDraw.Draw(C)
for (h,t,_),im,(c,r) in zip(A,R,pos):
    x,y=c*(s+4),r*(s+34)
    if im:im.thumbnail((s,s));C.paste(im,(x,y))
    for i,q in enumerate(textwrap.wrap(t,s//6)[:2]):D.text((x+1,y+s+2+i*13),q,fill='black' if im else 'red',font=F)
C.save(z);print(C.size)
