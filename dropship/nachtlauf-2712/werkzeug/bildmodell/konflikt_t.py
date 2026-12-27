import json,re,collections,sys
S=float(sys.argv[1]) if len(sys.argv)>1 else .8
W=[('rucksack',r'rucks(a|ä)ck(e)?|backpack|schulranzen|schulrucksack|ranzen|daypack'),('sling',r'brusttasche|sling|brustbeutel|slingbag|brustrucksack'),('huefte',r'h(ü|u)fttasche|bauchtasche|g(ü|u)rteltasche|fanny|h(ü|u)ftbeutel|hüfttasche|beintasche'),('reise',r'reisetasche|weekender|sporttasche|duffel|trainingstasche|duffle|reisebeutel'),('aktentasche',r'aktentasche|laptoptasche|businesstasche|laptop-tasche|computertasche|dokumententasche'),('boerse',r'portemonnaie|geldb(ö|o)rse|geldbeutel|brieftasche|m(ü|u)nzbeutel|wallet|langb(ö|o)rse|geldbörse|münzetui'),('shopper',r'shopper|tote|tragetasche|einkaufstasche|strandtasche|stofftasche|canvas-tasche'),('kosmetik',r'kosmetik|kulturbeutel|schminktasche|make-up-tasche|waschtasche|kulturtasche|toilettentasche|necessaire'),('kuehl',r'k(ü|u)hltasche|lunch|isoliertasche|thermotasche'),('koffer',r'koffer|trolley'),('karten',r'kartenetui|kartenhalter|ausweis|passh(ü|u)lle|kartenh(ü|u)lle|reisepass|kreditkarten'),('clutch',r'clutch|abendtasche'),('handtasche',r'handtasche|henkeltasche|bowlingtasche|schultertasche|umh(ä|a)ngetasche|crossbody|messenger|hobo|beuteltasche|satteltasche|kuriertasche|shoulder'),('handy',r'handytasche|smartphone-tasche|handyh(ü|u)lle')]
GR={'umhang':'handtasche'}
def titel(t):
    t=t.lower();f=[]
    for g,m in W:
        x=re.search(m,t)
        if x:f.append((x.start(),g))
    if not f:return None
    k=re.search(r'\b(mit|für|im|in|aus|ohne)\b|[·–|]',t);p=k.start() if k else 999
    v=[x for x in sorted(f) if x[0]<p] or sorted(f)[:1]
    return v[-1][1]
OK={('sling','handtasche'),('handtasche','sling'),('sling','huefte'),('huefte','sling'),('shopper','handtasche'),('handtasche','shopper'),('clutch','handtasche'),('clutch','boerse'),('boerse','clutch'),('karten','boerse'),('boerse','karten'),('handy','handtasche'),('aktentasche','handtasche'),('handtasche','aktentasche'),('reise','handtasche'),('kosmetik','andere'),('handtasche','clutch'),('boerse','andere'),('karten','andere'),('huefte','handtasche'),('handtasche','handy'),('handy','boerse'),('handtasche','huefte')}
C=collections.Counter();L=[];n=o=0
P={x[0] for x in json.load(open('p_tasche.json',encoding='utf8'))}
for l in open('art_tasche.jsonl',encoding='utf8'):
    a=json.loads(l);n+=1;g=titel(a['t'])
    s=collections.Counter()
    for k,q in a['art']:s[GR.get(k,k)]+=q
    b,p=s.most_common(1)[0]
    if not g:
        o+=1
        if p>=S and b!='andere':C[('-',b)]+=1;L.append([a['h'],round(p,3),a['t'],'-',b])
        continue
    if g!=b and (g,b) not in OK and p>=S:C[(g,b)]+=1;L.append([a['h'],round(p,3),a['t'],g,b])
print(n,'ohne Wort',o,'Konflikte',len(L),C.most_common(30));L.sort(key=lambda x:(x[4],x[3]))
json.dump(L,open('p_tkonf.json','w'),ensure_ascii=False);print('davon in p_tasche',sum(x[0] in P for x in L))
for x in L[:400:14]:print(x)
