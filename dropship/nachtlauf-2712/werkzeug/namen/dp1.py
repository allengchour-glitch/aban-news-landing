import json
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/'
H=json.load(open(B+'dp_h.json'));Q={};O=[];AS='Asiatische Grössen: lieber 1 bis 2 Nummern grösser wählen'
def a(i,t,e,p,w=None,opt=None):
    x=H[i];Q[x]={'t':t,'e':e,'p':p}
    if w: Q[x]['w']=w
    if opt: O.append({'h':x,'opt':opt[0],'neu':opt[1],'w':{}})
a(1,'Langes Strickkleid ohne Ärmel, Meerjungfrauen-Schnitt','Enges schwarzes Kleid mit Rundhals, das ab dem Knie in einem hellen Volant ausschwingt. Für Abendessen, Theater und Fest.',['Schwarz mit hellem Saum','Ohne Ärmel, hoher Rundhals','Grösse S bis XL',AS])
a(2,'Kurzes Sommerkleid mit Rüschenträgern, gerafft','Figurbetontes Minikleid mit gerafftem Rock, kleinen Rüschen an der Schulter und Bändel am Ausschnitt. Die Träger trägst du auf oder neben der Schulter.',['Neun Farben und Muster','Grösse S bis XXL',AS],{'Farbe':{'Weiss':'Weiss mit Punkten','Khaki':'Braune Blumen','Wassermelonenrot':'Rosarote Blumen','Saphirblau':'Blaue Blumen','Smaragdgrün':'Grüne Blumen','Schwarz-Weiss':'Schwarz-weiss gemustert','Rosarot':'Rote Rosen','Blau Blätter':'Blaue Rosen'}})
a(3,'Schulterfreies Maxikleid aus gerafftem Mesh','Enges, langes Kleid mit langen Ärmeln und freien Schultern. Der feine Stoff ist rundum in Falten gelegt.',['Feines, dehnbares Mesh','Vier Farben, S bis L',AS],{'Farbe':{'Hellgrün':'Salbeigrün'}})
a(4,'Midikleid fürs Büro mit Rüschenärmeln','Schmales Etuikleid mit Falten an der Taille und kurzen, schwingenden Ärmeln. Mit Blazer fürs Büro, ohne für die Feier.',['Hohe Taille','Sechs Farben, S bis 3XL',AS],{'Farbe':{'Lila':'Violett','Leuchtendes Grün':'Grün'}})
a(5,'Tunikakleid mit Blumenmuster, kurze Ärmel','Lockeres Kleid mit Schlitz am Ausschnitt und farbig abgesetztem Rand. Luftig genug für heisse Tage.',['Locker geschnitten, endet über dem Knie','Vier Muster, S bis XXL',AS],{'Farbe':{'Weiss':'Weiss, kleine Blumen','Weiss mit Blumen':'Weiss, grosse Blumen','Pink':'Rosa mit Blumen','Hellgrün':'Hellgrün gestreift mit Blumen'}})
a(6,'Kurzes Tunikakleid mit V-Ausschnitt und Bordüre','Gerade geschnittenes Kleid mit kurzen Puffärmeln und heller Bordüre an Ausschnitt und Ärmeln. Für Stadt, Strand und Boot.',['Aus Polyester','Fünf Farben und Muster, S bis XL',AS],{'Farbe':{'Orchid':'Blau-weiss geblümt','Dunkelgrün':'Grün geblümt','Matcha-Grün':'Salbeigrün','Pink':'Rosa'}})
a(7,'Weites Sommerkleid mit Rundhals, 1XL bis 5XL','Fliessendes Kleid in grossen Grössen mit überschnittenen, kurzen Ärmeln und gerundetem Saum.',['Aus Polyester','Vier Farben, 1XL bis 5XL','Kette auf den Fotos ist nicht dabei',AS])
a(8,'Strandkleid in Midilänge mit Volants','Weites Stufenkleid mit V-Ausschnitt und halblangen Ärmeln, das du über dem Bikini oder mit Sandalen trägst.',['Aus Polyester','Sieben Farben, S bis 3XL',AS],{'Farbe':{'Pink':'Rosa','Lila':'Flieder'}})
a(9,'Ärmelloses Minikleid mit Knopfleiste und Volant','Kurzes Kleid mit tiefem Rundausschnitt, Knöpfen bis zur Taille und schwingendem Volant.',['Fünf Farben, XS bis 3XL','Schmuck auf den Fotos ist nicht dabei',AS])
a(12,'Kurzes Chiffonkleid mit Leomuster und Volants','Luftiges, weites Kleid in Hellgrün mit Leomuster, Dreiviertelärmeln und roten Kanten an den Volants.',['Chiffon aus Polyester','Farbe Hellgrün, S bis XL',AS])
a(13,'Midikleid mit U-Boot-Ausschnitt und Stickerei','Tailliertes Kleid mit breitem Ausschnitt, weitem Rock und feiner Stickerei an Ausschnitt und Saum.',['Aus Polyester','Reissverschluss am Rücken','Weiss oder Rosa, S bis L',AS],{'Farbe':{'Pink':'Rosa'}})
a(14,'Langes, enges Trägerkleid mit grossen Blüten','Figurbetontes Maxikleid mit schmalen Trägern und übergrossen, aufgedruckten Blüten.',['Zwölf Muster, S bis XXL',AS],{'Farbe':{'Geblümt 1':'Nachtblau mit rosa Blüte','Blumenfarbe 2':'Schwarz mit roten Lilien','Geblümt 3':'Weiss mit pinker Blüte','Farbton 4':'Weiss mit roten Lilien','Farbton 5':'Hellblau mit pinker Blüte','Geblümt 6':'Nachtblau mit weissen Blüten','Geblümt 7':'Rosa geblümt','Geblümt 8':'Hellblau und Orange','Farbton 9':'Beere mit pinken Blüten','Farbton 10':'Rosa und Lachs','Farbton 11':'Nachtblau mit blauen Blüten','Farbton 18':'Weinrot mit roten Lilien'}},('Farbe','Muster'))
a(16,'Hemdjacke für Herren in Tweed-Optik, weit','Grob gewebte Überjacke mit Kragen, Druckknöpfen und zwei Brusttaschen. Locker über Pullover oder T-Shirt.',['Mischgewebe mit Polyester','Schwarz oder Beige, M bis 3XL',AS],{'Farbe':{'Aprikose':'Beige'}})
a(20,'Umhängetasche für Herren mit Griff, zwei Grössen','Hochformatige Tasche mit Tragegriff, Schultergurt und mehreren Fächern mit Reissverschluss. Platz für Handy, Portemonnaie und Schlüssel.',['Oxford-Gewebe, Futter aus Polyester','Gurt verstellbar','Klein oder Gross, fünf Farben'],{'Farbe':{'Armeegrün':'Olivgrün','Blau':'Petrol'}})
a(24,'Wasserschuhe mit Schnellschnürung, Grösse 35 bis 48','Leichte Schuhe für Bach, Badi und Strand: Das Netzgewebe lässt Wasser ablaufen, die biegsame Sohle schützt vor spitzen Steinen. Die Schnürung ziehst du mit einem Griff fest.',['Netzgewebe, trocknet rasch','Griffige, biegsame Sohle','Grösse 35 bis 48, fünf Farben'],{'Farbe':{'Lila':'Violett'}})
json.dump(Q,open(B+'dp1_q.json','w'),ensure_ascii=False);json.dump(O,open(B+'dp1_opt.json','w'),ensure_ascii=False);print(len(Q))
# Doppelte: welche gehen, welche bleiben
P=json.load(open(B+'doppelplan.json'))
for p in P:
    if p['bleibt'].startswith('manner-tasche'): p['bleibt'],p['weg']=p['weg'],p['bleibt'];p['flip']=1
I=json.load(open(B+'doppelinfo.json'))
S=[{'h':p['weg'],'tag':'dublette-cjpraefix','ziel':'/products/'+p['bleibt'],'entwurf':True} for p in P]
T=[{'h':p['weg'],'plus':['dublette-original-'+I[p['bleibt']]['id'].split('/')[-1]],'minus':[]} for p in P]
# Kategorien des weggehenden Artikels dem bleibenden mitgeben
for p in P:
    a_,b_=set(t for t in I[p['weg']]['tags'] if t.startswith('sort-')),set(I[p['bleibt']]['tags'])
    if a_-b_: print(p['bleibt'][:44],'bekommt',sorted(x[5:] for x in a_-b_))
S.append({'h':'motorrad-usb-stick-im-cartoon-design-638976','tag':'marken-nachahmung-nicht-live','ziel':'/collections/usb-flash-sticks','entwurf':True})
json.dump(S,open(B+'dp_sperr.json','w'),ensure_ascii=False);json.dump(T,open(B+'dp_tag.json','w'),ensure_ascii=False);print(len(S))
