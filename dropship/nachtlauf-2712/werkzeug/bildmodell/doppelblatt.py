# python3 doppelblatt.py medien.json ziel.png start n je groesse nummern.json : zwei Artikel nebeneinander, je Zeile die ersten Bilder
import sys,json,io,urllib.request,concurrent.futures as cf
from PIL import Image,ImageDraw,ImageFont
M=list(json.load(open(sys.argv[1])).values());a,n,m,s=map(int,sys.argv[3:7]);N=json.load(open(sys.argv[7])) if len(sys.argv)>7 else list(range(len(M)))
sp=3;P=M[a:a+n];J=[(k,c,x['image']['url']) for k,p in enumerate(P) for c,x in enumerate([y for y in p['media']['nodes'] if y.get('image')][:m])]
def f(j):
    for _ in range(3):
        try:return Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(j[2]+('&' if '?' in j[2] else '?')+'width=260',headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read())).convert('RGB')
        except Exception:pass
    return Image.new('RGB',(40,40),'grey')
with cf.ThreadPoolExecutor(16) as ex:I=list(ex.map(f,J))
B=m*(s+2)+8;Z=(n+sp-1)//sp;F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',10);C=Image.new('RGB',(sp*B,Z*(s+16)),'white');D=ImageDraw.Draw(C)
for (k,c,_),im in zip(J,I):im.thumbnail((s,s));C.paste(im,((k%sp)*B+c*(s+2),k//sp*(s+16)+14));D.text(((k%sp)*B+c*(s+2)+2,k//sp*(s+16)+15),str(c),fill='red',font=F)
for k,p in enumerate(P):D.text(((k%sp)*B+2,k//sp*(s+16)+1),(f"[{N[a+k]}] {p['title']} | "+' ; '.join(', '.join(v['name'] for v in o['optionValues'][:4]) for o in p['options']))[:int(B/5.6)],fill='blue',font=F)
C.save(sys.argv[2]);print(C.size)
