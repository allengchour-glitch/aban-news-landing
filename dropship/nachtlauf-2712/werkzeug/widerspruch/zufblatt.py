# Kundensicht-Tafel: Foto, Titel, Preis, Auswahl, erster Satz   python3 zufblatt.py zuf1.json ziel.png von bis
import json,sys,io,re,urllib.request,textwrap
from PIL import Image,ImageDraw,ImageFont
Q,Z,a,b=sys.argv[1:5];A=json.load(open(Q))[int(a):int(b)]
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13);fb=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',13)
W,H=620,190;S=3;I=Image.new('RGB',(W*S,H*((len(A)+S-1)//S)),'white');D=ImageDraw.Draw(I)
def txt(h):
    t=re.sub(r'<!--.*?-->|<style.*?</style>',' ',h or '',flags=re.S);t=re.sub(r'<[^>]+>',' ',t);return re.sub(r'\s+',' ',t).strip()
for i,p in enumerate(A):
    X,Y=(i%S)*W,(i//S)*H
    try:
        u=p['featuredMedia']['preview']['image']['url'];u+=('&' if '?' in u else '?')+'width=300'
        im=Image.open(io.BytesIO(urllib.request.urlopen(u,timeout=20).read())).convert('RGB');im.thumbnail((176,176));I.paste(im,(X+4,Y+4))
    except Exception as e:D.text((X+6,Y+40),'kein Foto',font=f,fill='red')
    y=Y+4;x=X+186
    for l in textwrap.wrap(f"{int(a)+i} {p['title']}",54)[:2]:D.text((x,y),l,font=fb,fill='black');y+=17
    lo,hi=[p['priceRangeV2'][k]['amount'] for k in('minVariantPrice','maxVariantPrice')]
    D.text((x,y),f"CHF {lo}"+('' if lo==hi else f"–{hi}")+f" · {p['mediaCount']['count']} Fotos · {(p.get('category') or {}).get('fullName','?')[-38:]}",font=f,fill='#555');y+=17
    for o in p['options'][:2]:
        if o['name']=='Title':continue
        for l in textwrap.wrap(o['name']+': '+' ; '.join(v['name'] for v in o['optionValues']),58)[:2]:D.text((x,y),l,font=f,fill='#0645ad');y+=16
    for l in textwrap.wrap(txt(p['descriptionHtml']),58)[:max(1,(Y+H-6-y)//16)]:D.text((x,y),l,font=f,fill='#222');y+=16
I.save(Z);print(I.size)
