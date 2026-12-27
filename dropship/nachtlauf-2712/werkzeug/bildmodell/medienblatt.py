# python3 medienblatt.py medien.json ziel.png start n [je zeile]: je Artikel eine Zeile mit den ersten Bildern
import sys,json,io,urllib.request,concurrent.futures as cf
from PIL import Image,ImageDraw,ImageFont
M=list(json.load(open(sys.argv[1])).values());a,n=int(sys.argv[3]),int(sys.argv[4]);m=int(sys.argv[5]) if len(sys.argv)>5 else 12;s=int(sys.argv[6]) if len(sys.argv)>6 else 128
P=M[a:a+n];J=[(r,c,x['image']['url']) for r,p in enumerate(P) for c,x in enumerate([y for y in p['media']['nodes'] if y.get('image')][:m])]
def f(j):
    for _ in range(3):
        try:return Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(j[2]+('&' if '?' in j[2] else '?')+'width=300',headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read())).convert('RGB')
        except Exception:pass
    return Image.new('RGB',(40,40),'grey')
with cf.ThreadPoolExecutor(16) as ex:I=list(ex.map(f,J))
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11);C=Image.new('RGB',(m*(s+3),n*(s+17)),'white');D=ImageDraw.Draw(C)
for (r,c,_),im in zip(J,I):im.thumbnail((s,s));C.paste(im,(c*(s+3),r*(s+17)+15));D.text((c*(s+3)+2,r*(s+17)+16),str(c),fill='red',font=F)
for r,p in enumerate(P):D.text((2,r*(s+17)+1),f"[{a+r}] {p['title']}  | "+' ; '.join(o['name']+': '+', '.join(v['name'] for v in o['optionValues'][:6]) for o in p['options'])[:150],fill='black',font=F)
C.save(sys.argv[2]);print(C.size)
