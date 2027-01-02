# Zuordnung Shop-Ausführung → Lieferantenschlüssel: python3 kzsku.py in.json cj1.jsonl[,cj2…] nr,nr…
import json,sys
L=json.load(open(sys.argv[1]));D={}
for f in sys.argv[2].split(','):
    for l in open(f,encoding='utf8'):
        d=json.loads(l);D[d['h']]={v[0]:v[1] for v in d.get('v',[])}
for i in map(int,sys.argv[3].split(',')):
    a=L[i];m=D.get(a['h'],{});print(i,a['t'][:50],'|',' ; '.join(f"{e['w']} = {m.get(e['s'] or '',m.get((e['s'] or '').replace('CJ-','',1),'?'))}" for e in a['v']))
