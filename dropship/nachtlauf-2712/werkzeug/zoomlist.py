# alle Bilder einzelner Artikel: python3 zoomlist.py ziel.png groesse n n n   (aus pw3_d.jsonl, bis 10 je Zeile)
import sys,json,urllib.request,io
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
D={}
for l in open('pw3_d.jsonl',encoding='utf8'):
    d=json.loads(l);D[d['n']]=d
s=int(sys.argv[2]);N=[int(x) for x in sys.argv[3:]];G=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',13)
def hol(u):
    try:return Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u+('&' if '?' in u else '?')+f'width={s*2}',headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read())).convert('RGB')
    except Exception:return None
A=[(r,k,u) for r,n in enumerate(N) for k,u in enumerate(D[n]['bilder'][:10])]
with ThreadPoolExecutor(12) as P:R=list(P.map(lambda a:hol(a[2]),A))
w=max(k for _,k,_ in A)+1;C=Image.new('RGB',(w*(s+3),len(N)*(s+3)),'white');Q=ImageDraw.Draw(C)
for (r,k,_),im in zip(A,R):
    if im:im.thumbnail((s,s));C.paste(im,(k*(s+3),r*(s+3)));Q.text((k*(s+3)+3,r*(s+3)+3),f"{N[r]}:{k}",fill='red',font=G)
C.save(sys.argv[1]);print(C.size)
