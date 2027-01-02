# Grössentabelle aus OCR-Kästen lesen. lies(z, groessen, art) -> {'kopf':[...],'zeilen':[[Grösse,...]],'flach':bool} oder (None, Grund)
import re,statistics as st
NORM={'XXL':'2XL','XXXL':'3XL','XXXXL':'4XL','XXXXXL':'5XL','XXS':'2XS'}
REI=['3XS','2XS','XS','S','M','L','XL','2XL','3XL','4XL','5XL','6XL','7XL','8XL','9XL','10XL']
def gr(t):
    t=t.strip().upper();t=re.sub(r'^(ASIAN|ASIA|CN|CHINA|TAG|SIZE)\s+','',t);t=re.sub(r'^(\S+)\s+\1$',r'\1',t);t=t.replace(' ','').replace('（','(')
    t=re.sub(r'^(\d{3})/(\d{0,2}[XSML]+)$',r'\2',t)          # 165/S
    t=re.sub(r'^(\d{0,2}[XSML]+)[/(].*$',r'\1',t)            # M/38, S(4)
    t=re.sub(r'^(\d{0,2}X*[SML])(CODE|码|SIZE)$',r'\1',t)
    if re.fullmatch(r'X{0,6}[SL]|M|\d{1,2}X[SL]',t):
        t=NORM.get(t,t)
        if t=='1XL':return '1XL'
        return t if t in REI else None
    if re.fullmatch(r'(FREE|ONE)(SIZE)?|AVERAGE(SIZE)?|UNIFORM(SIZE|CODE)?|F',t):return 'EINHEIT'
    if re.fullmatch(r'\d{2}',t) and 22<=int(t)<=60:return t
    return None
ZAHL=re.compile(r'^\d{1,3}(?:[.,]\d{1,2})?(?:\s?[-–—~]\s?\d{1,3}(?:[.,]\d{1,2})?)?$')
def zahl(t):
    m=re.fullmatch(r'\s*(\d{1,3}(?:\.\d+)?)\s*(?:cm)?\s*/\s*(\d{1,3}(?:\.\d+)?)\s*(?:in|inch|")?\s*',t.replace(',','.'),re.I)
    if m and float(m[2])>0 and abs(float(m[1])/float(m[2])-2.54)<.09:return m[1]
    t=t.strip().replace('O','0').replace('o','0').replace('l','1').rstrip('.').replace('，','.').replace('。','.')
    t=re.sub(r'\s*(cm|CM)$','',t)
    return re.sub(r'\s?[-–—~]\s?','–',t.replace(',','.')) if ZAHL.match(t) else None
def wert(t):
    a=[float(x) for x in t.split('–')];return a[0],a[-1]
# Reihenfolge zählt: das Genauere zuerst
KOPF=[('x',r'inch|\binc?h?es?\b|英寸|\(in\)'),('x',r'us size|uk size|eu size|\bus\b|\buk\b|\beu\b|\bau\b|\bbr\b|discrepan|gap|error|weight|体重|\bkg\b|jin|catty|recommend|wear|sold|stock|age\b|number|code\b'),
('Oberteil Länge',r'(top|shirt|blouse|coat|jacket|vest|upper|cardigan|sweater)\w*\s*(\w+\s)?(1|l|I)en(g|gt)h?t?h'),('Rocklänge',r'skirt\s*(1|l|I)ength|skirt long'),('Hosenlänge',r'(pants?|trousers?|shorts?|jeans)\s*(1|l|I)en(g|gt)h?t?h|outseam|outside (1|l|I)ength|outer (1|l|I)ength'),
('Innenbeinlänge',r'inseam|seam |seam$|inner (1|l|I)ength|inside (1|l|I)eg|inner (1|l|I)eg'),('Ärmel',r'sleeves?\s*((1|l|I)ength)?$|sleeve\s*(1|l|I)ength|sleevelength|^sleeve'),('x',r'zip|\*|cuff|hem\b|hem |swing|opening|spleen|bicep|armhole|arm\b|neck|collar|crotch|rise|wave|knee|calf|foot|mouth|bottom|leg |lower|strap|belt|cup|upper bust|under ?bust|breadth of back'),
('Schulter',r'shoulder|shou1der'),('Brust',r'bust|chest|breast'),('Taille',r'waist|wa1st'),('Hüfte',r'\bhips?\b|hipline|seat|buttock|hip'),('Oberschenkel',r'thigh'),('Körpergrösse',r'height|stature'),('Länge',r'(1|l|I)ength|lenght|(1|l|I)engh|^(\w+\s)?long$|long back|mid to long')]
SPALT=re.compile(r'(sleeve\s?length|clothing length|clothes length|pants length|skirt length|dress length|shoulder width|bust|chest|shoulder|sleeve|waistline|waist|hipline|hip|length|cuff|hem|thigh)',re.I)
def name(t):
    t=re.sub(r'(\w)-\s+(\w)',r'\1\2',t);t=re.sub(r'\s+',' ',t).strip().lower()
    if not t:return None
    G=[bool(re.search(m,t)) for m in(r'shou',r'bust|chest|breast',r'waist',r'hip|seat|buttock',r'sleeve',r'thigh',r'height|stature',r'cuff',r'\bhem\b')]
    if sum(G)>1 or ((G[0] or G[1] or G[2] or G[3] or G[5]) and re.search(r'leng|lenght',t)) or (G[4] and re.search(r'front|garment|clothing|clothes|back',t)):return None
    for n,m in KOPF:
        if re.search(m,t,re.I):return n
    return None
BER={'Brust':(33,190),'Taille':(24,170),'Hüfte':(34,190),'Schulter':(24,80),'Ärmel':(8,95),'Länge':(18,190),'Oberteil Länge':(18,130),'Rocklänge':(20,165),'Hosenlänge':(18,130),'Innenbeinlänge':(5,95),'Oberschenkel':(15,110),'Körpergrösse':(140,205)}
def zerlege(z):
    o=[]
    for t,c,x0,y0,x1,y1 in z:
        t=t.strip()
        if not t:continue
        w=re.split(r'\s+',t)
        # verschmolzene Zahlen oder Grössen in einem Kasten trennen
        if len(w)>1 and all(zahl(a) or gr(a) for a in w) and not re.search(r'[-–~]$|^[-–~]',t) and not re.fullmatch(r'\d{1,3}(\.\d)?\s*[-–~]\s*\d{1,3}(\.\d)?',t):
            L=sum(len(a) for a in w)+len(w)-1;p=0
            for a in w:
                o.append((a,c,x0+(x1-x0)*p/L,y0,x0+(x1-x0)*(p+len(a))/L,y1));p+=len(a)+1
        else:o.append((t,c,x0,y0,x1,y1))
    return o
def lies(z,opt,zusatz=''):
    """opt: Grössen der Auswahl (normalisiert)"""
    z=zerlege(z);alles=' '.join(a[0] for a in z)
    B=[{'t':t,'c':c,'x':(x0+x1)/2,'y':(y0+y1)/2,'x0':x0,'x1':x1,'y0':y0,'y1':y1,'h':y1-y0} for t,c,x0,y0,x1,y1 in z]
    best=None;grund='keine Grössen'
    num=[b for b in opt if re.fullmatch(r'\d{2}',b)]
    for quer in (0,1):
        # quer=0: Grössen untereinander; quer=1: nebeneinander (dann x und y tauschen)
        X,Y,X0,X1,Y0,Y1=('x','y','x0','x1','y0','y1') if not quer else ('y','x','y0','y1','x0','x1')
        G=[(gr(b['t']),b) for b in B];G=[(a,b) for a,b in G if a and (not re.fullmatch(r'\d{2}',a) or a in num)]
        # Gruppen mit gleicher Spaltenlage
        for a0,b0 in G:
            tol=max(b0['h'],14)*(1.0 if not quer else .7)
            S=[(a,b) for a,b in G if abs(b[X]-b0[X])<=tol]
            S.sort(key=lambda q:q[1][Y]);seen=set();T=[]
            for a,b in S:
                if a in seen:continue
                seen.add(a);T.append((a,b))
            if len(T)<2 and not (len(T)==1 and (T[0][0]=='EINHEIT' or len(opt)==1)):continue
            # nur aufsteigende Folge
            K=[(REI.index(a) if a in REI else 5.5 if a=='1XL' else int(a) if a.isdigit() else 0) for a,_ in T]
            if any(k2<=k1 for k1,k2 in zip(K,K[1:])):continue
            ab=[T[i+1][1][Y]-T[i][1][Y] for i in range(len(T)-1)];d=st.median(ab) if ab else max(30,T[0][1]['h']*2.5)
            r=[(a,b[Y]) for a,b in T]
            if len(T)>=3 and all(a in REI for a,_ in T):
                nr=[]
                for (a1,y1),(a2,y2) in zip(r,r[1:]):
                    nr.append((a1,y1))
                    if REI.index(a2)-REI.index(a1)==2 and 1.6*d<y2-y1<2.5*d and any(zahl(b['t']) and abs(b[Y]-(y1+y2)/2)<d*.3 for b in B):nr.append((REI[REI.index(a1)+1],(y1+y2)/2))
                nr.append(r[-1]);r=nr
            erg=tabelle(B,r,d,X,Y,X0,X1,Y0,Y1,quer,b0[X])
            if isinstance(erg,str):grund=erg if best is None else grund;continue
            p=(len(erg['zeilen'])*len(erg['kopf']),-quer)
            if best is None or p>best[0]:best=(p,erg)
    if not best:return None,grund
    return best[1],alles
def tabelle(B,r,d,X,Y,X0,X1,Y0,Y1,quer,sx):
    ys=[y for _,y in r];top=min(ys)
    Z=[(zahl(b['t']),b) for b in B];Z=[(v,b) for v,b in Z if v and min(abs(b[Y]-y) for y in ys)<=d*.42 and abs(b[X]-sx)>6]
    if not Z:return 'keine Zahlen'
    # Spalten: Zahlen nach Lage gruppieren
    Z.sort(key=lambda q:q[1][X]);SP=[];
    wt=max(8,st.median([b['h'] for _,b in Z])*(1.3 if not quer else .8))
    for v,b in Z:
        if SP and abs(b[X]-st.mean([q[1][X] for q in SP[-1]]))<=wt:SP[-1].append((v,b))
        else:SP.append([(v,b)])
    C=[]
    for s in SP:
        w={}
        for v,b in s:
            i=min(range(len(ys)),key=lambda k:abs(ys[k]-b[Y]));w.setdefault(i,[]).append(v)
        if len(w)==len(ys) and all(len(q)==1 for q in w.values()):C.append((st.mean([b[X] for _,b in s]),[w[i][0] for i in range(len(ys))],min(b[X0] for _,b in s),max(b[X1] for _,b in s)))
    C=[c for c in C if c[0]>sx]
    if not C:return 'keine volle Spalte'
    ZIEL={}
    if not quer:
        weg=set()
        # Zoll-Spalte neben der cm-Spalte. Drei Wege, der sicherste zuerst:
        # 1. über den Spalten stehen abwechselnd «cm» und «inch»: die Beschriftung entscheidet, auch wenn der Hersteller falsch umgerechnet hat
        # 2. jede Zahl ist wirklich umgerechnet (:2,54 oder mal 0,39). Ein Verhältnis von «rund 2,5» reicht nicht (Länge 65 neben Gewicht 161)
        # 3. mindestens ein Paar ist sicher und alle Spalten lassen sich zu Paaren legen: dann gilt das Muster für die ganze Tabelle
        inch=any(re.search(r'\binch|\(in\)|英寸|\bin\b',b['t'],re.I) for b in B)
        alle=sorted(st.mean([q[1][X] for q in s]) for s in SP);ab0=min([v-u for u,v in zip([c[0] for c in C],[c[0] for c in C][1:])] or [60])
        EH=sorted((b[X],'in' if re.match(r'^\W*in',b['t'].strip(),re.I) else 'cm') for b in B if top-max(3.2*d,110)<b[Y]<top-d*.3 and re.match(r'^\W*(cm|inc?h\S{0,3}|in)\W*$',b['t'].strip(),re.I))
        wech=len(EH)>=max(2,.6*len(C)) and len(EH)%2==0 and all(u[1]!=v[1] for u,v in zip(EH,EH[1:]))
        if wech:
            halb=min(v[0]-u[0] for u,v in zip(EH,EH[1:]))*.5
            for i,c in enumerate(C):
                k=min(range(len(EH)),key=lambda q:abs(EH[q][0]-c[0]))
                if abs(EH[k][0]-c[0])>halb:continue
                if EH[k][1]=='in':weg.add(i);continue
                q=k+1 if k%2==0 else k-1
                ZIEL[i]=((EH[k][0]+EH[q][0])/2,abs(EH[k][0]-EH[q][0]))
            if len(weg)==len(C):weg=set();ZIEL={};wech=False
        def diff(ci,cz):
            try:c=[wert(p)[0] for p in C[ci][1]];z=[wert(p)[0] for p in C[cz][1]]
            except Exception:return None
            if min(z)<4 or min(c)<10:return None
            return [min(abs(a/2.54-b),abs(a*.39-b)) for a,b in zip(c,z)],[a/b for a,b in zip(c,z)],all(float(v).is_integer() for v in z)
        def paar(ci,cz,i,j):
            q=diff(ci,cz)
            if not q or sum(1 for x in alle if C[i][0]+1<x<C[j][0]-1)>(1 if inch and j-i>1 else 0):return False
            D,V,ganz=q
            if ganz:return inch and max(D)<=.75
            return sum(x<=.45 for x in D)>=.7*len(D) and st.median(D)<=(.45 if inch else .13) and all(2.2<v<2.9 for v in V)
        if not wech:
            sicher=0
            for i in range(len(C)):
                for j in range(i+1,min(i+3,len(C))):
                    if i in weg or j in weg:continue
                    if paar(i,j,i,j):weg.add(j);ZIEL[i]=((C[i][0]+C[j][0])/2,C[j][0]-C[i][0]);sicher=sicher or 1;break
                    if paar(j,i,i,j):weg.add(i);ZIEL[j]=((C[i][0]+C[j][0])/2,C[j][0]-C[i][0]);sicher=sicher or 2;break
            if sicher and len(C)%2==0 and len(weg)<len(C)//2:
                P=[(k,k+1) if sicher==1 else (k+1,k) for k in range(0,len(C),2)];Q=[diff(u,v) for u,v in P]
                if all(q and all(2.2<v<2.9 for v in q[1]) for q in Q) and any(k[1] in weg for k in P):
                    weg={v for _,v in P};ZIEL={u:((C[u][0]+C[v][0])/2,abs(C[v][0]-C[u][0])) for u,v in P}
        if weg:
            neu=[i for i in range(len(C)) if i not in weg];ZIEL={neu.index(i):z for i,z in ZIEL.items()};C=[C[i] for i in neu]
    xs=[c[0] for c in C];sp=min([b-a for a,b in zip(xs,xs[1:])] or [80])
    # Kopfzellen
    ABST={}
    if not quer:kz=[b for b in B if b[Y]<top-d*.3 and b[Y]>top-max(3.2*d,110) and not zahl(b['t']) and not gr(b['t'])]
    else:
        # bei liegenden Tabellen steht die Bezeichnung links neben der ersten Zahl auf gleicher Höhe
        kz=[b for b in B if b[Y]<top-6 and not zahl(b['t']) and not gr(b['t'])]
    K=[]
    kz=[b for b in kz if not re.match(r'^\(?\s*cm\s*/\s*in',b['t'],re.I) and not (ZIEL and re.match(r'^\(?(cm|in|inc?h\S*|inch.*|nc)\)?$',b['t'].strip(),re.I))]
    # lange Sätze (Hinweise) sind keine Spaltenköpfe
    kz=[b for b in kz if len(b['t'].split())<=5 or (not quer and b[X1]-b[X0]<=sp*1.3)]
    if quer:
        for n,(cx,w,a,e) in enumerate(C):
            li=(xs[n-1]+cx)/2 if n else cx-sp*.55;re_=(cx+xs[n+1])/2 if n<len(xs)-1 else cx+sp*.55
            q=[b for b in kz if li<=b[X]<=re_];q.sort(key=lambda b:(round(b['y']/6),b['x']));K.append(' '.join(b['t'] for b in q))
        # Eine Bezeichnung über zwei Zeilen («Back length, sleeve length»): ein nacktes «length» darunter gehört nicht zu einer eigenen Zeile
        for n in range(1,len(K)):
            if re.fullmatch(r'\W*(length|width|circumference)\W*',K[n],re.I) and not name(K[n-1]) and re.search(r'sleeve|shoulder|back|pants|skirt|hip|waist|bust',K[n-1],re.I):K[n]=''
    else:
        GR=[];kz=[b for b in kz if b[X1]-b[X0]<=2*sp or len(SPALT.findall(b['t']))>=2]
        for b in sorted(kz,key=lambda b:b[X]):
            for q in GR:
                m=st.mean([v[X] for v in q])
                if abs(m-b[X])<=max(10,.28*sp) or (min(b[X1],max(v[X1] for v in q))-max(b[X0],min(v[X0] for v in q)))>.6*min(b[X1]-b[X0],max(v[X1] for v in q)-min(v[X0] for v in q)) and b[X1]-b[X0]<sp*1.6:q.append(b);break
            else:GR.append([b])
        GM=[(st.mean([v[X] for v in q]),q) for q in GR]
        # linksbündige Tabelle: beginnt jede Spalte genau unter einem eigenen Kopf, zählt die linke Kante statt der Mitte
        LI={}
        for n,(cx,w,a,e) in enumerate(C):
            D=sorted((abs(min(v[X0] for v in q)-a),i) for i,(m,q) in enumerate(GM))
            if D and D[0][0]<=6:LI[n]=D[0][1]
        LI=LI if len(LI)==len(C)>=2 and len(set(LI.values()))==len(C) else {}
        for n,(cx,w,a,e) in enumerate(C):
            if n in ZIEL:
                zi,ab=ZIEL[n];D=sorted((abs(m-zi),i) for i,(m,q) in enumerate(GM) if name(' '.join(b['t'] for b in q)) not in(None,'x'))
                K.append(' '.join(b['t'] for b in sorted(GM[D[0][1]][1],key=lambda b:b['y'])) if D and D[0][0]<=.75*ab else '')
                if D:ABST[n]=(D[0][1],D[0][0])
                continue
            if n in LI:q=sorted(GM[LI[n]][1],key=lambda b:b['y']);K.append(' '.join(b['t'] for b in q));continue
            D=sorted((abs(m-cx),i) for i,(m,q) in enumerate(GM))
            if not D or D[0][0]>max(.45*sp,14):K.append('');continue
            q=sorted(GM[D[0][1]][1],key=lambda b:b['y']);K.append(' '.join(b['t'] for b in q));ABST[n]=(D[0][1],D[0][0])
        # VERSATZ: stehen alle Köpfe gleich weit neben ihren Zahlen (rechtsbündige Tabelle), ist die Zuordnung unsicher
        V=[GM[gi][0]-C[n][0] for n,(gi,ab) in ABST.items() if n not in ZIEL]
        if len(V)>=2 and abs(st.median(V))>.2*sp and sum((v>0)==(st.median(V)>0) for v in V)>=.75*len(V):return 'Köpfe versetzt'
        for n,(gi,ab) in ABST.items():
            if any(g2==gi and a2<ab-1 for m2,(g2,a2) in ABST.items() if m2!=n):K[n]=''
    # verschmolzene Köpfe: ein Kasten über mehrere Spalten
    if not quer:
        for b in kz:
            ue=[n for n,c in enumerate(C) if b[X0]-4<=c[0]<=b[X1]+4]
            if len(ue)>=2:
                w=[m[0] for m in SPALT.finditer(b['t'])]
                if len(w)==len(ue):
                    for n,t in zip(ue,w):K[n]=t
    zoll=not quer and any(re.search(r'\binch|\(in\)|\bnc\b|英寸',b['t'],re.I) for b in kz)
    aus=[];kopf=[];roh=[]
    for n,(cx,w,a,e) in enumerate(C):
        k=name(K[n])
        if not k or k=='x':continue
        if zoll and n not in ZIEL and not re.search(r'cm',K[n],re.I):continue
        V=[wert(t) for t in w]
        lo,hi=BER[k]
        if not all(lo<=p<=hi and lo<=q<=hi and p<=q for p,q in V):continue
        if any(b[0]<a_[0]-.01 for a_,b in zip(V,V[1:])):continue
        if any(b[0]-a_[0]>16 for a_,b in zip(V,V[1:])):continue
        if k in kopf:
            continue
        if len(w)>=3 and len(set(w))==1:continue
        kopf.append(k);aus.append(w);roh.append(K[n])
    if 'Ärmel' in kopf and any(k in kopf and aus[kopf.index(k)]==aus[kopf.index('Ärmel')] for k in('Länge','Oberteil Länge','Schulter')):
        i=kopf.index('Ärmel');kopf.pop(i);aus.pop(i);roh.pop(i)
    if not kopf:return 'keine Bezeichnung'
    GN=[g for g,_ in r]
    if '1XL' in GN and 'XL' not in GN:GN=['XL' if g=='1XL' else g for g in GN]
    ZE=[[g]+[c[i] for c in aus] for i,g in enumerate(GN)];ZE.sort(key=lambda z:REI.index(z[0]) if z[0] in REI else int(z[0]) if z[0].isdigit() else 50)
    return {'kopf':kopf,'zeilen':ZE,'roh':roh,'quer':quer}
if __name__=='__main__':
    import json,sys
    for l in open(sys.argv[1],encoding='utf8'):
        r=json.loads(l);e,g=lies(r.get('z',[]),[]) if 'jeans' not in r['f'] else lies(r['z'],[str(i) for i in range(28,46)])
        print(r['f'][:46],'->',json.dumps(e,ensure_ascii=False) if e else 'NICHTS: '+g)
