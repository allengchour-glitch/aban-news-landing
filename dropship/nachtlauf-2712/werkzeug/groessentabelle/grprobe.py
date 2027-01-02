# Stichprobe: gelesene Tabelle neben dem Massbild. python3 hl/grprobe.py html.json tafelordner ziel.png anzahl saat
import json,re,random,glob,sys
from PIL import Image,ImageDraw,ImageFont
Q,T,Z,N,S=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5])
d=json.load(open(Q));random.seed(S);H=random.sample(list(d),min(N,len(d)))
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',12);I=Image.new('RGB',(1560,((N+2)//3)*330),'white');D=ImageDraw.Draw(I)
for k,h in enumerate(H):
    x=(k%3)*520;y=(k//3)*330;html=d[h]['html'];R=re.findall(r'<tr>(.*?)</tr>',html,re.S);B=[[re.sub('<[^>]+>','',c).strip() for c in re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>',r,re.S)] for r in R]
    D.text((x+4,y+2),h[:70],fill='blue',font=F)
    for i,r in enumerate(B):D.text((x+4,y+18+i*15),' | '.join(r)[:44],fill='black',font=F)
    fs=sorted(glob.glob(f'{T}/{h}__*.jpg'));best=None
    for f in fs:
        im=Image.open(f).convert('RGB');best=im;break
    if best:best.thumbnail((290,300));I.paste(best,(x+226,y+18))
I.save(Z);print(I.size,len(d))
