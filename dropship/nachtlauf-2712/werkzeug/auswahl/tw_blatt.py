# Titelfoto gegen Foto der ersten Ausführung: python3 hl/tw_blatt.py art wert ziel.json [schon.json]   art = tasche|uhr|schuh|kleid|rest, wert = Schwelle
import json,sys
B='/tmp/claude-0/s/427061884732/scratchpad/';R=json.load(open(B+'bildmodell/tw_titel2.json'));a,w,z=sys.argv[1],float(sys.argv[2]),sys.argv[3]
S=set(json.load(open(sys.argv[4]))) if len(sys.argv)>4 else set();N=json.load(open(B+'gmc/hl/neue_namen.json'));O=[]
for l in open(B+'gmc/hl/vp.jsonl',encoding='utf8'):
    d=json.loads(l);r=R.get(d['h'])
    if not r or r[1]!=a or r[0]<w or d['h'] in S:continue
    e=next((v[4] for v in d['v'] if v[2] and v[4]),None)
    if e and d['f'] and e.split('?')[0]!=d['f'].split('?')[0]:O.append({'h':d['h'],'t':N.get(d['h'],d['t']),'f':d['f'],'e':e,'w':r[0]})
O.sort(key=lambda x:-x['w']);json.dump(O,open(z,'w'),ensure_ascii=False);print(a,len(O),[x['w'] for x in O[::200]])
