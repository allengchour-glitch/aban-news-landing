# Titelfotos zu einer Liste von Handles (aus der Eingabe): python3 hl/hblatt.py ziel.png kante <<< "handle handle …"  schreibt auch hl/hb.json mit Name und Nummer
import json,sys,subprocess
H=sys.stdin.read().split();N=json.load(open('hl/neue_namen.json'));V={}
for l in open('hl/vp.jsonl',encoding='utf8'):
    d=json.loads(l)
    if d['h'] in H:V[d['h']]={'h':d['h'],'t':N.get(d['h'],d['t']),'f':d['f']}
L=[V[h] for h in H if h in V and V[h]['f']];json.dump(L,open('hl/hb.json','w'),ensure_ascii=False)
for i,x in enumerate(L):print(i,x['h'][:60],'|',x['t'])
print('fehlt:',[h for h in H if h not in V])
subprocess.run(['../ocrv/bin/python3','hl/titelblatt.py','hl/hb.json',sys.argv[1],'0',str(len(L)),sys.argv[2]])
