#!/usr/bin/env python3
"""/tmp/uhren.json gegen /tmp/cjn.json über die CJ-SKU. S = Blutzucker/Harnsäure/Blutfett im CJ-Namen."""
import json,re
R=json.load(open('/tmp/cjn.json'));U=json.load(open('/tmp/uhren.json'))
rx=re.compile(r'gluco|blood sugar|uric|lipid|\becg|ekg|blood pressure|cholest',re.I)
b=lambda s:re.sub(r'^CJ-','',s or '')
H=[]
for pid,(t,h,sku,ty) in U.items():
    x=b(sku);k=next((c for c in (x[:-4],x[:-5],x) if c in R),None)
    if not k:
        k=next((c for c,v in R.items() if v[2]==x),None)
    if k and rx.search(R[k][0] or ''):H.append([pid,t,h,x,R[k][0]])
print(len(R),len(U),'Treffer',len(H))
strong=[h for h in H if re.search(r'gluco|sugar|uric|lipid|cholest',h[4],re.I)]
print('stark',len(strong))
for h in H:print(('S ' if h in strong else '  ')+h[0],h[1][:50],'|',h[4][:110])
json.dump(H,open('/tmp/uh_treffer.json','w'),ensure_ascii=False)
