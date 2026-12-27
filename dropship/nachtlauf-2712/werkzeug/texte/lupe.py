# python3 lupe.py liste.json ziel.png groesse spalten "nr:x0,y0,x1,y1;nr:..." : Ausschnitte (Anteile 0..1) in voller Aufloesung
import sys,json,urllib.request,io
from PIL import Image,ImageDraw,ImageFont
B='/tmp/claude-0/s/427061884732/scratchpad/';L=json.load(open(sys.argv[1]));L=[x if isinstance(x,str) else x[0] for x in L];z,s,sp=sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);Q=[(int(a.split(':')[0]),[float(v) for v in a.split(':')[1].split(',')]) for a in sys.argv[5].split(';')];W={L[i] for i,_ in Q};A={}
for l in open(B+'bildmodell/aktiv.jsonl',encoding='utf8'):
    p=json.loads(l)
    if p['handle'] in W:A[p['handle']]=p['featuredMedia']['image']['url']
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13);C=Image.new('RGB',(sp*(s+6),-(-len(Q)//sp)*(s+20)),'white');D=ImageDraw.Draw(C)
for k,(i,b) in enumerate(Q):
    im=Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(A[L[i]],headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read())).convert('RGB');w,h=im.size;im=im.crop((int(b[0]*w),int(b[1]*h),int(b[2]*w),int(b[3]*h)));f=s/max(im.size);im=im.resize((max(1,int(im.width*f)),max(1,int(im.height*f))),Image.LANCZOS);x,y=k%sp*(s+6),k//sp*(s+20);C.paste(im,(x,y));D.text((x+1,y+s+2),f'{i} {w}x{h}',fill='red',font=F)
C.save(z);print(C.size)
