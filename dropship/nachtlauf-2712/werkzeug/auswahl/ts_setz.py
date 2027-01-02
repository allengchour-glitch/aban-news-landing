# Titelfotos nach Galerieplatz: python3 hl/ts_setz.py liste.json ziel.json "0:2,1:10,…"   (Platz ab 1, wie auf dem Galerieblatt)
import json,subprocess,sys
L=json.load(open(sys.argv[1]));P={int(a.split(':')[0]):int(a.split(':')[1]) for a in sys.argv[3].split(',')}
H=[L[i]['h'] for i in P];G={}
for k in range(0,len(H),20):
    for a in json.loads(subprocess.run(['node','hl/gal.mjs']+H[k:k+20],capture_output=True,text=True).stdout):G[a['h']]=a
O=[]
for i,k in P.items():
    m=G.get(L[i]['h'],{}).get('m',[])
    if len(m)<k:print('zu kurz',i,len(m));continue
    O.append({'h':L[i]['h'],'id':m[k-1]['i']})
json.dump(O,open(sys.argv[2],'w'));print(len(O))
