# Wörtlich übersetzte Auswahlnamen -> verständliches Deutsch. Erzeugt optreg_job.json für optname.mjs
import json,re,collections
# ganze Werte
G={'Lotuswurzel-Beige':'Zartrosa','Lotuswurzel Farbe':'Zartrosa','Lotuswurzel':'Zartrosa','Lotuswurzel Rosa':'Altrosa','Lotuswurzel Lila':'Zartlila','Lotuswurzel-Lila':'Zartlila','Lotus Root Pink':'Altrosa','Haqing':'Petrol','Haqing-1Pair':'Petrol, 1 Paar','Haqing-3Pair':'Petrol, 3 Paar','Haqing-6Pair':'Petrol, 6 Paar','Marineblaublau':'Marineblau','Zauberfarbe':'Regenbogen-Metallic','Optic Leinen':'Naturweiss','Kirschblütenpuder':'Kirschblütenrosa','Lochblau':'Pfauenblau','Samt Lochblau':'Samt, Pfauenblau','Smalt':'Jeansblau','Bohnenpaste':'Altrosa','Gesüsste Bohnenpaste':'Altrosa','Bohnenpaste Lila':'Altrosa-Lila','Reis':'Beige','Abzeichenblau':'Marineblau','Blumengrau':'Grau meliert','Helles Blumengrau':'Hellgrau meliert','Fruchtgrün':'Apfelgrün','Schwärzlichgrün':'Schwarzgrün','Hellschwarz':'Anthrazit','Dunkelschwarz':'Tiefschwarz','Puderweiss':'Rosa-Weiss','Warmlicht':'Warmweisses Licht','Weisslicht':'Kaltweisses Licht','Neutrallicht':'Neutralweisses Licht','Dreifarbenlicht':'Drei Lichtfarben','Dreifarbiges Licht':'Drei Lichtfarben','Dreifarbiges Dimmen':'Drei Lichtfarben, dimmbar','Gunmetal':'Metallic-Grau','Gunmetal Grau':'Metallic-Grau','Gunmetal-Grau':'Metallic-Grau','Gunmetal Schwarz':'Metallic-Schwarz','Waffengrau':'Metallic-Grau','Vollgold':'Ganz goldfarben','Voll Gold':'Ganz goldfarben','Voll Schwarz':'Ganz schwarz','Rein Schwarz':'Ganz schwarz','Reines Schwarz':'Ganz schwarz','Reines Weiss':'Ganz weiss','Batteriemodelle':'Mit Batterie','Farbabstimmung':'Mehrfarbig','Tiefkaffee':'Dunkelbraun','Tiefes Kaffee':'Dunkelbraun','Tiefe Holzmaserung':'Dunkle Holzmaserung','Tiefes Holzmaserung':'Dunkle Holzmaserung','Flache Holzmaserung':'Helle Holzmaserung','Grüne Ruinen':'Tarnmuster Grün','Ruinen Grün':'Tarnmuster Grün','Milan':'Milanaise-Band','Skin':'Hautfarben','Jujube':'Weinrot','Jujube Rot':'Weinrot','Fluoreszierendes Grün':'Neongrün','Fluoreszierendes Gelb':'Neongelb','Fluoreszierendes Pink':'Neonpink','Fluoreszierendes Rot':'Neonrot','Fluoreszierendes Orange':'Neonorange','Konventionell':'Standard','Pink Conventional':'Pink, Standard','Conventional-Pink':'Pink, Standard','Conventional Apricot':'Aprikose, Standard','Pendant Box':'Box für Anhänger','Pendant box':'Box für Anhänger','Pendant Included':'Mit Anhänger','No Pendant':'Ohne Anhänger','Gelblich Braun':'Gelbbraun','Sansha':'Wüsten-Tarnmuster','Sansha Tarnung':'Wüsten-Tarnmuster','Sansha Tarnmuster':'Wüsten-Tarnmuster','Sansha-Camouflage':'Wüsten-Tarnmuster','Sansha-Tarnung':'Wüsten-Tarnmuster','Sansha Farbe':'Wüsten-Tarnmuster','Hemp':'Hanffarben','Hanf':'Hanffarben','Knopfstil':'Mit Tasten','Fernbedienungstyp':'Mit Fernbedienung','Hellweiss':'Weiss','Tiefes Weltraumgrau':'Dunkles Spacegrau','Tiefes Purpurblau':'Dunkles Violettblau','Tiefes Tintenblau':'Dunkles Tintenblau','Tiefes Waldgrün':'Dunkles Waldgrün','Python Muster Schwarz':'Schlangenmuster, schwarz','Schwarz Python Muster':'Schlangenmuster, schwarz','Schwarz-Python-Muster':'Schlangenmuster, schwarz','Schlamm-Python-Muster':'Tarnmuster, schlammfarben','Schwarz Python':'Tarnmuster, schwarz','Python Schwarz':'Tarnmuster, schwarz'}
# Teilstücke, Reihenfolge zählt
def pf(m):
    k=float(m.group(1).replace(',','.'))*0.4536
    return (f'{k:.1f}'.replace('.',',') if k<5 else str(round(k)))+' kg'
RG=lambda m:(', '+m.group(1).strip(' ,')) if m.group(1).strip(' ,') else ''
T=[(r'\bGunmetal[ -]Grau\b','Gunmetal'),(r'^Gunmetal Rahmen','Rahmen Metallic-Grau'),(r'^Gunmetal-(Schwarz|Weiss|Rot|Eisblau|Tiefblau)$',r'Metallic-Grau mit \1'),(r'^Gunmetal-Farbe$','Metallic-Grau'),(r'\bGunmetal\b','Metallic-Grau'),(r'\bWaffengrau\b','Metallic-Grau'),
(r'^Vollgold und (.+)$',r'Ganz goldfarben und \1'),(r'^Vollgold (.+)$',r'Ganz goldfarben, \1'),(r'^(.+?)[ ,·]+Vollgold$',r'\1, ganz goldfarben'),(r'^(.+?),? Vollgold (.+)$',r'\1, ganz goldfarben, \2'),
(r'\b[Mm]it Goldgehäuse(.*)$',lambda m:'mit goldfarbenem Gehäuse'+RG(m)),(r'^Goldgehäuse und (.+)$',r'Goldfarbenes Gehäuse und \1'),(r'^Goldgehäuse(.*)$',lambda m:'Goldfarbenes Gehäuse'+RG(m)),(r'^(.+?),? Goldgehäuse(.*)$',lambda m:m.group(1)+', goldfarbenes Gehäuse'+((', '+m.group(2).strip(' ,')) if m.group(2).strip(' ,') else '')),
(r'\bEinzelliner\b','ohne Winterfutter'),(r'^Kühles Weisslicht$','Kaltweiss'),(r'^Helles Weisslicht$','Helles Weiss'),(r'^Monochrom(?:es)? (Warm|Weiss)licht$',lambda m:'Nur '+{'Warm':'warmweiss','Weiss':'kaltweiss'}[m.group(1)]),(r'(Warm|Weiss)licht Immer Hell',lambda m:{'Warm':'Warmweiss','Weiss':'Kaltweiss'}[m.group(1)]+', Dauerlicht'),(r'^(Kleine \w+) Warmlicht Stil$',r'\1, warmweiss'),(r'^LED-(Warm|Weiss)licht$',lambda m:'LED '+{'Warm':'warmweiss','Weiss':'kaltweiss'}[m.group(1)]),
(r'\bWarmlicht\b','warmweiss'),(r'\bWeisslicht\b','kaltweiss'),(r'\bNeutrallicht\b','neutralweiss'),(r'\bDreifarbenlicht\b','drei Lichtfarben'),(r'\b(\d+(?:[.,]\d)?) ?[wW] (warmweiss|kaltweiss|neutralweiss|drei Lichtfarben)',r'\1 W, \2'),
(r'^(\d+)Rosa Bohnenpaste$',r'\1 Altrosa'),(r'^Edelsamt Bohnenpaste$','Edelsamt, Altrosa'),(r'^Bohnenpaste, (.+)$',r'Altrosa, \1'),(r'^(.+?)-Inner length ?(\d+)(?: ?cm)?$',r'\1, Innenlänge \2 cm'),(r'^Inner length ?(\d+)(?: ?cm)?$',r'Innenlänge \1 cm'),(r'\bInner Circumference (\d+) ?CM ?(\d+)$',r'Grösse \2, Innenumfang \1 cm'),(r'\b(\d{1,3}(?:[.,]\d)?) Pfund\b',pf)]
J=[];Z=collections.Counter();DOP=[]
for l in open('frisch2.jsonl',encoding='utf8'):
    d=json.loads(l)
    if not d.get('handle'):continue
    for o in d['options']:
        A=[v['name'] for v in o['optionValues']];w={}
        for a in A:
            n=G.get(a)
            if not n:
                n=a
                for r,q in T:n=re.sub(r,q,n)
                n=re.sub(r'\s{2,}',' ',n).strip(' ,')
                if n!=a:n=n[0].upper()+n[1:]
            if n!=a:
                if a=='Marineblaublau' and 'marineblau' in {x.lower() for x in A}:n='Dunkelblau'
                if n.lower() in {x.lower() for x in A if x!=a}|{x.lower() for x in w.values()}:DOP.append((d['handle'],a,n));continue
                w[a]=n;Z[(a,n)]+=1
        if w:J.append({'h':d['handle'],'opt':o['name'],'w':w})
json.dump(J,open('optreg_job.json','w'),ensure_ascii=False)
print(len(J),'Artikel',sum(Z.values()),'Werte; doppelt',len(DOP))
print('DOPPELT',DOP[:25])
print('\n'.join(f'{a} -> {n} ×{c}' for (a,n),c in Z.most_common() if a not in G))
