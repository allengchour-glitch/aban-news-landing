# 62 Stoffe: Name mit Stückgrösse, Text, Datenliste. python3 hl/stoff_bau.py -> stoff_sa.json
import json,re
H=open('hl/stoff_ohne.txt').read().split();C={}
for l in open('hl/stoff_cj.jsonl',encoding='utf8'):
    d=json.loads(l);C[d['h']]=d
B='100 % Baumwolle';T='Baumwolle in Köperbindung (Twill)';LB='Leinen und Baumwolle';NAEH='Er eignet sich für Bettwäsche, Kissen, Vorhänge und Kleider.';FEST='Der feste Stoff passt für Taschen, Kissen, Vorhänge und Tischdecken.'
U='Die Länge des Stücks nennt der Hersteller nicht. Frag uns vor dem Kauf, wir klären das für dich.'
# Nr: (Name, Länge, Breite, Material, Satz)
D={0:('Baumwollstoff mit Koi-Karpfen und Golddruck, 1 m × 150 cm','1 m','150 cm','dicke Baumwolle','Karpfen und Wellen in Gold, Rot und Blau auf dunklem Grund, im japanischen Stil. Er passt für Taschen, Kissen und Jacken.'),
1:('Bestickter Netzstoff mit 3D-Blüten, 4,6 m × 130 cm','4,6 m (5 Yards)','130 cm','Netzstoff, bestickt','Aufgestickte Blütenranken stehen leicht vom feinen Netz ab. Der Stoff ist für festliche Kleider und Schleier gedacht, darunter brauchst du ein Futter.'),
2:('Leinen-Baumwoll-Stoff, bedruckt, 10 m × 150 cm, 12 Motive','10 m','150 cm','55 % Leinen, 45 % Baumwolle',FEST),
3:('Leinen-Baumwoll-Stoff mit Farbstreifen, 10 m × 150 cm','10 m','150 cm','55 % Leinen, 45 % Baumwolle',FEST),
4:('Weihnachtsstoff aus Baumwolle, 10 m × 160 cm, vier Muster','10 m','160 cm',T,'Weihnachtsmänner oder Schneemänner auf Rot oder Blau, für Tischdecken, Säckchen und Kissen.'),
5:('Baumwollstoff mit kleinen Blütenzweigen, 10 m × 160 cm','10 m','160 cm',T,NAEH),
6:('Baumwollstoff mit Tierköpfen im Japan-Stil, 10 m × 160 cm','10 m','160 cm',T,'Katzen und Hunde als gezeichnete Köpfe, gross oder klein gemustert. Er passt für Taschen, Vorhänge und Kissen.'),
7:('Baumwollstoff mit Karos, Rosen oder Blüten, 10 m × 160 cm','10 m','160 cm',T,NAEH),
8:('Baumwollstoff mit Alphabet und Tieren, 10 m × 160 cm','10 m','160 cm',T,'Bunte Buchstaben mit dem passenden englischen Tier, schön für Bettwäsche und Kissen im Kinderzimmer.'),
9:('Leinen-Baumwoll-Stoff mit Zweigen und Blüten, 10 m × 155 cm','10 m','155 cm','55 % Leinen, 45 % Baumwolle',FEST),
10:('Unifarbener Baumwollstoff für Taschen, drei Farben',None,None,'Baumwolle, einfarbig','Kräftiger Stoff für Taschen, Hüte, Kissen und Polster.'),
11:('Baumwollstoff mit Vichy-Karo, 10 m × 160 cm, 15 Farben','10 m','160 cm',T,NAEH),
12:('Baumwollstoff mit Tiermotiven, 10 m × 160 cm, sechs Muster','10 m','160 cm',T,'Gezeichnete Tiere für Bettwäsche, Vorhänge und Kissen im Kinderzimmer.'),
13:('Geblümter Baumwollstoff, 10 m × 160 cm, sechs Farben','10 m','160 cm',T,NAEH),
14:('Baumwollstoff mit Blumen in Lila oder Rosa, 10 m × 160 cm','10 m','160 cm',T,NAEH),
15:('Baumwollstoff mit Dinosauriern, 10 m × 160 cm','10 m','160 cm',T,'Gezeichnete Dinosaurier für Bettwäsche, Vorhänge und Kissen im Kinderzimmer.'),
16:('Elastischer Baumwollstoff mit Blumen, 1 m × 150 cm','1 m','150 cm','Baumwoll-Popeline, leicht dehnbar','Dichtes Blumenmuster in Blau, Türkis und Gelb, für Blusen, Hemden und Kleider.'),
17:('Baumwollstoff mit Herzen oder Punkten, 10 m × 160 cm','10 m','160 cm',T,'Weiss mit bunten Herzen oder Beige mit Punkten und feinen Strichen. '+NAEH),
18:('Baumwollstoff mit Streublumen, 10 m × 160 cm','10 m','160 cm',T,NAEH),
19:('Chiffonstoff mit Golddruck, 1 m × 148 cm, drei Farben','1 m','148 cm','100 % Polyester','Leichter, durchscheinender Stoff mit goldenem Blütendruck, für Tücher, Röcke und Blusen.'),
20:('Geblümter Baumwollstoff, 20 m × 160 cm, vier Farben','20 m','160 cm','100 % Baumwolle, 90 g/m²','Ein grosses Stück für mehrere Kleider, Vorhänge oder Bettwäsche.'),
21:('Baumwollstoff mit Hasen, Tannen oder Blättern, 10 m × 160 cm','10 m','160 cm',T,NAEH),
22:('Baumwollstoff im Japan-Stil, 50 × 145 cm, neun Motive','50 cm','145 cm','Baumwolle (über 91 %)','Ein Stück reicht für ein Täschchen, ein Kissen oder Patchwork. Zuerst wählst du das Motiv, dann die Farbe.'),
23:('Wax-Stoff mit geometrischem Muster, 5,5 m lang','5,5 m (6 Yards)',None,'Baumwolle, im Batikverfahren gefärbt','Leuchtender Stoff im afrikanischen Stil für Kleider, Röcke und Tischdecken.'),
24:('Reflektierender Stoff in Silber, rund 45 × 135 cm','rund 45 cm','135 cm','Polyester, reflektierend','Im Licht schillert der silberne Stoff in Regenbogenfarben. Er passt für Kostüme, Taschen und Besätze.'),
25:('Baumwollstoff mit Blumen, 50 × 235 cm, überbreit','50 cm','235 cm',B,'Durch die Breite von 235 cm sparst du dir bei Bettwäsche die Naht in der Mitte. Für längere Stücke bestelle mehrere und frag uns vorher, ob sie am Stück kommen.'),
26:('Wax-Stoff mit Schwalben auf Streifen, 5,5 m × 110 cm','5,5 m (6 Yards)','110 cm',B,'Leuchtend grüne Ovale mit dunklen Schwalben auf grauen Streifen, im afrikanischen Stil.'),
27:('Baumwollstoff mit Tieren in Heissluftballons, 91 × 110 cm','91 cm (1 Yard)','110 cm','100 % Baumwolle, 110 g/m²','Hunde und Katzen schweben im Ballon durch die Wolken, für Kinderkleider und Patchworkdecken.'),
28:('Stoff mit 3D-Blumenrelief, 1 m lang, vier Farben','1 m',None,'95 % Polyester, 5 % Elasthan','Die Blumen stehen leicht vom Stoff ab. Er ist dehnbar und passt für Kleider, Röcke und Oberteile.'),
29:('Jacquard-Strickstoff mit Rauten, 165 cm breit, 1 bis 4 m',None,'165 cm','97 % Polyester, 3 % Elasthan','Dehnbarer Strickstoff mit grafischem Muster. Die Länge wählst du selbst: 1, 2, 3 oder 4 m.'),
30:('Leinen-Baumwoll-Stoff mit Blütendolden, 10 m × 155 cm','10 m','155 cm',LB,FEST),
31:('Baumwollstoff mit Cowboy-Motiven, 45 cm Länge','45 cm (halber Yard)',None,B,'Cowboy-Kinder im Stil alter Bilderbücher, für Taschen, Kissen und Patchwork.'),
32:('Leinen-Baumwoll-Stoff, bedruckt, 10 m × 155 cm, neun Motive','10 m','155 cm',LB,FEST),
33:('Fester Köperstoff aus Polyester, 1 Yard (91 cm), fünf Farben','91 cm (1 Yard)',None,'100 % Polyester','Robuster, melierter Stoff für Taschen, Rucksäcke und Bezüge.'),
34:('Baumwollstoff mit Karussell und Ballons, vier Farben',None,None,'Baumwolle (über 91 %)','Karussell, Heissluftballons und Figuren wie aus dem Bilderbuch, für Röcke, Kissen und Kindersachen.'),
35:('Baumwollstoff mit Märchenmotiven, drei Farben',None,None,'Baumwolle (über 91 %)','Viele kleine Bilder mit Schlössern, Tieren und Figuren, für Kinderkleider und Kissen.'),
36:('Korkstoff mit Kachelmuster, 1 m × 137 cm','1 m','rund 137 cm','dünner Kork auf Stoff',"Bedruckt mit Kacheln voller Blüten und Ornamente. Du nähst daraus Taschen und Etuis oder beziehst kleine Möbel."),
37:('Korkstoff mit geometrischem Muster, 1 m × 137 cm','1 m','rund 137 cm','dünner Kork auf Stoff','Feines Muster aus Rauten, Rechtecken und kleinen Quadraten, für Taschen, Gürtel und Etuis.'),
38:('Baumwollstoff mit Dinos in Grau oder Beige, 10 m × 160 cm','10 m','160 cm',T,'Bunte Dinosaurier für Bettwäsche, Vorhänge und Kissen im Kinderzimmer.'),
39:('Brokatstoff mit Drachenmuster, 1 m × 150 cm, 18 Farben','1 m','150 cm','Brokat aus Kunstseide','Glänzender Brokat mit Drachen und Wolken im chinesischen Stil, für Kostüme, Kissen und Tischläufer.'),
40:('Baumwollstoff mit roten Rosen und Rauten, 10 m × 235 cm','10 m laut Packliste','235 cm',T,'Kleine rote Rosen in einem feinen Rautengitter. Durch die Breite von 235 cm passt er gut für Bettwäsche.'),
41:('Baumwollstoff mit Waldtieren oder Blüten, 10 m × 160 cm','10 m','160 cm',T,'Reh, Fuchs und Eichhörnchen oder kleine Blüten als passender zweiter Stoff.'),
42:('Baumwollstoff mit Hasen, 10 m × 160 cm, zwei Muster','10 m','160 cm',T,'Hasen zwischen Blättern oder ein Hase auf blauen Streifen, für Bettwäsche und Kissen im Kinderzimmer.'),
43:('Korkstoff mit Meerjungfrauen, 1 m × 137 cm','1 m','rund 137 cm','dünner Kork auf Stoff','Gezeichnete Meerjungfrauen auf Korkgrund, für Taschen, Etuis und Gürtel.'),
44:('Baumwollstoff mit Blumen in Rosa und Grün, 50 × 145 cm','50 cm','145 cm','Baumwolle','Dichtes Blumenmuster in Rosa, Grün und Hellblau, für Tücher, Kissen und Täschchen.'),
45:('Baumwollstoff mit Blättern und Beeren, 1 m × 145 cm','1 m','145 cm',B,'Feines Muster aus Blättern und Beeren, für Blusen, Kleider und Kissen.'),
46:('Baumwollstoff mit roten Beeren, 1 m × 110 cm','1 m','110 cm',B,'Runde Beeren in Rot, Rosa und Orange auf dunklem Grund, für Etuis, Kissen und Blusen.'),
47:('Karostoff aus Wollmischung, 1 m × 145 cm, fünf Farben','1 m','145 cm','40 % Wolle, 60 % Kunstfaser','Dicker Karostoff mit rund 920 g/m, für Jacken, Mäntel, Röcke und Decken.'),
48:('Musselin mit blauem Landschaftsmuster, 90 × 110 cm','90 cm','110 cm','Baumwollmusselin','Ländliche Szenen in Blau auf hellem Grund, wie auf altem französischem Dekostoff.'),
49:('Baumwollstoff mit Mohnblumen, Blau und Rot, 1 m × 110 cm','1 m','110 cm',B,'Dichtes Muster aus roten Blüten und blauen Blättern, für Kleider, Blusen und Kissen.'),
50:('Jacquardstoff mit Struktur, 1 m × 145 cm, drei Farben','1 m','145 cm','100 % Polyester','Ton in Ton gemustert, das Muster setzt sich im Licht vom Grund ab. Für Kleider und Röcke.'),
51:('Baumwollstoff mit Hasen oder Punkten, 10 m × 160 cm','10 m','160 cm',T,'Kleine Hasen in Kleidern oder Punkte, für Bettwäsche und Kissen im Kinderzimmer.'),
52:('Baumwollstoff mit Tupfen, 10 m × 160 cm, 18 Farben','10 m','160 cm',T,NAEH),
53:('Baumwollstoff mit Kirschblüten oder Koi, 1 m × 150 cm','1 m','150 cm','Baumwolle mit Golddruck','Goldene Blüten oder Karpfen auf kräftigem Grund, für Taschen, Kissen und Kimonos.'),
54:('Baumwollstoff mit Spielzeug-Motiven, 45 × 110 cm','45 cm (halber Yard)','110 cm','Baumwolle','Kreisel, Bälle und Teddys im Stil alter Kinderbücher, für Täschchen und Patchwork.'),
55:('Netzstoff mit goldener Blätterstickerei, 1 Yard (91 cm)','91 cm (1 Yard)',None,'Netzstoff mit Stickerei und Pailletten','Feiner Netzstoff mit gestickten Blättern und Pailletten für festliche Kleider. Der Hersteller schneidet je Farbe erst ab 5 Yards: Bestelle darum mindestens 5 Stück derselben Farbe.'),
56:('Schwarzer Kleiderstoff aus Polyester, 1 m × 173 cm','1 m','173 cm','100 % Polyester','Glatter schwarzer Stoff für Kleider, Roben und Umhänge.'),
57:('Wax-Stoff mit Blumen und Vögeln, 5,5 m lang','5,5 m (6 Yards)',None,'bedruckter Stoff, im Batikverfahren gefärbt','Kräftiges Muster in Violett, Gelb und Grün im afrikanischen Stil, für Kleider und Röcke. Kein beschichtetes Wachstuch.'),
58:('Stretchstoff mit Satinglanz in Beige zum Selbernähen',None,None,'90 % Polyester, 10 % Elasthan','Dehnbarer Stoff mit leichtem Glanz, aus dem du Kleider oder Hosen nähst.'),
59:('Stretch-Samt, 1 m lang, 37 Farben','1 m',None,'100 % Polyester (Mikrofaser), 240 g/m²','Weicher, dehnbarer Samt mit leichtem Glanz, für Kleider, Kostüme, Kissen und Tischdeko.'),
60:('Spitzenstoff mit Blumenstickerei, 145 cm breit',None,'145 cm','100 % Polyester, bestickt','Durchscheinender Stoff mit gestickten Blumen für Kleider und Oberteile, darunter brauchst du ein Futter.'),
61:('Wax-Stoff mit grafischem Muster, 5,5 m × 115 cm','5,5 m (6 Yards)','115 cm',B,'Kräftige Farben im afrikanischen Stil, für Kleider, Röcke und Tischdecken.')}
W={11:{'Farbe':{'Grossrot':'Leuchtend Rot','Tiefwassergrün':'Petrolgrün','Hellwassergrün':'Hellgrün'}},
14:{'Farbe':{'Lila A':'Bunte Blumen, Lila','Rosa A':'Bunte Blumen, Rosa','Rosa B':'Weisse Blüten auf Rosa','Lila B':'Weisse Blüten auf Flieder'}},
35:{'Farbe':{'Pink Basis':'Grund Rosa','Beige Basis':'Grund Beige','Gelb Basis':'Grund Gelb'}},
39:{'Farbe':{'Gross Rot':'Leuchtend Rot','Kaffeebraun / gold':'Kaffeebraun / Gold','Rot / gold':'Rot / Gold','Schwarz Rot2':'Schwarz / Dunkelrot','Schwarz / gold':'Schwarz / Gold','Rot / Schwarz / gold':'Rot / Schwarz / Gold','Ton Gold 3 Farben':'Goldtöne, dreifarbig','Ton Gold Kaffee':'Gold / Kaffeebraun','Ton Gold':'Gold, Ton in Ton','Marineblau Gold':'Marineblau / Gold','Marineblau Silber':'Marineblau / Silber'}},
41:{'Farbe':{'Grün A':'Waldtiere, Grün','Rosa A':'Waldtiere, Rosa','Rosa B':'Kleine Blüten auf Rosa','Grün B':'Kleine Blüten auf Mint'}},
42:{'Farbe':{'Version A':'Hasen und Blätter, Weiss','Version B':'Hase auf blauen Streifen'}},
1:{'Farbe':{'Weiss Ohne Perlen':'Weiss, ohne Perlen'}},
53:{'Farbe':{'Tiefrot Kirschblüte':'Kirschblüten auf Dunkelrot','Tiefblau Kirschblüte':'Kirschblüten auf Dunkelblau','Koi Schwarz':'Koi auf Schwarz'}},
52:{'Farbe':{'Schwarz mit weissen Punkten1':'Weiss mit schwarzen Punkten','Grau mit weissen Punkten1':'Weiss mit grauen Punkten','Grün mit weissen Punkten1':'Weiss mit hellgrünen Punkten','Hellgrün mit weissen Punkten':'Mint mit weissen Punkten','Rosa mit weissen Punkten':'Pink mit weissen Punkten','Rosa mit weissen Punkten1':'Weiss mit rosa Punkten','Rot mit weissen Punkten1':'Weiss mit roten Punkten','Tibetgrün mit weissen Punkten':'Marineblau mit weissen Punkten','Wassergrün mit weissen Punkten':'Türkis mit weissen Punkten','Wassergrün mit weissen Punkten1':'Weiss mit türkisen Punkten','Weiss mit grünen Punkten':'Grün mit weissen Punkten','Gelb mit weissen Punkten1':'Weiss mit gelben Punkten'}}}
O=[];N=json.load(open('hl/neue_namen.json'));s=set()
for i,h in enumerate(H):
    t,L,Br,M,z=D[i];assert 24<=len(t)<=62,(i,len(t),t);assert t not in s;s.add(t)
    g=(C[h].get('v') or [[0,0]])[0][1]
    if L and Br:a=f'Du bekommst ein Stück von {L.split(" (")[0].replace(" laut Packliste","")} Länge und {Br.replace("rund ","")} Breite.'
    elif L:a=f'Du bekommst ein Stück von {L.split(" (")[0]} Länge. Die Breite nennt der Hersteller nicht.'
    elif i==29:a=''
    else:a=U
    p=[f'Material: {M}']
    if L or Br:p.append('Masse laut Hersteller: '+' × '.join(x for x in (L and 'Länge '+L,Br and 'Breite '+Br) if x))
    if g and i not in(27,29,59):p.append(f'Gewicht: rund {g} g' if g<1000 else f'Gewicht: rund {g/1000:.1f} kg'.replace('.',','))
    p.append('Lieferumfang: 1 Stoffstück, Deko und Lineal auf den Fotos gehören nicht dazu')
    x={'h':h,'t':t,'zus':(z+' '+a).strip(),'p':p,'tplus':['sort-naehen','sort-stoffe-meterware'],'pw':r'Abmessung|Ausführung:|Breite|[Ll]änge|breit|Dichte|Garn|Gewicht|g/m|Meter|Material|Zusammensetz|Lieferumfang|hochwertig|perfekt'}
    if i in W:x['w']=W[i]
    O.append(x);N[h]=t
json.dump(O,open('stoff_sa.json','w'),ensure_ascii=False);json.dump(N,open('hl/neue_namen.json','w'),ensure_ascii=False);print(len(O))
