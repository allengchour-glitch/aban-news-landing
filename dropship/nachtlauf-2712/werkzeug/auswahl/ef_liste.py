# Fotos der bestellbaren Ausführungen zum Lesen geben, nach Preisgleichheit und Reihenfolge, höchstens 8 je Artikel: python3 hl/ef_liste.py ef_v.jsonl ef_o.jsonl
import json,re,sys
k=lambda u:re.sub(r'\?.*','',u).split('/')[-1]
n=m=0;Z=open(sys.argv[2],'w',encoding='utf8')
for l in open(sys.argv[1],encoding='utf8'):
    d=json.loads(l);V=[v for v in d['v'] if v[1] and v[3]]
    if not V:continue
    e=V[0];S={k(e[3])};L=[]
    for v in sorted(V[1:],key=lambda v:(abs(v[2]-e[2])>.01,)):
        if k(v[3]) not in S:S.add(k(v[3]));L.append({'i':k(v[3]),'u':v[3]})
    L=L[:8]
    if d.get('fu') and k(d['fu']) not in S:L.append({'i':k(d['fu']),'u':d['fu']})
    if L:Z.write(json.dumps({'h':d['h'],'t':d['t'],'m':L},ensure_ascii=False)+'\n');n+=1;m+=len(L)
print('Artikel',n,'Fotos',m)
