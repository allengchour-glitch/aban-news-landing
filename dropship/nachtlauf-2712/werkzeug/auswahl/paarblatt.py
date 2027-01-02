# Zwei Fotos nebeneinander je Artikel (heute | neu): python3 paarblatt.py blatt.json ziel.png von bis [kante]   Zeile {f,e}
import json,sys,io,urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
L=json.load(open(sys.argv[1]));a,b=int(sys.argv[3]),int(sys.argv[4]);K=int(sys.argv[5]) if len(sys.argv)>5 else 78
def hol(u):
    for _ in range(2):
        try:
            im=Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u+('&' if '?' in u else '?')+f'width={K*2}',headers={'User-Agent':'Mozilla/5.0'}),timeout=40).read())).convert('RGB');im.thumbnail((K,K));return im
        except Exception:pass
I=list(range(a,min(b,len(L))));S=1250//(2*K+6);Hh=(len(I)-1)//S+1;B=Image.new('RGB',(S*(2*K+6),Hh*(K+2)),'white');d=ImageDraw.Draw(B);F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',12)
with ThreadPoolExecutor(16) as P:
    M=list(P.map(hol,[u for i in I for u in (L[i]['f'],L[i]['e'])]))
for n,i in enumerate(I):
    x,y=(n%S)*(2*K+6),n//S*(K+2)
    for j in (0,1):
        im=M[2*n+j]
        if im:B.paste(im,(x+j*K,y))
    d.line([x+2*K+2,y,x+2*K+2,y+K],fill='red',width=2);d.rectangle([x,y,x+27,y+13],fill='white');d.text((x+1,y),str(i),fill='red',font=F)
B.save(sys.argv[2]);print(B.size)
