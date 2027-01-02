# Variantenfotos eines Artikels nebeneinander: python3 varblatt.py ziel.png kante handle…
import sys,subprocess,json,io,urllib.request,concurrent.futures as cf
from PIL import Image,ImageDraw,ImageFont
Z=sys.argv[1];K=int(sys.argv[2]);J=json.loads(subprocess.run(['node','hl/varbild.mjs']+sys.argv[3:],capture_output=True,text=True).stdout)
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',12);N=max(len(a['m']) for a in J);N=min(N,12);rows=[]
for a in J:
    for i in range(0,len(a['m']),N):rows.append((a['t'] if i==0 else '',a['m'][i:i+N]))
H=K+34;I=Image.new('RGB',((K+4)*N,H*len(rows)),'white');D=ImageDraw.Draw(I)
def hol(u):
    try:im=Image.open(io.BytesIO(urllib.request.urlopen(u+('&' if '?' in u else '?')+'width=500',timeout=20).read())).convert('RGB');im.thumbnail((K,K));return im
    except Exception:return None
A=[(r,c,m) for r,(t,ms) in enumerate(rows) for c,m in enumerate(ms)]
with cf.ThreadPoolExecutor(16) as ex:M=list(ex.map(lambda x:hol(x[2]['u']) if x[2]['u'] else None,A))
for (r,c,m),im in zip(A,M):
    if im:I.paste(im,(c*(K+4),r*H+34))
    D.text((c*(K+4)+2,r*H+18),m['i'][:int(K/7)],fill='red',font=F)
for r,(t,ms) in enumerate(rows):D.text((2,r*H+2),t,fill='blue',font=F)
I.save(Z);print(I.size)
