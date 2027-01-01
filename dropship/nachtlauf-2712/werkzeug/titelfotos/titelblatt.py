# Kontaktbogen aus den lokalen Titelfotos: titelblatt.py liste.json ziel.png kante je_zeile von bis   (liste = Adressen oder Listen mit der Adresse vorn)
import sys,json,os
from PIL import Image,ImageDraw,ImageFont
L=[x if isinstance(x,str) else x[0] for x in json.load(open(sys.argv[1]))];z=sys.argv[2];s,n,a,b=map(int,sys.argv[3:7]);B='/tmp/claude-0/s/427061884732/scratchpad/bildmodell/bilder/';N={}
S=set(L[a:b])
for l in open('/tmp/claude-0/s/427061884732/scratchpad/gmc/frisch6.jsonl',encoding='utf8'):
    d=json.loads(l)
    if d['handle'] in S:N[d['handle']]=(d['id'].split('/')[-1],d['title'])
L=L[a:b];ft=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',9);hh=s+13;C=Image.new('RGB',(n*(s+2),-(-len(L)//n)*hh),'white');D=ImageDraw.Draw(C);fehlt=0
for i,h in enumerate(L):
    x,y=i%n*(s+2),i//n*hh;p=N.get(h)
    try:
        im=Image.open(B+p[0]+'.img').convert('RGB');im.thumbnail((s,s));C.paste(im,(x,y))
    except Exception:fehlt+=1
    D.text((x+1,y+s),f"{a+i} {(p or ('',h))[1]}"[:int(s/5.2)],fill='red',font=ft)
C.save(z);print(C.size,'ohne Bild',fehlt)
