# Aktive Artikel, die in keiner Unterkategorie des Menüs stehen: python3 hl/heimatlos.py hl/aktiv.jsonl titelregeln.json hl/menu.json hl/heimatlos.json
import json,sys,collections,gzip
A,R,M,Z=sys.argv[1:5]
R={x['h']:x for x in json.load(open(R))};M=json.load(open(M));B=[h for h,x in M.items() if any(' > ' in p and not p.startswith(('🎁','Geschenk')) for p in x['pfade'])]
GESCH=('geschenk','unter-chf','premium','preis-hits','weihnacht','sets-bundles','bestseller','neu','sale','trend','valentin','kleine-','ratgeber','selbst','alle','hype','chf-','lager')
B=[h for h in B if not any(g in h for g in GESCH)]
print('Kategorien ab zweiter Ebene',len(B),'mit Regel',sum(h in R for h in B),'ohne Regel',[h for h in B if h not in R][:20])
D=[json.loads(l) for l in open(A,encoding='utf8') if '"handle"' in l];print('aktive',len(D))
def eins(r,d,tags):
    c,rel,w=r;w=(w or '').lower()
    if c=='TAG':
        ok=w in tags;return ok if rel=='EQUALS' else not ok
    v={'TITLE':d['title'],'TYPE':d.get('productType'),'VENDOR':d.get('vendor')}.get(c)
    if v is None:return None
    v=v.lower();return {'CONTAINS':w in v,'NOT_CONTAINS':w not in v,'STARTS_WITH':v.startswith(w),'ENDS_WITH':v.endswith(w),'EQUALS':v==w,'NOT_EQUALS':v!=w}.get(rel)
RB=[(h,R[h]) for h in B if h in R]
tagidx=collections.defaultdict(list);rest=[]
for h,x in RB:
    if all(r[0]=='TAG' and r[1]=='EQUALS' for r in x['r']) and (x['o'] or len(x['r'])==1):
        for r in x['r']:tagidx[r[2].lower()].append(h)
    else:rest.append((h,x))
print('nur Schlagwort',len(RB)-len(rest),'gemischt',len(rest))
O=[];n=0;ZZ=collections.Counter()
for d in D:
    t={y.lower() for y in d['tags']};K=[h for y in t for h in tagidx.get(y,())]
    if not K:
        for h,x in rest:
            E=[eins(r,d,t) for r in x['r']]
            if (any(e for e in E if e is not None) if x['o'] else (None not in E and all(E))):K.append(h);ZZ[h]+=1;break
    if not K:O.append(d)
print('ohne Unterkategorie',len(O))
C=collections.Counter((d.get('category') or {}).get('fullName','(keine)') for d in O)
json.dump([{'h':d['handle'],'t':d['title'],'k':(d.get('category') or {}).get('fullName',''),'s':[y for y in d['tags'] if y.startswith('sort-')],'p':d['productType']} for d in O],open(Z,'w'),ensure_ascii=False)
for k,v in C.most_common(70):print(v,k)
print('gemischt nach Kategorie',ZZ.most_common(12))
