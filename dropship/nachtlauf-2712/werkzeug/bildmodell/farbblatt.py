# Tafel: Lieferantenfoto | Titelfoto | Vorschlag: python3 farbblatt.py ziel.json bildordner aus.png von bis [spalten]
import json,sys
from PIL import Image,ImageDraw,ImageFont
Q,B,Z,v,b=sys.argv[1:6];n=int(sys.argv[6]) if len(sys.argv)>6 else 4;L=json.load(open(Q))[int(v):int(b)];K=128;F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',10)
W=3*K+14;H=K+28;S=Image.new('RGB',(n*W,((len(L)+n-1)//n)*H),'white');d=ImageDraw.Draw(S)
for i,x in enumerate(L):
    X,Y=(i%n)*W,(i//n)*H;d.text((X,Y),f"{i+int(v)} {x['t']}"[:64],fill='blue',font=F);d.text((X,Y+12),f"{x['k']} | s {x['s0']}>{x['sb']} f {x['f0']}>{x['fb']} | Foto {x['b']}"[:70],fill='red',font=F)
    for j,k in enumerate((x['c'],x['a'],x['n'])):
        try:im=Image.open(f'{B}/{k}.img').convert('RGB');im.thumbnail((K,K));S.paste(im,(X+j*(K+3),Y+25))
        except Exception as e:pass
S.save(Z);print(S.size,len(L))
