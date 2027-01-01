import json,re
H=set(json.load(open('malen.json')));AUS=re.compile(r'mini-|graffiti-deck|korpermalen|zeichenbrett|72-teilig|eigenes-moti|herbstlandschaft-ddf503|malset-mit-zeichen')
Q={};
for l in open('frisch3.jsonl',encoding='utf8'):
    d=json.loads(l)
    if d.get('handle') not in H or AUS.search(d['handle']):continue
    t=d['title'];x=re.split('🛡️',re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',d['descriptionHtml'] or '')))[0]
    m=re.search(r'«([^»]+)»|"([^"]+)"',t);mo=(m.group(1) or m.group(2)) if m else None
    if not mo:
        mo=re.sub(r'(?i)\b(?:DIY|Digitales?|Digital|Malset|Malen nach Zahlen|Malen-nach-Zahlen|nach Zahlen|Malen|Komplettset|Set|Kit|Leinwandbild|Zahlenbild|für Zuhause|für Erwachsene|gerahmt|auf Leinwand|rahmenlos|mit Holzrahmen|mit Rahmen|mit Leinenrahmen|ohne Rahmen|mit oder ohne Rahmen|mit/ohne Rahmen|24 Farben|Motiv nach Wahl|Geschenkset|mit Acrylfarben|DIY-Set|mit Leinenrahmen|für Kinder|Motiv)\b|\d+ ?[x×] ?\d+ ?cm|[():]|–|-(?= )',' ',t)
        mo=re.sub(r'\s*,\s*(?=,|$)|^\s*,','',re.sub(r'\s+',' ',mo)).strip(' ,-&')
    if len(mo)<4:mo=None
    O={o['name']:[v['name'] for v in o['optionValues']] for o in d['options']};W=' '.join(v for V in O.values() for v in V)
    G=[];
    for a,b in re.findall(r'(\d{2,3}) ?[x×X] ?(\d{2,3}) ?(?:cm|CM|Cm)',W) or re.findall(r'(\d{2,3}) ?[x×X] ?(\d{2,3}) ?(?:cm|CM|Cm)',t+' '+x):
        g=f'{a} × {b}'
        if g not in G and int(a)>=15:G.append(g)
    p=[]
    if len(G)>1:p.append(f"{ {2:'Zwei',3:'Drei',4:'Vier'}.get(len(G),str(len(G)))} Grössen: "+', '.join(G[:-1])+' oder '+G[-1]+' cm')
    elif G:p.append(f'Grösse: {G[0]} cm')
    fr=re.search(r'(?i)rahmen|frame',W)
    if fr and re.search(r'(?i)ohne|kein|no fram|frameless',W) and re.search(r'(?i)(?<!ohne )(?<!kein )(?<!no )\b(?:mit )?rahmen|B Rahmen|innenrahmen|framed',W):p.append('Mit oder ohne Rahmen, wähle oben aus')
    elif re.search(r'(?i)rahmenlos|ohne (?:innen)?rahmen|frameless|no fram|kein rahmen',t+' '+W+' '+x):p.append('Wird ohne Rahmen geliefert')
    elif re.search(r'(?i)mit (?:holz|leinen)?rahmen|gerahmt',t):p.append('Mit Rahmen')
    n=sum(len(V) for k,V in O.items() if re.search(r'(?i)modell|motiv|farbe|stil|variante',k) and not re.search('(?i)rahmen',' '.join(V)))
    if n>1:p.append(f'{n} Motive zur Wahl')
    p.append('Im Set: Leinwand mit Zahlen, passende Farben'+(' und Pinsel' if re.search(r'(?i)pinsel',x) else ''))
    p.append('Tipp: Mit den dunklen Farben beginnen und jede Farbe gut trocknen lassen')
    e=(f'Bei diesem Malset ist das Motiv «{mo}» auf der Leinwand in nummerierte Felder eingeteilt.' if mo else 'Bei diesem Malset ist das Motiv auf der Leinwand in nummerierte Felder eingeteilt.')+' Zu jeder Zahl gehört eine Farbe, du malst Feld für Feld aus und brauchst dafür keine Vorkenntnisse. Das fertige Bild ist ein schöner Wandschmuck oder ein persönliches Geschenk.'
    Q[d['handle']]={'e':e,'p':p}
json.dump(Q,open('malen_q.json','w'),ensure_ascii=False);print(len(Q))
T={}
for l in open('frisch3.jsonl',encoding='utf8'):
    d=json.loads(l)
    if d.get('handle') in Q:T[d['handle']]=d['title']
for h,q in Q.items():
    m=re.search('«([^»]+)»',q['e']);print(T[h][:58],'|',m.group(1) if m else '—','|',' / '.join(q['p'][:-1])[:150])
