# Eingabe fuer den Textauftrag bauen: textbau.py ziel.json teile listen… ; nur Artikel, deren Beschreibung noch das alte falsche Hauptwort nennt
import json,re,sys,glob,html
ziel,teile=sys.argv[1],int(sys.argv[2]);J={}
for f in sys.argv[3:]:
    for j in json.load(open(f)):J[j['h']]=j['t']
E=set()
for f in glob.glob('marke_entwurf*.json'):
    for x in json.load(open(f)):E.add(x[0])
T=json.load(open('titel_jetzt.json'))
exec(open('textrest.py').read().split("for h,alt,neu,m,d in O:")[0].replace("O=json.load(open('altname.json'));K=[]",'K=[]'))
tx=lambda s:html.unescape(re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',s))).strip()
A=[];st={}
EXTRA=set(json.load(open('textextra.json'))) if __import__('os').path.exists('textextra.json') else set();J.update({h:T[h] for h in EXTRA if h in T})
for l in open('frisch.jsonl',encoding='utf8'):
    p=json.loads(l);h=p['handle']
    if h not in J or h in E:continue
    d=p['descriptionHtml'];m=re.search(r'<(?:h[2-5]|ul|div|table)\b',d);i=m.start() if m else len(d);ein=tx(re.sub(r'<!--.*?-->','',d[:i]))
    u=re.search(r'<ul>([\s\S]*?)</ul>',d);pk=[tx(x) for x in re.findall(r'<li>([\s\S]*?)</li>',u.group(1))] if u and '<strong>' not in u.group(1) else []
    alt,neu=p['title'],T[h];a,b=kopf(alt),kopf(neu);ganz=(ein+' '+' '.join(pk)).lower()
    if '📦' in ein or re.search(r'-fg[a-z]*\d',h):continue
    if h in EXTRA and len(ein)>30:pass
    elif len(ein)<40 or gleich(a,b) or len(a)<4:continue
    alte=[w.lower() for w in re.findall(r'[A-Za-zÄÖÜäöü-]{5,}',alt) if w.lower() not in neu.lower()]
    treff=[w for w in alte if w in ganz]
    if h not in EXTRA and a not in ganz and not (treff and a[:6] in ganz):continue
    o=' / '.join(x['name']+': '+', '.join((v if isinstance(v,str) else v['name']) for v in (x.get('values') or x.get('optionValues')))[:140] for x in p['options'] if x['name']!='Title')
    A.append({'h':h,'titel':neu,'alt':alt,'einleitung':ein,'punkte':pk,'opt':o})
print(len(J),len(A));n=(len(A)+teile-1)//teile
for k in range(teile):json.dump(A[k*n:(k+1)*n],open(ziel.replace('.json',f'_{k}.json'),'w'),ensure_ascii=False,indent=0);print(k,len(A[k*n:(k+1)*n]))
