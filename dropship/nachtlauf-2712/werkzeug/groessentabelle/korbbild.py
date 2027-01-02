# Alle Bilder der Lieferantentexte zeigen: python3 korbbild.py in.jsonl ziel kante
import json,re,sys,io,urllib.request,concurrent.futures as cf
from PIL import Image,ImageDraw,ImageFont
Q,Z,K=sys.argv[1],sys.argv[2],int(sys.argv[3]);F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',13);A=[]
for a,l in enumerate(open(Q)):
    d=json.loads(l)
    for k,u in enumerate(re.findall(r'<img[^>]+src\s*=\s*["\']?([^"\'\s>]+)',d['html'])):A.append((f'{a}.{k}',u))
def hol(x):
    try:return Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(x[1],headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read())).convert('RGB')
    except Exception:return None
with cf.ThreadPoolExecutor(16) as p:B=list(p.map(hol,A))
n=1260//(K+3);I=Image.new('RGB',(1260,((len(A)+n-1)//n)*(K+3)),'white');D=ImageDraw.Draw(I)
for i,((t,u),b) in enumerate(zip(A,B)):
    X,Y=(i%n)*(K+3),(i//n)*(K+3)
    if b:
        t+=f' {b.width}x{b.height}';b.thumbnail((K,K));I.paste(b,(X,Y))
    D.rectangle((X,Y,X+D.textlength(t,font=F)+4,Y+16),fill='white');D.text((X+2,Y),t,fill='red',font=F)
I.save(Z);print(I.size,len(A))
