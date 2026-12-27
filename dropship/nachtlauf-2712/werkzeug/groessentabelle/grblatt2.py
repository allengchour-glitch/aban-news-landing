# python3 grblatt2.py gr_neu.json ziel.png N seed : Tafel neben fertiger Tabelle
import json,re,sys,random
from PIL import Image,ImageDraw,ImageFont
R=json.load(open(sys.argv[1],encoding='utf8'));random.seed(int(sys.argv[4]));H=random.sample(sorted(R),min(int(sys.argv[3]),len(R)))
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',10);W,HH=620,232;B=Image.new('RGB',(3*W,((len(H)+2)//3)*HH),'white');d=ImageDraw.Draw(B)
for i,h in enumerate(H):
    x,y=i%3*W,i//3*HH;im=Image.open('tafeln/'+R[h]['f']).convert('RGB');im.thumbnail((330,HH-18));B.paste(im,(x,y+14));d.text((x+2,y),f'{i} {h[:60]}',fill='red',font=F)
    z=re.findall(r'<tr>(.*?)</tr>',R[h]['html'],re.S)
    for k,r in enumerate(z[:13]):d.text((x+336,y+16+k*14),' | '.join(re.sub(r'<[^>]+>','',c) for c in re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>',r,re.S)),fill='blue' if k else 'black',font=F)
B.save(sys.argv[2]);print(B.size,len(H))
