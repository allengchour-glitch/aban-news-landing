# python3 gross.py ziel.png id[:x0,y0,x1,y1] ... : Ausschnitte in voller Aufloesung
import sys,json,io,urllib.request,concurrent.futures as cf
from PIL import Image,ImageDraw,ImageFont
B='/tmp/claude-0/s/427061884732/scratchpad/bildmodell/';A={json.loads(l)['id'].split('/')[-1]:json.loads(l) for l in open(B+'aktiv.jsonl',encoding='utf8')};s=300;sp=6;X=sys.argv[2:]
def f(x):
    i,*c=x.split(':');u=A[i]['featuredMedia']['image']['url'];im=Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=40).read())).convert('RGBA');b=Image.new('RGBA',im.size,'white');im=Image.alpha_composite(b,im).convert('RGB')
    if c:q=[float(v) for v in c[0].split(',')];im=im.crop((int(q[0]*im.width),int(q[1]*im.height),int(q[2]*im.width),int(q[3]*im.height)))
    im.thumbnail((s,s),Image.LANCZOS) if max(im.size)>s else None
    if max(im.size)<s:k=s/max(im.size);im=im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS)
    return im
with cf.ThreadPoolExecutor(8) as ex:M=list(ex.map(f,X))
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',12);C=Image.new('RGB',(sp*(s+4),-(-len(X)//sp)*(s+20)),'white');D=ImageDraw.Draw(C)
for n,(x,im) in enumerate(zip(X,M)):C.paste(im,(n%sp*(s+4),n//sp*(s+20)));D.text((n%sp*(s+4)+2,n//sp*(s+20)+s+2),f'{n} '+A[x.split(':')[0]]['title'][:44],fill='red',font=F)
C.save(sys.argv[1]);print(C.size)
