import json,re,collections
S='/tmp/claude-0/s/427061884732/scratchpad/kat/'
P=json.load(open(S+'voll.json'))['produkte'];K=json.load(open(S+'koll.json'));M={x['h']:x['t'] for x in json.load(open(S+'menue.json'))}
E=set(open(S+'entwurf_h.txt').read().split('\n'));LV=json.load(open(S+'um.json.live'))
PL=collections.defaultdict(list)
for f in ('um_l.json','bplus_l.json'):
    for o in json.load(open(S+f)):PL[o['id']]+=o['plus']
X=collections.Counter(r['column'] for c in K for r in ((c.get('ruleSet') or {}).get('rules') or []));print(X)
print('Menue-Sammlungen ohne Regel (von Hand):',[c['handle'] for c in K if c['handle'] in M and not c.get('ruleSet')][:20])
R=[]
for c in K:
    if c['handle'] not in M or not c.get('ruleSet'):continue
    R.append((c['handle'],bool(c['ruleSet'].get('appliedDisjunctively')),[(r['column'],r['relation'],r['condition'].lower()) for r in c['ruleSet']['rules']]))
print('Regeln im Menue',len(R))
ALLG=re.compile(r'^(alle|neu|bestseller|unter-|gratis|sale|premium|all\b|top-|trend|angebot|hype)')
TAG=collections.defaultdict(set);REST=[]
for h,d,r in R:
    if ALLG.match(h):continue
    if d or len(r)==1:
        for col,rel,con in r:
            if col=='TAG' and rel=='EQUALS':TAG[con].add(h)
            else:REST.append((h,True,[(col,rel,con)]))
    else:REST.append((h,False,r))
print('Tag-Regeln',len(TAG),'andere',len(REST))
def tr(p,col,rel,con,tags,t,ty):
    if col=='TAG':v=tags;ok=con in v;return ok if rel=='EQUALS' else not ok
    if col=='TITLE':s=t
    elif col=='TYPE':s=ty
    elif col=='VENDOR':s=(p.get('vendor') or '').lower()
    else:return False
    return {'EQUALS':s==con,'CONTAINS':con in s,'STARTS_WITH':s.startswith(con),'ENDS_WITH':s.endswith(con),'NOT_CONTAINS':con not in s,'NOT_EQUALS':s!=con}.get(rel,False)
O=[]
for p in P:
    if p['handle'] in E:continue
    n=LV.get(p['handle'],p);tags={x.lower() for x in n['tags']}|{x.lower() for x in PL.get(p['id'],[])};t=n['title'].lower();ty=(n.get('productType') or '').lower()
    if any(x in TAG for x in tags):continue
    if any(all(tr(p,c,r,k,tags,t,ty) for c,r,k in L) for h,_,L in REST):continue
    O.append(p)
print('ohne Menue-Kategorie',len(O),'von',len(P));C=collections.Counter(' > '.join((p.get('g') or 'ohne').split(' > ')[-2:]) for p in O);print(C.most_common(60))
json.dump([p['handle'] for p in O],open(S+'ohneheim.json','w'))
