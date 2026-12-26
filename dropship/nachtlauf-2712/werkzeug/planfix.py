import json,glob,re,sys
O='nzplan/'
A={ # handle-Ende: (Optionsnamen neu, {alt:neu}, raus)
'617601':({}, {'Marineblau / Blau':'Marineblau','Karo':'Kariert','Verlauf':'Schwarz-Weiss','Tarnfarbe':'Batik, Blau'},[]),
'620100':({}, {'Weinrot':'Rot','Khaki':'Ocker','Orange':'Koralle'},[]),
'636700':({}, {'Rote Farbe':'Altrosa','Marineblau / Blau':'Marineblau'},[]),
'606600':({}, {'Weißer Schalkragen':'Weiss, Schalkragen','Grauer Schalkragen':'Schwarz-Grau, Schalkragen','Weißer Großer Fellkragen':'Weiss, grosser Kragen','Schwarzer Fellkragen':'Schwarz-Grau, grosser Kragen','Weißer Kleiner Fellkragen':'Weiss, kleiner Kragen','Schwarzer Kleiner Fellkragen':'Schwarz-Grau, kleiner Kragen','Farbverlauf':'Weiss-Grau'},[]),
'667700':({}, {'Beige-Upgrade':'Beige','Schwarz-Upgrade':'Schwarz','Lila-Upgrade':'Dunkelviolett','Marineblau-Upgrade-Version':'Marineblau'},[]),
'626500':({}, {'Nr. 50 Farbe':'Rosa geblümt','Nr. 51 Farbe':'Rot-Blau geblümt','Nr. 52 Farbe':'Blaugrau geblümt','Nr. 53 Farbe':'Grün geblümt','Nr. 55 Farbe':'Mint geblümt','Nr. 56 Farbe':'Koralle, Blätter','Nr. 57 Farbe':'Rot geblümt','Nr. 58 Farbe':'Weiss, grosse Blüten','Nr. 59 Farbe':'Dunkelblau, grosse Blüten','Nr. 60 Farbe':'Bunt geblümt','Nr. 61 Farbe':'Flieder geblümt'},[]),
'634000':({'Modell':'Motiv'}, {'Modell 1':'Schädel mit Rosen','Modell 2':'Grauer Schädel','Modell 3':'Viele Schädel','Modell 4':'Bunter Schädel','Modell 5':'Dunkler Schädel mit Ketten','Modell 6':'Sensenmann','Modell 7':'Weisser Schädel','Modell 8':'Beiger Schädel','Modell 9':'Schwarzer Schädel'},[]),
'612700':({}, {'C206 Beige':'Beige','C206 Purple':'Lila','C206 Lila':'Lila'},[]),
'603300':({}, {f'A021 {a}':b for a,b in {'Schwarz':'Schwarz','Dunkelblau':'Dunkelblau','Saphirblau':'Saphirblau','Grau':'Grau','Gelb':'Gelb','Rosenrot':'Pink'}.items()},[]),
'646600':({'Ausführung':'Grösse'}, {'Nr 5 Khaki Farbe':'Khaki','Gelb / Khaki':'Dunkelkhaki','Marineblau / Blau':'Marineblau','Weiss':'Weiss, ohne Fleece','Hellkhaki 2':'Hellkhaki, weite Passform','Nr 5 Khaki 2':'Khaki, weite Passform','Dunkelkaki 2':'Dunkelkhaki, weite Passform','Marineblau 2':'Marineblau, weite Passform','Schwarz 2':'Schwarz, weite Passform'},[]),
'637300':({}, {'Gelb / Camel':'Senfgelb','Goldenes Kamel':'Goldbraun','Bohnengrün':'Türkis','Blumenkamel':'Hellbeige','Purpurblau':'Marineblau','Picklesgrün':'Salbeigrün','Tiefes Kamel':'Taupe','Algenblau':'Petrol','Kurkuma':'Kurkumagelb'},[]),
'605500':({}, {'Wolkenweiß':'Weiss','Marineblau / Blau':'Marineblau','Hellbohnengrün':'Salbeigrün','Hochwertgrau':'Hellgrau'},[]),
'618700':({'Modell':'Farbe'}, {'QL260321UHTL7S':'Hellgrau, grosser Schriftzug','QL260321W5YL8O':'Mint, grosser Schriftzug','QL260321ZRJ5ND':'Schwarz, grosser Schriftzug','QL260321WBLYQC':'Beige, grosser Schriftzug','QL260321PF0QG5':'Hellgrau, kleiner Schriftzug','QL260321D7QDF9':'Mint, kleiner Schriftzug','QL260321IFUPJV':'Schwarz, kleiner Schriftzug','QL2603211RAX8D':'Beige, kleiner Schriftzug'},[]),
'615100':({}, {'Purpurrot':'Altrosa'},[]),
'610800':({}, {'Schwarz':'Schwarz, Lochmuster','Hellbraun':'Hellbraun, Lochmuster','Braun':'Braun, schlicht','2903 Schwarz':'Schwarz, schlicht'},[]),
'618600':({}, {'Orange / Rot':'Orange'},[]),
'622400':({}, {'Tief Khaki':'Dunkelkhaki','CP Tarnung':'Camouflage Beige','Dunkle Nacht Tarnung':'Camouflage Schwarz','Python Muster Tarnung':'Camouflage Python'},[]),
'606100':({}, {'Bohnengrün':'Hellgrün','Marineblau / Blau':'Dunkelpetrol','Pink':'Ziegelrot'},[]),
'628900':({}, {'Roter Kragen':'Weinrot','Grauer Kragen':'Hellgrau','Lila Kragen':'Flieder','Dunkelgrauer Kragen':'Dunkelgrau','Tsinghua Lila Stehkragen':'Violett','Hellblauer Kragen':'Hellblau','Beiger Stehkragen':'Beige','Leuchtend orange Kragen':'Leuchtorange','Bohnengrüner Kragen':'Salbeigrün','Großer roter Kragen':'Rot','Marineblauer Kragen A':'Marineblau','Schwarzer Kragen':'Schwarz','Marineblauer Kragen B':'Marineblau, Ausführung B','Rosa Flauschmantel':'Koralle, gefüttert','Taro Lila Samtmantel':'Flieder, gefüttert','Dragon Fruit Samtjacke':'Beere, gefüttert'},[]),
'630700':({}, {'CP Tarnung':'Camouflage Beige','Digitale Tarnung':'Camouflage Digital','Ruinen Tarnung':'Camouflage Grün','Dunkle Nacht Tarnung':'Camouflage Schwarz','Python-Muster Tarnung':'Camouflage Python'},[]),
'655500':({}, {'Ink Grid':'Schwarz kariert','Brown Plaid':'Braun kariert','Fog Grid':'Graublau kariert','Starch Noodles':'Rosa gepunktet','Remember Brown':'Braun gepunktet','Remember Black':'Schwarz gepunktet','Ink Pattern':'Schwarz, Norwegermuster','White Weave':'Weiss, Norwegermuster','Frosty Branches':'Braun, Norwegermuster','First Snow':'Weiss-Blau, Schneemuster','Flower Weaving':'Rosa, Norwegermuster','White Flower':'Weiss geblümt','Ink Flower':'Schwarz geblümt','Female':'Damen','Male':'Herren'},[]),
'606700':({}, {'Sea Salt Weiß':'Weiss-Blau','Oreo Schwarz':'Schwarz','Pfirsich Rosa':'Pink','Traube Lila':'Lila','Heidelbeere Lila':'Grün-Lila','Vanille Grün':'Mint','Lotus Nebel Rot':'Beige-Rot','Eiscreme Weiß':'Weiss-Bunt','Macaron Rosa':'Türkis-Orange'},[]),
'627400':({}, {'Schwarz und Grau':'Schwarz-Grau','Hautfarbe':'Apricot','Kinder Schwarz und Grau':'Kinder, Schwarz-Grau','Kinder Saphirblau':'Kinder, Blau','Kinder Schwarz':'Kinder, Schwarz','Kinder Pink':'Kinder, Pink','Kinder Lila':'Kinder, Lila','Kinder Rot':'Kinder, Rot'},[]),
'897728':({}, {'Weiße gebrochene Nägel':'Multinocken, Weiss','Blaue gebrochene Nägel':'Multinocken, Blau','Gelbe gebrochene Nägel':'Multinocken, Gelb','Weiße Stacheln':'Stollen, Weiss','Blaue Stacheln':'Stollen, Blau','Gelbe Stacheln':'Stollen, Gelb'},[]),
'314880':({}, {'GS5968 Black Mesh':'Schwarz','GS5968 Dark Gray Mesh':'Dunkelgrau','GS5968 Black Brown Mesh':'Schwarz-Braun','GS5968 Light Gray Mesh':'Hellgrau','GS5968 White Mesh':'Weiss','GS5968 Wine Red Mesh':'Weinrot','GS5968 Orange Mesh':'Orange','Size44':'44','Size45':'45','Size46':'46','Size47':'47'},[]),
'600000':({'Modell':'Absatz'}, {'6 cm':'6 cm','7.5 cm':'7,5 cm'},[]),
'638000':({'Modell':'Sohle und Absatz'}, {'2,5cm Pelzsohle':'Veloursohle, 2,5 cm','4,5cm Pelzsohle':'Veloursohle, 4,5 cm','2,5cm Gummisohle':'Gummisohle, 2,5 cm','4,5cm Gummisohle':'Gummisohle, 4,5 cm','Schwarz':'Schwarz-Weiss','Braun':'Braun-Weiss'},[]),
'606800':({}, {'Grau':'Blaugrau','Grau-Pulver':'Grau-Rosa','Blau / Rosenrot':'Blau-Pink','Blau und Lila':'Lila-Blau','Hellgrau':'Grau'},[]),
'604500k':({}, {'Haze Blau':'Hellblau','Far Mountain Grau':'Dunkelgrau',**{str(n):f'innen {n//10} cm' for n in range(130,230,10)}},[]),
'636600':({'Farbe':'Sohle','Modell':'Absatz'}, {'Flachboden':'Draussen, durchgehend','Zweipunktboden Außen':'Draussen, geteilt','Zweipunktboden Innen':'Drinnen, geteilt','3.5 cm':'3,5 cm'},[]),
'622200':({}, {'Grün':'Neongrün','Schwarz-Weiß B':'Schwarz-Weiss','Schwarz-Gold A':'Schwarz-Gold, schlicht','Schwarz-Gold B':'Schwarz-Gold, Schriftzug','Schwarzer Regenbogen':'Schwarz-Bunt','Ping':'Rosa'},['Schwarz-Weiß A']),
'950848':({}, {'Candy Gelb':'Hellgelb','Candy Rosa':'Lachsrosa','Candy Grün':'Hellgrün','Rosa':'Pink',**{f'{a}–{a+1}':f'{a}/{a+1}' for a in range(35,47,2)}},[]),
'604500s':({'Ausführung':'Grösse'}, {'Rosenrot':'Pink','Schiefergrau':'Blaugrau'},[]),
}
def schl(h):
    if h=='leuchtende-kinderschlappen-604500':return '604500k'
    if h.endswith('604500'):return '604500s'
    return h.split('-')[-1]
off=[];n=0
for f in sorted(glob.glob(O+'*.json')):
    p=json.load(open(f,encoding='utf8'))
    if p.get('ergebnis')!='PLAN':continue
    if p.get('vonHand'):print('schon',p['handle'][-40:]);continue
    k=schl(p['handle'])
    if k not in A:off.append(p['handle']);continue
    on,wm,raus=A[k];alleW=set()
    p['varianten']=[v for v in p['varianten'] if not any(x in raus for x in v['werte'].values())]
    for v in p['varianten']:v['werte']={on.get(a,a):wm.get(b,b) for a,b in v['werte'].items()}
    for o in p['optionen']:
        o['werte']=[wm.get(x,x) for x in o['werte'] if x not in raus];o['name']=on.get(o['name'],o['name']);alleW|=set(o['werte'])
        if len(set(o['werte']))!=len(o['werte']):print('DOPPELT',p['handle'],o)
    if k in('604500s','627400'):
        for o in p['optionen']:
            if o['name']=='Grösse':o['werte'].sort(key=lambda x:float(re.match(r'\d+',x)[0]))
    fehlt=[a for a in wm if a not in raus and wm[a] not in alleW];
    if fehlt:print('nicht gefunden',p['handle'][-30:],fehlt[:8])
    kk=[tuple(v['werte'].items()) for v in p['varianten']]
    if len(set(kk))!=len(kk):print('DOPPELTE KOMBI',p['handle'])
    rest=[x for x in alleW if re.search(r'ß|[A-Z]{2}\d|\b(?:and|with|Black|White|Dark|Light|Size)\b',x)]
    if rest:print('REST',p['handle'][-30:],rest)
    p['unsicherUebersetzt']=[];p['vonHand']=True;n+=1
    if '-w' in sys.argv:json.dump(p,open(f,'w'),ensure_ascii=False)
print('angepasst',n,'ohne Zuordnung',off)
