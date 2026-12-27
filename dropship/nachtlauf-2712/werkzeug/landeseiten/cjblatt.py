import json,sys,io,urllib.request
from PIL import Image,ImageDraw,ImageFont
# python cjblatt.py cj.json index ziel.png groesse : Foto je Ausführung des Lieferanten mit Namen
P=json.load(open(sys.argv[1]))[int(sys.argv[2])];s=int(sys.argv[4]);V=P['V'];N=1650//s;R=(len(V)+N-1)//N
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',12);W=Image.new('RGB',(N*s,R*(s+16)),'white');d=ImageDraw.Draw(W)
for i,v in enumerate(V):
    X,Y=(i%N)*s,(i//N)*(s+16)
    try:
        q=urllib.request.Request(v[1],headers={'User-Agent':'Mozilla/5.0'});im=Image.open(io.BytesIO(urllib.request.urlopen(q,timeout=20).read())).convert('RGB');g=im.size;im.thumbnail((s-4,s-4));W.paste(im,(X,Y))
    except Exception as e:g=str(e)[:20]
    d.text((X,Y+s-2),f'{i} {v[0]} {g[0] if isinstance(g,tuple) else g}'[:s//7],fill='red',font=F)
W.save(sys.argv[3]);print(W.size)
