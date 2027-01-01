# python3 mosheet.py ziel.png groesse spalten muster [handle-teil,handle-teil…] : Bilder, in denen der Text steht
import json,glob,re,sys,io,urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
z,s,sp,mu=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4];N=sys.argv[5].split(',') if len(sys.argv)>5 else None
L=json.load(open('mo/liste.json'));U={}
for x in L:U[str(x[0])]=x[3]
T=json.load(open('titel_jetzt.json'));R=re.compile(mu);O=[];g=set()
for f in sorted(glob.glob('mo/ocr_*.jsonl')):
    for l in open(f,encoding='utf8'):
        try:p=json.loads(l)
        except:continue
        if N and not any(p['h'].endswith(n) for n in N):continue
        t=[a for a,c in p['z'] if c>.55 and R.search(a)]
        if t and p['h'] not in g and str(p['i']) in U:g.add(p['h']);O.append((p['h'],U[str(p['i'])],t[0]))
def hol(u):
    try:
        im=Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=40).read())).convert('RGB');im.thumbnail((s,s));return im
    except Exception as e:return None
with ThreadPoolExecutor(8) as E:B=list(E.map(lambda o:hol(o[1]),O))
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',12);r=(len(O)+sp-1)//sp;C=Image.new('RGB',(sp*(s+4),max(1,r)*(s+34)),'white');D=ImageDraw.Draw(C)
for k,(o,b) in enumerate(zip(O,B)):
    x,y=(k%sp)*(s+4),(k//sp)*(s+34)
    if b:C.paste(b,(x,y))
    D.text((x,y+s),f"{k} {T.get(o[0],'')[:s//7]}",fill='red',font=F);D.text((x,y+s+14),f"{o[2][:s//8]} | {o[0][-6:]}",fill='black',font=F)
C.save(z);print(C.size,len(O))
json.dump([o[0] for o in O],open(z+'.json','w'))
