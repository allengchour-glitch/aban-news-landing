import json,re,collections
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/'
A={p['h']:p for p in json.load(open(B+'farbgr_voll.json'))}
J=[]
def hh(t):
    k=[h for h in A if h.endswith(t)];assert len(k)==1,(t,k);return k[0]
LET=['XXS','XS','S','M','L','XL','XXL','2XL','XXXL','3XL','XXXXL','4XL','5XL','6XL']
def key(s):
    m=re.search(r'(\d+(?:,\d+)?)',s);n=float(m[1].replace(',','.')) if m else 0
    if s.startswith('Beast'):
        a,b=re.findall(r'(\dXL|XL|[SML])\b',s)[:2];return(7,LET.index(a),LET.index(b),s)
    if 'Krabbel' in s:return(0,n,0,s)
    if 'Monat' in s:return(1,n,0,s)
    if 'Jahr' in s:return(2,n,0,s)
    w=re.match(r'^(X{0,4}[SL]|\d?XL|M)\b',s)
    if w and w[1] in LET:return(5,LET.index(w[1]),0,s)
    if m:return(3,n,1 if 'Damen' in s else 0,s)
    return(8,0,0,s)
def setz(t,f,opt=None,sperr=(),titel=None,ord0=None,sort=True):
    h=hh(t);p=A[h];N=[o['name'] for o in p['options']];V=[];C=collections.OrderedDict()
    for v in p['variants']['nodes']:
        o=[x['value'] for x in v['selectedOptions']];n=f(o[0],o[1],v['sku'],o[2:] ) or (o[0],o[1]);n=[n[0].strip(),n[1].strip()]
        V.append([v['id'],n[0],n[1],o[0],o[1],v['sku']])
    D=collections.Counter((a,b) for _,a,b,*_ in V);dop=[k for k,c in D.items() if c>1]
    if dop:print('DOPPELT',h,dop[:6])
    a0=list(collections.OrderedDict((a,1) for _,a,*_ in V));a1=list(collections.OrderedDict((b,1) for _,_,b,*_ in V))
    if ord0:a0.sort(key=lambda x:(ord0.index(x) if x in ord0 else 99))
    if sort:a1.sort(key=key)
    J.append({'h':h,'opt':opt or N[:2],'altopt':N,'v':V,'ord':[a0,a1],'sperr':[v[5] for v in V if any(s in v[5] for s in sperr)],'t':titel,'neu':sum(1 for v in V if (v[1],v[2])!=(v[3],v[4]))})
R=re.compile(r'(?i)^(.*?)\s*[-,·]?\s*(?:Damen(?:grösse)?\s*)?(?:Grösse|Gr\.)?\s*(\d{2}(?:/\d{2})?)(?:\s*cm)?$')
def zahl(M={},fmt='{}',dam=False,lo=0,hi=99):
    def f(a,b,s,r):
        m=re.match(r'(?i)^(.*?)\s*[-,·]?\s*(Erwachsene |Herren |Damen(?:grösse)?)?\s*(?:Grösse|Gr\.)?\s*(\d{2}(?:/\d{2})?)M?(?: cm)?(?: Massgeschneidert)?$',a)
        if not m or not lo<=int(m[3][:2])<=hi:return (M.get(a,a),b)
        k=m[1].strip(' -,·') ;return (M.get(k,k),fmt.format(m[3])+(' Damen' if dam and 'Damen' in (m[2] or '') and int(m[3])>=dam else ''))
    return f
# ---- einfache Fälle
setz('outdoor-aktivitaten-238976',lambda a,b,s,r:('Grau, Modell 2','47') if a=='Grau-Gr. 47' else zahl({'2303 '+c:c for c in('Schwarz','Weiss','Weinrot','Grau','Blau')})(a,b,s,r))
setz('einfarbigem-mesh-510976',zahl(fmt='Gr. {}'))
setz('casual-schuhe-198016',zahl({'Schwarz-Pink':'Schwarzpink'},dam=39))
setz('sandalen-mit-pailletten-676480',zahl(fmt='Gr. {}'))
setz('leichte-schutzschuhe-fur-manner-c92b1b',zahl({'Breathable':'Schwarz, Sommermodell','Ganzjahresmodell':'Schwarz, Ganzjahresmodell','Grün':'Camouflage'}))
setz('stich-be50e1',zahl({'Grün C':'Braun/Schwarz, hoher Schaft'}))
setz('herbst-winter-909952',zahl({'Pink mit Fleecefutter':'Pink'},fmt='Gr. {}'))
setz('rindsleder-606500',zahl({'Aprikose / Grau':'Aprikose/Grau','Aprikosegrau':'Aprikose/Grau','Aprikose / Kaffee':'Aprikose/Kaffeebraun','Aprikosekaffeebraun':'Aprikose/Kaffeebraun','Aprikose / Khaki':'Aprikose/Khaki','Aprikose-Khaki':'Aprikose/Khaki'}))
setz('funf-finger-design-7c4bfd',zahl({'26 Schwarz':'Schwarz, Modell 2','Meirot':'Pink'}))
setz('schnurung-729728',zahl(dam=38))
setz('pumps-mit-spitzen-610000',zahl())
setz('karomuster-602600',zahl())
setz('runder-kappe-3d8387',lambda a,b,s,r:{'Grau 2':('Grau, Modell 2',b),'Rot 2':('Rot, Modell 2',b)}.get(a) or zahl()(a,b,s,r))
setz('klassische-sneaker-627800',zahl(dam=39))
setz('plateausohle-und-schnurung-417280',zahl(dam=39))
setz('blockabsatz-389248',zahl({'Rosa':'Pink'}))
setz('fleece-einlage-617800',zahl({'Schwarz 2':'Schwarz, Modell 2'}))
setz('leder-pu-mix-468e80',zahl({'Weiss x Schwarz':'Weiss/Schwarz'}))
setz('sneaker-fur-damen-c88edd',zahl())
setz('stiefel-fur-ki-404992',zahl(fmt='Gr. {}'))
setz('schuhe-fur-herren-729792',zahl(dam=38))
setz('winterstiefel-5d119c',zahl({'Silber-Pink':'Silberpink'}))
setz('wassersportschuh-831040',zahl())
setz('atmungsaktivem-mesh-614700',zahl())
setz('tanzschuhe-fur-herren-626500',zahl({'Schwarze Pelzsohle':'Schwarz, Rauledersohle'}))
setz('pull-back-48-204992',zahl({'Schwarz-Leuchtendes Orange':'Schwarz/Orange','Weiss, Gletscher Orchidee':'Weiss/Blau/Orange'}))
setz('sandalen-296065',lambda a,b,s,r:(a.replace('-338',''),'38') if '-338' in a else None)
setz('schuhe-sandalen-mit-farbenfrohe-977600',zahl())
setz('madchen-rollschuhe-717696',zahl({'Rosa':'Pink','02.Pink':'Pink, zwei Klettbänder','02. Blau':'Blau, zwei Klettbänder','Schwarz':'Schwarz, zwei Klettbänder'}),titel='Leuchtschuhe mit Rollen für Kinder, Gr. 28 bis 40')
setz('flyknit-atmungsaktiv-759040',lambda a,b,s,r:None) if 0 else None
# ---- cm / Monate
setz('baumwollgaze-fur-kin-827968',lambda a,b,s,r:(lambda m:({'Beige-Gelb':'Beige','Beigegelb':'Beige','Nude pink':'Altrosa','Hautrosa':'Altrosa','Rosa':'Hellrosa','Pink':'Hellrosa','Pink-Beige-Gelb':'Hellgelb','Weiss':'Weiss mit Pandas'}[(m[1] if m else a).strip(' -,')],(m[2]+' cm (Kinder)') if m else b))(re.match(r'^(.*?)[-, ]+(\d{3}) cm$',a)),titel='Pyjama-Set aus Baumwollgaze für Kinder und Erwachsene')
setz('babys-836736',lambda a,b,s,r:(a.split('-')[0],(re.search(r'(\d+) cm',a)[1] if 'cm' in a else b)+' cm'))
setz('kleinkinder-156352',lambda a,b,s,r:(a.split('-')[0],(re.search(r'(\d+) cm',a)[1] if 'cm' in a else b)+' cm'))
setz('babys-8f471b',lambda a,b,s,r:(a.replace(' 100',''),'100') if 'Wolle 100' in a else None)
setz('hasenohren-bfdf10',lambda a,b,s,r:('Lila','90 cm') if a=='Lila-90M' else None)
setz('einfarbig-315072',lambda a,b,s,r:(lambda m:(m[1],f'{m[2]}–{m[3]} Monate') if m else None)(re.match(r'^(.*?)-(\d+)\s*X\s*(\d+) m$',a)))
setz('kinderanzug-94f08c',lambda a,b,s,r:(lambda m:({'01 Orange':'Orange, Modell 1','02 Orange':'Orange, Modell 2'}.get(m[1],m[1]),m[2]+' cm') if m else ('Grau','Nr. '+b))(re.match(r'^(.*?)-(\d+) cm$',a)))
setz('baumwolle-f8861e',lambda a,b,s,r:({'69':'Monster','67':'Fuchs','82':'Hund'}[re.search(r'(\d+)Style',s)[1]],re.search(r'Style-(\d+)',s)[1]+' Monate'),opt=['Motiv','Grösse'],titel='Kurzarm-Body für Babys aus Baumwolle, mit Tiermotiv')
setz('66-100-cm-034304',lambda a,b,s,r:('Motiv '+(a.split('Motiv ')[1] if 'Motiv' in a else {'Einheitsgrösse':'F'}.get(b,b)),a.split(',')[0]),opt=['Motiv','Grösse'])
setz('strampler-aus-baumwolle-753856',lambda a,b,s,r:('Motiv '+(a.split('Motiv ')[1] if 'Motiv' in a else b),a.split(',')[0]),opt=['Motiv','Grösse'])
setz('lederimitat-842752',lambda a,b,s,r:(a.split(',')[0].split('-')[0].split(' –')[0].strip(),'Gr. '+(re.search(r'(?:-|, )(2\d)\b',a)[1] if re.search(r'(?:-|, )(2\d)\b',a) else b[4:])+' ('+(lambda x:(x[:2]+',5') if len(x)==3 else x)(re.search(r'(\d+) cm',a)[1])+' cm)'))
setz('sohle-antiruts-529280',lambda a,b,s,r:(re.split(r'[-,]',a)[0],b+' ('+re.search(r'([\d.]+) ?cm',a)[1].replace('.',',')+' cm)'))
setz('kinder-3725df',lambda a,b,s,r:(re.split(r'[-,]',a)[0],'bis 11 cm') if re.search('11 ?cm',a) else None)
setz('sofabezuge-611600',lambda a,b,s,r:(lambda m:({'Coffee':'Kaffeebraun'}.get(m[1],m[1]),f'{m[2]}x{m[3]}cm') if m else ({'Coffee':'Kaffeebraun','Rice':'Cremeweiss'}.get(a,a),b))(re.match(r'^(.*?)-(\d+)x (\d+)cm$',a)))
# ---- Absatzhöhe
setz('stiletto-sandalen-631300',lambda a,b,s,r:(re.search(r'-(\d{2})',a)[1],(re.search(r'-(\d+) ?cm',a)[1] if 'cm' in a else '10')+' cm Absatz'),opt=['Grösse','Absatz'])
setz('hohem-absatz-603800',lambda a,b,s,r:(re.search(r'-(\d{2})',a)[1],(re.search(r'-(\d+) ?cm',a)[1] if 'cm' in a else '10')+' cm Absatz'),opt=['Grösse','Absatz'])
# ---- Familie
P=['Mama','Papa','Erwachsene','Kind','Baby','Hund']
def fam(a,b,s,r):
    m=re.match(r'^(Mama|Papa|Baby|Kind|Hund) (.+)$',a)
    if not m:return (a,b)
    w,x=m[1],m[2]
    if w=='Baby' and x=='14':w='Kind'
    if w in('Kind',):x+=' Jahre'
    if w=='Baby':x+=' Monate'
    return (w,x)
setz('gestreift-600900',fam,opt=['Für','Grösse'],ord0=P)
setz('ganze-familie-600300',fam,opt=['Für','Grösse'],ord0=P)
setz('augen-print-608900',fam,opt=['Für','Grösse'],ord0=P)
def hut(a,b,s,r):
    x=a.split(', ')[1] if ', ' in a else ''
    if not x:return('Papa',b)
    g=re.search(r'\b(\dXL|XL|[SML])\b',x)
    if re.search('Mutter|Mama',x):return('Mama',g[1])
    if 'Vater' in x:return('Papa',g[1])
    if 'Kinder' in x:return('Kind',x.split()[-1]+' Jahre')
    if 'Baby' in x:return('Baby',x.split()[-1]+' Monate')
    return('Hund',g[1])
setz('ganze-familie-618800',hut,opt=['Für','Grösse'],ord0=P)
def home(a,b,s,r):
    d='Ohne Aufdruck' if 'Design 2' in a else 'Mit Aufdruck';x=a.replace('Design 2 · ','')
    if x in('Design 1','Design 2'):return(d+' · Papa',b)
    if x=='Mama':return(d+' · Mama','2XL')
    if x=='Kind':return(d+' · Kind','2 Jahre')
    if x=='Kinder':return(d+' · Kind','10–11 Jahre')
    if x=='Strampler':return(d+' · Baby','3 Monate')
    m=re.match(r'^(Mama|Kinder|Kind|Strampler|Hund) (.+)$',x);w={'Kinder':'Kind','Strampler':'Baby'}.get(m[1],m[1]);g=m[2]
    if w=='Kind':g=g.replace(' J',' Jahre')
    if w=='Baby':g=g.replace(' M',' Monate')
    return(d+' · '+w,g)
setz('ganze-familie-615600',home,opt=['Ausführung','Grösse'],ord0=[d+' · '+x for d in('Mit Aufdruck','Ohne Aufdruck') for x in P])
def hood(a,b,s,r):
    t='Hoodie dunkelrot' if 'Dunkelrot' in a else 'Hose hellgrau' if 'Hellgrau' in a else 'Hose schwarz'
    m=re.search(r'(?:Krabbel|Kletter)anzug (\d+)',a)
    if m:return('Krabbelanzug dunkelrot',m[1]+' cm (Baby)')
    m=re.search(r', (\d+) cm',a);return(t,m[1]+' cm (Kind)') if m else (t,b)
setz('ganze-familie-619500',hood,opt=['Teil','Grösse'])
def kuer(a,b,s,r):
    m=re.search(r'Onesie (\d+)',a)
    if m:return('Baby (Strampler)',m[1]+' cm')
    m=re.search(r'Kinder (\d+)',a)
    if m:return('Kind',m[1]+' cm')
    return('Erwachsene','XXXXL' if 'XXXXL' in a else b)
setz('eltern-kind-628500',kuer,opt=['Für','Grösse'],ord0=P+['Baby (Strampler)'])
setz('eltern-kind-629000',lambda a,b,s,r:(lambda m:('Weinberg, Kinder',m[1]+' cm') if m else ({'Vineyard Erwachsene':'Weinberg, Erwachsene','Muwa Manor Erwachsene':'Kürbisgarten, Erwachsene'}.get(a,a),b))(re.search(r'Kind · (\d+) cm',a)))
setz('kleidung-5f5672',lambda a,b,s,r:('Mama',b) if a=='M Ama' else ('Baby',re.search(r'(\d+)m',a)[1]+' Monate'),opt=['Für','Grösse'])
# ---- einzelne
F={'MM1':'Weiss','MM2':'Hellblau','MM5':'Rot','MM3':'Dunkelblau meliert','MM8':'Beige'}
setz('kragen-607400',lambda a,b,s,r:(F[a.split('-')[0]],a.split('-')[1]+f' ({b})' if '-' in a else b))
def beast(a,b,s,r):
    if a=='Schwarz 2':return('Einzeln: Beast',b)
    if a=='Schwarz 3':return('Einzeln: Beauty',b)
    m=re.match(r'^Set \d(?:-(.+))?$',a);return('Set für zwei',f'Beast {m[1] or b} + Beauty {b}')
setz('fur-paare-623700',beast,opt=['Ausführung','Grösse'],ord0=['Set für zwei','Einzeln: Beast','Einzeln: Beauty'],titel='Partner-Hoodies «Beast» und «Beauty», einzeln oder im Set')
def outfit(a,b,s,r):
    m=re.match(r'^(Set 1|Aprikose)-(\w+) (\d+)$',a)
    return ({'Set 1':'Outfit 1 mit Hose und Schuhen','Aprikose':'Outfit 2 mit Hose und Schuhen'}[m[1]],f'{m[2]}, Schuhe {m[3]}') if m else None
setz('fur-herren-612000',outfit)
U=['Hellgelb','Rosa','Kaffeebraun','Cremeweiss','Himbeerrot','Violett','Hellgrau','Schwarz'];U2=['Hellgrau','Grau','Kaffeebraun','Cremeweiss','Rosa','Hellgelb','Blau','Olivgrün','Schwarz','Blaugrau'];U3=['Hellgrau','Grau','Kaffeebraun','Cremeweiss','Rosa','Hellgelb','Rauchblau','Olivgrün','Schwarz','Blaugrau']
UN=['Schnitt 1 · '+x for x in U]+['Schnitt 2 · '+x for x in U2]+['Schnitt 3 · '+x for x in U3]
IX={v['sku']:k for k,v in enumerate(A[hh('taillenbetonung-634900')]['variants']['nodes'])}
setz('taillenbetonung-634900',lambda a,b,s,r:(UN[IX[s]//2],'Einheitsgrösse' if 'Einheitsgr' in a else 'XL'),opt=['Farbe','Grösse'])
setz('retro-stiefel-fur-herren-647400',lambda a,b,s,r:(a.replace(' mit Fleecefutter',' gefüttert')[:-2]+(', hoher Schaft' if a.endswith(' S') else ', halbhoch'),b))
setz('aus-baumwolle-6a573c',lambda a,b,s,r:('Dinosaurier','L') if s.endswith('YE03624-L') else ({'Sailboat':'Segelboot','Star':'Stern','Cactus':'Kaktus','Carrot':'Karotte','Deer':'Hirsch'}.get(a[:-2],a[:-2]),a[-1]),opt=['Motiv','Grösse'])
setz('american-style-619800',lambda a,b,s,r:('Weiss',f"{b} (Etikett {'4XL' if a.endswith('4X') else a.split(', ')[1]})"))
setz('rautenmuster-990914',lambda a,b,s,r:('Wie abgebildet',{'1AZ':'0XL','2BY':'1XL','4DW':'3XL','5EV':'4XL','6FU':'5XL'}[s[-3:]]),sort=False)
setz('kordelzug-grau-605700',lambda a,b,s,r:('Grau','L') if a=='Grau-0XL/L' else None)
setz('xs-xxl-435520',lambda a,b,s,r:{'Barett Einheitsgrösse':('Mütze','Einheitsgrösse'),'Rot-grün gestreifter Pullover':('Pullover rot-grün',b)}.get(a),titel='Weihnachts-Strickpullover für Hunde, rot-grün, XS bis 2XL')
setz('mikrofaser-lede-324544',lambda a,b,s,r:('Weiss-Pink','38') if '38 Innen' in a else None)
setz('tarnmuster-222208',lambda a,b,s,r:('Camouflage '+{'Blaues':'Blau','Rosa':'Rosa','Gelbes':'Gelb','Graues':'Grau'}[a.split()[0]]+', 4-teilig',b))
setz('grosse-grossen-637900',lambda a,b,s,r:(a.split('-')[0],'Einheitsgrösse') if '-Einheits' in a else None)
setz('gurtelsystem-aus-baumwolle-401280',lambda a,b,s,r:(a,'Motiv '+b),opt=['Grösse','Motiv'])
setz('pu-leder-f1e5ff',lambda a,b,s,r:(a.split('-')[0]+', Mehrfachgrösse',re.sub(r'^\w+-(\d\d).*(\d\d)$',r'\1–\2',a)) if re.search(r'-\d\d \d\d',a) else None,sperr=['26 27','31 32'])
setz('bogenknopf-895168',lambda a,b,s,r:('Pink' if a.startswith('Rosa') else 'Silber',re.search(r'(\d\d/\d\d)',a)[1].replace('/','–')) if '/' in a else None,sperr=['16PK','17QJ','18RI','34HS','35IR','36JQ'])
json.dump(J,open(B+'optneu_job.json','w'),ensure_ascii=False)
print(len(J),sum(j['neu'] for j in J))
for j in J:
    D=collections.OrderedDict()
    for v in j['v']:D.setdefault(v[1],[]).append(v[2])
    print('##',j['h'][-38:],j['opt'],j['neu'],'/',len(j['v']),'|',' ¦ '.join(a+'='+','.join(sorted(D[a],key=key)) for a in j['ord'][0])[:430])
