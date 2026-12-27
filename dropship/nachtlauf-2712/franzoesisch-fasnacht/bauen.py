import json,re,html,collections
B='/tmp/claude-0/s/427061884732/scratchpad/frfas/'
S=json.load(open(B+'shop.json'));C={a['handle']:a for a in json.load(open(B+'cg.json'))}
TIT={'Cowboyhut rosa mit Glitzer':'Chapeau de cow-boy rose à paillettes','Party-Jacke Regenbogen-Leopard für Damen':'Veste à sequins léopard arc-en-ciel pour femme','Party-Jacke mit Flamingo-Print für Herren':'Veste à imprimé flamants roses pour homme','Zylinder Steampunk «Keypunk», bordeauxrot':'Haut-de-forme steampunk « Keypunk », bordeaux'}
LAB={'Marke':'Marque','Anlass':'Occasion','Farbe':'Couleur','Lieferumfang':'Contenu','Masse':'Dimensions'}
W={'Fasnacht':'Carnaval','Mottoparty':'soirée à thème','Theater':'théâtre','Halloween':'Halloween','Polterabend':'enterrement de vie de célibataire','Kindergeburtstag':'anniversaire d’enfant','Sommerparty':'fête d’été','Piraten':'pirates','LGBTQI':'LGBTQI','Weihnachten':'Noël',
'schwarz':'noir','weiss':'blanc','gold':'doré','gelb':'jaune','braun':'brun','silber':'argenté','beige/hautfarbig':'beige/couleur chair','grün':'vert','blond':'blond','blau':'bleu','pink/rosa':'rose vif/rose',
'1 Stück':'1 pièce','1 Hut':'1 chapeau','Hut':'1 chapeau','Umhang':'1 cape','1 Hals- und 1 Armkette':'1 collier et 1 bracelet','1 Hut mit Haaren':'1 casquette avec cheveux','Kleid, Kopfteil & Halsband':'robe, coiffe et ras-de-cou','1 Kette':'1 collier','Umhang mit Kapuze, Maske und Gürtel':'cape à capuche, masque et ceinture','1 Schleier':'1 voile','Hose, Shirt, Mütze':'pantalon, t-shirt, bonnet','T-Shirt, Kappe und Augenmaske':'t-shirt, casquette et loup','1 Paar':'1 paire','88cm':'88 cm','35cm':'35 cm','Widmann':'Widmann','CHAKS':'CHAKS'}
F={'<h4>Details</h4>':'<h4>Détails</h4>','<h4>Warum bei LuxeStyle kaufen?</h4>':'<h4>Pourquoi acheter chez LuxeStyle ?</h4>',
'<li>🇨🇭 <strong>Versand ab Schweizer Lager</strong> mit DPD, meist in 2–3 Werktagen bei dir</li>':'<li>🇨🇭 <strong>Expédition depuis un entrepôt suisse</strong> avec DPD, le plus souvent chez toi en 2 à 3 jours ouvrables</li>',
'<li>🚚 Bestellst du nur Artikel ab Schweizer Lager, ist der Versand in die Schweiz gratis</li>':'<li>🚚 Si tu commandes uniquement des articles en stock en Suisse, la livraison en Suisse est gratuite</li>',
'<li>↩️ 30 Tage Rückgaberecht</li>':'<li>↩️ Retour possible pendant 30 jours</li>',
'<li>🔒 Kauf auf Rechnung mit Klarna · TWINT · Karten · PayPal · Apple Pay</li>':'<li>🔒 Paiement sur facture avec Klarna · TWINT · cartes · PayPal · Apple Pay</li>',
'<li>💬 Schweizer Support: info@luxestyle.ch</li>':'<li>💬 Service client en Suisse : info@luxestyle.ch</li>','<!-- ls-xsell-v1 -->':'<!-- ls-xsell-v1 -->'}
X={'Kostüm-Zubehör':'Accessoires de déguisement','Kostüme ab Schweizer Lager':'Déguisements en stock en Suisse','Hüte und Kopfschmuck':'Chapeaux et coiffes','Perücken':'Perruques','Kinderkostüme':'Déguisements pour enfants','Masken':'Masques'}
esc=lambda s:html.escape(s.strip(),quote=False)
def z(l):
    k=re.sub(r'\s+',' ',l)
    if k in F:return F[k]
    m=re.fullmatch(r'<li> ?<strong>(\w+):</strong> (.*?)</li>',k)
    if m:
        w=html.unescape(m[2]).strip()
        if w in W:v=W[w]
        else:v=', '.join(W[x.strip()] for x in w.split(','))
        return f'<li><strong>{LAB[m[1]]} :</strong> {esc(v)}</li>'
    if k.startswith('<p><strong>🛍️'):
        n=k.replace('Das könnte dir auch gefallen:','Cela pourrait aussi te plaire :').replace('href="/collections/','href="/fr/collections/')
        return re.sub(r'>([^<>]+)</a>',lambda m:'>'+X[m[1]]+'</a>',n)
    raise KeyError(k)
O=[]
for p in S:
    c=C[p['handle']];d=p['descriptionHtml'];m=re.search(r'<h[2-6]\b|<ul\b|<!-- ls',d);r=d[m.start():]
    b='<p>'+esc(c['text'])+'</p>'
    r=re.sub(r'<h\d[^>]*>.*?</h\d>|<li>[\s\S]*?</li>|<p>[\s\S]*?</p>|<!--.*?-->',lambda m:z(m[0]),r);b+=r
    t=TIT.get(p['title'],c['titel']);st=c['suchtitel'];sd=c['suchtext'].strip()
    if re.search('Party Fashion|rose Girls',st+sd):print('Suchtitel?',p['handle'],st,'/',sd)
    mt=st+' | LuxeStyle CH';md=sd+' En stock en Suisse, livré le plus souvent en 2 à 3 jours ouvrables.'
    if len(mt)>70:mt=st
    if len(md)>160:md=sd+' En stock en Suisse, livraison rapide.'
    O.append({'id':p['id'],'h':p['handle'],'dig':p['dig'],'t':{'title':t,'body_html':b,'meta_title':mt,'meta_description':md}})
json.dump(O,open(B+'fr.json','w'),ensure_ascii=False)
print(len(O),'mt',max(len(o['t']['meta_title']) for o in O),'md',max(len(o['t']['meta_description']) for o in O),'title',max(len(o['t']['title']) for o in O))
print('deutsch rest',[o['h'] for o in O if re.search(r'\b(und|für|mit|Fasnacht|Versand|Werktag)\b',re.sub(r'<[^>]+>',' ',o['t']['body_html'])+o['t']['title']+o['t']['meta_description'])][:10])
print(O[40]['t']['body_html']);print(O[40]['t']['meta_title'],'|',O[40]['t']['meta_description'])
print(collections.Counter(q['name'] for p in S for q in p['options']),{v for p in S for q in p['options'] if q['name']!='Title' for v in q['values']})
