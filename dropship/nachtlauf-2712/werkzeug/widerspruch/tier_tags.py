# Halsband, Geschirr, Leine: Kategorie-Tags nach dem Produktwort im Namen. python3 tier_tags.py namen.json export.jsonl plan.json [zeig]
import json,re,sys,collections
N=json.load(open(sys.argv[1]));P=[];c=collections.Counter();Z=[];R=lambda s:re.compile(s,re.I)
g=R(r'gstältli|geschirr|brustgurt(?!.*tasche)');h=R(r'halsb[aä]nd|würgehals|zughals');l=R(r'(?<!k)leine(?!n?ring|nstoff|nhalter|nöse)|führseil');kat=R(r'katze');hun=R(r'hund|haustier|welpe')
nie=R(r'kochgeschirr|campinggeschirr|napf|leinenstoff|aus leinen|adressanhänger|anhänger|glocke|marke\b|^kamera|autositz|rucksack|tasche|kühlweste|kostüm|hose|schal|halstuch|spray|haarband')
for z in open(sys.argv[2],encoding='utf8'):
    p=json.loads(z);T=p['tags'];H=p['handle']
    if not any(t.startswith(('sort-tier-leinen','sort-tier-halsb','sort-tier-geschirre','sort-tier-sets')) for t in T):continue
    t=N.get(H,p['title'])
    if nie.search(t):continue
    G,B,L=bool(g.search(t)),bool(h.search(t)),bool(l.search(t))
    if not(G or B or L):continue
    K=bool(kat.search(t)) and not hun.search(t);S=set(T);pl=set();mi=set();S0={x for x in S if x.startswith('sort-tier-')}
    hell=bool(re.search(r'reflekt|leucht|\bled\b|led-',t,re.I));leder=bool(re.search(r'leder(?!optik)',t,re.I)) and not re.search('kunstleder|lederoptik',t,re.I)
    if G:
        pl.add('sort-tier-geschirre')
        if K:pl.add('sort-tier-geschirre-katzen')
        if hell:pl.add('sort-tier-geschirre-reflektierend')
        if re.search(r'taktisch|outdoor|militär',t,re.I):pl.add('sort-tier-geschirre-outdoor')
        if L:pl|={'sort-tier-halsband-leine-sets','sort-tier-sets-geschirr'}
        if not B:mi|={x for x in S0 if x.startswith('sort-tier-halsbaender')}|{'sort-tier-sets-halsband'}
    elif B:
        pl.add('sort-tier-halsbaender')
        if K:pl.add('sort-tier-halsbaender-katzen')
        if hell:pl.add('sort-tier-halsbaender-leuchten')
        if leder:pl.add('sort-tier-halsbaender-leder')
        if L:pl|={'sort-tier-halsband-leine-sets','sort-tier-sets-halsband'}
        mi|={x for x in S0 if x.startswith('sort-tier-geschirre')}|{'sort-tier-sets-geschirr'}
    else:
        pl.add('sort-tier-leinen')
        if hell:pl.add('sort-tier-leinen-reflektierend')
        if re.search(r'doppel|zwei hunde',t,re.I):pl.add('sort-tier-leinen-doppel')
        mi|={x for x in S0 if x.startswith(('sort-tier-halsbaender','sort-tier-geschirre','sort-tier-sets','sort-tier-halsband-leine'))}
    pl.add('sort-tier-leinen') # Sammelseite «Leinen, Halsbänder & Geschirre» hängt an diesem Tag
    if G or B:mi|={x for x in S0 if x.startswith('sort-tier-leinen-')}
    if G and B and not L:mi-={'sort-tier-halsband-leine-sets'}
    pl={x for x in pl if x not in S};mi={x for x in mi if x in S}
    if pl or mi:P.append({'h':H,'plus':sorted(pl),'minus':sorted(mi)});c.update('+'+x for x in pl);c.update('-'+x for x in mi);Z.append((t,pl,mi))
json.dump(P,open(sys.argv[3],'w'),ensure_ascii=False);print(len(P),'Artikel');[print(n,k) for k,n in c.most_common(40)]
if len(sys.argv)>4:
    import random;random.seed(4)
    for t,a,b in random.sample(Z,min(60,len(Z))):print(t[:62],'| +',' '.join(x.replace('sort-tier-','') for x in sorted(a)),'| -',' '.join(x.replace('sort-tier-','') for x in sorted(b)))
