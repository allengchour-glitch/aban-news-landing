# Galerien der gewaehlten Artikel nebeneinander: python3 valgal.py
import json,os,subprocess,concurrent.futures as cf,sys
from PIL import Image,ImageDraw,ImageFont
D0=json.load(open('val/dat.json'));RAUS={32,36,64,73,95,97,102,105,123,124,130,138,141,148,150,151,162}
L=[d for d in D0 if d['n'] not in RAUS];s=148;K=6;os.makedirs('val/g',exist_ok=True)
def hol(a):
    z,u=a
    if not os.path.exists(z) or os.path.getsize(z)<400:subprocess.run(['curl','-sL','--max-time','40','-o',z,u+('&' if '?' in u else '?')+'width=300&format=jpg'])
with cf.ThreadPoolExecutor(14) as ex:list(ex.map(hol,[(f"val/g/{d['n']}_{i}.jpg",u) for d in L for i,u in enumerate(d['bilder'][:K])]))
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',12)
for b in range(0,len(L),28):
    T=L[b:b+28];h=s+18;W=K*(s+2)+14;C=Image.new('RGB',(2*W,14*h),'white');D=ImageDraw.Draw(C)
    for j,d in enumerate(T):
        x0=(j//14)*W;y0=(j%14)*h;D.text((x0+2,y0+s+2),f"{d['n']} {d['titel'][:70]}  ({len(d['bilder'])} Bilder)",fill='red',font=F)
        for i in range(min(K,len(d['bilder']))):
            try:im=Image.open(f"val/g/{d['n']}_{i}.jpg").convert('RGB');im.thumbnail((s,s));C.paste(im,(x0+i*(s+2),y0))
            except Exception:pass
    C.save(f'val/gal{b//28}.png');print(C.size,len(T))
