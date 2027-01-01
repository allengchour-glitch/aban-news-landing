# Wie viele kaufbare Artikel zeigt jede Menue-Kategorie wirklich? python3 aktivzahl.py -> aktivzahl.json
import json,re,collections
A=[json.loads(l) for l in open('frisch4.jsonl',encoding='utf8') if '"handle"' in l]
K={k['handle']:k for k in json.load(open('regeln.json'))}
M=json.dumps(json.load(open('../kat/menue.json')),ensure_ascii=False)
menu=set(re.findall(r'collections/([a-z0-9-]+)',M))|{h for h in K if f'"{h}"' in M}
tag=collections.defaultdict(set);typ=collections.defaultdict(set)
for i,a in enumerate(A):
    for t in a['tags']:tag[t.lower()].add(i)
    typ[(a.get('productType') or '').lower()].add(i)
low=[(a['title'] or '').lower() for a in A];ALL=set(range(len(A)))
def treff(r):
    c,rel,v=r['column'],r['relation'],r['condition'].lower()
    if c=='TAG':return tag[v] if rel=='EQUALS' else ALL-tag[v]
    if c=='TYPE':
        if rel=='EQUALS':return typ[v]
        if rel=='NOT_EQUALS':return ALL-typ[v]
        return {i for t,s in typ.items() if v in t for i in s}
    if c=='TITLE':
        s={i for i,t in enumerate(low) if (v in t if 'CONTAINS' in rel else t==v if rel=='EQUALS' else t.startswith(v) if rel=='STARTS_WITH' else t.endswith(v))}
        return ALL-s if rel=='NOT_CONTAINS' else s
    return None
R={}
for h in menu:
    k=K.get(h);rs=(k or {}).get('ruleSet')
    if not rs or not rs.get('rules'):R[h]=None;continue
    S=[treff(r) for r in rs['rules']]
    if any(s is None for s in S):
        S=[s for s in S if s is not None]
        if not S:R[h]=None;continue
    R[h]=len(set.union(*S) if rs['appliedDisjunctively'] else set.intersection(*S))
json.dump(R,open('aktivzahl.json','w'));v=[(n,h) for h,n in R.items() if n is not None]
print(len(menu),'ohne Regel',sum(1 for n in R.values() if n is None));print('unter 12:',sorted((n,h) for n,h in v if n<12))
