# python3 uhrblatt.py liste.json ziel.png groesse spalten von bis : Titelbilder dicht, mit Nummer
import json,sys,io,urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
L=json.load(open(sys.argv[1]));z,s,sp,a,b=sys.argv[2],*map(int,sys.argv[3:7]);L=L[a:b];U=json.load(open('uhr_url.json'))
def hol(h):
    try:
        u=U.get(h);u=u+('&' if '?' in u else '?')+f'width={s*2}'
        im=Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=40).read())).convert('RGB');im.thumbnail((s,s));return im
    except Exception:return None
with ThreadPoolExecutor(16) as E:B=list(E.map(hol,L))
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',11);r=(len(L)+sp-1)//sp;C=Image.new('RGB',(sp*(s+2),r*(s+2)),'white');D=ImageDraw.Draw(C)
for k,im in enumerate(B):
    x,y=(k%sp)*(s+2),(k//sp)*(s+2)
    if im:C.paste(im,(x,y))
    t=str(a+k);D.rectangle((x,y,x+7*len(t)+3,y+12),fill='white');D.text((x+1,y),t,fill='red',font=F)
C.save(z);print(C.size,sum(x is None for x in B))
