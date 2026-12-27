import json,subprocess,sys
from PIL import Image,ImageDraw,ImageFont
D={d['n']:d for d in json.load(open('val/dat.json'))}
s=int(sys.argv[2]);W=[tuple(map(int,x.split(':'))) for x in sys.argv[3:]];K=int(2500/s);C=Image.new('RGB',(K*s,((len(W)-1)//K+1)*(s+16)),'white');Z=ImageDraw.Draw(C);F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13)
for k,(n,i) in enumerate(W):
    if i>=len(D[n]['bilder']):continue
    u=D[n]['bilder'][i];f=f'val/z_{n}_{i}.jpg';subprocess.run(['curl','-sL','-o',f,u+('&' if '?' in u else '?')+'width=700&format=jpg'])
    try:im=Image.open(f).convert('RGB')
    except Exception:continue
    im.thumbnail((s,s));C.paste(im,((k%K)*s,(k//K)*(s+16)));Z.text(((k%K)*s+2,(k//K)*(s+16)+s),f'{n}:{i}',fill='red',font=F)
C.save(sys.argv[1]);print(C.size)
