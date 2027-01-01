# Arbeitsliste in n Teile schneiden: python3 teil3.py name_txt.json n  -> name_txt_0.json …
import json,sys
J=json.load(open(sys.argv[1]));n=int(sys.argv[2]);b=sys.argv[1][:-5]
it=list(J.items()) if isinstance(J,dict) else J
for i in range(n):
    t=it[i::n];json.dump(dict(t) if isinstance(J,dict) else t,open(f'{b}_{i}.json','w'),ensure_ascii=False)
print(len(it))
