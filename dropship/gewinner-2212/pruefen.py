"""Rücklesen: Texte/SEO/Bilder live gegen Soll, SKU/Preis/Handle/Tags gegen Sicherung."""
from lib import *; from texte import *
import re
def z(o): print(('OK  ' if o[1] else 'FEHLER ')+o[0])
for n in (16592643817863,15450836566401,16610153759111,15447581327745,15500928680321):
    a=json.load(open(D+f'produkt-{n}.json')); b=prod(n)['product']; f=lambda r:sorted((v['id'],v['sku'],v['price']) for v in r['variants']['nodes'])
    z((f'{n} Varianten/SKU/Preis gleich',f(a)==f(b))); z((f'{n} Handle, Status',(a['handle'],a['status'])==(b['handle'],b['status'])))
    if sorted(a['tags'])!=sorted(b['tags']): print('   Tags',set(a['tags'])^set(b['tags']))
    print('  ',b['title'],'|',b['seo']); print('   erste Varianten',[v['title'] for v in b['variants']['nodes'][:4]]); print('   Medien',len(a['media']['nodes']),'→',len(b['media']['nodes']),[m['id'][-6:] for m in b['media']['nodes'][:5]],'ohne Variantenbild',sum(not v['media']['nodes'] for v in b['variants']['nodes']))
    print('   FR',[(t['key'],t['outdated']) for t in b['translations']])
    print('   Alt leer/alt',[m['id'][-6:] for m in b['media']['nodes'] if not m['alt'] or 'LuxeStyle' in m['alt'] or m['alt']=='Rizinusöl-Wickel wiederverwendbar'])
w=prod(16592643817863)['product']; h=json.load(open(D+'produkt-16592643817863.json'))
z(('Wickel-SEO unverändert',w['seo']==h['seo'])); t=w['descriptionHtml']; z(('Wickel-Text',norm(t)==norm(wickel(h['descriptionHtml'])) if (norm:=lambda s:re.sub(r'\s+','',s)) else 0))
ziele=set(re.findall(r'/products/([a-z0-9-]+)',t)); print({x:gql('query($h:String!){productByHandle(handle:$h){status}}',{'h':x})['productByHandle'] for x in ziele})
c=gql('{collectionByHandle(handle:"rizinusoel"){descriptionHtml seo{title description} translations(locale:"fr"){key outdated}} articles(first:1,query:"handle:rizinusoel-wickel-anwendung-anleitung"){nodes{id title body translations(locale:"fr"){key value outdated} seo:metafields(first:5,namespace:"global"){nodes{key value}}}}}')
print(c['collectionByHandle']['seo'],[(x['key'],x['outdated']) for x in c['collectionByHandle']['translations']]); A=c['articles']['nodes'][0]
fr=[x['value'] for x in A['translations'] if x['key']=='body_html'][0]
z(('Ratgeber DE','Unser Wickel:' in A['body'] and 'deutlich günstiger' not in A['body'] and A['body'].count('2212.jpg')==2)); z(('Ratgeber FR','Notre compresse' in fr and fr.count('2212.jpg')==2)); print(A['seo'],[(x['key'],x['outdated']) for x in A['translations']])
