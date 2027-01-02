# Fotos je Ausführung laden: python3 kz_bild.py in.jsonl ordner
import sys,json,os,hashlib,concurrent.futures as cf,urllib.request
Q,Z=sys.argv[1:3];os.makedirs(Z,exist_ok=True);U=set()
for l in open(Q,encoding='utf8'):
    d=json.loads(l)
    for v in d.get('v',[]):
        if v['u']:U.add(v['u'])
    if d.get('b'):U.add(d['b'])
f=lambda u:Z+'/'+hashlib.sha1(u.encode()).hexdigest()[:16]
W=[u for u in U if not os.path.exists(f(u))];print(len(U),'neu',len(W))
def hol(u):
    for i in range(4):
        try:
            r=urllib.request.urlopen(urllib.request.Request(u+('&' if '?' in u else '?')+'width=240',headers={'User-Agent':'Mozilla/5.0'}),timeout=25).read();open(f(u),'wb').write(r);return 1
        except Exception as e:err=e
    return 0
with cf.ThreadPoolExecutor(24) as p:print('geladen',sum(p.map(hol,W)))
