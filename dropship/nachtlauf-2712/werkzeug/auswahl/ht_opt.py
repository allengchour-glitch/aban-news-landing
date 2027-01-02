import json,re
R=json.load(open('hl/r_ht.json'));O=json.load(open('ht_sa.json'));X={x['h']:x for x in O};L={}
for l in open('hl/texte3.jsonl',encoding='utf8'):
    d=json.loads(l)
    if d['h'] in X:L[d['h']]=dict((a,b) for a,b in d['o'])
W={22:('Farbe',{'Weihnachtsmannhalsband':'Halsband mit Weihnachtsmann','Weihnachtsbaumkatzenangel':'Katzenangel mit Tannenbaum','Elchkatzenangel':'Katzenangel mit Elch'},'Modell'),
41:('Farbe',{'1 Farbe':'1 Ball','2 Farben':'2 Bälle','3 Farben':'3 Bälle','4 Farben':'4 Bälle','5 Farben':'5 Bälle','6 Farben':'6 Bälle'},'Menge'),
43:('Farbe',{'Blau 2 Stk.':'Blau, 2 Stück','Blau 3 Stk.':'Blau, 3 Stück'},0),
47:('Modell',{'Weihnachtshirsch Leine':'Leine','Weihnachtshirsch Halsband':'Halsband','Schlaufe und Seil Hellgold':'Halsband und Leine'},0),
62:('Farbe',{'Batterie, Rot':'Rot, mit Batterie','Batterie, Weiss':'Weiss, mit Batterie','Batterie, Blau':'Blau, mit Batterie','USB Weiss':'Weiss, per USB','USB Blau':'Blau, per USB','USB Rosa':'Rosa, per USB'},0),
66:('Modell',{'Hundegehege':'Halsband','Fliege Set':'Set mit Fliege'},0),71:('Farbe',{'Retro-Liebling':'Retro-Muster','Streifen-Punkte':'Streifen und Punkte'},0),
88:('Ausführung',{'Mint / Grün · Nur Ball':'Ball, mint','Mint / Grün · Ball mit Elchgeweih':'Ball und Ast, mint','Mint / Grün · Ball mit Karotten':'Ball und Rüebli, mint','Mint / Grün · Ball mit Kaktus':'Ball und Kaktus, mint','Mint / Grün · Ball mit Frisbee':'Ball und Wurfscheibe, mint','Pfirsichrosa · Nur Ball':'Ball, rosa','Mintgrün und Pfirsichrosa · Nur Ball':'2 Bälle, mint und rosa'},0),
92:('Farbe',{'Naturfarbe':'Edelstahl'},0),116:('Farbe',{'Lila Blumenfee':'Lila Blumen','Blume':'Rosa Blumen'},0),127:('Farbe',{'A Grau':'Grau, Modell A','B Grau':'Grau, Modell B'},0),
143:('Farbe',{'Grüne Schleife':'Grün, mit Fliege','Gelbe Schleife':'Gelb, mit Fliege','Gelber Schwalbenschwanz':'Gelb, Fliege mit Spitzen','Grüner Schwalbenschwanz':'Grün, Fliege mit Spitzen'},0),
171:('Farbe',{'Zufall':'Farbe zufällig'},0),172:('Grösse',{'1.8m':'1,8 m','3M':'3 m','5M':'5 m','10M':'10 m','15M':'15 m'},'Länge'),
176:('Grösse',{'Breite 1.0 cm':'1 cm breit','Breite 2.0 cm':'2 cm breit'},'Gurtbreite'),184:('Länge',{'75 105cm':'75 bis 105 cm','120 150cm':'120 bis 150 cm'},0),
198:('Farbe',{'Hell Khaki':'Hellkhaki'},0),214:('Farbe',{'Neon Grün':'Neongrün'},0),225:('Modell',{'Zugseilhalsband':'Halsband und Leine','Zugseil':'Leine'},0),
240:('Farbe',{'Schillergrün':'Grün','002 Blau':'Hellblau'},0),241:('Farbe',{'Grüne Hügel und grüne Gewässer':'Grün-Türkis','Lila Stimmung':'Violett-Blau','Azurmeer':'Blau','Sommer Neon':'Neonfarben'},0),
265:('Grösse',{'Kurz':'Kurz, 75 bis 105 cm','Lengthen':'Lang, 120 bis 150 cm'},'Länge'),282:('Länge',{'5M':'5 m','10M':'10 m','15M':'15 m'},0),291:('Modell',{'Kleiner Q-Napf':'Kleiner Napf'},0),
304:('Modell',{'Kombination':'Futterspender und Tränke','Trinkbrunnen':'Tränke'},0),322:('Grösse',{'2.3Mx1.2CM':'2,3 m × 1,2 cm','1.2 × 240 cm':'2,4 m × 1,2 cm'},0),
326:('Farbe',{'Schwarz Links Hinten':'Hinten links','Schwarz Rechts Hinten':'Hinten rechts','Schwarz Links Vorne':'Vorne links','Schwarz Rechts Vorne':'Vorne rechts'},'Bein'),
334:('Farbe',{'Brauner Pullover':'Pullover, hellbraun','Nur Weste':'Weste','Anzug':'Weste und Pullover'},'Modell'),336:('Farbe',{'Feenkleid':'Kleidchen'},0),
361:('Form',{'Erbse':'Erbsenschote','Bananenaffe':'Affe mit Banane','Karottenkaninchen':'Hase mit Rüebli'},0),394:('Farbe',{'Kirsche':'Kirschen'},0),
398:('Farbe',{'Grauer Jade':'Graugrün','Grüner Tee':'Hellgrün','Pfauen Grün':'Pfauengrün'},0),405:('Farbe',{'Orange Pink':'Lachsrosa'},0),409:('Farbe',{'Taro Lila':'Helllila'},0),
413:('Typ',{'Anti-Schling-Schüssel':'Mit Rillen gegen Schlingen','Wasserschüssel':'Glatt, für Wasser'},0),421:('Farbe',{'Amtslila':'Violett'},0),425:('Farbe',{'Tiefbeige':'Dunkelbeige'},0),
433:('Farbe',{'Rote Feuerkatze ohne Seil':'Rote Katze','Rote Feuerkatze mit Seil':'Rote Katze, mit Kordel','Böhmisch Rot':'Rot, Boho-Muster','Böhmisch Blau':'Blau, Boho-Muster'},0),
439:('Farbe',{'Pink Zylinder':'Rosa, rund','Altweiss Zylinder':'Crème, rund','Aschgrau Zylinder':'Altrosa, rund','Graugelb Zylinder':'Graugelb, rund','Gelb Zylinder':'Gelb, rund','Blau Zylinder':'Blau, rund','Weiss Vierkantsäule':'Weiss, eckig','Gelb Vierkantsäule':'Gelb, eckig','Blau Vierkantsäule':'Blau, eckig'},0),
443:('Farbe',{'Grau 2 Stk.':'Grau, 2 Stück','Weiss 2 Stk.':'Weiss, 2 Stück'},0),453:('Farbe',{'Rauten Rot':'Rot mit Rauten','Weihnachtsrot':'Rot, Norwegermuster'},0),
458:('Farbe',{'A Grau':'Grau, Modell A','A Blau':'Blau, Modell A','Blau1 4 Stk.':'Blau, 4 Stück'},0),468:('Farbe',{'Koralle Lila Blau':'Violett-Blau','Weide Blau Grün':'Blaugrün','Elefant Grau':'Grau','Minze Grün, 2 Stile':'Mint, zweite Form'},0),
475:('Modell',{'D Kangaroo Wrestler Spielzeug':'Känguru','A Katzenhandpuppe':'Katze A','B Katzenhandpuppe Spielzeug':'Katze B'},0),485:('Grösse',{'Kurz':'Kurz, 75 bis 105 cm','Länger':'Lang, 120 bis 150 cm'},'Länge'),
523:('Farbe',{'Makronen':'Pastellfarben','Schwarz und Weiss Braun':'Schwarz-Weiss-Braun'},0),524:('Modell',{'Fussballfeld Stil':'Fussballfeld','Olivgrüner Fussballfeld Stil':'Fussballfeld, olivgrün','Sonnenblumen Stil':'Sonnenblumen'},0),
530:('Farbe',{'Verspielter Miau-Glockenball':'Mit Glöckchen, Miau','Katzenpfotenabdruck-Glockenball':'Mit Glöckchen, Pfote','Herz-Katzen-Glockenball':'Mit Glöckchen, Herz','Feder-Spiel-Katzen-Glockenball':'Mit Feder und Glöckchen','Gefiederter Katzenpfotenabdruck':'Mit Feder, Pfote','Feder-Herz-Miau':'Mit Feder, Herz'},'Modell'),
535:('Grösse',{'Hundepfoten-Projektionslampe':'Hundepfote','Schwarz-weisse Katze':'Katze, schwarz-weiss','Schwarz gemusterte Katze':'Katze, gefleckt'},'Form'),
539:('Farbe',{'Lotusfarbe':'Altrosa'},0),546:('Farbe',{'Dunstgrau':'Blaugrau'},0),554:('Modell',{'Fuchs Delfin':'Fuchs und Delfin','Küken Delfin':'Küken und Delfin','Fuchs Küken':'Fuchs und Küken','Fuchs Küken Delfin':'Fuchs, Küken und Delfin'},0),
564:('Farbe',{'Dingxianghui':'Hellviolett','Vanillecremepulver':'Vanille','Schokolade':'Schokoladenbraun','Fliddergrau':'Fliedergrau'},0),
580:('Ausführung',{**{'Zweite Generation '+c:c+', neue Version mit Schieber' for c in('Grau','Blau','Gelb','Rosa')},**{'Generation '+c:c+', erste Version' for c in('Grau','Blau','Gelb','Rosa')}},0),
587:('Farbe',{'Kristallorange':'Orange'},0),592:('Farbe',{'Marsgrün':'Petrolgrün'},0),593:('Farbe',{'Schwarzes rundes Seil 150cm':'Schwarz, runde Leine','Purpurrotes rundes Seil 150cm':'Violett, runde Leine','Seeblaues rundes Seil 150cm':'Seeblau, runde Leine','Khakifarbenes rundes Seil 150cm':'Khaki, runde Leine','Khaki Set':'Khaki'},0),
609:('Farbe',{'Blaues Camouflage':'Tarnmuster blau','Purpurnes Camouflage':'Tarnmuster violett'},0),
650:('Farbe',{'Morandi-Lila':'Helllila','Grasgrün 360C':'Grasgrün','Himmelblau 299C':'Himmelblau','Khaki 4735C':'Khaki','Olivgrün 4220C':'Olivgrün','Steingrau 430C':'Steingrau','Morandi-Rosa':'Altrosa'},0),
710:('Farbe',{'Princess Rosa':'Rosa','Gras und Holz Grau':'Grüngrau','Matcha Grün':'Matchagrün'},0),
717:('Modell',{'Doppelball-Schnurspielzeug':'Zwei Bälle am Seil','Spannungsball':'Zerrball','Spannungsstab':'Zerrstab','Kau-Doppelstab-Schnurspielzeug':'Zwei Stäbe am Seil','Interaktives Frisbee-Spielzeug':'Wurfscheibe','Ring-Spielzeug':'Ring','Mobius Ball-L Naturkautschuk':'Ball aus Naturkautschuk, gross'},0),
718:('Farbe',{'Brokkoli 1 Stk':'1 Brokkoli','Brokkoli 2 Stk':'2 Brokkoli','Plüschmais 1 Stk':'1 Maiskolben','Plüschmais 2 Stk':'2 Maiskolben','Brokkoli 1 Stk Plüschmais 1 Stk':'1 Brokkoli und 1 Maiskolben'},'Modell'),
721:('Farbe',{'Hundepfotenform':'Pfotenform'},'Form'),736:('Farbe',{'Hippocampus':'Seepferdchen','Königskrabbe':'Krabbe'},'Motiv'),
743:('Farbe',{'Hund, Einzelpack':'1 Hund','Hund, 2 Stück':'2 Hunde','Hotdog, Einzelpack':'1 Hotdog','Hotdog, 2 Stück':'2 Hotdogs','Mix 2 Stück':'1 Hund und 1 Hotdog'},'Modell'),
745:('Farbe',{'Grau Foam Elefant':'Elefant','Grün Foam Krokodil':'Krokodil','Blau Foam Hai':'Hai'},'Motiv'),747:('Ausführung',{'Kein Ton':'Ohne Quietscher','Vokalisation':'Mit Quietscher'},0),
749:('Motiv',{'Blasen-Fuchs':'Fuchs','Blasen-Frosch':'Frosch','Blasen-Löwe':'Löwe','Blasen-Schweinchen':'Schwein','Blasen-Elefant':'Elefant','Blasen-Affe':'Affe'},0),750:('Ausführung',{'170mmx130mm':'17 × 13 cm','210mmx140mm':'21 × 14 cm','Set':'Beide Grössen'},0),
762:('Farbe',{'Rüstungspony':'Pony mit Rüstung'},'Figur'),763:('Farbe',{'Fan Alltagsstil':'Rosa','Blau Normalstil':'Blau'},0),774:('Ausführung',{'Holzfarbe mit Schirm':'Holz natur','Flammenfarbe mit Schirm':'Holz geflammt'},0),
798:('Farbe',{'P1 Lila-Einheitsgrösse 230 cm lang':'Violett, 230 cm','P1 Braun-Einheitsgrösse 230 cm lang':'Braun, 230 cm','P1 Dunkelgrün-Einheitsgrösse 230 cm lang':'Dunkelgrün, 230 cm','P1 Rosen-Violett-Tupfen, Einheitsgrösse 230 cm lang':'Rosa-Violett getupft, 230 cm','P1 Grün-Einheitsgrösse 230 cm lang':'Grün, 230 cm'},0),
799:('Farbe',{'Orangerot Leinen':'Orange-Rot, mit Leine','Gelb und Rosa Leinen':'Gelb und Rosa, mit Leine','Grün und Blau Leinen':'Grün und Blau, mit Leine'},0),
803:('Ausführung',{'Kristall-Rosenrosa':'Rosa','Beständig Blau':'Blau','Aromatherapie Creme Rosa':'Cremerosa','Steinflieder Grau':'Fliedergrau','Lauchgrün':'Hellgrün','Macchiato Braun':'Hellbraun'},0),
805:('Farbe',{'Camouflage':'Tarnmuster'},0),823:('Farbe',{'Wald Camo':'Waldtarn'},0),858:('Modell',{'Barbell':'Hantel','Frisbee':'Scheibe'},0),869:('Ausführung',{'Mit Verpackungsbox':'In Schachtel','Ohne Verpackung':'Ohne Schachtel'},0),
871:('Ausführung',{'Rosa weiss Katze':'Rosa-Weiss mit Katze'},0),876:('Farbe',{'Futterball 8CM':'Futterball 8 cm','Leckball 8.8CM':'Leckball 8,8 cm','Futterball 10CM':'Futterball 10 cm','Futterball 14CM':'Futterball 14 cm'},'Modell'),
882:('Farbe',{'Schmetterlingsknochen klein':'Klein','Schmetterlingsknochen':'Mittel','Schmetterlingsknochen gross':'Gross'},'Grösse'),886:('Farbe',{'Partybox':'Clown in der Box','Kanonenkugelfass':'Clown im Fass'},'Motiv'),
900:('Farbe',{'Tiefholzmaserung':'Holzmaserung, dunkel','Cartoon-Druck':'Comic-Druck','Halloween Fledermaus':'Halloween, Fledermaus'},0),
908:('Farbe',{'Grau Doppelschwanz Dekoration':'Grau, zwei Federn','Gelb Doppelschwanz Dekoration':'Gelb, zwei Federn','Grau Einzelschwanz Dekoration':'Grau, eine Feder','Gelb Einzelschwanz Dekoration':'Gelb, eine Feder','Grau Fernbedienung':'Grau, mit Fernbedienung','Gelb Fernbedienung':'Gelb, mit Fernbedienung'},0),
911:('Farbe',{'Rot Gross':'Rot, gross','Rot Klein':'Rot, klein','Blau Gross':'Blau, gross','Grün Klein':'Grün, klein'},0),928:('Farbe',{'Sonnenblume, Gelb':'Blume, gelb','Sonnenblume, Lila':'Blume, violett'},0),
942:('Farbe',{'Simulations-Radieschenfeld':'Radieschenfeld','6 Karottenhasenland':'6 Karottenhasen','Erdbeere 8 Löcher':'Erdbeere mit 8 Löchern'},'Modell'),944:('Farbe',{'Grauaffe':'Affe, grau','Orangelöwe':'Löwe, orange','Gelbkuh':'Kuh, gelb'},'Motiv'),
952:('Farbe',{'Grün 4':'Grün','Rosa 2':'Rosa','See-Blau 1':'Blau','Gelb 3':'Gelb'},0),957:('Farbe',{'Übergrösse Blau':'Blau, gross','Übergrösse Grün':'Grün, gross','Übergrösse Pink':'Pink, gross'},0),
963:('Farbe',{'Flussschnecke':'Schnecke','Eiscreme':'Glace'},'Motiv'),966:('Farbe',{'Grundfarbe':'Gelb-Grün'},0),969:('Ausführung',{'Parfümtaschenrot':'Beerenrot','Zarter Pfirsich':'Pfirsich','Eigelb':'Dottergelb','Mädchenrosa':'Rosa'},0),
1002:('Grösse',{'Neck 38cm':'38 cm','Neck 55cm':'55 cm'},'Halsumfang')}
W[104]=('Ausführung',{v:re.sub(r' · Durchmesser (\d+) [Cc]m',r', \1 cm',v) for v in L[R[104][0]].get('Ausführung',[])},0)
fa={'Engelsweiss':'Weiss','Käsegelb':'Hellgelb','Zart Kirschrosa':'Rosa','Fichtengrün':'Dunkelgrün','Regenbogenfarben':'Bunt','Mattschwarz':'Mattschwarz'}
W[112]=('Ausführung',{a+' '+n:b+', '+n for a,b in fa.items() for n in('Futternapf','Wassernapf')},0)
def g(v):
    m=re.match(r'^(\w+) (\d) Stk\.?(?: und (\w+))?$',v);return (f'{m[2]} × {m[1]}'+(f', 1 × {m[3]}' if m[3] else '')) if m else v
W[281]=('Grösse',{v:g(v) for v in L[R[281][0]].get('Grösse',[]) if g(v)!=v},0)
Z={240:('Grösse',{'3M':'3 m','5M':'5 m','8M':'8 m'}),535:('Menge',{'1 STK':'1 Stück','2 STK':'2 Stück','3 STK':'3 Stück'})}
N=[];bad=0
for i,(o,w,neu) in W.items():
    h=R[i][0]
    if h not in X:print('nicht in Liste',i);continue
    al=L[h].get(o)
    if al is None:print('Option fehlt',i,o,list(L[h]));bad+=1;continue
    w={a:b for a,b in w.items() if a in al and a!=b};end=[w.get(v,v) for v in al]
    if len(set(end))!=len(end):print('DOPPEL',i,o,[e for e in end if end.count(e)>1]);bad+=1;continue
    X[h]['w']={o:w} if w else {}
    if neu:N.append({'h':h,'opt':o,'neu':neu,'w':{}})
for i,(o,w) in Z.items():
    h=R[i][0];al=L[h].get(o,[]);w={a:b for a,b in w.items() if a in al};X[h].setdefault('w',{})[o]=w
for x in O:
    if 'w' in x and not x['w']:del x['w']
json.dump(O,open('ht_sa.json','w'),ensure_ascii=False);json.dump(N,open('ht_on.json','w'),ensure_ascii=False);print(len(O),'mit Auswahl',sum('w' in x for x in O),'Umbenennung',len(N),'Fehler',bad)
