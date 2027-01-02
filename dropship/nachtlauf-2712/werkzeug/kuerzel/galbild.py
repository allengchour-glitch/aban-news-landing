# ganze Galerie eines Artikels: python3 galbild.py ziel.png kante handle… (ruft node hl/gal.mjs)
import sys,subprocess,json,io,urllib.request
from PIL import Image,ImageDraw,ImageFont
Z,K=sys.argv[1],int(sys.argv[2]);J=json.loads(subprocess.run(['node','hl/gal.mjs']+sys.argv[3:],capture_output=True,text=True).stdout);F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',12);n=1240//(K+3);R=[]
for a in J:
    R.append((a['h'],a['t'],[(m['i'],m['u']) for m in a['m']]))
H=sum(18+((len(m)+n-1)//n)*(K+3) for _,_,m in R);I=Image.new('RGB',(1240,H),'white');D=ImageDraw.Draw(I);y=0
for h,t,m in R:
    D.text((2,y+2),f'{t} ({h[-40:]})',fill='blue',font=F);y+=18
    for k,(i,u) in enumerate(m):
        X,Y=(k%n)*(K+3),y+(k//n)*(K+3)
        try:
            im=Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u+('&' if '?' in u else '?')+f'width={K*2 if K<300 else 1000}',headers={'User-Agent':'Mozilla/5.0'}),timeout=25).read())).convert('RGB');im.thumbnail((K,K),Image.LANCZOS);I.paste(im,(X,Y))
        except Exception:pass
        D.rectangle((X,Y,X+22,Y+14),fill='white');D.text((X+2,Y),str(k),fill='red',font=F)
    y+=((len(m)+n-1)//n)*(K+3)
I.save(Z);print(I.size)
