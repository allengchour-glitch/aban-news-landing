# Titelfoto | heute erste Ausführung | Vorschlag: python3 hl/fw_blatt.py ein.jsonl aus.jsonl stand.jsonl prefix folge.json [von bis]
import json,sys,io,re,urllib.request,concurrent.futures as cf
from PIL import Image,ImageDraw,ImageFont
Q={};S={}
for l in open(sys.argv[1],encoding='utf8'):
    d=json.loads(l);Q[d['h']]=d
for l in open(sys.argv[3],encoding='utf8'):
    d=json.loads(l);S[d['h']]=d
F=json.load(open(sys.argv[5]));I={h:i for i,h in enumerate(F)};nam=lambda u:(u or '').split('?')[0].split('/')[-1];R=[]
for l in open(sys.argv[2],encoding='utf8'):
    d=json.loads(l);h=d['h'];s=S.get(h)
    if not d['z'] or not s or not s.get('e'):continue
    V=Q[h]['V'];Z=sorted(((z[0]+.55*z[1],i) for i,z in enumerate(d['z']) if z),reverse=True)
    if not Z:continue
    K=[i for _,i in Z[:2]];e=s['e'][2]
    if nam(V[K[0]][0])==nam(e):continue
    R.append({'n':I.get(h,999),'h':h,'t':s['t'],'f':s['f'],'e':e,'en':s['e'][0],'k':[[V[i][0],V[i][1],round(Z[j][0],2)] for j,i in enumerate(K)]})
R.sort(key=lambda x:x['n']);a,b=(int(sys.argv[6]),int(sys.argv[7])) if len(sys.argv)>7 else (0,len(R));json.dump(R,open(sys.argv[4]+'_r.json','w'),ensure_ascii=False);R=R[a:b]
KT=102;f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',9)
def hol(u):
    if not u:return None
    try:im=Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u+('&' if '?' in u else '?')+'width=220',headers={'User-Agent':'Mozilla/5.0'}),timeout=40).read())).convert('RGB');im.thumbnail((KT,KT));return im
    except Exception:return None
J=[]
for x in R:J+=[x['f'],x['e'],x['k'][0][0],x['k'][1][0] if len(x['k'])>1 else None]
with cf.ThreadPoolExecutor(16) as ex:M=list(ex.map(hol,J))
SP=3;ZE=18;B=4*(KT+1)+6
for s in range(0,len(R),SP*ZE):
    T=R[s:s+SP*ZE];H=KT+36;G=Image.new('RGB',(SP*B,((len(T)-1)//SP+1)*H),'white');D=ImageDraw.Draw(G)
    for i,x in enumerate(T):
        X=(i%SP)*B;Y=(i//SP)*H
        for j in range(4):
            im=M[4*(s+i)+j]
            if im:G.paste(im,(X+j*(KT+1),Y))
        D.rectangle((X,Y,X+24,Y+11),fill='white');D.text((X+1,Y),str(a+s+i),fill=(220,0,0),font=f);D.line((X+KT,Y,X+KT,Y+KT),fill=(220,0,0))
        D.text((X+1,Y+KT+1),x['t'][:72],fill='black',font=f);D.text((X+KT+2,Y+KT+12),x['en'][:18],fill=(90,90,90),font=f)
        for j,k in enumerate(x['k']):D.text((X+(j+2)*(KT+1),Y+KT+12+11*j),k[1][:36 if j else 20],fill=(0,90,160),font=f)
    p=f'{sys.argv[4]}_{(a+s)//(SP*ZE)}.png';G.save(p);print(p,G.size,a+s,a+s+len(T)-1)
