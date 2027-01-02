# Wie viele Fotos teilen sich zwei Artikel? python3 hl/dopfoto.py -> hl/dop_f.json
import json,io,urllib.request,concurrent.futures as cf,numpy as np
from PIL import Image
I=json.load(open('hl/dop_i.json'));D=json.load(open('hl/dop.json'))
def hol(u):
    for k in range(4):
        try:
            im=Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u+('&' if '?' in u else '?')+'width=96',headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read()))
            if im.mode in('RGBA','LA','P'):im=im.convert('RGBA');b=Image.new('RGBA',im.size,(255,)*4);im=Image.alpha_composite(b,im)
            a=np.asarray(im.convert('RGB').resize((24,24),Image.BILINEAR),dtype=np.float32);return a
        except Exception:pass
    return None
U=sorted({u for x in I.values() if x for u in x['m']});print(len(U))
with cf.ThreadPoolExecutor(24) as P:V=dict(zip(U,P.map(hol,U)))
O=[]
for x in D:
    a,b=I.get(x['a']),I.get(x['b'])
    if not a or not b:continue
    A=[V[u] for u in a['m'] if V[u] is not None];B=[V[u] for u in b['m'] if V[u] is not None]
    if not A or not B:continue
    M=np.array([[np.abs(p-q).mean() for q in B] for p in A]);ga=int((M.min(1)<7).sum());gb=int((M.min(0)<7).sum())
    O.append({**{k:x[k] for k in('a','b','c')},'ga':ga,'na':len(A),'gb':gb,'nb':len(B)})
json.dump(O,open('hl/dop_f.json','w'));import collections;print(len(O),collections.Counter(round(min(o['ga']/o['na'],o['gb']/o['nb']),1) for o in O))
