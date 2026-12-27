# unbekannte Woerter in den frischen Titeln (seo.jsonl), selten zuerst weg; Ausgabe Wort: Anzahl | Beispiel
import json,re,collections,sys
sys.path.insert(0,'.')
from wortpruef import bek
C=collections.defaultdict(list)
for l in open('seo.jsonl',encoding='utf8'):
    p=json.loads(l)
    for w in re.findall(r'(?<![\w«-])[A-Za-zÄÖÜäöüß]{4,}(?![\w-])',re.sub(r'«[^»]*»','',p['title'])):
        if w.isupper():continue
        if not bek(w):C[w].append((p['handle'],p['title']))
json.dump(C,open('unbekannt2.json','w'),ensure_ascii=False)
L=sorted(C.items(),key=lambda x:-len(x[1]));print(len(L),sum(len(v) for _,v in L));print(' '.join(f'{w}:{len(v)}' for w,v in L))
