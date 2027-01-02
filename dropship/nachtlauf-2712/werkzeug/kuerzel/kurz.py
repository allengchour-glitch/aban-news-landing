# Kürzel in der Auswahl finden: python3 kurz.py aktopt.jsonl aus.json
import json,re,sys,collections
A=[json.loads(l) for l in open(sys.argv[1],encoding='utf8')];A=[a for a in A if 'options' in a]
GR=re.compile(r'gr[öo]sse|länge|abmessung|durchmesser|menge|volumen|inhalt|breite|höhe|size|leistung|speicher|alter|stärke|dioptr|umfang|stück',re.I)
W=r'(?:modell|stil|muster|typ|variante|ausführung|farbton|farbe|style|type|nr\.?|no\.?|nummer|design|form|motiv|bild|set|paket|option|art|version|serie|figur|bär|blume|color|figure|picture|pattern|model)'
P=[re.compile(r'^'+W+r'\s?[-·]?\s?(?:[A-Z]{1,3}[- ]?\d{0,4}[A-Z]?|\d{1,4}[A-Za-z]{0,2})$',re.I),re.compile(r'^[A-Z]{1,5}[- ]?\d{1,7}[A-Z]{0,3}(?:-\d+)?$'),re.compile(r'^\d{1,3}[A-Za-z]$'),re.compile(r'^[A-Z]$'),re.compile(r'^\d{1,3}$'),re.compile(r'^#?\d{1,6}#$|^#\d+$'),re.compile(r'^[A-Z]{2,4}\d{3,}.*$')]
OKK=re.compile(r'^(?:XXS|XS|S|M|L|XL|XXL|XXXL|[2-9]XL|US ?\d|EU ?\d|UK ?\d|USB|LED|A4|A5|A3|B5|RGB|ABS|AC|DC|12V|24V|220V|3D|4K|2K|M8|M10|E27|E14|G9)$')
aus=[]
for a in A:
    for o in a['options']:
        v=[x['name'] for x in o['optionValues']]
        if o['name']=='Title' or GR.search(o['name']):continue
        if re.search('buchstab|initial',o['name'],re.I) or (len(v)>=15 and sum(len(x.strip())==1 and x.strip().isalpha() for x in v)>.8*len(v)):continue  # BUCHSTABEN
        k=[x for x in v if any(p.match(x.strip()) for p in P) and not OKK.match(x.strip())]
        if len(k)>=2 and len(k)>=.5*len(v):aus.append([a['handle'],a['title'],o['name'],a['productType'],v,len(k),a['tags']])
json.dump(aus,open(sys.argv[2],'w'),ensure_ascii=False)
print(len(A),'aktive, mit Kürzeln',len(aus),'Werte',sum(x[5] for x in aus));print(collections.Counter(x[3] for x in aus).most_common(40))
n=collections.Counter(min(len(x[4]),30)//5*5 for x in aus);print(sorted(n.items()))
