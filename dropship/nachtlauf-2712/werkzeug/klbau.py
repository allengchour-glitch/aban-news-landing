import json,re
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/'
C={}
for l in open(B+'pw2_d.jsonl',encoding='utf8'):
    d=json.loads(l);C[d['n']]=d
# n: (Name, Beschreibung, Stueck, Art)
T='''2001|Weiter Jumpsuit mit Ethno-Muster|Der ärmellose Jumpsuit hat ein weites Bein, eine gebundene Taille und ein grafisches Ethno-Muster. Er sitzt luftig und passt zu warmen Tagen und in die Ferien.|1 Jumpsuit|J
2014|Transparente Spitzenhose mit ausgestelltem Bein|Die Hose ist ganz aus feiner Spitze, liegt an den Oberschenkeln an und wird unten weiter. Der Stoff ist durchsichtig, trag also etwas Blickdichtes darunter oder nimm sie als Strandhose.|1 Hose|P
2033|Langarm-Body mit eckigem Ausschnitt und Schleifen|Der Body liegt eng an, hat lange Ärmel und einen eckigen Ausschnitt mit heller Kante und kleinen Schleifen an den Schultern. Du trägst ihn zu Rock, Jeans oder Stoffhose.|1 Body|B
2034|Body mit Leopardenmuster und Netzeinsatz|Der Body verbindet Leopardenmuster mit einem durchsichtigen Netzeinsatz am Bauch. Er hat lange Ärmel und einen hohen Kragen und passt unter Blazer oder zu Jeans.|1 Body|B
2039|Ärmelloser Chiffon-Jumpsuit mit Blumenmuster|Der Jumpsuit aus leichtem Chiffon hat ein weites Bein, einen V-Ausschnitt und ein dunkles Blumenmuster. An warmen Tagen fällt er locker und luftig.|1 Jumpsuit|J
2041|Jumpsuit mit weitem Bein und V-Ausschnitt|Der einfarbige Jumpsuit hat kurze Ärmel, eine schmale Taille und ein weites Bein mit Taschen. Er passt zu Fest, Büro und Abendessen.|1 Jumpsuit|J
2042|Weiter Träger-Jumpsuit mit Rüschen und Taschen|Der Jumpsuit fällt weit und locker, hat Träger mit kleinen Rüschen und zwei Taschen. Für Ferien, Garten und heisse Tage.|1 Jumpsuit|J
2044|Breiter Gürtel mit Nieten und Strass im Punk-Stil|Der breite Gürtel ist mit Nieten und Strasssteinen besetzt und hat eine grosse ovale Schnalle. Du trägst ihn über Shorts, Jeans oder ein lockeres Kleid. Hose und Oberteil auf den Fotos sind nicht dabei.|1 Gürtel|G
2064|Neckholder-Kleid mit weitem Rock|Das ärmellose Kleid wird im Nacken geschlossen, hat eine schmale Taille und einen weiten Rock bis zur Wade. Für Sommerfeste und Ferien.|1 Kleid|D
2090|Weite Jogginghose im Used-Look|Die weite Hose hat einen Gummibund, eine verwaschene graue Optik und einen Zug am Saum. Die Jacke auf einzelnen Fotos ist nicht dabei.|1 Hose|
2109|Zweireihiges Blazer-Kleid mit Volantsaum|Das Kleid sieht oben aus wie ein zweireihiger Blazer mit kurzen Ärmeln, der Saum endet in einem Volant. So bist du für Büro und Feier angezogen.|1 Kleid|D
2120|Neckholder-Strandkleid mit Volants und Cut-outs|Das kurze Kleid wird im Nacken gebunden, hat Aussparungen an der Taille und einen Rock aus zwei Volants. Für Strand und Badi.|1 Kleid|
2121|Buntes Strandkleid mit Print und freiem Rücken|Das figurbetonte Kleid leuchtet in vielen Farben und ist am Rücken tief ausgeschnitten. Für Ferien, Strandbar und Sommerabend.|1 Kleid|
2127|Satin-Minikleid im Corsagen-Stil|Das kurze Kleid liegt am Oberteil wie eine Corsage an und hat feine Kanten am Ausschnitt. Für Party und Abend.|1 Kleid|
2186|Strickkleid mit V-Ausschnitt und Bindegürtel|Das weiche Strickkleid hat lange, weite Ärmel, einen V-Ausschnitt und einen Gürtel aus demselben Stoff. Mit Stiefeln und Strumpfhose ist es ein Kleid für Herbst und Winter.|1 Kleid|
2190|Kurzes Trägerkleid mit Blumenrock|Das Kleid sieht aus wie Top und Rock, ist aber ein Stück: oben schlicht hell, unten ein schwingender Rock mit Blumenmuster.|1 Kleid|
2191|Midikleid mit Leoparden-Oberteil und Kragen|Das Kleid verbindet ein Oberteil mit Leopardenmuster und Kragen mit einem schwarzen, ausgestellten Rock. Für Büro, Essen und Theater.|1 Kleid|
2197|Figurbetontes Midikleid mit Punkten und Blumen|Das schmale Kleid mischt Punkte und Blumen, hat einen herzförmigen Ausschnitt und einen Schlitz am Saum. Für Hochzeit, Fest und Sommerabend.|1 Kleid|
2200|Midikleid mit gepunktetem Rock|Das Kleid sieht aus wie Bluse und Rock: oben dunkelblau, unten hell mit Punkten. Es ist ein Stück und schnell angezogen.|1 Kleid|
2204|Winterkleid für Mädchen, ärmellos|Das ärmellose Kleid für Mädchen ist warm, hat einen Kragen im Karomuster und zwei Taschen. Darunter passt ein Rollkragenpullover. Strumpfhose und Schuhe auf den Fotos sind nicht dabei.|1 Kleid|KD
2241|Kurzer Neckholder-Jumpsuit mit Punkten|Der kurze Einteiler hat einen Neckholder-Ausschnitt, einen freien Rücken und Punkte auf hellem Grund. Für Sommerparty und Ferien.|1 Jumpsuit|J
2265|Langes Neckholder-Kleid, weit geschnitten|Das lange Kleid wird im Nacken gehalten und fällt weit und fliessend bis zu den Knöcheln. Für heisse Tage und Ferien.|1 Kleid|
2267|Trägerloses Kleid mit asymmetrischem Volantsaum|Das trägerlose Kleid liegt oben an und endet in einem geschwungenen Volant, der vorne kürzer ist als hinten. Für Hochzeit, Fest und Abend.|1 Kleid|
2289|Langes Kleid mit Ballonärmeln und geraffter Taille|Das lange Kleid hat weite Ballonärmel, eine geraffte Taille und einen schwingenden Rock. Für Fest, Taufe und Abendessen.|1 Kleid|D
2293|Off-Shoulder-Top mit Rüschen und Print|Das Top lässt eine Schulter frei, ist gerafft und hat Rüschen am Saum. Der Rock auf den Fotos ist nicht dabei.|1 Top|
2298|Kurzes Spitzenkleid mit Ballonärmeln|Das kurze Kleid ist aus Spitze, hat einen runden Ausschnitt und weite Ärmel. Es fällt locker und passt zu Sommerfest und Ferien.|1 Kleid|D
2317|Langarmhemd für Herren mit Weihnachtsprint|Das Hemd ist rundum bedruckt: mit Tannenzweigen und Christbaumkugeln oder mit buntem Karomuster. Es hat einen Kragen und eine durchgehende Knopfleiste.|1 Hemd|H
2333|Kurzarmhemd mit Schlüssel-Stickerei, auch als Set|Das lockere Hemd trägt vorne eine Stickerei aus goldfarbenen Schlüsseln. Du wählst Schwarz oder Weiss und ob du nur das Hemd oder ein Set mit Shorts nimmst.|1 Hemd, bei den Sets mit Shorts|H
2335|Sommer-Set für Herren: Kurzarmhemd und Shorts|Das Set besteht aus einem luftigen Kurzarmhemd und passenden Shorts. Du wählst eines von vierzehn Mustern, von Palmen bis Streifen.|1 Hemd und 1 Shorts|SE
2339|Set für Herren: Kurzarmhemd und lange Hose|Das Set besteht aus einem lockeren Kurzarmhemd mit Kragen und einer leichten langen Hose mit Zugband. Du trägst beides zusammen oder einzeln.|1 Hemd und 1 Hose|SE
2342|Sportkleid mit Faltenrock und Brustpolstern|Das kurze Sportkleid hat einen Faltenrock, eingenähte Brustpolster und feine Träger. Der Stoff ist sehr elastisch und trocknet schnell. Für Tennis, Tanz und Spaziergang.|1 Kleid|D
2343|Kurzes Sommerkleid mit Blumenprint und Schnürung|Das kurze Kleid ist bunt geblümt, hat feine Träger und wird am Rücken geschnürt. Für Strand, Stadt und Grillabend.|1 Kleid|D
2344|Kurzer Weihnachts-Einteiler mit langen Ärmeln|Der kurze Einteiler hat lange Ärmel, eine Knopfleiste und einen Weihnachtsprint mit Samichlaus oder Tannenbäumen. Gemütlich für den Weihnachtsmorgen zu Hause.|1 Einteiler|SL
2348|Weites Sommerkleid mit V-Ausschnitt|Das Kleid fällt weit und gerade, hat kurze Ärmel und einen V-Ausschnitt. Für heisse Tage, Ferien und über den Bikini.|1 Kleid|D
2349|Etuikleid mit Hahnentritt-Muster|Das schmale Kleid hat lange Ärmel, eine betonte Taille und ein Hahnentritt-Muster mit Schlitz am Saum. Für Büro und Einladung.|1 Kleid|D
2350|Strickkleid in Wickeloptik mit asymmetrischem Saum|Das Strickkleid liegt vorne übereinander wie ein Wickelkleid, der Saum ist schräg geschnitten. Mit Stiefeln trägst du es durch Herbst und Winter.|1 Kleid|D
2352|Weites Trägerkleid mit Zipfelsaum, grosse Grössen|Das Kleid fällt weit, hat Träger und einen Saum mit Zipfeln. Es ist in grossen Grössen geschnitten und engt nirgends ein.|1 Kleid|D
2353|Jeans-Hemdblusenkleid mit Spitzensaum|Das Kleid sieht aus wie ein langes Jeanshemd mit Kragen und Knopfleiste, unten schliesst helle Spitze an.|1 Kleid|D
2354|Langes Kleid mit Ballonärmeln und Knöpfen|Das lange Kleid fällt locker, hat weite Ärmel, eine kurze Knopfleiste und Taschen. Für Herbsttage mit Stiefeln und Strickjacke.|1 Kleid|D
2356|Gestreiftes Minikleid mit Flügelärmeln|Das kurze Kleid ist quer gestreift, hat Flügelärmel mit Rüschen und einen kleinen V-Ausschnitt. Für Sommer, Stadt und Ferien.|1 Kleid|D
2357|Kurzes Trägerkleid mit Blumen und Rüschensaum|Das figurbetonte Kleid hat feine Träger, ein dunkles Blumenmuster und einen Rüschensaum. Für Party und Sommerabend.|1 Kleid|D
2358|Kurzes Strickkleid mit weitem Ausschnitt|Das kurze Strickkleid hat einen breiten Ausschnitt und lange, weite Ärmel. Du trägst es über Leggings oder Shorts oder am Strand über dem Bikini.|1 Kleid|D
2363|Sweatshirt mit gepunkteter Schleife am Kragen|Das lockere Sweatshirt hat am Ausschnitt ein gepunktetes Band, das du zur Schleife bindest. So wirkt ein bequemer Pullover gleich angezogener.|1 Sweatshirt|SW
3001|Ärmelloser Shaping-Body mit Bauchkontrolle|Der ärmellose Body liegt eng an und hat einen festeren Stoff am Bauch. Du trägst ihn unter Kleidern oder als Top zu Jeans.|1 Body|B
3002|Langarm-Body aus Netzstoff|Der Body aus durchsichtigem Netzstoff hat lange Ärmel und einen hohen Kragen. Für Tanz, Training und als Schicht unter Top oder Blazer.|1 Body|B
3004|Rückenfreier Shaping-Body mit feinen Trägern|Der Body hat einen tiefen Rücken und feine Träger, damit unter rückenfreien Oberteilen nichts hervorschaut. Der Stoff liegt fest an.|1 Body|B
3006|Langes Paillettenkleid mit langen Ärmeln und Gürtel|Das schmale, lange Kleid ist ganz mit Pailletten besetzt, hat betonte Schultern und einen Gürtel. Für Silvester, Gala und Party.|1 Kleid|D
3010|Kurzer Einteiler mit tiefem Ausschnitt und Federsaum|Der kurze Einteiler hat einen tiefen V-Ausschnitt, lange Ärmel und fedrige Fransen an Saum und Ärmeln. Für Party und Silvester.|1 Einteiler|J
3013|Schlaghose mit Volantsaum|Die Hose liegt an der Hüfte eng an und wird unten zum breiten Volant. Mit Absätzen wirkt das Bein länger. Das Oberteil auf den Fotos ist nicht dabei.|1 Hose|P
3016|Kurzer Sport-Einteiler mit gekreuztem Rücken|Der Einteiler verbindet Top und kurze Radlerhose, die Träger kreuzen sich am Rücken. Der Stoff ist elastisch und trocknet schnell. Für Yoga, Gym und Tanz.|1 Einteiler|
3021|Yoga-Leggings mit Print, Modell 2|Die Leggings hat einen hohen Bund, liegt eng an und ist rundum bedruckt. Für Yoga, Gym und Freizeit, das ganze Jahr.|1 Leggings|
3030|Sommer-Set für Herren: Kurzarmhemd und Shorts, uni|Das Set besteht aus einem Kurzarmhemd mit feinem Muster im Stoff und passenden Shorts mit Zugband. Du trägst beides zusammen oder einzeln.|1 Hemd und 1 Shorts|SE
3031|Yoga-Shorts mit Rock-Überwurf|Über den kurzen Shorts liegt ein Rock mit seitlichem Zugband, den du raffst, wie es dir gefällt. Für Tennis, Yoga und warme Tage.|1 Shorts mit Rock|
3054|Schulterfreies Strandkleid mit weiten Ärmeln|Das kurze Kleid lässt die Schultern frei, hat weite Ärmel und einen durchbrochenen Stoff. Du ziehst es am Strand über den Bikini.|1 Strandkleid|
3056|Enges Trägerkleid mit Herz-Ringen|Das schwarze Kleid liegt eng an und hat vorne Aussparungen mit goldfarbenen Ringen in Herzform. Für Club und Party.|1 Kleid|
3057|Neckholder-Strandkleid aus Netzstoff mit Perlen|Das kurze, durchsichtige Kleid ist mit Perlen besetzt und wird im Nacken gehalten. Du trägst es über dem Bikini, der auf den Fotos ist nicht dabei.|1 Strandkleid|
3064|Langes ärmelloses Jeanskleid, auch offen als Weste|Das lange Jeanskleid hat keine Ärmel, einen Kragen und eine Knopfleiste. Geschlossen ist es ein Kleid, offen trägst du es wie eine lange Weste. Hose und Top auf den Fotos sind nicht dabei.|1 Kleid|
3071|Kurzes Sommerkleid mit Spitze und Rüschen|Das helle, kurze Kleid hat Rüschen am Ausschnitt, Puffärmel und kleine Spitzendetails. Für Sommerfest und Picknick.|1 Kleid|
3076|Kurzes Tweedkleid mit weissem Kragen|Das ärmellose, kurze Kleid ist aus Stoff in Tweed-Optik und hat einen hellen Kragen. Für Büro und Einladung.|1 Kleid|
3080|Baumwollkleid oder Bluse mit Stickerei, beige|Der helle Stoff ist fein bestickt und fällt locker. Du wählst: entweder das lange, ärmellose Kleid oder die Bluse. Beides zusammen ergibt einen luftigen Sommerlook.|1 Kleid oder 1 Bluse, je nach Wahl|
3083|Kurzes Kleid mit eckigem Ausschnitt und Ballonärmeln|Das kurze Kleid hat einen eckigen Ausschnitt, weite Ärmel, eine schmale Taille und einen Rüschensaum. Für Sommer und Fest.|1 Kleid|
3086|Langer Strandrock mit hohem Schlitz|Der leichte, durchsichtige Rock hat einen Gummibund und einen hohen Schlitz. Du trägst ihn am Strand über dem Bikini, der nicht dabei ist.|1 Strandrock|R
3100|Zweiteiler: Bustier-Top und Minirock zum Binden|Das Set besteht aus einem Bustier-Top und einem kurzen, gerafften Rock mit langen Bändern. Für Strand, Party und Ferien.|1 Top und 1 Rock|SE
3103|Langes Paillettenkleid mit Schnürung am Rücken|Das schmale, lange Kleid ist mit Pailletten bestickt und wird am freien Rücken geschnürt. Für Ball, Hochzeit und Silvester.|1 Kleid|
3105|Zweiteiler: Neckholder-Top und Minirock mit Print|Das Set besteht aus einem Top, das sich vorne kreuzt und im Nacken schliesst, und einem kurzen, seitlich gerafften Rock.|1 Top und 1 Rock|SE
3106|Kurzes Sportkleid mit Stufenrock|Das Sportkleid hat breite Träger, einen gekreuzten Rücken und einen Rock aus zwei Stufen. Für Tennis, Tanz und Alltag.|1 Kleid|D
3107|Sportliches Minikleid mit gekreuztem Rücken|Das kurze Kleid liegt oben an, hat einen eckigen Ausschnitt und Träger, die sich am Rücken kreuzen. Für Tennis und Freizeit.|1 Kleid|D
3108|Kurzes Kleid mit V-Ausschnitt und buntem Print|Das kurze Kleid hat einen tiefen V-Ausschnitt, weite Ärmel und einen Gürtel aus demselben Stoff. Das Muster ist bunt und grafisch.|1 Kleid|D
3109|Jeanskleid mit weiten Ärmeln und Kragen|Das lockere Jeanskleid hat einen Kragen, weite lange Ärmel und einen Farbverlauf. Du trägst es mit Stiefeln oder Sneakern.|1 Kleid|D
3110|Strandkleid im Boho-Stil mit V-Ausschnitt|Das weite Kleid hat kurze Ärmel, einen V-Ausschnitt und gemusterte Borten. Für Ferien und über den Bikini.|1 Kleid|D
3111|Jeans-Trägerkleid mit Stickerei|Das kurze Trägerkleid ist aus leichtem Stoff in Jeansblau und vorne bunt bestickt. Es fällt locker und passt zu Sandalen.|1 Kleid|D
3112|Sportkleid mit integrierten Shorts|Das ärmellose Sportkleid liegt eng an und hat Shorts eingenäht, damit beim Laufen und Springen nichts verrutscht.|1 Kleid|D
3114|Kurzes Tweedkleid mit Schleife und Plisseesaum|Das kurze Kleid hat eine grosse helle Schleife am Kragen, lange Ärmel und einen Saum aus Plissee. Für Büro, Apéro und Feier.|1 Kleid|D
3115|Tenniskleid mit integrierten Shorts|Das kurze Kleid hat helle Kanten, feine Träger und eingenähte Shorts. Für Tennis, Padel und Spaziergang.|1 Kleid|D
3116|Trägerloses Minikleid, schmal geschnitten|Das kurze Kleid ist trägerlos, liegt eng an und hat ein feines Muster. Für Sommerfest und Party.|1 Kleid|D
3117|Ärmelloses Jeanskleid, gerade geschnitten|Das Jeanskleid hat keine Ärmel, fällt gerade und hat zwei Taschen vorne. Darunter passt ein T-Shirt oder ein Pullover.|1 Kleid|D
3118|Kurzes Kleid mit V-Ausschnitt und Faltenrock|Das dunkelgrüne Stretchkleid hat einen V-Ausschnitt und einen kurzen Rock mit Falten. Für Sport und Freizeit.|1 Kleid|D
3119|Satin-Hemdblusenkleid mit Rosenprint|Das lange Kleid aus Satin hat einen Kragen, eine Knopfleiste und einen Bindegürtel. Der Rosenprint bringt Farbe in den Sommer.|1 Kleid|D
3120|Langes Kleid mit Rüschentaille und langen Ärmeln|Das lange Kleid hat eine gesmokte Taille mit Rüschen, lange Ärmel und einen weiten Rock. Für Taufe, Hochzeit und Fest.|1 Kleid|D
3121|Kurzes Kleid mit Puffärmeln und Rüschensaum|Das lockere, kurze Kleid hat lange Puffärmel und einen Rüschensaum. Mit Strumpfhose und Stiefeln geht es auch im Herbst.|1 Kleid|D
3122|Kurzes Tüllkleid im Corsagen-Stil|Das trägerlose Kleid liegt oben wie eine Corsage an, unten bauscht sich ein kurzer Rock aus Tüll. Für Abschlussball, Geburtstag und Party.|1 Kleid|D
3123|Weites Kleid mit V-Ausschnitt und Spitzensaum|Das Kleid in Wildlederoptik fällt weit, hat lange Ärmel und einen Saum mit Spitze. Für Herbst und Winter mit Stiefeln.|1 Kleid|D
3124|Langes Sommerkleid mit Blumenprint|Das lange, grüne Kleid hat kurze Ärmel, eine Knopfleiste und kleine Blumen. Für warme Tage, Stadtbummel und Ferien.|1 Kleid|D
3126|Ärmelloses Minikleid mit Stehkragen|Das kurze, schmale Kleid hat einen Stehkragen, helle Kontrastkanten und einen leicht ausgestellten Saum. Für Büro und Abend.|1 Kleid|D
3128|Trägerloses Minikleid mit Stufen und Rüschen|Das kurze Kleid liegt oben gerafft an, unten folgen Stufen mit Rüschen. Für Party und Ferien.|1 Kleid|D
3129|Langes Jeans-Latzkleid|Das lange Jeanskleid hat breite Träger, einen V-Ausschnitt und Taschen. Darunter trägst du Bluse, T-Shirt oder Rollkragenpullover.|1 Kleid|D
3130|Tenniskleid mit Shorts und Brustpolstern|Das ärmellose Kleid hat eingenähte Shorts und Brustpolster. Für Tennis, Laufen und Fitness.|1 Kleid|D
3131|Kurzes Kleid mit Spitzenkragen und Schleife|Das kurze, schwarze Kleid hat einen breiten Kragen aus Spitze, eine Schleife und einen weiten Rock.|1 Kleid|D
3132|Langes Abaya-Kleid mit Blumenprint|Das lange, weite Kleid hat lange Ärmel und einen Blumenprint auf einer Seite. Es wird ohne Kopftuch geliefert.|1 Kleid|D
3133|Langes Strickkleid mit diagonalen Streifen|Das schmale, lange Kleid hat feine Träger und diagonale Streifen in hellen Farben. Für Sommerabend und Ferien.|1 Kleid|D
3134|Strickkleid mit Stehkragen und Volantsaum|Das schmale Strickkleid reicht bis über das Knie, hat Knöpfe, Taschen und Volants an Ärmeln und Saum. Für Büro und Einladung.|1 Kleid|D
3135|Langes Strickkleid mit Stehkragen|Das warme Strickkleid reicht bis übers Knie, hat einen halbhohen Kragen und abgesetzte Bündchen. Für kalte Tage mit Strumpfhose und Stiefeln.|1 Kleid|
3136|Familien-Look mit Blumenprint: Kleid, Hemd oder Hose|Mama, Papa und Kinder tragen denselben Blumenprint. Du wählst das Teil und die Grösse, jedes Stück bestellst du einzeln.|1 Kleidungsstück nach Wahl|
4165|Jeans-Minirock im Used-Look|Der kurze Jeansrock hat einen breiten Bund mit drei Knöpfen und eine verwaschene Optik.|1 Rock|
4166|Minirock aus Stretch in vielen Modellen|Die kurzen Röcke reichen von Rüschenstufen über Karos bis zum Leopardenmuster. Du wählst Modell und Grösse, der Stoff ist sehr dehnbar.|1 Rock|
4167|Weite Jeans mit verkürztem Bein|Die Jeans ist weit geschnitten, das Bein endet über dem Knöchel. Bequem für Alltag und Freizeit.|1 Jeans|'''
K=json.load(open(B+'klkat.json')) if __import__('os').path.exists(B+'klkat.json') else {}
MAT=[('Polyester','Polyester'),('Cotton','Baumwolle'),('Rayon','Viskose'),('Viscose','Viskose'),('Nylon','Nylon'),('Linen','Leinen'),('Acrylic','Acryl'),('Spandex','Elasthan'),('Denim','Jeansstoff')]
def groessen(d):
    for o,v in d['opt']:
        if re.match('Gr',o):
            O=['XS','S','M','L','XL','XXL','2XL','XXXL','3XL','4XL','5XL','6XL'];w=[x for x in O if x in v]
            if len(w)>1:return f'Grössen {w[0]} bis {w[-1]}'
            if v and all(re.match(r'\d+ cm$',x) for x in v):z=sorted(int(x[:-3]) for x in v);return f'Körpergrössen {z[0]} bis {z[-1]} cm'
            if len(v)>1:return 'Grössen '+' und '.join(v[:2]) if len(v)==2 else 'Mehrere Grössen'
def mat(t):
    m=re.search(r'(?:[Mm]ain [Ff]abric [Cc]omposition|Material|Fabric [Nn]ame|Fabric)s?: ?([^:]{3,60})',t)
    if not m:return None
    M=[]
    for a,b in MAT:
        if a.lower() in m[1].lower() and b not in M:M.append(b)
    return M[0] if M else None
Q={}
for z in T.split('\n'):
    n,t,e,st,a=z.split('|');n=int(n);d=C[n];tx=(d['cj'] or {}).get('text','');p=[x for x in (f"Hauptmaterial: {mat(tx)}" if mat(tx) else None,groessen(d),'Fällt eher klein aus, im Zweifel eine Grösse grösser wählen' if 'Asian size' in tx else None) if x]
    assert len(t)<=60 and 60<=len(e)<=560,(n,len(t),len(e))
    r={'t':t,'e':e,'p':p+[f'Lieferumfang: {st}']}
    if a and K.get(a):
        if K[a]['s']:r['s']=K[a]['s']
        if K[a]['g']:r['g']=K[a]['g']
    Q[d['h']]=r
W={2317:{'Farbe':{'Pfirsich':'Christbaumkugeln, Rot','Modell 1':'Karomuster, bunt'}},3080:{'Farbe':{'Top':'Bluse'}},4166:{'Farbe':{'Grau':'Grau, Faltensaum','Schwarz 1':'Schwarz, Volant','Schwarz 3':'Schwarz, Rüschenstufen','Himmelblau':'Himmelblau, Rüschenstufen','Schwarz 4':'Schwarz, Falten mit Knöpfen','Dunkelgrau':'Karo mit Rüschen und Schleife','Rot':'Rot, geblümt','Schwarz 5':'Nadelstreifen, Falten','Schwarz 6':'Schwarz, Satin','Weiss':'Weiss mit Blumen'}},2333:{'Farbe':{'Weiss':'Weiss, nur Hemd','Schwarz':'Schwarz, nur Hemd','Weiss Set 1':'Weiss, Set mit schwarzen Shorts','Weiss Set 2':'Weiss, Set mit Jeansshorts schwarz','Weiss Set 3':'Weiss, Set mit Tarnmuster-Shorts','Schwarz Set 1':'Schwarz, Set mit schwarzen Shorts','Schwarz Set 2':'Schwarz, Set mit Jeansshorts blau','Schwarz Set 3':'Schwarz, Set mit Tarnmuster-Shorts','Schwarz Set 4':'Schwarz, Set mit weissen Shorts'}}}
for n,w in W.items():
    if any(w.values()):Q[C[n]['h']]['w']=w
json.dump(Q,open(B+'kl_q.json','w'),ensure_ascii=False);print(len(Q),sum(1 for r in Q.values() if any('Hauptmaterial' in x for x in r['p'])))
json.dump([f"{C[n]['h']}:{b}" for n,b in ((2044,2),(2090,1),(2107,1),(2293,5),(2317,3),(3080,3))],open(B+'kl_b.json','w'))
