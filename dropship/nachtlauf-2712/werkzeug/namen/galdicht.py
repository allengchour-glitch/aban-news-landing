# Alle Galeriebilder vieler Artikel dicht gepackt: python3 galdicht.py liste.json prefix kante spalten  (Beschriftung = Artikelnummer der Liste . Bildnummer)
import json,sys,subprocess,io,urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
H=json.load(open(sys.argv[1]));PX,K,W=sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
js="import {g} from '../tk/g.mjs';import fs from 'fs';const H=JSON.parse(fs.readFileSync(process.argv[1],'utf8'));for(let i=0;i<H.length;i+=20){const P=H.slice(i,i+20);const r=await g('query('+P.map((_,k)=>`$a${k}:String!`).join(',')+'){'+P.map((_,k)=>`p${k}:productByHandle(handle:$a${k}){status media(first:40){nodes{id preview{image{url}}}}}`).join(' ')+'}',Object.fromEntries(P.map((h,k)=>['a'+k,h])));P.forEach((h,k)=>{const p=r['p'+k];if(p&&p.status==='ACTIVE')console.log(JSON.stringify([i+k,h,p.media.nodes.filter(m=>m.preview?.image).map(m=>[m.id.slice(-5),m.preview.image.url])]))})}"
o=subprocess.run(['node','--input-type=module','-e',js,sys.argv[1]],capture_output=True,text=True);A=[json.loads(l) for l in o.stdout.splitlines() if l.startswith('[')]
if not A: print(o.stderr[:400])
T=[(i,n,z,u) for i,h,M in A for n,(z,u) in enumerate(M)];print(len(A),'Artikel',len(T),'Bilder')
def hol(t):
    try:
        m=Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(t[3]+('&' if '?' in t[3] else '?')+f'width={K}',headers={'User-Agent':'Mozilla/5.0'}),timeout=40).read())).convert('RGB');m.thumbnail((K,K));return m
    except Exception as e: return None
with ThreadPoolExecutor(16) as ex: B=list(ex.map(hol,T))
N=W*int(W*1.0);S=0
for s in range(0,len(T),N):
    t=T[s:s+N];R=(len(t)+W-1)//W;I=Image.new('RGB',(W*(K+2),R*(K+11)),'white');D=ImageDraw.Draw(I)
    for j,(q,m) in enumerate(zip(t,B[s:s+N])):
        x,y=(j%W)*(K+2),(j//W)*(K+11)
        if m: I.paste(m,(x,y+10))
        D.text((x+1,y-1),f'{q[0]}.{q[1]}',fill='red')
    I.save(f'{PX}{S}.png');print(f'{PX}{S}.png',I.size);S+=1
json.dump([[i,h,M] for i,h,M in A],open(PX+'idx.json','w'))
