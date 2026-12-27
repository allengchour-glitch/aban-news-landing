# interne oder uebrig gebliebene Phrasen in Beschreibungen (schnelle Fassung)
import json,re,html,collections
A={json.loads(l)['id'] for l in open('../bildmodell/aktiv.jsonl',encoding='utf8')}
R={'Packliste':r'Packliste|Verpackungsliste','Lieferant':r'\bLieferant\w*','Plattform':r'\b(?:CJ|CJdropshipping|Dropship\w*|1688|Alibaba|AliExpress|Taobao|Wish|Amazon|eBay|Temu|Shein)\b','Datenblatt':r'\bDatenblatt\w*','Export':r'\b(?:Exportland|Exportprodukt|Aussenhandel|Grosshandel\w*|Mindestbestell\w*|OEM|ODM|Guangdong|Zhejiang|Yiwu|Shenzhen|Dongguan|Guangzhou|Jinhua|Fujian|Quanzhou)\b','KI':r'\bals KI\b|Sprachmodell|\bJSON\b|\bundefined\b|\bNaN\b|\[object','Englisch':r'\b(?:The|This|with the|Packing list|Package includes|Note:|please|due to|Size chart|Suitable for|Features?:|How to use|Product name|Specifications?:)\b'}
R={k:re.compile(v) for k,v in R.items()};C={k:collections.Counter() for k in R};N=collections.Counter();H=collections.defaultdict(list)
for l in open('texte.jsonl',encoding='utf8'):
    p=json.loads(l)
    if p['id'] not in A:continue
    d=html.unescape(re.sub(r'<[^>]+>','|',p['descriptionHtml']))
    for k,r in R.items():
        m=r.search(d)
        if m:N[k]+=1;H[k].append(p['handle']);C[k][re.sub(r'\s+',' ',d[max(0,m.start()-60):m.end()+50]).strip()]+=1
json.dump(H,open('phrasen_h.json','w'))
for k in R:print('##',k,N[k],' ¦ '.join(f'{n}x {x}' for x,n in C[k].most_common(13)))
