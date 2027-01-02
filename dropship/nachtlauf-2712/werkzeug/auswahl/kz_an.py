# Namensliste anwenden: python3 kz_an.py namen.txt in.json kurzname   Zeile: nr|Feld|Wert;Wert;…|Titel|Satz     (= Vorschlag, - unverändert, leer = nichts)
import json,re,sys
N,Q,K=sys.argv[1:4];L=json.load(open(Q));ON=[];TI=[];ST=[];F=0
LOB=re.compile(r'\b(elegant|stilvoll|hochwertig|perfekt|ideal|einzigartig|bequem|trendig|modisch|schick|süss(?!wass)|edel(?!st|met|weis|gas)|premium|kreativ|luxuri|raffiniert|vielseitig|wasserdicht|antibakt)',re.I)
T={}
for l in open('hl/aktopt_neu.jsonl',encoding='utf8'):
    d=json.loads(l)
    if 'title' in d:T.setdefault(d['title'].lower(),set()).add(d['handle'])
try:U=json.load(open('hl/neue_namen.json'))
except Exception:U={}
for h,t in U.items():T.setdefault(t.lower(),set()).add(h)
for z in open(N,encoding='utf8'):
    z=z.rstrip('\n')
    if not z.strip() or z[0]=='#':continue
    p=z.split('|');i=int(p[0]);a=L[i];alt=[e['w'] for e in a['v']];feld=p[1].strip() if len(p)>1 else '';W=[x.strip() for x in p[2].split(';')] if len(p)>2 and p[2].strip() else []
    if W:
        if len(W)!=len(alt):print('ANZAHL',i,a['t'],len(W),'statt',len(alt));F+=1;continue
        neu=[(a.get('vor') or alt)[k] if w=='=' else alt[k] if w=='-' else w for k,w in enumerate(W)]
        if len({x.lower() for x in neu})!=len(neu):print('DOPPELT',i,a['t'],[x for x in neu if neu.count(x)>1]);F+=1;continue
        for x in neu:
            if len(x)>60 or LOB.search(x) or 'ß' in x or re.search(r'  |^\W',x):print('PRUEFEN',i,x)
        o={'h':a['h'],'opt':a['o'],'w':{x:y for x,y in zip(alt,neu) if x!=y}}
        if feld and feld!=a['o']:
            if feld in a['op']:print('FELD GIBT ES',i,feld,a['op']);F+=1;continue
            o['neu']=feld
        if o['w'] or o.get('neu'):ON.append(o)
    t=p[3].strip() if len(p)>3 else '';s=p[4].strip() if len(p)>4 else ''
    if t:
        if not 24<=len(t)<=62:print('LAENGE',i,len(t),t);F+=1
        if LOB.search(t) or 'ß' in t:print('LOB',i,t);F+=1
        if T.get(t.lower(),set())-{a['h']}:print('TITEL DOPPELT',i,t,list(T[t.lower()])[:2]);F+=1
        T.setdefault(t.lower(),set()).add(a['h'])
    if s:ST.append({'h':a['h'],'t':t or a['t'],'zus':s})
    elif t:TI.append({'h':a['h'],'t':t})
json.dump(ON,open(K+'_on.json','w'),ensure_ascii=False);json.dump(TI,open(K+'_tit.json','w'),ensure_ascii=False);json.dump(ST,open(K+'_st.json','w'),ensure_ascii=False);print('Felder',len(ON),'Werte',sum(len(o['w']) for o in ON),'Titel',len(TI),'Texte',len(ST),'Fehler',F)
