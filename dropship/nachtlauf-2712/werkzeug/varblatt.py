# python3 varblatt.py karte.json ziel.png [spalten] [groesse] : Fotos der Auswahlwerte mit Namen
import json,sys,urllib.request,io,concurrent.futures as cf
from PIL import Image,ImageDraw
Q,Z=sys.argv[1:3];S=int(sys.argv[3]) if len(sys.argv)>3 else 9;G=int(sys.argv[4]) if len(sys.argv)>4 else 150
D=json.load(open(Q,encoding='utf8'));L=[]
for n,(h,x) in enumerate(D.items()):
    L.append(('T',f'[{n}] {h[:60]} | {x["t"][:60]}'))
    for k,w in enumerate(x['w']):L.append(('B',f'{k} {w[0][:26]} {w[2]}',w[1]))
def hol(u):
    if not u:return None
    try:
        im=Image.open(io.BytesIO(urllib.request.urlopen(u+('&' if '?' in u else '?')+f'width={G*2}',timeout=30).read())).convert('RGB');im.thumbnail((G,G));return im
    except Exception:return None
with cf.ThreadPoolExecutor(12) as p:I=list(p.map(lambda l:hol(l[2]) if l[0]=='B' else None,L))
y=0;x=0;P=[]
for l in L:
    if l[0]=='T':
        if x:y+=G+16;x=0
        P.append((0,y));y+=14
    else:
        if x==S:y+=G+16;x=0
        P.append((x*(G+6),y));x+=1
H=y+G+18;B=Image.new('RGB',(S*(G+6),H),'white');d=ImageDraw.Draw(B)
for l,(a,b),im in zip(L,P,I):
    if l[0]=='T':d.text((a+2,b+1),l[1],fill='black')
    else:
        if im:B.paste(im,(a,b+12))
        d.text((a+2,b),l[1],fill='red')
B.save(Z);print(B.size)
