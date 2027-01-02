# Bildtafel eines Ordners: python3 fotoblatt.py ordner ziel.png kante je_zeile [muster]
import glob,os,sys
from PIL import Image,ImageDraw,ImageFont
o,z,K,n=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);M=sys.argv[5] if len(sys.argv)>5 else ''
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11);L=[p for p in sorted(glob.glob(o+'/*.jpg')) if M in p]
S=Image.new('RGB',(n*(K+6),((len(L)+n-1)//n)*(K+20)),'white');d=ImageDraw.Draw(S)
for i,p in enumerate(L):
    X,Y=(i%n)*(K+6),(i//n)*(K+20);b=os.path.basename(p)[:-4].split('__');d.text((X,Y),(b[0][:12]+' '+' '.join(b[1:]))[:K//6],fill='red',font=F);im=Image.open(p).convert('RGB');im.thumbnail((K,K));S.paste(im,(X,Y+14))
S.save(z);print(S.size,len(L))
