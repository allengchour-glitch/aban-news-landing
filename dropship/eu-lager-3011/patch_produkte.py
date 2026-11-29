import sys,json,time
sys.path.insert(0,'/home/user/aban-news-landing/automation')
from kaufwille_zeile import gql
D='/home/user/aban-news-landing/dropship/eu-lager-3011/'
LIVE='--live' in sys.argv
q='''query($c:String){products(first:50,after:$c,query:"tag:eu-lager status:active"){pageInfo{hasNextPage endCursor} nodes{id handle tags descriptionHtml}}}'''
out=[];c=None
while True:
    d=gql(q,{"c":c})['products']; out+=d['nodes']
    if not d['pageInfo']['hasNextPage']: break
    c=d['pageInfo']['endCursor']
assert len(out)==25, len(out)
json.dump([{"id":p['id'],"handle":p['handle'],"tags":p['tags'],"descriptionHtml":p['descriptionHtml']} for p in out],open(D+'produkte.vor-eu-3011.json','w'),ensure_ascii=False,indent=1)
ALT='Lieferung 2–7 Werktage'; NEU='Lieferung 10–20 Werktage'
nd=sum(1 for p in out if ALT in (p['descriptionHtml'] or ''))
print(len(out),'Produkte | Text 2–7 in',nd,'| mit schnelle-lieferung',sum('schnelle-lieferung' in p['tags'] for p in out))
if not LIVE: print('TROCKEN'); sys.exit()
for p in out:
    rem=[t for t in ('eu-lager','schnelle-lieferung') if t in p['tags']]
    r=gql('mutation($id:ID!,$t:[String!]!){tagsRemove(id:$id,tags:$t){userErrors{message}}}',{"id":p['id'],"t":rem})
    e=r['tagsRemove']['userErrors']
    if e: print('TAGFEHLER',p['handle'],e)
    if ALT in (p['descriptionHtml'] or ''):
        r=gql('mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{message}}}',{"p":{"id":p['id'],"descriptionHtml":p['descriptionHtml'].replace(ALT,NEU)}})
        e=r['productUpdate']['userErrors']
        if e: print('TEXTFEHLER',p['handle'],e)
    time.sleep(0.4)
# Rücklesen
time.sleep(5)
d=gql('{a:products(first:1,query:"tag:eu-lager status:active"){nodes{handle}} b:products(first:1,query:"tag:schnelle-lieferung tag:eu-lager"){nodes{handle}}}')
print('noch eu-lager:',d['a']['nodes'],d['b']['nodes'])
ok=0
for p in out:
    n=gql('query($id:ID!){product(id:$id){tags descriptionHtml}}',{"id":p['id']})['product']
    if 'eu-lager' not in n['tags'] and 'schnelle-lieferung' not in n['tags'] and ALT not in n['descriptionHtml']: ok+=1
print('Rücklesen ok',ok,'von',len(out))
