# Farbe aus dem Namen nehmen (Auswahl zeigt sie) -> farbweg.json [{h,alt,t}], farbhand.json (unklar)
import json,re
exec(open('farbtitel.py').read().split('O=[];C=')[0])
FW=r'(?:dunkel|hell|wein|bordeaux|himmel|marine|navy|oliv|mint|royal|zart|tief|matt|creme|schnee)?-?(?:rot|blau|grün|schwarz|weiss|gelb|rosa|pink|lila|violett|braun|grau|beige|orange|türkis|burgunder(?:rot)?|khaki)'
O=[];H=[];V={p['handle']:p for p in map(json.loads,open('frisch.jsonl',encoding='utf8'))}
for x in json.load(open('farbtitel.json')):
    p=V[x['h']];o=next(o for o in p['options'] if re.match(r'(?i)farbe|colou?r',o['name']));vals=[v['name'] for v in o['optionValues']] if 'optionValues' in o else o['values']
    b=basis(x['w']);bv=[basis(v) for v in vals]
    if all(b&q for q in bv):continue                                  # Farbe gilt fuer alle
    t=x['t'];n=None
    m=re.match(rf'^({FW})(?:e|er|es|en|farbene?[rs]?)?\s+(?=\S)',t,re.I)
    if m:n=t[m.end():]
    if n is None:
        m=re.search(rf'\s*(?:,|–|-|·|\||:)\s*(?:in\s+)?({FW})(?:e|er|es)?\s*$',t,re.I) or re.search(rf'\s+(?:in\s+)?(?:der Farbe\s+)?({FW})\s*$',t,re.I) or re.search(rf'\s*\(({FW})\)\s*$',t,re.I)
        if m:n=t[:m.start()]
    if n is None:
        m=re.search(rf'\s*(?:,|–|·)\s*({FW})(?=\s*[,–·])',t,re.I) or re.search(rf'\s+in\s+({FW})(?=\s+(?:mit|für|aus|und|–|·|,))',t,re.I)
        if m:n=t[:m.start()]+t[m.end():]
    if n is None:
        m=re.search(rf'(?<=[\wäöü,] )({FW})(?:e|er|es)\s+(?=[A-ZÄÖÜ])',t)     # Adjektiv vor dem Hauptwort, nicht nach «mit»
        if m and not re.search(r'\b(mit|aus|im|in|zum|zur|von|und|auf|&)\s+(?:[a-zäöü]+(?:em|en|er)\s+)*$',t[:m.start()]):n=t[:m.start()]+t[m.end():]
    if n is None:H.append({'h':x['h'],'t':t,'v':vals[:6]});continue
    n=re.sub(r'\s{2,}',' ',n).strip(' ,–-·');n=n[0].upper()+n[1:]
    if len(n)<8:H.append({'h':x['h'],'t':t,'v':vals[:6]});continue
    O.append({'h':x['h'],'alt':t,'t':n})
json.dump(O,open('farbweg.json','w'),ensure_ascii=False);json.dump(H,open('farbhand.json','w'),ensure_ascii=False);print(len(O),len(H))
