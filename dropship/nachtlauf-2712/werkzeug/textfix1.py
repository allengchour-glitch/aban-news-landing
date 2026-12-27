import json
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/'
# handle: (titel|None, einleitung, punkte|None, wahl|None)
F={
'jadestein-ring-mit-bambus-knoten-design-635600':('Jadegrüner Ring im Bambusknoten-Design','Dieser schmale Ring ist wie ein Bambusrohr mit Knoten geformt und jadegrün gemasert. Er passt Damen und Herren und wiegt 2 g. Du wählst den Innendurchmesser von 15 bis 21 mm.',[],{'Grösse':{f'Inner Ring {d}mm':f'{d} mm innen (EU {round(d*3.14159)})' for d in range(15,22)}}),
'cuban-kettengurtel-herren-b81b27':('Gliederarmband für Herren mit Zirkonia','Dieses breite Gliederarmband ist rundum mit Zirkonia besetzt. Es besteht aus Kupfer mit goldfarbener oder silberfarbener Oberfläche und kommt in einer Box. Du wählst 18 oder 20 cm Länge.',['Geometrische Glieder','Gold- oder silberfarben','Rundum mit Zirkonia besetzt','Kommt in einer Box'],None),
'stille-deckenlampe-mit-holzfurnier-fur-esszimm-626900':('Deckenventilator mit Licht, Flügel in Holzoptik','Dieser leise Deckenventilator bringt Licht und Luft ins Ess- oder Schlafzimmer. Die Flügel sind aus Kunststoff in Holzoptik, der Körper ist aus ABS mit weissem Lampenschirm. Eine weisse Fernbedienung ist dabei. Er läuft mit 86 bis 265 V.',['Leise Flügel aus Kunststoff in Holzoptik','Körper aus ABS','86 bis 265 V','Für Esszimmer und Schlafzimmer','Mit Fernbedienung und weissem Lampenschirm'],None),
'nadelruckfuhrmaschine-stecker-set-612200':('Auspinwerkzeug-Set für Stecker, 36 bis 41 Teile','Mit diesem Werkzeug-Set löst du Kontakte aus Steckern, wenn du Kabel oder Audiogeräte reparierst oder umbaust. Du wählst ein Set mit 36, 38, 39 oder 41 Teilen. Es kommt in einer Box.',None,None),
'herren-kurzboots-778752':('Hohe Herren-Sneaker mit Schnürung und Riemen','Diese hohen Herren-Sneaker haben eine Schnürung und einen Riemen am Schaft. Das Obermaterial aus Mikrofaser ist atmungsaktiv und hält warm, die rutschfeste Sohle gibt dir Halt. Du findest sie in vielen Farben.',None,{'Farbe':{'8007Brown':'Braun (8007)','8007Black':'Schwarz (8007)','8007 · Weissgelb':'Weiss-Gelb'}}),
'wasserfestes-augenwimpern-losung-657000':(None,'Dieses Wimpernserum trägst du mit dem feinen Pinsel entlang des Wimpernkranzes auf. Du bekommst drei Flaschen im Set.',['Drei Flaschen im Set','Feiner Pinsel zum Auftragen'],None),
'farbenfrohes-korperkreuz-605900':('Kurzes Neckholder-Kleid mit V-Ausschnitt','Dieses kurze Kleid hat einen V-Ausschnitt, eine hohe Taille und wird im Nacken gehalten. Es besteht aus Polyester und passt an warme Tage und Sommerfeste. Du wählst aus mehreren Farbkombinationen.',None,None),
'herren-strickjacke-light-luxury-british-slim-600800':('Schwarze Strickjacke für Herren mit grafischem Muster','Diese schwarze Strickjacke für Herren trägt vorne und hinten ein grafisches Muster in hellen Linien. Sie hat lange Ärmel, ist knitterarm und besteht hauptsächlich aus Polyester. Du findest sie in den Grössen M bis 3XL.',None,None),
'rebound-stossdampfer-fur-surfbretter-560576':(None,None,None,{'Farbe':{'Weiss':'Silber'}}),
'monopoly-holzknopf-naturholz-181696':('Runde Knöpfe zum Annähen in Naturholz-Optik','Diese runden Knöpfe mit vier Löchern nähst du an Kleidung und Taschen. Sie sehen aus wie helles Naturholz und bestehen aus Bakelit. Du wählst Grössen von 10 bis 30 mm.',['Rund, vier Löcher','Aus Bakelit in Holzoptik','Grössen von 10 bis 30 mm','Robust im Alltag'],{'Abmessung':{'10MM':'10 mm','11.4mm':'11,4 mm','13MM':'13 mm','15MM':'15 mm','18MM':'18 mm','20MM':'20 mm','23MM':'23 mm','25MM':'25 mm','28MM':'28 mm','30MM':'30 mm'}}),
'kreative-cartoon-meow-studenten-gluckwunschkar-664320':('Lesezeichen mit Katzenmotiven aus Karton','Diese Lesezeichen zeigen Katzen im Comicstil. Sie messen 40 x 150 mm, bestehen aus weissem 350-g-Karton und kommen in einer Schachtel. Du kannst sie auch verschenken und ein paar Worte darauf schreiben.',['40 x 150 mm','Weisser Karton, 350 g','Verpackt in Karton und Kunststoff','Inhalt: 1 Packung Lesezeichen'],None),
'kletter-haustier-landschaft-tropischer-regenwa-221696':('Klemmbausteine Regenwald im Rahmen, 1358 Teile','Aus 1358 kleinen Kunststoffteilen baust du eine tropische Regenwaldszene in einem offenen Rahmen. Das Set ist für Kinder und Jugendliche von 7 bis 14 Jahren gedacht und kommt in einer farbigen Box.',['1358 kleine Bausteine','Für 7 bis 14 Jahre','Kommt in einer farbigen Box','Ohne Strom'],None),
'akkordeon-tasche-mit-doppelten-schultergurten-035968':('Akkordeon-Tasche mit zwei Schultergurten','In dieser Tasche trägst du dein Akkordeon wie einen Rucksack auf beiden Schultern. Sie besteht aus 1200D-Oxford-Stoff. Du wählst die Grösse nach der Zahl der Bässe, von 48 bis 120.',['Zum Tragen auf beiden Schultern','Aus robustem 1200D-Oxford-Stoff','Für Akkordeons mit 48 bis 120 Bässen'],None),
'kinder-kordhose-mit-passendem-oberteil-schwarz-381440':('Mädchen-Set: Cordrock und schwarzes Oberteil','Dieses Set besteht aus einem schwarzen Oberteil mit Rüschen an den Schultern und einem braunen Cordrock mit Schleife und Knöpfen. Es ist aus Baumwolle und passt für 120 bis 160 cm. Bei Zwischengrössen wähle die grössere.',['Brauner Cordrock mit Knöpfen','Schleife am Bund','Schwarzes Oberteil mit Rüschen','Maschinenwaschbar'],None),
'geometrisches-kissen-45-45-cm-kernlos-533248':('Kissenbezug in vielen Mustern, 45 × 45 cm',None,None,None),
'herren-rollkragen-shirt-mit-kristallknopf-619100':('Herrenhemd mit Strassknöpfen, langarm','Dieses langärmlige Herrenhemd ist einfarbig und hat glitzernde Knöpfe. Es ist aus Polyester und schmal geschnitten. Du wählst Weiss, Schwarz, Marineblau oder Weinrot in den Grössen XS bis XXXL.',['Einfarbig','Glitzernde Knöpfe','Lange Ärmel','Schmal geschnitten','XS bis XXXL','Aus Polyester'],None),
'langarmliges-hemd-mit-kapuzenknopf-616400':('Kurzarmbluse mit Kragen und Knopfleiste','Diese Bluse mit Kragen, Knopfleiste und kurzen Ärmeln trägst du im Büro oder in der Freizeit. Der Stoff ist eine Polyestermischung. Du wählst aus zehn Farben in den Grössen S bis 4XL.',None,None),
'baumwoll-baby-overall-mit-spitzenplakette-918592':(None,None,None,{'Farbe':{'Lan Chang':'Blau lang','Huang Chang':'Gelb lang','Puderweiss lang':'Rosa-Weiss lang','Puderweiss kurz':'Rosa-Weiss kurz'}}),
'kegelformige-wandleuchte-italienischer-minimal-608800':('Kegelförmige Wandleuchte mit Drehknopf',None,None,None),
'flache-sandale-mit-farbkasten-casual-629900':('Pantoletten mit Schleife und Blockabsatz','Diese Pantoletten mit Schleife und Blockabsatz trägst du lässig im Alltag. Das Obermaterial ist aus Mikrofaser, die Sohle aus Gummi. Es gibt sie in Weiss und Aprikose, in den Grössen 34 bis 43.',None,None),
'erdbeer-hautverjungungscreme-600200':(None,None,None,{'Farbe':{'Set 1':'1 Creme mit Bürste','Set 2':'2 Cremes mit Bürste','Set 3':'3 Cremes mit Bürste'}}),
'smart-armband-fur-temperatur-herzfrequenz-blut-959168':('Smart-Armband mit Touch-Display, 1,3 Zoll','Dieses Smart-Armband hat ein 1,3 Zoll grosses IPS-Display, das du per Touch bedienst. Das Band ist aus TPU, der Akku fasst 200 mAh. Du lädst es über USB 2.0, die Funkverbindung reicht 5 bis 10 m. Die Messwerte dienen der Orientierung im Alltag, nicht der Medizin.',None,None),
}
T=json.load(open(B+'titel_jetzt.json'));K=[];n=0
for f in('tx_0','tx_1','txb_0'):
    N=json.load(open(B+f+'_neu.json'));E=json.load(open(B+f+'.json'))
    for a in N:
        x=F.get(a['h'])
        if not x:continue
        n+=1
        if x[1]:a['einleitung']=x[1]
        if x[2] is not None:a['punkte']=x[2]
    for e in E:
        x=F.get(e['h'])
        if x and x[0]:e['titel']=x[0]
    json.dump(N,open(B+f+'_neu.json','w'),ensure_ascii=False);json.dump(E,open(B+f+'.json','w'),ensure_ascii=False)
for h,x in F.items():
    k={'h':h}
    if x[0]:k['t']=x[0];k['alt']=T[h]
    if x[3]:k['w']=x[3]
    if len(k)>1:K.append(k)
json.dump(K,open(B+'wid_t.json','w'),ensure_ascii=False);print(len(F),n,len(K))
