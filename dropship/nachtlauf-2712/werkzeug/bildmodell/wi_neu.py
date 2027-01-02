# zweiter Durchgang: schon gesehene Artikel weglassen. python3 wi_neu.py wi3.json aus.json wil.json …
import json,sys
O=json.load(open(sys.argv[1]));S=set()
for f in sys.argv[3:]:S|={x['h'] for x in json.load(open(f))}
N={r:[x for x in L if x[0] not in S] for r,L in O.items()};json.dump(N,open(sys.argv[2],'w'),ensure_ascii=False);print(sum(map(len,O.values())),'→',sum(map(len,N.values())))
