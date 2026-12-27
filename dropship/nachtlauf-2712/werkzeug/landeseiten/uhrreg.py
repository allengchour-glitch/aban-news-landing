# Uhren: «Silberhülle blaue Oberfläche», «Gold Weiss Nudeln» -> «Silberfarbenes Gehäuse, blaues Zifferblatt». Nur ganz verstandene Werte werden geändert.
import json,re,collections
F={'schwarz':'schwarz','weiss':'weiss','blau':'blau','grün':'grün','gruen':'grün','braun':'braun','grau':'grau','rot':'rot','gelb':'gelb','orange':'orange','silber':'silberfarben','silbern':'silberfarben','gold':'goldfarben','golden':'goldfarben','rosé':'roséfarben','rose':'roséfarben','rosen':'roséfarben','roségold':'roségoldfarben','roségolden':'roségoldfarben','kaffee':'kaffeebraun','khaki':'khakifarben','bunt':'bunt','hellbraun':'hellbraun','dunkelbraun':'dunkelbraun','dunkelblau':'dunkelblau','champagner':'champagnerfarben','rosa':'rosafarben','lila':'lilafarben','pink':'pinkfarben','offwhite':'cremeweiss','beige':'beigefarben','tee':'teebraun','goldbraun':'goldbraun','orangerot':'orangerot','rosenrot':'rosenrot','hellblau':'hellblau','himmelblau':'himmelblau'}
A={}
for k,v in F.items():
    for e in ('','e','es','er','em','en','ene','enes','ener'):A[k+e]=v
N={}
for w in 'oberfläche oberflaeche oberflächen nudeln gesicht fläche blatt vorderseite zifferblattfläche platte disc surface zifferblatt teig'.split():N[w]=('Zifferblatt','es')
for w in 'schale hülle shell case gehäuse gefäss'.split():N[w]=('Gehäuse','es')
for w in 'gürtel guertel riemen gurt band belt armband'.split():N[w]=('Armband','es')
for w in 'stahlband stahlgürtel stahlarmband stahl'.split():N[w]=('Stahlarmband','es')
for w in 'ledergürtel lederarmband haut leder lederband'.split():N[w]=('Lederarmband','es')
for w in 'netzgürtel mesh meshband netzband netzarmband'.split():N[w]=('Mesh-Armband','es')
for w in 'silikonarmband silikonband silikon'.split():N[w]=('Silikonarmband','es')
N['webarmband']=('Webarmband','es');N['gliederarmband']=('Gliederarmband','es');N['nylon']=('Nylonarmband','es');N['nylonarmband']=('Nylonarmband','es')
for w in 'nadel nadeln zeiger'.split():N[w]=('Zeiger','e')
for w in 'nagel nägel indizes'.split():N[w]=('Stundenmarken','e')
KO=re.compile(r'^(schwarz|weiss|blau|grün|braun|grau|rot|silber|gold|rosé|roségold|natur|voll)(hülle|schale|gehäuse|stahl|nadel|nagel|nägel|band|armband|oberfläche|fläche|gold|schwarz|weiss|blau|leder)$')
VOR={'ganz':'ganz','komplett':'ganz','natur':'Naturholz','nussbaum':'Nussbaum','sandelholz':'Sandelholz','zebrano':'Zebraholz','herren':'Herren','damen':'Damen'}
def teile(v):
    T=re.findall(r"[A-Za-zÄÖÜäöüßé]+|\d+",v.replace('ß','ss').replace('Mesh-Gürtel','Meshband').replace('Mesh Gürtel','Meshband'));R=[]
    for t in T:
        t=t.lower()
        if t in('mit','und','plus','stil','farbe','farben'):continue
        if t=='vollgold':R+=['ganz','gold'];continue
        if t=='voll':R.append('ganz');continue
        if t=='weissstahl':R+=['silber','stahl'];continue
        m=KO.match(t)
        if m and t not in N and t not in A:R+=[m.group(1),m.group(2)];continue
        R.append(t)
    return R
def beug(f,e):
    if f=='orange':return 'oranges' if e=='es' else 'orange'
    return f+e
def seg(v,aus,suf):
    """Ein Stück ohne Komma: Farbe(n) + Teil …, oder Teil + Farbe. False = nicht verstanden."""
    R=teile(v);farbe=[];i=0
    if len(R)==2 and R[0] in N and R[1] in A:
        n,e=N[R[0]];aus.append(beug(A[R[1]],e)+' '+n);return True
    while i<len(R):
        t=R[i]
        if t in VOR:
            if farbe:return False
            if t in('ganz','komplett'):
                if i+1<len(R) and R[i+1] in A:aus.append('ganz '+A[R[i+1]]);i+=2;continue
                return False
            aus.append(VOR[t])
        elif t in A:farbe.append(A[t])
        elif t in N:
            if not farbe:return False
            n,e=N[t];f=farbe.pop()
            if t=='stahl' and f=='weiss':f='silberfarben'
            aus.extend(farbe);farbe=[];aus.append(beug(f,e)+' '+n)
        elif re.fullmatch(r'[a-z]|\d{1,2}',t) and i==len(R)-1 and i>0:suf.append(t.upper())
        else:return False
        i+=1
    aus.extend(farbe);return True
def neu(v):
    if '·' in v:return neu1(v.replace('·',',')) or neu1(v.replace('·',' '))
    return neu1(v)
def neu1(v):
    if re.search(r'(?i)mit riemen|\bbox\b|\bset\b|stk|\d{3}',v):return None
    aus=[];suf=[]
    for x in v.split(','):
        if not x.strip():continue
        if not seg(x,aus,suf):return None
    D=[x.split(' ')[-1] for x in aus if ' ' in x and not x.startswith('ganz ')]
    if not D or len(set(D))!=len(D) or sum('rmband' in x for x in D)>1:return None
    # dieselbe Farbe zweimal hintereinander ohne Teil sagt nichts
    s=', '.join(aus)
    return s[0].upper()+s[1:]+(' ('+suf[0]+')' if suf else '')
if __name__=='__main__':
    O=json.load(open('uhropt.json'));F0={}
    for l in open('frisch2.jsonl',encoding='utf8'):
        d=json.loads(l)
        if d.get('handle'):F0[d['handle']]=d
    J={};Z=collections.Counter();dop=0;H=collections.OrderedDict((h,1) for h,_,_ in O)
    alt=json.load(open('optreg_job.json'));AL={(x['h'],x['opt']):x['w'] for x in alt}
    for h in H:
        for o in F0[h]['options']:
            V=[v['name'] for v in o['optionValues']];W=AL.get((h,o['name']),{});jetzt=[W.get(v,v) for v in V];w={}
            for v,j in zip(V,jetzt):
                n=neu(v)
                if not n or n==j:continue
                if n.lower() in {x.lower() for x in jetzt if x!=j}|{x.lower() for x in w.values()}:dop+=1;continue
                w[j]=n;Z[(v,n)]+=1
            if w:J.setdefault(h,[]).append({'h':h,'opt':o['name'],'w':w})
    L=[x for v in J.values() for x in v];json.dump(L,open('uhrreg_job.json','w'),ensure_ascii=False);print(len(L),'Auswahlen',sum(Z.values()),'Werte, doppelt',dop)
    for (a,n),c in list(Z.items())[::6]:print(a,'->',n)
