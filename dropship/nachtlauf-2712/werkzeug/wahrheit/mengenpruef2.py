# Gegenrichtung: Die Packliste nennt mehrere verschiedene Teile, der Name im Shop nur eines (Käuferin weiss nicht, dass mehr dabei ist)
import json,re,sys,importlib.util
s=open('hl/mengenpruef.py',encoding='utf8').read().split("N=json.load(open('hl/neue_namen.json'))")[0]
exec(s)
N=json.load(open('hl/neue_namen.json'));O=[]
SET=re.compile(r'set\b|sets\b|teilig|teiler|und\b|mit\b|\+|2er|3er|anzug|pyjama|bikini|kombi|paar|stück|kit\b|in 1',re.I)
K=re.compile(r'\b(pants?|trousers|skirt|shorts|coat|jacket|vest|hat|cap|gloves?|socks|scarf|belt|bag|dress|top|shirt|t-shirt|sweater|hoodie|bra|briefs?|panties|leggings|cardigan|blazer|suspender|tie)\b',re.I)
for l in open('hl/texte2.jsonl',encoding='utf8'):
    d=json.loads(l);h=d['h'];t=N.get(h) or d.get('t') or ''
    if h not in P or SET.search(t) or not re.search('mode|kleid|baby|kinder|sport',d.get('ty') or '',re.I):continue
    k={x.lower().rstrip('s') for x in K.findall(P[h])}
    if {'short','pant'}<=k or len(k)>=2:O.append((d.get('ty'),t,P[h][:90],h))
print(len(O))
for x in O[:70]:print(x[0],'|',x[1][:50],'|',x[2],'|',x[3])
