# Auswahl «Modell 1», «Typ B» …: steht der echte Name im Artikelcode (CJ…-Milky white-60 30)? -> skuname.json
import json,re,collections
P={};V=collections.defaultdict(list);F={}
for l in open('alle_var.jsonl',encoding='utf8'):
    d=json.loads(l)
    if d.get('handle'):P[d['id']]=d['handle']
    elif d.get('__parentId'):V[d['__parentId']].append(d)
for l in open('frisch2.jsonl',encoding='utf8'):
    d=json.loads(l)
    if d.get('handle'):F[d['handle']]=d
G=re.compile(r'^(?:Modell|Typ|Stil|Ausführung|Variante|Muster|Motiv|Design|Farbe|Nr\.?|Set|Style|Version|Grösse|Teil|Option|Artikel)[ -]?(?:\d{1,3}|[A-Z])$|^[A-Z]{1,4}-?\d{1,6}[A-Z]{0,2}$|^\d{1,2}(?:Stil|Style|Typ)$|^[A-HJKN-RT-Z]$')
T=re.compile(r'^(?:CJ-)?CJ[A-Z]*\d+-(.+)$');O=[]
for pid,L in V.items():
    f=F.get(P.get(pid))
    if not f:continue
    gen=[(o['name'],v['name']) for o in f['options'] for v in o['optionValues'] if G.match(v['name'])]
    if not gen:continue
    S=[(v.get('sku') or '',v) for v in L];Z=[(T.match(s).group(1),v) for s,v in S if T.match(s)]
    if len(Z)<len(S)*.7 or not any(re.search(r'[A-Za-z]{3,}|\d+ ?[xX* ] ?\d+|\d ?(?:cm|mm|ml|W|g|L|pcs)\b',z) for z,_ in Z):continue
    O.append({'h':P[pid],'t':f['title'],'opt':[[o['name'],[v['name'] for v in o['optionValues']]] for o in f['options']],'v':[[' / '.join(x['value'] for x in v['selectedOptions']),z] for z,v in Z]})
json.dump(O,open('skuname.json','w'),ensure_ascii=False);print(len(O))
for x in O[:70]:print('-',x['t'][:46],'|',' ; '.join(o+': '+', '.join(w[:5]) for o,w in x['opt'])[:110],'|',' ; '.join(z for _,z in x['v'][:5])[:130])
