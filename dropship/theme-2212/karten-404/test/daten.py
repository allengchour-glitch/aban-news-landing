import sys,json; sys.path.insert(0,'automation')
from seo_autopilot import gql
D=sys.argv[1]
F='id handle title tags featuredImage{url} variants(first:100){nodes{id price compareAtPrice availableForSale unitPrice{amount}}}'
def pr(n):
    v=[{'price':round(float(x['price'])*100),'compare_at_price':round(float(x['compareAtPrice'])*100) if x['compareAtPrice'] else None,'available':x['availableForSale'],'quantity_price_breaks':[]} for x in n['variants']['nodes']]
    ps=[x['price'] for x in v]; av=[x for x in v if x['available']]
    return dict(id=n['id'].split('/')[-1],handle=n['handle'],title=n['title'],url='/products/'+n['handle'],tags=n['tags'],featured_image=(n['featuredImage'] or {}).get('url'),variants=v,available=bool(av),price=min(ps),price_min=min(ps),price_max=max(ps),price_varies=min(ps)!=max(ps),selected_or_first_available_variant=(av or v)[0])
out={}
for t in sys.argv[2:]:
    if t.startswith('c:'):
        r=gql('query($h:String!){c:collectionByHandle(handle:$h){products(first:24){nodes{'+F+'}}}}',{'h':t[2:]}); 
        ns=r.get('data',r)['c']['products']['nodes']; out[t]=[n['handle'] for n in ns]
    elif t.startswith('s:'):
        r=gql('query($q:String!){products(first:20,query:$q){nodes{'+F+'}}}',{'q':t[2:]+' status:active'}); ns=r.get('data',r)['products']['nodes']
    for n in ns: out[n['handle']]=pr(n)
json.dump(out,open(D+'/daten.json','w'),ensure_ascii=False); print(len(out))
for h,p in out.items():
    if isinstance(p,dict) and p['price_varies']: print(h,p['selected_or_first_available_variant']['price'],p['price_min'],p['price_max'])
