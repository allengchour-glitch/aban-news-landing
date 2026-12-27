# Menue-Kategorien mit bunter Mischung finden: Anteil der haeufigsten Warengruppe je Kategorie: python3 mischpr.py
import json,collections,re
K=json.load(open('../kat/koll.json'));M=[m for m in json.load(open('menus.json')) if m['handle']=='main-menu'][0]
MH={}
def geh(I,p):
    for i in I:
        m=re.search(r'/collections/([^/?#]+)',i.get('url') or '')
        if m:MH.setdefault(m.group(1),' > '.join(p+[i['title']]))
        geh(i.get('items') or [],p+[i['title']])
geh(M['items'],[])
TAG=collections.defaultdict(list);TY=collections.defaultdict(list)
for l in open('frisch2.jsonl',encoding='utf8'):
    d=json.loads(l)
    if not d.get('handle'):continue
    c=((d.get('category') or {}).get('fullName') or '').split(' > ');g=' > '.join(c[:2]) if c[0] else '(ohne)'
    x=(d['title'],g,' > '.join(c[:3]))
    for t in d['tags']:TAG[t].append(x)
O=[]
for k in K:
    if k['handle'] not in MH:continue
    r=(k.get('ruleSet') or {}).get('rules',[])
    if not r or any(q['column']!='TAG' for q in r):continue
    dis=k['ruleSet'].get('appliedDisjunctively');T=[TAG[q['condition']] for q in r]
    P={x[0]:x for t in T for x in t} if (dis or len(T)==1) else {}
    if len(P)<8:continue
    C=collections.Counter(x[1] for x in P.values());top,n=C.most_common(1)[0]
    O.append((n/len(P),k['handle'],k['title'],len(P),C.most_common(4),[q['condition'] for q in r][:3]))
O.sort();print(len(O))
for a,h,t,n,c,r in O[:75]:print(f'{a:.2f}',h,'|',t[:34],'|',n,'|',r,'|',' ; '.join(f"{x.split(' > ')[-1][:26]} {y}" for x,y in c))
json.dump([(a,h,t,n,c,r) for a,h,t,n,c,r in O],open('misch.json','w'),ensure_ascii=False)
