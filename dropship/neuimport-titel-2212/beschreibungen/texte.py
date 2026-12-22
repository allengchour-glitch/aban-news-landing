# Von Hand geschriebene Texte (Index = Nummer im Bogen/Dump). Aufbau: n: (Absatz, [Punkte], SEO-Beschreibung)
T = {}
def t(n, p, li, seo, kopf="Das zeichnet es aus"):
    T[n] = ("<p>" + p + "</p><h3>" + kopf + "</h3><ul>" + "".join(f"<li>{x}</li>" for x in li) + "</ul>", seo)

t(1, "Die Halskette trägt einen Anhänger mit keltischem Knotenmuster, in dessen Mitte ein herzförmiger Stein sitzt. Beim Stein wählst du zwischen 12 Ausführungen, die nach den Monaten benannt sind, zum Beispiel Januar Steinrot, Mai Grün oder September Dunkelblau.",
  ["Anhänger mit keltischem Knotenmuster und Ring in Blautönen", "Herzförmiger Stein in der gewählten Monatsfarbe", "Kette aus Messing mit Messingplattierung, 45 cm lang", "Wahlweise mit Geschenkbox"],
  "Keltische Halskette mit Knotenanhänger und herzförmigem Stein in 12 Monatsfarben, wahlweise mit Geschenkbox.")
t(2, "Dieses karierte Hemd ist innen mit Fleece gefüttert und eignet sich für kühle Tage. Du kannst es zugeknöpft tragen oder offen wie eine leichte Jacke darüber.",
  ["Karomuster mit Kragen und durchgehender Knopfleiste", "Zwei Brusttaschen mit Klappe", "Fleecefutter, Aussenstoff aus Polyester", "Entspannte Passform, Grössen S bis XXL"],
  "Kariertes Herrenhemd mit Fleecefutter, Knopfleiste und zwei Brusttaschen. Offen auch als leichte Jacke tragbar, Grössen S bis XXL.")
t(3, "Ein lockeres Hemd mit grossem Karomuster für warme Tage und den Alltag. Es hat einen Stehkragen, eine durchgehende Knopfleiste und eine Brusttasche.",
  ["Aus 100 % Leinen, dünner Stoff", "Stehkragen und Knopfleiste", "Aufgesetzte Brusttasche", "Farben: Rot, Blau oder Khaki, Grössen M bis XXXL"],
  "Kariertes Leinen-Freizeithemd mit Stehkragen, Knopfleiste und Brusttasche, erhältlich in Rot, Blau oder Khaki.")
t(5, "Ein einfarbiges Langarmshirt für entspannte Tage, mit Stehkragen und kurzer Knopfleiste am Ausschnitt. Die Ärmel lassen sich hochkrempeln, dazu passen Jeans oder eine helle Hose.",
  ["Baumwollmischung", "Stehkragen mit Knopfleiste", "Lange Ärmel", "Viele Farben, Grössen XS bis 5XL"],
  "Einfarbiges Herren-Langarmshirt mit Stehkragen und Knopfleiste aus Baumwollmischung, viele Farben bis Grösse 5XL.")
t(6, "Ein einfarbiges Hemd mit langen Ärmeln für das Büro oder ein legeres Treffen. Es hat einen Umlegekragen und eine durchgehende Knopfleiste.",
  ["Polyester mit vierseitigem Elastik", "Regulärer Schnitt, normale Stoffdicke", "Lange Ärmel mit Manschetten", "Mehrere Farben zur Auswahl"],
  "Einfarbiges Herrenhemd mit langen Ärmeln aus elastischem Polyester, für Büro und Freizeit, in mehreren Farben.")
t(7, "Ein Brustgeschirr für Hunde, das du an mehreren Gurten auf die Körperform einstellst. Die reflektierenden Streifen machen dein Tier bei Dunkelheit besser sichtbar.",
  ["Aus Nylon, atmungsaktiv und leicht", "Verstellbare Gurte", "Reflektierende Streifen", "Ringe zum Einhängen der Leine, Grössen S bis XL"],
  "Verstellbares, reflektierendes Brustgeschirr für Hunde aus Nylon, in fünf Farben und den Grössen S bis XL.")
t(8, "Eine Reisetasche in Duffel-Form für Wanderungen, Strandtage und Reisen. Sie ist aus wasserdichtem 500D-PVC-Gewebe gefertigt und in drei Grössen erhältlich.",
  ["Material: 500D PVC, 0,5 mm dick", "Fassungsvermögen 30 L, 60 L oder 90 L", "Tragegriffe und Schultergurt", "Aussenfach mit Reissverschluss"],
  "Wasserdichte Duffel-Reisetasche aus 500D PVC mit Tragegriffen und Schultergurt, wählbar mit 30, 60 oder 90 L.")
t(9, "Ein einfarbiges Poloshirt mit kurzen Ärmeln, Kragen und Knopfleiste. Die Grössen reichen von S bis 4XL und sind Erwachsenengrössen.",
  ["Hauptmaterial: Baumwolle", "Kurze Ärmel, gerade Passform", "Kragen mit Knopfleiste", "Viele Farben zur Auswahl"],
  "Einfarbiges Poloshirt mit Knopfleiste und kurzen Ärmeln, in vielen Farben von Grösse S bis 4XL.")
t(10, "Ein gestreiftes Hemd mit kurzen Ärmeln für den Sommer. Statt eines Umlegekragens hat es einen Stehkragen, darunter sitzt eine kurze Knopfleiste.",
  ["Feine Längsstreifen", "Stehkragen mit Knopfleiste", "Grössen S bis 3XL", "Farben: Blau, Grün, Khaki oder Pink"],
  "Gestreiftes Herren-Kurzarmhemd mit Stehkragen und kurzer Knopfleiste in Blau, Grün, Khaki oder Pink.")
t(11, "Ein unifarbenes Hemd mit langen Ärmeln, das sich dank elastischem Stoff eng an den Oberkörper anlegt. Es hat einen Umlegekragen und eine durchgehende Knopfleiste.",
  ["60s Stoff", "Lange Ärmel mit Manschetten", "Grössen XS bis 5XL", "Mehrere Farben zur Auswahl"],
  "Unifarbenes Stretch-Hemd für Herren mit langen Ärmeln in mehreren Farben, Grössen XS bis 5XL.")
t(12, "Ein gestreiftes Herrenhemd mit kurzen Ärmeln, Reverskragen und Brusttasche. Du kannst es geschlossen tragen oder offen über einem T-Shirt.",
  ["Feine Längsstreifen", "Aus Polyester", "Durchgehende Knopfleiste und Brusttasche", "Schmale Passform, Grössen S bis 6XL"],
  "Gestreiftes Herren-Kurzarmhemd mit Brusttasche aus Polyester, schmal geschnitten, Grössen S bis 6XL.")
t(13, "Ein weit geschnittener Pullover aus flauschigem Stoff in Teddy-Optik mit hohem Rollkragen und langen Ärmeln, für kühle Tage.",
  ["Weite Passform mit Rollkragen", "Zum Überziehen, ohne Verschluss und ohne Kapuze", "Grössen S bis 2XL; asiatische Grössen fallen 1–2 Grössen kleiner aus", "Bei Zwischengrössen die grössere wählen", "Lieferumfang: 1 Pullover"],
  "Weiter Damen-Pullover in Teddy-Optik mit Rollkragen und langen Ärmeln, Grössen S bis 2XL.")
t(14, "Ein langer, offener Cardigan für den Strand, den du über Badeanzug oder Bikini trägst. Er ist mit Punkten und Bordüren gemustert und wird in der Taille gebunden.",
  ["Lange, offene Form mit Bindegürtel", "Weite Ärmel", "Stoff aus Spandex", "Schwarz oder Cyan, Einheitsgrösse"],
  "Langer, gemusterter Strand-Cardigan mit weiten Ärmeln und Bindegürtel, in Einheitsgrösse.")
t(15, "Ein kurzes Paillettenkleid mit langen Ärmeln für Feste und den Silvesterabend. Am Rücken sitzt ein Ausschnitt, der mit einer grossen Schleife gebunden ist.",
  ["Rundum mit Pailletten besetzt", "Lange Ärmel", "Schleife am Rücken", "Aus Polyester, mehrere Farben"],
  "Langarm-Minikleid mit Pailletten und Schleife am Rücken, für Feste und Silvester, in mehreren Farben.")
t(16, "Eine Quarzuhr, deren Zifferblatt wie das Lenkrad eines Autos gestaltet ist. Sie hat ein Armband aus Edelstahl und ein Gehäuse aus einer Metalllegierung.",
  ["Zifferblatt im Lenkrad-Design, 43 mm", "Gehäusedicke 12 mm", "Faltschliesse am Edelstahlarmband", "Nicht für den Kontakt mit Wasser gedacht"],
  "Quarzuhr mit Zifferblatt im Lenkrad-Design und Edelstahlarmband, 43 mm, in Schwarz, Gold oder Silber.")
t(17, "Ein lockeres Poloshirt für Sommertage, Sport und Freizeit. Kragen und Ärmelbündchen sind mit Streifen abgesetzt, der Ausschnitt hat eine Knopfleiste.",
  ["100 % mercerisierte Baumwolle", "Kurze Ärmel", "Lockere, reguläre Passform", "Einfarbig in mehreren Farben"],
  "Herren-Poloshirt aus mercerisierter Baumwolle mit kurzen Ärmeln und gestreiftem Kragen, in mehreren Farben.")
t(18, "Ein langes Kleid mit V-Ausschnitt, bei dem sich einfarbige und gestreifte Stoffbahnen abwechseln. Die Taille ist betont, der Rock fällt in Stufen weit nach unten.",
  ["V-Ausschnitt und Ärmel in etwa Dreiviertellänge", "Gestufter, bodenlanger Rock", "Aus Polyester", "Blau, Oliv, Kastanienbraun oder Pink, Grössen 0XL bis 4XL"],
  "Gestreiftes Maxikleid mit V-Ausschnitt, Farbblöcken und gestuftem Rock in den Grössen 0XL bis 4XL.")
t(19, "Ein locker sitzendes Herrenhemd mit langen Ärmeln, Reverskragen und floraler Verzierung auf der Vorderseite und den Ärmeln.",
  ["Aus Polyester", "Durchgehende Knopfleiste", "Grössen S bis 5XL; asiatische Grössen fallen 1–2 Grössen kleiner aus", "Mehrere Farben und Muster"],
  "Besticktes Herrenhemd mit Reverskragen und langen Ärmeln, locker geschnitten, Grössen S bis 5XL.")
t(21, "Ein zweiteiliges Set aus einem längeren Oberteil mit Bindegürtel und einer weiten Hose, für den Alltag oder besondere Anlässe. Ein Kopftuch ist nicht dabei.",
  ["Langärmliges Oberteil mit Schleife zum Binden", "Weite, lange Hose", "Hauptstoff Baumwolle, Futter Polyester", "Grössen S bis 2XL; asiatische Grössen fallen ein bis zwei Nummern kleiner aus"],
  "Zweiteiliges Abaya-Set mit längerem Oberteil, Bindegürtel und weiter Hose, Grössen S bis 2XL.")
t(22, "Ein lockeres Hemd mit kurzen Ärmeln, Kragen und Knopfleiste für warme Tage. Der Stoff ist eine Mischung aus Baumwolle und Leinen.",
  ["50 % Baumwolle, 50 % Leinen", "Hemdkragen und durchgehende Knopfleiste", "Lockere Passform", "Mehrere Farben, Grössen M bis 6XL"],
  "Kurzarm-Herrenhemd aus 50 % Baumwolle und 50 % Leinen, lockere Passform, Grössen M bis 6XL.")
t(24, "Ein langes Kleid mit V-Ausschnitt, kurzen Ärmeln und seitlichem Schlitz. Die Taille ist elastisch gerafft, darunter fällt der Stoff locker bis fast zu den Knöcheln.",
  ["Aus Polyester", "Elastische, hoch sitzende Taille", "Seitlicher Schlitz", "Grössen S bis 3XL"],
  "Langes Kleid mit V-Ausschnitt, kurzen Ärmeln, elastischer Taille und Schlitz, Grössen S bis 3XL.")
t(25, "Für den täglichen Weg zur Arbeit oder Uni: ein Rucksack aus Leinen-Oxford-Stoff mit Klappdeckel und Riemen vorne. Er ist 47 cm hoch, 28 cm breit und 17 cm tief.",
  ["Verstellbare Schultergurte mit Luftkissen-Polster", "Innenfach für Laptop und Reissverschlussfach", "Vordertasche", "Farben: Blau, Schwarz oder Grau"],
  "Rucksack aus Leinen-Oxford mit Klappdeckel und Laptopfach, 47 × 28 × 17 cm, in Blau, Schwarz oder Grau.")
t(27, "Eine schlicht geschnittene Jacke mit Umlegekragen und Reissverschluss, die zum Büro wie zur Freizeit passt.",
  ["Aus Polyester, Futter ebenfalls 100 % Polyester", "Slim Fit, reguläre Länge", "Normale Stoffdicke", "Schwarz oder Blau, Grössen M bis 4XL"],
  "Schlanke Business-Casual-Jacke für Herren mit Umlegekragen und Reissverschluss in Schwarz oder Blau.")
t(29, "Ein weich gepolsterter Kragen, den Hund oder Katze um den Hals tragen. Er soll das Lecken an verletzten oder genähten Stellen erschweren und ist angenehmer als ein steifer Trichter.",
  ["Weiches, atmungsaktives Material", "Verschiedene Motive, zum Beispiel Frucht oder Blume", "Grössen S, M und L", "Ersetzt keinen tierärztlichen Rat"],
  "Weicher Leckschutz-Kragen für Hunde und Katzen in verschiedenen Motiven und den Grössen S, M und L.")
t(30, "Ein Set mit 10 künstlichen Nägeln zum Aufkleben. Die Nägel haben einen lila Farbverlauf und sind mit Steinchen und plastischen Blüten verziert.",
  ["10 künstliche Nägel", "Grössen XS, S, M oder L", "Mit Feile, Holzstäbchen, Klebepads und Alkoholtüchern", "Kein Nagellack"],
  "Künstliche Nägel in Lila mit Strass und Blüten, 10 Stück zum Aufkleben, in den Grössen XS bis L.")
t(31, "Ein kastenförmiger Rucksack aus wasserfestem Nylon mit Platz für Laptop und andere elektronische Geräte. Du kannst ihn auf dem Rücken oder am seitlichen Griff tragen.",
  ["Wasserfestes Nylon", "Grosses Hauptfach mit Reissverschluss", "Schultergurte und Tragegriff", "Schwarz, Marineblau oder Grau"],
  "Wasserfester Business-Rucksack aus Nylon mit Platz für den Laptop, in Schwarz, Marineblau oder Grau.")
t(32, "Ein hellblaues Halsband für deinen Hund mit Metallschnalle und Ring für die Leine. Du bekommst es einzeln oder als Set mit passender Leine.",
  ["Aus Polyester", "Ausführung «Blauer Kragen»: nur Halsband", "Ausführung «Hellblauer Anzug»: Halsband mit Leine", "Grössen XS bis XL"],
  "Hellblaues Hundehalsband aus Polyester mit Metallschnalle, einzeln oder im Set mit Leine, Grössen XS bis XL.")
t(33, "Eine fein gestreifte Bluse mit kurzen Puffärmeln. Der Stehkragen und die Knopfleiste sind mit Rüschen eingefasst, die der schlichten Form etwas Verspieltes geben.",
  ["Aus Polyester", "Locker sitzender Schnitt", "Rüschen an Kragen und Front", "Mehrere Farben, Grössen S bis 2XL"],
  "Gestreifte Casual-Bluse mit Rüschen und kurzen Puffärmeln aus Polyester, Grössen S bis 2XL.")
t(34, "Ein langes, weit fallendes Umstandskleid in Weiss für warme Tage. Es hat schmale Träger und Blütendetails am Ausschnitt und lässt dem Bauch viel Platz. Das helle Weiss wirkt schlicht und luftig.",
  ["Aus Viskose", "Ärmellos mit Trägern", "Bodennahe Länge", "Grössen M, L und XL"],
  "Langes weisses Umstandskleid aus Viskose mit schmalen Trägern und Blütendetails, Grössen M bis XL.")
t(36, "Ein schmal geschnittenes Herrenhemd mit langen Ärmeln. Je nach Ausführung sind Kragen, Knopfleiste und Manschetten farblich abgesetzt oder der Stoff gemustert.",
  ["Aus Polyester", "Durchgehende Knopfleiste und Hemdkragen", "Slim Fit", "Mehrere Farben, Grössen S bis 3XL"],
  "Schmales Herrenhemd mit langen Ärmeln und farblich abgesetzten Details, Grössen S bis 3XL.")
t(37, "Ein schwarzes Kleid mit schmalen Trägern in glänzender Lederoptik. Es liegt eng an, ist seitlich gerafft und hat vorne einen Schlitz am Bein. Am Rücken läuft der Stoff glatt durch.",
  ["Aus 100 % Polyesterfaser", "Schmale Träger", "Raffung und Beinschlitz", "Grössen S bis XXL"],
  "Schwarzes Trägerkleid in Lederoptik mit Raffung und Beinschlitz, aus Polyester, Grössen S bis XXL.")
t(38, "Ein Hemd im chinesischen Stil, das seitlich übereinandergeschlagen und mit Bändern gebunden wird. Der helle Stoff ist mit einem Muster aus grauen und schwarzen Blätterzweigen bedruckt.",
  ["Wickelschnitt mit V-Ausschnitt", "Lange Ärmel", "Aus Baumwolle", "Grössen M, L und XL"],
  "Herren-Wickelhemd im chinesischen Stil mit grauem Blättermuster und langen Ärmeln, M bis XL.")
t(39, "Ein kurzer, weit schwingender Rock in Samtoptik mit Falten und hohem Bund. Er endet deutlich über dem Knie und passt zu einer schlichten Bluse.",
  ["Kurze Länge", "Dehnbarer Stoff aus 100 % Polyester", "Blau, Lila, Rot oder Grün", "Grössen S bis 3XL"],
  "Kurzer Faltenrock in Samtoptik mit hohem Bund, dehnbar, in Blau, Lila, Rot oder Grün, S bis 3XL.")
t(40, "Ein einfarbiges T-Shirt mit Rundhalsausschnitt und kurzen Raglanärmeln für den Alltag im Sommer. Die schräg verlaufenden Nähte sind das einzige Detail.",
  ["Mischung aus Baumwolle und Rayon", "Lockere Passform", "Kurze Ärmel, normale Stoffdicke", "Weiss, Hellgrau, Dunkelgrau oder Schwarz"],
  "Sportliches Herren-T-Shirt aus Baumwoll-Rayon-Mischung mit kurzen Raglanärmeln, in vier Farben.")
t(42, "Ein einfarbiger Pullover mit Stehkragen und kurzer Knopfleiste. Die Schulterpartien und die Knopfleiste sind farblich abgesetzt. Er lässt sich im Herbst gut ohne Jacke drinnen tragen.",
  ["Aus Polyester und Acryl", "Slim Fit", "Lange Ärmel, ohne Kapuze", "Grössen S bis 4XL"],
  "Schmaler Herren-Pullover mit Stehkragen, Knopfleiste und abgesetzten Schultern, Grössen S bis 4XL.")
t(43, "Ein Sweatshirt mit langen Ärmeln, Rundhalsausschnitt und drei Knöpfen am Ausschnitt. Du wählst zwischen mehreren Modellen mit unterschiedlichen Mustern und Farben, von Blumen bis zu Herbst- und Wintermotiven.",
  ["Stoff in Waffeloptik", "Aus Polyester", "Reguläre Passform", "Grössen S bis 5XL"],
  "Damen-Sweatshirt in Waffeloptik mit Knöpfen am Ausschnitt, mehrere Muster, Grössen S bis 5XL.")
t(46, "Ein locker sitzendes Hemd mit langen Ärmeln, Umlegekragen und durchgehender Knopfleiste, für wechselnde Temperaturen. Du kannst es zur Stoffhose ebenso tragen wie zur Jeans.",
  ["Stoff aus Bambus-Leinen", "40s Stoff, reguläre Dicke", "Ärmel zum Hochkrempeln", "Blau oder Pink, Grössen S bis 6XL"],
  "Locker geschnittenes Herrenhemd aus Bambus-Leinen mit langen Ärmeln, in Blau oder Pink, S bis 6XL.")
t(47, "Ein warmer Strickpullover mit Zopfmuster, Stehkragen und Knöpfen am Ausschnitt, für den Winter im Alltag. Bei einigen Ausführungen sind Ellbogen und Knopfleiste farblich abgesetzt.",
  ["Aus Acrylfaser", "Slim Fit, lange Ärmel", "Normale Dicke", "Grössen M bis 4XL"],
  "Herren-Strickpullover mit Zopfmuster, Stehkragen und Knöpfen, aus Acryl, Grössen M bis 4XL.")
t(48, "Ein leichtes Freizeithemd mit kurzen Ärmeln, Kragen und dunklen Knöpfen für den Sommer. Es ist locker geschnitten und lässt sich zur Chino oder zu Shorts tragen.",
  ["Aus 100 % Leinen", "Kurze Ärmel und durchgehende Knopfleiste", "Lockere Passform", "Mehrere Farben, Grössen S bis XXXL"],
  "Kurzarm-Freizeithemd aus Leinen für Herren, locker geschnitten, in mehreren Farben, S bis XXXL.")
t(49, "Ein kurzes, gestricktes Kleid mit tiefem V-Ausschnitt, langen Ärmeln und Ausschnitten an der Taille. Vorne hält ein Ring die beiden Teile zusammen.",
  ["Aus Baumwolle, Strickstoff mittlerer Dicke", "Offene Partien an Taille und Rücken", "Bänder mit Quasten an den Ärmeln", "Grössen S, M und L; asiatische Grössen fallen 1–2 Grössen kleiner aus"],
  "Gestricktes Minikleid mit V-Ausschnitt, Cut-outs und langen Ärmeln in den Grössen S bis L.")
t(50, "Ein langes Umstandskleid mit schulterfreiem Ausschnitt. Unter der Brust beginnt ein weit fallender Rock, der Platz für den Bauch lässt.",
  ["Schulterfreier Ausschnitt mit Umschlag", "Ärmel je nach Farbe lang oder kurz", "Baumwoll-Acryl-Mischung", "Länge 156 cm (S) bis 159 cm (XL)"],
  "Langes, schulterfreies Umstandskleid aus Baumwoll-Acryl-Mischung mit weit fallendem Rock, S bis XL.")
t(51, "Ein Sweatshirt mit Kragen und kurzer Knopfleiste, gearbeitet aus Stoffteilen in Schwarz, Braun und Beige. Locker geschnitten für Frühling und Herbst.",
  ["Aussen Polyesterfaser, innen Fleece", "Lange Ärmel mit Bündchen", "Lockere Passform", "Grössen M bis 5XL"],
  "Herren-Sweatshirt mit Kragen, Knopfleiste und Farbfeldern, innen Fleece, Grössen M bis 5XL.")
t(52, "Ein mehrreihiges Wickelarmband mit einem grossen herzförmigen Achat in der Mitte, umgeben von Reihen aus kleinen Kugeln. Es passt zum Beispiel als Geschenk zu einem Geburtstag.",
  ["Herzförmiger Achat in Metallfassung", "Mehrere Reihen mit Kugeln", "Vintage-Stil", "Für Frauen und Männer"],
  "Mehrreihiges Wickelarmband mit herzförmigem Achat und Kugelreihen im Vintage-Stil.")
t(53, "Für die Reinigung von Fenstern und Spiegeln: ein dreieckiger Wischer mit drehbarem Kopf an einem ausziehbaren Stiel.",
  ["Aus ABS-Kunststoff, etwa 180 g", "Teleskopstiel mit gepolstertem Griff", "Dreieckiger Kopf mit Wischtuch und Abzieherlippe", "Verpackung: farbige Box, 30 × 15 × 7,5 cm"],
  "Dreieckige Fensterreinigungsbürste mit drehbarem Kopf und Teleskopstiel für Fenster und Spiegel.")
t(54, "Eine Drahtsäge für draussen: ein verdrillter Stahldraht mit einem Ring an jedem Ende. Du greifst beide Ringe, spannst den Draht und ziehst ihn hin und her.",
  ["Gesamtlänge 70 cm", "Sägedraht aus Edelstahl", "Zwei Ringgriffe mit Drehwirbel", "Gewicht 30 g"],
  "Leichte Outdoor-Drahtsäge aus Edelstahl mit zwei Ringgriffen, 70 cm lang und 30 g schwer.")
t(55, "Eine Ablage, die du ins Lenkrad einhängst, um in der Pause im geparkten Auto zu essen oder am Laptop zu arbeiten. Benutze den Tisch nie während der Fahrt.",
  ["Aus ABS, schwarz", "Mit Vertiefung für einen Becher und Ablagefach", "Einfach einzuhängen", "Nur für das stehende Fahrzeug"],
  "Tragbarer Lenkrad-Tisch zum Essen und Arbeiten im geparkten Auto. Nicht während der Fahrt verwenden.")
t(56, "Ein figurbetontes Etuikleid mit V-Ausschnitt für festliche Anlässe. Vorne sitzen Rüschen mit kleinen Perlen, ein Gürtel betont die Taille.",
  ["Über 95 % Polyester", "Ärmel in Dreiviertellänge", "Mittlere Länge, hohe Taille", "Rot, Gelb, Schwarz oder Seegrün, S bis 2XL"],
  "Etuikleid mit V-Ausschnitt, Rüschen, Perlendetail und Gürtel in vier Farben, Grössen S bis 2XL.")

# Nur ein Wort berichtigen (Rest des Textes bleibt): n: [(alt, neu), ...], SEO-Ersatz
W = {
 35: [("Ladestift", "Ladekabel")],
}
# Rest ohne falsche Aussage: 0, 20, 23, 26, 28, 44, 45

# Neue Titel, wo der Titel selbst etwas behauptet, was die Bilder widerlegen
TITEL = {
 4: "Herrenquarz-Uhr mit Strasssteinen und römischen Ziffern",
 7: "Atmungsaktives, reflektierendes Brustgeschirr für Hunde",
 9: "Unifarbenes Poloshirt mit Knopfleiste",
 43: "Damen-Sweatshirt in Waffeloptik mit Knöpfen",
}
t(4, "Eine auffällige Herrenuhr mit rundem Gehäuse, die rundum mit klaren Strasssteinen besetzt ist. Das Zifferblatt trägt römische Ziffern und drei kleine Hilfszifferblätter.",
  ["Gehäuse 42 mm, 10 mm dick", "Gehärtetes Mineralglas", "Gliederarmband mit Butterfly-Verschluss", "Silber, Gold, Zweifarbig oder Roségold mit weissen Steinen"],
  "Herrenquarz-Uhr mit rundem Gehäuse, klaren Strasssteinen und römischen Ziffern, 42 mm.")
t(41, "Ein locker geschnittenes Langarmshirt im Americana-Stil mit Stehkragen, kurzer Knopfleiste am Ausschnitt und Brusttasche. Die Ärmel kannst du hochkrempeln.",
  ["Aus 100 % Leinen", "Lange Ärmel", "Bequemer, lockerer Schnitt", "Mehrere Farben, Grössen S bis 3XL"],
  "Leinen-Langarmshirt im Americana-Stil mit Stehkragen und Brusttasche in mehreren Farben, S bis 3XL.")
