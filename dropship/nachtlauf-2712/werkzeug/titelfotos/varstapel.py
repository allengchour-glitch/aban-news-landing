# mehrere Artikel untereinander: python3 varstapel.py ziel.png kante je_zeile handle…
import sys,subprocess,os
from PIL import Image,ImageDraw
z,k,j=sys.argv[1:4];H=sys.argv[4:];B=[];env=dict(os.environ,EINZEL='1')
P=[]
for i,h in enumerate(H):
    f=f'/tmp/claude-0/s/427061884732/scratchpad/gmc/vs_{os.getpid()}_{i}.png';P.append((h,f,subprocess.Popen([sys.executable,'varbild.py',f,k,j,h],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)))
for h,f,p in P:
    p.wait()
    if os.path.exists(f): B.append((h,Image.open(f).convert('RGB')));os.remove(f)
W=max(b.width for _,b in B);Y=sum(b.height+14 for _,b in B);o=Image.new('RGB',(W,Y),'white');d=ImageDraw.Draw(o);y=0
for n,(h,b) in enumerate(B): d.text((2,y+1),f'## {n} {h[:70]}',fill='blue');o.paste(b,(0,y+14));y+=b.height+14
o.save(z);print(o.size,len(B))
