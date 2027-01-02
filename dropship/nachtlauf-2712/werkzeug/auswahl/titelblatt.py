# Titelfotos als Blatt: python3 titelblatt.py blatt.json ziel.png von bis [kante] ; Zeile {h,t,f}
import json,sys,io,urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
L=json.load(open(sys.argv[1]));a,b=int(sys.argv[3]),int(sys.argv[4]);K=int(sys.argv[5]) if len(sys.argv)>5 else 157
def hol(i):
    try:
        u=L[i]['f'];u+=('&' if '?' in u else '?')+f'width={K*2}'
        im=Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=40).read())).convert('RGB');im.thumbnail((K,K));return i,im
    except Exception:return i,None
I=list(range(a,min(b,len(L))));S=1256//K;Hh=(len(I)-1)//S+1;B=Image.new('RGB',(S*K,Hh*K),'white');d=ImageDraw.Draw(B)
try:F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',13)
except Exception:F=None
with ThreadPoolExecutor(8) as P:
    for n,(i,im) in enumerate(P.map(hol,I)):
        x,y=(n%S)*K,n//S*K
        if im:B.paste(im,(x,y))
        d.rectangle([x,y,x+28,y+15],fill='white');d.text((x+2,y),str(i),fill='red',font=F)
B.save(sys.argv[2]);print(B.size)
