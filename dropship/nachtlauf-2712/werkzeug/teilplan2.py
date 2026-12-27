import json,re,collections
T=json.load(open('titel_jetzt.json'));H=set(json.load(open('misch_h.json')))
AUS='593984|629300|718144|005312|c8b144|multifunktions-schmuckzange|kautschukarmband-096512|projektor|tiki|wanddekoration|bodhi|diamantmalerei|lochschuhe-100|punktbohrer|rucken-tattoo|sofa|einheitsfarbiger-schal|625800|integrierter-zange|626200|9678ab|fdec23|628900|620000|schal-und-kopftuch|822|fusselfreies|blush|aurora|verlangerungsgel|092224|858f5b|628800|lippenstift|lipglaze|cdacd1|yoga-und-muskel|stechpalmen|geknotetes|535936|make-up-pinsel|1b9d30|108672|867392|416704|lskette-fur-haustiere|tischdecke|609100$|619500|haustiere-usb|264832|633200|ac01e7|262368|f3bc31|616700|616100|620400|612500$|636100|631500|738944|489024|gr-klett|601600$'
G=r'(?:XXS|XS|S|M|L|XL|XXL|XXXL|XXXXL|\dXL|\d{2,3} ?cm|\d{2} ?[/-] ?\d{2}(?!\d)|\d{2}(?:[.,]5)?)'
A=re.compile(rf'^(?:Gr\. ?)?(?P<g>{G}) ?(?:-|,|·| ) ?(?P<f>[A-Za-zÄÖÜäöü].*)$');B=re.compile(rf'^(?P<f>[A-Za-zÄÖÜäöü0-9].*?) ?(?:-|,|·| ) ?(?P<p>US(?:A)?[ -]?(?:Gr\. ?)?|Gr\. ?|Nr\. ?|Übergrösse |Aussenlänge |Körpergrösse |Kettenlänge |Sohlenlänge |Sohle |Umfang )?(?P<g>{G}|\d{{2}} bis \d{{2}}|\d{{2}} To \d{{2}})$')
R=[];off=[]
for l in open('frisch.jsonl',encoding='utf8'):
    p=json.loads(l);h=p['handle']
    if h not in H or re.search(AUS,h):continue
    o=p['options'][0];V=[v if isinstance(v,str) else v.get('name','') for v in (o.get('values') or o.get('optionValues'))]
    best=None
    for r in(A,B):
        m=[r.match(v) for v in V]
        if all(m):
            t=[]
            for v,x in zip(V,m):
                f=x['f'].strip(' ,-·');g=x['g'];pp=(x.groupdict().get('p') or '').strip()
                f=re.sub(r'^J\d\d ','',f);f=re.sub(r'(?i) ?,? ?(?:pants|card|chip)$','',f).strip(' ,-');f=re.sub(r'(?i)tin foil gold','Goldfolie',f);f=re.sub(r'-Sohle$','',f);f=re.sub(r'^\d{4} ','',f)
                f=re.sub(r',? ?Grösse$','',f);f={'Rocket':'Rakete','Pink1':'Pink 2','Blacka':'Schwarz 2','Schwarz, Drehknopf Stil':'Schwarz','Artikel Rosa':'Rosa','Glanzleder Schwarz':'Schwarz glänzend','Streifenleder Schwarz':'Gestreift, Schwarz','Leopardenhaut Braun':'Leo Braun','Leopard Pink':'Leo Pink','Leopardenhaut Weiss':'Leo Weiss','Leopardenhaut Schwarz':'Leo Schwarz','Weiss-Herren':'Weiss, Herren','Weiss-Damen':'Weiss, Damen'}.get(f,f);f=re.sub(r'^(\w+?)e(?: (2))? Fitness Tasche$',lambda x:x[1]+(' 2' if x[2] else ''),f).replace('Rosa Fitness Tasche','Rosa')
                g=re.sub(r'\.5$',',5',g);g=re.sub(r'^(\d{2}) ?(?:-|/|bis|To) ?(\d{2})$',r'\1/\2',g);g=re.sub(r'(\d)cm',r'\1 cm',g)
                if pp.startswith('Aussen'):g+=' (aussen)'
                t.append([v,f,g])
            if len({(a[1].lower(),a[2]) for a in t})==len(t) and len({a[2] for a in t})>1:best=t;break
    if not best:off.append((h,[v for v,x in zip(V,[A.match(v) or B.match(v) for v in V]) if not x][:3]));continue
    # gleiche Farbe, andere Schreibweise zusammenfassen
    K={}
    for a in best:K.setdefault(a[1].lower(),a[1]);a[1]=K[a[1].lower()]
    F=list(dict.fromkeys(a[1] for a in best));GR=list(dict.fromkeys(a[2] for a in best))
    if len(F)*len(GR)>len(best)*2.2:off.append((h,['kein Raster',len(F),len(GR),len(best)]));continue
    R.append({'h':h,'id':p['id'] if str(p['id']).startswith('gid') else 'gid://shopify/Product/'+str(p['id']),'o':o['name'],'typ':p['productType'],'T':best,'F':F,'G':GR})
json.dump(R,open('teilplan_neu.json','w'),ensure_ascii=False);print(len(R),sum(len(r['T']) for r in R),'offen',len(off))
for r in R:print(r['h'][-24:],'|',' ; '.join(r['F'])[:150],'|',r['G'][0],'…',r['G'][-1],len(r['G']))
print('OFFEN');[print(a[-34:],b) for a,b in off]
