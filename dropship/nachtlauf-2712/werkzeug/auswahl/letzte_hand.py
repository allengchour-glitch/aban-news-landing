import json,re
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/';D={}
for f in ('k15a.jsonl','k15b.jsonl','k15c.jsonl'):
    for l in open(B+f,encoding='utf8'): d=json.loads(l);D[d['h']]=d
H={};F=[]
def z(vor,namen,werte,**x):
    h=[a for a in D if a.startswith(vor)];assert len(h)==1,(vor,h);d=D[h[0]];n=len([a for a in d['k'].split('-') if a.strip()]);ben=0
    for v in d['v']:
        k=v[1].strip()
        if x.get('nur') and not re.search(x['nur'],k) or x.get('ohne') and re.search(x['ohne'],k): continue
        ben+=1;t=[a.strip() for a in re.match(x['schnitt'],k).groups()] if 'schnitt' in x else ([k] if n==1 else [a.strip() for a in k.split('-')])
        for a in t:
            if a not in werte: F.append((h[0][:30],a))
    H[h[0]]={**{k:v for k,v in x.items() if v},'namen':namen,'werte':werte};print(h[0][:50],ben)
z('armbanduhr-mit-doppel',{'Color':'Farbe','Style':'Modell'},{'Black Authentic Leather Blue':'Schwarz, Zifferblatt Blau','Black Authentic Leather Gold':'Schwarz, Zifferblatt Schwarz','Brown Leather And Blue Surface':'Braun, Zifferblatt Blau','Brown Leather Black Surface':'Braun, Zifferblatt Schwarz','Brown Leather Gold Surface':'Braun, Zifferblatt Gold','Brown Leather White Surface':'Braun, Zifferblatt Weiss','Male Style':'Herrenmodell, gross','Female Style':'Damenmodell, klein'})
z('herren-chronograph',{'Color':'Farbe'},{'2383J Gold':'Gold','2383JH Gold Black Chain':'Schwarz mit goldenen Zeigern','2383Y Silver':'Silber','2383YH Silver Black Chain':'Schwarz mit silbernen Zeigern'})
z('sternenhimmel-projektor',{'Color':'Ausführung','style':'Anschluss'},{'Black':'Bausatz, warmweisses Licht','New Talent does not rotate':'Dreifarbig, in vier Stufen dimmbar','USB':'USB'})
z('drahtloser-beamer',{'Specifications':'Speicher','Electrical outlet':'Stecker'},{'2G Plus 16g':'2 GB RAM, 16 GB Speicher','4G Plus 32g':'4 GB RAM, 32 GB Speicher','EU':'EU'},nur='-EU$')
z('aroma-diffuser-holzoptik-400ml',{'Color':'Farbe','Style':'Ausführung'},{'Deep wood grain':'Dunkles Holz','Light wood grain':'Helles Holz','EU':'ohne WLAN','EU WiFi':'mit WLAN'},nur='-EU( WiFi)?$')
z('edelstahl-armreif-couleur',{'Color':'Farbe','style':'Buchstabe'},{'Silver':'Silberfarben','Rose Gold':'Roségoldfarben','Gold':'Goldfarben',**{a:a[0] for v in D[[x for x in D if x.startswith('edelstahl-armreif-couleur')][0]]['v'] for a in [v[1].split('-')[1].strip()]}})
z('kuhlmatte',{'Color':'Farbe','Size':'Grösse','quantity':'Menge'},{'Blue':'Blau','Gray':'Hellgrau','Pink':'Rosa','Brown':'Braun','Grey':'Dunkelgrau mit Rand','Dark Brown':'Dunkelbraun mit Rand','XS':'XS, 40 × 30 cm','S':'S, 50 × 40 cm','M':'M, 62 × 50 cm','L':'L, 70 × 55 cm','XL':'XL, 100 × 75 cm','XXL':'XXL, 150 × 100 cm','1PCS':'1 Stück'},nur='^(Blue|Gray|Pink|Brown|Grey|Dark Brown)-.*-1PCS$')
z('glitzer-armband',{'Color':'Farbe','Size':'Für Uhrengrösse','style':'Ausführung'},{'Black':'Schwarz','Gold':'Gold','Rose Gold':'Roségold','Silver':'Silber','38mm':'38 mm','40mm':'40 mm','42mm':'42 mm','44mm':'44 mm','Strap only':'nur Armband','Strap and case':'Armband und Gehäuserahmen'},nur='^(Black|Gold|Rose Gold|Silver)-')
N='Schwarzblau;Aubergine;Dunkelblau;Petrolblau;Dunkelpetrol;Dunkelgrau;Graugrün;Blaugrau;Grauviolett;Mauve;Beere;Altrosa dunkel;Marineblau;Weinrot;Himbeerrot;Rot;Hellrot;Pink;Rostrot;Flieder;Taubengrau;Jeansblau;Hellblaugrau;Hellblau;Himmelblau;Altrosa;Rosa;Hellrosa;Rosa kühl;Rotbraun;Braun;Rosa kräftig;Rosabraun;Taupe;Sand;Hellgrau;Silbergrau;Grau;Weiss;Reinweiss;Violettgrau schimmernd;Bronze schimmernd;Blaugrau schimmernd;Dunkelbraun'.split(';');assert len(N)==44
z('kunstleder-fur-taschen',{'Color':'Typ','Dimensions':'Farbe laut Farbkarte'},{'B288':'B288',**{f'Color{i}':f'{i} {n}' for i,n in enumerate(N,1)}})
P={'C Blue':'Hellblau mit Mond und Sternen','A Pink':'Pink und Hellblau','Gray':'Graublau','A Yellow':'Gelb und Braun','A white':'Weiss','Purple':'Flieder und Pink','Blue':'Hellblau und Pink','D Purple':'Flieder','A green':'Hellgrün','B Purple':'Violett','C Pink':'Koralle','Sky blue':'Himmelblau','G Pink':'Pink und Dunkelgrau','B Blue':'Blau mit Wolken','H Pink':'Pink mit Punkten','Green':'Grün','B Yellow':'Apricot','C Purple':'Flieder und Hellblau','Dark purple':'Dunkelviolett','A gray':'Hellgrau','E Blue':'Hellblau und Weiss','E Pink':'Rosa und Hellblau','C Yellow':'Gelb','F Pink':'Rosa und Violett','Orange':'Orange','Blue grey':'Hellgrau und Dunkelblau','B white':'Cremeweiss','J Pink':'Rosa mit Wolken','B Pink':'Hellrosa','Red':'Pinkrot','Brown':'Braun','Dark gray':'Dunkelgrau und Hellblau','D gray':'Hellgrau und Weiss','B gray':'Hellgrau und Rosa','F blue':'Türkis mit Hasen'}
z('u-form',{'Color':'Farbe','style':'Gewicht'},{**P,'1.5kg':'1,5 kg'},nur='^('+'|'.join(P)+')-1\\.5kg$')
for f in F: print('fehlt',f)
fehl=[k for k in P if k+'-1.5kg' not in {v[1] for v in D['u-form-schwangerschaftsschlafkissen-e880a0']['v']}];print('Kissen nicht beim Lieferanten:',fehl)
alt=json.load(open(B+'hand_neu.json'));alt.update(H);json.dump(alt,open(B+'hand_neu.json','w'),ensure_ascii=False,indent=1);open(B+'letzte.csv','w').write('\n'.join(H)+'\n');print(len(H),len(F))
