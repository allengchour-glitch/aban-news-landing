import json,re
REN={}
for q in ('final_namen.json','uhr_final.json','rest_final.json'):
    for f in json.load(open(q,encoding='utf8')):
        for o,r in f['ren'].items():
            for a,b in r:REN.setdefault(f['id'],{})[(o,a)]=b
fertig=set(j['id'] for j in json.load(open('pu_job.json',encoding='utf8')))
TYP={'Schmuck','Küche & Bar','Haustierbedarf','Wohnen & Deko','Aufbewahrung & Organizer','Haushalt & Wohnen','Beleuchtung','Basteln & DIY','Beauty-Tools','Gadget','Accessoires','Hautpflege'}
AUS=re.compile(r'tablet|laptop|(^|-)tv-|monitor|projektor|navigator|play-screen|bildschirm|gewinde|schraub|rundschleif|koffer|echte-leder-hundeleine|staubabdeckung')
def z(n):
    x=round(float(n.replace(',','.'))*2.54*2)/2;return (str(int(x)) if x==int(x) else str(x).replace('.',','))
ZS={'5':'13','5.5':'14','6':'15','6.5':'16,5','7':'18','7.5':'19','8':'20','8.5':'21,5','9':'23','9.5':'24','10':'25','14':'35','16':'40','18':'45','20':'50','22':'55','24':'60','26':'65','28':'70','30':'75'}
SONDER={'6 Zoll Blau und 7 Zoll Blau':'Blau, Set mit 15 und 18 cm'}
def neu(v,typ):
    x=v
    if v in SONDER:return SONDER[v]
    if typ=='Schmuck':
        def sz(m):
            k=m[1].replace(',','.');return f"{ZS.get(k) or z(k)} cm ({m[1].replace('.',',')} Zoll)"
        x=re.sub(r'(?i)^(\d+) ?inch(?:es)? (\d+) ?cm$',lambda m:f'{m[2]} cm ({m[1]} Zoll)',x)
        if not re.search(r'cm \(',x):x=re.sub(r'(?i)\b(\d+(?:[.,]\d+)?) ?(?:zoll|inch(?:es)?)\b',sz,x)
        x=re.sub(r'^([\d,]+ cm \([\d,]+ Zoll\)) ([A-ZÄÖÜ].+)$',r'\2, \1',x);x=re.sub(r'^(\d+) mm ([\d,]+ cm)',r'\1 mm breit, \2',x)
        x=re.sub(r'^([^,]+?)-([\d,]+ cm)',r'\1, \2',x);return x
    x=re.sub(r'(?i)^(\d{1,2}) (\d{2})inch$',lambda m:f'{z(m[1])} × {z(m[2])} cm',x)
    x=re.sub(r'(?i)(\d+(?:[.,]\d+)?) ?[x×X] ?(\d+(?:[.,]\d+)?) ?[x×X] ?(\d+(?:[.,]\d+)?) ?(?:zoll|inch(?:es)?)\b',lambda m:f'{z(m[1])} × {z(m[2])} × {z(m[3])} cm',x)
    x=re.sub(r'(?i)\bW(\d{2})xL(\d{2,3}) ?inch(?:es)?\b',lambda m:f'{z(m[1])} × {z(m[2])} cm',x)
    x=re.sub(r'(?i)(\d+(?:[.,]\d+)?) ?[x×X] ?(\d+(?:[.,]\d+)?) ?(?:zoll|inch(?:es)?)\b',lambda m:f'{z(m[1])} × {z(m[2])} cm',x)
    x=re.sub(r'(?i)\b(\d+(?:[.,]\d+)?) ?(?:zoll|inch(?:es)?)\b',lambda m:f'{z(m[1])} cm',x)
    x=re.sub(r'(?i)^([\d,]+ cm) (?:flache schale|flacher teller|runder flacher teller|flachteller|flat pan)$',r'Flacher Teller, \1',x)
    x=re.sub(r'(?i)^([\d,]+ cm) (?:tiefe teller|deep dish)$',r'Tiefer Teller, \1',x);x=re.sub(r'(?i)^([\d,]+ cm) hat bowl$',r'Hutschale, \1',x)
    x=re.sub(r'^([\d,]+ cm) hochpreisige Reisschale$',r'Reisschale, \1',x);x=re.sub(r'^([\d,]+ cm) Einzelprodukt Lotusplatte$',r'Lotusteller, \1',x)
    x=re.sub(r'^([\d,]+ cm) (.+?) Platte$',lambda m:f"{ {'Klare Farbe':'Weiss','Schwarze Farbe':'Schwarz','Weiden':'Weide'}.get(m[2],m[2])}, {m[1]}",x);x=re.sub(r'^([\d,]+ cm) Weidenplatte$',r'Weide, \1',x)
    x=re.sub(r'^([\d,]+ cm) (.+?) runde Schale$',r'\2, \1',x)
    x=re.sub(r'^([\d,]+ cm) ([A-ZÄÖÜ][^,]*)$',r'\2, \1',x)
    x=re.sub(r'^13x4 headset, ?([\d,]+ cm)$',r'\1',re.sub(r'^([\w ]+)-([\d,]+ cm)$',r'\1, \2',x))
    x=re.sub(r' · 1PC$','',x)
    x=re.sub(r'^([A-ZÄÖÜ][^,·×]*?[a-zäöü]) ([\d,]+ cm)$',r'\1, \2',x) if not re.search(r'(?i)generation|modell|eckig|rund|form',x) else x
    x=x.replace('Blumen- und Vogel,','Blumen und Vögel,')
    return x
O=[];n=0;ON={}
for l in open('texte.jsonl',encoding='utf8'):
    p=json.loads(l)
    if p['productType'] not in TYP or p['id'] in fertig or AUS.search(p['handle']):continue
    ren={}
    for o in p['options']:
        V=[REN.get(p['id'],{}).get((o['name'],v),v) for v in o['values']]
        W=[v for v in V if re.search(r'(?i)\d\s?(?:zoll|inch(?:es)?)\b',v) and not re.search(r'\bcm\b',v)]
        if not W or any(re.search(r'\d/\d|\d \dinch',v) for v in W):continue
        N=[neu(v,p['productType']) if v in W else v for v in V]
        if len(set(x.lower() for x in N))!=len(N):print('doppelt',p['handle'][-40:],W[:4]);continue
        r=[[a,b] for a,b in zip(V,N) if a!=b]
        if r:ren[o['name']]=r;n+=len(r)
    if ren:O.append({'id':p['id'],'handle':p['handle'],'titel':p['title'],'ren':ren});ON.update({p['handle']:[o['name'],('Haarlänge' if 'peruck' in p['handle'] else 'Grösse')] for o in p['options'] if o['name'] in('Farbe','Modell','Ausführung') and o['name'] in ren and all(re.match(r'^[\d,]+ cm(?: \([\d,]+ Zoll\))?$|^[\d,]+ × [\d,]+ cm$',dict(ren[o['name']]).get(v,v)) for v in o['values'])})
print(len(O),n);json.dump(O,open('zoll_final.json','w'),ensure_ascii=False);json.dump(ON,open('zoll_namen.json','w'),ensure_ascii=False);print(ON)
for x in O:
    for o,r in x['ren'].items():print(x['handle'][-30:],'|',o,'|',' ; '.join(f'{a} => {b}' for a,b in r[:12])[:420])
