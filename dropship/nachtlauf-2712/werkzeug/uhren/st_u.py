import json,re
I=json.load(open('hl/sw_i.json'));N={x[0]:i for i,x in enumerate(I)};O=[];G={}
F={}
for l in open('hl/sw_uhr_cj.jsonl',encoding='utf8'):
    d=json.loads(l);F[N[d['h']]]=d
OP={}
H=json.load(open('hl/sw_h.json'));S=set(H[829:987])
for l in open('hl/aktopt.jsonl',encoding='utf8'):
    d=json.loads(l)
    if d.get('handle') in S:OP[N[d['handle']]]={o['name']:[v['name'] for v in o['optionValues']] for o in d['options'] if o['name']!='Title'}
def wasser(t,ov=None):
    if ov is not None:n=ov
    elif re.search(r'waterproof ?[:;] ?no\b',t,re.I):n=-1
    else:
        m=re.search(r'(?:waterproof|water resist\w*|water proof)[^.;]{0,45}?(\d+) ?(m\b|meters?|atm|bar)',t,re.I) or re.search(r'\bWR(\d+)(M)\b',t) or re.search(r'(\d+) ?(m|meters?|atm) (?:life )?(?:deep )?waterproof',t,re.I)
        n=0
        if m:
            n=int(m.group(1));n=n*10 if m.group(2).lower() in('atm','bar') else n
    if n==-1:return 'Nicht wasserdicht: vor dem Händewaschen ablegen'
    if n==0:return 'Der Hersteller nennt keinen Wert für den Wasserschutz: vor dem Duschen und Schwimmen ablegen'
    if n<=10:return 'Wasserschutz laut Hersteller 10 Meter: nur gegen Spritzer'
    if n<=30:return 'Wasserschutz laut Hersteller 30 Meter: spritzwassergeschützt, nicht zum Duschen oder Schwimmen'
    if n<=50:return 'Wasserschutz laut Hersteller 50 Meter: hält Regen und Händewaschen aus, zum Schwimmen lieber ablegen'
    return f'Wasserschutz laut Hersteller {n} Meter: hält Regen und Händewaschen aus, zum Tauchen nicht gedacht'
def mass(t):
    a=re.search(r'(?:dial diameter|case diameter|dial width|dial diameter[^0-9]{0,6})[^0-9]{0,20}(\d{2}(?:\.\d+)?) ?mm',t,re.I);b=re.search(r'(?:thickness)[^0-9]{0,26}(\d{1,2}(?:\.\d+)?) ?m',t,re.I)
    r=[]
    if a:r.append(f"Gehäuse {a.group(1).replace('.',',')} mm")
    if b and 5<float(b.group(1))<20:r.append(f"{b.group(1).replace('.',',')} mm dick")
    return ', '.join(r)
WERK={'q':'Quarzwerk mit Batterie','m':'Automatikwerk ohne Batterie: Es zieht sich beim Tragen auf','d':'Elektronisches Werk mit Batterie','x':''}
def u(i,t,g,extra='',w=None,werk=None,wa=None,ma=None,**k):
    d=F.get(i,{'t':'','n':''});tx=d['n']+' '+d['t'];Z=[]
    if extra:Z.append(extra)
    we=werk if werk is not None else WERK['m' if 'm' in g else 'd' if 'd' in g else 'q' if 'q' in g else 'x']
    if we:Z.append(we)
    m=ma if ma is not None else mass(tx)
    if m:Z.append(m)
    wx=wa if isinstance(wa,str) else wasser(tx,wa)
    if wx:Z.append(wx)
    x={'h':I[i][0],'t':t,'zus':'. '.join(Z),'ohne':'wasserschutz|wasserdicht'}
    if w:
        W={}
        for n,a in w.items():
            v=OP[i][n]
            if isinstance(a,list):assert len(a)==len(v),(i,n,len(a),len(v));a=dict(zip(v,a))
            nv=[a.get(z,z) for z in v];assert len(set(nv))==len(nv),(i,nv)
            for z in a:assert z in v,(i,z)
            W[n]={p:q for p,q in a.items() if p!=q}
        x['w']=W
    x.update(k);O.append((i,x));G[i]=g
def sl(i,n='Farbe'):return {v:v.replace(' / ','-') for v in OP[i][n] if ' / ' in v}
u(829,'Rechteckige Herrenuhr mit Tag und Datum, Stahlband','q','Mit Faltschliesse')
u(830,'Herren-Chronograph mit Lederband, fünf Farben','qs','Material des Bands laut Hersteller: Leder',{'Farbe':{v:v.replace('932, ','') for v in OP[830]['Farbe']}})
u(831,'Automatikuhr für Herren mit getrennten Anzeigen','m','Stunden, Minuten und Sekunden haben je eine eigene Anzeige, Lederband',{'Farbe':{'Gold-Weiss':'Roségold, Zifferblatt Weiss','Gold-Schwarz':'Roségold, Zifferblatt Schwarz','Silber-Weiss':'Silber, Zifferblatt Weiss','Silber-Schwarz':'Silber, Zifferblatt Schwarz','Schwarz-Schwarz':'Schwarz, Zifferblatt Schwarz'}})
u(832,'Skelett-Automatikuhr für Herren mit Sonne-Mond-Anzeige','m','Band laut Hersteller aus Leder, das Werk ist durch das Zifferblatt sichtbar',{'Modell':{'5':'Gold, Band braun','Braun Gold':'Roségold, Band rotbraun','Schwarz Gold':'Roségold, Band schwarz'}},ma='Gehäuse 42 mm, 15 mm dick')
u(833,'Automatikuhr für Herren mit offenem Räderwerk, Lederband','m','Römische Ziffern, das Werk ist bei der Sechs sichtbar',{'Farbe':{'Roségold / Schwarz':'Roségold, schwarzes Zifferblatt','Roségold / Weiss':'Roségold, weisses Zifferblatt'}})
u(834,'Skelett-Automatikuhr für Herren mit braunem Lederband','m','Das Werk ist durch das Zifferblatt sichtbar',{'Farbe':{'Weiss':'Zifferblatt Weiss','Schwarz':'Zifferblatt Schwarz'}})
A=['Gold','Gold','Gold','Gold','Gold','Gold']
u(835,'Herrenuhr mit Waffelmuster und Datum, 26 Farben','q','Stahlband mit Faltschliesse',{'Modell':['Gold, Hellblau','Gold, Weiss','Gold, Zifferblatt Gold','Gold, Grün','Gold, Schwarz','Gold, Dunkelblau','Schwarz, Schwarz mit roséfarbenen Zeigern','Schwarz, Schwarz','Schwarz, Grün','Schwarz, Weiss','Schwarz, Dunkelblau','Schwarz, Weiss mit roséfarbenen Zeigern','Schwarz, Hellblau','Silber, Schwarz mit roséfarbenen Zeigern','Silber, Weiss mit roséfarbenen Zeigern','Silber, Schwarz','Silber, Hellblau','Silber, Grün','Silber, Weiss','Silber, Dunkelblau','Silber-Gold, Zifferblatt Gold','Silber-Gold, Weiss','Silber-Gold, Dunkelblau','Silber-Gold, Schwarz','Silber-Gold, Grün','Silber-Gold, Hellblau']})
u(836,'Rechteckige Herrenuhr mit drei kleinen Anzeigen','q','Band in Lederoptik',{'Farbe':sl(836)},ma='')
u(837,'Herrenuhr mit Leuchtzeigern, Band in Lederoptik','q','Band aus Kunstleder mit Dornschliesse',{'Modell':['Silber, Zifferblatt Schwarz-Blau, Band Schwarz','Silber, Zifferblatt Schwarz-Blau, Band Braun','Silber, Zifferblatt Weiss, Band Schwarz','Silber, Zifferblatt Weiss, Band Braun','Schwarz, helle Zeiger, Band Schwarz','Schwarz, helle Zeiger, Band Braun','Schwarz, dunkle Zeiger, Band Schwarz','Schwarz, dunkle Zeiger, Band Braun','Schwarz, Zifferblatt Weiss, Band Schwarz','Schwarz, Zifferblatt Weiss, Band Braun','Roségold, Zifferblatt Schwarz, Band Schwarz','Roségold, Zifferblatt Weiss, Band Schwarz','Roségold, Zifferblatt Schwarz, Band Braun','Roségold, Zifferblatt Weiss, Band Braun']})
u(838,'Holzuhr für Herren mit Kalender und Holzband','qh','Gehäuse und Band aus Holz laut Hersteller')
u(839,'Dreieckige Herrenuhr mit sichtbarem Räderwerk','','Stahlband, auffällige Form',{'Modell':['Schwarz, Räder goldfarben','Schwarz, Räder silberfarben','Weiss, Räder silberfarben']})
u(840,'Flache Herrenuhr mit römischen Ziffern und Datum','q','Schmales Gehäuse mit Lederband',{'Farbe':{'Roségold, Schwarz, Band Schwarz':'Roségold, Zifferblatt Schwarz, Band Schwarz'}})
u(841,'Retro-Herrenuhr mit abgerundeter Form und Datum','q','Stahlband, vier Farben')
u(842,'Herrenuhr im Taucher-Look mit Drehring, fünf Farben','qs','Mit Drehring, keine geprüfte Taucheruhr',{'Farbe':sl(842)})
u(843,'Damenuhr mit Strass rundum, roségoldfarben, 32 mm','q','Mit Strasssteinen auf Gehäuse und Band')
u(844,'Achteckige Herrenuhr mit Tag und Datum, elf Farben','q','Mit Leuchtzeigern und Stahlband',{'Farbe':{'Goldfarben, blaues Zifferblatt':'Silber-Gold, blaues Zifferblatt','Goldfarben, weisses Zifferblatt':'Silber-Gold, weisses Zifferblatt','Goldfarben, schwarzes Zifferblatt':'Silber-Gold, schwarzes Zifferblatt','Goldfarben, grünes Zifferblatt':'Silber-Gold, grünes Zifferblatt','Goldfarbenes Gehäuse, Goldzifferblatt Modell':'Goldfarben, goldfarbenes Zifferblatt'}})
u(845,'Damenuhr mit Rose auf dem Zifferblatt, fünf Farben','q','Schmales Band in Lederoptik',{'Farbe':['Band Rosa, Gehäuse Silber','Band Grau, Gehäuse Roségold','Band Schwarz, Gehäuse Roségold','Band Rot, Zifferblatt Schwarz','Band Weiss, Gehäuse Gold']})
u(846,'Herrenuhr mit grosser 12 und 6, Stahlband, sechs Farben','q')
u(847,'Schmales Fitnessarmband mit Farbdisplay, fünf Farben','','Rund 43,5 × 20,5 × 11,5 mm. Messwerte sind Richtwerte, kein Medizingerät',wa='Vor dem Duschen und Schwimmen ablegen',ma='')
u(848,'Herrenuhr mit Farbverlauf und Gliederband','q','Mit Datum',{'Ausführung':['Schwarz, Zifferblatt Schwarz','Schwarz, Zifferblatt Rostbraun','Silber, Zifferblatt Silber','Silber, Zifferblatt Grün','Gold, Zifferblatt Schwarz','Gold, Zifferblatt Blau']})
u(849,'Herrenuhr mit römischen Ziffern, Datum und Stahlband','q','',{'Farbe':sl(849)})
u(850,'Herrenuhr mit Datum und schwarzem Band, 39 mm','q','',{'Farbe':{'Schwarz':'Zifferblatt Schwarz','Weiss':'Zifferblatt Weiss'}})
u(851,'Herrenuhr mit Mondphase und offenem Räderwerk','q','Zweifarbiges Stahlband, 24-Stunden-Anzeige',{'Farbe':{'Schwarz Set':'Schwarz, im Set'}})
u(852,'Kissenförmiger Herren-Chronograph mit Lochband','q','Gelochtes Lederband')
u(853,'Tonneau-Herrenuhr mit Silikonband, vier Farben','qs','Mit Leuchtzeigern und Datum')
u(854,'Sport-Chronograph für Herren mit Lederband und Datum','qs','Mit Stoppfunktion laut Hersteller',{'Farbe':sl(854)},wa=30)
u(855,'Herrenuhr mit geometrischem Linienmuster','q','Band in Lederoptik, sechs Farben')
u(856,'Herrenuhr mit Armbändern im Set, braun','q','Uhr mit Band in Lederoptik, dazu passende Armbänder in der Schachtel')
u(857,'Herrenuhr mit Armreif in der Schachtel, vier Farben','q','Uhr und Armreif in einer Box',wa=30)
u(858,'Grosser Herren-Chronograph mit Stahlband, 47 mm','qs')
u(859,'Herren-Chronograph mit Mondphase, Leder oder Stahl','qs','Mit Datum und Leuchtzeigern',{'Farbe':{v:v.replace('/Schwarz',', Zifferblatt Schwarz').replace('/Blau',', Zifferblatt Blau') for v in OP[859]['Farbe'] if '/' in v}})
u(860,'Herrenuhr mit Mondphase und Lederband, drei Farben','q','Römische Ziffern und Datum',{'Ausführung':{'Silber Braun':'Silber, Band Braun','Silber Schwarz':'Silber, Band Schwarz','Schwarz Schwarz':'Schwarz, Band Schwarz'}})
u(861,'Herren-Sportuhr mit drei kleinen Anzeigen','qs','Mit Leder- oder Stahlband, acht Ausführungen')
u(862,'Herrenuhr mit Datum und breitem Zahlenring, 47 mm','qs','Lederband mit Ziernaht',{'Modell':['Silber, Band Schwarz','Schwarz, Band Schwarz','Silber, Band Braun','Roségold, Band Braun']})
u(863,'Herren-Chronograph mit Stahlband und schwarzem Ring','q','Mit Datum',ma='')
u(864,'Herrenuhr mit Drehring und Skelett-Optik, zweifarbig','q','Gliederband in Silber und Gold',{'Farbe':{'Gold / Schwarz':'Zifferblatt Schwarz','Goldblau':'Zifferblatt Blau','Goldgrün':'Zifferblatt Grün'}})
u(865,'Tonneau-Chronograph für Herren mit Silikonband','qs','Kantiges Gehäuse mit sichtbaren Schrauben',{'Farbe':{'Rosé-Gold-Schwarz':'Roségold-Schwarz'}})
u(866,'Kissenförmige Herrenuhr mit Lederband, neun Farben','q','Mit Kronenschutz, Material des Bands laut Hersteller: Leder',{'Farbe':['Silber, Zifferblatt Schwarz','Silber, Zifferblatt Blau','Silber, Zifferblatt Grün','Silber, Zifferblatt Weiss','Gold, Zifferblatt Schwarz','Gold, Zifferblatt Blau','Gold, Zifferblatt Grün','Gold, Zifferblatt Weiss','Schwarz, Zifferblatt Schwarz']})
u(867,'Automatikuhr für Herren mit zwei offenen Räderwerken','ms','Schwarzes Silikonband mit Farbstreifen')
u(868,'Herren-Chronograph mit farbigem Ring, Stahlband, 42 mm','qs','Mit Mondanzeige und Leuchtzeigern',{'Farbe':{'Gold-Grün':'Silber-Gold, Grün','Gold-Schwarz':'Silber-Gold, Schwarz'}})
u(869,'Herrenuhr mit Tag, Datum und römischen Ziffern','q','Stahlband, Glas aus Acryl',{'Modell':['Schwarz, Zifferblatt Blau','Blau mit Roségold','Silber, Zifferblatt Schwarz','Silber, Zifferblatt Blau','Schwarz, Zifferblatt Schwarz','Silber, Zifferblatt Weiss']})
u(870,'Herren-Chronograph mit römischen Ziffern, acht Farben','q','Mit Mondanzeige und Datum, Leder- oder Stahlband',{'Farbe':['Silber, Zifferblatt Schwarz, Stahlband','Silber, Zifferblatt Blau, Stahlband','Silber, Zifferblatt Weiss, Stahlband','Silber, Zifferblatt Schwarz, Lederband','Silber, Zifferblatt Blau, Lederband','Silber-Gold, Zifferblatt Schwarz, Stahlband','Silber-Gold, Zifferblatt Weiss, Stahlband','Silber-Gold, Zifferblatt Schwarz, Lederband']})
u(871,'Automatikuhr für Herren mit Mondanzeige, Lederband','m','Das Räderwerk ist bei der Sechs sichtbar',{'Farbe':['Zweifarbig, Zifferblatt dunkel, Band Schwarz','Gold, Zifferblatt dunkel, Band Schwarz','Silber, Zifferblatt dunkel, Band Schwarz','Zweifarbig, Zifferblatt Weiss, Band Braun','Gold, Zifferblatt Weiss, Band Braun','Gold, Zifferblatt Gold, Band Braun']},werk='Halbautomatisches Werk: Es lässt sich auch an der Krone aufziehen')
u(872,'Skelett-Automatikuhr für Herren, Leder- oder Stahlband','m','Das Werk ist durch das Zifferblatt sichtbar')
u(873,'Digital-Analog-Uhr für Herren in Tonneauform, schwarz','ds','Mit Silikonband')
u(874,'Diamantförmige Herrenuhr mit Fensteranzeige','q','Die Zeit erscheint auf Scheiben in einem kleinen Fenster, Stahlband',{'Farbe':{'Gold':'Gold, Ziffern dunkel','Silber':'Silber, Ziffern dunkel','Gold / Blau':'Gold, Ziffern blau','Silber / Blau':'Silber, Ziffern blau'}})
u(875,'Herrenuhr mit Datum und schwarzem Zahlenring, Stahlband','q','',{'Farbe':sl(875)})
u(876,'Herrenuhr mit drei kleinen Anzeigen und Gliederband','q','Römische Ziffern',{'Farbe':{'Herren, schwarzes Stahlarmband':'Zifferblatt Schwarz','Herren Stahlband Blau':'Zifferblatt Blau','Herren Stahlband Weiss':'Zifferblatt Weiss','Herren, goldfarbenes Stahlarmband':'Goldfarben'}})
u(877,'Herrenuhr mit Leuchtzeigern, Leder- oder Stahlband','q','Römische Ziffern und Datum',{'Farbe':{'Stahlarmband Blaues Zifferblatt':'Zifferblatt Blau, Stahlband','Stahlarmband Silbernes Zifferblatt':'Zifferblatt Silber, Stahlband','Zifferblatt Schwarz, Armband Stahl':'Zifferblatt Schwarz, Stahlband','Braunes Lederarmband, blaues Zifferblatt':'Zifferblatt Blau, Lederband Braun','Braunes Lederarmband, silberfarbenes Zifferblatt':'Zifferblatt Silber, Lederband Braun','Zifferblatt Schwarz, Armband Schwarz Leder':'Zifferblatt Schwarz, Lederband Schwarz'}})
u(878,'Herrenuhr mit Facettenrand, Tag und Datum','q','Gliederband, Wochentag auf Englisch und Chinesisch',{'Farbe':['Silber-Gold, Zifferblatt Weiss','Silber-Gold, Zifferblatt Schwarz','Silber-Gold, Zifferblatt Grün','Silber-Gold, Zifferblatt Gold','Gold, Zifferblatt Gold','Gold, Zifferblatt Grün','Silber, Zifferblatt Weiss','Schwarz, Zifferblatt Schwarz']})
u(879,'Herrenuhr mit Datum und Minutenring, vier Farben','q','Stahlband')
u(880,'Herrenuhr mit graviertem Gehäuse und Stahlband','q','Mit Drehring und Gravurmuster auf dem Band',{'Farbe':{'Edelstahl, Zifferblatt Grün':'Silber, Zifferblatt Grün','Edelstahl, Zifferblatt Blau':'Silber, Zifferblatt Blau','Edelstahl, Zifferblatt Schwarz':'Silber, Zifferblatt Schwarz','Edelstahl':'Silber, Zifferblatt Silber','Goldfarbenes Stahlarmband, grünes Zifferblatt':'Gold, Zifferblatt Grün','Goldfarbenes Stahlarmband, goldfarbenes Zifferblatt':'Gold, Zifferblatt Gold','Goldfarbenes Stahlarmband, weisses Zifferblatt':'Gold, Zifferblatt Weiss','Goldfarbenes Stahlarmband, schwarzes Zifferblatt':'Gold, Zifferblatt Schwarz','Goldfarben, blaues Zifferblatt':'Silber-Gold, Zifferblatt Blau','Goldfarben, schwarzes Zifferblatt':'Silber-Gold, Zifferblatt Schwarz','Goldfarben, grünes Zifferblatt':'Silber-Gold, Zifferblatt Grün'}})
u(881,'Herrenuhr im Flieger-Look mit Lederband, neun Farben','q','Grosse Ziffern und Datum',{'Farbe':['Silber, Zifferblatt Weiss, Band Schwarz','Silber, Zifferblatt Weiss, Band Braun','Silber, Zifferblatt Blau, Band Schwarz','Schwarz, Ziffern Gelb, Band Schwarz','Schwarz, Ziffern Gelb, Band Braun','Schwarz, Ziffern Orange, Band Schwarz','Schwarz, Ziffern Orange, Band Schwarz, Modell 2','Schwarz, Ziffern Orange, Band Braun','Schwarz, Ziffern Grün, Band Schwarz']})
u(882,'Digital-Analog-Uhr für Herren mit Stahlband, 5 Farben','d','Zeiger und Digitalanzeige',{'Farbe':sl(882)})
u(883,'Digital-Analog-Uhr für Herren mit Streifenband','ds','Silikonband mit Farbstreifen, Anzeige von Tag und Datum')
u(884,'Herrenuhr mit römischen Ziffern auf dem Rand, 39 mm','q','Gliederband in Stahloptik')
u(885,'Herrenuhr mit achteckigem Rand und Datum, 42 mm','q','Gliederband, 14 Farben',{'Farbe':sl(885)})
u(886,'Schlichte Uhr ohne Ziffern, Band in Lederoptik, 40 mm','q','Für Damen und Herren',{'Typ':['Schwarz, Band Schwarz','Schwarz, Band Braun','Silber, Band Schwarz','Silber, Band Braun']})
u(887,'Herrenuhr mit graviertem Gehäuse und Gittermuster','q','Gliederband mit Ornamenten, acht Farben')
u(888,'Grosse Herrenuhr mit Ziffern, Band in Lederoptik','q','Leuchtzeiger, drei kleine Anzeigen',{'Grösse':{'1':'Zifferblatt Weiss, Band dunkel','2':'Zifferblatt Schwarz, Band Hellbraun','3':'Zifferblatt Weiss, Band Hellbraun','4':'Zifferblatt Schwarz, Band dunkel'}},ma='Gehäuse rund 50 mm, 12 mm dick')
u(889,'Einzeiger-Uhr für Damen und Herren mit Metallband','q','Ein einziger Zeiger zeigt die Stunden, jeder Strich steht für ein paar Minuten',{'Farbe':{'Weiss':'Zifferblatt Weiss','Schwarz':'Zifferblatt Schwarz'}})
u(890,'Skelett-Herrenuhr mit Lederband, fünf Farben','q','Mit drei Dreiecks-Ausschnitten',{'Farbe':{'Rosa Schwarz Grau':'Roségold, Zifferblatt Schwarz, Band Grau','Schwarz':'Schwarz, Band Schwarz','Rosa Schwarz':'Roségold, Zifferblatt Schwarz, Band Schwarz','Rosa Blau':'Roségold, Band Blau','Rosa Schwarz Braun':'Roségold, Zifferblatt Schwarz, Band Braun'}})
u(891,'Mechanische Skelett-Herrenuhr mit Silikonband, 5 Farben','m','Mit Leuchtzeigern',werk='Mechanisches Werk ohne Batterie')
u(892,'Mechanische Tonneau-Herrenuhr mit Silikonband','m','Das Werk ist durch das Zifferblatt sichtbar',{'Farbe':{'Silberschwarz':'Silber-Schwarz'}},werk='Mechanisches Werk ohne Batterie')
u(893,'Digital-Analog-Uhr für Herren, Leder- oder Lochband','ds','Wuchtiges Gehäuse, viele Ausführungen')
u(894,'Kleine Damenuhr mit klaren Ziffern, elf Ausführungen','q','Dehnbares Gliederband oder Lederband',{'Farbe':['Gold, Zifferblatt Weiss, Stahlband','Gold, Zifferblatt Gold, Stahlband','Silber, Zifferblatt Weiss, Stahlband','Silber, Zifferblatt Schwarz, Stahlband','Gold, Lederband Schwarz','Silber, Lederband Schwarz','Silber, Lederband Dunkelgrün','Gold, Lederband Weiss','Silber, Lederband Rosa','Silber, Lederband Weiss','Gold, Lederband Braun']})
u(895,'Herrenuhr mit Krallen-Gehäuse und verziertem Band','q','Gehäuse in Altsilber-Optik mit Datum',{'Farbe':{'Psychedelisches Rot':'Zifferblatt Rot','Dunkle Nacht Grün':'Zifferblatt Grün','Tiefschwarz':'Zifferblatt Schwarz','Mondweiss':'Zifferblatt Weiss','Düsteres Violett':'Zifferblatt Violett'}})
u(896,'Achteckiger Herren-Chronograph mit Gliederband','q','Mit Datum',{'Farbe':{'Silberfarbenes Gehäuse, weisses Armband':'Silber, Zifferblatt Weiss','Silberfarbenes Gehäuse, schwarzes Armband':'Silber, Zifferblatt Schwarz','Silberfarbenes Gehäuse, blaues Zifferblatt':'Silber, Zifferblatt Blau'}})
u(897,'Herrenuhr im Taucher-Look, Nylon-, Silikon- oder Stahlband','qs','Mit Leuchtzeigern, keine geprüfte Taucheruhr',{'Farbe':['Silikonband Schwarz','Nylonband Armeegrün','Stahlband Silber','Nylonband Schwarz']})
u(898,'Herren-Chronograph mit Lederband und Datum, 3 Farben','q')
u(899,'Sport-Chronograph für Herren mit Stahlband, 46 mm','qs','Mit Datum')
STOFF='vor dem Duschen und Schwimmen ablegen'
u(900,'Digital-Analog-Sportuhr für Herren mit Schraubenrand','ds','Zeiger und Digitalanzeige, kräftiges Gehäuse',{'Farbe':{'6024 Ganz Schwarz Herren':'Schwarz','Schwarz und Blau Herren':'Schwarz-Blau','Schwarz und Grün Herren':'Schwarz-Grün','Schwarz und Silber Herren':'Schwarz-Silber','Schwarz Gold Herren':'Schwarz-Gold'}})
u(901,'Digital-Analog-Sportuhr mit Silikonband, acht Farben','ds','Für Damen und Herren, Zeiger und Digitalanzeige',{'Farbe':{'Türkisblau':'Türkis'}})
u(902,'Herren-Chronograph mit Mondphase und Lederband, 44 mm','q','Römische Ziffern und drei kleine Anzeigen')
u(903,'Sportuhr für Herren mit Digitalanzeige, sieben Farben','ds','Mit Wecker und Licht',{'Farbe':{'Ganz Schwarz':'Schwarz','Schwarz / Silber':'Schwarz-Silber','Schwarz / Gold':'Schwarz-Gold'}})
u(904,'Renn-Chronograph für Herren mit Silikonband','qs','Mit Minutenring und Leuchtzeigern, vier Farben')
u(905,'Herrenuhr mit Mondbild, Leder- oder Stahlband','q','Die kleinen Zifferblätter sind nur Dekoration, mit Datum',{'Farbe':['Silber, Zifferblatt Schwarz, Stahlband','Silber, Zifferblatt Blau, Stahlband','Schwarz, Zifferblatt Schwarz, Stahlband','Silber-Gold, Zifferblatt Schwarz, Stahlband','Silber-Gold, Zifferblatt Weiss, Stahlband','Silber, Zifferblatt Schwarz, Lederband','Silber, Zifferblatt Blau, Lederband','Schwarz, Zifferblatt Schwarz, Lederband','Gold, Zifferblatt Schwarz, Lederband','Gold, Zifferblatt Weiss, Lederband']},ma='')
u(906,'Herren-Chronograph mit Mondphase und Stahlband, 42 mm','q','Mit Datum und Schmetterlingsschliesse',{'Farbe':['Zifferblatt Blau','Zifferblatt Grau','Zifferblatt Weiss','Zifferblatt Schwarz','Zifferblatt Mittelblau','Ganz schwarz']})
u(907,'Herrenuhr mit Bügel-Gehäuse und drei Anzeigen','qs','Auffälliges Gehäuse mit Metallbügeln, schwarzes Band',{'Farbe':{'Schwarz und Rot':'Schwarz-Rot','Schwarz und Gelb':'Schwarz-Gelb','Grab Schwarz':'Schwarz','Silber / Schwarz':'Silber-Schwarz'}})
u(908,'Eckige Digitaluhr für Herren, Stahl- oder Kunststoffband','d','Mit Datum und Wochentag, zwei Zeitzonen',{'Farbe':['Stahlband Gold','Stahlband Silber','Stahlband Schwarz','Kunststoffband Armeegrün','Kunststoffband Schwarz','Kunststoffband Weiss']})
u(909,'Sport-Chronograph für Herren mit Skelett-Optik','qs','Mit Datum, Leder- oder Stahlband',{'Modell':{'Modell A':'Stahlband, Zeiger Rot','Modell B':'Stahlband, Zeiger Rot, Ausführung 2','Modell C':'Lederband, Zeiger Orange','Modell D':'Lederband, Zeiger Orange, Ausführung 2'}})
u(911,'Eckiger Herren-Chronograph mit Stahlband, vier Farben','q','Grosse Ziffern und Datum',{'Farbe':{'Gehäuse Stahl, Zifferblatt Schwarz':'Silber, Zifferblatt Schwarz','Roségoldfarbenes Gehäuse, blaues Zifferblatt':'Roségold, Zifferblatt Blau, Band Blau','Blaues Gehäuse, blaues Zifferblatt':'Blau, Zifferblatt Blau','Schwarzes Gehäuse, schwarzes Zifferblatt':'Schwarz, Zifferblatt Schwarz'}})
u(912,'Sport-Chronograph für Herren mit Silikonband, acht Farben','qs','',{'Farbe':{'Schwarz und Rot':'Schwarz-Rot','Weiss und Gelb':'Weiss-Gelb','Rose / Schwarz':'Roségold-Schwarz','Schwarz / Orange':'Schwarz-Orange','Schwarz und Grün':'Schwarz-Grün'}})
u(913,'Flache Herrenuhr mit Ziffern, Lederband, elf Farben','q','Zwei kleine Anzeigen und Datum')
u(914,'Herren-Chronograph mit Stahlband, sieben Farben','q','Mit Leuchtzeigern und Datum',{'Farbe':{'Ganz goldfarben':'Gold','Gold / Schwarz':'Gold, Zifferblatt Schwarz','Hellblau':'Zifferblatt Hellblau','Silber / Blau':'Silber, Zifferblatt Blau','Vollsilber':'Silber','Silber / Schwarz':'Silber, Zifferblatt Schwarz','Ganz Schwarz':'Schwarz'}})
u(915,'Schwarzer Herren-Chronograph mit farbigen Zeigern','q','Stahlband, fünf Zeigerfarben')
u(916,'Sport-Chronograph für Herren mit Lederband, 3 Farben','qs','Mit Ziernaht und Datum')
u(917,'Rechteckige Digital-Analog-Uhr für Herren, Lederband','ds','Zeiger, Digitalanzeige und zweite Zeitzone',{'Farbe':['Gold, Band Schwarz','Schwarz, Band Schwarz','Gold, Band Braun','Zifferblatt Weiss, Band Braun']})
u(918,'Sport-Chronograph für Herren mit Stahlband, 44 mm','qs','Mit Datum und 24-Stunden-Anzeige')
u(919,'Digital-Analog-Uhr für Herren mit Gummiband, 45 mm','ds','Mit Wecker, Zeiger und Digitalanzeige',{'Farbe':{'6008 Komplett Schwarz Herren':'Schwarz','Schwarz-Blau Herren':'Schwarz-Blau','Schwarz-Grün Herren':'Schwarz-Grün','Schwarz-Silber Herren':'Schwarz-Silber','Schwarz-Gold Herren':'Schwarz-Gold','Schwarz-Roségold Herren':'Schwarz-Roségold','Rot Herren':'Rot'}})
u(920,'Retro-Chronograph für Herren mit Stahlband','q','Drei kleine Anzeigen, sechs Farben',{'Farbe':['Silber, Zifferblatt Weiss','Silber, Zifferblatt Blau','Silber, Zifferblatt Schwarz','Gold, Zifferblatt Blau','Gold, Zifferblatt Schwarz','Schwarz, Zifferblatt Schwarz']})
u(921,'Strassuhr mit Regenbogenrand, Damen und Herren, 41 mm','q','Bunte Strasssteine auf Gehäuse und Band')
u(922,'Grosse Digitaluhr für Herren mit Licht, schwarz','ds','Kunststoffgehäuse, Band 16,5 bis 25,5 cm verstellbar',wa=50)
u(923,'Digital-Analog-Uhr für Herren, Silikon- oder Kordelband','ds','Zeiger und Digitalanzeige',{'Ausführung':{'Silikonband · Armeegrün':'Silikonband Armeegrün','Silikonband · Schwarz':'Silikonband Schwarz','Silikonband · Gold':'Silikonband Schwarz, Rand Gold','Silikonband · Weiss':'Silikonband Weiss','Kordelband · Armeegrün 1':'Kordelband Tarnmuster','Kordelband · Armeegrün 2':'Kordelband Armeegrün','Kordelband · Schwarz-Gold':'Kordelband Schwarz, Rand Gold'}},ma='Gehäuse rund 56 mm')
u(924,'Herren-Chronograph mit Mondphase und Stahlband, flach','q','Mit Datum',{'Farbe':['Silber, Zifferblatt Blau','Silber, Zifferblatt Schwarz','Roségold, Zifferblatt Blau','Roségold, Zifferblatt Schwarz','Schwarz, Zifferblatt Blau','Schwarz, Zifferblatt Schwarz']})
u(925,'Herrenuhr mit Farbverlauf in Grün oder Rot','q','Mit Datum, Leder- oder Stahlband',{'Farbe':['Grün, Stahlband','Rot, Stahlband','Grün, Lederband','Rot, Lederband']})
u(926,'Herren-Chronograph mit Mondphase und Lederband, 43 mm','q','Mit Datum')
u(927,'Flache Herrenuhr mit Datum und Wochentag, Lederband','q','Römische Ziffern',{'Farbe':['Zifferblatt Weiss','Zifferblatt Schwarz','Zifferblatt Grau','Zifferblatt Blau','Ganz schwarz']})
u(928,'Grosse Herrenuhr im Werkzeug-Look mit Lederband, 48 mm','qs','Band mit heller Ziernaht, 24 mm breit',{'Farbe':sl(928)})
u(929,'Eckige Digitaluhr mit Zeigern für Herren, acht Farben','ds','Leichtes Kunststoffgehäuse',{'Farbe':{'Schwarz / Gold':'Schwarz-Gold','Weiss und Blau':'Weiss-Blau','Weiss und Schwarz':'Weiss-Schwarz','Schwarz, weisses Display':'Schwarz, Anzeige hell','Armee-Camouflage':'Tarnmuster, Grün','Luftwaffen-Camouflage':'Tarnmuster, Grau','Schwarz, schwarzes Display':'Schwarz, Anzeige dunkel'}})
u(930,'Digital-Analog-Uhr für Herren mit vier Anzeigen','ds','Stahlband, Zeiger und drei Digitalfenster',{'Farbe':{'Ganz Schwarz':'Schwarz, Band Schwarz','Schwarz':'Silber, Zifferblatt Schwarz','Weiss':'Silber, Zifferblatt Weiss','Blau':'Silber, Zifferblatt Blau'}})
u(931,'Herren-Chronograph, Milanaise- oder Stahlband, 47 mm','q','Mit Datum, 14 mm hoch',{'Farbe':sl(931),'Modell':{'Netzwerk':'Milanaise-Band','Stahl':'Stahlband'}},ma='Gehäuse 47 mm')
u(932,'Uhr mit ostarabischen Ziffern und Silikonband','q','Für Damen und Herren, acht Farben')
u(933,'Flacher Herren-Chronograph mit Milanaise-Band','q','Mit Datum und Leuchtzeigern',{'Farbe':{'Schwarz Silber Blau':'Schwarz, Zifferblatt Silber-Blau','Schwarz Rosé Blau':'Schwarz, Zifferblatt Rosé-Blau'}})
u(934,'Herrenuhr mit Datum und feinem Gliederband','q','Drei Farben',{'Farbe':{'Grau':'Zifferblatt Grau','Schwarz':'Zifferblatt Schwarz','Weiss':'Zifferblatt Weiss'}})
u(935,'Herrenuhr mit Felgen-Zifferblatt, sechs Farben','qs','Schwarzes Stahlband, das Zifferblatt sieht aus wie eine Autofelge')
u(936,'Kissenförmige Herrenuhr mit kleiner Sekunde, Stahlband','q','Mit arabischen und römischen Ziffern')
u(937,'Herrenuhr im Maschinen-Look mit Lederband','q','Zahnräder als Muster auf dem Zifferblatt')
u(938,'Tonneau-Herrenuhr mit Tag, Datum und Stahlband','q','Mit Strasssteinen als Stundenpunkten',{'Farbe':{'5528 Stahlband, ganz goldfarben':'Gold, Zifferblatt Gold','5528 Stahlband Ganz Schwarz':'Schwarz, Zifferblatt Schwarz','5528 Stahlband Gold Weiss':'Silber-Gold, Zifferblatt Weiss','5528 Stahlband Gold Schwarz':'Silber-Gold, Zifferblatt Schwarz','5528 Stahlband Blau':'Silber, Zifferblatt Blau','5528 Stahlband Schwarz':'Silber, Zifferblatt Schwarz','5528 Stahlband Weiss':'Silber, Zifferblatt Weiss'}})
u(939,'Flacher Herren-Chronograph, Leder- oder Geflechtband','q','Mit Datum und laufender Sekunde',wa=30)
u(940,'Herrenuhr mit Karomuster, Tag und Datum, neun Farben','q','Stahlband, Leuchtzeiger',{'Farbe':{'Metasurtium':'Silber-Gold, weisses Zifferblatt','Metasaurine Schwarz':'Silber-Gold, schwarzes Zifferblatt','Mittleres Gold Blau':'Silber-Gold, blaues Zifferblatt','Metachloride':'Silber-Gold, grünes Zifferblatt'}},wa=30)
u(941,'Strassuhr mit Datum für Damen und Herren, fünf Farben','q','Strasssteine auf Gehäuse und Band',{'Farbe':{'Rosenrot':'Pink','Gold / Silber':'Silber-Gold'}})
u(942,'Herrenuhr mit Farbverlauf, mit Schachtel geliefert','q','Mit Datum, Leder- oder Stahlband',{'Farbe':{'Grün-Silber':'Grün, Stahlband','Rot':'Rot, Lederband','Grün':'Blaugrün, Lederband','Rot-Silber':'Rot, Stahlband'}})
u(943,'Herrenuhr mit zwei Zeitzonen, Kompass und Thermometer','q','Zwei Uhren in einem Gehäuse, Band in Lederoptik',{'Grösse':{'1':'Zifferblatt Braun, Band Braun','2':'Zifferblatt Schwarz, Band Schwarz','3':'Zifferblatt Weiss, Band Schwarz'}})
u(944,'Herrenuhr im Flieger-Look mit farbigen Ziffern','q','Band in Lederoptik mit Ziernaht',{'Farbe':{'Weiss':'Ziffern Weiss','Gelb':'Ziffern Gelb','Rot':'Ziffern Rot','Grau':'Ziffern Grau'}})
u(945,'Kleine Damenuhr mit Kettenband, goldfarben','q','Schmuckuhr mit rundem Zifferblatt',{'Farbe':{'Gold':'Zifferblatt Gold','Weiss':'Zifferblatt Weiss'}})
u(946,'Kleine eckige Damenuhr mit farbigem Band, 25 mm','q','Zifferblatt und Band in der gleichen Farbe')
u(947,'Uhr mit Facettenrand und Datum für Damen und Herren','q','Gliederband mit Schmetterlingsschliesse',{'Farbe':{'Ganz goldfarben':'Gold','Silber / Weiss':'Silber-Weiss','Silber / Schwarz':'Silber-Schwarz','Silber / Blau':'Silber-Blau'}})
u(948,'Herrenuhr mit zwei grossen Anzeigen und Lederband','q','Zifferblatt in Gitter-Optik')
u(949,'Uhr mit Drehscheibe statt Zeigern, Stahlband, 40 mm','q','Für Damen und Herren: Stunden und Minuten laufen an einer Markierung vorbei',{'Farbe':{'Silberfarben, schwarzes Zifferblatt':'Silber, Zifferblatt Schwarz','Schwarz, weisses Zifferblatt':'Schwarz, Zifferblatt Weiss','Schwarzes Zifferblatt, schwarzes Armband':'Schwarz, Zifferblatt Schwarz'}})
u(950,'Zweifarbige Uhr für Damen oder Herren, auch im Set','q','Mit Datum, im Set mit Armband und Schachtel',{'Farbe':{'Herren-Uhrenset':'Herrenuhr mit Armband und Schachtel','Damen-Uhrenset':'Damenuhr mit Armband und Schachtel','Herrenuhr':'Nur Herrenuhr','Damenuhr':'Nur Damenuhr'}},ma='Damenmodell 34 mm, 9 mm dick')
u(951,'Schlichte Herrenuhr mit Datum bei der Sechs, zehn Farben','q','Gliederband in Stahloptik',{'Farbe':['Schwarz, Zifferblatt Silber','Schwarz, Zifferblatt Blau','Gold, Zifferblatt Schwarz','Gold, Zifferblatt Gold','Blau, Zifferblatt Schwarz','Blau, Zifferblatt Schwarz, Ausführung 2','Silber, Zifferblatt Blau','Schwarz, Zifferblatt Weiss','Schwarz, Zifferblatt Gold','Gold, Zifferblatt Blau']},wa=30,ma='')
u(952,'Herrenuhr im Taucher-Look mit Stahlband, 40 mm','qs','Mit Drehring und Leuchtzeigern, keine geprüfte Taucheruhr')
u(953,'Eckige Digital-Analog-Uhr für Herren mit Lederband','d','Zeiger, Digitalanzeige und Kalender',{'Farbe':sl(953)})
u(954,'Herrenuhr mit Tag, Datum und Lederband, acht Farben','q','Mit Leuchtzeigern',{'Farbe':{'Blau':'Silber-Gold, Zifferblatt Blau','Gold / Schwarz':'Silber-Gold, Zifferblatt Schwarz','Gold-weiss':'Silber-Gold, Zifferblatt Weiss','Gold':'Gold, Zifferblatt Gold','Silber / Blau':'Silber, Zifferblatt Blau','Silber / Schwarz':'Silber, Zifferblatt Schwarz','Silber / Weiss':'Silber, Zifferblatt Weiss','Schwarz':'Schwarz, Zifferblatt Schwarz'}})
u(955,'Achteckige Herrenuhr mit Zahnrad-Motiv, 43 mm','q','Silikonband und Leuchtzeiger',{'Farbe':{'Schwarzes Zifferblatt, schwarzes Armband':'Zifferblatt Schwarz, Band Schwarz','Weisses Zifferblatt, schwarzes Armband':'Zifferblatt Weiss, Band Schwarz','Schwarzes Zifferblatt, kaffeebraunes Armband':'Zifferblatt Schwarz, Band Braun'}})
u(956,'Herren-Chronograph mit Relief-Zifferblatt, Stahlband','q','Mit Leuchtzeigern',{'Farbe':{'Silberfarbenes Gehäuse, hellblaues Zifferblatt':'Silber, Zifferblatt Hellblau','Schwarz Gehäuse Anthrazit Zifferblatt':'Schwarz, Zifferblatt Anthrazit','Silber Gehäuse Hellgrau Zifferblatt':'Silber, Zifferblatt Hellgrau','Silberfarben, roséfarbenes Gehäuse':'Silber-Roségold','Bicolor Gehäuse Grün Zifferblatt':'Silber-Gold, Zifferblatt Grün'}})
u(957,'Herrenuhr mit grossen Ziffern, Band in Lederoptik, 40 mm','qs','Schwarzes Gehäuse, zwei Farben',{'Farbe':{'Braun':'Band Braun','Grün':'Band Grün'}})
u(958,'Kleine eckige Damenuhr mit schmalem Lederband','q','Edelstahlgehäuse laut Hersteller',{'Farbe':{'Kaffee mit Goldrahmen':'Band Braun, Gehäuse Gold','Schwarz mit Goldrahmen':'Band Schwarz, Gehäuse Gold','Schwarz mit Silberrahmen':'Band Schwarz, Gehäuse Silber'}})
u(959,'Schlichte Herrenuhr mit braunem Lederband, 45 mm','q','Weisses Zifferblatt, Band 22 mm breit')
u(960,'Asymmetrische Herrenuhr mit zwei Zifferblättern','q','Breites Band in Lederoptik, fünf Farben')
u(961,'Eckige Retro-Herrenuhr mit Stahlband, silberfarben','q','Schlichtes Zifferblatt ohne Ziffern')
u(962,'Kleine Retro-Herrenuhr mit Zugband, schwarz oder gold','q','Rundes Zifferblatt mit Tagesanzeige',ma='')
u(963,'Herren-Chronograph mit gelochtem Lederband, fünf Farben','qs','')
u(964,'Uhr mit geteiltem Zifferblatt für Damen und Herren','q','Lederband, acht Ausführungen',{'Modell':{'Schwarz, Lederband Braun, Modell 2':'Schwarz, Lederband Braun, Ausführung 2','Silber-Schwarz, Band Schwarz, Modell 2':'Silber-Schwarz, Lederband Schwarz, Ausführung 2'}})
u(965,'Flache Uhr mit Ziffern für Damen und Herren, 40 mm','q','Lederband, 8 mm dick',{'Farbe':{'Silberfarbenes Gehäuse, schwarzes Zifferblatt':'Silber, Zifferblatt Schwarz','Schwarzes Gehäuse, schwarzes Zifferblatt':'Schwarz, Zifferblatt Schwarz','Schwarzes Gehäuse, weisses Zifferblatt':'Schwarz, Zifferblatt Weiss'}},ma='Gehäuse 48 × 40 mm')
u(966,'Skmei-Herrenuhr mit Zahnrad-Muster und Lederband','q','Grosses Zifferblatt mit Datum',{'Farbe':{'Schwarz Gehäuse Tiefbraun Armband':'Schwarzes Gehäuse, dunkelbraunes Armband'}})
u(967,'Skmei-Herrenuhr mit gestreiftem Nylonband, 41 mm','qs','Mit Drehring und Datum',{'Modell':['Blau-Weiss-Rot','Dunkelblau-Hellblau','Rot-Weiss-Blau','Blau-Weiss-Rot, schmale Streifen','Dunkelblau-Rot']})
u(968,'Runde Smartwatch mit Silikonband, drei Farben','','Zeigt Puls und Schritte. Messwerte sind Richtwerte, kein Medizingerät',{'Farbe':{'Silber / Grau':'Silber-Grau'}},wa='Vor dem Duschen und Schwimmen ablegen',ma='')
u(969,'Fitnessarmband mit eingebauten Ohrhörern','','Die Hörer stecken im Armband, Akku 220 mAh. Messwerte sind Richtwerte, kein Medizingerät',wa='Vor dem Duschen und Schwimmen ablegen',ma='')
u(970,'Smartwatch mit Ohrhörern im Gehäuse, schwarz','','Für Anrufe und Musik über Bluetooth. Messwerte sind Richtwerte, kein Medizingerät',wa='Vor dem Duschen und Schwimmen ablegen',ma='')
u(971,'Smartwatch mit LED-Lampe und Telefonieren per Bluetooth','','Vier Bänder zur Wahl, Akku 370 mAh. Messwerte sind Richtwerte, kein Medizingerät',wa='Vor dem Duschen und Schwimmen ablegen',ma='')
u(972,'Runde Smartwatch mit Stahlband, 1,3 Zoll','','Telefonieren per Bluetooth, Schritte und Nachrichten. Messwerte sind Richtwerte, kein Medizingerät',wa='Vor dem Duschen und Schwimmen ablegen',ma='')
u(973,'Eckige Smartwatch mit Silikonband, 1,4 Zoll, schwarz','','Rund 40,9 × 35,7 × 11,6 mm, Akku 260 mAh. Messwerte sind Richtwerte, kein Medizingerät',wa='Vor dem Duschen und Schwimmen ablegen',ma='')
u(974,'Herrenuhr mit Stahlband, 100 Meter Wasserschutz, 40 mm','qs','Schlichtes Zifferblatt mit Leuchtpunkten')
u(975,'Sport-Chronograph für Herren, Silikon- oder Lederband','qs','Mit Datum und Leuchtzeigern',{'Farbe':['Blau-Roségold, Silikonband','Silber-Schwarz, Silikonband','Roségold-Schwarz, Silikonband','Schwarz, Silikonband','Roségold-Schwarz, Lederband','Silber-Schwarz, Lederband','Blau-Gold, Silikonband']})
u(976,'Sport-Chronograph für Herren mit Zahlenring, 5 Farben','qs','Silikonband, kräftiges Gehäuse')
u(977,'Herrenuhr mit Zahnrad-Ausschnitt und Lederband','q','Kissenförmiges Gehäuse mit Minutenring, sechs Farben',werk='')
u(978,'Herren-Chronograph mit Mondbild und Stahlband','q','Mit Datum, sechs Farben',{'Farbe':{'Goldfarben, weisses Zifferblatt':'Silber-Gold, weisses Zifferblatt','Goldfarben, schwarzes Zifferblatt':'Silber-Gold, schwarzes Zifferblatt','Goldfarben, blaues Zifferblatt':'Silber-Gold, blaues Zifferblatt'}})
u(979,'Herrenuhr mit Flaggen-Zifferblatt und Silikonband, 42 mm','qs','Mit Leuchtzeigern und Datum',{'Farbe':{'Schwarz und Weiss':'Schwarz-Weiss','Ganz Blau':'Blau'}})
u(980,'Eckige Digitaluhr mit Silikonband, acht Farben','ds','Für Damen und Herren, grosse Ziffern mit Licht')
u(981,'Grosse Sportuhr mit Digital- und Zeigeranzeige, 57 mm','ds','Kunststoffgehäuse, für Damen und Herren, 17 mm hoch',ma='')
u(982,'LED-Digitaluhr aus Silikon, neun Farben','ds','Leichtes Band mit eingebauter Anzeige, für Damen und Herren',{'Farbe':{'Royal':'Königsblau'}})
u(983,'Sport-Chronograph für Herren mit Farbstreifen, drei Farben','qs','Silikonband mit Dornschliesse',{'Farbe':['Blau, Band Blau','Roségold-Schwarz, Band Schwarz','Silber-Schwarz, Band Schwarz']})
u(984,'Rechteckige Damenuhr mit römischen Ziffern, Stahlband','q','Schmuckuhr im Retro-Stil')
u(985,'Kleine Damenuhr mit Bügel-Ansatz, Lederband, 27 mm','q','Roségoldfarbenes Gehäuse',{'Farbe':{'Braun':'Band Braun','Schwarz':'Band Schwarz'}})
u(986,'Kleine Retro-Uhr für Damen und Herren, 28 mm','q','Goldfarbenes Gehäuse',{'Farbe':{'Gold':'Goldfarbenes Gliederband','Rot':'Lederband Rot','Schwarz':'Lederband Schwarz','Grau':'Lederband Grau','Braun':'Lederband Braun'}})
# Ohne Beleg des Herstellers heisst das Band "in Lederoptik"
T2={860:'Herrenuhr mit Mondphase und Band in Lederoptik',871:'Automatikuhr für Herren mit Mondanzeige und Räderwerk',872:'Skelett-Automatikuhr für Herren mit zwei Bandarten',881:'Herrenuhr im Flieger-Look mit Datum, neun Farben',898:'Herren-Chronograph mit Datum, Band in Lederoptik',913:'Flache Herrenuhr mit Ziffern und Datum, elf Farben',926:'Herren-Chronograph mit Mondphase und hellbraunem Band',928:'Grosse Herrenuhr im Werkzeug-Look mit Ziernaht, 48 mm',937:'Herrenuhr im Maschinen-Look, fünf Farben',939:'Flacher Herren-Chronograph mit zwei Bandarten',948:'Herrenuhr mit zwei grossen Anzeigen, blau oder braun',958:'Kleine eckige Damenuhr mit schmalem Band',963:'Herren-Chronograph mit gelochtem Band, fünf Farben',966:'Skmei-Herrenuhr mit Zahnrad-Muster, fünf Farben',975:'Kantiger Sport-Chronograph für Herren, sieben Farben',977:'Herrenuhr mit Zahnrad-Ausschnitt, sechs Farben',985:'Kleine Damenuhr mit Bügel-Ansatz, 27 mm'}
OHNE={860,870,871,872,881,898,909,913,925,926,928,937,939,942,948,958,963,964,966,975,977,985}
def lo(s):
    s=re.sub(r'Leder- oder Stahlband','Band in Lederoptik oder aus Stahl',s);s=re.sub(r'Leder(?:arm)?band ([A-Za-zäöüß-]+)',lambda m:'Band '+m.group(1)[0].upper()+m.group(1)[1:],s)
    s=s.replace('Lederband','Band in Lederoptik');return re.sub(r', Leder$',', Lederoptik',s)
for i,x in O:
    if i not in OHNE:continue
    x['t']=T2.get(i,x['t']);z=lo(x['zus'])
    if 'Lederoptik' not in z:z='Band in Lederoptik. '+z
    x['zus']=z;W=x.get('w',{})
    for n,v in OP[i].items():
        w=W.get(n,{})
        for a in v:
            b=lo(w.get(a,a)).replace('-weiss','-Weiss').replace('-schwarz','-Schwarz')
            if b!=a:w[a]=b
        nv=[w.get(a,a) for a in v];assert len(set(nv))==len(nv),(i,nv)
        if w:W[n]=w
    if W:x['w']=W
for i,x in O:
    if i==975:x['zus']=x['zus'].replace('Band in Lederoptik.','Silikonband oder Band in Lederoptik.',1)
    if i==872:x['zus']=x['zus'].replace('Band in Lederoptik.','Band in Lederoptik oder aus Stahl.',1)
    if i==939:x['zus']=x['zus'].replace('Band in Lederoptik.','Band in Lederoptik oder aus Metallgeflecht.',1)
