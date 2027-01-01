import json,re
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/';K=[json.loads(l) for l in open(B+'ar_keys.jsonl',encoding='utf8')];H={};F=[]
def z(i,namen,werte,**x):
    d=K[i];n=len([a for a in str(d['k']).split('-') if a.strip()])
    for v in d['v']:
        k=(v[1] or '').strip()
        if x.get('nur') and not re.search(x['nur'],k) or x.get('ohne') and re.search(x['ohne'],k): continue
        if 'schnitt' in x: m=re.match(x['schnitt'],k);t=[a.strip() for a in m.groups()] if m else ['??'+k]
        else: t=[k] if n==1 else [a.strip() for a in k.split('-')]
        for a in t:
            if a not in werte: F.append((i,d['h'][:30],a))
    w=dict(werte)
    for v in d['v']:
        for a in ([v[1]] if n==1 else (v[1] or '').split('-')):
            if a and a.strip() in werte: w[a]=werte[a.strip()]
    H[d['h']]={**{k:v for k,v in x.items() if v},'namen':namen,'werte':w}
z(1,{'Model':'Ausführung'},{'2 silver':'Klingel einzeln, Silber','2 black':'Klingel einzeln, Schwarz','1EU with3 battery inset':'Set mit Gong (EU-Stecker) und 3 Akkus'},nur='^(2 silver|2 black|1EU with3 battery inset)$')
z(18,{'Color':'Modell'},{'Saudi Arabia Mai':'Kaaba','Set2':'Kaaba und Felsendom','Set3':'Kaaba, Felsendom und Moschee'},ohne='^Set1$')
z(24,{'Specifications':'Modell'},{**{a:f'Modell {i}' for i,a in enumerate(['Soft Silk Black','Pudding Black','Very Black Night','Cold Fog Black','Ice Crystal Black','MM01','MM06','W01','W02','W03','W04','W05','W06'],1)},'W Upgrade':'W Upgrade'},nur='W Upgrade$')
z(37,{'Style':'Ausführung','Model':'Kamera'},{'1M':'Pistolengriff, Kabel 1 m','5M':'Pistolengriff, Kabel 5 m','10M':'Pistolengriff, Kabel 10 m','A 1M':'Handgerät, Kabel 1 m','A 5M':'Handgerät, Kabel 5 m','A 10M':'Handgerät, Kabel 10 m','Dual lens':'zwei Linsen'},nur='^(A )?(1|5|10)M-Dual lens$')
z(47,{'Color':'Ausführung'},{'Set 1':'Set mit Stange und Umlenkrolle','Set 2':'Set mit Stange, Umlenkrolle und Trizepsseil','Color biceps muscle rope 70cm':'Trizepsseil 70 cm, Schwarz und Rot','Color biceps muscle rope 90cm':'Trizepsseil 90 cm, Schwarz und Rot','Double head':'Trizepsseil mit zwei Enden, Schwarz','Single head':'Zugseil mit einem Ende, Schwarz'})
z(54,{'Color':'Farbe'},{'EU':'EU','A2 lucid':'Transparent','Black':'Schwarz','Carbon fiber':'Carbon-Optik','Silver':'Silber','EVA box':'EVA-Koffer'},nur='^EU-')
z(58,{'Color':'Ausführung'},{'Type2':'Bunt, 80 Stück im Eimer','100blocks original':'Natur, 100 Stück'})
z(64,{'Color':'Modell'},{'G63 Black Knight':'Geländewagen, Schwarz matt','G63 Mairui white':'Geländewagen, Weiss','G63 Mairui black':'Geländewagen, Schwarz mit Dachträger','AMG GTR':'Sportwagen, Grau und Gelb','Flaming Horse Orange':'Geländewagen, Orange','Land Rover Defender':'Geländewagen, Grau','Defender':'Expeditionswagen, Gelb','Discovery4':'Familien-SUV, Dunkelgrau','Kuluze V2':'Geländewagen, Gelb und Weiss','Tantu 4X4 Blue':'Pick-up, Blau','Tantu 4X4 yellow':'Pick-up, Gelb'},ohne='^Benz')
z(69,{'Color':'Ausführung'},{'HGLRCLEDMINI38mm':'4 Leisten zu 38 mm mit Steuerung','HGLRCLEDLite25mm':'4 Leisten zu 25 mm mit Steuerung','LED Mini Controller':'nur Steuerung','HGLRC':'HGLRC'})
z(72,{'Style':'Ausführung','Size':'Grösse'},{'Set 1':'6 mit Löchern, 1 ohne','Set 2':'7 ohne Löcher','S':'S, 79 × 46 cm','L':'L, 94 × 46 cm'})
z(80,{'Style':'Ausführung'},{'EU':'1 Gerät mit 4 Pads','EU 6 Pads':'1 Gerät mit 6 Pads','EU 6 Pads 2pcs':'2 Geräte mit je 6 Pads','EU 6 Pads 3 pcs':'3 Geräte mit je 6 Pads'},nur='^EU')
z(82,{'style':'Ausführung'},{'Musical note pattern  30cm':'Blende mit Notenmuster, 30 cm','Musical note pattern  32cm':'Blende mit Notenmuster, 32 cm','Standard controller':'nur Steuerung mit Fernbedienung','Synchronous controller':'nur Steuerung, mit Mainboard-Anschluss'},ohne='^ROG')
z(85,{'Color':'Farbe','style':'Für Uhrengrösse'},{'Black':'Schwarz','Rose gold':'Roségold','Silver':'Silber','38-40MM':'38 und 40 mm','42-44MM':'42 und 44 mm'},schnitt=r'^(.+?)\s*-(\d+-\d+.*)$')
z(86,{'Size':'Halsumfang'},{'Brown':'Braun','20-23cm':'20 bis 23 cm','23-26cm':'23 bis 26 cm','26-29cm':'26 bis 29 cm','29-35cm':'29 bis 35 cm'},schnitt=r'^(.+?)\s*-(\d+-\d+.*)$')
z(89,{'Color':'Farbe'},{'Brown':'Braun','Pea green':'Erbsengrün','Blue':'Blau','Navy Blue':'Marineblau','Pink':'Rosa','Light Blue':'Hellblau','Orange':'Orange','48×48cm':'48 × 48 cm','48x48cm':'48 × 48 cm'})
T={}
for f,d in (('Braun',('Gao Lan Medium','Gao Lan Large','Galant Large','Gao Lan Super Large')),('Blau',('Blue High Blue Medium','Blue High Blue Large','Blue Galant Large','Blue Oversized')),('Graugrün',('Light Green High Blue Medium','Light Green High Blue Large','Light Green Extra Large','Light Green Oversized')),('Ockergelb',('Yellow High Blue Medium','Yellow High Blue Large','Yellow Galant Large','Yellow Oversized'))):
    for k,g in zip(d,('17 × 25 cm','20,5 × 27 cm','23,5 × 29,5 cm','26 × 32 cm')): T[k]=f'{f}, {g}'
z(92,{'Color':'Farbe und Grösse'},{**T,'Medium Purple Sand':'Ton'},nur='^('+'|'.join(T)+')-')
z(93,{'Color':'Farbe','Dimensions':'Grösse'},{'Gel Navy':'Marineblau, mit Gel','Blue':'Blaue Gelfläche, ohne Bezug','Gel Grey':'Grau, mit Gel','Navy':'Marineblau','Silver Grey':'Silbergrau','Gel Purple':'Violett, mit Gel','Coffee':'Braun','Beige':'Beige','Gel Beige':'Beige, mit Gel','Gel White':'Weiss, mit Gel','Purple':'Violett','50X30cm':'50 × 30 cm','50x30x10cm':'50 × 30 cm','50×30×10cm':'50 × 30 cm','60X34cm':'60 × 34 cm','60x40x11cm':'60 × 40 cm','60×40×11cm':'60 × 40 cm'},ohne='^2XGel')
z(99,{'Color':'Farbe','Size':'Grösse'},{'Red':'Rot','Wine Red':'Pink','Purple':'Violett','Black':'Schwarz','Khaki':'Khaki','Brown':'Dunkelbraun','Lake Blue':'Türkis','Sapphire Blue':'Marineblau','Gray':'Grau','Army Color':'Olivgrün','Purplish Red':'Beere','Light Purple':'Helles Violett','T1368':'Klein, 27 × 37 cm','T0989':'Mittel, 31 × 42 cm','T1377':'Gross, 33 × 47 cm'},ohne='^Purplish Red-')
z(100,{'Color':'Malvorlagen'},{'8rows of paints 8pens 1ap':'Hasen und Tiere','8rows of pigments 8pens 1pa':'Fische und Tiere','8rows of pigments 8pens 1pb':'Mädchen und Puppen','19X27CM':'19 × 27 cm','50pictures':'50 Bilder'},ohne='^8rowsof')
z(144,{'Color':'Grösse','Quantity':'Menge'},{'X2 1':'Gross, 11 × 9 cm','X2 3':'Klein, 10 × 8 cm','100pcs':'100 Stück'},nur='-100pcs$')
for f in F: print('fehlt',f)
alt=json.load(open(B+'hand_neu.json'));alt.update(H);json.dump(alt,open(B+'hand_neu.json','w'),ensure_ascii=False,indent=1);open(B+'rest_hand.csv','w').write('\n'.join(H)+'\n');print(len(H),len(F))
