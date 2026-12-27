# python3 blatt.py liste.json ziel.png start anzahl [spalten] [groesse]: Kontaktbogen Titelbild + Nummer + Titel (3 Zeilen) aus Handles
import sys,json,textwrap
from PIL import Image,ImageDraw,ImageFont
B='/tmp/claude-0/s/427061884732/scratchpad/bildmodell/';H=json.load(open(sys.argv[1]));z=sys.argv[2];a,n=int(sys.argv[3]),int(sys.argv[4]);sp=int(sys.argv[5]) if len(sys.argv)>5 else 10;s=int(sys.argv[6]) if len(sys.argv)>6 else 180
A={}
for l in open(B+'aktiv.jsonl',encoding='utf8'):
    p=json.loads(l);A[p['handle']]=p
H=[h[0] if isinstance(h,list) else h['h'] if isinstance(h,dict) else h for h in H][a:a+n];F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',12);hh=s+48;C=Image.new('RGB',(sp*(s+6),-(-len(H)//sp)*hh),'white');D=ImageDraw.Draw(C)
for i,h in enumerate(H):
    x,y=i%sp*(s+6),i//sp*hh;p=A.get(h)
    if not p:D.text((x,y+s),f'{a+i} fehlt {h[:20]}',fill='red',font=F);continue
    try:im=Image.open(B+'bilder/'+p['id'].split('/')[-1]+'.img').convert('RGB');im.thumbnail((s,s));C.paste(im,(x,y))
    except Exception as e:D.text((x,y),'kein Bild',fill='red',font=F)
    for k,t in enumerate(textwrap.wrap(f"{a+i} "+p['title'],width=int(s/6.9))[:3]):D.text((x+1,y+s+1+k*15),t,fill='red' if k==0 else 'black',font=F)
C.save(z);print(C.size,len(H))
