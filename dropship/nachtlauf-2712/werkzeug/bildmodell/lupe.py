# python3 lupe.py quelle.json "r,c r,c ..." ziel.png [spalten] [groesse]
import sys,json,io,urllib.request,concurrent.futures as cf
from PIL import Image,ImageDraw,ImageFont
B='/tmp/claude-0/s/427061884732/scratchpad/bildmodell/';Q=json.load(open(sys.argv[1]));W=[tuple(map(int,x.split(','))) for x in sys.argv[2].split()];sp=int(sys.argv[4]) if len(sys.argv)>4 else 9;s=int(sys.argv[5]) if len(sys.argv)>5 else 205
A={json.loads(l)['id'].split('/')[-1]:json.loads(l) for l in open(B+'aktiv.jsonl',encoding='utf8')}
I=[]
for r,c in W:
    i=Q[str(r)][c][0]
    if i not in I:I.append(i)
def lade(i):
    u=A[i]['featuredMedia']['image']['url'];u+=('&' if '?' in u else '?')+'width=600'
    try:return Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read())).convert('RGBA')
    except Exception:return Image.new('RGBA',(s,s),'grey')
with cf.ThreadPoolExecutor(12) as ex:M=list(ex.map(lade,I))
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11);C=Image.new('RGB',(sp*(s+4),-(-len(I)//sp)*(s+34)),'white');D=ImageDraw.Draw(C)
for n,(i,im) in enumerate(zip(I,M)):
    b=Image.new('RGBA',im.size,'white');im=Image.alpha_composite(b,im).convert('RGB');im.thumbnail((s,s));x,y=n%sp*(s+4),n//sp*(s+34);C.paste(im,(x,y));t=A[i]['title'];D.text((x+2,y+s+2),f'{n} '+t[:30],fill='red',font=F);D.text((x+2,y+s+16),t[30:64],fill='black',font=F)
C.save(sys.argv[3]);json.dump([[i,A[i]['handle'],A[i]['title']] for i in I],open(sys.argv[3].replace('.png','.json'),'w'),ensure_ascii=False);print(len(I),C.size)
