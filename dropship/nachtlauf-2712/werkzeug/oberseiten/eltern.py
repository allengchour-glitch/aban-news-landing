# Artikel, die in einer Unterkategorie stehen, aber nicht in der Oberkategorie: python3 eltern.py aktopt.jsonl baum.json aus.json
import json,re,sys,collections
Q,BA,Z=sys.argv[1:4];J=json.load(open(BA));R=J['R'];A=[]
for l in open(Q,encoding='utf8'):
    d=json.loads(l)
    if 'tags' in d:A.append((d['handle'],d['title'],set(d['tags']),d.get('productType') or '',float((d.get('price') or {}).get('amount',0) if isinstance(d.get('price'),dict) else 0),d.get('vendor') or ''))
def trifft(c,r):
    col,rel,con=r;h,t,g,ty,p,v=c
    if col=='TAG':return (con in g) if rel=='EQUALS' else (con not in g)
    x={'TITLE':t,'TYPE':ty,'VENDOR':v}.get(col)
    if x is None:return None
    a,b=x.lower(),con.lower()
    return {'EQUALS':a==b,'NOT_EQUALS':a!=b,'CONTAINS':b in a,'NOT_CONTAINS':b not in a,'STARTS_WITH':a.startswith(b),'ENDS_WITH':a.endswith(b)}.get(rel)
M={}
def glied(h):
    if h in M:return M[h]
    k=R.get(h)
    if not k or not k['r']:M[h]=None;return None
    o=set()
    for i,c in enumerate(A):
        w=[trifft(c,r) for r in k['r']]
        if None in w:M[h]=None;return None
        if (any(w) if k['d'] else all(w)):o.add(i)
    M[h]=o;return o
AUS=[];
def lauf(k,pf):
    for x in k:
        if x['h'] and x['k']:
            e=glied(x['h'])
            if e is not None:
                f=collections.Counter();K={}
                for y in x['k']:
                    if y['h'] and y['h']!=x['h']:
                        g=glied(y['h'])
                        if g:
                            m=g-e
                            if m:K[y['h']]=(len(m),len(g));f.update(m)
                if f:AUS.append({'eltern':x['h'],'titel':' > '.join(pf+[x['t']]),'n':len(e),'fehlt':len(f),'kinder':sorted(K.items(),key=lambda z:-z[1][0]),'bsp':[A[i][1] for i in list(f)[:8]],'h':[A[i][0] for i in f],'regel':R[x['h']]['r'][:4]})
        lauf(x['k'],pf+[x['t']])
lauf(J['B'],[]);AUS.sort(key=lambda a:-a['fehlt']);json.dump(AUS,open(Z,'w'),ensure_ascii=False)
print(len(AUS),sum(a['fehlt'] for a in AUS))
for a in AUS:print(a['fehlt'],'von',a['n'],'|',a['titel'],'|',a['eltern'],a['regel'][:2],'|',[(k,v) for k,v in a['kinder'][:5]])
