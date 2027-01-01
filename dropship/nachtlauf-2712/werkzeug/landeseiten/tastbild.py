import json,io,urllib.request,subprocess,sys,random
from PIL import Image,ImageDraw
from concurrent.futures import ThreadPoolExecutor
H=json.load(open('tast2.json'));random.seed(int(sys.argv[1]));X=random.sample(H,20)
def lad(h):
    try:
        L=json.loads(subprocess.run(['/opt/node22/bin/node','medl.mjs',h],capture_output=True,text=True,timeout=60).stdout);im=Image.open(io.BytesIO(urllib.request.urlopen(L[0][1]).read())).convert('RGB')
        # auf den Inhalt zuschneiden
        from PIL import ImageOps
        g=ImageOps.invert(im.convert('L')).point(lambda v:255 if v>18 else 0);b=g.getbbox();im=im.crop(b) if b else im
        im.thumbnail((398,300));return h,im
    except Exception as e:return h,None
W=Image.new('RGB',(2000,1240),'white');d=ImageDraw.Draw(W)
with ThreadPoolExecutor(5) as P:
    for i,(h,im) in enumerate(P.map(lad,X)):
        x,y=(i%5)*400,(i//5)*310;d.text((x+2,y),f'{i} {h[:52]}',fill='red')
        if im:W.paste(im,(x,y+12))
W.save('tast.png');print([f'{i} {h}' for i,h in enumerate(X)])
