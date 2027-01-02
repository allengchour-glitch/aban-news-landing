# Ausführungsfotos gross: python3 vzoom.py feldbild.json ziel.png kante artikel:von-bis …
import json,sys,io,urllib.request
from PIL import Image,ImageDraw
D=json.load(open(sys.argv[1]));K=int(sys.argv[3]);B=[]
for a in sys.argv[4:]:
    i,_,r=a.partition(':');V=D[int(i)]['v']
    u,w=(map(int,r.split('-')) if r else (0,len(V)-1))
    for j in range(u,w+1):
        x=V[j];url=next((y for y in (x if isinstance(x,list) else x.values()) if isinstance(y,str) and y.startswith('http')),None)
        if not url:continue
        im=Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=40).read())).convert('RGB');im.thumbnail((K,K));B.append((f'{i}.{j}',im))
S=1260//K;H=(len(B)-1)//S+1;I=Image.new('RGB',(S*K,H*K),'white');d=ImageDraw.Draw(I)
for n,(t,im) in enumerate(B):I.paste(im,((n%S)*K,n//S*K));d.text(((n%S)*K+2,n//S*K+2),t,fill='red')
I.save(sys.argv[2]);print(I.size,len(B))
