import json,re,collections
REN={}
for f in json.load(open('final_namen.json',encoding='utf8')):REN[f['id']]={(o,a):b for o,r in f['ren'].items() for a,b in r}
fertig=set(json.loads(l)['handle'] for l in open('verschl_cj.jsonl',encoding='utf8'))|{'bohmische-sommersandalen-flach-1940fa','leder-sneaker-mit-seitenreissverschluss-630000'}
G=r'(?P<g>(?:XXS|XS|S|M|L|XL|XXL|XXXL|XXXXL|\dXL)|\d{2}(?:[.,]5)?|\d{2} ?[/–-] ?\d{2}(?:,5)?|\d{1,3}(?:[.,]\d)? ?cm|\d{1,2} ?(?:Monate|M)|\d{1,2} ?[–-] ?\d{1,2} ?(?:Monate|M)|\d{1,2}(?: ?[–-] ?\d{1,2})? ?(?:Jahre|J|Y)|\d{1,2} \(Plus\)|\d{1,2}|Einheitsgrösse)'
S=re.compile(r'^(?P<f>.+?)(?: · |, | - |-| / )(?P<p>Gr\. ?|Grösse ?|EU ?|EU-Grösse ?|innen ?|Innenlänge ?)?'+G+r'(?: \((?P<z>US [\d,]+|Erwachsene)\))?$')
def norm(m):
    g=m['g'].strip();p=(m['p'] or '').strip()
    g=re.sub(r'^(\d+) ?M$',r'\1 Monate',g);g=re.sub(r'^(\d+) ?[–-] ?(\d+) ?(?:M|Monate)$',r'\1–\2 Monate',g);g=re.sub(r'^(\d+)(?: ?[–-] ?(\d+))? ?(?:J|Y|Jahre)$',lambda x:x[1]+('–'+x[2] if x[2] else '')+' Jahre',g)
    g=re.sub(r'^(\d\d) ?[–/-] ?(\d\d(?:,5)?)$',r'\1/\2',g);g=re.sub(r'^([\d.,]+) ?cm$',lambda x:x[1].replace('.',',')+' cm',g);g=re.sub(r'^(\d\d)\.5$',r'\1,5',g)
    if p.lower().startswith('innen') and 'cm' in g:g='innen '+g
    if m['z']:g+=f" ({m['z']})"
    return m['f'].strip(' ,-·'),g
R=[];grund=collections.Counter()
for l in open('texte.jsonl',encoding='utf8'):
    p=json.loads(l)
    if len(p['options'])!=1 or p['handle'] in fertig:continue
    o=p['options'][0]
    if len(o['values'])<4 or re.search(r'(?i)^(grösse|länge|volumen|masse|menge|stück|leistung|kapazität)',o['name']):continue
    V=[(v,REN.get(p['id'],{}).get((o['name'],v),v)) for v in o['values']]
    m=[S.match(n) for _,n in V]
    k=sum(1 for x in m if x)
    if k<len(V)*0.9:continue
    if k<len(V):grund['nicht alle']+=1;R.append({'h':p['handle'],'offen':[n for (a,n),x in zip(V,m) if not x][:4],'typ':p['productType']});continue
    T=[norm(x) for x in m]
    if len(set(T))!=len(T):grund['doppelt']+=1;R.append({'h':p['handle'],'offen':['doppelt'],'typ':p['productType']});continue
    F=list(dict.fromkeys(t[0] for t in T));GR=list(dict.fromkeys(t[1] for t in T))
    if len(GR)<2 or len(F)*len(GR)>len(T)*2.6:grund['kein Raster']+=1;continue
    if sum(1 for f in F if re.search(r'(?:-| |·)\d{2}$',f))>len(F)*0.6:grund['drei Achsen']+=1;R.append({'h':p['handle'],'offen':['drei Achsen',F[:3]],'typ':p['productType']});continue
    # Einheit ohne Aussage (reine Zahl 1-2stellig unter 13 bei Nicht-Schuhen) auslassen
    if any(re.fullmatch(r'\d{1,2}',g) for g in GR) and p['productType'] not in('Kinderschuhe','Damenschuhe','Herrenschuhe','Sportschuhe','Schuhe','Damenmode') :
        if not all(int(g.split()[0])>=14 for g in GR if re.fullmatch(r'\d{1,2}',g)):grund['Zahl unklar']+=1;continue
    R.append({'h':p['handle'],'id':p['id'],'o':o['name'],'typ':p['productType'],'T':[[n,*t] for (a,n),t in zip(V,T)],'F':F,'G':GR})
ok=[r for r in R if 'T' in r];print('teilbar',len(ok),'Varianten',sum(len(r['T']) for r in ok),dict(grund))
print(collections.Counter(r['typ'] for r in ok).most_common(15))
for r in ok[:200:5]:print(r['h'][-36:],'|',r['o'],'|',' ; '.join(r['F'][:7]),'|',' ; '.join(r['G'][:12]))
print('--- offen');[print(r['h'][-40:],r['typ'],r['offen']) for r in R if 'T' not in r]
json.dump(ok,open('teilplan.json','w'),ensure_ascii=False)
