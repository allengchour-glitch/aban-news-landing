# python3 taschenjob.py liste.txt P-liste.json medien.json texte.jsonl job.json praefix : Taschen neu benennen, Text und Kategorie mitziehen
import json,re,sys,html,hashlib
TX,LI,ME,TE,JO,PR=sys.argv[1:7]
B='../bildmodell/';P=json.load(open(B+LI,encoding='utf8'));M=json.load(open(B+ME,encoding='utf8'));T={}
for l in open(TE,encoding='utf8'):
    p=json.loads(l);T[p['id']]=p['descriptionHtml']
BE=set()
for l in open(B+'aktiv.jsonl',encoding='utf8'):BE|=set(t[5:] for t in json.loads(l)['tags'] if t.startswith('sort-'))
# Code: Google-Kategorie, allgemeine Tags, Tag Herren, Tag Damen, Hauptwort, Geschlecht, Saetze
K={'ak':('lb-2',['aktentaschen'],'aktentaschen','weitere-taschen','Tasche','f',['Aktentasche für Büro, Laptop und Unterlagen.','Business-Tasche mit Platz für Laptop und Dokumente.','Praktische Aktentasche für den Arbeitsalltag.']),
'la':('lb-2',['laptop-taschen-huellen','aktentaschen'],'aktentaschen','weitere-taschen','Tasche','f',['Tasche für Laptop, Ladegerät und Unterlagen.','Laptoptasche für Büro, Uni und unterwegs.']),
'ge':('aa-5-5-7',['portemonnaies'],'geldboersen','geldboersen','Portemonnaie','n',['Portemonnaie mit Platz für Noten, Münzen und Karten.','Handliches Portemonnaie für Karten, Noten und Kleingeld.','Portemonnaie für den Alltag mit Fächern für Karten und Bargeld.']),
'ka':('aa-5-5-2',['kartenhalter'],'kartenetuis','kartenetuis','Kartenetui','n',['Schmales Etui für Karten und Ausweise.','Kompaktes Kartenetui für Hosentasche und Handtasche.']),
'um':('aa-5-4-7',['handtaschen-umhaengetaschen'],'umhaengetaschen','umhaengetaschen','Tasche','f',['Umhängetasche mit Schultergurt für Handy, Portemonnaie und Schlüssel.','Umhängetasche für den Alltag, bequem über der Schulter getragen.','Praktische Umhängetasche für unterwegs.']),
'ha':('aa-5-4',['handtaschen-umhaengetaschen'],'handtaschen','handtaschen','Tasche','f',['Handtasche für Alltag, Büro und Stadt.','Handtasche mit Platz für alles Wichtige.']),
'sh':('aa-5-4-18',['handtaschen-umhaengetaschen'],'shopper','shopper','Tasche','f',['Geräumiger Shopper für Einkauf und Alltag.']),
'cl':('aa-5-4-5',['handtaschen-umhaengetaschen'],'clutches','handtaschen','Clutch','f',['Elegante Clutch für Abend, Fest und Hochzeit.']),
'be':('lb-3',['kulturbeutel'],'weitere-taschen','weitere-taschen','Tasche','f',['Kleines Täschchen für die Handtasche.']),
'br':('aa-5-4-7',['handtaschen-umhaengetaschen'],'brusttaschen','umhaengetaschen','Tasche','f',['Brusttasche mit einem Gurt, getragen vor der Brust oder auf dem Rücken.','Kompakte Tasche mit einem Gurt für Ausflug, Velo und Alltag.','Brusttasche für Handy, Portemonnaie und Kleinkram.']),
'hu':('lb-7',[],'weitere-taschen','weitere-taschen','Tasche','f',['Hüfttasche für Handy, Schlüssel und Kleingeld.','Hüfttasche, mit der beide Hände frei bleiben.','Kompakte Hüfttasche für unterwegs.']),
'bt':('lb-7',[],'weitere-taschen','weitere-taschen','Tasche','f',['Tasche für Hüfte und Oberschenkel, sitzt fest beim Fahren und Gehen.']),
'hy':('aa-5-4-7',['handtaschen-umhaengetaschen'],'umhaengetaschen','umhaengetaschen','Tasche','f',['Kleine Tasche für Handy, Karten und Schlüssel.','Handytasche, damit das Handy unterwegs griffbereit bleibt.']),
'ko':('lb-3',['kulturbeutel'],'weitere-taschen','weitere-taschen','Tasche','f',['Ordnet Pflege, Zahnbürste und Rasierer auf Reisen.','Kulturbeutel für Bad, Sport und Reise.','Hält deine Pflegeprodukte unterwegs zusammen.']),
'ku':('hg-11-3-6',['lunchboxen-kuehltaschen'],'weitere-taschen','weitere-taschen','Kühltasche','f',['Isolierte Tasche, die Essen und Getränke länger kühl oder warm hält.','Isolierte Tasche für Znüni, Zmittag und Ausflug.']),
'kr':('hg-11-3-6',['picknick-kuehlrucksaecke','rucksaecke'],'weitere-taschen','weitere-taschen','Kühlrucksack','m',['Isolierter Rucksack, der Essen und Getränke länger kühl hält.','Kühlrucksack für Picknick, Badi und Wanderung.']),
'tr':('lb-12',['sub-reise'],'reisetaschen','reisetaschen','Trolley','m',['Reisegepäck mit Rollen und ausziehbarem Griff.','Rollt auf langen Wegen und spart Kraft.']),
're':('lb-6',['sub-reise'],'reisetaschen','reisetaschen','Tasche','f',['Reisetasche für Wochenende, Kurztrip und Sport.','Geräumige Tasche für Ferien, Weekend und Training.','Reisetasche mit viel Platz für Kleider und Schuhe.']),
'sp':('lb-6-1',['sub-reise'],'reisetaschen','reisetaschen','Tasche','f',['Sporttasche für Training, Badi und Kurztrip.','Sporttasche mit Platz für Kleider, Schuhe und Handtuch.','Praktische Tasche für Fitness und Freizeit.']),
'rs':('lb-1',['rucksaecke','freizeit-sportrucksaecke'],'weitere-taschen','weitere-taschen','Rucksack','m',['Rucksack für Alltag, Schule und Freizeit.','Bequemer Rucksack für jeden Tag.']),
'rl':('lb-1-16',['rucksaecke','laptop-business-rucksaecke'],'weitere-taschen','weitere-taschen','Rucksack','m',['Rucksack für Laptop, Büro und Pendeln.','Rucksack mit Platz für Laptop, Ladegerät und Unterlagen.','Aufgeräumter Rucksack für Arbeit und Studium.']),
'rr':('lb-1',['rucksaecke','reise-rucksaecke','sub-reise'],'weitere-taschen','weitere-taschen','Rucksack','m',['Geräumiger Rucksack für Reise und Ausflug.','Rucksack mit viel Platz für Kurztrip und Ferien.']),
'rw':('lb-1-15',['rucksaecke','wander-outdoor-rucksaecke'],'weitere-taschen','weitere-taschen','Rucksack','m',['Rucksack für Wanderung, Velotour und Ausflug.','Begleiter für Berge, Wald und See.']),
'rt':('lb-1-17',['rucksaecke','taktische-tarn-rucksaecke'],'weitere-taschen','weitere-taschen','Rucksack','m',['Robuster Rucksack für Outdoor und Trekking.']),
'rc':('lb-1',['rucksaecke','canvas-vintage-rucksaecke'],'weitere-taschen','weitere-taschen','Rucksack','m',['Robuster Rucksack im Vintage-Look für Alltag und Reise.','Rucksack aus festem Canvas für jeden Tag.']),
'rj':('lb-1-12',['rucksaecke','schul-studentenrucksaecke'],'weitere-taschen','weitere-taschen','Rucksack','m',['Rucksack für Schule, Studium und Freizeit.']),
'ri':('lb-1-12',['rucksaecke','schul-studentenrucksaecke','kinder-baby','kinder-accessoires'],None,None,'Rucksack','m',['Rucksack für Kinder, für Schule und Ausflug.']),
'rk':('co-1-4-2',['rucksaecke','foto-drohnen-rucksaecke','kamerataschen-foto-zubehoer'],'weitere-taschen','weitere-taschen','Rucksack','m',['Gepolsterter Rucksack für Kamera, Objektive und Zubehör.']),
'rb':('lb-4',['kinder-baby','kinder-wickelrucksaecke','kinder-wickel','baby-tragen-wickeltaschen'],None,None,'Rucksack','m',['Wickelrucksack mit Fächern für Windeln, Fläschchen und Kleider.']),
'le':('lb-1',['rucksaecke','leder-kunstleder-rucksaecke'],'weitere-taschen','weitere-taschen','Rucksack','m',['Rucksack im Vintage-Look für Büro, Uni und Reise.']),
'wt':('lb-4',['kinder-baby','baby-tragen-wickeltaschen','baby-kinderwagen-unterwegs'],None,None,'Tasche','f',['Wickeltasche für Windeln, Feuchttücher und Kleider.']),
'werk':('ha-6-24-2',['werkzeugtaschen-aufbewahrung','werkzeug-beschlaege'],None,None,'Schürze','f',['Schürze mit Taschen für Schere, Draht und kleines Werkzeug.']),
'deko':('hg-3',['deko-objekte-accessoires'],None,None,'Deko-Auto','n',['Kleiner Oldtimer mit funkelnden Steinen als Dekoration.']),
'x':(None,None,None,None,None,None,[])}
X={'Glitzer-Etui':'Etui für Fahrzeugausweis, Versicherungskarte und Papiere im Handschuhfach.','Friseur-Gürteltasche':'Tasche für Scheren, Kämme und Klammern, mit Gurt für die Hüfte. Werkzeug ist nicht dabei.','Helm-Zusatztasche':'Tasche für Akku, Kabel und Gegengewicht hinten am Helm.','Leichte Laufweste':'Weste zum Laufen mit Fächern für Handy und Trinkflasche.','Tauchgurt':'Gurt mit Taschen für Blei und Werkzeug beim Tauchen. Blei ist nicht dabei.','Reisepasshülle':'Hülle für Pass, Karten und Boardingpass.','Grosse Organizer':'Tasche mit Fächern für Stricknadeln, Garn und Zubehör.','Lippenstift':'Kleines Täschchen in Eichelform für Lippenstift und Kleinigkeiten.','Friseur-Rucksack':'Rucksack mit vielen Fächern für Schere, Föhn und Bürsten. Geräte und Werkzeug sind nicht dabei.','Rucksack und Tasche für Zauber':'Tasche für mehrere Zauberwürfel, als Rucksack oder am Griff tragbar. Würfel sind nicht dabei.'}
ALT=r'(?<![\wäöüß])(?:[A-ZÄÖÜ][\wäöüß]*[-‑])*(?:(?:Reise|Umhänge|Schulter|Hand|Akten|Sport|Trainings|Freizeit|Computer|Laptop|Business|Sicherheits|Wickel|Schul|Kinder|Aufbewahrungs|Outdoor|Canvas|Leder|Kamera|Wander|Bergsteiger|Trekking|Fitness|Yoga|Bade|Kurier|Brust|Hüft|Bauch|Gürtel|Picknick|Thermo|Angel|Geschäfts|Laptop|Notebook|Lauf|Kleinhand|Herren|Damen|Männer|Travel|Gepäck)?(?:rucksack|tasche|tote|beutel|backpack|bag)|Rucksack|Tasche(?! für (?:das|die|den|dein))|Backpack|Bag|Tote|Beutel|Clutch|Reisegepäck|Handgepäck|Umhängetäschli|Reisetäschchen|Umhängetäschchen)'
MUELL=re.compile(r'[Gg]eschlechtsneutral|Freischnitt|Einzelhals|Halsband|wie abgebildet|[Ee]uropäisch.{0,5}amerikanisch|Marco Laiden|Das Produkt ist ein|Motorradrucksack$|Cross.?Border|Einreiss|Quadratdesign|Produktkategorie|Zertifikat|Sandwich|laminiert|Innenstruktur|Dunkel-|Cross-Shoulder|Autonaht|[Ee]inzelner? (?:Träger|Schultergurt|Trageriemen|Tragriemen|Griff)|horizontal|Horizontal|quadratisch|[Ww]eicher? Griff|Trageriemenwurzel|Stitching|Anzahl der|Tragelast|[Rr]eduziert das Gewicht|[Gg]ewichtsreduz|vergrösserbar|Kreuzform|Gewichtsentlast|^\s*(?:Ja|Nein)\s*$|Erweiterbar|erweiterbar|Lastenreduktion|Volumen erweitern|Reduzierung|Transportschutz|Lastreduz|Stossfest und erweit')
def gen(neu,g,art):
    A={'m':{'nom':'der','acc':'den','dat':'dem','gen':'des','en':'ein','ea':'einen','ed':'einem','eg':'eines','dn':'dieser','da':'diesen'},'f':{'nom':'die','acc':'die','dat':'der','gen':'der','en':'eine','ea':'eine','ed':'einer','eg':'einer','dn':'diese','da':'diese'},'n':{'nom':'das','acc':'das','dat':'dem','gen':'des','en':'ein','ea':'ein','ed':'einem','eg':'eines','dn':'dieses','da':'dieses'}}
    w=neu
    if art in('gen','eg') and g in 'mn':w=neu+('' if neu.endswith('s') else 's')
    return A[g][art]+' '+w
KON={'im':('in','dat'),'am':('an','dat'),'vom':('von','dat'),'zum':('zu','dat'),'beim':('bei','dat'),'ins':('in','acc')}
ZUS={('m',):{'in dem':'im','an dem':'am','von dem':'vom','zu dem':'zum','bei dem':'beim'},('n',):{'in dem':'im','an dem':'am','von dem':'vom','zu dem':'zum','bei dem':'beim','in das':'ins'},('f',):{'zu der':'zur'}}
AR={'der':None,'die':'nom','das':'nom','den':'acc','dem':'dat','des':'gen','ein':'en','eine':'en','einen':'ea','einem':'ed','einer':'ed','eines':'eg','dieser':'dn','diese':'dn','dieses':'dn','diesen':'da'}
def wort(s,neu,g):
    def f(m):
        if re.search(r'(?:oder|und|, )\s?$',s[:m.start()]) and not m[1]:return m[0]
        a,adj,w=m[1],m[2] or '',m[3]
        if re.match(r'(?:Handy|ID|Innen|Aussen|Seiten|Front|Karten|Netz|Flaschen|Ausweis)[-‑]',w) or re.search(r'(?:oder|und|,|dreidimensional\w*|für die)\s*$',s[:m.start()]+(a+' ' if a and 0 else ''),re.I) or 'reidimensional' in adj:return m[0]
        if neu.lower() in w.lower() and g in('m','f') and w[-3:].lower()==neu[-3:].lower():return m[0]
        if not a:
            return (adj+neu) if not adj else m[0].replace(w,neu) if g=='f' and re.search(r'e $',adj) else re.sub(r'(e|er|es) $',{'m':'er ','f':'e ','n':'es '}[g],adj)+neu
        k=a.lower();gross=a[0].isupper();vor=''
        if k in KON:vor,art=KON[k]
        elif k=='zur':vor,art='zu','dat'
        elif k=='der':art='nom' if re.search(r'(rucksack|backpack|beutel)$',w,re.I) else 'dat' if re.search(r'\b(in|an|mit|von|aus|zu|bei|auf|unter)\s$',s[:m.start()]) else 'gen'
        else:art=AR[k]
        if adj and art in('nom','acc','dat','gen','dn','da'):
            ad=re.sub(r'(e[nrsm]?) (?=[a-zäöü]|$)',('e ' if art in('nom','dn') or (art in('acc','da') and g!='m') else 'en '),adj)
        elif adj:ad=re.sub(r'(e[nrsm]?) (?=[a-zäöü]|$)',{'en':{'m':'er ','f':'e ','n':'es '},'ea':{'m':'en ','f':'e ','n':'es '}}.get(art,{}).get(g,'en '),adj)
        else:ad=''
        t=gen(neu,g,art);x=t.split(' ',1);t=x[0]+' '+ad+x[1]
        if vor:t=vor+' '+t
        for q,r in ZUS[(g,)].items():
            if t.startswith(q+' '):t=r+t[len(q):]
        return t[0].upper()+t[1:] if gross else t
    s=re.sub(r'(?:\b(Der|Die|Das|Den|Dem|Des|Ein|Eine|Einen|Einem|Einer|Eines|Dieser|Diese|Dieses|Diesen|Im|Am|Vom|Zum|Zur|Beim|Ins|der|die|das|den|dem|des|ein|eine|einen|einem|einer|eines|dieser|diese|dieses|diesen|im|am|vom|zum|zur|beim|ins)\s)?((?:(?!inklusive|oder|und|eine|keine|diese|meine)[a-zäöü]+e[nrsm]?\s){0,3})('+ALT+r')\b(?!-)',f,s)
    return s
def fakten(old,rest):
    L=[];t=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',old)));r=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',rest)))
    m=re.search(r'(\d{2,3})\s?(?:bis|–|-|‑)\s?(\d{2,3})\s?(?:Liter|Litern|L|l)\b',t)
    if m and not re.search(r'\d\s?(?:Liter|L|l)\b',r):L.append(f'Volumen: {m[1]}–{m[2]} Liter')
    if not L:
        m=re.search(r'\b(\d{1,3})\s?(?:Liter|Litern|L)\b',t)
        if m and not re.search(r'\d\s?(?:Liter|L|l)\b',r):L.append(f'Volumen: {m[1]} Liter')
    m=re.search(r'(\d{1,3}(?:[.,]\d)?)\s?(?:cm)?\s?[x×*]\s?(\d{1,3}(?:[.,]\d)?)\s?(?:cm)?(?:\s?[x×*]\s?(\d{1,3}(?:[.,]\d)?))?\s?cm',t)
    if m and not re.search(r'\d\s?(?:cm)?\s?[x×*]\s?\d',r):L.append('Masse: ca. '+' × '.join(x.replace('.',',') for x in m.groups() if x)+' cm')
    m=re.search(r'\b(Rindsleder|Rindleder|PU-Leder|Kunstleder|Oxford(?:-Stoff|-Gewebe)?|Nylon|Polyester|Canvas|Segeltuch|Baumwolle)\b',t)
    if m and not re.search(r'Rind(?:s)?leder|PU-?Leder|Kunstleder|Oxford|Nylon|Polyester|Canvas|Segeltuch|Baumwoll|Leder',r):L.append('Material: '+m[1].replace('Rindleder','Rindsleder'))
    return L
J=[];C=[];roh=[]
for z in open(TX,encoding='utf8'):
    z=z.rstrip('\n')
    if not z:continue
    i,co,ti,*ex=z.split('|');h=P[int(i)][0];p=M.get(h)
    if not p or p['status']!='ACTIVE':print('nicht aktiv',i,h);continue
    v=next((int(e[1:]) for e in ex if re.fullmatch(r'v\d+',e)),None)
    if v is not None and v>=len(p['media']['nodes']):print('BILD',i);v=None
    j={'i':f'{PR}{i}','h':h,'id':p['id'],'alt':p['title']}
    if v is not None:j['vorn']=v
    if co=='-':J.append(j);continue
    kat,ag,tH,tD,nw,g,S=K[co];j['t']=ti
    alle=[t for t in p['tags']];st=[t[5:] for t in alle if t.startswith('sort-')]
    hat=lambda s:any(t.startswith(s+'-') for t in st)
    H,D=('Herren' in ti or 'Rasierer' in ti),('Damen' in ti)
    if not H and not D:H,D=hat('herren'),hat('damen')
    if not H and not D:H=D=True
    if co=='br' and not D:H=True
    if ag is not None:
        neu=list(ag)+(['herren-'+tH] if H and tH else [])+(['damen-'+tD] if D and tD else [])
        led=re.search(r'\bLeder|Rindsleder',ti) and 'Lederoptik' not in ti;tex=re.search(r'Nylon|Canvas|Oxford|Segeltuch',ti)
        for s in (['herren'] if H else [])+(['damen'] if D else []):
            if co=='um':neu+=[s+'-umhaengetaschen-leder'] if led else [s+'-umhaengetaschen-nylon-canvas'] if tex else []
            if co=='ge':neu+=([s+'-geldboersen-leder'] if led else [])+([s+'-geldboersen-kurz'] if 'Kurz' in ti or 'Klein' in ti else [])+(['damen-geldboersen-langborsen'] if 'Lang' in ti and s=='damen' else [])
        f=[x for x in neu if x not in BE]
        if f:print('TAG UNBEKANNT',i,f)
        neu=[x for x in neu if x in BE]
        ruck=K[co][4]=='Rucksack'
        weg=lambda t:re.match(r'(aktentaschen|handtaschen-umhaengetaschen|portemonnaies|kartenhalter|kulturbeutel|laptop-taschen-huellen|(damen|herren)-(umhaengetaschen|handtaschen|reisetaschen|weitere-taschen|aktentaschen|brusttaschen|geldboersen|kartenetuis|clutches|shopper))',t) or (not ruck and co!='kr' and re.match(r'(rucksaecke|laptop-|canvas-|leder-(?!echt)|leder-echt|wd-|wander-|freizeit-|usb-|takt|schul-|schule|reise-|wasserdichte-rucksaecke|rucksaecke-)',t)) or (co in('ge','ka','um','ha','br','hu','bt','hy','ko','ku') and t in('sub-reise',))
        tm=['sort-'+t for t in st if weg(t) and t not in neu];tp=['sort-'+t for t in neu if t not in st]+['titel-geprueft-2712']
        tm+=[t for t in alle if re.match(r'^(such|kat|kategorie)-',t)]
        j['tplus'],j['tminus']=tp,tm;j['kat']='gid://shopify/TaxonomyCategory/'+kat
        if co=='deko':j['typ']='Wohnen & Deko'
    else:j['tplus'],j['tminus']=['titel-geprueft-2712'],[]
    # Text
    d=T.get(p['id'])
    if not d:print('OHNE TEXT',i);continue
    satz=next((x for k,x in X.items() if ti.startswith(k)),None) or S[int(hashlib.md5(h.encode()).hexdigest(),16)%len(S)]
    kopf='<!-- ls-var-v1 -->' if d.startswith('<!-- ls-var-v1 -->') else '';r=d[len(kopf):]
    m=re.match(r'\s*<p>([\s\S]*?)</p>',r);alt1=m[1] if m else '';r=r[m.end():] if m else r
    zeilen=[]
    def li(m):
        t=m[1];q=html.unescape(re.sub(r'<[^>]+>','',t)).strip()
        if MUELL.search(q) or len(q)<3:return ''
        if nw:
            n=wort(t,nw,g)
            if g=='f' and nw!='Tasche' or True:
                n=re.sub(r'^(\s*)Er (?=[a-zäöü])',lambda y:y[1]+{'f':'Sie ','n':'Es ','m':'Er '}[g],n) if not re.search(r'(Tasche|Clutch)',alt1) or g!='f' else n
            if n!=t:C.append((i,q,html.unescape(re.sub(r'<[^>]+>','',n)).strip()))
            t=n
        zeilen.append(re.sub(r'<[^>]+>','',t).strip());return f'<li>{t}</li>'
    r=re.sub(r'<li>([\s\S]*?)</li>\s*',li,r)
    def absatz(m):
        t=m[1].replace('Business Casual ','').replace('Casual ','');q=html.unescape(re.sub(r'<[^>]+>','',t)).strip()
        if re.match(r'(Kategorie:|Lieferung|30 Tage|Versand)',q):return '' if q.startswith('Kategorie:') else m[0]
        if '<' in t:return m[0]
        S2=[x for x in re.split(r'(?<=[.!?])\s+(?=[A-ZÄÖÜ])',t.strip()) if not MUELL.search(html.unescape(x))]
        if nw:
            v=' '.join(S2);n=wort(v,nw,g)
            if n!=v:
                fem=bool(re.search(r'(?:[Tt]asche|Clutch)\b',v));mas=bool(re.search(r'(?:[Rr]ucksack|[Bb]eutel|[Bb]ackpack)\b',v))
                if g=='f' and not fem or g!='f' and fem or g=='n':
                    VB=r'(?=(?:ist|bietet|verfügt|hat|besteht|eignet|misst|wiegt|lässt|schliesst|passt|kann|wird|überzeugt|besitzt|fasst|kommt)\b)'
                    n=re.sub(r'(^|[.!?]\s)(?:Sie|Er|Es) '+VB,lambda y:y[1]+{'f':'Sie ','m':'Er ','n':'Es '}[g],n)
                    n=re.sub(r'^(Dank|Mit) (?:ihr|sein)(?=e[nrsm]?\b|\b)',lambda y:y[1]+' '+{'f':'ihr','m':'sein','n':'sein'}[g],n)
                    falsch=r'\b(?:ihre?[nrms]?|sie|eine[r]? \w+e[n]? Begleiterin)\b' if g!='f' else r'\b(?:sein(?:e[nrsm]?)?|ihn|ihm|er|es sich)\b'
                    n=' '.join(y for y in re.split(r'(?<=[.!?])\s+(?=[A-ZÄÖÜ])',n) if not re.search(falsch,y))
            if n!=v:C.append((i,'P '+html.unescape(v),'P '+html.unescape(n)))
            t=n
        else:t=' '.join(S2)
        return f'<p>{t}</p>' if t.strip() else ''
    r=re.sub(r'<p>([\s\S]*?)</p>',absatz,r)
    F=fakten(alt1,r)
    if F:
        q=re.search(r'(?:zeichnet (?:es|sie|ihn) aus|Deine Vorteile|Auf einen Blick)</h[34]>(?:</h3>)?\s*<ul>',r)
        if q:r=r[:q.end()]+''.join(f'<li>{x}</li>' for x in F)+r[q.end():]
        elif '<ul>' in r:r=r.replace('<ul>','<ul>'+''.join(f'<li>{x}</li>' for x in F),1)
        else:r='<ul>'+''.join(f'<li>{x}</li>' for x in F)+'</ul>'+r
    r=re.sub(r'<h3>(?:<h3>)?[^<]*</h3>(?:</h3>)?\s*<ul>\s*</ul>','',r);r=re.sub(r'<ul>\s*</ul>','',r);r=re.sub(r'<h3>(?:Das zeichnet (?:es|sie|ihn) aus|<h3>Deine Vorteile</h3>|Deine Vorteile)</h3>','<h4>Auf einen Blick</h4>',r)
    for e in ex:
        if e.startswith('w='):
            on,rest=e[2:].split(':',1);j.setdefault('w',{})[on]=dict(x.split('=') for x in rest.split(','))
        if e.startswith('t='):j['tplus']=j['tplus']+[e[2:]]
    j['html']=kopf+f'<p>{satz}</p>'+r;j['satz']=satz;J.append(j)
json.dump(J,open(JO,'w'),ensure_ascii=False);json.dump(C,open('tasch_c.json','w'),ensure_ascii=False);print(len(J),'Auftrag;',len(C),'Zeilen mit neuem Wort')
