# Live-Tabelle, neue Tabelle und Massbild nebeneinander: python3 hl/grsicht.py x_anders.json art ziel.png von bis
import json,re,glob,sys
from PIL import Image,ImageDraw,ImageFont
Q,ART,Z,V,N=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5])
d=json.load(open(Q));H=[h for h in d if d[h].get('art','fehlt')==ART][V:N];F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',12)
I=Image.new('RGB',(1560,((len(H)+1)//2)*300+4),'white');D=ImageDraw.Draw(I)
def tab(html):
    R=re.findall(r'<tr>(.*?)</tr>',html,re.S);return [[re.sub('<[^>]+>','',c).strip() for c in re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>',r,re.S)] for r in R]
for k,h in enumerate(H):
    x=(k%2)*780;y=(k//2)*300;a=d[h].get('alt') or tab(d[h]['html']);b=tab(d[h]['html']) if 'alt' in d[h] else []
    D.text((x+4,y+2),f'{V+k} {h[:80]}',fill='blue',font=F)
    D.text((x+4,y+16),'LIVE',fill='red',font=F);D.text((x+206,y+16),'NEU',fill='green',font=F)
    for i,r in enumerate(a[:9]):D.text((x+4,y+30+i*14),' | '.join(r)[:30],fill='black',font=F)
    for i,r in enumerate(b[:9]):D.text((x+206,y+30+i*14),' | '.join(r)[:30],fill='black',font=F)
    fs=[]
    for t in sorted(glob.glob('tafeln*')):fs+=sorted(glob.glob(f'{t}/{h}__*.jpg'))
    f=[q for q in fs if q.endswith('/'+(d[h].get('f') or '#'))] or fs
    if f:
        im=Image.open(f[0]).convert('RGB');im.thumbnail((370,280));I.paste(im,(x+406,y+16))
I.save(Z);print(I.size,len(H),len([1 for h in d if d[h].get('art','fehlt')==ART]))
