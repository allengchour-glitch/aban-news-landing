# python3 uhrzoom.py liste.json ziel.png groesse spalten nummern : Titelbild, Mitte vergroessert
import json,sys,io,urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
L=json.load(open(sys.argv[1]));z,s,sp=sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);N=[int(x) for x in sys.argv[5].split(',')];U=json.load(open('uhr_url.json'))
def hol(n):
    try:
        im=Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(U[L[n]],headers={'User-Agent':'Mozilla/5.0'}),timeout=40).read())).convert('RGB')
        w,h=im.size;q=int(min(w,h)*.72);x,y=(w-q)//2,(h-q)//2;return im.crop((x,y,x+q,y+q)).resize((s,s),Image.LANCZOS)
    except Exception:return None
with ThreadPoolExecutor(12) as E:B=list(E.map(hol,N))
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',14);r=(len(N)+sp-1)//sp;C=Image.new('RGB',(sp*(s+3),r*(s+3)),'white');D=ImageDraw.Draw(C)
for k,im in enumerate(B):
    x,y=(k%sp)*(s+3),(k//sp)*(s+3)
    if im:C.paste(im,(x,y))
    D.rectangle((x,y,x+32,y+16),fill='white');D.text((x+2,y),str(N[k]),fill='red',font=F)
C.save(z);print(C.size)
