import json,urllib.request,io,textwrap
from PIL import Image,ImageDraw,ImageFont
O=[o for o in json.load(open('gmclese.json')) if o.get('x') and o['x']['s']=='ACTIVE' and o['code'] in('image_unwanted_overlays','image_link_internal_error','image_link_slow_crawl','image_too_small')]
S={}
for o in O:S.setdefault((o['x']['h'],o['x']['img']),o)
L=list(S.values());print(len(O),len(L));F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11);N=6;s=300
W=Image.new('RGB',(N*s,((len(L)+N-1)//N)*(s+44)),'white');d=ImageDraw.Draw(W)
for i,o in enumerate(L):
    x,y=(i%N)*s,(i//N)*(s+44)
    try:
        im=Image.open(io.BytesIO(urllib.request.urlopen(o['x']['img']+'&width=500').read())).convert('RGB');im.thumbnail((s-6,s-6));W.paste(im,(x+3,y+40))
    except Exception as e:d.text((x,y+60),str(e)[:40],fill='red')
    d.text((x+3,y+2),f"{i} {o['code'][6:22]} {o['x'].get('w')}x{o['x'].get('h2')}",fill='red',font=F);d.text((x+3,y+15),'\n'.join(textwrap.wrap(o['x']['t']+' / '+o['x']['vt'],48)[:2]),fill='black',font=F)
W.save('gmcbild.png')
for i,o in enumerate(L):print(i,o['code'],o['x']['h'],'|',o['x']['vt'],'|',o['x']['img'].split('/')[-1][:60])
