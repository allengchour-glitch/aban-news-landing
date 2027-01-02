# Gross ansehen: python3 kz_zoom.py in.json ordner ziel.png kante nr[,nr…] [breite]   (nr:1-5 = nur diese Ausführungen)
import sys,json,hashlib,os,io,urllib.request,concurrent.futures as cf
from PIL import Image,ImageDraw,ImageFont
Q,B,Z,K,N=sys.argv[1:6];K=int(K);BR=int(sys.argv[6]) if len(sys.argv)>6 else 1240;L=json.load(open(Q));F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',13);C=[]
for s in N.split(','):
    i,_,r=s.partition(':');i=int(i);V=L[i]['v'];R=range(len(V))
    if r:a,_,b=r.partition('-');R=range(int(a)-1,int(b or a))
    for j in R:
        if V[j]['u']:C.append((f'{i}.{j+1}',V[j]['u']))
GR=int(os.environ.get('GROSS','0'))
def lade(u):
    f=B+'/'+hashlib.sha1(u.encode()).hexdigest()[:16]
    if not GR:return Image.open(f).convert('RGB')
    g=f+f'_{GR}'
    if not os.path.exists(g):open(g,'wb').write(urllib.request.urlopen(urllib.request.Request(u+('&' if '?' in u else '?')+f'width={GR}',headers={'User-Agent':'Mozilla/5.0'}),timeout=25).read())
    return Image.open(g).convert('RGB')
if GR:
    with cf.ThreadPoolExecutor(12) as p:
        def v(c):
            try:lade(c[1])
            except Exception:pass
        list(p.map(v,C))
n=BR//(K+3);I=Image.new('RGB',(BR,((len(C)+n-1)//n)*(K+3)),'white');D=ImageDraw.Draw(I)
for k,(t,u) in enumerate(C):
    X,Y=(k%n)*(K+3),(k//n)*(K+3)
    try:im=lade(u);im=im.resize((int(im.width*K/max(im.size)),int(im.height*K/max(im.size))),Image.LANCZOS);I.paste(im,(X,Y))
    except Exception:pass
    w=D.textlength(t,font=F);D.rectangle((X,Y,X+w+4,Y+16),fill='white');D.text((X+2,Y),t,fill='red',font=F)
I.save(Z);print(I.size,len(C))
