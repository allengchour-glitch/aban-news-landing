# Welche Artikel der Blöcke haben noch kein geschriebenes Feld? python3 hl/kzrest.py -> hl/kz_rest.json [[handle,option]...]
import json,glob
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/'
def n(f):return {(x['h'],x['opt']) for x in json.load(open(B+f))}
fertig=set()
for f in ('kz0_on','kz1a_on','kz1b_on','kz1c_on','kz1d_on','kz1e_on','kz1f_on','kz1g_on'):fertig|=n(f+'.json')
R=[]
for f in ('kz0','kz1a','kz1b','kz1c','kz1d','kz1f'):
    for a in json.load(open(B+f'hl/{f}.json')):
        if (a['h'],a['o']) not in fertig:R.append((f,a['h'],a['o'],a['t'],[e['w'] for e in a['v']]))
json.dump(R,open(B+'hl/kz_rest.json','w'),ensure_ascii=False);print(len(fertig),'fertig',len(R),'offen')
