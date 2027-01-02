# Tafel zu Widersprüchen: python3 wiblatt.py wi1.json ziel.png regel:von-bis,regel:von-bis …   (150 px je Kachel, 8 je Zeile)
import json,sys,io,textwrap,urllib.request,concurrent.futures as cf
from PIL import Image,ImageDraw,ImageFont
Q,Z,W=sys.argv[1:4];O=json.load(open(Q));K=[]
for w in W.split(','):
    n,_,r=w.partition(':');a,_,b=(r or '0-16').partition('-')
    for j,x in enumerate(O.get(n,[])[int(a):int(b)]):K.append((n,int(a)+j,x))
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11);fb=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',11)
S,B,H=8,154,190;I=Image.new('RGB',(S*B,H*((len(K)+S-1)//S)),'white');D=ImageDraw.Draw(I)
def hol(x):
    try:
        u=x[3];u+=('&' if '?' in u else '?')+'width=200';im=Image.open(io.BytesIO(urllib.request.urlopen(u,timeout=20).read())).convert('RGB');im.thumbnail((150,132));return im
    except Exception as e:return None
with cf.ThreadPoolExecutor(24) as ex:B_=list(ex.map(lambda k:hol(k[2]),K))
for i,((n,j,x),im) in enumerate(zip(K,B_)):
    X,Y=(i%S)*B,(i//S)*H
    if im:I.paste(im,(X+(B-im.width)//2,Y+13))
    D.text((X+2,Y),f'{n} {j}',font=fb,fill='red')
    for k,l in enumerate(textwrap.wrap(x[2],25)[:3]):D.text((X+2,Y+147+k*13),l,font=f,fill='black')
I.save(Z);print(I.size,len(K))
