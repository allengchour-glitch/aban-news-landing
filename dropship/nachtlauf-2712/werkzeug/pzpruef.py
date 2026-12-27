# Prueftafel fuer Vorschlaege: python3 pzpruef.py daten.jsonl vorschlag.json ziel.png von bis  (2 Spalten: Titelbild-Vorschlag zuerst, dann 3 weitere, neuer Name)
import sys,json,urllib.request,io,textwrap
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
D={}
for l in open(sys.argv[1],encoding='utf8'):
    d=json.loads(l);D[d['h']]=d
J=json.load(open(sys.argv[2]))[int(sys.argv[4]):int(sys.argv[5])];s=118;L=212;W=L+4*(s+3)+8;F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11);G=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',11)
def hol(u):
    for _ in range(2):
        try:return Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u+('&' if '?' in u else '?')+'width=240',headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read())).convert('RGB')
        except Exception:pass
Z=(len(J)+1)//2;C=Image.new('RGB',(2*W,Z*(s+5)),'white');Q=ImageDraw.Draw(C);A=[]
for i,j in enumerate(J):
    b=D[j['h']]['bilder'];o=[j.get('b',0)]+[k for k in range(len(b)) if k!=j.get('b',0)]
    for c,k in enumerate(o[:4]):
        if k<len(b):A.append((i,c,k,b[k]))
with ThreadPoolExecutor(12) as P:R=list(P.map(lambda a:(a[0],a[1],a[2],hol(a[3])),A))
for i,c,k,im in R:
    x=(i%2)*W+L+c*(s+3);y=(i//2)*(s+5)
    if im:im.thumbnail((s,s));C.paste(im,(x,y));Q.text((x+2,y+2),str(k),fill='red',font=G)
for i,j in enumerate(J):
    x=(i%2)*W+3;y=(i//2)*(s+5)+2;y0=y+s-10
    for t,f,fo in ((f"{j['n']} {j['t']}",'black',G),('alt: '+D[j['h']]['titel'],'gray',F),(('! '+j['x']) if j.get('x') else '','red',F)):
        for q in textwrap.wrap(t,32)[:5]:
            if y<y0:Q.text((x,y),q,fill=f,font=fo);y+=12
C.save(sys.argv[3]);print(C.size)
