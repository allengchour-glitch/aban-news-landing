import json,sys,os,subprocess,textwrap,concurrent.futures as cf
from PIL import Image,ImageDraw,ImageFont
K=json.load(open('val/kand.json'));os.makedirs('val/b',exist_ok=True);s=160;N=12
def hol(x):
    z=f"val/b/{x['i']}.jpg"
    if not os.path.exists(z) or os.path.getsize(z)<500:subprocess.run(['curl','-sL','--max-time','40','-o',z,x['u']+('&' if '?' in x['u'] else '?')+f'width=320&format=jpg'])
    return z
with cf.ThreadPoolExecutor(12) as ex:list(ex.map(hol,[x for L in K.values() for x in L]))
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11)
def blatt(keys,ziel):
    R=[(k,K[k][i:i+N],i) for k in keys for i in range(0,len(K[k]),N)];h=s+30;C=Image.new('RGB',(N*(s+4),len(R)*h),'white');D=ImageDraw.Draw(C)
    for r,(k,L,o) in enumerate(R):
        for c,x in enumerate(L):
            try:im=Image.open(f"val/b/{x['i']}.jpg").convert('RGB');im.thumbnail((s,s));C.paste(im,(c*(s+4),r*h))
            except Exception:pass
            D.text((c*(s+4)+1,r*h+s),f"{k}{o+c}",fill='red',font=F);D.text((c*(s+4)+1,r*h+s+13),x['t'][:24],fill='black',font=F)
    C.save(ziel);print(ziel,C.size)
ks=list(K)
for i in range(0,len(ks),4):blatt(ks[i:i+4],f'val/bl{i//4}.png')
