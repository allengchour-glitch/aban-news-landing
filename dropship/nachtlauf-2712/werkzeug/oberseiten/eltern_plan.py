# Oberkategorie um die Regeln ihrer Unterkategorien erweitern: python3 eltern_plan.py aktopt.jsonl baum.json plan.json handle…
import json,sys,collections
sys.argv,H=[sys.argv[0]]+sys.argv[1:4],sys.argv[4:]
Q,BA,Z=sys.argv[1:4];J=json.load(open(BA));R=J['R'];A=[]
for l in open(Q,encoding='utf8'):
    d=json.loads(l)
    if 'tags' in d:A.append((d['title'],set(d['tags']),d.get('productType') or '',d.get('vendor') or ''))
def trifft(c,r):
    col,rel,con=r;t,g,ty,v=c
    if col=='TAG':return (con in g) if rel=='EQUALS' else (con not in g)
    x={'TITLE':t,'TYPE':ty,'VENDOR':v}.get(col)
    if x is None:return False
    a,b=x.lower(),con.lower()
    return {'EQUALS':a==b,'NOT_EQUALS':a!=b,'CONTAINS':b in a,'NOT_CONTAINS':b not in a,'STARTS_WITH':a.startswith(b),'ENDS_WITH':a.endswith(b)}.get(rel,False)
def kinder(k,h,o):
    for x in k:
        if x['h']==h and x['k']:
            def tief(y):
                for z in y:
                    if z['h'] and z['h']!=h and z['h'] not in o:o.append(z['h'])
                    tief(z['k'])
            tief(x['k'])
        kinder(x['k'],h,o)
    return o
P=[]
for s in H:
    h,_,aus=s.partition('!');AUS=set(aus.split('+')) if aus else set();r=R[h];regeln=[tuple(x) for x in r['r']]
    if not(r['d'] or len(regeln)==1):print('UND-Regel, uebersprungen',h);continue
    K=[k for k in kinder(J['B'],h,[]) if k not in AUS];nicht=[]
    for k in K:
        c=R.get(k)
        if not c or not c['r']:continue
        if c['d'] or len(c['r'])==1:
            for x in c['r']:
                if tuple(x) not in regeln:regeln.append(tuple(x))
        else:nicht.append(k)
    a=[i for i,c in enumerate(A) if (any if r['d'] or len(r['r'])==1 else all)(trifft(c,x) for x in r['r'])];b=[i for i,c in enumerate(A) if any(trifft(c,x) for x in regeln)]
    neu=sorted(set(b)-set(a));print(h,'«'+r['t']+'»',len(a),'→',len(b),'Regeln',len(r['r']),'→',len(regeln),'nicht einrechenbar',nicht[:5]);import random;random.seed(4);print('    z. B.',[A[i][0][:44] for i in random.sample(neu,min(12,len(neu)))])
    if len(regeln)>60:print('    ZU VIELE REGELN');continue
    if neu:P.append({'h':h,'alle':False,'regeln':[list(x) for x in regeln]})
json.dump(P,open(Z,'w'),ensure_ascii=False);print(len(P))
