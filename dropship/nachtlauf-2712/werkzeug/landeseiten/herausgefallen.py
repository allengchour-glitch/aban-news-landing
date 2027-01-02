# Welche umbenannten Artikel erfüllen die Regel einer Kategorie nicht mehr, die sie vorher erfüllten?
import json,collections
R=[x for x in json.load(open('titelregeln.json')) if any(y[0] in('TITLE','TYPE') for y in x['r'])]
ALT={}
for l in open('klein-vorher.jsonl',encoding='utf8'):
    try:d=json.loads(l)
    except Exception:continue
    if 'title' in d and 'id' in d:ALT.setdefault(d['id'],d)
def eins(r,t,typ,ven,tags):
    c,rel,w=r;w=w.lower();v={'TITLE':t,'TYPE':typ,'VENDOR':ven}.get(c)
    if c=='TAG':
        ok=w in tags;return ok if rel=='EQUALS' else not ok
    if v is None:return None
    v=(v or '').lower()
    return {'CONTAINS':w in v,'NOT_CONTAINS':w not in v,'STARTS_WITH':v.startswith(w),'ENDS_WITH':v.endswith(w),'EQUALS':v==w,'NOT_EQUALS':v!=w}.get(rel)
def passt(x,t,typ,ven,tags):
    E=[eins(r,t,typ,ven,tags) for r in x['r']]
    if x['o']:return any(e for e in E if e is not None)
    return all(e is not False for e in E)
V=collections.defaultdict(list);n=0
for l in open('titelstand.jsonl',encoding='utf8'):
    d=json.loads(l);a=ALT.get(d['id'])
    if not a or d['status']!='ACTIVE':continue
    n+=1;a.setdefault('productType',d['productType']);ta={y.lower() for y in a.get('tags',d['tags'])};tn={y.lower() for y in d['tags']}
    if a['title']==d['title'] and ta==tn and a['productType']==d['productType']:continue
    for x in R:
        if passt(x,a['title'],a['productType'],d['vendor'],ta) and not passt(x,d['title'],d['productType'],d['vendor'],tn):V[x['h']].append([d['handle'],a['title'],d['title']])
json.dump(V,open('herausgefallen.json','w'),ensure_ascii=False)
print('aktiv',n,'Kategorien',len(V),'Fälle',sum(map(len,V.values())))
for h,z in sorted(V.items(),key=lambda x:-len(x[1]))[:70]:print(len(z),h,'|',' ; '.join(f'{a[:34]} => {b[:38]}' for _,a,b in z[:3]))
