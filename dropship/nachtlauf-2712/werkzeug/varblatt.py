# python3 varblatt.py vu.json ziel.png groesse spalten [handle-teil …] : je Auswahlwert das Variantenbild mit Namen
import sys,json,urllib.request,io,textwrap
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
A=json.load(open(sys.argv[1]));z,s,n=sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);W=sys.argv[5:]
A=[a for a in A if not W or any(w in a['h'] for w in W)]
def hol(u):
    try:return urllib.request.urlopen(urllib.request.Request((u+'&width=360' if '?' in u else u),headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read()
    except Exception:return None
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11);T=26
Z=[];
for a in A:Z.append(('T',a['t']));Z+=[('Z',a['B'][i:i+n]) for i in range(0,len(a['B']),n)]
H=sum(16 if k=='T' else s+T+4 for k,_ in Z);C=Image.new('RGB',(n*(s+4),H),'white');D=ImageDraw.Draw(C);y=0
U=[b[1] for k,v in Z if k=='Z' for b in v if b[1]]
with ThreadPoolExecutor(10) as E:M=dict(zip(U,E.map(hol,U)))
for k,v in Z:
    if k=='T':D.text((2,y+1),v,fill='red',font=F);y+=16;continue
    for c,(name,u) in enumerate(v):
        b=M.get(u)
        if b:im=Image.open(io.BytesIO(b)).convert('RGB');im.thumbnail((s,s));C.paste(im,(c*(s+4),y))
        D.multiline_text((c*(s+4)+1,y+s),'\n'.join(textwrap.wrap(name,max(8,s//6))[:2]),fill='black',font=F)
    y+=s+T+4
C.save(z);print(C.size)
