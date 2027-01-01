import json
B='/tmp/claude-0/s/427061884732/scratchpad/gmc/';A=json.load(open(B+'st_idx.json'));T={int(k):v for k,v in json.load(open(B+'st_T.json')).items()}
F='Farbe';W={}
W[8]={F:{'XPKCS1':'Rosa mit Zweigen','XPKCS2':'Beige mit Rosen','XPKCS3':'Ocker mit Streifenmuster','XPKCS4':'Creme mit orangen Blumen','XPKCS5':'Grau mit Blumen','XPKCS6':'Grün mit weissen Blüten','XPKCS7':'Weiss mit schwarzen Punkten'}}
W[47]={F:{'Fairy':'Blüte, Lachs','Bobo':'Wellen, Lachs','Rautenblume':'Blume im Rahmen, Lachs','Schild':'Pfeil, Lachs','Fenster':'Gitter, Lachs','Violett':'Blüte, Lila','Bobo Lila':'Wellen, Lila','Rautenblume Lila':'Blume im Rahmen, Lila','Schild Lila':'Pfeil, Lila','Schild Blau':'Pfeil, Türkis','Bobo Blau':'Wellen, Türkis','Fairy Blau':'Blüte, Türkis','Fairy Grau':'Blüte, Graublau','Rautenblume Grau':'Blume im Rahmen, Graublau','Bobo Grau':'Wellen, Graublau','Schild Grau':'Pfeil, Graublau','Initial Rosa':'Schlicht mit Rüschen'}}
W[98]={'Modell':{'Modell A':'Bögen, Creme mit Ocker','Modell B':'Zickzack mit Bommeln','Modell C':'Rauten, Creme'}}
W[104]={F:{'2-761-Gelb Langarm':'Gelb','Weiss, Schnalle':'Weiss, zweite Ausführung'}}
W[108]={'Modell':{'1':'Teller gross, 28 cm','2':'Teller klein, 21.5 cm','3':'Tasse, 460 ml'}}
W[110]={F:{'Rot, Standard Edition':'Rot','Weiss, Standard Edition':'Weiss','Schwarz, Standard Edition':'Schwarz'}}
W[113]={F:{'Beige mit schwarzen Blumen':'Beige, schwarze Blumen','Geblümt 1':'Grafikmuster, Beige und Schwarz'}}
W[114]={F:{'Schwarz':'Matt, schwarze Naht','Bright Surface':'Glanz, hohe Lasche','Schwarz, Glänzendes Leder':'Leichter Glanz','Schwarz, Yogon':'Matt, glatte Kappe','Schwarz glänzend':'Glanz, glatte Kappe'}}
W[116]={F:{'Dunkelgrau Muster 2':'Dunkelgrau, zweite Ausführung'}}
W[122]={F:{'Wie abgebildet':'Creme mit schwarzen Herzen'}}
W[126]={F:{'Modell 1':'Creme mit blauem Ornament'}}
W[146]={F:{'Rot, Standard':'Rot mit Schwarz','Grün, Standard':'Grün mit Braun','Rot · Erhöhung':'Rot mit Schwarz, erhöht','Grün · Erhöhung':'Grün mit Braun, erhöht'}}
W[148]={F:{'Grün':'Oliv gemustert','Muster 27':'Petrol mit Blumen'}}
W[167]={'Modell':{'A':'Band Schwarz, Zifferblatt Creme','B':'Band Schwarz, Zifferblatt Schwarz','C':'Band Schwarz, Zifferblatt Schwarz-Kupfer','D':'Band Schwarz, Zifferblatt Kupfer','E':'Band Braun, Zifferblatt Schwarz','F':'Band Schwarz, Zifferblatt Weiss'}}
W[169]={F:{'Muster 39':'Bunte Blüten auf Weiss','Muster 1':'Bunte Blüten auf Türkis'}}
W[171]={'Modell':{'A':'Schwarz','B':'Stahl, Lünette Blau','C':'Schwarz, Lünette Kupfer','D':'Roségold, Lünette Blau','E':'Blau'}}
W[176]={F:{'Tief Crazy Horse':'Dunkelbraun','Schwarz Crazy Horse':'Schwarz, glatt','Schwarz Litschi Muster':'Schwarz, genarbt'}}
W[183]={F:{'Dunkel Crazy Horse':'Dunkelbraun','Hell Tee':'Cognac','Schwarz Hintergrund Kaffee':'Schwarz mit braunem Schimmer'}}
W[212]={F:{'4214 Karbongrau':'Grau mit Farbstreifen','4214 Schwarz':'Schwarz mit Farbstreifen','4214 M Grau':'Creme mit Farbstreifen','4214 Weiss':'Weiss mit Farbstreifen','4215 Weiss':'Weiss (4215)','4215 Schwarz':'Schwarz (4215)','4215 Karbongrau':'Grau (4215)','4218 Graphitgrau':'Graphitgrau (4218)','4211 Schwarz':'Schwarz (4211)','4212 Weiss':'Weiss (4212)','4212 Schwarz':'Schwarz (4212)','4213 Schwarz':'Schwarz (4213)','4213 Weiss':'Creme (4213)','4213 Hellblau':'Hellblau (4213)','4213 Lila':'Lila (4213)'}}
W[219]={F:{'Aprikose':'Beige','Set':'3er-Set: Beige, Schwarz, Weiss'}}
W[241]={F:{'Grosses Karomuster Blume':'Schwarz mit Webkaro'}}
W[250]={F:{'Vermilion':'Zinnoberrot'}}
W[253]={F:{'Hellgrau':'Taupe, Knopfleiste','Kurzarm (05130217)':'Grün, Knopfleiste','Kurzarm (05130218)':'Beige, Henley-Kragen','Kurzarm (05130219)':'Hellblau, Henley-Kragen','Kurzarm (05130220)':'Schwarz, Henley-Kragen','Grau':'Grau, langarm','Kurzarm Grau':'Grau, Henley-Kragen'}}
W[254]={F:{'Modell 1':'Flieder','Weiss A':'Weiss, zweite Ausführung'}}
W[294]={'Ausführung':{'Modell 1':'Skelett, Blau und Grün','Modell 2':'Blumen, Gelb und Blau'}}
W[296]={'Ausführung':{'Modell 1':'Creme mit Dunkelblau','Modell 2':'Rosa mit Bordeaux'}}
W[317]={F:{'Modell 1':'Dunkelblau','Modell 2':'Grau, Wildlederoptik','Modell 3':'Schwarz','Modell 4':'Dunkelbraun','Modell 5':'Braun'}}
W[338]={F:{'Schwarz':'Längsstreifen','Wie abgebildet 2':'Grafikmuster'}}
W[352]={F:{'8819, Hellschwarz, ohne Schnüren':'Schwarz glänzend, mit Kappe','8819, Hellbraun, ohne Schnüren':'Braun glänzend, mit Kappe','8810, Hellschwarz, ohne Schnüren':'Schwarz glänzend','8810, Hellbraun, ohne Schnüren':'Braun glänzend','6008, Mattschwarz, ohne Schnüren':'Schwarz matt','8810, Glanzschwarz, ohne Erhöhung':'Schwarz glänzend, erhöht','8810Braun hyperplasia':'Braun glänzend, erhöht'}}
W[363]={F:{'Schwarz 5557':'Schwarz','Braun 5557':'Braun'}}
W[366]={F:{'Silber / Ozeanblau':'Silber-Hellblau','Silberblau':'Silber-Blau','Gold-Meerblau':'Gold-Hellblau','Silber-Apfelgrün':'Silber-Grün','Gold-Apfelgrün':'Gold-Grün','Silber-Rosarot':'Silber-Pink','Gold-Rosarot':'Gold-Pink'}}
W[371]={F:{'Braun Herren':'Braun (Herren)','Schwarz, Für Herren':'Schwarz (Herren)','Schwarz, Damenschuhe':'Schwarz (Damen)','Lila Damen':'Lila (Damen)','Milchteefarbe, Für Damen':'Milchtee (Damen)','Braun, Damenschuhe':'Braun (Damen)','Beige 5001':'Beige','Beige-Schwarz 5001':'Beige mit Schwarz','Silber, 31061, Paarmodelle':'Silber (31061)','Grau, 31061, Paar':'Grau (31061)','Beige, für Paare':'Beige (31061)','Silber, 223889, Paarmodelle':'Silber (223889)','Beige Couple':'Beige (223889)','Grau, 223889, Paar Stil':'Grau (223889)','Damen Silber Netz':'Silber, Netz (Damen)','Damen Grau Netz':'Grau, Netz (Damen)'}}
W[433]={F:{'Sweater 01':'Gemälde, Dunkel','Sweater 02':'Gemälde, Braun','Sweater 03':'Schriftzug «Show Lovers»','Sweater 04':'Wolken, Türkis','Sweater 05':'Gesichter, Braun','Sweater 06':'Blumen und Falter','Sweater 07':'Figuren, Bordeaux','Sweatshirt 08':'Barock, Dunkel','Sweatshirt 09':'Wellen, Blau','Sweatshirt 10':'Wellen, Grau','Sweatshirt 11':'Flecken, Schwarz','Sweatshirt 12':'Flecken, Braun'}}
W[429]={F:{'Braun (P2426BQZ)':'Braun, Standard','Braun (P2426BQZH)':'Braun, bessere Lederqualität'}}
W[458]={F:{'Hanf, Blanko Weiss':'Naturweiss','Twist Grün':'Grün'}}
W[493]={F:{'2652 Schwarz':'Schwarz (2652)','2652 Grau':'Grau (2652)','2652 Armeegrün':'Armeegrün (2652)'}}
W[501]={F:{'Schwarz 1':'Glatte Riemen','Schwarz 2':'Schnallenriemen','Schwarz 3':'Flechtriemen'}}
W[504]={F:{'Schwarz 9T008':'Schwarz','Braun 9T008':'Braun'}}
W[509]={F:{'Brauner Gürtel auf Schwarz':'Schwarz mit braunem Riemen','Schwarzer Hintergrund und Rot':'Schwarz mit rotem Riemen','Dunkler Hintergrund Hellblau':'Dunkelblau mit hellblauem Riemen','Khakischwarz':'Khaki mit schwarzem Riemen','Brauner Gürtel, Gelblich':'Khaki mit braunem Riemen','Khaki Hintergrund Rot':'Khaki mit rotem Riemen','Blauer Hintergrund Blau':'Blau mit hellblauem Riemen','Gelb, Blau Hintergrund':'Blau mit gelbem Riemen','Gelb auf schwarzem Hintergrund':'Schwarz mit gelbem Riemen'}}
W[540]={'Ausführung':{'Modell 1':'Weiss mit Lavendelblüten','Modell 2':'Aquarell, Gelb und Rosa','Modell 3':'Streifen, Blau und Grün','Modell 4':'Grosse Blüten, Lila und Gelb','Modell 5':'Bunte Blüten, Pink','Modell 6':'Batik, Mint','Modell 7':'Grafik, Braun','Modell 8':'Kleine Blüten, Rosa','Modell 9':'Blau mit kleinem Muster','Modell 10':'Streifen mit Orange und Blau','Modell 11':'Weiss mit Blütenranke','Modell 12':'Blüten auf Grün'}}
W[560]={F:{'DF F16 Brillantblau Stern':'Weiss mit Blau und Lila','DF F16 Leuchtgrün':'Neongrün','DF F16 Glacier':'Weiss mit Türkis','DF F16 Ink Painting':'Weiss mit Schwarz','DF F16 Violett Stern':'Orange mit Lila'}}
W[621]={F:{'Hanf-Natur':'Natur'}}
W[649]={F:{'Orange':'Oliv mit Orange','Modell 1':'Rosa mit Grün'}}
W[661]={F:{'1015 Schwarz':'Schwarz, dicke Sohle','1015 Khaki':'Khaki, dicke Sohle','1015 Grau':'Grau, dicke Sohle','8801 Grau':'Grau, gesprenkelte Sohle','8801 Khaki':'Khaki, gesprenkelte Sohle','8801 Blau':'Blau, gesprenkelte Sohle','8801 Schwarz':'Schwarz, gesprenkelte Sohle','1018 Blau':'Blau, weisse Sohle','1018 Khaki':'Khaki, weisse Sohle','1018 Grau':'Grau, weisse Sohle','2302 Schwarz':'Schwarz meliert'}}
W[29]={F:{'Set 1-XL':'Set mit Uhr und Hemd XL'}}
W[249]={F:{f'{a} {n} mm':f'{b}, {n/10:g} cm'.replace('.',',') for a,b in (('Kätzchen · Schwarz','Katze, Schwarz'),('Hai · Armeegrün','Hai, Armeegrün')) for n in (125,130,135,140)}}
# Titel, die zu den Fotos der Auswahl besser passen
t={104:'Langarmhemd für Herren mit Kontrastmanschetten',108:'Keramikgeschirr mit mediterranem Muster, Teller und Tasse',113:'Kurzes Trägerkleid mit Blumen- oder Grafikmuster',294:'Hoodie mit Skelett- oder Blumen-Druck',540:'Langes, ärmelloses Kleid mit Druck, zwölf Muster'}
O=[]
for i,w in W.items():
    o={'h':A[i][1],'w':w}
    if i in t and t[i]!=T.get(i): o['t']=t[i]
    O.append(o)
json.dump(O,open(B+'st_w.json','w'),ensure_ascii=False);print(len(O),sum(len(x) for w in W.values() for x in w.values()))
