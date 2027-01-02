# Teil für Tafeln schneiden: python3 kz_teil.py alle.jsonl liste.json ziel.jsonl von bis [min] [max]
import json,re,sys
Q,LI,Z,a,b=sys.argv[1:6];mi=int(sys.argv[6]) if len(sys.argv)>6 else 1;ma=int(sys.argv[7]) if len(sys.argv)>7 else 6
O={x[0]:i for i,x in enumerate(json.load(open(LI)))};L=[json.loads(l) for l in open(Q,encoding='utf8',errors='replace')]
C=re.compile(r'^[A-Z]{0,3}[- ]?\d|^[A-Z]$|^(Modell|Stil|Typ|Variante|Farbe|Farbton|Muster|Motiv|Form|Set|Ausf)')
L=[x for x in L if x.get('v') and x.get('st')=='ACTIVE' and mi<=len(x['v'])<=ma and x['ty'] not in('Make-up','Hautpflege','Beauty & Pflege','Nageldesign') and sum(bool(C.match(e['w'])) for e in x['v'])>=2];L.sort(key=lambda x:O.get(x['h'],9e9))
T=L[int(a):int(b)]
with open(Z,'w') as f:
    for x in T:f.write(json.dumps(x)+'\n')
print(len(L),'davon',len(T),'Werte',sum(len(x['v']) for x in T))
