# Tafel der Verdachtsfälle: tpblatt.py aus.png von bis breite datei…
import sys,json
from PIL import Image,ImageDraw,ImageFont
z,v,b,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);L=[];g=set()
for f in sys.argv[5:]:
    for x in json.load(open(f)):
        if x['z']>3.2 and x['d']>1.4 and x['h'] not in g:g.add(x['h']);L.append(x)
json.dump(L,open('tp_alle.json','w'),ensure_ascii=False);print(len(L));L=L[v:b];K=150;F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',10)
S=Image.new('RGB',(n*(K+6),((len(L)+n-1)//n)*(K+36)),'white');d=ImageDraw.Draw(S)
for i,x in enumerate(L):
    X,Y=(i%n)*(K+6),(i//n)*(K+36)
    t=f"{i+v} {x['t']}";d.text((X,Y),t[:27],fill='blue',font=F);d.text((X,Y+11),t[27:54],fill='blue',font=F);d.text((X,Y+22),'? '+x['ist'],fill='red',font=F)
    try:im=Image.open('bilder/'+x['i']+'.img').convert('RGB');im.thumbnail((K,K));S.paste(im,(X,Y+34))
    except Exception:pass
S.save(z);print(S.size)
