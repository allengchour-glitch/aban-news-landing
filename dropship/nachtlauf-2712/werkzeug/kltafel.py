# Kompakte Tafel: python3 kltafel.py daten.jsonl ziel.png von bis [spalten] [groesse] [bilder]  (je Artikel n Bilder, Nummer, heutiger Name)
import sys,json,urllib.request,io,textwrap
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
J=[json.loads(l) for l in open(sys.argv[1],encoding='utf8')];J=[d for d in J if d['status']=='ACTIVE'][int(sys.argv[3]):int(sys.argv[4])];sp=int(sys.argv[5]) if len(sys.argv)>5 else 6;s=int(sys.argv[6]) if len(sys.argv)>6 else 110;nb=int(sys.argv[7]) if len(sys.argv)>7 else 2
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11);G=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',11);W=nb*(s+2)+6;H=s+44
def hol(u):
    for _ in range(2):
        try:return Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u+('&' if '?' in u else '?')+f'width={s*2}',headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read())).convert('RGB')
        except Exception:pass
A=[(i,k,d['bilder'][k]) for i,d in enumerate(J) for k in range(min(nb,len(d['bilder'])))]
with ThreadPoolExecutor(12) as P:R=list(P.map(lambda a:(a[0],a[1],hol(a[2])),A))
C=Image.new('RGB',(sp*W,((len(J)+sp-1)//sp)*H),'white');D=ImageDraw.Draw(C)
for i,k,im in R:
    if im:im.thumbnail((s,s));C.paste(im,((i%sp)*W+k*(s+2),(i//sp)*H))
for i,d in enumerate(J):
    x,y=(i%sp)*W+1,(i//sp)*H+s+1
    for r,q in enumerate(textwrap.wrap(f"{d['n']} {d['titel']}",int(W/6.4))[:3]):D.text((x,y+r*13),q,fill='black' if r else 'red',font=F)
C.save(sys.argv[2]);print(C.size)
