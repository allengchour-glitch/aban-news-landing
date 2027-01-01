import json,sys
from PIL import Image,ImageDraw,ImageFont
A=json.load(open('drohnen_a.json',encoding='utf8'));mode=sys.argv[1];von,bis=int(sys.argv[2]),int(sys.argv[3]);aus=sys.argv[4]
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13)
def bild(i,j,s):
    try:im=Image.open(f'dr/{i}_{j}.img').convert('RGBA')
    except Exception:return Image.new('RGB',(s,s),'#ddd')
    b=Image.new('RGBA',im.size,'white');im=Image.alpha_composite(b,im).convert('RGB');im.thumbnail((s,s));c=Image.new('RGB',(s,s),'white');c.paste(im,((s-im.width)//2,(s-im.height)//2));return c
if mode=='titel':
    I=list(range(von,min(bis,len(A))));sp=10;s=186;z=(len(I)+sp-1)//sp;C=Image.new('RGB',(sp*(s+4),z*(s+40)),'white');D=ImageDraw.Draw(C)
    for n,i in enumerate(I):
        x,y=n%sp*(s+4),n//sp*(s+40);C.paste(bild(i,0,s),(x,y));D.text((x+2,y+s+1),f'{i}',fill='red',font=F);t=A[i]['title'];D.text((x+26,y+s+1),t[:22],fill='black',font=F);D.text((x+2,y+s+17),t[22:46],fill='black',font=F)
else:
    I=[int(x) for x in sys.argv[5].split(',')] if len(sys.argv)>5 else list(range(von,min(bis,len(A))));s=int(sys.argv[6]) if len(sys.argv)>6 else 150;m=12;C=Image.new('RGB',(m*(s+3)+34,len(I)*(s+4)),'white');D=ImageDraw.Draw(C)
    for n,i in enumerate(I):
        D.text((2,n*(s+4)+4),str(i),fill='red',font=F)
        for j in range(min(m,len(A[i]['media']['nodes']))):
            C.paste(bild(i,j,s),(34+j*(s+3),n*(s+4)));D.text((36+j*(s+3),n*(s+4)+1),str(j),fill='red',font=F)
C.save(aus);print(C.size)
