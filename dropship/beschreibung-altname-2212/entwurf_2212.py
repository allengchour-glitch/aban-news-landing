import sys,json,glob; sys.path.insert(0,'automation')
from seo_autopilot import gql
N={8:'GPS-Tracker mit Mithoerfunktion laut Datenblatt',6:'geschlossene Kugelhaube fuer Katzen (Tierwohl)',20:'geschlossene Kugelhaube fuer Katzen (Tierwohl)',
124:'Winkelschleifer-Grundplatte: Datenblatt nennt Saegeblaetter (Verletzungsgefahr)',198:'Geraet zur Herstellung von Desinfektionsmittel (Biozidrecht)',
170:'Lockenstab: Variante und Stecker unbekannt, Bild US-Stecker',278:'Schluesselrohling: Fahrzeug nicht genannt, 315 MHz'}
P={}
for f in glob.glob('dropship/beschreibung-altname-2212/teil_*.jsonl'):
    for l in open(f):
        p=json.loads(l); 
        if p.get('nr') in N: P[p['nr']]=p
assert set(P)==set(N),set(N)-set(P)
for n in sorted(P):
    p=P[n]; gid='gid://shopify/Product/'+str(p['id']).split('/')[-1]
    if '--scharf' in sys.argv:
        gql('mutation($i:ProductUpdateInput!){productUpdate(product:$i){userErrors{message}}}',{'i':{'id':gid,'status':'DRAFT'}})
        gql('mutation($id:ID!,$t:[String!]!){tagsAdd(id:$id,tags:$t){userErrors{message}}}',{'id':gid,'t':['sicherheit-pruefen','entwurf-2212']})
    q=gql('query($id:ID!){product(id:$id){title status}}',{'id':gid}); q=(q.get('data') or q)['product']
    print(n,gid[-14:],q['title'],q['status'],'|',N[n],flush=True)
