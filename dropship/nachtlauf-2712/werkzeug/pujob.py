import json,re
A=json.load(open('punk_a.json',encoding='utf8'));K=lambda *a:dict(a)
Z={'6':'15','7':'18','7.5':'19','8':'20','8.5':'21,5','9':'23','16':'40','18':'45','20':'50','22':'55','24':'60','26':'65'}
T={
0:('Tennisarmband mit schwarzen Steinen, 4 mm',{},{'Grösse':'Länge'}),
1:('Lange Punk-Halskette, mehrreihig, im Vintage-Look',{},{}),
2:('Totenkopf-Ring aus Titanstahl, silberfarben',{},{},None,3,[0]),
3:('Totenkopf-Ring mit Flammen aus Titanstahl',{},{}),
4:('Taillenkette mit Skeletthand, Weiss',{},{}),
5:('Armband mit zwei Totenköpfen, Titanstahl',{'Farbe':K(('Schwarztotenkopf KB125348 BDJX','Schwarz'),('Stahlfarbentotenkopf','Stahlfarben'),('Goldtotenkopf','Goldfarben'))},{},None,2),
6:('Breites Totenkopf-Armband für Herren, Titanstahl',{'Grösse':K(('24.5cm','24,5 cm'))},{'Grösse':'Länge'}),
7:('Gothic-Armband mit Spitzen, handgemacht',{'Modell':K(('Schutzarmband','18,5 cm, für Handgelenke bis 16 cm'),('Armband Überlänge','21 cm, für Handgelenke ab 16,5 cm'))},{'Modell':'Länge'},None,3),
8:('Hip-Hop-Armband mit bunten Steinen',{'Farbe':K(('Platin','Silberfarben'),('Gold','Goldfarben'))},{}),
9:('Kettenarmband im Vintage-Look, Titanstahl',{},{'Grösse':'Länge'},None,1),
10:('Armreif mit zwei Totenköpfen, dunkel',{},{},None,3),
11:('Panzerarmband aus Edelstahl, goldfarben',{'Ausführung':K(('Gold','Goldfarben, 10 mm'),('Gold 12mm','Goldfarben, 12 mm'),('Gold 10mm','Goldfarben, 10 mm, kurz'))},{'Grösse':'Länge'}),
12:('Hip-Hop-Armband mit blauen Steinen, 6 mm',{'Farbe':K(('Gold Breite 6mm','Goldfarben'),('Platin Breite 6mm','Silberfarben'))},{}),
13:('Kurze Panzerkette mit Zirkonia, goldfarben',{},{}),
14:('Breiter Holz-Armreif mit Nieten',{'Farbe':K(('Schwarz 3011','Schwarz'),('Rot 3011','Rot'),('Braun 3011','Braun'))},{}),
15:('Breiter Armreif in asymmetrischer Form',{},{}),
16:('Breiter Hip-Hop-Ring mit fünf Reihen Zirkonia',{},{}),
17:('Lederarmband mit Axt oder Hammer, Edelstahl',{'Farbe':K(*[(f'{n} Farbe',v) for n,v in enumerate(['Axt mit Drache, Gold','Axt mit Drache, Silber','Breite Axt, Gold','Breite Axt, Silber','Axt mit Knotenmuster, Gold','Axt mit Knotenmuster, Silber','Runde Doppelaxt, Gold','Runde Doppelaxt, Silber','Hammer, Gold','Hammer, Silber','Axt mit Rillen, Gold','Axt mit Rillen, Silber','Kleiner Hammer, Gold','Kleiner Hammer, Silber','Spitzhacke, Gold','Spitzhacke, Silber','Kleine Axt, Gold','Kleine Axt, Silber'],1)])},{'Farbe':'Motiv'}),
18:('Tennisarmband mit Zirkonia, 5 mm',{'Farbe':K(('Gold','Goldfarben'),('Silber','Silberfarben'))},{}),
19:('Armband aus Totenköpfen, Titanstahl',{},{}),
20:('Armband mit bunten Zirkonia-Augen',{'Farbe':K(('Gold','Goldfarben'),('Silber','Silberfarben'))},{}),
23:('Tennisarmband mit Zirkonia, 3 bis 5 mm breit',{'Farbe':K(('Gold','Goldfarben'),('Platin','Silberfarben'))},{}),
24:('Lederarmband für Herren in der Geschenkbox',{'Modell':K(('Stil B','Knoten, Karte «To my Grandson»'),('Stil A','Kreuz, Karte «To my Grandson»'),('Stil C','Kreuz, in der Holzbox'))},{'Modell':'Ausführung'}),
25:('Geflochtenes Lederarmband mit Totenkopf',{'Farbe':K(('Rot Leder','Rot'),('Schwarz Leder','Schwarz'))},{}),
26:('Totenkopf mit Gasmaske, Anhänger oder Halskette',{'Farbe':K(('Vintage','Antik-Look'),('Gold','Goldfarben'),('Stahl','Stahlfarben'))},{}),
27:('Panzerarmband mit passendem Ring, mit Zirkonia',{'Farbe':K(('Gold Set','Goldfarben'),('Silber Set','Silberfarben'))},{}),
28:('Punk-Ringe mit Krallen, 3er-Set',{'Farbe':K(('Weiss Iris-Effekt','Silber mit Regenbogen-Kralle'),('Schwarz Iris-Effekt','Schwarz mit Regenbogen-Kralle'),('Gold Iris-Effekt','Gold mit Regenbogen-Kralle'))},{}),
29:('Gothic-Ring mit Leviathan-Kreuz, Titanstahl',{},{}),
30:('Totenkopf-Ring mit roten Augen, Edelstahl',{},{}),
31:('Armreifen mit Nieten, 3er-Set, Gold und Silber',{},{},None,1),
32:('Auffälliger Hip-Hop-Ring mit Zirkonia',{},{}),
33:('Anhänger Totenkopf mit Schlange, Edelstahl',{'Farbe':K(('Stahlfarbe Ohne Kette','Nur Anhänger'),('Stahlfarbe Mit Kette','Anhänger mit Kette'))},{'Farbe':'Ausführung'}),
34:('Armreif mit zwei funkelnden Totenköpfen',{'Farbe':K(('Gold Weiss Diamant','Goldfarben, weisse Steine'),('Schwarz Schwarz Diamant','Schwarz, schwarze Steine'))},{}),
35:('Siegelring mit Relief für Herren, Edelstahl',{},{}),
36:('Gliederarmband mit Zirkonia, silberfarben',{},{}),
37:('Armreif mit Leopardenköpfen, Messing',{},{}),
38:('Totenkopf-Anhänger aus Messing',{},{}),
39:('Titanstahlkette mit kleinen Totenköpfen',{},{}),
40:('Grosse Gliederkette, goldfarben',{},{}),
41:('Ring mit Totenkopf und Knochen, Titanstahl',{},{}),
42:('Punk-Kette mit Stachelgliedern',{'Farbe':K(('Halskette 45cm','Halskette, 45 cm'),('Halskette 60cm','Halskette, 60 cm'))},{'Farbe':'Ausführung'}),
43:('Piratenring mit Totenkopf und Säbeln, Edelstahl',{},{}),
44:('Hip-Hop-Set: Uhr, Armband und Kette',{'Farbe':K(('Gold','Goldfarben'),('Silber','Silberfarben'))},{}),
}
O=[]
for i,p in enumerate(A):
    t=T.get(i);j={'i':i,'h':p['handle'],'id':p['id'],'alt':p['title']};opt={o['name']:o['values'] for o in p['options']}
    if not t:continue
    w={}
    for on,m in t[1].items():
        if on not in opt or [a for a in m if a not in opt[on]]:print('FEHLT',i,on,[a for a in m if a not in opt.get(on,[])],opt)
        w[on]={a:b for a,b in m.items() if a!=b}
    for on,V in opt.items():
        for v in V:
            m=re.match(r'^(?:(Armband|Halskette) )?(\d{1,2}(?:\.5)?) Zoll$',v)
            if m and m[2] in Z:w.setdefault(on,{})[v]=(m[1]+', ' if m[1] else '')+f"{Z[m[2]]} cm ({m[2].replace('.',',')} Zoll)"
            m=re.match(r'^(1[5-9]5|20\d) mm$',v)
            if m:w.setdefault(on,{})[v]=str(int(m[1])/10).replace('.',',')+' cm'
            if v in('Sieben','Sechs'):w.setdefault(on,{})[v]={'Sieben':'7 Totenköpfe','Sechs':'6 Totenköpfe'}[v]
    j.update(t=t[0],w=w,on={a:b for a,b in t[2].items() if a in opt})
    if len(t)>4:j['vorn']=t[4]
    if len(t)>5:j['weg']=t[5]
    if len(t[0])>60:print('LANG',t[0])
    O.append(j)
json.dump(O,open('pu_job.json','w'),ensure_ascii=False);print(len(O));[print(j['i'],j['w'],j['on']) for j in O if j['i'] in(8,11,18,23,25,39)]
