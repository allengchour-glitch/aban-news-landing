# Artikel ohne Auswahl mit genau einer Ausführung: Liste für galliste.mjs, danach Lieferantenfoto als erstes Bild anhängen
import json,sys
Q,S=sys.argv[1:3]
if S=='1':
    H=[];
    for l in open(Q):
        d=json.loads(l)
        if d.get('v') and len(d['v'])==1 and d['v'][0][2]:H.append(d['h'])
    json.dump(H,open(sys.argv[3],'w'));print(len(H))
else:
    V={}
    for l in open(Q):
        d=json.loads(l)
        if d.get('v') and len(d['v'])==1 and d['v'][0][2]:V[d['h']]=(d['v'][0][2],d['v'][0][1])
    n=0
    with open(sys.argv[4],'w',encoding='utf8') as o:
        for l in open(sys.argv[3],encoding='utf8'):
            p=json.loads(l);u,k=V[p['h']];p['k']=k;p['m'].append({'i':'cj_'+p['h'][:90],'u':u,'w':0,'h':0});o.write(json.dumps(p,ensure_ascii=False)+'\n');n+=1
    print(n)
