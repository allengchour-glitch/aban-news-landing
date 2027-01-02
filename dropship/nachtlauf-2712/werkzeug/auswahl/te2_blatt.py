# Titelfoto | Foto der vorgewählten Ausführung: python3 te2_blatt.py te2_blatt.json prefix von bis
import json,sys,io,urllib.request,concurrent.futures as cf
from PIL import Image,ImageDraw,ImageFont
L=json.load(open(sys.argv[1]));a,b=int(sys.argv[3]),int(sys.argv[4]);Z=L[a:b];K=122;f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',9)
def hol(u):
    if not u:return None
    try:im=Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u+('&' if '?' in u else '?')+'width=260',headers={'User-Agent':'Mozilla/5.0'}),timeout=40).read())).convert('RGB');im.thumbnail((K,K));return im
    except Exception:return None
with cf.ThreadPoolExecutor(16) as ex:M=list(ex.map(hol,[u for x in Z for u in (x['fu'],x['eu'])]))
SP,ZE=5,14
for s in range(0,len(Z),SP*ZE):
    T=Z[s:s+SP*ZE];H=K+37;I=Image.new('RGB',(1260,((len(T)-1)//SP+1)*H),'white');D=ImageDraw.Draw(I)
    for i,x in enumerate(T):
        X=(i%SP)*252;Y=(i//SP)*H
        for k in (0,1):
            m=M[2*(s+i)+k]
            if m:I.paste(m,(X+k*(K+3),Y))
        D.rectangle((X,Y,X+24,Y+11),fill='white');D.text((X+1,Y),str(a+s+i),fill=(220,0,0),font=f);D.text((X+1,Y+K+1),x['t'][:46],fill='black',font=f)
        D.text((X+1,Y+K+12),f"{x['fak']} von: {x['von'][:36]}",fill=(0,90,160),font=f);D.text((X+1,Y+K+23),f"zu: {x['zu'][:42]}",fill=(0,120,0),font=f)
    p=f'{sys.argv[2]}_{(a+s)//(SP*ZE)}.png';I.save(p);print(p,I.size,a+s,a+s+len(T)-1)
