import json,sys,urllib.request,io,textwrap
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
O=json.load(open('landblatt.json'));F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11);s=118;N=14
W=Image.new('RGB',(N*s,len(O)*(s+62)),'white');d=ImageDraw.Draw(W)
def hol(u):
    try:return Image.open(io.BytesIO(urllib.request.urlopen(u).read())).convert('RGB')
    except Exception:return None
for r,k in enumerate(O):
    with ThreadPoolExecutor(8) as ex:B=list(ex.map(hol,[(p['featuredImage'] or {}).get('url','') for p in k['p']]))
    d.text((3,r*(s+62)),k['h'],fill='red',font=F)
    for i,p in enumerate(k['p']):
        y=r*(s+62)+13
        if B[i]:B[i].thumbnail((s-4,s-4));W.paste(B[i],(i*s+2,y))
        d.text((i*s+2,y+s-3),'\n'.join(textwrap.wrap(f"{i} {p['title']}",19)[:3])+f"\nCHF {p['priceRangeV2']['minVariantPrice']['amount']} · {p['variantsCount']['count']}",fill='black',font=F)
W.save(sys.argv[1])
