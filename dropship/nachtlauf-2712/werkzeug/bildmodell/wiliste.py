# Aus Widersprüchen eine Arbeitsliste ohne Doppelte: python3 wiliste.py wi.json liste.json schwelle [regel=schwelle …]   -> [{n,h,t,r,d,f,g}]
import json,sys
O=json.load(open(sys.argv[1]));S=float(sys.argv[3]);E=dict((a.split('=')[0],float(a.split('=')[1])) for a in sys.argv[4:] if '=' in a);B={}
for r,L in O.items():
    for h,d,t,f,g in L:
        if d<E.get(r,S):continue
        b=B.get(h)
        if not b or d>b['d']:B[h]=dict(h=h,t=t,r=r,d=d,f=f,g=g,alle=(b['alle'] if b else [])+[r])
        else:b['alle'].append(r)
R=list(O);L=sorted(B.values(),key=lambda x:(R.index(x['r']),-x['d']))
for i,x in enumerate(L):x['n']=i
json.dump(L,open(sys.argv[2],'w'),ensure_ascii=False)
import collections;C=collections.Counter(x['r'] for x in L);print(len(L),dict(C))
