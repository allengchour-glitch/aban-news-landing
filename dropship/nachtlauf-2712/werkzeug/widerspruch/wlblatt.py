# Arbeitsliste als Tafel: python3 wlblatt.py wil.json ziel.png von bis   (oder Nummern 3,7,9)
import json,sys,io,textwrap,urllib.request,concurrent.futures as cf
from PIL import Image,ImageDraw,ImageFont
L=json.load(open(sys.argv[1]));Z=sys.argv[2]
K=L[int(sys.argv[3]):int(sys.argv[4])] if len(sys.argv)>4 else [L[int(x)] for x in sys.argv[3].split(',')]
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11);fb=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',12)
S,B,H,PH=8,154,207,152;I=Image.new('RGB',(S*B,H*((len(K)+S-1)//S)),'white');D=ImageDraw.Draw(I)
def hol(x):
    for _ in range(3):
        try:
            u=x['f'];u+=('&' if '?' in u else '?')+'width=240';im=Image.open(io.BytesIO(urllib.request.urlopen(u,timeout=20).read())).convert('RGB');im.thumbnail((151,PH));return im
        except Exception:pass
with cf.ThreadPoolExecutor(24) as ex:M=list(ex.map(hol,K))
for i,(x,im) in enumerate(zip(K,M)):
    X,Y=(i%S)*B,(i//S)*H
    if im:I.paste(im,(X+(B-im.width)//2,Y+14))
    D.text((X+2,Y),f"{x['n']}",font=fb,fill='red')
    for k,l in enumerate(textwrap.wrap(x['t'],24)[:3]):D.text((X+2,Y+PH+15+k*13),l,font=f,fill='black')
I.save(Z);print(I.size,len(K))
