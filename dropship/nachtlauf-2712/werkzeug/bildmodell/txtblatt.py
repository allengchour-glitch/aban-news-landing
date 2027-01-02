# Paare altes | neues Titelfoto: python3 skripte/txtblatt.py txt_wahl.json txtb ziel.png von bis
import json,sys
from PIL import Image,ImageDraw,ImageFont
Q,B,Z,v,b=sys.argv[1:6];v,b=int(v),int(b);L=json.load(open(Q))[v:b];K=116;n=7;F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',10);W=2*K+10;H=K+15;S=Image.new('RGB',(n*W,-(-len(L)//n)*H),'white');d=ImageDraw.Draw(S)
for i,x in enumerate(L):
    X,Y=i%n*W,i//n*H;d.text((X,Y),f"{i+v} {x['t']}"[:41],fill='blue',font=F)
    for j,k in enumerate((x['a']['i'],x['b']['i'])):
        try:im=Image.open(f'{B}/{k}.img').convert('RGB');im.thumbnail((K,K));S.paste(im,(X+j*(K+2),Y+13))
        except Exception:pass
S.save(Z);print(S.size,len(L))
