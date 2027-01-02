# ../ocrv/bin/python3 bilderblatt.py aus.json ziel.png spalten kante
import json,sys,io,urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
U=json.load(open(sys.argv[1]));n=int(sys.argv[3]);k=int(sys.argv[4])
def lad(u):
    for _ in range(3):
        try:return Image.open(io.BytesIO(urllib.request.urlopen(u[1]+('&' if '?' in u[1] else '?')+f'width={k*2}',timeout=30).read())).convert('RGB')
        except Exception as e:f=e
    print('FEHLT',u[0],f);return Image.new('RGB',(k,k),'grey')
with ThreadPoolExecutor(8) as P:B=list(P.map(lad,U))
W=Image.new('RGB',(n*(k+8),((len(U)+n-1)//n)*(k+20)),'white');D=ImageDraw.Draw(W)
for i,(u,im) in enumerate(zip(U,B)):
    im.thumbnail((k,k));x,y=i%n*(k+8),i//n*(k+20);W.paste(im,(x,y+16));D.text((x+2,y+2),f'{i} {u[0]}',fill='red')
W.save(sys.argv[2]);print(W.size)
