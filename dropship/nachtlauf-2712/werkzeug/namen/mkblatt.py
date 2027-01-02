# Blatt der auffälligen Artikel: mkblatt.py mkr.json ziel.json max schwelle [je Gruppe]
import json,sys
O=json.load(open(sys.argv[1]));m=int(sys.argv[3]);g=float(sys.argv[4]);B=[];s=set()
S=set(json.load(open('hl/mk_gesehen.json'))) if __import__('os').path.exists('hl/mk_gesehen.json') else set()
for n,X in O.items():
    k=0
    for x in X:
        if x['d']>=g or k>=m:break
        if x['h'] in s or x['h'] in S:continue
        s.add(x['h']);B.append({**x,'m':n});k+=1
json.dump(B,open(sys.argv[2],'w'),ensure_ascii=False);print(len(B))
for i,x in enumerate(B):print(i,x['m'],'|',x['t'][:54])
