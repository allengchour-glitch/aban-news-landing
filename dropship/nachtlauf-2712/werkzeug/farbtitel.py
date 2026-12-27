# Name nennt eine Farbe, obwohl es mehrere gibt -> farbtitel.json
import json,re,glob,collections,random
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/';T=json.load(open(B+'titel_jetzt.json'));ENT={x[0] for f in glob.glob(B+'marke_entwurf*.json') for x in json.load(open(f))}
F={'rot':r'rot|weinrot|bordeaux|burgund','blau':r'blau|navy|marine','gruen':r'grün|oliv|mint|armeegrün','schwarz':r'schwarz','weiss':r'weiss|creme|elfenbein','gelb':r'gelb|senf','rosa':r'rosa|pink|rosé|altrosa','lila':r'lila|violett|flieder|lavendel','braun':r'braun|camel|kaffee|schokolade','grau':r'grau|anthrazit','beige':r'beige|khaki|aprikose','orange':r'orange','tuerkis':r'türkis'}
AD=re.compile(r'(?<![\wäöü])((?:dunkel|hell|wein|bordeaux|himmel|marine|navy|oliv|mint|royal|zart|tief|matt|creme|schnee)?-?(?:rot|blau|grün|schwarz|weiss|gelb|rosa|pink|lila|violett|braun|grau|beige|orange|türkis|burgunder(?:rot)?|khaki)(?:e|er|es|en|em|farben|farbene|farbener|farbenes)?)(?![\wäöü])',re.I)
def basis(w):
    w=w.lower();return {k for k,m in F.items() if re.search(m,w)}
O=[];C=collections.Counter()
for l in open(B+'frisch.jsonl',encoding='utf8'):
    p=json.loads(l);h=p['handle']
    if h in ENT:continue
    t=T.get(h,p['title']);z=re.sub(r'«[^»]*»','',t);W=[m.group(1) for m in AD.finditer(z)]
    if not W:continue
    o=next((o for o in p['options'] if re.match(r'(?i)farbe|colou?r',o['name'])),None)
    V=[v['name'] for v in o['optionValues']] if o and 'optionValues' in o else (o.get('values') if o else [])
    if not V or len(V)<2:C['eine Farbe']+=1;continue
    bv=[basis(v) for v in V];bt=set().union(*[basis(w) for w in W]) if W else set()
    alle=set().union(*bv)
    if len(W)>1:C['mehrere Farben im Namen']+=1;continue
    if len(alle)<2 and all(bv):C['Auswahl gleiche Farbe']+=1;continue
    fremd=not (bt&alle) and any(bv);C['Farbe nicht in Auswahl' if fremd else 'nur eine genannt']+=1
    O.append({'h':h,'t':t,'w':W[0],'v':V[:8],'n':len(V),'fremd':fremd})
print(C);json.dump(O,open(B+'farbtitel.json','w'),ensure_ascii=False);random.seed(2)
for x in random.sample(O,40):print(x['t'][:66],'|',x['w'],'|',x['n'],', '.join(x['v'][:4]),'| FREMD' if x['fremd'] else '')
