import json,io,urllib.request,subprocess,random
from PIL import Image,ImageDraw
from concurrent.futures import ThreadPoolExecutor
H=json.load(open('tast2.json'));random.seed(3);X=set(random.sample(H,20));R=[h for h in H if h not in X]
def lad(h):
    try:
        L=json.loads(subprocess.run(['/opt/node22/bin/node','medl.mjs',h],capture_output=True,text=True,timeout=60).stdout);im=Image.open(io.BytesIO(urllib.request.urlopen(L[0][1]+('&' if '?' in L[0][1] else '?')+'width=300').read())).convert('RGB');im.thumbnail((176,150));return h,im
    except Exception as e:return h,None
N=11;W=Image.new('RGB',(N*180,((len(R)+N-1)//N)*170),'white');d=ImageDraw.Draw(W)
with ThreadPoolExecutor(6) as P:
    for i,(h,im) in enumerate(P.map(lad,R)):
        x,y=(i%N)*180,(i//N)*170;d.text((x+2,y),f'{i} {h[:26]}',fill='red')
        if im:W.paste(im,(x,y+12))
W.save('tast.png');json.dump(R,open('tastrest.json','w'));print(len(R),W.size)
