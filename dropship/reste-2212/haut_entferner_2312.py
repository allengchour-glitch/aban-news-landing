"""Muttermal-/Warzen-Entferner auf Entwurf (23.12.2026). Sicherung haut_entferner_2312.json; --zurueck = Status + Tags zurück."""
import sys,json,os
sys.path.insert(0,'automation')
from seo_autopilot import gql
from gefahrgut_regel import gefahrgut
S='dropship/reste-2212/haut_entferner_2312.json';T='haut-entferner-gesundheit'
I='15523850453377 15524868391297 16800052412807 16801703362951 16802864365959 16803468640647 16803802349959 16804509647239 16805469553031 16815830237575'.split()
Q='query($i:[ID!]!){nodes(ids:$i){... on Product{id title status tags}}}'
lies=lambda:gql(Q,{'i':['gid://shopify/Product/'+x for x in I]})['nodes']
M='mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{message}}}'
if '--zurueck' in sys.argv:
    for p in json.load(open(S)):print(gql(M,{'p':{k:p[k] for k in('id','status','tags')}}))
    sys.exit()
A=lies()
if not os.path.exists(S):json.dump(A,open(S,'w'),ensure_ascii=False,indent=1)
for p in A:
    assert gefahrgut(p['title'])['klasse']=='haut_entferner',p['title']
    e=gql(M,{'p':{'id':p['id'],'status':'DRAFT','tags':p['tags']+[T]}})['productUpdate']['userErrors']
    if e:print(p['title'],e)
for p in lies():print(p['status'],T in p['tags'],p['title'])
