import json,re
D={}
for l in open('frisch6.jsonl',encoding='utf8'):
    d=json.loads(l);D[d['handle']]=d
SB='Silikonband';LO='Lederoptik';ST='Stahlband'
W={
'halsband-aus-echtleder-fur-hunde-961792':{'S-Code':'S','M-Code':'M','L-Code':'L'},
'lederrucksack-crazy-horse-im-retro-stil-959488':{'Crazy-Horse-Leder, Graugrün':'Graugrün, Crazy-Horse-Leder','Ölige Haut Kaffee':'Kaffeebraun, geöltes Leder'},
'retro-fruchtekorb-mit-abtropffunktion-211648':{'Mintgrün Klein':'Mintgrün, klein','Pink Klein':'Pink, klein','Weiss Klein':'Weiss, klein','Gelb Gross':'Gelb, gross','Orange Klein':'Orange, klein','Blau Klein':'Blau, klein','Lila Klein':'Lila, klein','Blatt Bohnenpaste Trompete':'Altrosa, klein'},
'portabeler-messenger-taschen-611264':{'Schwarz':'Schwarz, gross','Grau':'Grau, gross','Schwarz Trompete':'Schwarz, klein','Grau Trompete':'Grau, klein'},
'diy-miniatur-schneideratelier-bausatz-501824':{'Schneiderei':'Bausatz allein','Schneiderei Werkzeug Kleber':'Bausatz mit Werkzeug und Leim'},
'24-stunden-kalender-quarz-herrenuhr-473856':{'Weiss Kleber':'Weiss, '+SB,'Weiss Schwarz Kleber':'Weiss-Schwarz, '+SB,'Weiss Schwarz Orange Kleber':'Weiss-Schwarz-Orange, '+SB,'Weiss Blau Kleber':'Weiss-Blau, '+SB,'Orange Blau Rot Kleber':'Orange-Blau-Rot, '+SB,'Orange Blau Kleber':'Orange-Blau, '+SB,'Weiss, schwarz, mit Stahlarmband':'Weiss-Schwarz, '+ST,'Weiss, blau, mit Stahlarmband':'Weiss-Blau, '+ST,'Weiss, schwarz, oranges Stahlarmband':'Weiss-Schwarz-Orange, '+ST,'Orange, blau, mit Stahlarmband':'Orange-Blau, '+ST},
'wasserdichte-gt2pro-smartwatch-403456':{'Mitternachtsschwarz Stahl':'Schwarz, '+ST,'Sport Vinyl':'Schwarz, '+SB,'Mode Grau Leder':'Grau, '+LO,'Temperament Silber Stahl':'Silber, '+ST},
'grosser-sportrucksack-mit-viel-stauraum-47ce08':{'Grau Tuba':'Grau, gross'},
'nfc-smartwatch-mit-bluetooth-anruffunktion-247808':{'Dunkles Mesh':'Schwarz, Mesh-Band','Mode Schwarz Leder':'Schwarz, '+LO,'Sport Vinyl':'Schwarz, '+SB,'Silberplatte Braun Leder':'Silber, braune '+LO,'Silber Mesh':'Silber, Mesh-Band','Gold Mesh':'Gold, Mesh-Band','Schwarz Dreikugel Stahl':'Schwarz, '+ST+' dreireihig','Silber Dreikugel Stahl':'Silber, '+ST+' dreireihig'},
'futterstation-mit-wasserspender-fur-haustiere-727040':{'Dunkelblaue Trompete':'Dunkelblau, klein','Rosa Trompete':'Rosa, klein','Grüne Trompete':'Grün, klein'},
'et580-smartwatch-mit-bluetooth-anruffunktion-184832':{'Schwarz Schwarz Silikon':'Schwarz, '+SB+' Schwarz','Schwarz Blau Silikon':'Schwarz, '+SB+' Blau','Schwarz Rot Silikon':'Schwarz, '+SB+' Rot','Schwarz Schwarz Armband':'Schwarz, '+LO+' Schwarz','Schwarz Braun Armband':'Schwarz, '+LO+' Braun','Schwarz Vinyl Faltschliesse':'Schwarz, '+SB+' mit Faltschliesse','Schwarz Stahl in Bambusoptik':'Schwarz, Gliederband','Schwarz Stahlband':'Schwarz, '+ST,'Schwarz Netzband':'Schwarz, Mesh-Band'},
'herren-clutch-aus-rindsleder-998976':{'Braun und Gelb Muster':'Braun-Gelb gemustert','Braun Trompete':'Braun, klein','Kaffee Muster':'Kaffeebraun gemustert','Dunkelbraun Muster':'Dunkelbraun gemustert','Dunkelbraun Trompete':'Dunkelbraun, klein','A Braun':'Braun, Modell A','B Braun':'Braun, Modell B'},
'smartwatch-fur-damen-mit-herzfrequenzmessung-135936':{'Schwarzstahl':'Schwarz, '+ST,'Vinyl':'Schwarz, '+SB,'Schwarzleder':'Schwarz, '+LO,'Goldkapseln':'Gold, '+SB,'Goldleder':'Gold, '+LO,'Silberstahl':'Silber, '+ST,'Weisskleber':'Weiss, '+SB,'Weissleder':'Weiss, '+LO},
'smartwatch-mit-telefonfunktion-978560':{'Stahlband Schwarz':'Schwarz, '+ST,'Stahlband Silber':'Silber, '+ST,'Silber Grau Silikonarmband':'Silber, '+SB+' Grau','Vinyl Schwarz':'Schwarz, '+SB,'Gold Oranges Silikonarmband':'Gold, '+SB+' Orange','Gold Rosa Kapsel':'Gold, '+SB+' Rosa','Braun':'Braun, '+LO},
'smartwatch-herzfrequenz-1-43-amoled-444992':{'Vinyl':'Schwarz, '+SB,'Rosa Kapsel':'Rosa, '+SB,'Schwarz Leder':'Schwarz, '+LO,'Braun Leder':'Braun, '+LO,'Weiss Leder':'Weiss, '+LO},
'bluetooth-smartwatch-692352':{'Schwarz Silikonarmband':'Schwarz, '+SB,'Schwarz Rahmen Schwarz Leder':'Schwarz, '+LO,'Silber Rahmen, Vinyl':'Silber, schwarzes '+SB,'Silber Rahmen, Braun Leder':'Silber, braune '+LO,'Milan Schwarz Stahl':'Schwarz, Mesh-Band'},
'sport-smartwatch-mit-temperatur-und-pulsmessun-353536':{'Vinyl':'Schwarz, '+SB,'Silbergehäuse Vinyl':'Silber, schwarzes '+SB,'Retro Braun Schwarz':'Schwarz, braune '+LO,'Retro Braun Silber':'Silber, braune '+LO,'Klassisch Schwarz Leder':'Schwarz, schwarze '+LO,'Silbergehäuse Schwarz Leder':'Silber, schwarze '+LO,'Fashion Kaffee Schwarz':'Schwarz, kaffeebraune '+LO,'Fashion Braun Silber':'Silber, hellbraune '+LO},
'hunde-brustgeschirr-mit-fuhrseil-075776':{'M Code':'M','L Code':'L','XL Code':'XL','Grösse Xxl':'XXL'},
'smart-armband-mit-touchscreen-und-bluetooth-an-934400':{'Vinyl':'Schwarz, '+SB,'Goldkapseln':'Gold, '+SB,'Graukleber':'Grau, '+SB,'Roségoldnetz':'Roségold, Mesh-Band','Schwarzes Mesh':'Schwarz, Mesh-Band','Silbernetz':'Silber, Mesh-Band'},
'smartwatch-mit-1-6-zoll-hd-bildschirm-und-blue-669696':{'Schwarzer Stahl':'Schwarz, '+ST,'Silberner Stahl':'Silber, '+ST,'Braunes Leder':'Braun, '+LO,'Schwarzes Leder':'Schwarz, '+LO,'Vinyl-Version':'Schwarz, '+SB},
'baby-sommer-strampler-aus-bambusfaser-624500':{'Breeze Lv Guo':'Grüne Früchte','Panda Baumwolle':'Panda','Strawberry Jam':'Erdbeeren','Vakarufalhi Lemon':'Zitronen','Cute Deer':'Reh'},
'kleines-teeservier-aus-eisen-557696':{'Grüne Tuba':'Grün, gross'},
'outdoor-kletterrucksack-unisex-canvas-20-35-l-597952':{'Khaki Klein':'Khaki, klein','Schwarz Trompete':'Schwarz, klein','Armeegrün Trompete':'Armeegrün, klein','Khaki Gross':'Khaki, gross','Schwarz Gross':'Schwarz, gross','Armeegrün Gross':'Armeegrün, gross'},
'sneaker-mit-auflage-fur-mehr-hohe-600000':{'Weisse Haut 8 cm':'Weiss, glatt, 8 cm','Schwarz, erhöht um 8 CM':'Schwarz 8 cm','weisse Lederoberfläche':'Weiss, glatt','Schwarz erhöht 6 cm':'Schwarz 6 cm'},
'smart-bracelet-mit-herzfrequenz-musik-331201':{'Schwarz Kleber':'Schwarz, '+SB,'Silber Kleber':'Silber, '+SB,'Schwarz Leder':'Schwarz, '+LO,'Silber Leder':'Silber, '+LO,'Schwarz Stahl':'Schwarz, '+ST,'Silber Stahl':'Silber, '+ST},
'smartwatch-mit-hd-display-herzfrequenz-482624':{'Rahmen Schwarz Leder Schwarz':'Schwarz, '+LO,'Rahmen Silber Leder Braun':'Silber, braune '+LO,'Rahmen Schwarz Vinyl':'Schwarz, '+SB,'Rahmen Silber Orange':'Silber, oranges Band'},
'3d-kugel-puzzle-weihnachtsanhanger-60-teile-604800':{'Fußball 3D-Puzzle':'Fussball','Basketball 3D-Puzzle':'Basketball','Erde 3D-Puzzle':'Erde','Jupiter 3D-Puzzle':'Jupiter'},
'smart-sportuhr-mit-gps-und-herzfrequenz-635100':{'Sport Vinyl':'Schwarz, '+SB,'Sport Oranges Silikonarmband':'Orange, '+SB},
'smartwatch-mit-herzfrequenz-blutsauerstoff-kor-622800':{'Schwarzer Kleber':'Schwarz, '+SB,'Schwarzes Leder':'Schwarz, '+LO,'Braunes Leder':'Braun, '+LO},
'smartwatch-mit-herzfrequenz-messung-612900':{'Schwarzer Kleber':'Schwarz, '+SB,'Roter Dichtstoff':'Rot, '+SB,'Blauer Silikonarmband-Tab':'Blau, '+SB,'Braunes Leder':'Braun, '+LO,'Schwarzes Leder':'Schwarz, '+LO},
'wandlampe-modern-minimalist-20-cm-612400':{'Cognac Cover Langer Stab':'Cognac, langer Stab','Doppel Aschenbecher':'Rauchgrau, zwei Leuchten','Qingguang Einzelkopf':'Klarglas, eine Leuchte','Rauchgrau Einzelkopf':'Rauchgrau, eine Leuchte','Cognac Cover Einzelkopf':'Cognac, eine Leuchte','Qingguang Langer Stab':'Klarglas, langer Stab','Qingguang Doppelkopf':'Klarglas, zwei Leuchten','Cognac Cover Doppelkopf':'Cognac, zwei Leuchten','Mattweiß Einzelkopf':'Mattweiss, eine Leuchte','Rauchgrau Langer Stab':'Rauchgrau, langer Stab'},
'wandlampe-spotlicht-wasserdicht-628600':{'Trumpet 12 Watt':'Klein, 12 Watt','20 Watt grösser':'Gross, 20 Watt'},
'kinderpullover-mit-blumenmuster-225024':{'Beige Vest':'Beige, Weste','Blau Denim':'Blau, Jeans','038 Blau':'Blau','3913 Beige Suit':'Beige, Set'},
'zwei-teiliger-babydress-set-mit-lockeren-short-a376e5':{f'Grün-{n}code':f'Grün, Grösse {n}' for n in(7,9,11,13,15)},
'sportlicher-freizeit-2-teile-anzug-fur-madchen-503552':{'Weiss Suit':'Weiss','Schwarz Suit':'Schwarz'},
'kinder-2er-set-mit-barenmutze-066240':{'Grau Suit':'Grau, Set','Grün Suit':'Grün, Set','Schwarz Suit':'Schwarz, Set','Grau Top':'Grau, nur Oberteil','Grün Top':'Grün, nur Oberteil','Schwarz Top':'Schwarz, nur Oberteil','Schwarz Hose':'Schwarz, nur Hose','Grün Hose':'Grün, nur Hose','Grau Suit A':'Grau, Set A','Grün Suit A':'Grün, Set A','Schwarz Suit A':'Schwarz, Set A'},
'make-up-pinsel-set-13-teilig-024896':{'Schwarz Gun':'Schwarz-Anthrazit','1 Farbe':'Mehrfarbig'},
'kosmetiktasche-mit-verstellbaren-fachern-744512':{'Mini Trompete Schwarz':'Mini, schwarz','Mini Trompetenfächer':'Mini, mit Fächern','Kleine 3-Schicht Stütze mit Band':'Klein, 3 Lagen, mit Trageband','Mittlere 3-Schicht Stütze mit Band':'Mittel, 3 Lagen, mit Trageband','Grosse 3-Schicht Stütze mit Band':'Gross, 3 Lagen, mit Trageband','Leder Mini Klein Rosa':'Mini, Lederoptik rosa','Leder Mittel 2-Schicht Rosa':'Mittel, 2 Lagen, Lederoptik rosa','Leder Gross 2-Schicht Rosa':'Gross, 2 Lagen, Lederoptik rosa','Leder Mini Klein Schwarz':'Mini, Lederoptik schwarz','Leder Mittel 2 Schichten Schwarz':'Mittel, 2 Lagen, Lederoptik schwarz','Leder Gross 2 Schichten Schwarz':'Gross, 2 Lagen, Lederoptik schwarz','Leder Mini Klein Weiss und B':'Mini, Lederoptik weiss','Leder Mittel 2 Schichten Weiss':'Mittel, 2 Lagen, Lederoptik weiss'},
'hundegeschirr-mit-leine-grosse-m-3xl-842560':{'M Code':'M','L Code':'L','XL Code':'XL','2XL Size':'2XL','3XL Code':'3XL'},
'automatisches-strand-und-campingzelt-fur-drei-237056':{'Silberkleber Blau':'Blau, silberbeschichtet','Silberkaugummi Grün':'Grün, silberbeschichtet','Vinyl Blau':'Blau, schwarzbeschichtet','Vinyl Grün':'Grün, schwarzbeschichtet','Verbesserter Silberkleber Grün':'Grün, silberbeschichtet, verstärkt','Verbesserter Silberkleber Blau':'Blau, silberbeschichtet, verstärkt','Verbessertes Vinyl Grün':'Grün, schwarzbeschichtet, verstärkt','Verbessertes Vinyl Blau':'Blau, schwarzbeschichtet, verstärkt','Extragrosser Silberkleber Blau':'Blau, silberbeschichtet, extra gross','Extragrosser Silberkleber Grün':'Grün, silberbeschichtet, extra gross','Basis Beige':'Beige','Verbessertes Beige':'Beige, verstärkt'},
'elektrische-reinigungsburste-automatisch-kabel-219520':{'Suit-Suit1':'Set 1','Suit-Suit2':'Set 2'},
'herren-thermal-halsbund-pullover-602900':{'Mo Blau':'Tintenblau'},
'wanderschuhe-mit-fleece-futter-556672':{'Zao Hong':'Weinrot'},
'quarzuhr-mit-edelstahlarmband-45-mm-cdf9e5':{'Weisses Vinyl':'Weiss, schwarzes '+SB,'Weiss, blau, mit Stahlarmband':'Weiss-Blau, '+ST,'Gold-Blau Kleber':'Gold-Blau, '+SB,'Weiss, schwarz, mit Stahlarmband':'Weiss-Schwarz, '+ST,'Gold-Schwarz Kleber':'Gold-Schwarz, '+SB,'Weiss-Blau Kleber':'Weiss-Blau, '+SB},
'smartwatch-mit-schrittzahler-schlafanalyse-und-145216':{'Weiss und braun Leder':'Silber, braune '+LO,'Schwarz und schwarz Leder':'Schwarz, '+LO,'Schwarz und schwarz Kleber':'Schwarz, '+SB,'Weiss und weiss Kleber':'Weiss, '+SB},
'smartwatch-mit-1-7-display-und-silikonarmband-561216':{'Silberblau Kleber':'Silber, blaues '+SB,'Silberbeige Kleber':'Silber, beiges '+SB,'Silberrot Kleber':'Silber, rotes '+SB,'Silber Vinyl':'Silber, schwarzes '+SB},
'wollmischmantel-mit-kunstfellkragen-611600':{'Grau European Size':'Grau, EU-Grösse','Rot European Code':'Rot, EU-Grösse','Schwarz European Code':'Schwarz, EU-Grösse','Camel European Code':'Camel, EU-Grösse','Navy Blau European Code':'Marineblau, EU-Grösse'},
'lederarmband-mit-edelstahl-978560':{'Schwarzes Leder Schwarz':'Schwarz, Schliesse Schwarz','Braunes Leder Schwarz':'Braun, Schliesse Schwarz','Schwarzes Leder Gold':'Schwarz, Schliesse Gold','Braune Haut Gold':'Braun, Schliesse Gold','Schwarzes Leder Stahlfarbe':'Schwarz, Schliesse Stahl','Braunes Leder Stahlfarbe':'Braun, Schliesse Stahl'},
'smartwatch-mit-bluetooth-telefonie-und-silikon-611900':{'Schwarzer Kleber':'Schwarz, '+SB,'Schwarzes Leder':'Schwarz, '+LO,'Braunes Leder':'Braun, '+LO,'Schwarzer Stahl':'Schwarz, '+ST,'Silberner Stahl':'Silber, '+ST,'Goldener Stahl':'Gold, '+ST},
'tragerloses-mini-partykleid-mit-ruschen-612800':{'Rot Top':'Rot, nur Oberteil','Weiss Top':'Weiss, nur Oberteil','Rot Skirt':'Rot, nur Rock','Weiss Skirt':'Weiss, nur Rock','Rot Suit':'Rot, Set','Weiss Suit':'Weiss, Set'},
'dekofigur-aus-kunstharz-30-cm-512512':{'Weisse Tuba':'Weiss, gross','Antikfarbe Gross':'Antik, gross','Weisse Trompete ohne Augen':'Weiss, klein, ohne Augen','Antikfarbe Trompete':'Antik, klein'},
'studentenportemonnaie-aus-kunstleder-weiss-bla-119296':{'New Flag Weiß':'Weiss','New Flag Brother Blau':'Blau','Schuluniform Kaffeebraun':'Kaffeebraun','Bulinga Keva Weiß':'Weiss, gemustert'},
'kissenbezug-mit-quasten-45-x-45-cm-750848':{'Hellgrauer Plüschkissenbezug':'Hellgrau, Plüsch','Schwarz-weißes geometrisches Kissenbezug':'Schwarz-Weiss, geometrisch','Taupe Quasten Kissenbezug':'Taupe mit Quasten','Einfacher Farbblock Kissenbezug':'Farbblock'},
'taktisches-hundegeschirr-aus-nylon-606200':{'S Code':'S','M Code':'M','L Code':'L','XL Code':'XL'},
'falling-leaves-holzspielzeug-rutschball-turm-696704':{'Trompete':'Klein'},
'kabellose-tastatur-mit-touchpad-206400':{'8inch Schwarz':'Schwarz, 8 Zoll','8inch Keramikweiß':'Keramikweiss, 8 Zoll'},
'warmer-plaid-schal-aus-polyester-220-40-cm-620800':{'Schwarz und Weiß':'Schwarz-Weiss','Pink-Kaffeebraun Farbe':'Pink / Kaffeebraun'},
'karierte-damenstola-mit-fransen-921472':{'Schwarz-Weiß':'Schwarz-Weiss'},
'geknotete-stola-mit-karomuster-390400':{'Groß weiß Stola Hellkaffee':'Hellkaffee, grosses Karo','Weit Mond Stola Kaffee':'Kaffeebraun, Mond','Weit Mond Stola Schwarz':'Schwarz, Mond','Groß weiß Stola Schwarz':'Schwarz, grosses Karo','Weit H Stola Kaffee':'Kaffeebraun, Streifen','Kariert Stola Gelb':'Gelb kariert','Weit Leopard Stola Kaffee':'Kaffeebraun, Leopard','Groß weiß Stola Khaki':'Khaki, grosses Karo','Weit kariert Stola Schwarz':'Schwarz kariert','Weit Leopard Stola Schwarz':'Schwarz, Leopard','Weit H Stola Schwarz':'Schwarz, Streifen'},
'goldesches-infrarot-hautinstrument-familienpfl-606700':{'Gold Groß Siegel':'Gold','Rot Groß Siegel':'Rot'},
'verstellbarer-haltungskorrektur-gurt-5c39c2':{'Regulärer Code':'Einheitsgrösse'},
'kabellose-bluetooth-kopfhoerer-82e2b5':{'Haut':'Beige'},
'smartphone-hud-6e9adb':{'Blau 3M Kleber':'Blau, zum Kleben','Gold 3M Kleber':'Gold, zum Kleben','Schwarz 3M Kleber':'Schwarz, zum Kleben','Rosa 3M Kleber':'Rosa, zum Kleben','Schwarz Kabelladung':'Schwarz, mit Ladekabel','Schwarz Ohne Linie':'Schwarz, ohne Kabel'},
'schutzcover-fuer-fiat-schlussel-638900':{'Silber Vinyl':'Silber-Schwarz','Blau Vinyl':'Blau-Schwarz','Roségold Vinyl':'Roségold-Schwarz','Rot Vinyl':'Rot-Schwarz'},
'kinder-schlittschuh-schuhe-mit-plusch-623900':{'30–33 Code':'EU 30–33','34–37 Code':'EU 34–37','38–43 Code':'EU 38–43'},
'lowen-kopfbedeckung-fur-hunde-604100':{'S Code':'S','M Code':'M','L Code':'L'},
'shapewear-bodysuit-632800':{'Helle Haut':'Beige hell','Deep Skin':'Beige dunkel'},
'elastischer-kofferschutz-mit-tiermotiven-625000':{'S Code':'S','M Code':'M','L Code':'L','XL Code':'XL'},
'sicherheitsschuhe-static-stich-aufprallschutz-631500':{'high European code':'Hoch, EU-Grösse','low European code':'Niedrig, EU-Grösse','Braun Euro':'Braun, EU-Grösse 1','Grün Euro Code':'Grün, EU-Grösse','high Euro':'Hoch, EU-Grösse 2','Schwarz European':'Schwarz, EU-Grösse','Braun, Euro Grösse':'Braun, EU-Grösse 2'},
'smartwatch-mit-bluetooth-telefonie-herzfrequen-603300':{'Schwarz Vinyl':'Schwarz, '+SB,'Silbergrau Silikonarmband':'Silber, graues '+SB,'Schwarz-Schwarz Leder':'Schwarz, '+LO,'Silberbraun Leder':'Silber, braune '+LO,'Schwarz Dreiglieder Stahl':'Schwarz, '+ST+' dreireihig','Silber Dreiglieder Stahl':'Silber, '+ST+' dreireihig'},
'smartwatch-mit-bluetooth-telefonie-609200':{'Schwarzstahl Vinyl':'Schwarz, Stahl- und '+SB,'Silberstahl Grau Silikonarmband':'Silber, Stahl- und '+SB+' Grau','Goldstahl Gold Kapseln':'Gold, Stahl- und '+SB,'Schwarz Silikonarmband':'Schwarz, '+SB,'Grau Silikonarmband':'Grau, '+SB,'Gold Kapseln':'Gold, '+SB,'Schwarzes Mesh Vinyl':'Schwarz, Mesh- und '+SB,'Silbernetz Grau Silikonarmband':'Silber, Mesh- und '+SB+' Grau','Goldnetz Gold Kapseln':'Gold, Mesh- und '+SB},
'sportlicher-lenkradbezug-aus-karbonfaser-621600':{'Schwarz Leder':'Schwarz, glatt','Schmiedemuster Carbonfaser':'Carbon-Optik, geschmiedet','Schwarz Wildleder':'Schwarz, Wildleder-Optik','Orange Haut':'Orange','Vulkanrot Haut':'Vulkanrot','Mokka Braun Leder':'Mokkabraun','Schwarz Haut, Weiss Haut':'Schwarz-Weiss','Weiss Haut Weiss Haut':'Weiss'},
'ear-clip-bluetooth-kopfhorer-mit-gerauschunter-601900':{'682 Haut':'Beige'},
'open-ear-noise-cancelling-kopfhorer-609600':{'Milchtee Haut':'Milchtee-Beige'},
'kinderrucksack-superleicht-330048':{'Pink Grösse L':'Pink, gross','Grösse S Pink':'Pink, klein','Saphirblau Grösse L':'Saphirblau, gross','Marineblau Grösse S':'Marineblau, klein','Grün Übergrösse':'Grün, gross','Grün Grösse S':'Grün, klein','Schwarz Trumpet':'Schwarz, klein'},
'farbenfrohe-hakeldecke-fur-sofa-oder-klimaanla-559680':{'Zang Zyan':'Dunkles Türkis'},
'handgemachte-herz-nagel-mit-strasssteinen-618800':{'S Code':'S','M Code':'M','L Code':'L'},
'madchen-sandalen-mit-anti-rutsch-so-e-700416':{'Pink · Gr. 170':'Pink, 17 cm Innenlänge','Pink · Gr. 180':'Pink, 18 cm Innenlänge','Pink · Gr. 190':'Pink, 19 cm Innenlänge'},
}
d=D['atmungsaktive-lauflernschuhe-fur-kleinkinder-635600'];V=[v['name'] for v in d['options'][0]['optionValues']]
W[d['handle']]={v:re.sub(r'^(.+) · Gr\. (\d\d)0$',lambda m:m[1].replace('Weiss Cow','Weiss Kuh').replace('Gelb Deer','Gelb Reh')+f', {m[2]} cm Innenlänge',v) for v in V}
d=D['kinder-t-shirt-mit-streifen-4557a0']
O=[]
for h,w in W.items():
    d=D.get(h)
    if not d: print('fehlt',h);continue
    x=next((y for y in d['options'] if any(v['name'] in w for v in y['optionValues'])),None)
    if not x: print('keine Auswahl',h);continue
    V=[v['name'] for v in x['optionValues']];f=[a for a in w if a not in V]
    if f: print('Wert fehlt',h,f)
    N=[w.get(v,v) for v in V]
    if len({n.lower() for n in N})!=len(N): print('DOPPELT',h,N)
    w={a:b for a,b in w.items() if a!=b};n=x['name']
    if n=='Länge' and all(re.match(r'^(?:\d?X*[SML])$',a) for a in N): n='Grösse'
    O.append({'h':h,'opt':x['name'],'neu':n,'w':w})
json.dump(O,open('wort_opt.json','w'),ensure_ascii=False);print(len(O),sum(len(x['w']) for x in O))
