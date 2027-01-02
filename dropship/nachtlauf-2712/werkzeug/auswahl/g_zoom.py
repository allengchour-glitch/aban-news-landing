# Einzelne Galeriefotos gross: python3 g_zoom.py galerie.json ziel.png kante i.j,i.j…
import json,io,urllib.request,sys,concurrent.futures as cf
from PIL import Image,ImageDraw,ImageFont
L=json.load(open(sys.argv[1]));K=int(sys.argv[3]);P=[tuple(map(int,x.split('.'))) for x in sys.argv[4].split(',')];S=1260//(K+2)
def hol(p):
    i,j=p;u=L[i]['m'][j]['u']
    try:im=Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u+('&' if '?' in u else '?')+'width=900',headers={'User-Agent':'Mozilla/5.0'}),timeout=40).read())).convert('RGB');im.thumbnail((K,K));return im
    except Exception as e:return None
with cf.ThreadPoolExecutor(12) as ex:M=list(ex.map(hol,P))
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',13);W=Image.new('RGB',(1260,((len(P)-1)//S+1)*(K+2)),'white');d=ImageDraw.Draw(W)
for n,(p,im) in enumerate(zip(P,M)):
    a=(n%S)*(K+2);b=(n//S)*(K+2)
    if im:W.paste(im,(a,b))
    d.rectangle((a,b,a+46,b+16),fill='white');d.text((a+2,b+1),f'{p[0]}.{p[1]}',fill=(220,0,0),font=f)
W.save(sys.argv[2]);print(W.size)
