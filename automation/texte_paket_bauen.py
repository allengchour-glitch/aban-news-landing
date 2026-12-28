"""texte_paket_bauen.py BEFUNDE.json ORDNER PAKETE — legt ein_1.json … für den Ablauf .claude/workflows/texte-berichtigen.js an (Artikel frisch gelesen; BEFUNDE = {ID: [Satz, ..]})."""
import json,re,sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from kaufwille_zeile import gql
from concurrent.futures import ThreadPoolExecutor
bef=json.load(open(sys.argv[1])); O=sys.argv[2]; n=int(sys.argv[3])
I=[i for i in bef if re.fullmatch(r'\d{10,}',i)]
Q='''query($i:[ID!]!){nodes(ids:$i){... on Product{id handle title status productType descriptionHtml seo{title description} options{name optionValues{name hasVariants}} media(first:12){nodes{... on MediaImage{image{url}}}} variants(first:100){nodes{sku price selectedOptions{value} inventoryItem{unitCost{amount} measurement{weight{value}}}}}}}}'''
B=[I[k:k+6] for k in range(0,len(I),6)]
def hol(b): return [x for x in gql(Q,{'i':['gid://shopify/Product/'+i for i in b]})['nodes'] if x]
L=[]
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(hol,B): L+=r
ENDEN=('<div class="ls-produktdetails"','<div style="background:#f7faf7',"<h3>Versand &amp; Lieferung</h3>","<h3>Versand & Lieferung</h3>")
out=[]
for p in L:
    if p['status']!='ACTIVE': print('nicht aktiv',p['id'][-14:],p['title']); continue
    d=p['descriptionHtml'] or ''; k=min([d.index(e) for e in ENDEN if e in d] or [len(d)])
    f=re.search(r'<div class="ls-produktdetails">.*?</div>',d,re.S)
    vs=p['variants']['nodes']
    out.append({'id':p['id'].split('/')[-1],'handle':p['handle'],'titel':p['title'],'art':p['productType'],'kopf_html':d[:k],'fakten_html':f.group(0) if f else '',
      'seo_titel':p['seo']['title'],'seo_text':p['seo']['description'],'auswahl':{o['name']:[v['name'] for v in o['optionValues'] if v['hasVariants']] for o in p['options']},
      'varianten':[[' / '.join(o['value'] for o in v['selectedOptions']),float(v['price']),((v['inventoryItem'].get('measurement') or {}).get('weight') or {}).get('value')] for v in vs][:60],
      'bilder':[m['image']['url'] for m in p['media']['nodes'] if m.get('image')],'befunde':bef[p['id'].split('/')[-1]]})
out.sort(key=lambda x:len(json.dumps(x)),reverse=True)
for k in range(n): json.dump(out[k::n],open(f'{O}/ein_{k+1}.json','w'),ensure_ascii=False,indent=1)
print(len(out),[len(out[k::n]) for k in range(n)])
