# Ausfuehrungen, die viel leichter UND billiger sind als ihre Geschwister: Zubehoer unter falschem Namen
import json,re,statistics,collections
P={};V=collections.defaultdict(list)
for l in open('gewichte.jsonl',encoding='utf8'):
    d=json.loads(l)
    if 'handle' in d:P[d['id']]=d;continue
    w=(((d.get('inventoryItem') or {}).get('measurement') or {}).get('weight') or {});g=float(w.get('value') or 0)*(1000 if w.get('unit')=='KILOGRAMS' else 1);d['g']=g;V[d['__parentId']].append(d)
print(len(P),sum(1 for L in V.values() if any(v['g']>0 for v in L)))
KLAR=re.compile(r'(?i)\bnur\b|ersatz|\bohne\b|bezug|hülle|\bkarte\b|zubehör|\bfilter\w*|scherkopf|kopf\b|kabel|adapter|netzteil|akku|batterie|papier')
G=re.compile(r'(?i)(\d+(?:[.,]\d+)?) ?(stück|stk|pcs|er|cm|mm|m|ml|l|kg|g|gb|tb|w|zoll|tlg|teilig|paar|set|box|pack|inch|yards?|oz|lagen|personen)\b|\d+ ?[×x*] ?\d+|einzel|klein|mini|\b(1|one|ein|eine|1x)\b')
O=[]
for i,p in P.items():
    L=sorted(V[i],key=lambda v:v['position'])
    if len(L)<2:continue
    W=[v['g'] for v in L if v['g']>0]
    if len(W)<len(L)*0.8:continue
    mg=statistics.median(W);mp=statistics.median(float(v['price']) for v in L)
    S=[v for v in L if 0<v['g']<=0.3*mg and float(v['price'])<=0.7*mp]
    if S and len(S)<=len(L)*0.5:
        U=[v for v in S if not KLAR.search(v['title']) and not G.search(v['title'])]
        if U:
            k=[v for v in L if v['availableForSale']];O.append((bool(k and k[0]['id'] in {u['id'] for u in U}),p['handle'],p['title'],[(v['title'],v['price'],v['g'],v['availableForSale']) for v in U],mp,mg,len(L)))
O.sort(key=lambda o:not o[0]);json.dump(O,open('leicht.json','w'),ensure_ascii=False);print(len(O),'davon vorausgewählt',sum(o[0] for o in O))
for o in O:print('>>' if o[0] else '  ',o[1][:44],'|',o[2][:40],'|',' ; '.join(f'{t[:34]} {p} {g:.0f}g{"" if a else " aus"}' for t,p,g,a in o[3][:4]),'| Mitte',o[4],f'{o[5]:.0f}g',o[6])
