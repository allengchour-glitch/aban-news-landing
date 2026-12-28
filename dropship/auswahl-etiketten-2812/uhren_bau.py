import json,re,sys,io,urllib.request
sys.path.insert(0,'/home/user/aban-news-landing/automation')
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
from kaufwille_zeile import gql
import os
S=os.path.join(os.environ['ARBEIT'],'')      # Arbeitsordner ausserhalb des Repos
from auswahl_namen_wache import BAD,XYZ,uhr_unlesbar
Z=[]
for l in open('/tmp/anschluss_katalog.jsonl',encoding='utf-8'):
    d=json.loads(l)
    if d.get('status','ACTIVE')!='ACTIVE': continue
    for o in d.get('options') or []:
        W=o.get('values') or []
        if uhr_unlesbar(d['title'],W): Z.append((d['id'].split('/')[-1],d['title'],o['name'],W)); break
print(len(Z),'Uhren',sum(len(z[3]) for z in Z),'Werte')
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',12)
def lade(z):
    try: p=gql('query($i:ID!){product(id:$i){title status descriptionHtml options{name optionValues{name}} variants(first:100){nodes{sku selectedOptions{name value} image{url}}}}}',{'i':'gid://shopify/Product/'+z[0]})['product']
    except Exception as e: return None
    return (z,p)
with ThreadPoolExecutor(4) as ex: P=[x for x in ex.map(lade,Z) if x and x[1] and x[1]['status']=='ACTIVE']
print(len(P),'aktiv')
def hol(u):
    try: im=Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u+('&' if '?' in u else '?')+'width=420',headers={'User-Agent':'Mozilla/5.0'}),timeout=25).read())).convert('RGB'); im.thumbnail((210,210)); return im
    except Exception: return None
N=int(sys.argv[1]) if len(sys.argv)>1 else 4; per=(len(P)+N-1)//N
import html
for n in range(N):
    teil=P[n*per:(n+1)*per]; stapel=[]; zellen=[]
    for k,(z,p) in enumerate(teil,1):
        opt=next((o for o in p['options'] if o['name']==z[2]),p['options'][0]); werte=[v['name'] for v in opt['optionValues']]; bild={}
        for v in p['variants']['nodes']:
            w=next((o['value'] for o in v['selectedOptions'] if o['name']==opt['name']),None)
            if w not in bild: bild[w]=((v['image'] or {}).get('url'),v['sku'])
        t=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',p['descriptionHtml'])))[:420]
        stapel.append({'nr':k,'id':z[0],'titel':p['title'],'option':opt['name'],'werte':werte,'verdacht':[w for w in werte if BAD.search(w) or XYZ.fullmatch(w)],'lieferant':{w:(bild.get(w) or (None,None))[1] for w in werte},'text':t})
        for w in werte[:24]: zellen.append((k,w,(bild.get(w) or (None,None))[0]))
    json.dump(stapel,open(S+f'e_stapel_{n+1}.json','w'),ensure_ascii=False,indent=1)
    with ThreadPoolExecutor(10) as ex: I=list(ex.map(lambda c: hol(c[2]) if c[2] else None,zellen))
    SP,K,ZE=8,215,5; per_b=SP*ZE
    for b in range(0,len(zellen),per_b):
        T=zellen[b:b+per_b]; bl=Image.new('RGB',(SP*K,((len(T)+SP-1)//SP)*(K+34)),'white'); dr=ImageDraw.Draw(bl)
        for i,(c,im) in enumerate(zip(T,I[b:b+per_b])):
            x,y=(i%SP)*K,(i//SP)*(K+34)
            if im: bl.paste(im,(x,y+32))
            dr.text((x+2,y+1),f'nr {c[0]}',fill='blue',font=F); dr.text((x+2,y+15),c[1][:31],fill='red',font=F)
        bl.save(S+f'bogen_{n+1}_{b//per_b+1}.jpg',quality=86)
    print('Stapel',n+1,len(teil),'Uhren',len(zellen),'Bilder',(len(zellen)+per_b-1)//per_b,'Bogen')
