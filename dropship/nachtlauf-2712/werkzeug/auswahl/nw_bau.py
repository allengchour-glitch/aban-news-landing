# Namen und Texte für die holprig übersetzten Artikel aus hl/nw.json -> nw_mo.json (Mode), nw_sa.json (Sachen), nw_op.json (Auswahlnamen)
import json
L=json.load(open('hl/nw.json'));W='Eine geprüfte Angabe zur Wasserdichtheit gibt es nicht: Nimm die Uhr zum Händewaschen und Duschen ab.'
DS='Damenschuhe';HS='Herrenschuhe'
MO={1:('Kurzer Sport-Jumpsuit für Damen mit gekreuzten Trägern','Eng anliegender Einteiler mit kurzen Beinen, die breiten Träger kreuzen sich im Rücken. Der Stoff ist dehnbar; zur Wahl steht er einlagig oder doppellagig mit Brustpolstern.',{'Schwarz, Brustpolster, doppelt rund':'Schwarz, doppellagig mit Polstern','Beige, Brustpolster, doppelt rund':'Beige, doppellagig mit Polstern','Schwarz, Monolayer':'Schwarz, einlagig','Weiss einlagig':'Creme, einlagig'},''),
2:('Plateau-Sandalen mit dicker Sohle und Klettriemen','Geschlossene Spitze, seitlich grosse Ausschnitte und ein Klettriemen am Knöchel. Die dicke Sohle macht ein paar Zentimeter grösser.',{},'Hohl'),
4:('Langes Tunikakleid mit Blumenmuster und weiten Ärmeln','Langes, gerade geschnittenes Kleid mit weiten Ärmeln und grossem Blumenmuster auf Vorder- und Rückseite.',{},'INS|Tier'),
6:('Sandalen mit Keilabsatz und Strass, Gummizug, zehn Farben','Leichte Sandalen mit kleinem Keilabsatz. Über den Fussrücken läuft ein Steg mit Strassreihen, der Gummizug macht das Anziehen leicht.',{'Leder Gold':'Gold, glatte Riemen','Orange, Stoff':'Orange','Rosarot':'Beere','Pink':'Hellrosa'},''),
7:('Sandaletten mit hohem Absatz und gekreuzten Riemen','Breite, dehnbare Riemen kreuzen sich über dem Fuss, hinten hält ein Fersenriemen. Eckige Spitze, Absatz laut Hersteller 6 bis 8 cm.',{},''),
8:('Plateau-Sandalen mit Keilabsatz in Wildlederoptik, beige','Sohle im Bast-Look, vorne 5,5 cm und hinten 7,5 cm hoch. Du wählst zwischen einem breiten Riemen und gekreuzten Riemen, geschlossen wird mit einer Schnalle.',{},'Wildleder'),
11:('Herren-Sneaker in Lederoptik mit breiter, dicker Sohle','Breit geschnittener Schnürschuh mit gepolstertem Schaft und kräftiger Sohle, 3 bis 5 cm hoch.',{},''),
13:('Chelsea Boots für Herren in Lederoptik, braun','Halbhoher Stiefel zum Hineinschlüpfen mit breitem Gummizug auf beiden Seiten und Ziehschlaufe. Helle, flache Sohle.',{},''),
14:('Sandalen mit Keilabsatz und Knotenriemen, Klettverschluss','Weiche Riemen kreuzen sich über dem Fuss, am Fersenriemen sitzt ein Klettverschluss. Der Absatz ist durchgehend, dadurch läufst du stabil.',{},'Lackleder'),
15:('Sandalen mit Keilabsatz und breiten Kreuzriemen','Zwei breite Riemen liegen über dem Fuss, hinten hält ein Fersenriemen. Offene Spitze, Gummisohle.',{},''),
16:('Babysandalen mit Klettverschluss und Zierschnalle, vier Farben','Geschlossene Ferse und Spitze mit weicher, biegsamer Sohle für die ersten Schritte. Die Schnalle ist Zierde, geschlossen wird mit Klett. Miss vor dem Kauf die Fusslänge.',{},'Hohl|hohl'),
18:('Zehentrenner mit Keilabsatz und weichem Fussbett, fünf Farben','Breiter Riemen mit Zierspange, dazu ein leicht erhöhter Keilabsatz.',{},''),
19:('Sandalen aus Jeansstoff mit Perlenbesatz und Keilabsatz','Blaue Stoffriemen mit Holz- und Metallperlen auf dem Steg, dazu ein Gummizug an der Ferse.',{},'Romantisch'),
20:('Retro-Sneaker für Herren aus Mesh, zwei Farben','Schnürschuh im Stil alter Laufschuhe mit abgesetzten Besätzen. Griffige Profilsohle, 1 bis 3 cm Absatz.',{},'Niche'),
21:('Pantoletten mit Keilabsatz und breitem Riemen, fünf Farben','Zum Hineinschlüpfen: ein breiter Riemen mit seitlichem Ausschnitt, dazu ein vorgeformtes Fussbett mit Ziernaht.',{},''),
23:('Wander- und Freizeitschuhe mit Schnellschnürung','Leichte Schuhe für Damen und Herren mit Gummizug und Stopper statt Schnürsenkel und griffiger Profilsohle. Einen geprüften Nässeschutz nennt der Hersteller nicht.',{},'[Ww]asser|Leder'),
24:('Retro-Sneaker für Herren in Braun mit Gummisohle','Flacher Schnürschuh in zwei Brauntönen mit abgesetzter Spitze. Obermaterial laut Hersteller: Schafsleder.',{},'Niche|Maillard'),
25:('Flache Sandalen mit Lochmuster und Fersenriemen','Fast geschlossener Schuh mit offener Spitze, ausgestanztem Muster und Riemen an der Ferse. Auch in grossen Grössen.',{},'schwanger|Hohl'),
28:('Plateau-Sandalen mit Strassmuster und Knöchelriemen, pink','Auffällige Sandale mit hohem Plateau und Zickzackmuster aus Strass, geschlossen mit einem Knöchelriemen.',{},'Hohl'),
30:('Flache Sandalen mit geflochtenen Riemen, fünf Farben','Zwei breite Flechtriemen, eckige Spitze und ein geraffter Gummizug an der Ferse.',{},'Hohl'),
31:('Strickpullover für Damen mit Stehkragen, neun Farben','Weicher, locker fallender Pullover mit kleinem Stehkragen und langen Ärmeln. Material laut Hersteller: Wolle.',{},'[Hh]ohl'),
34:('Häkelweste für Damen mit Blütenmuster und Knöpfen','Ärmellose, durchbrochene Weste mit V-Ausschnitt und Knopfleiste, zum Überziehen über ein Top. Eine Grösse: Länge 52 cm, Brustumfang 118 cm, Schulterbreite 40 cm.',{},'Aushöhl|Twill'),
36:('Sandalen mit Blockabsatz und Lochmuster, sechs Farben','Offene Spitze, geschlossene Ferse und ein Knöchelriemen mit Schnalle. Der Blockabsatz gibt sicheren Halt.',{},'Hohl|Chunky'),
41:('Spitzenshirt für Herren mit tiefem V-Ausschnitt','Durchscheinendes Langarmshirt mit Lochmuster, locker geschnitten.',{},'Hohl|hohl'),
43:('Clogs mit Blockabsatz, Lochmuster und Fersenriemen','Vorne geschlossen, oben mit Zierschnalle, hinten mit Riemen. Dicke Profilsohle und Blockabsatz.',{},'Kopfb'),
44:('Slingpumps in Flechtoptik mit Blockabsatz','Spitz zulaufender Schuh mit Fersenriemen und mittelhohem Blockabsatz. Obermaterial laut Hersteller: Rindsleder, Sohle aus TPR.',{},'Hohl|Verfügbare'),
45:('Keilpumps für Damen mit Rosenschmuck, drei Farben','Geschlossener Schuh mit durchgehendem Keilabsatz und einer Rose auf der Spitze. Obermaterial laut Hersteller: Rindsleder.',{},'Schwarz|Keile'),
46:('Zehentrenner mit Keilabsatz und eckiger Spitze, drei Farben','Schmale Riemen, glänzende Oberfläche und ein Keilabsatz von 3 bis 5 cm.',{},''),
47:('Pantoletten mit Keilabsatz und Knoten, Schwarz oder Silber','Zum Hineinschlüpfen: weicher, geknoteter Riemen auf hoher, durchgehender Sohle.',{},'Influencer'),
48:('Pantoletten mit hohem Keilabsatz, zwei Riemen, fünf Farben','Zwei breite Riemen mit geprägtem Muster auf einer hohen Sohle, laut Hersteller 8 cm oder mehr.',{'Rosarot':'Pink'},''),
49:('Sportschuhe mit Stegsohle und Stoffabzeichen, drei Farben','Weicher Strickschaft, Ziehschlaufen vorne und hinten und eine offene Sohle mit Stegen, die beim Auftreten nachgibt.',{},'Hohl'),
50:('Trägerloses Minikleid, eng geschnitten, drei Farben','Kurzes, dehnbares Kleid ohne Träger, das eng anliegt.',{},'Desire'),
51:('Leichte Netzschuhe für Herren zum Schnüren, drei Farben','Grob gelöchertes Netz lässt viel Luft an den Fuss. Die helle Sohle ist bedruckt.',{},'Hohl|hohl'),
53:('Neckholder-Maxikleid mit Cut-outs und freiem Rücken','Bodenlanges Kleid mit tiefem Ausschnitt, Ausschnitten an der Taille und schmalen Trägern, die sich im Rücken kreuzen.',{},'Hohl|hohl'),
58:('Poloshirt für Herren mit Strukturmuster, fünf Farben','Kurzarm-Polo mit Umlegekragen und kurzer Knopfleiste, der Stoff hat ein feines, eingewebtes Muster.',{},'Neuheit'),
63:('Sandaletten mit hohem Keilabsatz und schmalen Riemen','Dünne Riemen kreuzen sich über dem Fuss, hinten sitzt ein Gummizug. Hohe Sohle im Bast-Look.',{},''),
64:('Keilsandaletten mit Blumenmuster, 10 cm Absatz','Stoff mit grossem Blumenmuster, gekreuzte Riemen vorne und ein Gummizug am Knöchel.',{},''),
65:('Sandalen für Herren mit Fussbett in Korkoptik','Breite, gekreuzte Riemen auf einem geformten Fussbett in Korkoptik. Leichte EVA-Sohle, Obermaterial aus Kunstleder.',{},'Hohl|Kork'),
66:('Bikerstiefel für Damen mit zwei Schnallen, halbhoch','Stiefel bis zur halben Wade mit Riemen am Schaft und am Knöchel, niedriger Absatz von 1 bis 3 cm. Obermaterial laut Hersteller: Mikrofaser, innen Leder.',{},'Niche|Overknee'),
67:('Sandalen mit Keilabsatz und bunten Webstreifen','Riemen mit gewebten Streifen in Blau, Rot und Beige, dazu ein Gummizug an der Ferse und ein Keilabsatz von 3 bis 5 cm im Bast-Look.',{},''),
68:('Clogs für Herren mit Lochmuster und Fersenriemen','Vorne geschlossen und gelocht, der Riemen lässt sich nach vorne klappen oder an der Ferse tragen. Dicke Gummisohle.',{},'Hohl'),
71:('Sandalen mit Keilabsatz und Kreuzriemen, fünf Farben','Mehrere weiche Riemen über dem Fuss und ein Keilabsatz von 6 bis 8 cm.',{},''),
72:('Pantoletten mit Keilabsatz und geflochtenen Riemen','Zum Hineinschlüpfen: zwei breite Flechtriemen auf einem leichten Keilabsatz.',{},''),
73:('Sneaker für Herren mit Gummizug statt Schnürsenkel','Schlichter, flacher Schuh in Lederoptik zum Hineinschlüpfen. Die kurzen Bänder sind elastisch und bleiben gebunden.',{'Schwarzweiss':'Schwarz und Weiss'},'Leder-Patch'),
74:('Herren-Sneaker von Bona, schwarz, Grösse 41 bis 47','Schlichter schwarzer Schnürschuh mit flacher Sohle. Obermaterial laut Hersteller: Spaltleder vom Rind. Andere Farben auf den Fotos sind nicht erhältlich.',{},'Neuheit'),
77:('Flache Sneaker für Damen und Herren, Schwarz oder Khaki','Schnürschuh mit weicher, angerauter Oberfläche und zweifarbiger Gummisohle.',{},'Niche'),
81:('Sandalen mit Keilabsatz, Knöchelriemen und Bastkante','Breiter Stoffriemen vorne, brauner Knöchelriemen mit Schnalle und eine Sohle mit Bastkante.',{},''),
82:('Leichte Kinder-Sneaker mit Klettverschluss, Grösse 17 bis 26','Weicher Strickschaft, ein Klettriemen und eine leichte, flexible Sohle. Miss zuerst die Fusslänge deines Kindes.',{},'Hohl|Flying'),
83:('Flache Schnürsandalen im Ballerina-Stil','Schmale Riemen kreuzen sich über dem Fuss und laufen um den Knöchel. Gummisohle, Absatz 1 bis 3 cm. Obermaterial laut Hersteller: Schafsleder, innen Schweinsleder.',{'Rosa':'Nude'},'Niche'),
84:('Sandalen mit Schmetterlingen und Strass, Keilabsatz','Schmetterlinge mit Strass sitzen auf den Riemen, dazu ein Fersenriemen und eine weisse Keilsohle.',{},'')}
SA={5:('Offener Ring mit Streifenmuster, schmal oder breit','Verstellbarer Ring mit farbigen Streifen auf gold- oder silberfarbenem Grund.',None,{'Modell':{'Schmales Linienmuster':'Schmal','Breites Linienmuster':'Breit'}},'Instagram'),
9:('Kissen mit Loch fürs Ohr, 28 cm, für Seitenschläfer','Kleines Kissen mit einer Öffnung in der Mitte: Das Ohr liegt frei, auch mit Ohrhörern, Ohrstöpseln oder neuem Ohrschmuck. Es liegt auf deinem normalen Kopfkissen.',['Masse: 28 × 28 × 8 cm','Füllung: Kunstfaser','Gewicht: rund 190 g','Lieferumfang: 1 Kissen'],{'Farbe':{'Kurzplüsch':'Kurzplüsch, Blau','Rot Reine Baumwolle':'Baumwolle, Rosa mit Blüten','Blau Reine Baumwolle':'Baumwolle, Blau mit Sternen','Grün Reine Baumwolle':'Baumwolle, Grün mit Blüten','Mehrfarbig':'Zweifarbig, Blüten und Blau','Abnehmbar':'Bezug abnehmbar, Pink','Abnehmbare Samtmütze':'Bezug abnehmbar, Noppenplüsch Rosa','Champagner':'Satin, Champagner','Schwarz':'Satin, Schwarz','Silber / Grau':'Satin, Silbergrau','Muster':'Blütenform, Korallrot'}},'Sitz|reissbar'),
10:('Kopfkissen mit Nackenstütze, 48 × 74 cm, drei Höhen','Kissen mit erhöhtem Rand für den Nacken und weicher Mulde für den Kopf. Du wählst flach, mittel oder hoch: Auf dem Rücken reicht meist flach, auf der Seite eher hoch.',['Masse: 48 × 74 cm','Farbe: Weiss mit grauem Rand','Gewicht: rund 900 g','Laut Hersteller mit Latexanteil: Bei Latexallergie frag uns bitte vorher','Lieferumfang: 1 Kissen ohne Bezug'],{'Abmessung':{'Flaches Kissen':'Flach','Mittelhohes Kissen':'Mittel','Hohes Kissen':'Hoch'}},'[Ll]atex|Schlaf|Kissenabm'),
12:('Lidschatten-Palette mit neun Farben, zwei Farbwelten','Quadratische Palette mit neun matten und schimmernden Tönen und Spiegel im Deckel.',None,{'Farbe':{'Impuls Geständnis':'Blau, Rosa und Braun','C Scheibe':'Orange, Gelb und Olive'}},''),
17:('Automatikuhr ONOLA für Herren, eckig mit Skelett-Zifferblatt','Eckige Armbanduhr mit offenem Zifferblatt, durch das du das Räderwerk siehst. Sie zieht sich durch die Bewegung am Arm auf; liegt sie länger, bleibt sie stehen. '+W,None,{'Farbe':{'Gehäuse Roségold, Schwarz':'Schwarz, Rand Roségold'}},'Hohl|[Ww]asser'),
26:('Brustgeschirr aus Stoff für kleine Hunde, vier Farben','Weiches Geschirr, das wie ein Halstuch aussieht und über der Brust liegt. Miss den Brustumfang, bevor du die Grösse wählst.',['S: Hals 19–25 cm, Brust 29–35 cm','M: Hals 23–29 cm, Brust 35–41 cm','L: Hals 27–33 cm, Brust 40–46 cm','Lieferumfang: 1 Brustgeschirr, ohne Leine'],{},'Leine|INS|Hochwertig'),
27:('Uhrenarmband für Apple Watch im Schmuck-Look, vier Farben','Schmales Metallband mit offenem Muster, das du mit einer Zugkette stufenlos anpasst. Die Uhr auf den Fotos gehört nicht dazu.',None,{},'Hohl|hohl'),
29:('Kopfkissen weiss, 74 × 48 cm, vier Ausführungen','Rechteckiges, weiches Kissen mit Polyesterfüllung und Ziernaht. Das Mass entspricht nicht dem Schweizer Standard: Prüfe vorher, ob dein Bezug passt.',['Füllung: Polyesterfaser','Höhe laut Hersteller: 15 bis 20 cm','Masse: 74 × 48 cm, Ausführung Standard 70 × 40 cm','Lieferumfang: 1 Kissen ohne Bezug'],{'Abmessung':{'70 40cm':'70 × 40 cm'},'Modell':{'Modell 4':'Standard','Dicke':'Dick','Weichweizenkissen':'Weich'}},'Hotel|Nacken'),
32:('Gestrickter Schulterschal zum Binden, fünf Farben','Breiter, feiner Strickschal, den du wie einen Pullover über die Schultern legst und vorne bindest. Das Lochmuster macht ihn leicht.',['Masse: rund 165 × 56 cm','Material laut Hersteller: Mischgarn mit 20 bis 30 % Wolle','Lieferumfang: 1 Schal'],{'Farbe':{'Maca':'Dunkelbraun','Weiss':'Cremeweiss'}},'Aushöhl|Cape'),
33:('Mechanische Taschenuhr mit Flügelmuster und Kette','Durch den durchbrochenen Deckel siehst du das Räderwerk. Die Uhr läuft ohne Batterie.',['Durchmesser: 4,8 cm','Material: Metall','Farben: Schwarz oder Bronze','Lieferumfang: 1 Taschenuhr mit Kette'],{},'Hohl'),
35:('Kurzer Schulterwärmer aus Strick, acht Farben','Kleines Cape, das du vorne durchsteckst. Es wärmt Nacken und Schultern über Bluse oder Mantel.',['Masse laut Hersteller: 64 bis 70 cm breit, 35 cm hoch','Material: Kunstfasergarn, keine Wolle','Lieferumfang: 1 Schulterwärmer'],{'Farbe':{'Hellrot':'Rot','Armeegrün':'Olivgrün'}},'Hohl|koreanisch'),
38:('Kaffeetasse mit Mittelfinger am Boden, Keramik','Scherzartikel für gute Freunde: Ist die Tasse leer getrunken, kommt die Geste zum Vorschein.',['Material: Keramik','Farbe: Weiss','Lieferumfang: 1 Tasse'],{},'Mittelfinger|Brenn'),
40:('Laterne aus Metall mit Lochmuster, weiss, drei Muster','Kleine weisse Laterne mit Tragbügel. Das Licht fällt durch das ausgestanzte Muster und zeichnet es an die Wand. Nimm ein LED-Teelicht; es gehört nicht dazu.',None,{},'Montage|Hohl|Wandlicht'),
42:('Brosche Blütenzweig mit bunten Steinen, goldfarben','Ansteckbrosche in Form eines Zweigs mit Blättern, besetzt mit roten, blauen und klaren Kunststeinen.',['Material: Metalllegierung, beschichtet','Lieferumfang: 1 Brosche'],{},'Farbcode|Blatt'),
52:('Ring mit vielen Kunstperlen, goldfarben, fünf Grössen','Kuppelförmiger Ring, dicht besetzt mit kleinen Kunstperlen.',['Material: Kupfer, goldfarben beschichtet','Innenumfang: 52, 54, 57, 60 oder 62 mm','Lieferumfang: 1 Ring'],{},'vergold|Hohl|Luxus'),
54:('Kissenbezug mit Blumenstickerei, mit oder ohne Füllung','Heller Bezug mit gestickten Blüten und grüner Kante. Du wählst das Motiv und ob du nur den Bezug oder auch das Innenkissen bekommst. Drei Motive sind quadratisch, drei rechteckig.',['Masse: 45 × 45 cm oder 30 × 50 cm, je nach Motiv','Füllung bei «Mit Füllung»: Polyesterwatte','Lieferumfang: 1 Bezug, auf Wunsch mit Innenkissen'],{'Farbe':{'MZCXHDF':'Wiesenblumen, 30 × 50 cm','MZCXHDA':'Bunte Blüten, 45 × 45 cm','MZCXHDB':'Bunte Blüten, 30 × 50 cm','MZCXHDC':'Dunkelrote Blüten, 45 × 45 cm','MZCXHDD':'Dunkelrote Blüten, 30 × 50 cm','MZCXHDE':'Wiesenblumen, 45 × 45 cm'},'Grösse':{'Kissenbezug mit Kissenfüllung':'Mit Füllung'}},'Instagram'),
55:('Automatikuhr für Herren, durchsichtig von beiden Seiten','Vorne und hinten liegt Glas über dem Uhrwerk, in der Mitte läuft eine sichtbare Brücke mit den Rädern. Die Uhr zieht sich durch die Bewegung am Arm auf. '+W,None,{'Farbe':{'Ganz Schwarz':'Schwarz'}},'[Hh]ohl|[Ww]asser'),
56:('Digitaluhr SYNOKE mit eckigem Gehäuse, sechs Farben','Grosse Ziffern zeigen Uhrzeit, Wochentag und Datum. Keine Smartwatch: Sie verbindet sich nicht mit dem Handy. '+W,None,{'Farbe':{'9620 Matcha Grün':'Salbeigrün','Mädchenrosa':'Rosa','Engelsweiss':'Weiss','Weiss Aussen Pink Innen':'Weiss, Zifferblatt rosa'}},'[Ss]mart|Instagram|[Ww]asser|Bluetooth'),
57:('Mechanische Skelettuhr für Herren mit Metallband, acht Farben','Das offene Zifferblatt zeigt das Räderwerk, das Metallband schliesst mit einer Faltschliesse. Sie läuft ohne Batterie. '+W,None,{'Farbe':{'Goldschwarz':'Gold / Schwarz','Goldweiss':'Gold / Weiss'}},'Hohl|[Ww]asser'),
60:('Kette mit Kaffeebohnen-Gliedern, drei Längen, goldfarben','Leichte, hohl gearbeitete Glieder in Bohnenform aus Edelstahl, goldfarben beschichtet. Du wählst Halskette, Armband oder Bauchkette.',['Halskette: 42,5 cm, verlängerbar um 5 cm','Armband: 18,5 cm, verlängerbar um 5 cm','Bauchkette: 113 cm','Lieferumfang: 1 Schmuckstück nach Wahl'],{},''),
61:('Ring in Sternform mit roten und türkisen Steinen','Runder, kuppelförmiger Ring mit vielen kleinen Steinen. Geliefert wird nur der Ring, die Ohrringe auf einigen Fotos gehören nicht dazu. Eine Ringgrösse nennt der Hersteller nicht.',['Material: Kupfer, beschichtet','Lieferumfang: 1 Ring'],{},'Universum|Hohl'),
62:('Bettwäsche-Set mit Knitterstruktur, zwei Farben','Weicher, leicht zerknitterter Stoff, den du nicht bügeln musst. Achte auf den Duvetbezug: Die Masse weichen vom Schweizer Standard ab.',['Bettlaken 1,2 m: 3-teilig, Duvetbezug 150 × 200 cm','Bettlaken 1,5 m und 1,8 m: 4-teilig, Duvetbezug 200 × 230 cm','Bettlaken 2,0 m: 4-teilig, Duvetbezug 220 × 240 cm','Lieferumfang: Duvetbezug, Laken und Kissenbezüge, ohne Füllung'],{'Muster':{'Schwarz Qiaoyi Paar':'Anthrazit','Taro-Lila Schokoladenbraun':'Flieder mit Braun'}},'Maillard'),
69:('Armreif mit durchbrochenem Muster, drei Farben','Schmaler Armreif mit feinem Gittermuster, der sich gut mit anderen Reifen kombinieren lässt.',None,{'Farbe':{'Gold':'Goldfarben','Silber':'Silberfarben','Roségold':'Roségoldfarben'}},'Hohl|hohl'),
70:('Servierbrett aus Holz in Form eines Mittelfingers','Scherzartikel für die nächste Käse- und Fleischplatte: Das Brett hat die Form einer Hand. Die Speisen auf den Fotos gehören nicht dazu.',None,{},''),
75:('Gitterball mit Glöckchen für Katzen, mit oder ohne Feder','Leichter Ball aus weichem Gummi mit Löchern und einem Glöckchen im Innern. Die Farbe ist zufällig. Federn und Glöckchen sind klein: Lass dein Tier nur unter Aufsicht damit spielen.',None,{'Farbe':{'Zufallsfarbe Feder Modell':'Mit Feder, Farbe zufällig','Zufallsfarbe Ball Stil':'Ohne Feder, Farbe zufällig'}},'[Bb]issfest|Hohl'),
76:('Armreif aus Kupfer mit Magneten, Hammerschlag-Optik','Offener Armreif mit Hammerschlag-Muster und ausgestanztem Herz, an den Enden sitzen kleine Magnete. Nicht geeignet für Menschen mit Herzschrittmacher oder anderen Implantaten.',['Material: Kupfer','Gewicht: rund 60 g','Kein Medizinprodukt, eine Wirkung auf Beschwerden ist nicht belegt','Lieferumfang: 1 Armreif'],{},'Hohl|galvan'),
78:('Untersetzer aus Holz in Blattform, 6er-Set','Sechs Untersetzer, jeder in Form eines anderen Blatts, mit ausgeschnittenen Blattadern.',None,{},'Hohl|hohl'),
79:('Breiter Armreif mit Gittermuster, silber- oder goldfarben','Offene Manschette, die du leicht an dein Handgelenk anpasst.',None,{'Farbe':{'Gold':'Goldfarben','Silber':'Silberfarben'}},'Hohl|hohl'),
80:('Futterball mit Stoffzotteln für Hund und Katze, acht Farben','Griffiger Gummiball mit Stoffzotteln, in denen du Leckerli versteckst. Dein Tier muss schnüffeln und ziehen, bis es sie hat. Nur unter Aufsicht: Abgerissene Teile kann es verschlucken.',None,{'Farbe':{'Roter Body':'Rot','Grüner Body':'Grün','Roter und grüner Body':'Rot und Grün','Oranger Body':'Orange','Gelber Body':'Gelb'}},'[Bb]issfest|Hohl'),
85:('Armband mit zwei Herzen in Geschenkbox mit Spruchkarte','Feines Armband mit zwei verschlungenen Herzen und klaren Kunststeinen, dazu eine Karte auf Englisch an die Tochter oder Enkelin.',['Material: Metall, beschichtet','Lieferumfang: 1 Armband, 1 Box, 1 Karte'],{'Modell':{'C Karte':'An die Tochter, weisse Karte','A Karte':'An die Tochter, schwarze Karte','B Karte':'An die Enkelin, von Grandma'},'Farbe':{'Gold':'Goldfarben','Silber':'Silberfarben'}},'Hohl|[Gg]alvan|Brillanz')}
N=json.load(open('hl/neue_namen.json'));alle={}
for l in open('hl/aktiv2.jsonl',encoding='utf8'):
    if '"handle"' in l:
        d=json.loads(l);alle[N.get(d['handle'],d['title'])]=d['handle']
mo=[];sa=[]
for i,(t,z,w,pw) in MO.items():
    h=L[i]['h'];assert 24<=len(t)<=62,(i,len(t),t)
    if t in alle and alle[t]!=h:print('DOPPELT',i,t,alle[t])
    x={'h':h,'t':t,'zus':z,'mat':'-'}
    if w:x['w']=w
    if pw:x['pw']=pw
    if i in(1,):x['mat']='Nylon'
    mo.append(x);N[h]=t
for i,(t,z,p,w,pw) in SA.items():
    h=L[i]['h'];assert 24<=len(t)<=62,(i,len(t),t)
    if t in alle and alle[t]!=h:print('DOPPELT',i,t,alle[t])
    x={'h':h,'t':t,'zus':z}
    if p:x['p']=p
    if w:x['w']=w
    if pw:x['pw']=pw
    sa.append(x);N[h]=t
H=lambda i:L[i]['h']
json.dump(mo,open('nw_mo.json','w'),ensure_ascii=False);json.dump(sa,open('nw_sa.json','w'),ensure_ascii=False);json.dump(N,open('hl/neue_namen.json','w'),ensure_ascii=False)
json.dump([{'h':H(10),'opt':'Abmessung','neu':'Höhe','w':{}},{'h':H(54),'opt':'Farbe','neu':'Motiv','w':{}},{'h':H(54),'opt':'Grösse','neu':'Ausführung','w':{}},{'h':H(62),'opt':'Muster','neu':'Farbe','w':{}},{'h':H(85),'opt':'Modell','neu':'Karte','w':{}},{'h':H(5),'opt':'Modell','neu':'Breite','w':{}}],open('nw_op.json','w'),ensure_ascii=False)
json.dump([{'h':H(22),'ziel':'/products/'+H(6)}],open('dw13.json','w'))
json.dump({'tp':{H(25):2,H(74):3,H(82):2,H(26):6,H(27):5,H(76):2,H(10):3,H(40):3}},open('hl/nw_runde.json','w'))
print(len(mo),len(sa))
