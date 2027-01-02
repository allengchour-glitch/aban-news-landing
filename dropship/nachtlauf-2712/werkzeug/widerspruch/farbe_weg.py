# Farbe im Namen, obwohl es mehrere Farben gibt: weg damit. python3 farbe_weg.py liste.json[,liste2] aus.json
import json,re,sys,collections
F='schwarz|weiss|grau|hellgrau|dunkelgrau|silbergrau|beige|braun|hellbraun|dunkelbraun|rot|weinrot|bordeaux|rosa|altrosa|pink|blau|hellblau|dunkelblau|blaugrau|blaugrün|grün|hellgrün|dunkelgrün|olivgrün|oliv|mint|mintgrün|gelb|senfgelb|orange|violett|lila|flieder|creme|taupe|türkis|goldfarben|silberfarben|graubraun|rostrot|rostbraun|khaki|goldfarbig'
E1=re.compile(r', (?:(?:'+F+r')(?:[- ](?:und )?(?:'+F+r'))*)(?=$|,)',re.I)
FW=re.compile(r'\b(?:'+F+r')\b',re.I)
NN=json.load(open('hl/neue_namen.json'));O={};alle=collections.Counter()
for l in open('hl/aktopt_neu.jsonl',encoding='utf8'):
    p=json.loads(l);O[p['handle']]=p;alle[NN.get(p['handle'],p['title']).lower()]+=1
L=[x for f in sys.argv[1].split(',') for x in json.load(open(f))];A=[];n=c=0
for x in L:
    m=E1.search(x['t'])
    if not m:continue
    p=O.get(x['h']);
    if not p:continue
    f=[o for o in p['options'] if re.search(r'farb|color|colour|ausführung|modell|stil|muster',o['name'],re.I)]
    k=max([len({re.sub(r'\W+','',v['name'].lower()) for v in o['optionValues']}) for o in f if re.search('farb|color',o['name'],re.I)] or [1])
    n+=1
    if k<2:continue
    t=(x['t'][:m.start()]+x['t'][m.end():]).strip(' ,')
    if len(t)<24 or alle[t.lower()]:t=x['t'][:m.start()]+f", {k} Farben"+x['t'][m.end():]
    if len(t)>62 or alle[t.lower()]:print('von Hand',x['h'],x['t'],'|',t);continue
    alle[t.lower()]+=1;A.append({'h':x['h'],'alt':x['t'],'t':t,'k':k});c+=1
json.dump(A,open(sys.argv[2],'w'),ensure_ascii=False);print('Namen mit Farbe am Ende',n,'mehrere Farben',c)
for a in A[:25]:print(a['k'],a['alt'],'→',a['t'])
