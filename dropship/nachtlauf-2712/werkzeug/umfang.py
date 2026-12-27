# Lieferumfang gegen Titel: Titel verspricht mehrere Teile, die Packliste nennt nur eines
import json,re,html,sys
A={}
for l in open('mode.jsonl',encoding='utf8'):
    p=json.loads(l)
    if 'handle' in p:A[p['handle']]=p
MEHR=re.compile(r'anzug|anzüge|\bset\b|sets\b|-set\b|zweiteil|dreiteil|\d-teilig|teiler|kombi|outfit|doppelpack',re.I)
TEIL=r'jacket|coat|top|shirt|blouse|dress|skirt|pants?|trousers?|shorts?|vest|waistcoat|suit|set|hoodie|sweater|sweatshirt|cardigan|bra|panty|panties|briefs?|bikini|swimsuit|scarf|hat|belt|gloves?|socks?|leggings?|jeans|jumpsuit|robe|pajamas?|kimono|cape|clothes|garment|tie|bow|headband|sleeves?'
R=[]
for l in open('gr_cj.jsonl',encoding='utf8'):
    r=json.loads(l);p=A.get(r['h'])
    if not p or not r['html'] or not MEHR.search(p['title']):continue
    t=html.unescape(re.sub(r'<[^>]+>',' ',r['html']));t=re.sub(r'\s+',' ',t);m=re.search(r'Pack(?:ing|age) ?(?:list|includes?|contents?)?\s*[:：]\s*(.{0,140}?)(?:Product Image|$)',t,re.I)
    pk=m[1].strip() if m else ''
    if not pk:R.append((r['h'],p['title'],'?',r['name']));continue
    f=re.findall(TEIL,pk.lower());g={re.sub(r's$','',x) for x in f};z=[int(x) for x in re.findall(r'(\d+)',pk)]
    art='EIN' if len(g)==1 and not g&{'suit','set','pajama','bikini'} and (not z or max(z)==1) else 'MEHR' if len(g)>1 or (z and max(z)>1) else 'UNKLAR'
    R.append((r['h'],p['title'],art,pk[:70]))
import collections
print(collections.Counter(x[2] for x in R),len(R))
json.dump(R,open('umfang.json','w'),ensure_ascii=False)
for x in R:
    if x[2]==(sys.argv[1] if len(sys.argv)>1 else 'EIN'):
        o={q['name']:q['values'] for q in A[x[0]]['options']};a=[v for k,v in o.items() if k not in('Grösse','Title')]
        print(x[0][:58],'|',x[1][:62],'|',x[3][:46],'|',[v[:4] for v in a][:2])
