# Tafel fuer die Namenspruefung: python3 pzblatt.py liste.json ziel.png von bis  (je Zeile Nummer, heutiger Name, Lieferantenname, Auswahl und bis 7 Bilder mit Index)
import sys,json,urllib.request,io,textwrap
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
J=json.load(open(sys.argv[1]))[int(sys.argv[3]):int(sys.argv[4])];s=int(sys.argv[5]) if len(sys.argv)>5 else 165;L=250;F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',12);G=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',12)
def hol(u):
    for _ in range(2):
        try:return Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u+('&' if '?' in u else '?')+'width=360',headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read())).convert('RGB')
        except Exception:pass
C=Image.new('RGB',(L+7*(s+4),len(J)*(s+6)),'white');D=ImageDraw.Draw(C)
with ThreadPoolExecutor(12) as P:R=list(P.map(lambda a:(a[0],a[1],hol(a[2])),[(r,k,u) for r,j in enumerate(J) for k,u in enumerate(j['bilder'][:7])]))
for r,k,im in R:
    if im:im.thumbnail((s,s));C.paste(im,(L+k*(s+4),r*(s+6)));D.text((L+k*(s+4)+2,r*(s+6)+2),str(k),fill='red',font=G)
for r,j in enumerate(J):
    y=r*(s+6)+2;z=[(f"n={j['n']}  {j['titel']}",'black',G)];
    if j.get('cj'):z.append(('CJ: '+(j['cj']['name'] or ''),'blue',F))
    if j.get('opt'):z.append((' / '.join(o[0]+': '+', '.join(o[1][:6]) for o in j['opt']),'gray',F))
    for t,f,fo in z:
        for q in textwrap.wrap(t,34)[:5]:
            if y<(r+1)*(s+6)-12:D.text((3,y),q,fill=f,font=fo);y+=14
C.save(sys.argv[2]);print(C.size)
