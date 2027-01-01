# Vorschlag: Grösse aus der ersten Auswahl in die zweite schieben, wo der Import nur einen Vorgabewert eingesetzt hat
import json,re,collections
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/'
A=json.load(open(B+'farbgr_voll.json'))
T=re.compile(r'(?i)^(.*?)(?:\s*[-,·/]\s*|\s+)(?:(?:Innenlänge|Länge|Unter|Below|Gr\.?|Grösse|Erwachsene Gr\.|EU)\s*)*(X{1,4}[SL]|\d{1,2}XL|[SML]|\d{2,3}\s?cm|\d{2}(?:/\d{2})?|Einheitsgrösse)$')
R=[]
for p in A:
    O=[o['name'] for o in p['options']]
    ig=[i for i,o in enumerate(O) if re.search(r'(?i)gr(ö|oe)sse',o)]
    if len(O)!=2 or not ig:continue
    j=ig[-1];i=1-j
    V=[(v['selectedOptions'][i]['value'],v['selectedOptions'][j]['value'],v['sku']) for v in p['variants']['nodes']]
    Z=collections.Counter(a for a,_,_ in V)
    X=[(a,b,s,T.match(a)) for a,b,s in V if Z[a]==1 and T.match(a)]
    if len(X)<1:continue
    d=collections.Counter(b for _,b,_,_ in X).most_common(1)[0]
    R.append({'h':p['h'],'t':p['title'],'n':len(V),'x':len(X),'vorgabe':d,'opt':O,'basis':sorted(set(m[1] for *_,m in X)),'neu':sorted(set(m[2] for *_,m in X)),'alt':sorted(set(b for a,b,_ in V if Z[a]>1))})
R.sort(key=lambda r:-(r['vorgabe'][1]))
json.dump(R,open(B+'optneu_kand.json','w'),ensure_ascii=False)
for r in R:print(r['h'][-44:],'|',r['x'],'/',r['n'],'| Vorgabe',r['vorgabe'],'|',','.join(r['basis'])[:90],'|',','.join(r['neu'])[:60],'| sonst',','.join(r['alt'])[:50])
print(len(R))
