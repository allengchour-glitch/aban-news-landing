# hol.py tex|modell|hdri <Aufloesung> id ...: Dateien von Poly Haven (alle CC0) nach quellen/
import sys,json,urllib.request,os,concurrent.futures as cf
art,res,ids=sys.argv[1],sys.argv[2],sys.argv[3:]
H={'User-Agent':'Mozilla/5.0 (Spielbau)'}
def lade(u,p):
    if os.path.exists(p) and os.path.getsize(p)>0: return 0
    os.makedirs(os.path.dirname(p),exist_ok=True)
    for k in range(4):
        try:
            b=urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=60).read();open(p,'wb').write(b);return len(b)
        except Exception as e: f=e
    print('FEHLT',u,f);return 0
def eins(i):
    d=json.load(urllib.request.urlopen(urllib.request.Request(f'https://api.polyhaven.com/files/{i}',headers=H),timeout=30));A=[]
    if art=='tex':
        for k,n in (('Diffuse','diff'),('nor_gl','nor'),('arm','arm'),('Displacement','disp')):
            if k in d and res in d[k]:
                q=d[k][res];f='jpg' if 'jpg' in q else 'png';A.append((q[f]['url'],f'quellen/tex/{i}/{n}.{f}'))
        if 'arm' not in d: print(i,'ohne arm:',list(d))
    elif art=='modell':
        g=d['gltf'][res]['gltf'];A.append((g['url'],f'quellen/modell/{i}/{i}.gltf'))
        for k,v in g['include'].items(): A.append((v['url'],f'quellen/modell/{i}/{k}'))
    else: A.append((d['hdri'][res]['hdr']['url'],f'quellen/hdri/{i}.hdr'))
    n=sum(lade(*a) for a in A);print(i,len(A),'Dateien',round(n/1e6,2),'MB')
with cf.ThreadPoolExecutor(6) as ex: list(ex.map(eins,ids))
