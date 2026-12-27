import json,sys,io,urllib.request,textwrap
from PIL import Image,ImageDraw,ImageFont
L=json.load(open(sys.argv[1]));s=int(sys.argv[3]);N=1650//s;F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',10);R=(len(L)+N-1)//N;W=Image.new('RGB',(N*s,R*(s+34)),'white');d=ImageDraw.Draw(W)
for i,(h,t,u) in enumerate(L):
    X,Y=(i%N)*s,(i//N)*(s+34)
    try:
        im=Image.open(io.BytesIO(urllib.request.urlopen(u+('&' if '?' in u else '?')+'width=320').read())).convert('RGB');im.thumbnail((s-4,s-4));W.paste(im,(X,Y))
    except Exception:pass
    for k,q in enumerate(textwrap.wrap(f'{i} {t}',s//6)[:3]):d.text((X,Y+s-3+k*11),q,fill='black',font=F)
W.save(sys.argv[2]);print(W.size)
