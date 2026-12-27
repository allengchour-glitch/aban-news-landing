# Tafelbilder laden: python3 grladen.py gr_cj.jsonl tafeln
import sys,json,os,concurrent.futures as cf,urllib.request
sys.path.insert(0,'/tmp/claude-0/s/427061884732/scratchpad/gmc')
from grbild import tafel
Q,Z=sys.argv[1:3];J=[]
for l in open(Q,encoding='utf8'):
    r=json.loads(l);v,_=tafel(r['html'])
    for k,u in enumerate(v[:4]):
        f=f"{Z}/{r['h']}__{k}.jpg"
        if not os.path.exists(f):J.append((u,f))
def hol(x):
    u,f=x
    for i in range(4):
        try:
            d=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read();open(f,'wb').write(d);return 1
        except Exception as e:g=e
    print('X',u,g);return 0
with cf.ThreadPoolExecutor(12) as p:print(sum(p.map(hol,J)),'von',len(J))
