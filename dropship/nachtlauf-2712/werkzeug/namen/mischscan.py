# Farbfelder, in denen eine Groesse steckt
import json,re
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/'
G=re.compile(r'''(?ix)
 (?:[-,\s·/]|^)(?:Gr\.?|Gr(?:ö|o)sse|Size|EU|EUR|US|UK|Man|Women|Herren|Damen)?\s?-?(?P<g>(?:XXS|XS|S|M|L|XL|XXL|XXXL|[2-9]XL)|(?:1[5-9]|2\d|3\d|4\d|5[0-3])(?:[.,]5)?|(?:[5-9]|1[0-3])[.,]5)\s*(?:US\sGr(?:ö|o)sse|Gr(?:ö|o)sse|\()?$''')
H=re.compile(r'(?i)\b(\d{2,3})\s?(?:cm|mm)\b')
O=[];n=0
for l in open(B+'frisch6.jsonl',encoding='utf8'):
    d=json.loads(l);op=d['options']
    f=[o for o in op if re.search(r'farbe|ausf|modell|stil|variante',o['name'],re.I)]
    hatg=any(re.search(r'gr(ö|o)sse',o['name'],re.I) for o in op)
    for o in f:
        V=[v['name'] for v in o['optionValues']]
        m=[v for v in V if (x:=G.search(v)) and len(v)>len(x.group('g'))+1]
        if len(m)>=2 or (m and hatg): O.append([d['handle'],d['title'],o['name'],hatg,len(V),len(m),m[:6],[c for c in (d['category'] or {}).get('fullName','').split(' > ')][-1:]])
print(len(O),'mit Groessenfeld',sum(1 for o in O if o[3]))
json.dump(O,open(B+'misch.json','w'),ensure_ascii=False)
from collections import Counter
print(Counter((o[7] or ['-'])[0] for o in O).most_common(40))
for o in O[:70]: print(o[3],o[4],o[5],o[0][-40:],'|',o[2],'|',' / '.join(o[6])[:150])
