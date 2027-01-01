# python3 neuschreiben.py t7 '{"handle-ende":"titel"}' : Vorschlaege uebernehmen, Doppel kennzeichnen -> t7_live.json, titel_jetzt.json nachfuehren
import json,sys,collections
n=sys.argv[1];K=json.loads(sys.argv[2]) if len(sys.argv)>2 else {};J=json.load(open(n+'_neu.json'));T=json.load(open('titel_jetzt.json'));A=collections.Counter(T.values());g=set();O=[];anders=0
for j in J:
    h=j['h'];t=j['t'].strip()
    for e,x in K.items():
        if h.endswith(e):t=x
    if T.get(h)!=j['alt']:anders+=1;continue
    if t==j['alt'] or 'ß' in t:continue
    if A[t] or t in g:
        k=2
        while A[f'{t}, Modell {k}'] or f'{t}, Modell {k}' in g:k+=1
        t=f'{t}, Modell {k}'
    g.add(t);O.append({'h':h,'t':t});T[h]=t
json.dump(O,open(n+'_live.json','w'),ensure_ascii=False);json.dump(T,open('titel_jetzt.json','w'),ensure_ascii=False);print(len(O),'anders',anders)
