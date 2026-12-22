import sys; sys.path.insert(0,'automation')
from seo_autopilot import gql
P={'15523906584961':('medizinprodukt-pruefen','Lungenreinigungstropfen: Heilaussage'),
'15508446740865':('medizinprodukt-pruefen','Zahnaufhellung: Datenblatt 6 % Wasserstoffperoxid'),
'15480410243457':('sicherheit-pruefen','Kindersitzerhoehung: keine Zulassung belegt'),
'16615390740871':('klinge-ch','Zigarrenschneider: Edelstahlklinge'),
'15483877228929':('medizinprodukt-pruefen','Haarspray: Bilder und Lieferant versprechen Haarwuchs'),
'16808312537479':('medizinprodukt-pruefen','Hautverjuengung: Ultraschallgeraet (Ultrasonic Knife)'),
'15499449336193':('sicherheit-pruefen','Teleskop mit Richtmikrofon zum Mithoeren')}
for i,(t,g) in P.items():
    gid='gid://shopify/Product/'+i
    r=gql('mutation($i:ProductUpdateInput!){productUpdate(product:$i){product{status} userErrors{message}}}',{'i':{'id':gid,'status':'DRAFT'}})
    gql('mutation($id:ID!,$t:[String!]!){tagsAdd(id:$id,tags:$t){userErrors{message}}}',{'id':gid,'t':[t,'entwurf-2212']})
    q=gql('query($id:ID!){product(id:$id){title status tags}}',{'id':gid})
    p=(q.get('data') or q)['product']
    print(i,p['title'],p['status'],t in p['tags'],'|',g,flush=True)
