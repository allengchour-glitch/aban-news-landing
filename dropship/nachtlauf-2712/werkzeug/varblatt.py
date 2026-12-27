# Bild je Ausfuehrung: python3 varblatt.py ziel.png groesse handle …   (liest live ueber varbild.json von varjson.mjs)
import sys,json,urllib.request,io,textwrap,subprocess
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
z,s,H=sys.argv[1],int(sys.argv[2]),sys.argv[3:]
J=json.loads(subprocess.run(['/opt/node22/bin/node','varjson.mjs']+H,capture_output=True,text=True).stdout)
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11);N=max(4,min(12,1500//(s+4)))
def hol(u):
    if not u:return None
    for _ in range(2):
        try:return Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u+('&' if '?' in u else '?')+f'width={s*2}',headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read())).convert('RGB')
        except Exception:pass
import os,re
GR=re.compile(r'^(?:[2-9]?X{0,4}[SML]|XS|XXS|\d{2,3}(?:[.,]\d)?(?: ?cm)?|(?:EU )?\d{2}(?:[-–]\d{2})?|\d{2,3} ?[×x] ?\d{2,3} ?cm|\d{1,2} ?[TMY]|\d+[-–]\d+ .*|Fb|Einheitsgrösse)$')
A=[]
for x in J:
    ges=set()
    for v in x['v']:
        if os.environ.get('EINMAL'):
            k=' / '.join(t for t in v['t'].split(' / ') if not GR.match(t.strip()));
            if k in ges:continue
            ges.add(k);v={**v,'t':k or v['t']}
        A.append((x['h'],v))
with ThreadPoolExecutor(12) as P:R=list(P.map(lambda a:hol(a[1]['b']),A))
rows=0;pos=[];last=None;c=0
for h,v in A:
    if h!=last or c==N:rows+=1;c=0;last=h
    pos.append((c,rows-1));c+=1
C=Image.new('RGB',(N*(s+4),rows*(s+34)),'white');D=ImageDraw.Draw(C)
for (h,v),im,(c,r) in zip(A,R,pos):
    x,y=c*(s+4),r*(s+34)
    if im:im.thumbnail((s,s));C.paste(im,(x,y))
    for i,q in enumerate(textwrap.wrap(f"{v['i']}: {v['t']}",max(10,s//6))[:2]):D.text((x+1,y+s+2+i*13),q,fill='black' if im else 'red',font=F)
C.save(z);print(C.size)
