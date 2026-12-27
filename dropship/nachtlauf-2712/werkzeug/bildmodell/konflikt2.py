# Mode: Artikelwort im heutigen Namen gegen die Art auf dem Titelbild -> konflikt2.json
import json,re,collections,sys,glob,importlib.util
R='/tmp/claude-0/s/427061884732/scratchpad/';S=float(sys.argv[1]) if len(sys.argv)>1 else .6
sp=importlib.util.spec_from_file_location('k',R+'bildmodell/konflikt.py');k=importlib.util.module_from_spec(sp);sys.argv=['x'];sp.loader.exec_module(k)
T=json.load(open(R+'gmc/titel_jetzt.json'));ENT={x[0] for f in glob.glob(R+'gmc/marke_entwurf*.json') for x in json.load(open(f))}
C=collections.Counter();L=[];n=0
for l in open(R+'bildmodell/art_mode.jsonl',encoding='utf8'):
    a=json.loads(l)
    if a['h'] in ENT or a['h'] not in T:continue
    t=T[a['h']];g=k.art(t);s=collections.Counter()
    for x,q in a['art']:s[k.GR[x]]+=q
    b,p=s.most_common(1)[0];n+=1
    if g and g!=b and p>=S:C[(g,b)]+=1;L.append([a['h'],round(p,3),t,g,b,a['t']!=t])
print(n,'Konflikte',len(L),'davon umbenannt',sum(x[5] for x in L));print(C.most_common(70));json.dump(L,open(R+'bildmodell/konflikt2.json','w'),ensure_ascii=False)
