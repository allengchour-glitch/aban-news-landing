# python3 paare.py wahl.json ziel.png von bis groesse paare_je_zeile : altes Titelbild links, Vorschlag rechts
import sys,json,textwrap;from PIL import Image,ImageDraw,ImageFont
B='/tmp/claude-0/s/427061884732/scratchpad/bildmodell/gal_sb/';O=json.load(open(sys.argv[1]));a,b,s,sp=int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6]);O=O[a:b];F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',10);w=2*s+10;hh=s+15;C=Image.new('RGB',(sp*w,-(-len(O)//sp)*hh),'white');D=ImageDraw.Draw(C)
for k,o in enumerate(O):
    x,y=k%sp*w,k//sp*hh
    for j,m in enumerate((o['a'],o['b'])):
        try:im=Image.open(B+m['i']+'.img').convert('RGB');im.thumbnail((s,s));C.paste(im,(x+j*(s+2),y))
        except Exception:pass
    D.text((x+1,y+s+1),f"{a+k} {o['t']}"[:int(w/5.6)],fill='red',font=F)
C.save(sys.argv[2]);print(C.size)
