import json,sys,re
L=json.load(open(sys.argv[1]));D={}
for f in sys.argv[2].split(','):
    for l in open(f,encoding='utf8'):
        d=json.loads(l);D[d['h']]=d
for i in map(int,sys.argv[3].split(',')):
    a=L[i];d=D.get(a['h'])
    if not d:print(i,'fehlt');continue
    m={v[0]:(v[1],v[2]) for v in d['v']};n=int(sys.argv[4]) if len(sys.argv)>4 else 260
    print('##',i,a['t'][:44],'|',' ; '.join(f"{e['w']}={m.get((e['s'] or '').replace('CJ-','',1),m.get(e['s'],'?'))}" for e in a['v']));t=re.sub(r'\s+',' ',d['t']);print('    ',t[:n])
