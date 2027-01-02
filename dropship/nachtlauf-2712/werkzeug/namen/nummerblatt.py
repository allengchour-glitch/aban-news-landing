# Fototafel mit eigener Nummer: nummerblatt.py liste.json ziel.png von bis kante spalten
import json,sys,io,urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
L=json.load(open(sys.argv[1]))[int(sys.argv[3]):int(sys.argv[4])];K=int(sys.argv[5]);S=int(sys.argv[6])
def hol(x):
    try:
        u=x['f'];im=Image.open(io.BytesIO(urllib.request.urlopen(u+('&' if '?' in u else '?')+f'width={K*2}',timeout=20).read())).convert('RGB');im.thumbnail((K,K));return im
    except Exception as e:return None
with ThreadPoolExecutor(12) as p:B=list(p.map(hol,L))
Z=(len(L)+S-1)//S;T=Image.new('RGB',(S*K,Z*K),'white');D=ImageDraw.Draw(T)
for n,(x,im) in enumerate(zip(L,B)):
    X,Y=n%S*K,n//S*K
    if im:T.paste(im,(X,Y))
    s=str(x['i']);D.rectangle((X,Y,X+7*len(s)+3,Y+12),fill='white');D.text((X+2,Y),s,fill=(220,0,0))
T.save(sys.argv[2]);print(T.size)
