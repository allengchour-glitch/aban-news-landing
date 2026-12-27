import json,re,collections
import importlib.util
def lade(n):
    s=importlib.util.spec_from_file_location(n,f'/tmp/claude-0/s/427061884732/scratchpad/gmc/{n}.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
N=lade('namen3');S=lade('schuhbasis')
def zusatz(v):
    x=re.match(r'^SD60-Romper (\d+)m$',v)
    if x:return f'Strampler, {x[1]} Monate'
    x=re.match(r'^Rice grains (\d)PCS$',v)
    if x:return f'Lichterkette, Kupfer, {x[1]} Stück'
    x=re.match(r'^Schwarz (\d+)G (?:Card )?Suit( 2Style)?$',v)
    if x:return f'Schwarz, Set mit {x[1]}-GB-Karte'+(', Ausführung 2' if x[2] else '')
    x=re.match(r'^(Weiss|Rot)-Size12\.43to43\.5$',v)
    if x:return f'{x[1]}, Grösse 43–43,5 (US 12)'
    x=re.match(r'^(\w+)-(\d\d)-Hidden heel 5cm$',v)
    if x:return f'{x[1]}, Grösse {x[2]}, verdeckter Absatz 5 cm'
    x=re.match(r'^Tiger-(\d+) to (\d+)$',v)
    if x:return f'Tiger, {x[1]}–{x[2]} Monate'
    x=re.match(r'^Triangle climbing smiley-(\w)$',v)
    if x:return f'Dreieck-Strampler, Smiley, {x[1]}'
    x=re.match(r'^Dinosaur (\d)$',v)
    if x:return f'Dinosaurier {x[1]}'
    x=re.match(r'^(\w+)-(\d\d) Herren Size$',v)
    if x:return f'{x[1]}, Grösse {x[2]}, Herren'
    x=re.match(r'^Aurora Free, (\w+), (\d+) ?(?:CM|cm)$',v)
    if x:return f'{x[1]}, {x[2]} cm'
    x=re.match(r'^Grau, Order Gross, (\d\.\d) und (\d\.\d) M Bett$',v)
    if x:return f"Grau, gross, für Bett {x[1].replace('.',',')} × {x[2].replace('.',',')} m"
    return {'16inches':'16 Zoll','Smart Eye Q5 Doppelhalterung':'Smart Eye Q5, Doppelhalterung','Grau, Rollkragen, Fleece gefüttert':'Grau, Rollkragen, mit Fleece gefüttert','New Chinese style 20mm set':'Chinesischer Stil, 20 mm, Set','Dinosaur Egg 2':'Dinosaurier-Ei 2','Sky Blau-XXXXL':'Himmelblau, XXXXL'}.get(v)
REST=json.load(open('rest.json',encoding='utf8'))
FA={'Gold':'Gold','Black':'Schwarz','Red':'Rot','Creamy White':'Cremeweiss','Orange':'Orange','White':'Weiss','Apricot':'Aprikose','Green':'Grün','Pink':'Pink','Beige':'Beige','Silver':'Silber','Brown':'Braun','Gray':'Grau','Purple':'Lila','Light Green':'Hellgrün','Rice':'Beige','Light Blue':'Hellblau','Rose Red':'Rosarot','Blue':'Blau','Khaki':'Khaki','Yellow':'Gelb','Rainbow Pin Rain Cup':'Regenbogen','Bronze Winding':'Bronze','Black Winding':'Schwarz','Black Gold Inlaid Winding':'Schwarz-Gold','Black With Red Winding':'Schwarz-Rot','Golden Winding':'Gold','White Winding':'Weiss','Leather Red':'Lederrot','Black Cotton':'Schwarz, gefüttert','White Cotton':'Weiss, gefüttert','Leather Red Cotton':'Lederrot, gefüttert','Khaki Cotton':'Khaki, gefüttert','Rice Noodles':'Beige','Beige Green':'Beige-Grün','Beige Blue':'Beige-Blau','Avocado Green':'Avocadogrün','Taro Purple':'Taro-Lila','Strawberry Powder':'Erdbeerrosa','Light Khaki':'Hellkhaki','Glitter Purple':'Glitzer Lila','Flash Powder':'Glitzer Rosa','Glitter Blue':'Glitzer Blau','Net White':'Netz, Weiss','Mesh Black':'Netz, Schwarz','Leather White':'Glatt, Weiss','Leather Black':'Glatt, Schwarz','Transparent Net White':'Netz transparent, Weiss','Brown Extra Thick':'Braun, extra dick','Pink Thickened':'Pink, extra dick','Blue Thickened':'Blau, extra dick','Matcha':'Matchagrün','Milky White Double Mesh':'Milchweiss, Doppelnetz','Gray Double Mesh':'Grau, Doppelnetz','Pink Double Mesh':'Pink, Doppelnetz','Milky White Single Mesh':'Milchweiss, einfaches Netz','Gray Single Mesh':'Grau, einfaches Netz','Pink Single Mesh':'Pink, einfaches Netz','White Leather Surface':'Weiss, glatt','White With Dual Net':'Weiss, Doppelnetz','Bunny Hemming Style':'Hase, mit Rand','Astronaut Edging':'Astronaut, mit Rand','Dinosaur Edging':'Dinosaurier, mit Rand','Bunny Drawstring':'Hase, mit Kordelzug','Astronaut Drawstring':'Astronaut, mit Kordelzug','Little Dinosaur Drawstring':'Dinosaurier, mit Kordelzug','Khaki Low Top':'Khaki, niedrig','Beige Low Cut In One Hand':'Beige, niedrig','Black And Low Upper':'Schwarz, niedrig','Khaki High Top':'Khaki, hoch','Beige High Top':'Beige, hoch','Black High Top':'Schwarz, hoch','Beige Low Cut':'Beige, niedrig','Rainbow':'Regenbogen','Strawberry':'Erdbeere','Unicorn':'Einhorn','Crown Car':'Auto mit Krone','Dinosaur':'Dinosaurier','Car':'Auto','Puppy':'Hündchen','Bear':'Bär','Antelope Brown':'Antilopenbraun','Maroon':'Kastanienbraun','Twilight Pink':'Dämmerrosa','Sand':'Sand','Wine Red':'Weinrot','Purple Leather Surface':'Lila, glatt','Purple Mesh':'Lila, Netz','Pink Leather Surface':'Pink, glatt','Pink Mesh':'Pink, Netz'}
def farbe(x):
    x=x.strip();y=re.sub(r'^(?:\d{2,5}|[A-Z]{2,4}\d+)\s+','',x);y=re.sub(r'\s+\d{3,4}$','',y);return FA.get(y)
k=lambda s:s.replace('.',',')
def schuhname(h,cj):
    if h.endswith('614200'):
        gr={'190':'28/29','200':'30/31','210':'32/33','220':'34/35','S':'35/36 (S)','M':'37/38 (M)','L':'39/40 (L)'}
        x=re.match(r'(?i)^(.*)-(?:Inner Length (\d+)mm|([SML]) Code)$',cj)
        return x and farbe(x[1]) and f'{farbe(x[1])}, Gr. {gr[x[2] or x[3]]}'
    x=re.match(r'^(Beige|Pink)-Adult (?:Model )?(\d\d) ?or (\d\d) Code$',cj)
    if x:return f'{x[1]}, Gr. {x[2]}/{x[3]} (Erwachsene)'
    x=re.match(r'^(.*)-Size (\d\d) About (\d+)mm$',cj)
    if x and farbe(x[1]):return f'{farbe(x[1])}, Gr. {x[2]} (ca. {k(str(int(x[3])/10))} cm)'.replace(',0 cm',' cm')
    x=re.match(r'(?i)^(.*)-(\d\d) To (\d\d) (?:Size|Yards) (\d+)CM$',cj)
    if x and farbe(x[1]):return f'{farbe(x[1])}, Gr. {x[2]}/{x[3]} ({x[4]} cm)'
    x=re.match(r'^(.*)-(\d\d) Yards-(Regular version|Upgraded Version)$',cj)
    if x:
        f=farbe(x[1]) or {'Camel':'Camel'}.get(x[1]);return f and f"{f}, Gr. {x[2]}, {'Standard' if x[3][0]=='R' else 'verbessert'}"
    if h.endswith('136704'):
        x=re.match(r'^(.*)-(\d) Yards?$',cj);return x and farbe(x[1]) and f'{farbe(x[1])}, Grösse {x[2]} von 3'
    c=S.cjteil(cj)
    if not c:return None
    f=farbe(c[0])
    if not f:return None
    if c[1] and c[1].isdigit() and int(c[1])>=100:return f'{f}, innen {k(str(int(c[1])/10))} cm'.replace(',0 cm',' cm')
    if c[1] and c[2]:return f'{f}, Gr. {c[1]} (innen {k(c[2])} cm)'
    if c[1]:return f'{f}, Gr. {k(c[1])}'
    return f'{f}, innen {k(c[2])} cm'
if __name__=='__main__':
    PL={p['id']:p for p in json.load(open('optplan.json',encoding='utf8'))}
    OUT={};off=[]
    V={}
    for l in open('texte.jsonl',encoding='utf8'):
        p=json.loads(l)
        if p['id'] in PL or p['productType']=='Kinderschuhe' or True:V[p['id']]=(p['handle'],p['options'],p['productType'],p['title'])
    for i,p in PL.items():
        W={(x[0],a):b for x in p['w'] for a,b in x[1]}
        for o,vals in p['alle']:
            for v in vals:
                r=W.get((o,v)) or REST.get(v) or zusatz(v)
                if r and r!=v:W[(o,v)]=r
        OUT[i]=W
    # Schuhe aus Lieferantendaten
    n=0;schuhe=0
    for l in open('verschl_cj.jsonl',encoding='utf8'):
        p=json.loads(l);h,opts,typ,titel=V[p['id']]
        if p['status']!='ACTIVE' or typ!='Kinderschuhe' or len(opts)!=1:
            if typ=='Kinderschuhe' and p['status']=='ACTIVE':print('mehrere Optionen',h,[o['name'] for o in opts])
            continue
        W={};bad=0
        for v in p['v']:
            r=v['cj'] and schuhname(h,v['cj'])
            if not r:bad+=1;off.append((h[-30:],v['t'],v['cj']));continue
            W[(opts[0]['name'],v['t'])]=r
        schuhe+=1;OUT[p['id']]={**OUT.get(p['id'],{}),**W}
    print('Schuhe',schuhe,'offen',len(off));[print('  ',o) for o in off[:40]]
    KOR=[(r'^Baumwoll-Kaschmir ','Flauschig, '),(r'^Khaki, Leder mit Kaschmirfutter$','Khaki, warm gefüttert'),(r'Fellkragen','Kunstfellkragen'),(r'^Rundhals, (\w+), Lammwolle$',r'Rundhals, \1, Teddyfutter'),(r'^Pink, Seidenbluse$','Pink, glänzend'),(r', Eisseide-Muster',', gemustert'),(r'^Leder Pink, Gr\.','Hautrosa, Gr.'),(r'^Goldenes Leder$','Gold, glatt'),(r'kleiner Diamant','kleiner Stein'),(r'^Wolfshund-Fell für die Ohren$','Ohren, Wolfsgrau'),(r'^Rot, langes Fell$','Rot, Plüschfutter'),(r'^(Gelb|Blau), lange Wolle$',r'\1, Plüschfutter'),(r'^Massivholzsockel$','Holzsockel'),(r'^Leinen, Regentropfen$','Regentropfen'),(r'^Grosser Stern XINGX$','Grosse Sterne'),(r'\bXINGX\b','Sterne'),(r'^Phnom Penh','Goldrand'),(r'Kunstkunst','Kunst')]
    for i in OUT:
        for q,b in list(OUT[i].items()):
            for x,y in KOR:b=re.sub(x,y,b)
            OUT[i][q]=b
    RAUS={'magic-academy-freizeit-rucksack-2c9b67','frauenleder-cortez-schuhe-mit-atmungsaktivem-m-600500','memory-foam-kissen-609700','soccer-shoes-broken-nail-training-schuhe-442688','herren-fussballschuhe-mit-flachen-sohlen-329856','leder-sneaker-mit-seitenreissverschluss-630000','bohmische-sommersandalen-flach-1940fa'}
    kol=[];F=[]
    for i,W in OUT.items():
        h,opts,typ,titel=V[i];ren={}
        if h in RAUS:continue
        for o in opts:
            neu=[W.get((o['name'],v),v) for v in o['values']];c=collections.Counter(x.lower() for x in neu)
            for a,x in zip(o['values'],neu):
                if c[x.lower()]>1:kol.append((h,o['name'],a,x))
            r=[[a,x] for a,x in zip(o['values'],neu) if a!=x]
            if r:ren[o['name']]=r
        if ren:F.append({'id':i,'handle':h,'titel':titel,'ren':ren})
    json.dump(F,open('final.json','w'),ensure_ascii=False)
    print('Artikel',len(F),'Werte',sum(len(r) for f in F for r in f['ren'].values()),'Kollisionen',len(kol),'in',len(set(x[0] for x in kol)))
    for x in kol:print(x)
    print('zu lang/ß/leer',[(f['handle'],b) for f in F for r in f['ren'].values() for a,b in r if len(b)>70 or 'ß' in b or not b.strip()][:5])
