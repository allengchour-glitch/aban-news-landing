# Je Ausfuehrung der ersten Option ein Bild: python3 varall.py ziel kante handle …
import sys,json,subprocess,io,urllib.request
from PIL import Image,ImageDraw
Z,K=sys.argv[1],int(sys.argv[2])
js="import {g} from '../tk/g.mjs';for(const h of process.argv.slice(1)){const {p}=await g('query($h:String!){p:productByHandle(handle:$h){title options{name} variants(first:250){nodes{selectedOptions{value} price media(first:1){nodes{id preview{image{url}}}}}}}}',{h});console.log(JSON.stringify([h,p.title,p.variants.nodes.map(v=>[v.selectedOptions[0].value,v.media.nodes[0]?.id.split('/').pop()||'',v.media.nodes[0]?.preview.image.url||'',v.price])]))}"
o=subprocess.run(['node','--input-type=module','-e',js]+sys.argv[3:],capture_output=True,text=True).stdout
R=[json.loads(l) for l in o.splitlines() if l.startswith('[')];B=[]
from concurrent.futures import ThreadPoolExecutor
def hol(u):
    if not u: return None
    d=urllib.request.urlopen(urllib.request.Request(u+('&' if '?' in u else '?')+f'width={K}',headers={'User-Agent':'Mozilla/5.0'})).read();m=Image.open(io.BytesIO(d)).convert('RGB');m.thumbnail((K,K));return m
Zl=[]
for h,t,V in R:
    s={};
    for v in V:
        if v[0] not in s: s[v[0]]=v
    Zl.append((h,list(s.values())))
U=[v[2] for h,V in Zl for v in V];M=dict(zip(U,ThreadPoolExecutor(8).map(hol,U)))
n=max(1,min(12,max(len(V) for h,V in Zl)));H=sum((len(V)+n-1)//n*(K+26)+14 for h,V in Zl)
S=Image.new('RGB',(n*(K+4),H),'white');D=ImageDraw.Draw(S);y=0
for h,V in Zl:
    D.text((2,y),h,fill='blue');y+=14
    for j,v in enumerate(V):
        x,yy=(j%n)*(K+4),y+(j//n)*(K+26);m=M[v[2]]
        if m:S.paste(m,(x,yy))
        D.text((x,yy+K),v[0][:28],fill='red');D.text((x,yy+K+11),v[1][-5:]+' '+v[3],fill='gray')
    y+=(len(V)+n-1)//n*(K+26)
S.save(Z);print(S.size)
