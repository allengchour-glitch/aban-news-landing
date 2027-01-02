# Tafel aus hl/wahlbild.mjs: python3 hl/wahltafel.py ein.json ziel.png kante
import json,sys,io,urllib.request,concurrent.futures as cf
from PIL import Image,ImageDraw,ImageFont
A=json.load(open(sys.argv[1]));K=int(sys.argv[3]);F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',12)
def hol(x):
    if not x[1]:return None
    u=x[1]+('&' if '?' in x[1] else '?')+'width=%d'%(K*2)
    for _ in range(3):
        try:return Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read())).convert('RGB')
        except Exception:pass
with cf.ThreadPoolExecutor(12) as p:B=list(p.map(hol,A))
n=1260//(K+3);H=K+18;I=Image.new('RGB',(1260,((len(A)+n-1)//n)*H),'white');D=ImageDraw.Draw(I)
for i,((t,u),b) in enumerate(zip(A,B)):
    X,Y=(i%n)*(K+3),(i//n)*H
    if b:b.thumbnail((K,K));I.paste(b,(X,Y+15))
    D.text((X+2,Y),t[:int(K/7)],fill='red',font=F)
I.save(sys.argv[2]);print(I.size,len(A))
