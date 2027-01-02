# Stand frisch übernehmen: nur aktive Artikel, Titel aus dem Shop, nur Werte, die es noch gibt. python3 hl/kz_frisch.py name
import json,sys
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/hl/';K=sys.argv[1]
A=json.load(open(B+K+'_live.json'));L=[json.loads(l) for l in open(B+K+'.jsonl')];o=[];weg=0
for x in L:
    a=A.get(x['h'])
    if not a or a['status']!='ACTIVE':weg+=1;print('weg',x['h'],a and a['status']);continue
    op={q['name']:[v['name'] for v in q['optionValues']] for q in a['options']}
    if x['o'] not in op: print('Feld weg',x['h'],x['o'],list(op));weg+=1;continue
    w=[v for v in x['v'] if v['w'] in op[x['o']]]
    if len(w)<2: print('schon anders',x['h'],op[x['o']][:4]);weg+=1;continue
    if len(w)<len(x['v']) or len(op[x['o']])!=len(w): print('Werte',x['h'],len(x['v']),len(w),len(op[x['o']]))
    x['v']=w;x['t0']=x['t'];x['t']=a['title'];x['op']=list(op);o.append(x)
open(B+K+'.jsonl','w').write(''.join(json.dumps(x)+'\n' for x in o));print(len(L),len(o),weg)
json.dump([x['h'] for x in o if any(not e.get('u') for e in x['v'])],open(B+K+'_ohnefoto.json','w'))
print('ohne Foto',sum(1 for x in o if any(not e.get('u') for e in x['v'])))
