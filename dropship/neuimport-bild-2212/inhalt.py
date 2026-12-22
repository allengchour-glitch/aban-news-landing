# Berichtigungen nach Sichtung der 150 jüngsten Neuimporte (22.12.2026). Schlüssel = Produkt-ID. Alle Bilder jedes Produkts angesehen.
# N = laufende Nummer der Sichtung → ID steht in nummern.json. TITEL, T = (Text, Suchbeschreibung), KAT = (Taxonomie, Tags weg, Tags dazu)
TITEL = {
 0: "Langes Sommerkleid mit Rüschen und Taschen", 1: "Enges Minikleid mit hohem Kragen und Raffung", 4: "Kurzärmliges Kleid mit grossen Farbblöcken",
 6: "One-Shoulder-Midikleid mit Volantsaum", 7: "Langärmliges Minikleid mit V-Ausschnitt und Volantsaum", 8: "Schwarzes Minikleid mit Schmetterling am Rücken",
 9: "Gestreiftes Jeanshemd für Herren, langärmlig", 10: "Kariertes Herrenhemd mit Brusttaschen, langärmlig", 11: "Kurzärmliges Weihnachtshemd für Herren mit 3D-Druck",
 12: "Kurzarmhemd für Herren aus Baumwolle, mit Brusttaschen", 22: "Spitze Pantoletten mit Riemen und Absatz", 25: "Gefüttertes Herrenhemd mit Karomuster",
 26: "Weites Karo-Kurzarmhemd mit Brusttasche", 27: "Jeanshemd für Herren aus Baumwolle, langärmlig", 28: "Weites Karohemd in Blau, langärmlig", 29: "Kurzarmhemd für Herren mit 3D-Blumen, leicht transparent",
 30: "Herrenhemd mit Brusttasche, langärmlig", 31: "Langärmliges Herrenhemd in Wickeloptik", 32: "Ärmelloses Herrenhemd mit Kragen", 35: "Lockere Kapuzenjacke mit Reissverschluss",
 38: "Perlenarmband mit rundem Anhänger", 39: "Wikinger-Armband mit Rabenschädel", 44: "Offener Armreif mit Gittermuster", 48: "Damenbluse mit bunten Knöpfen und schrägem Saum",
 49: "College-Jacke für Herren mit Stickerei, Rot-Weiss", 56: "Gefütterte Herrenjacke oder Weste mit Stehkragen", 69: "Kurzes Kleid mit Lochspitze und weiten Ärmeln", 72: "Herrenhemd mit Stehkragen und doppelter Knopfreihe",
 85: "Kurzes T-Shirt-Kleid mit Gürtel", 87: "Zitruspresse mit Messbecher und Deckel", 89: "Weisses Puffärmelkleid mit Schnürung und Schleifen", 95: "Kurzarmhemd für Herren mit buntem Motivdruck",
 98: "Ventilkappe aus Aluminium in Bowlingkegel-Form", 104: "Langes Kleid mit V-Ausschnitt und Blättermuster", 107: "Schwarzes Neckholder-Kleid mit Netzeinsatz", 116: "Schulterfreies Chiffonkleid mit Blumenmuster, lang",
 117: "Pferd-Dekofigur aus Keramik, goldfarben", 118: "Kurzes Etuikleid mit breiten Trägern", 121: "Langes Damenkleid mit Bindegürtel und Taschen", 122: "Zweiteiliges Baby-Set in Rippoptik",
 124: "Schwarzes Bandage-Kleid mit Beinschlitz", 132: "Kelch mit Ritter-Motiv aus Harz und Edelstahl", 143: "Siegelring für Herren aus Titanstahl", 146: "Kleine Messing-Creolen, vergoldet", 147: "Künstliche Nägel in Schwarz-Grau mit Steinen",
}
T = {}
def t(n, p, li, seo):
    T[n] = ("<p>" + p + "</p><h3>Das zeichnet es aus</h3><ul>" + "".join(f"<li>{x}</li>" for x in li) + "</ul>", seo)
t(0, "Ein langes, locker fallendes Kleid für warme Tage. Der V-Ausschnitt ist mit Rüschen eingefasst, statt Ärmeln hat es kleine Rüschen an den Schultern. Seitlich sitzen Taschen.",
  ["Aus Polyesterfaser", "Lang und gerade geschnitten, ohne Ärmel", "Einfarbig in vielen Farben", "Grössen S bis 3XL"], "Langes Sommerkleid ohne Ärmel mit Rüschen am V-Ausschnitt und seitlichen Taschen, einfarbig, Grössen S bis 3XL.")
t(1, "Ein eng anliegendes, kurzes Kleid mit hohem Kragen und langen Ärmeln. Der Stoff ist seitlich gerafft und schimmert leicht. Die Bilder zeigen es in einem hellen Grauton und in Schwarz.",
  ["Polyester mit Spandex, dadurch dehnbar", "Hoher Kragen, lange Ärmel", "Raffung an der Seite", "Grössen S, M und L; asiatische Grössen fallen kleiner aus"], "Kurzes, enges Kleid mit hohem Kragen, langen Ärmeln und seitlicher Raffung, Grössen S bis L.")
t(4, "Ein gerade geschnittenes Kleid mit kurzen Ärmeln und rundem Ausschnitt. Grosse Farbflächen auf der Vorderseite bilden das Muster, oben und am Saum sind sie hell abgesetzt.",
  ["Aus einer Baumwollmischung", "Lockerer Schnitt, etwa knielang", "Vier Farbkombinationen", "Grössen S bis 3XL; asiatische Grössen fallen kleiner aus"], "Gerade geschnittenes Kleid mit kurzen Ärmeln und grossen Farbblöcken in vier Farbkombinationen, Grössen S bis 3XL.")
t(6, "Ein einfarbiges Kleid mit nur einer Schulterpartie, das eng anliegt. Der Stoff ist in der Taille geknotet, der Saum endet mit einem Volant und ist vorne schräg geöffnet.",
  ["Aus Polyester", "Eine Schulter frei, ohne Ärmel", "Midi-Länge mit Volantsaum", "Pink oder Grün, Grössen S bis XXL; asiatische Grössen fallen kleiner aus"], "Einfarbiges One-Shoulder-Kleid in Midi-Länge mit Knoten in der Taille und Volantsaum, Pink oder Grün.")
t(7, "Ein kurzes Kleid mit langen Ärmeln und V-Ausschnitt. Es ist vorne überkreuzt gearbeitet und um die Taille gerafft, der Saum endet mit einem Volant.",
  ["V-Ausschnitt in Wickeloptik", "Lange Ärmel, Raffung in der Taille", "Volant am Saum", "Schwarz oder Pink, Grössen S bis XL"], "Kurzes Kleid mit langen Ärmeln, V-Ausschnitt in Wickeloptik, Raffung und Volantsaum in Schwarz oder Pink.")
t(8, "Ein kurzes, enges Trägerkleid in Schwarz. Der Rücken ist offen, ein grosser Schmetterling aus durchbrochenem Stoff und schmale Bänder halten das Kleid zusammen.",
  ["Aus Polyester", "Schmale Träger, runder Ausschnitt", "Schmetterling am offenen Rücken", "Grössen S bis XXL; asiatische Grössen fallen kleiner aus"], "Kurzes, enges Trägerkleid in Schwarz mit Schmetterling am offenen Rücken, Grössen S bis XXL.")
t(9, "Ein Jeanshemd mit feinen Längsstreifen, Kragen und durchgehender Knopfleiste. Du kannst es geschlossen tragen oder offen über einem T-Shirt. Auf der Brust sitzt eine aufgesetzte Tasche.",
  ["Denim aus Polyesterfaser", "Lockerer Sitz, lange Ärmel", "Brusttasche und Knopfleiste", "Schwarz oder Blau, Grössen M bis 3XL"], "Langärmliges Jeanshemd für Herren mit feinen Streifen, Brusttasche und Knopfleiste, Schwarz oder Blau.")
t(10, "Ein kräftig kariertes Hemd mit Kragen, durchgehender Knopfleiste und zwei Brusttaschen. Die langen Ärmel schliessen mit Bündchen. Offen getragen passt es wie eine leichte Jacke über ein T-Shirt.",
  ["Hauptfaser Baumwolle", "Zwei Brusttaschen", "Drei Karo-Farben", "Grössen S bis 4XL"], "Kariertes Langarmhemd für Herren mit Knopfleiste und zwei Brusttaschen in drei Farben, Grössen S bis 4XL.")
t(11, "Ein kurzärmliges Hemd mit Kragen und Knopfleiste für die Weihnachtszeit. Je nach Modell zeigt es zum Beispiel Weihnachtsmann, Wichtel, Schneemann oder Rentiere. Das Motiv zu deiner Auswahl siehst du am Bild.",
  ["Aus Polyesterfaser, dehnbar", "Lockere Passform, kurze Ärmel", "Zwölf Motive", "Grössen S bis 5XL"], "Kurzärmliges Herrenhemd mit Weihnachtsmotiven in 3D-Druck, zwölf Modelle, Grössen S bis 5XL.")
t(12, "Ein kurzärmliges Hemd im Workwear-Stil mit Kragen und durchgehender Knopfleiste. Auf der Brust sitzen zwei Taschen mit Klappe. Der Stoff ist dünn und trägt sich an warmen Tagen angenehm.",
  ["Aus 100 % Baumwolle", "Zwei Brusttaschen mit Klappe", "Einfarbig in zehn Farben", "Grössen M bis 5XL"], "Kurzärmliges Herrenhemd aus Baumwolle mit zwei Brusttaschen, einfarbig in zehn Farben, Grössen M bis 5XL.")
t(22, "Eine geschlossene, spitz zulaufende Pantolette mit Absatz. Ein schmaler Riemen führt über den Fuss, die Ferse bleibt frei. Das glänzende Obermaterial gibt es in fünf Farben.",
  ["Obermaterial in Lackoptik", "Laufsohle aus Gummi", "Schwarz, Silber, Pink, Rosarot oder Grün", "Grössen 34 bis 39"], "Spitze Pantoletten in Lackoptik mit schmalem Riemen und Absatz in fünf Farben, Grössen 34 bis 39.")
t(25, "Ein langärmliges Karohemd mit Kragen und Knopfleiste, das innen mit weichem Fleece gefüttert ist. Du trägst es an kalten Tagen allein oder über einem T-Shirt.",
  ["Aus Polyester, innen Fleece", "Regular geschnitten", "Verschiedene Karo-Farben", "Grössen S bis XXXL, Grössentabelle beachten"], "Kariertes Langarmhemd für Herren mit Fleece-Futter, Kragen und Knopfleiste in verschiedenen Farben.")
t(26, "Ein weit geschnittenes Kurzarmhemd mit Karomuster, Kragen und durchgehender Knopfleiste. Vorne sitzt eine Brusttasche, hinten im Nacken ein kleiner Schriftzug.",
  ["Aus 100 % Polyester", "Lockere Passform", "Brusttasche", "Schwarz oder Camel, Grössen S bis XXL"], "Kariertes Kurzarmhemd für Herren mit lockerer Passform und Brusttasche in Schwarz oder Camel.")
t(27, "Ein Jeanshemd mit Kragen und durchgehender Knopfleiste, das sich auch offen über einem T-Shirt tragen lässt. Auf der Brust sitzen zwei aufgesetzte Taschen.",
  ["Aus 100 % Baumwolle", "Lockere Passform, lange Ärmel", "Zwei Brusttaschen", "Hellblau, Dunkelblau oder Schwarz, Grössen M bis 3XL"], "Langärmliges Jeanshemd für Herren aus Baumwolle mit zwei Brusttaschen, Grössen M bis 3XL.")
t(28, "Ein weites Hemd mit blauem Karomuster, Kragen und Knopfleiste. Die Ärmel sind lang und locker geschnitten. Du kannst es zuknöpfen oder offen über einem T-Shirt tragen.",
  ["Weicher Chenille-Stoff", "Weiter Schnitt", "Kariert in Blau und Weiss", "Grössen M bis 2XL"], "Weit geschnittenes Karohemd in Blau mit langen Ärmeln und Knopfleiste, Grössen M bis 2XL.")
t(29, "Ein leichtes Kurzarmhemd mit feinen, durchscheinenden Streifen und plastischen Blumen im Stoff. Es hat einen Kragen und eine durchgehende Knopfleiste.",
  ["Aus Polyester", "Lockere Passform, kurze Ärmel", "Beige oder Schwarz", "Grössen M bis 3XL"], "Leicht transparentes Kurzarmhemd für Herren mit plastischen Blumen in Beige oder Schwarz, Grössen M bis 3XL.")
t(30, "Ein locker sitzendes Hemd mit Kragen, durchgehender Knopfleiste und einer Brusttasche. Der Stoff hat eine feine Struktur, die langen Ärmel kannst du hochkrempeln.",
  ["Aus Polyesterfaser, normale Dicke", "Eine Brusttasche", "Schwarz oder Weiss", "Grössen M bis XXL"], "Locker geschnittenes Herrenhemd mit langen Ärmeln, Kragen und Brusttasche in Schwarz oder Weiss.")
t(31, "Ein Hemd mit Kragen, das vorne schräg übereinandergelegt ist. Der Stoff hat eine feine Längsstruktur, die langen Ärmel lassen sich hochkrempeln.",
  ["Aus Polyester, leicht", "Vorderteil in Wickeloptik", "Weiss, Schwarz oder Grau", "Grössen S bis 2XL"], "Langärmliges Herrenhemd in Wickeloptik mit Kragen und feiner Struktur in Weiss, Schwarz oder Grau.")
t(32, "Ein leichtes Hemd ohne Ärmel mit Kragen und verdeckter Knopfleiste. Du trägst es am Strand, im Urlaub oder an heissen Tagen in der Freizeit.",
  ["Aus einer Baumwollmischung, dünner Stoff", "Ohne Ärmel, mit Kragen", "Einfarbig, mehrere Farben", "Grössen S bis 3XL"], "Leichtes Herrenhemd ohne Ärmel mit Kragen und Knopfleiste für warme Tage, Grössen S bis 3XL.")
t(38, "Ein Armband aus runden Perlen mit einem flachen, runden Metallanhänger in der Mitte. Daneben sitzen zwei braune Perlen. Über die Kordel mit Zugknoten stellst du die Weite ein.",
  ["Runder Anhänger mit durchbrochenem Motiv", "Metallteile aus Edelstahl", "Weite über Zugknoten verstellbar", "Ein Armband"], "Verstellbares Perlenarmband mit rundem, durchbrochenem Metallanhänger und Kordel mit Zugknoten.")
t(39, "Ein Armband im Wikinger-Stil, dessen Verschluss wie der Schädel eines Raben geformt ist. Der lange Schnabel wird durch das gelochte Band geführt und hält es am Handgelenk.",
  ["Rabenschädel aus Edelstahl", "Breites Band mit mehreren Löchern", "Länge 21 bis 23 cm", "Metallhülsen an beiden Enden"], "Armband im Wikinger-Stil mit Rabenschädel aus Edelstahl als Verschluss, Länge 21 bis 23 cm.")
t(44, "Ein offener Armreif mit glatten Rändern und einem farbigen Streifen im Gittermuster. Du schiebst ihn seitlich über das Handgelenk, einen Verschluss braucht er nicht.",
  ["Aus Kupfer", "Offene Form ohne Verschluss", "Geometrisches Gittermuster", "Für Damen und Herren"], "Offener Armreif mit geometrischem Gittermuster und glatten Rändern für Damen und Herren.")
t(48, "Eine lange Bluse mit Kragen, Brusttasche und durchgehender Knopfleiste. Jeder Knopf hat eine andere Farbe, der Saum läuft vorne schräg aus. Die Ärmel kannst du hochkrempeln.",
  ["Bunte Knöpfe", "Schräger, längerer Saum", "Weiss, Rot oder Blau, Grössen S bis 5XL", "Grösse S: Rückenlänge 76 cm, Brustumfang 93 cm, Schulterbreite 38 cm, Ärmellänge 59 cm"], "Lange Damenbluse mit bunten Knöpfen, Brusttasche und schrägem Saum in Weiss, Rot oder Blau.")
t(49, "Eine College-Jacke in Rot mit weissen Ärmeln und gestreiften Bündchen. Auf der Vorderseite sitzen Buchstaben-Aufnäher, der Rücken trägt den Schriftzug «LUCKY» und ein gesticktes Tiergesicht.",
  ["Druckknöpfe und Stehkragen in Rippstrick", "Seitliche Taschen", "Locker geschnitten", "Grössen S bis 3XL"], "Rote College-Jacke für Herren mit weissen Ärmeln, Aufnähern und Stickerei auf dem Rücken, Grössen S bis 3XL.")
t(56, "Eine wattierte Jacke mit Stehkragen und hellem, flauschigem Futter für kalte Tage. Bei der Auswahl entscheidest du dich für die Jacke mit Ärmeln (Cotton) oder für die ärmellose Weste (Vest).",
  ["Aus Polyester, dick gefüttert", "Reissverschluss und Stehkragen, ohne Kapuze", "Seitliche Taschen", "Schwarz oder Grau, Grössen M bis 5XL"], "Dick gefütterte Herrenjacke mit Stehkragen, auch als Weste wählbar, in Schwarz oder Grau, Grössen M bis 5XL.")
t(69, "Ein kurzes Kleid mit tiefem V-Ausschnitt und weiten, langen Ärmeln. Oberteil und Ärmel sind mit durchbrochener Spitze besetzt, der Rock fällt locker.",
  ["Aus Chiffon mit Futter", "Lochspitze an Oberteil und Ärmeln", "Rot, Schwarz oder Weiss", "Grössen XS bis XXL"], "Kurzes Chiffonkleid mit Lochspitze, V-Ausschnitt und weiten, langen Ärmeln in Rot, Schwarz oder Weiss.")
t(85, "Ein kurzes Kleid, das wie ein langes T-Shirt geschnitten ist: runder Ausschnitt, kurze Ärmel, lockerer Sitz. Der schwarze Gürtel betont die Taille.",
  ["Runder Ausschnitt, kurze Ärmel", "Lockerer Schnitt", "Mit schwarzem Gürtel", "Fünf Farben, Grössen S bis 2XL"], "Kurzes, lockeres T-Shirt-Kleid mit rundem Ausschnitt und schwarzem Gürtel in fünf Farben.")
t(87, "Mit dieser Handpresse drückst du Zitronen, Limetten oder Orangen aus. Der Presskegel sitzt auf dem Messbecher, in dem sich der Saft sammelt. Über den Ausguss schenkst du ihn direkt ein.",
  ["Aus Kunststoff", "Grösse 15 × 13,5 cm, Gewicht 214 g", "Messbecher mit Skala und Ausguss", "Dazu ein durchsichtiger Deckel"], "Zitruspresse aus Kunststoff mit Messbecher, Ausguss und Deckel für Zitronen und Orangen, 15 × 13,5 cm.")
t(89, "Ein kurzes weisses Kleid mit eckigem Ausschnitt, Puffärmeln und ausgestelltem Rock. Die Taille wird vorne mit einem rosa Band geschnürt, am Ausschnitt sitzen Schleifen.",
  ["Mit Spitze am Saum", "Schnürung in der Taille", "Ohne Perlenketten oder mit zwei Perlenketten an den Ärmeln", "Grösse S 76 cm, M 78 cm, L 80 cm lang"], "Kurzes weisses Kleid mit Puffärmeln, eckigem Ausschnitt, rosa Schnürung und Schleifen, Grössen S bis L.")
t(95, "Ein Kurzarmhemd mit Kragen und Knopfleiste, das rundum bedruckt ist. Je nach Modell zeigt es andere Motive, zum Beispiel Katzen, Würfel, Motorräder oder Schiffe. Was zu deiner Auswahl gehört, siehst du am Bild.",
  ["Aus Polyesterfaser", "Lockerer Schnitt", "Zwölf Motive", "Grössen S bis 5XL"], "Buntes Kurzarmhemd für Herren mit Motivdruck, lockerer Schnitt, zwölf Modelle, Grössen S bis 5XL.")
t(107, "Ein eng geschnittenes, schwarzes Kleid, das im Nacken geschlossen wird. Vorne am Ausschnitt sitzt ein durchscheinender Einsatz, die Schultern bleiben frei.",
  ["Neckholder, ohne Ärmel", "Halblanger, gerader Rock", "Öffnung am Rücken und Reissverschluss", "Einfarbig schwarz, Grössen S bis XL"], "Schwarzes, eng geschnittenes Neckholder-Kleid mit durchscheinendem Einsatz, halblang, Grössen S bis XL.")
t(116, "Ein langes, luftiges Kleid mit freien Schultern. Ein breiter Volant fällt über Brust und Oberarme, auf dem weissen Stoff verteilen sich bunte Blumen.",
  ["Chiffon aus Polyester", "Schulterfrei mit Volant", "Hohe Taille, weiter Rock", "Grössen S bis 2XL"], "Langes, schulterfreies Chiffonkleid in Weiss mit buntem Blumenmuster und Volant, Grössen S bis 2XL.")
t(121, "Ein bodenlanges, weit geschnittenes Kleid mit langen Ärmeln und rundem Ausschnitt. Mit dem Bindegürtel legst du die Taille fest, seitlich sitzen Taschen.",
  ["95 % Polyester", "Bindegürtel zum Abnehmen", "Seitliche Taschen", "Sechs Farben, Grössen XS bis 2XL"], "Bodenlanges Damenkleid mit langen Ärmeln, Bindegürtel und seitlichen Taschen in sechs Farben.")
t(122, "Ein Set für Babys aus Langarmshirt und kurzem Höschen. Beide Teile haben eine feine Rippstruktur und kleine Knöpfe, das Höschen hat einen elastischen Bund.",
  ["Zwei Teile: Shirt und Höschen", "Feine Rippstruktur, einfarbig", "Knöpfe am Ausschnitt", "Farbton Beige"], "Baby-Set aus Langarmshirt und Höschen in feiner Rippstruktur mit kleinen Knöpfen, Farbton Beige.")
t(124, "Ein eng anliegendes Kleid in Schwarz mit breiten Trägern und herzförmigem Ausschnitt. Ein schmales Band betont die Taille, am Bein ist der Rock seitlich geschlitzt.",
  ["Fester Stoff in Bandage-Verarbeitung", "Vorgeformtes Oberteil", "Reissverschluss am Rücken", "Halblang, Grössen XS bis L"], "Schwarzes, enges Bandage-Kleid mit breiten Trägern, herzförmigem Ausschnitt und Beinschlitz, Grössen XS bis L.")
t(132, "Ein Kelch auf hohem Fuss mit dem plastischen Bild eines Ritters. Aussen ist er aus Harz gearbeitet, innen sitzt ein Einsatz aus Edelstahl, den du von Hand spülst.",
  ["Aussen Harz, innen Edelstahl", "Reliefs rundum in gealterter Metalloptik", "Glatte Innenseite", "Nur Handwäsche"], "Kelch im Mittelalter-Stil mit Ritter-Relief, aussen aus Harz, innen mit Edelstahl, nur Handwäsche.")
t(143, "Ein kräftiger Ring mit flacher, eckiger Oberseite im klassischen Siegelring-Stil. Die Oberfläche ist glatt und ohne Verzierung, die Bilder zeigen ihn silberfarben und goldfarben.",
  ["Aus Titanstahl", "Flache, eckige Oberseite", "Glatte Oberfläche", "Eine Gravur ist nicht wählbar"], "Schlichter Siegelring für Herren aus Titanstahl mit flacher, eckiger Oberseite und glatter Oberfläche.")
t(146, "Kleine Creolen aus Messing mit goldfarbener Beschichtung, die eng am Ohrläppchen sitzen. Die Bilder zeigen drei Formen: fein gerippt, gedreht wie eine Kordel und in Bambusform.",
  ["Aus vergoldetem Messing", "Gerippte Form und Bambusform etwa 1 cm", "Gedrehte Form etwa 1,5 cm", "Goldfarbene Oberfläche"], "Kleine Creolen aus vergoldetem Messing, gerippt, gedreht oder in Bambusform, etwa 1 bis 1,5 cm.")
t(147, "Künstliche Nägel zum Aufkleben in Schwarz und durchscheinendem Grau. Einzelne Nägel sind mit Steinen und feinen, silbrigen Linien verziert. Nach dem Tragen kannst du sie wieder ablösen.",
  ["Aus ABS", "Lange, gerade zulaufende Form", "Steine und plastische Verzierung", "Kein Trocknen, kein Lack nötig"], "Künstliche Nägel zum Aufkleben in Schwarz und Grau, verziert mit Steinen und silbrigen Linien.")
KAT = {0: ("aa-1-4", "kategorie-rock", "kategorie-kleid"), 7: ("aa-1-4", "", "kategorie-kleid"), 25: ("", "such-herren-jacken such-herren-pullover", ""), 26: ("", "such-herren-pullover", ""), 27: ("", "such-herren-jacken", ""),
       69: ("", "such-strickjacke", ""), 87: ("hg-11-7-29", "heimwerken werkzeug", "haushalt kueche wohnen"), 94: ("hb-3-10-4", "heimwerken werkzeug", "beauty"), 140: ("hg-3-4-3", "", ""), 122: ("", "haushalt kueche wohnen", "baby kinder")}
# Einzelne Wörter in Text und Suchbeschreibung (alt, neu)
K = {118: [("als Hüftkleid mit Spaghettiträgern ausgeführt", "als eng anliegendes Kleid mit breiten Trägern ausgeführt"), ("Ausführung mit feinen Spaghettiträgern", "Breite Träger")],
     98: [("die Form einer Bowlingkugel", "die Form eines Bowlingkegels"), ("Form einer Bowlingkugel", "Form eines Bowlingkegels"), ("<li>Modellbezeichnung Bowling ball valve cover</li>", "")],
     104: [("mit einem geometrischen Muster verziert", "mit einem Blättermuster verziert"), ("Gedrucktes geometrisches Muster", "Gedrucktes Blättermuster"), ("geometrischem Muster", "Blättermuster")]}
GF = {  # mm-google-shopping: nur falsche Werte der Kategorie-Felder
 0: {"google_product_category": "Apparel & Accessories > Clothing > Dresses"}, 7: {"google_product_category": "Apparel & Accessories > Clothing > Dresses"},
 87: {"google_product_category": "Home & Garden > Kitchen & Dining > Kitchen Appliances > Juicers"}, 94: {"google_product_category": "Health & Beauty > Personal Care > Hair Care > Hair Coloring Accessories"},
 122: {"google_product_category": "Apparel & Accessories > Clothing > Baby & Toddler Clothing > Baby & Toddler Outfits", "age_group": "infant"},
 140: {"google_product_category": "Home & Garden > Decor > Artwork > Sculptures & Statues"},
}
