# Zweite Runde: Lieferantennummern vor oder hinter Farben weg, reine Kürzel zu «Muster n» / «Modell n» / «Farbton n»: python3 codeputz2.py ziel_opt.json rest.json
import json,re,sys,collections
n=json.load(open('codes3.json'));M={x['h']:{} for x in json.load(open('cp_opt.json'))}
D={}
for l in open('frisch6.jsonl',encoding='utf8'):
    d=json.loads(l);D[d['handle']]=d
F='(?:Hell|Dunkel|Tief|Leuchtend|Neon)?(?:schwarz|weiss|blau|grau|rot|gelb|grün|rosa|pink|lila|violett|braun|beige|silber|gold|orange|khaki|türkis|creme|aprikot|camel|bronze|mint|oliv|weinrot|burgunder|marineblau|himmelblau|königsblau|armeegrün|kaffeebraun|kaffee|champagner|roségold|elfenbein|transparent|rosarot|rosenrot)'
FR=re.compile(rf'^{F}(?:[ \-/]{{1,3}}{F}){{0,2}}$',re.I)
CODE=re.compile(r'^(?=.*\d)(?:[A-Z]{1,8}[\- ]?\d{1,12}[A-Za-z]{0,6}\d{0,6}[A-Z]{0,4}|[A-Z]{2,4}[ \-][A-Z]{2,6}[ \-]?\d{2,12}[A-Z]?|[A-Z]{2,}\d+[A-Z]\d+[A-Z0-9]*|[A-Za-z]{3,12}[A-Z]{2,5}\d{4,}|\d{4,14}[A-Z]{0,3}|[A-Z]{3,8}\d{2,6} \d{1,3})(?: ?(?:Farbe|Stil|Color|Style|Modell|wie abgebildet))?$')
O=[];R=[];Z=collections.Counter();B=collections.defaultdict(list)
for h,t,on,k,C,m,kat in n:
    if h in M or h.startswith('manschettenknopfe'): continue
    d=D[h];x=next(y for y in d['options'] if y['name']==on);V=[y['name'] for y in x['optionValues']];top=kat.split(' > ')[0]
    W={}
    if top in('Electronics','Hardware','Vehicles & Parts','Cameras & Optics','Business & Industrial') : tech=True
    else: tech=False
    art='Farbton' if re.search(r'Makeup|Lip |Lipstick|Foundation|Blush|Eye Shadow|Eyeshadow|Eyeliner|Mascara|Eyebrow',kat) and not re.search(r'Nail|Tool|Brush|Hair',kat) else 'Muster' if top=='Apparel & Accessories' and not re.search(r'Jewelry|Shoes|Handbag|Wallet',kat) else 'Modell'
    vs=[re.match(r'^([A-Z]{0,4}\d{1,8}[A-Z]{0,3}|[A-Z]\d{1,4}[A-Z]?|No\.?\d+)[ \-]?(.+)$',v) for v in V]
    farb=[(v,mm) for v,mm in zip(V,vs) if mm and FR.match(mm[2].strip())]
    i=0
    if len(farb)>=.6*len(V):
        c=collections.Counter(mm[2].strip().lower() for v,mm in farb);rest=[v.lower() for v,mm in zip(V,vs) if not(mm and FR.match(mm[2].strip()))];z=collections.Counter();pre={mm[1] for v,mm in farb}
        if tech and len(pre)>1: R.append((h,t,on,V[:8],top));continue
        for v,mm in farb:
            f=mm[2].strip();f=f[0].upper()+f[1:]
            if c[f.lower()]==1 and f.lower() not in rest: W[v]=f
            else: z[f.lower()]+=1;W[v]=f'{f} {z[f.lower()]}'
        Z['Farbe frei']+=1
    elif sum(bool(re.match(r'^0*(\d{1,3}) (?:Modell|Stil|Style|Farbe|Color)$',v)) for v in V)>=.6*len(V):
        for v in V:
            mm=re.match(r'^0*(\d{1,3}) (Modell|Stil|Style|Farbe|Color)$',v)
            if mm: W[v]=('Farbe ' if mm[2] in('Farbe','Color') else 'Modell ')+mm[1]
        Z['gedreht']+=1
    elif not tech and sum(bool(CODE.match(v)) for v in V)>=.75*len(V):
        art2=art
        for v in V:
            if CODE.match(v): i+=1;W[v]=f'{art2} {i}'
        Z['Kürzel→'+art2]+=1
    else: R.append((h,t,on,V[:8],top));continue
    W={a:b for a,b in W.items() if a!=b};N=[W.get(v,v) for v in V]
    if len(set(a.lower() for a in N))!=len(N): Z['Dublette']+=1;R.append((h,t,on,V[:8],top));continue
    on2=on;andere=[y['name'] for y in d['options'] if y is not x]
    for a in('Modell','Farbe','Muster','Farbton'):
        if on in('Farbe','Modell','Ausführung','Stil','Typ','Variante') and on!=a and a not in andere and sum(y.startswith(a+' ') for y in N)>=.8*len(N): on2=a;break
    O.append({'h':h,'opt':on,'neu':on2,'w':W});B[art if 'rzel' in Z else ''].append((h,V[:3],N[:3]))
json.dump(O,open(sys.argv[1],'w'),ensure_ascii=False);json.dump(R,open(sys.argv[2],'w'),ensure_ascii=False)
print(len(O),sum(len(x['w']) for x in O),len(R),Z)
import random
random.seed(3)
for x in random.sample(O,45): print(x['h'][:40],'|',x['opt'],'→',x['neu'],'|',list(x['w'].items())[:4])
