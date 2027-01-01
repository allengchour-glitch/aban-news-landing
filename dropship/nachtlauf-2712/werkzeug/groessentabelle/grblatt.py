import json,sys,random
from PIL import Image,ImageDraw,ImageFont
Q,Z,N,SEED=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);R=json.load(open(Q,encoding='utf8'));random.seed(SEED);H=random.sample(sorted(R),min(N,len(R)))
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',10);W,HH=620,250;B=Image.new('RGB',(3*W,((len(H)+2)//3)*HH),'white');d=ImageDraw.Draw(B)
for i,h in enumerate(H):
    x,y=i%3*W,i//3*HH;r=R[h];im=Image.open('tafeln/'+r['f']).convert('RGB');im.thumbnail((330,HH-18));B.paste(im,(x,y+14));d.text((x+2,y),f'{i} {h[:60]}',fill='red',font=F)
    d.text((x+336,y+16),' | '.join(['Gr']+[k[:9] for k in r['kopf']]),fill='black',font=F)
    for k,z in enumerate(r['zeilen'][:12]):d.text((x+336,y+32+k*14),' | '.join(z),fill='blue',font=F)
B.save(Z);print(B.size)
