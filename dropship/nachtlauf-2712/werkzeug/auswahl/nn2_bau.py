import json
V={}
for l in open('hl/vp.jsonl',encoding='utf8'):
    d=json.loads(l)
    if d['h']=='handgefertigter-eisenkessel-24-cm-26-cm-28-cm-613700':V=d
W={v[0][0] for v in V['v']};P={}
for x in W:P[x]=x.replace('24cm','24 cm,').replace('26cm','26 cm,').replace('28cm','28 cm,').replace('Glanz','glatt').replace('Hammerschlag','gehämmert').replace('Einzeltopf','nur Pfanne').replace('Set1','Set 1').replace('Set2','Set 2')
P={a:b.replace('glatt ','glatt, ').replace('gehämmert ','gehämmert, ') for a,b in P.items()}
S=[
{'h':'schnellheiz-curling-wand-613800','t':'Beheizte Rundbürste zum Stylen, vier Farben','zus':'Elektrische Rundbürste mit warmem Kern: Sie gibt trockenem Haar Volumen und weiche Wellen. Nimm breite Strähnen, ziehe die Bürste langsam durch und dreh die Spitzen kurz ein. Nicht in nassem Haar verwenden.'},
{'h':'schutzhullen-fur-beine-und-gelenke-601800','t':'Kniebandage für Hunde mit Brustgurt, M bis XL','zus':'Bandage aus Neopren für das Hinterbein. Ein Gurt um Brust und Rücken hält sie an ihrem Platz. Miss Brust und Oberschenkel nach der Tabelle im Foto. Hinkt dein Hund, gehört er zuerst in die Tierarztpraxis: Die Bandage ersetzt keine Behandlung.','w':{'Farbe':{'Schwarz Plus Haltekordel':'Schwarz, mit Haltekordel'}}},
{'h':'oase-fur-den-wohnbereich-392896','t':'Elastischer Sesselbezug mit Blättermuster','zus':'Dehnbarer Bezug für runde Club- und Cocktailsessel, hell mit blauen Blättern. Du ziehst ihn über, ein Gummizug hält ihn unten fest. Der Sessel auf dem Foto gehört nicht dazu.'},
{'h':'teddy-kragen-621000','t':'Hundehalsband aus Teddystoff, XS bis XL','zus':'Weiches Hundehalsband aus Teddystoff mit goldfarbener Steckschliesse und Ring für die Leine. Miss den Halsumfang und lass Platz für zwei Finger.','pw':'Kragen'},
{'h':'lunartapete-aus-samtigem-peach-skin-material-29a538','t':'Wandtuch mit Mond und Händen, schwarz-weiss','zus':'Wandtuch aus weichem, glattem Stoff: Zwei Hände halten den Mond unter Sternen. Drei Grössen zur Wahl. Zum Aufhängen sind kleine Nägel und Klammern dabei.'},
{'h':'handgefertigter-eisenkessel-24-cm-26-cm-28-cm-613700','t':'Geschmiedete Eisenpfanne, 24, 26 oder 28 cm','zus':'Tiefe Pfanne aus Eisen mit Holzgriff, glatt oder von Hand gehämmert, für Gas und Induktion. Brenne sie vor dem ersten Gebrauch mit Öl ein und trockne sie nach dem Abwaschen sofort, sonst rostet sie.','w':{'Ausführung':P}},
{'h':'verstellbares-pet-harness-im-weste-stil-612600','t':'Hundegeschirr als Weste mit Griff, sechs Farben','zus':'Weiches Hundegeschirr aus Polyester, das den Zug auf die Brust verteilt statt auf den Hals. Auf dem Rücken sitzen ein Griff und der Ring für die Leine. Miss den Brustumfang deines Hundes, bevor du bestellst.'},
{'h':'tragbares-gummiseil-fur-wassersport-626900','t':'Festmacherleine mit Ruckdämpfer fürs Boot','zus':'Elastische Leine mit zwei Schlaufen, um Boot, Kajak oder Jetski am Steg festzumachen. Der Gummikern dehnt sich und dämpft den Ruck bei Wellen. Nicht zum Ziehen von Personen gedacht.','pw':'Zug|Ski','w':{'Modell':{'Schwarz-Blau-Rot Punkt 1 Stück':'Schwarz-Blau-Rot gepunktet'}}},
{'h':'huftgurt-mit-fernbedienung-540864','t':'Massagegurt für Bauch und Hüfte, Fernbedienung','zus':'Breiter Gurt mit Anzeige und Fernbedienung, den du um Bauch oder Hüfte legst. Der Akku ist aufladbar. Kein Medizingerät: nicht in der Schwangerschaft und nicht mit Herzschrittmacher verwenden. Er ersetzt kein Training.','pw':'Aufbau|Muskel'},
{'h':'r6-smart-ring-wasserdicht-mit-stressuberwachun-613300','t':'Smart Ring R6, schwarz, gold- oder silberfarben','pw':'Stress|Blut|Wasserdicht','zus':'Ring mit Sensoren für Schritte, Schlaf und Puls, abgelesen in einer App auf dem Handy. Miss zuerst den Umfang deines Fingers. Die Werte sind Richtwerte, der Ring ist kein Medizingerät.'},
{'h':'silikon-reinigungsgerat-mit-ultraschall-114560','t':'Gesichtsbürste aus Silikon mit Vibration','zus':'Kompakte Bürste aus weichem Silikon, die beim Waschen vibriert, in vier Stufen. Gib etwas Reinigungsgel auf die feuchte Haut und fahre in kleinen Kreisen darüber. 13 cm lang und 5,6 cm breit.'},
{'h':'holz-digitaluhr-mit-perlen-a97ec0','t':'Lernuhr aus Holz mit bunten Steckzahlen','zus':'Lernuhr aus Holz: Zwölf bunte Zahlen kommen in die passenden Löcher, die Zeiger lassen sich drehen. So übt dein Kind Zahlen, Formen und die Uhrzeit. Durchmesser rund 21,5 cm. Nicht für Kinder unter 3 Jahren: Kleinteile.'},
{'h':'retro-keramik-platte-897792','t':'Porzellanteller mit gestreiftem Rand, 20 cm','zus':'Runder Teller aus Porzellan, 20 cm breit und 2,2 cm hoch, mit blau und braun gestreiftem Rand. Geliefert wird ein Teller.'},
{'h':'multifunktionales-reinigungsgerat-403136','t':'Elektrische Gesichtsbürste mit vier Aufsätzen','zus':'Gesichtsbürste mit Vibration, Standfuss und vier Aufsätzen zum Wechseln. Gib etwas Reinigungsgel auf die feuchte Haut und fahre in kleinen Kreisen darüber. Rund 18 cm hoch.'},
{'h':'elektrischer-wimpernkrummer-615232','t':'Beheizbare Wimpernzange mit Akku, drei Farben','zus':'Kleine Wimpernzange mit warmem Silikonstreifen: Sie biegt die Wimpern in wenigen Sekunden nach oben. Der Streifen wechselt die Farbe, wenn er warm genug ist. Zuerst die Zange, dann die Mascara.'},
]
M=[
{'h':'kinder-roller-skates-mit-4-radern-630400','t':'Schuhe mit Rollen und LED-Licht für Kinder','zus':'Turnschuh mit Rollen in der Sohle und Licht, das beim Gehen blinkt. Nur mit Helm und Schonern benutzen und nie auf der Strasse.','pw':'Sicherheit'},
{'h':'tanktop-ohne-armel-615600','t':'Ärmelloses Top für Damen, locker geschnitten','zus':'Locker fallendes Top ohne Ärmel mit rundem Ausschnitt. Allein im Sommer oder unter Blazer und Strickjacke.'},
{'h':'wasserdichter-reise-trolley-outdoor-613000','t':'Reisetasche mit Rollen, 56 bis 75 Liter','pw':'wasserdicht','zus':'Grosse Reisetasche aus Oxford-Stoff mit zwei Rollen. Du ziehst sie, trägst sie am Griff oder wie einen Rucksack auf dem Rücken.'},
{'h':'manner-longsleeve-aus-baumwolle-slim-fit-644300','t':'Kapuzenshirt für Herren mit Schnürung am Kragen','zus':'Leichtes Shirt mit Kapuze, geschnürtem Ausschnitt und Ärmeln, die sich hochkrempeln lassen. Auch als Hemd für Mittelalter- und Piratenkostüme.'},
{'h':'zehen-trenner-fur-yoga-und-sport-604600','t':'Zehenschuhe für Damen und Herren, rutschfest','zus':'Barfussschuh mit fünf einzelnen Zehen, dünner Gummisohle und Schnellverschluss. Für Yoga, Krafttraining und Spaziergänge. Gib deinen Füssen ein paar Tage, um sich daran zu gewöhnen.'},
{'h':'retro-halterneck-zweiteiler-weinrot-626900','t':'Zweiteiler: Oberteil mit Wasserfallkragen, Pluderhose','pw':'halter|neck|nacken','zus':'Fliessendes Set aus Langarmoberteil mit Wasserfallkragen und weiter Hose, die am Knöchel zusammenläuft. Tasche und Sandalen gehören nicht dazu.'},
{'h':'kopfbedeckung-aus-mercerisiertem-baumwollgarn-611800','t':'Langes Tuch aus Baumwolle, 180 × 80 cm, 28 Farben','pw':'UV','zus':'Weiches, langes Tuch für Kopf, Hals oder Schultern, auch als Hijab. Rund 175 bis 180 cm lang und 75 bis 80 cm breit.'},
{'h':'franzosische-mary-janes-mit-lochmuster-819842','t':'Flache Schnürschuhe für Damen mit Lochmuster','zus':'Leichter Schnürschuh mit Lochmuster, runder Spitze und flacher Gummisohle. Luftig im Sommer, ohne offen zu sein.'},
{'h':'pilates-yoga-culotte-fur-damen-639600','t':'Ausgestellte Yogahose für Damen, hoher Bund','zus':'Lange, unten ausgestellte Yogahose mit hohem Umschlagbund. Für Pilates, Yoga und gemütliche Tage.'},
{'h':'damen-top-mit-shorts-zweiteilig-745408','t':'Zweiteiler: Bluse mit Zipfelsaum und Shorts','pw':'Büro','zus':'Bluse mit tiefem V-Ausschnitt, weiten Ärmeln und Zipfelsaum, dazu kurze Shorts in der gleichen Farbe.'},
{'h':'a-linie-mid-length-rock-633000','t':'Langer Jeansrock mit ausgestelltem Saum','zus':'Jeansrock mit hohem Bund, der bis zum Knie eng sitzt und unten weit ausschwingt.'},
{'h':'kinderfu-socken-mit-cartoon-motiven-604500','t':'Babysocken mit Motiven, 5 oder 6 Paar im Set','zus':'Kurze Söckchen für Babys und Kleinkinder, jedes Paar in einer anderen Farbe.'},
{'h':'retro-mori-flats-im-romischen-stil-522048','t':'Geschlossene Sandalen mit gekreuzten Riemen','zus':'Flacher Schuh mit geschlossener Spitze, gekreuzten breiten Riemen und offener Ferse.'},
{'h':'schmale-high-heel-mit-schleifenband-067136','t':'High-Heel-Sandalen mit Perlenriemen und Schleife','pw':'Schleifenband','zus':'Sandaletten mit hohem, geschwungenem Absatz. Riemen und Schleife bestehen aus Kunstperlen, am Knöchel schliesst ein Kettchen.'},
{'h':'weite-cropped-hosen-620200','t':'Weiter Hosenrock in Leinenoptik, sieben Farben','pw':'asymm','zus':'Sehr weite Hose mit Gummibund und Falten, die wie ein langer Rock fällt.','w':{'Farbe':{'Optic Linen':'Naturweiss'}}},
{'h':'retro-off-shoulder-t-shirt-mit-ausgestellten-a-622800','t':'Schulterfreies Shirt mit weiten Ärmeln, sechs Farben','zus':'Gerafftes Shirt ohne Schultern mit weiten Dreiviertelärmeln, gehalten von Trägern mit Holzringen.','w':{'Farbe':{'Braun (39309)':'Braun, Modell 1','Braun (37388)':'Braun, Modell 2'}}},
{'h':'mary-jane-mit-schleife-und-hohen-innensohle-617100','t':'Plateau-Mary-Janes mit Schleife und dicker Sohle','zus':'Sportlicher Mary Jane mit Klettriemen, kleiner Schleife und dicker, leichter Sohle.'},
{'h':'mittellanger-damen-trench-mit-taschen-619400','t':'Langer schwarzer Mantel im Abaya-Stil für Damen','pw':'mittellang','zus':'Bodenlanger, weit fallender Mantel in Schwarz mit langen Ärmeln und Seitentaschen.'},
{'h':'leichte-capri-culottes-mit-hoher-taille-615600','t':'Weite Shorts im Rocklook für Damen, vier Farben','pw':'Capri','zus':'Leichte, weite Shorts mit Gummibund, Kordel und Falten. Sie fallen wie ein kurzer Rock.'},
{'h':'outdoor-fischer-und-sportweste-611800','t':'Laufweste mit Rucksackfach für Herren, M bis 2XL','zus':'Leichte Weste mit Taschen vorne und einem grossen Fach am Rücken, für Trailrunning, Velo und Angeln.'},
]
json.dump(S,open('nn2_sa.json','w'),ensure_ascii=False);json.dump(M,open('nn2_mo.json','w'),ensure_ascii=False)
for x in S+M:
    if not 24<=len(x['t'])<=62:print('Länge',len(x['t']),x['t'])
N=json.load(open('hl/neue_namen.json'))
for x in S+M:N[x['h']]=x['t']
json.dump(N,open('hl/neue_namen.json','w'),ensure_ascii=False);json.dump([{'h':x['h']} for x in S+M],open('hl/nn2_h.json','w'));print(len(S),len(M),list(P.items())[:3])
