# aus wl/foto.txt die Liste für erstbild.mjs: python3 hl/wl_foto.py wil.json wl/foto.txt aus.json
import json,sys,subprocess
L=json.load(open(sys.argv[1]));W={}
for t in open(sys.argv[2]).read().split():
    n,p=t.split(':');W[int(n)]=int(p)
O=[];K=list(W.items())
for i in range(0,len(K),25):
    T=K[i:i+25];J={a['h']:a for a in json.loads(subprocess.run(['node','hl/gal.mjs']+[L[n]['h'] for n,_ in T],capture_output=True,text=True).stdout)}
    for n,p in T:
        a=J.get(L[n]['h'])
        if not a or len(a['m'])<p:print('fehlt',n,p);continue
        O.append({'h':L[n]['h'],'id':a['m'][p-1]['i']})
json.dump(O,open(sys.argv[3],'w'));print(len(O))
