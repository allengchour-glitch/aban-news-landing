# Besuchte Seiten ansehen: links Titelfoto, rechts erstes Foto der Seite. python3 lp_blatt.py lp2.jsonl prefix von bis
import json,sys,io,re,urllib.request,concurrent.futures as cf
from PIL import Image,ImageDraw,ImageFont
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/hl/';S=json.load(open(B+'lp_alle.json'))
L=[json.loads(l) for l in open(sys.argv[1])];L=[x for x in L if x['s']=='ACTIVE' and x['e']];L.sort(key=lambda x:(-S.get(x['h'],0),x['h']));json.dump([x['h'] for x in L],open(B+'lp_folge.json','w'))
U='[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}';nam=lambda u:u.split('?')[0].split('/')[-1]
def wur(u):
    n=re.sub(r'\.(jpe?g|png|webp|gif)$','',nam(u),flags=re.I);m=re.match('^'+U,n) or re.match(r'^\d{8,}',n);return m.group(0) if m else re.sub('_'+U+'$','',n)
a,b=int(sys.argv[3]),int(sys.argv[4]);Z=L[a:b];K=122;SP=5;ZE=14;f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',9)
def hol(u):
    if not u:return None
    try:im=Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u+('&' if '?' in u else '?')+'width=260',headers={'User-Agent':'Mozilla/5.0'}),timeout=40).read())).convert('RGB');im.thumbnail((K,K));return im
    except Exception:return None
J=[]
for x in Z:
    e=x['e'][2];J+=[x['f'],e if e and wur(e)!=wur(x['f']) else None]
with cf.ThreadPoolExecutor(16) as ex:M=list(ex.map(hol,J))
for s in range(0,len(Z),SP*ZE):
    T=Z[s:s+SP*ZE];H=K+48;I=Image.new('RGB',(1260,((len(T)-1)//SP+1)*H),'white');D=ImageDraw.Draw(I)
    for i,x in enumerate(T):
        X=(i%SP)*252;Y=(i//SP)*H;t,e=M[2*(s+i)],M[2*(s+i)+1]
        if t:I.paste(t,(X,Y))
        if e:I.paste(e,(X+K+3,Y))
        else:
            tx=' ; '.join(f"{o[0]}: {', '.join(o[1][:7])}" for o in x['o'] if o[0]!='Title')[:150]
            for k in range(0,len(tx),22):D.text((X+K+4,Y+10+k//22*11),tx[k:k+22],fill=(90,90,90),font=f)
        n=a+s+i;D.rectangle((X,Y,X+24,Y+11),fill='white');D.text((X+1,Y),str(n),fill=(220,0,0),font=f)
        D.text((X+1,Y+K+1),x['t'][:44],fill='black',font=f);D.text((X+1,Y+K+12),x['t'][44:88],fill='black',font=f)
        D.text((X+1,Y+K+23),f"CHF {x['e'][1]} | {x['e'][0][:30]} | {x['frei']}/{x['n']}"+(' | Tab' if x['tab'] else ''),fill=(0,90,160),font=f)
    p=f'{sys.argv[2]}_{(a+s)//(SP*ZE)}.png';I.save(p);print(p,I.size,a+s,a+s+len(T)-1)
