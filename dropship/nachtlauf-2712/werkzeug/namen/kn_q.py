import json
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/';L=json.load(open(B+'kn0.json'));O={};an={}
for l in open(B+'frisch6.jsonl',encoding='utf8'):
    d=json.loads(l);O[d['handle']]=[v['name'] for o in d['options'] for v in o['optionValues']];an[d['title'].lower()]=d['handle']
for f in ('st_tit.json','na_tit.json','nl_tit.json','nz_tit.json'):
    for l in json.load(open(B+f)): an[(l.get('t') or '').lower()]=l['h']
T={2:('Press-on-Nägel in Nude mit Marmor- und Goldmuster','Kunstnägel in zartem Nude, einzelne mit Marmorierung und Goldflecken. Ruhig genug fürs Büro, schön genug für ein Fest.'),
8:('Press-on-Nägel in Weiss mit Schleife, spitz und lang','Lange, spitze Kunstnägel in Milchweiss. Schleife, Flügel und ein dunkles Medaillon sitzen auf einzelnen Nägeln.'),
26:('Press-on-Nägel in Nude mit kleinen Schleifen','Zarte Kunstnägel in hellem Nude mit kleinen Schleifen und Perlen. Mehrere Designs zur Wahl.'),
53:('Press-on-Nägel mit Kamelien und Farbverlauf, 18 Designs','Kunstnägel mit erhabenen Kamelien, feinem Glitzer und weichem Farbverlauf. Du wählst aus 18 Designs in vier Grössen.'),
71:('Press-on-Nägel in Nude mit Strass am Nagelbett','Kunstnägel in hellem Nude. Kleine Strasssteine am Nagelbett sorgen für den Akzent.'),
74:('Press-on-Nägel in Grau mit Schleifen und Sternen','Kunstnägel in schimmerndem Grau mit aufgesetzten Schleifen und kleinen Sternen.'),
81:('Press-on-Nägel in Rosa und Silber mit Blüten, Mandelform','Mandelförmige Kunstnägel in Rosa und durchsichtigem Silber, mit erhabenen Blüten und feinen Linien.'),
83:('Press-on-Nägel in Hellgrün mit Schimmer, kurz','Kurze Kunstnägel in zartem Hellgrün mit Perlglanz. Passt zu Frühlingsfarben und hellem Schmuck.'),
86:('Press-on-Nägel in Beige mit Cat-Eye-Schimmer, kurz','Kurze Kunstnägel in warmem Beige. Der Cat-Eye-Schimmer wandert mit dem Licht über den Nagel.'),
88:('Press-on-Nägel mit Sternen in Schwarz, Mint und Weiss','Kurze Kunstnägel, auf denen sich Schwarz, Mint und Weiss abwechseln, mit grossen und kleinen Sternen.'),
89:('Press-on-Nägel in Rosa mit gelber Spitze und Blüte','Lange Kunstnägel in Mandelform, rosa mit hellgelber Spitze. Eine plastische Blüte sitzt auf einzelnen Nägeln.'),
96:('Press-on-Nägel in Weinrot und Rosa mit Rosen','Kunstnägel in Weinrot und Zartrosa mit gemalten Rosen und Blättern.'),
98:('Press-on-Nägel in Orange und Pink mit Blüten','Leuchtende Kunstnägel mit Farbverlauf von Pink zu Orange und weissen Blüten in Linien gezeichnet.'),
104:('Press-on-Nägel in Schwarz und Rosa mit Herzen, spitz','Spitze Kunstnägel in Schwarz und Rosa mit Herzen, Schnürung und kleinen Schleifen.'),
117:('Press-on-Nägel in Meergrün mit Muschelmotiv','Kunstnägel in schimmerndem Meergrün. Muschelformen und kleine Perlen erinnern an Ferien am Wasser.'),
122:('Press-on-Nägel für die Füsse in Nude mit Glitzer','Kunstnägel für die Zehen, in Nude mit feinem Glitzer. Praktisch für Sandalenwetter und Ferien.'),
123:('Press-on-Nägel in Gelb mit Leopardenmuster','Kunstnägel in kräftigem Gelb mit schwarzem Leopardenmuster, kurz oder lang.'),
133:('Press-on-Nägel French in Rosé, fünf Ausführungen','Klassischer French-Look in zartem Rosé mit weicher, weisser Spitze. Fünf Ausführungen zur Wahl.'),
135:('Press-on-Nägel in Nude mit Schmetterling, lang','Lange Kunstnägel in durchscheinendem Nude. Ein schillernder Schmetterling sitzt auf einzelnen Nägeln.'),
136:('Press-on-Nägel mit Bären in Braun und Beige, kurz','Kurze Kunstnägel mit kleinen Bären, Karos und Keksmustern in Braun und Beige.'),
137:('Press-on-Nägel in Blau und Schwarz mit Bärchen, kurz','Kurze Kunstnägel in Hellblau und Schwarz, mit Bärchen und kleinen Sternen bemalt.'),
141:('Press-on-Nägel in Rosé mit Sternen und Glitzer, lang','Lange Kunstnägel in Rosé mit Perlen, Sternen und einem Hauch Glitzer.'),
143:('Press-on-Nägel in Blau mit Streifen und Schleife','Lange Kunstnägel in Hell- und Dunkelblau mit silbernen Streifen. Eine Schleife sitzt auf einzelnen Nägeln.'),
156:('Press-on-Nägel in Schwarz und Gold im Vintage-Look','Kunstnägel in Schwarz mit goldenen Blüten, Ranken und dunklen Steinen. Mehrere Formen und vier Grössen.'),
158:('Press-on-Nägel in Flieder mit Perlen und Kreuzen','Kunstnägel in Flieder, dicht verziert mit Perlenlinien, Steinen und schwarzen Kreuzen.'),
165:('Press-on-Nägel in Nude mit Strass, schmal und lang','Schmale, lange Kunstnägel in Nude mit kleinen Strasssteinen und einer feinen Linie.'),
170:('Press-on-Nägel in Grün mit weissen Rosen, kurz','Kunstnägel in durchscheinendem Grün mit plastischen weissen Rosen, geliefert in der Box.'),
172:('Press-on-Nägel, klar mit rosa Blüten und Steinen','Durchsichtige Kunstnägel mit rosa Blüten, kleinen Steinen und Glitzer. Zwei Formen und vier Grössen.'),
174:('Press-on-Nägel in Graubraun mit Strasslinien','Kunstnägel in Graubraun mit schimmernden Linien aus kleinen Steinen.'),
177:('Press-on-Nägel French in Pfirsich, kurz und oval','Kurze, ovale Kunstnägel in Pfirsich mit schmaler heller Spitze. Unauffällig und alltagstauglich.'),
179:('Press-on-Nägel in Schwarz und Weiss mit Farbverlauf','Kunstnägel, bei denen Schwarz und Weiss wie Tusche ineinanderlaufen. Drei Ausführungen zur Wahl.'),
184:('Press-on-Nägel mit Sternen und Streifen, Rot und Blau','Bunter Mix aus Kunstnägeln mit Sternen und Streifen in Rot, Weiss und Blau. In der Sortierbox.'),
187:('Press-on-Nägel, klar in Rosa mit feinen Blüten','Durchscheinende Kunstnägel in Rosa mit feinen Blüten und etwas Glitzer.'),
192:('Press-on-Nägel mit Wellen und Seestern, hellblau','Kunstnägel in Hellblau und Weiss mit Wellen, Sandtönen und einem plastischen Seestern.'),
196:('Press-on-Nägel in Schwarz mit Sternen und Spiralen','Kurze Kunstnägel in Schwarz und Nude, bemalt mit Sternen, Spiralen und Linien.'),
198:('Press-on-Nägel mit Sternen in Rot, Weiss und Blau','Drei Sets Kunstnägel mit Sternen und Streifen in Rot, Weiss und Blau. Geliefert in der Sortierbox.'),
204:('Press-on-Nägel in Braun, Creme und Gold, kurz','Kurze Kunstnägel in Braun und Creme mit Goldspuren, Steinen und einer plastischen Blüte.'),
205:('Press-on-Nägel in Silberblau mit Schmetterlingen','Kunstnägel in Silberblau, dicht besetzt mit Glitzer, feinen Linien und silbernen Schmetterlingen.'),
208:('Press-on-Nägel in Rosé mit roten Herzen','Glänzende Kunstnägel in Rosé. Kleine dunkelrote Herzen sitzen an den Spitzen.'),
210:('Press-on-Nägel in Petrol und Silber, kurz','Kurze Kunstnägel in schimmerndem Petrol, abwechselnd mit Silber und Glitzer.'),
211:('Press-on-Nägel in Weinrot und Nude mit Schleifen','Lange Kunstnägel in Nude mit weinroter Spitze, Schleifen, Punkten und Perlen.'),
213:('Press-on-Nägel in Rosa mit Blüten und Perlglanz','Kunstnägel in Zartrosa mit erhabenen Blüten und schimmerndem Perlglanz.'),
214:('Press-on-Nägel in Nude mit grünen und goldenen Steinen','Kunstnägel in Nude, verziert mit Steinen in Grün und Gold wie ein kleines Schmuckstück.'),
215:('Press-on-Nägel French mit Schleife, schwarz oder rot','Kunstnägel im French-Look mit schwarzer Spitze und Schleifen oder in Rot mit Sternen.'),
220:('Press-on-Nägel in Perlweiss, Mandelform','Schlichte Kunstnägel in Perlweiss. Passt zu jedem Kleid und zu jedem Schmuck.'),
275:('Press-on-Nägel French in Weinrot mit goldenen Sternen','Kunstnägel in Rosé mit weinroter Spitze, goldenen Sternen und dunklen Blüten.'),
281:('Press-on-Nägel in Weiss mit Blumenranken und Steinen','Kunstnägel in Milchweiss mit kleinen bunten Blumenranken, grünen Steinen und Perlen.'),
283:('Press-on-Nägel in Perlweiss mit Schimmersteinen, kurz','Kurze Kunstnägel in Perlweiss mit grossen, schillernden Steinen.'),
288:('Press-on-Nägel in Weiss mit grünen Blättern, lang','Lange Kunstnägel in Weiss mit gemalten grünen Blättern und feinen goldenen Linien.'),
291:('Press-on-Nägel in Braun mit Linien und Perlen, kurz','Kurze Kunstnägel in Dunkelbraun und Nude mit hellen Linien und einer Perlenreihe.'),
293:('Press-on-Nägel in Rosé mit Schimmer, zehn Stück','Zehn Kunstnägel in schimmerndem Rosé. Mehrere Formen und Grössen zur Wahl.'),
294:('Press-on-Nägel in Silbergrau mit Cat-Eye-Schimmer','Kurze, breite Kunstnägel in Silbergrau. Der Schimmer bewegt sich mit dem Licht.'),
299:('Press-on-Nägel in Beige mit Blütenmuster, kurz','Kurze Kunstnägel in Beige, einzelne durchsichtig mit kleinen Blüten.')}
Q={}
for i,(t,e) in T.items():
    h=L[i][0];w=O.get(h,[]);gr=any(x.strip() in ('XS','S','M','L') or x.startswith(('XS','S ','M ','L ')) for x in w)
    p=(['Grösse nach der Tabelle bei den Fotos wählen, im Zweifel grösser und zurechtfeilen'] if gr else ['Passform am eigenen Nagel prüfen, zu breite Nägel zurechtfeilen'])+['Mit Klebepads für einen Abend, mit Nagelkleber für mehrere Tage','Mehrmals verwendbar, wenn du sie vorsichtig ablöst']
    Q[h]={'t':t,'e':e,'p':p}
Q[L[4][0]]={'t':'Nageltips-Set mit 500 Stück, Nagelschneider und Feile','e':'Alles für die Verlängerung mit Gel oder Acryl: 500 Nagelspitzen in der Sortierbox und das Werkzeug zum Kürzen und Feilen.','p':['500 Tips in mehreren Grössen','Ganze, halbe oder French-Tips, siehe Auswahl','Grosses Set mit weiterem Zubehör wie Schablonen und Zierband','Gel, Acryl und Nagelkleber gehören nicht dazu']}
Q[L[15][0]]={'t':'Press-on-Nägel French, 150 Stück in 15 Grössen','e':'Klassischer French-Look zum Aufkleben, mit weisser oder schwarzer Spitze. 150 Nägel reichen für viele Anlässe.','p':['150 Nägel in 15 Grössen','Weisse Spitze auf Rosa oder Nude, schwarze Spitze auf Nude','Form nach der Nummer auf dem Foto wählen']}
Q[L[278][0]]={'t':'Pailletten und Glitzer für Nageldesign, 48 Fläschchen','e':'Feine Pailletten in 48 Farben, jede in ihrem eigenen Fläschchen. Zum Einstreuen in den feuchten Lack oder in Gel.','p':['48 Farben, Zusammenstellung nach Vorrat','Auch für Karten und Handyhüllen','Nicht für Kinder unter drei Jahren, Kleinteile']}
t=[q['t'] for q in Q.values()];assert len(set(t))==len(t)
for h,q in Q.items():
    if an.get(q['t'].lower(),h)!=h: print('doppelt',q['t'],an[q['t'].lower()])
    if not 24<=len(q['t'])<=60: print('Länge',len(q['t']),q['t'])
    if len(q['e'])<60: print('kurz',len(q['e']),q['t'])
json.dump(Q,open(B+'kn_q.json','w'),ensure_ascii=False)
a={f'150 Stück französische Press-on-Nägel {k:02d}':('Weiss auf Rosa' if k<6 else 'Weiss auf Nude' if k<11 else 'Schwarz auf Nude')+f', Form {k:02d}' for k in range(1,16)}
json.dump([{'h':L[15][0],'opt':None,'neu':'Farbe und Form','w':a},{'h':L[4][0],'opt':None,'neu':'Ausführung','w':{'Transparent Halb Gross':'Grosses Set, klar, halbe Tips','Transparent French Gross':'Grosses Set, klar, French-Tips','Transparent Voll Gross':'Grosses Set, klar, ganze Tips','Transparent Voll Sticker':'Kleines Set, klar, ganze Tips','Natur Voll Panzer':'Kleines Set, naturweiss, ganze Tips','Transparent French Panzer':'Kleines Set, klar, French-Tips','Transparent Halb Sticker':'Kleines Set, klar, halbe Tips','Natur Halb Panzer':'Kleines Set, naturweiss, halbe Tips','Natur French Panzer':'Kleines Set, naturweiss, French-Tips'}}],open(B+'kn_opt.json','w'),ensure_ascii=False)
on={}
for l in open(B+'frisch6.jsonl',encoding='utf8'):
    d=json.loads(l)
    if d['handle'] in (L[4][0],L[15][0]): on[d['handle']]=d['options'][0]['name']
P=json.load(open(B+'kn_opt.json'))
for x in P: x['opt']=on[x['h']]
json.dump(P,open(B+'kn_opt.json','w'),ensure_ascii=False)
json.dump([{'h':L[278][0],'plus':['sort-nagelsticker-nail-art'],'minus':['sort-kunstnaegel']},{'h':L[0][0],'plus':['sort-nagelsticker-nail-art'],'minus':['sort-kunstnaegel']}],open(B+'kn_tag.json','w'));print(len(Q))
