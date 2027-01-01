# Schwache Namen und unlesbare Auswahl in einer Kategorie-Tafel finden: python3 schwach.py live.json aus.json
import json,re,sys
L=json.load(open(sys.argv[1]));S=set();O=[]
W=r'(?i)minimalist|elegant|exklusiv|stilvoll|klassisch|hochwertig|vielseitig|einzigartig|modern|trendig|schlicht|edel|handgefertigt|handgemacht|handgewebt|handgewoben|premium|luxuri|charmant|zeitlos|multifunktional|praktisch|natürlich|bezaubernd|märchen|funkelnd|exquisit|extravagant|universal|ideal|perfekt|innovativ|robust|[A-Za-z]+ – |&| · |unisex|unique|design|stil(?:vest|e)?\b|für (?:Männer|Frauen|alle)|look\b'
C=r'(?i)^(?:modell|muster|stil|style|typ|motiv|variante|form|nr\.?|no\.?)\s*[a-z0-9]{1,3}$|^[A-Z]$|^[A-Z]{1,4}[-\d][\w-]*$|^\d{1,3}$|farbe \d|[a-z]+ \d$|phoenix|pflaumen|vulkan|hochwertig|elegant|[A-Z]{2,}\d{2,}'
for x in L:
    if x['h'] in S: continue
    S.add(x['h']);g=[]
    if re.search(W,x['t']): g.append('wort')
    if len(x['t'])<24: g.append('kurz')
    if len(x['t'])>60: g.append('lang')
    for o in x['o']:
        if o['n']=='Title' or 'röss' in o['n']: continue
        n=sum(bool(re.search(C,v)) for v in o['v'])
        if n and n*3>=len(o['v']): g.append('codes:'+o['n'])
    if g:O.append({**x,'grund':g})
json.dump(O,open(sys.argv[2],'w'),ensure_ascii=False);print(len(S),'Artikel, schwach',len(O))
for x in O:print(x['k'][:7],x['i'],x['grund'],'|',x['t'],'|',' ; '.join(o['n']+'='+', '.join(o['v'])[:90] for o in x['o'] if o['n']!='Title'))
