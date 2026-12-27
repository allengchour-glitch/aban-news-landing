import json,re,collections,sys
W="lotuswurzel warmlicht weisslicht neutrallicht dreifarbenlicht dreifarbiges gunmetal vollgold goldgehäuse leertablett pfund haqing xingx python ruinen pendant length inner increase waffengrau bohnenpaste abzeichenblau schwärzlichgrün lochblau zauberfarbe kirschblütenpuder puder powder blumengrau fruchtgrün haut einzelliner marineblaublau sansha smalt cameo hemp hellschwarz dunkelschwarz farbabstimmung vitalität liebe magie rouge fluoreszierendes jujube tiefe tiefes tiefer tiefkaffee flache oberfläche oberflächenanzug batteriemodelle hellweiss hanf nagel milan three four hook skin optic root conventional konventionell zeichen fünf punkte leere puderweiss erde grund kreuz taschentuchbox zartes rötlich gelblich reis nudeln rein reines voll million fein drill south remote position partikel tier farbkarton farbbox wahl gang serie platin weissgold".split()
D=collections.defaultdict(list)
for l in open('frisch2.jsonl',encoding='utf8'):
    d=json.loads(l)
    if not d.get('handle'):continue
    for o in d['options']:
        for v in o['optionValues']:
            for w in set(re.findall(r"[a-zäöüßéè]{4,}",v['name'].lower())):
                if w in W:D[w].append((v['name'],d['title'][:26]))
for w in W:
    L=D[w];C=collections.Counter(x for x,_ in L)
    print(f'{w} {len(L)}:',' | '.join(f'{x}×{c}' for x,c in C.most_common(7)),'‹',L[0][1] if L else '','›')
