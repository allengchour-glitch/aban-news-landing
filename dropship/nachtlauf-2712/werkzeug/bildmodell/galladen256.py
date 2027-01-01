# Galeriebilder laden (400 px): python3 galladen.py gal.jsonl gal
import sys,json,os,time,urllib.request
from concurrent.futures import ThreadPoolExecutor
Q,Z=sys.argv[1:3];J=[]
for l in open(Q,encoding='utf8'):
    p=json.loads(l)
    for m in p['m']:
        f=f"{Z}/{m['i']}.img"
        if not os.path.exists(f):J.append((m['u'],f))
J=list(dict.fromkeys(J))
def hol(x):
    u,f=x
    for k in range(4):
        try:
            b=urllib.request.urlopen(urllib.request.Request(u+('&' if '?' in u else '?')+'width=256',headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read();open(f+'.t','wb').write(b);os.rename(f+'.t',f);return 1
        except Exception:time.sleep(1+k)
    return 0
t=time.time()
with ThreadPoolExecutor(16) as P:r=sum(P.map(hol,J))
print('geladen',r,'von',len(J),round(time.time()-t),'s')
