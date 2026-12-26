# Uhren-Auswahl: «Goldband weisse Nudeln» -> «Armband Gold, Zifferblatt Weiss»
import json,re,collections,random,sys
F={}
def f(n,*w):
    for x in w:F[x]=n
f('Schwarz','schwarz','schwarze','schwarzer','schwarzes','schwarzen','black');f('Weiss','weiss','weisse','weisser','weisses','weissen','weiß','weiße','weißer','weißes','white','wei')
f('Blau','blau','blaue','blauer','blaues','blauen','blue');f('Grün','grün','grüne','grüner','grünes','green');f('Rot','rot','rote','roter','rotes','red');f('Gelb','gelb','gelbe','gelber','gelbes')
f('Gold','gold','goldene','goldener','goldenes','golden','goldenen','goldfarben');f('Silber','silber','silberne','silberner','silbernes','silbern','silver','platin','platinum');f('Roségold','roségold','roségoldene','roségoldener','roségoldenes','rosegold','rosé','rose','roségoldfarben')
f('Rosa','rosa','pink');f('Braun','braun','braune','brauner','braunes','brown');f('Grau','grau','graue','grauer','graues','gray','grey');f('Orange','orange','oranger','oranges');f('Violett','violett','lila','purple');f('Dunkelblau','dunkelblau','dunkelblaue','dunkelblauer','marineblau','navy');f('Hellblau','hellblau','hellblaue','hellblauer');f('Kaffeebraun','kaffee','kaffeefarbene','kaffeebraun','coffee');f('Beige','beige');f('Dunkelbraun','dunkelbraun','dunkelbrauner','dunkelbraune');f('Hellbraun','hellbraun','hellbrauner');f('Dunkelgrün','dunkelgrün','dunkelgrüne');f('Armeegrün','armeegrün');f('Khaki','khaki');f('Champagner','champagner');f('Türkis','türkis','cyan');f('Weinrot','weinrot','weinroter');f('Eisblau','eisblau','eisblaue');f('Himmelblau','himmelblau','seeblau');f('Bunt','bunt','bunte','bunter');f('Dunkelgrau','dunkelgrau');f('Anthrazit','gunmetal','anthrazit');f('Rotbraun','rotbraun','rotbrauner')
CASE={'gehäuse','schale','muschel','hülle','case','shell','kasten'};DIAL={'oberfläche','oberflaeche','nudeln','nudel','noodles','noodle','front','surface','gesicht','fläche','vorderseite','zifferblatt','scheibe','disc','face','dial'};BAND={'gürtel','gurt','band','armband','belt','strap','uhrenarmband'}
MAT={'stahl':'Stahl','edelstahl':'Edelstahl','leder':'Leder','haut':'Leder','silikon':'Silikon','kautschuk':'Kautschuk','gummi':'Gummi','mesh':'Netz','netz':'Netz','maschen':'Netz','milan':'Milanaise','milanaise':'Milanaise','nylon':'Nylon','canvas':'Canvas','holz':'Holz','keramik':'Keramik','tpu':'TPU','titan':'Titan'}
FUEL={'und','mit','in','der','die','das','von','plus','farbe','farbener','stil','typ','-','the','and'}
FK=sorted(F,key=len,reverse=True)
def zerlegen(w):
    """Zusammengesetztes Wort in bekannte Teile zerlegen: goldgehäuse -> [gold, gehäuse]"""
    w=w.lower()
    if w in F or w in CASE or w in DIAL or w in BAND or w in MAT or w in FUEL:return [w]
    for teil in list(CASE)+list(DIAL)+list(BAND):
        if w.endswith(teil) and len(w)>len(teil):
            k=w[:-len(teil)].rstrip('-')
            r=zerlegen(k)
            if r:return r+[teil]
    for m in MAT:
        if w.startswith(m) and len(w)>len(m):
            r=zerlegen(w[len(m):].lstrip('-'))
            if r:return [m]+r
        if w.endswith(m) and len(w)>len(m):
            r=zerlegen(w[:-len(m)].rstrip('-'))
            if r:return r+[m]
    for c in FK:
        if w.startswith(c) and len(w)>len(c):
            r=zerlegen(w[len(c):].lstrip('-'))
            if r:return [c]+r
    return None
def uhr(v):
    x=v.strip()
    m=re.match(r'^((?:[A-Z]{0,4}\d{1,5}[A-Z]{0,3}|\d{2,5}))\s*[,·]?\s+(.*)$',x);code=''
    if m and re.search(r'[A-Za-zÄÖÜäöü]{3}',m[2]):code,x=m[1],m[2]
    ganz=None
    m=re.match(r'(?i)^(?:ganz|komplett|voll|full)\s*(schwarz|gold|silber|weiss|rosé|roségold|blau)\b(?:e|er|es)?\s*(.*)$',x)
    if m:ganz,x=F[m[1].lower()],m[2]
    m=re.match(r'(?i)^(?:vollgold)\s*(.*)$',x)
    if m:ganz,x='Gold',m[1]
    wer=None
    m=re.match(r'(?i)^(herren|damen)\s+(.*)$',x)
    if m:wer,x=m[1].capitalize(),m[2]
    if re.search(r'(?i)(/|bunt).{0,14}muschel',x):return None
    if re.search(r'(?i)\b(?:schwarz|dunkel|hell|rot|gold|grau|blau|gelb)(?:braun|grau|grün|blau|rot|schwarz)(?:e|er|es|en)?\s*(?:leder)?(?:gürtel|gurt|band|armband)',x) and not re.search(r'(?i)\b(?:dunkel|hell)(?:braun|blau|grün|grau)',x):return None
    T=[]
    for w in re.findall(r"[A-Za-zÄÖÜäöüßé]+(?:-[A-Za-zÄÖÜäöüßé]+)*|[\d.,]+ ?mm|/|,|·",x):
        if w in('/',',','·'):T.append(('sep',w));continue
        if re.match(r'\d',w):T.append(('mass',w));continue
        z=[]
        for t in w.split('-'):
            r=zerlegen(t)
            if r is None:return None
            z+=r
        if '-' not in w and len([t for t in z if t in F])>1 and not any(t in DIAL for t in z):
            rest=x[x.index(w)+len(w):].strip().lower().split(' ')[0].strip(',')
            if rest not in DIAL:return None
        for t in z:
            if t in FUEL:continue
            if t in F:T.append(('f',F[t]))
            elif t in CASE:T.append(('n','G'))
            elif t in DIAL:T.append(('n','Z'))
            elif t in BAND:T.append(('n','A'))
            elif t in MAT:T.append(('m',MAT[t]))
    if not any(a=='n' for a,_ in T):return None
    BANDMAT={'Leder','Silikon','Nylon','Canvas','Netz','Milanaise','Kautschuk','Gummi','TPU'}
    # E: Gehaeuse, Zifferblatt, Armband; U = Farbe ohne genanntes Teil (bleibt ohne Behauptung stehen)
    E={'G':[], 'Z':[], 'A':[], 'U':[]};frei=[];puf=[];vorn=bool(T) and T[0][0]=='n'
    def ablegen(l):
        """Beschreibung ohne eigenes Hauptwort: Leder und Co. gehoeren immer zum Armband"""
        if any(x in BANDMAT for x in l):
            if E['A']:return False
            E['A'].extend(l)
        else:
            if E['U']:return False
            E['U'].extend(l)
        return True
    if vorn:
        cur=None
        for a,t in T:
            if a=='n':
                if t==cur or (E[t] and t!=cur):return None
                cur=t
            elif a in('f','m') and cur:E[cur].append(t)
            elif a=='mass':frei.append(t)
        # «Guertel Gold Blau»: Ausfuehrung mit Riemen, die Farben meinen die Uhr
        if len({t for a,t in T if a=='n'})==1 and T[0][1]=='A' and len(E['A'])>1 and not any(x in MAT.values() for x in E['A']):
            E['U'],E['A']=E['A'],['§']
        bm=[i for i,x in enumerate(E['G']) if x in BANDMAT]
        if bm:
            if E['A'] or bm[0]==0:return None
            E['A']=E['G'][bm[0]:];E['G']=E['G'][:bm[0]]
        for k in 'GZA':
            if len([x for x in E[k] if x not in MAT.values()])>2:return None
    else:
        for a,t in T:
            if a in('f','m'):puf.append(t)
            elif a=='mass':frei.append(t)
            elif a=='sep':
                pass
            elif a=='n':
                if E[t]:return None
                if len(puf)>1 and not (len(puf)==2 and (puf[0] in MAT.values() or puf[1] in MAT.values())) :
                    E[t].append(puf[-1])
                    if puf[-1] in MAT.values() and len(puf)>2 and puf[-2] not in MAT.values():
                        E[t].insert(0,puf[-2]);r=puf[:-2]
                    else:r=puf[:-1]
                    if r and t=='G':return None
                    if r and t=='A' and E['G'] and not E['Z'] and len(r)==1 and r[0] not in MAT.values():E['Z'].extend(r);r=[]
                    if r and not ablegen(r):return None
                elif t=='Z' and len(puf)==2 and puf[0] in MAT.values() and puf[1] not in MAT.values():
                    E['Z'].append(puf[1])
                    if not ablegen(puf[:1]):return None
                elif t=='Z' and len(puf)==2 and puf[1] in MAT.values():
                    return None
                else:
                    if t=='Z' and any(x in MAT.values() for x in puf):return None
                    E[t].extend(puf)
                puf=[]
        if puf:
            hatmat=any(x in MAT.values() for x in puf)
            if any(x in BANDMAT for x in puf) or (hatmat and E['G']):
                if E['A']:return None
                E['A'].extend(puf)
            elif len(puf)==1 and E['G'] and not E['Z']:E['Z'].extend(puf)
            elif len(puf)==1 and E['Z'] and not E['A'] and E['G']:E['A'].extend(puf)
            elif len(puf)==2 and E['G'] and not E['Z'] and not E['A']:
                if puf[0]!=puf[1]:return None
                E['Z'].append(puf[0]);E['A'].append(puf[1])
            elif not E['U']:E['U'].extend(puf)
            else:return None
    if not (E['G'] or E['Z'] or E['A'] or E['U']) and not ganz:return None
    out=[]
    def fmt(l):
        l=list(dict.fromkeys(l));M=[x for x in l if x in MAT.values()];C=[x for x in l if x not in MAT.values() and x!='§']
        if len(C)>2 or len(M)>1:return None
        return ' '.join((['-'.join(C)] if C else [])+M)
    if E['U']:
        q=fmt(E['U'])
        if q is None:return None
        out.append(q)
    for k,n in(('G','Gehäuse'),('Z','Zifferblatt'),('A','Armband')):
        if E[k]:
            if E[k]==['§']:out.append('mit Riemen');continue
            q=fmt(E[k])
            if q is None:return None
            out.append(f'{n} {q}')
        elif any(a=='n' and t==k for a,t in T):return None
    r=', '.join(([f'Ganz {ganz}'] if ganz else [])+out+[re.sub(r' ?mm',' mm',x).replace('.',',') for x in frei])
    if wer:r=f'{wer}: {r}'
    if code:r=f'{code}, {r}'
    return r
if __name__=='__main__':
    REN={}
    for q in json.load(open('final_namen.json',encoding='utf8')):REN[q['id']]={(o,a):b for o,r in q['ren'].items() for a,b in r}
    R=re.compile(r'(?i)oberfläche|oberflaeche|noodle|nudel|\bfront\b|shell|\bschale\b|surface|muschel|gürtel|gurt\b|\bgesicht\b|\bfläche\b|\bcase\b|\bhülle\b|vorderseite|\bbelt\b|weiß')
    OUT=[];st=collections.Counter();rest=collections.Counter();ex=[]
    for l in open('texte.jsonl',encoding='utf8'):
        p=json.loads(l)
        if p['productType']!='Uhren':continue
        ren={}
        for o in p['options']:
            V=[REN.get(p['id'],{}).get((o['name'],v),v) for v in o['values']];n=[]
            for v in V:
                if R.search(v):
                    r=uhr(v)
                    if r is None:st['offen']+=1;rest[v]+=1;n.append(v)
                    else:st['ok']+=1;n.append(r);ex.append((v,r))
                else:n.append(v)
            c=collections.Counter(x.lower() for x in n)
            if any(c[x.lower()]>1 for x in n):
                st['doppelt']+=1;continue
            q=[[a,b] for a,b in zip(V,n) if a!=b]
            if q:ren[o['name']]=q
        if ren:OUT.append({'id':p['id'],'handle':p['handle'],'titel':p['title'],'ren':ren})
    print(dict(st),'Artikel',len(OUT),'Werte',sum(len(r) for x in OUT for r in x['ren'].values()))
    json.dump(OUT,open('uhr_final.json','w'),ensure_ascii=False)
    random.seed(int(sys.argv[1]) if len(sys.argv)>1 else 1)
    for a,b in random.sample(ex,60):print('  ',a,'=>',b)
    print('offen:',' ¦ '.join(x for x,_ in rest.most_common(130)))
