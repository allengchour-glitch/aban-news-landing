# Grösse steckt im Farbwert («Weiss-5XS»), obwohl es eine eigene Grössen-Auswahl gibt
import json,re,collections
R=re.compile(r'^(.+?)\s*[-,·/]\s*((?:[2-9]|1[0-2])?X{0,5}[SML]|XX*[SL]|\d{1,3}(?:[.,]5)?|\d{2,3}\s*(?:cm|Zoll|mm))$')
o=[];n=0
for l in open('frisch6.jsonl',encoding='utf8'):
    d=json.loads(l);O=d['options']
    if len(O)<2: continue
    g=[x for x in O if x['name'] in('Grösse','Schuhgrösse','Länge','Alter')]
    if not g: continue
    for x in O:
        if x in g: continue
        V=[y['name'] for y in x['optionValues']];H=[(v,R.match(v)) for v in V];T=[(v,m.group(1),m.group(2)) for v,m in H if m]
        if not T: continue
        base=collections.Counter(b for _,b,_ in T);ok=[t for t in T if t[1] in V or base[t[1]]>1]
        if ok: o.append((d['handle'],d['title'],x['name'],len(V),ok,g[0]['name'],[y['name'] for y in g[0]['optionValues']],d.get('category')))
print(len(o))
json.dump(o,open('mischgr.json','w'),ensure_ascii=False)
for h,t,nn,k,ok,gn,gv,c in o: print(h[:46],'|',t[:38],'|',nn,k,'|',[v for v,_,_ in ok][:5],len(ok),'|',gn,gv[:4],len(gv))
