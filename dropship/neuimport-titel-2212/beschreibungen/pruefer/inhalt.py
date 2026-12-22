# Nachtrag des Prüfers (22.12.2026). Schlüssel: «p<n>» = Nummer aus ../ids.json, sonst Nummer aus ids_rest.json.
TITEL = {
 "p16": "Quarzuhr im Lenkrad-Design mit Edelstahlarmband · 43 mm", "p19": "Herrenhemd mit Blüten- oder Bambusmotiv, langärmlig",
 "p23": "Langärmliges Baumwoll-Leinen-Hemd für Herren", "p28": "Retro-Poloshirt mit Karo-Kragen", "p36": "Herrenhemd mit Kontrastdetails, Slim Fit",
 "p39": "Kurzer Faltenrock in Samtoptik, dehnbar", "p44": "Edelstahlarmband für Herren im Wikinger-Stil", "p45": "Leinen-Langarmhemd mit Knopfleiste",
 "4": "Dicke, schallabsorbierende Bodenmatte mit Schriftzug", "14": "Grosser Isolier-Rucksack für Picknick", "18": "Waschbarer Kristallsamt-Teppich mit abstraktem Muster",
 "28": "Kleid mit Reissverschluss-Ausschnitt und Volantsaum", "29": "Elegante Langarm-Bluse aus Polyester", "34": "Weites, langes Trägerkleid mit Muster",
 "35": "Karierter Kissenbezug für Sofakissen", "37": "Lässiges Damen-Minikleid mit Stehkragen und Volant", "41": "Leichtes Sommer-Poloshirt für Herren",
 "44": "Dicker Sofa-Überwurf im französischen Stil", "46": "Magnetisches Kreuzschlitz-Bit-Set, 8 Stück", "47": "Magnetisches Bit-Set mit 110 mm und 65 mm",
 "58": "Dünner Baby-Strampler für Frühling & Herbst", "63": "Wasserdichte Angeltasche oder Angelrucksack aus TPU", "66": "Bestickter Kissenbezug mit Motiv, 45×45 cm",
 "68": "Totenkopf-Armband mit Onyx, Tigerauge oder Leder", "69": "Langarm-Midikleid in Samtoptik mit Spitzensaum", "70": "Umgedrehtes Cocktailglas",
 "73": "Elegantes One-Shoulder-Minikleid", "88": "Gemustertes A-Linien-Kleid mit langen Ärmeln und Gürtel", "89": "Langes Schlauchkleid mit gekreuzten Trägern, langärmlig",
 "91": "Asymmetrisches Trägerkleid mit Spitze und Volants", "92": "Lipliner-Set matt, 12 Farben", "93": "Elektrischer Zahnreiniger mit 304-Stahl-Spitze",
 "106": "Herrenarmband mit Krone oder Totenkopf, Kupfer und Zirkon", "108": "Keramikschüssel mit Deckel und zwei Griffen", "113": "Manuelle Edelstahl-Saftpresse für Weizengras",
 "118": "Langes Hemdblusenkleid mit V-Ausschnitt und Bund", "119": "Ärmelloser V-Ausschnitt-Pullunder aus Wolle", "128": "Chiffon-Bluse mit V-Ausschnitt, Rüschen und Print",
 "129": "Langes V-Ausschnitt-Kleid mit durchgehender Knopfleiste", "134": "V-Ausschnitt-Kleid im 60er-Stil mit Swing-Rock", "136": "Minikleid mit Spitzenbesatz und breiten Trägern",
 "138": "Langarm-Kleid mit V-Ausschnitt und Print",
}
T = {}
def t(n, p, li, seo):
    T[n] = ("<p>" + p + "</p><h3>Das zeichnet es aus</h3><ul>" + "".join(f"<li>{x}</li>" for x in li) + "</ul>", seo)
t("p14", "Ein langer, offener Cardigan für den Strand, den du über Badeanzug oder Bikini trägst. In Schwarz ist er mit hellen Punkten gemustert, in Cyan mit Palmen. In der Taille wird er gebunden.",
  ["Lange, offene Form mit Bindegürtel", "Weite Ärmel, Bordüren an den Kanten", "Stoff aus Spandex", "Schwarz oder Cyan, Einheitsgrösse"],
  "Langer Strand-Cardigan mit Punkten oder Palmenmuster, weiten Ärmeln und Bindegürtel, in Einheitsgrösse.")
t("p19", "Ein locker sitzendes Herrenhemd mit langen Ärmeln, Hemdkragen und Knopfleiste. Je nach Ausführung ziert es ein Blütenmotiv oder ein Bambusmotiv auf der Vorderseite, teils mit Farbverlauf.",
  ["Aus Polyester", "Durchgehende Knopfleiste", "Grössen S bis 5XL; asiatische Grössen fallen 1–2 Grössen kleiner aus", "Welches Motiv zu welcher Ausführung gehört, siehst du am Bild"],
  "Locker geschnittenes Herrenhemd mit Blüten- oder Bambusmotiv, Hemdkragen und langen Ärmeln, Grössen S bis 5XL.")
t("p23", "Ein leichtes Hemd mit langen Ärmeln, Kragen und durchgehender Knopfleiste. Der Stoff ist eine Mischung aus Baumwolle und Leinen, das Hemd ist einfarbig und passt zu Jeans oder Chino.",
  ["Leinen-Baumwoll-Mischung in normaler Dicke", "Kragen und Knopfleiste", "Weiss, Beige, Marineblau, Hellblau oder Grau", "Grössen S bis 5XL"],
  "Einfarbiges Herrenhemd aus Baumwolle und Leinen mit langen Ärmeln und Knopfleiste, Grössen S bis 5XL.")
t("p26", "Ein Keramiktopf mit plastischem Blütenmuster, Holzdeckel und Löffel. Du kannst darin Speiseöl, Schmalz oder Butter aufbewahren. An beiden Seiten sitzt ein kleiner Griff.",
  ["Topf aus Keramik, Deckel aus Holz", "Löffel zum Portionieren, der Deckel hat dafür eine Aussparung", "Zwei Ausführungen: klein oder gross", "Einfach zu reinigen"],
  "Keramiktopf mit Blütenmuster, Holzdeckel und Löffel für Speiseöl, Schmalz oder Butter, klein oder gross.")
t("p28", "Ein Poloshirt im Retro-Look mit kariertem Kragen und kurzer Knopfleiste. Der Rest des Shirts ist einfarbig, sodass der Kragen wie ein zweites Hemd darunter wirkt.",
  ["Karierter Kragen in Kontrastfarbe", "Kurze, weite Ärmel", "Normale Stoffdicke", "Schwarz, Marineblau oder Grau, Grössen M bis XXL"],
  "Herren-Poloshirt im Retro-Look mit kariertem Kragen, kurzen Ärmeln und Knopfleiste, Grössen M bis XXL.")
t("p37", "Ein schwarzes Kleid mit schmalen Trägern in glänzender Lederoptik. Es liegt eng an, der Rock ist vorne und hinten gerafft und hat vorne einen Schlitz am Bein.",
  ["Aus 100 % Polyesterfaser", "Schmale Träger", "Raffung und Beinschlitz", "Grössen S bis XXL"],
  "Schwarzes Trägerkleid in Lederoptik mit Raffung und Beinschlitz, aus Polyester, Grössen S bis XXL.")
t("p44", "Ein kräftiges Herrenarmband aus rostfreiem Edelstahl im Wikinger-Stil. Die Glieder sind als Königskette gearbeitet, an den Enden sitzen zwei Tierköpfe, die ein Ring verbindet.",
  ["Rostfreier Edelstahl in Stahl-Silber", "Tierköpfe an beiden Enden", "Ring zum Öffnen und Schliessen", "Gewicht rund 100 g"],
  "Herrenarmband aus Edelstahl im Wikinger-Stil mit zwei Tierköpfen und Ringverschluss, rund 100 g schwer.")
t("p45", "Ein leichtes Hemd aus Leinen mit langen Ärmeln, Kragen und durchgehender Knopfleiste für warme Tage. Auf der Brust sitzt eine aufgesetzte Tasche, die Ärmel kannst du hochkrempeln.",
  ["Aus 100 % Leinen, dünner Stoff", "Schmaler Schnitt", "Brusttasche und Knopfleiste", "Mehrere Farben, Grössen XS bis 5XL"],
  "Einfarbiges Herrenhemd aus Leinen mit langen Ärmeln, Knopfleiste und Brusttasche, Grössen XS bis 5XL.")
t("1", "Ein Kostüm im Stil eines mittelalterlichen Mönchs für Rollenspiele, Mottopartys oder Fasnacht. Zur langen Robe gehören eine Kapuze mit Schulterkragen und eine Kordel für die Taille.",
  ["Aus Polyesterfaser", "Lange, weite Robe mit Kapuze", "Weiss, Weinrot, Schwarz, Grün, Braun, Grau oder Blau", "Grössen S bis XXL"],
  "Mittelalterliches Mönch-Kostüm mit Robe, Kapuze und Kordel für Rollenspiel und Mottoparty, Grössen S bis XXL.")
t("2", "Ein Sprungseil, das deine Sprünge automatisch zählt und die Zahl im Griff anzeigt. Du kannst es mit dem Seil benutzen oder die kurzen Enden mit den Bällen anbringen und ohne Seil springen.",
  ["Elektronischer Sprungzähler mit Anzeige", "Griffe aus ABS und TPE, 180 x 30 mm", "Seil aus PVC, 3 m lang", "Mehrere Farben zur Auswahl"],
  "Elektronisches Sprungseil mit Zähler im Griff, 3 m langem PVC-Seil und Bällen zum Springen ohne Seil.")
t("4", "Eine flauschige Bodenmatte mit schwarzem Schriftzug für Bad, Küche oder Schlafzimmer. Der beflockte Stoff ist extra dick und dämpft Schritte.",
  ["Rechteckige Form", "Beflocktes, extra dickes Material", "Blau, Weiss oder Rot mit Schriftzug", "40 × 60 cm, 45 × 70 cm oder 50 × 80 cm"],
  "Dicke, flauschige Bodenmatte mit Schriftzug für Bad und Schlafzimmer in Blau, Weiss oder Rot, drei Grössen.")
t("8", "Ein Kissenbezug mit feiner Struktur in ruhigen Naturtönen für Sofa oder Schlafzimmer. Bei der Auswahl entscheidest du, ob du nur den Bezug oder ein Kissen bestellst.",
  ["Grösse 45 × 45 cm", "Vier Muster zur Auswahl", "Ausführung «Kissenbezug» oder «Kissen»", "Maschinenwaschbar bei 30 °C"],
  "Strukturierter Kissenbezug 45 × 45 cm in vier Mustern, waschbar bei 30 °C, als Bezug oder als Kissen wählbar.")
t("14", "Ein geräumiger Rucksack mit isoliertem Innenraum, in dem Essen und Getränke beim Picknick oder Ausflug länger kühl bleiben. Er wird oben mit Reissverschluss geöffnet, im Deckel sitzt eine kleine Klappe.",
  ["Grösse 31 × 25,5 × 42 cm, Gewicht 0,68 kg", "Aus Polyester", "Fronttasche und seitliche Netzfächer", "Grün, Gelb oder Dunkelblau"],
  "Isolierter Rucksack für Picknick und Ausflug, 31 × 25,5 × 42 cm, mit Fronttasche und Netzfächern.")
t("18", "Ein bedruckter Teppich aus Kristallsamt mit abstraktem, wolkigem Muster. Er passt in Flur, Küche oder Schlafzimmer und ist in mehreren Grössen erhältlich.",
  ["Digital bedruckt, 12 Modelle zur Auswahl", "Maschinenwaschbar", "Rechteckige Form", "Die Masse wählst du bei der Grösse"],
  "Waschbarer Teppich aus Kristallsamt mit abstraktem Muster für Flur, Küche oder Schlafzimmer, viele Grössen.")
t("19", "Ein gestreifter Kissenbezug aus Baumwolle für das Bett, der seitlich mit Bändern zu Schleifen gebunden wird. Du bekommst ihn einzeln oder als Paar.",
  ["Aus 100 % Baumwolle, vorgewaschen", "Grösse 48 x 74 cm", "Sechs Farben zur Auswahl", "Ausführung 1 Stück oder 1 Paar"],
  "Gestreifter Kissenbezug aus Baumwolle mit Schleifen, 48 x 74 cm, in sechs Farben, einzeln oder als Paar.")
t("23", "Eine schlichte Umhängetasche aus Rindsleder für den Weg zur Arbeit. Sie misst ca. 28 cm × 20 cm × 7 cm und nimmt Geräte bis 11 Zoll auf. Vorne sitzen zwei Fächer unter einer Klappe.",
  ["Aussen Rindsleder, innen Baumwolle", "Verschluss mit Reissverschluss", "Schultergurt, auch quer tragbar", "Gewicht ca. 600 g"],
  "Umhängetasche aus Rindsleder für Herren, ca. 28 × 20 × 7 cm, mit zwei Vorderfächern und Platz bis 11 Zoll.")
t("28", "Ein lockeres Kleid mit Stehkragen und Reissverschluss am Ausschnitt. Die Ärmel sind weit geschnitten, unten endet der Rock mit einem breiten Volant. Seitlich sind Eingrifftaschen eingearbeitet.",
  ["Aus Polyester", "Gerade Passform ohne betonte Taille", "Weinrot, Grau, Weiss, Marineblau, Schwarz oder Karamell", "Grössen S bis 2XL"],
  "Lockeres Kleid mit Stehkragen, Reissverschluss-Ausschnitt und Volantsaum in sechs Farben, Grössen S bis 2XL.")
t("29", "Eine schmal geschnittene Bluse mit Hemdkragen, verdeckter Knopfleiste und langen Ärmeln. Du kannst sie fürs Büro in die Hose stecken oder zur Jeans offen am Kragen tragen.",
  ["Aus 100 % Polyester", "Länge 50 bis 65 cm", "Lange Ärmel mit Manschetten", "Viele einfarbige Varianten, einige bedruckt"],
  "Elegante Langarm-Bluse mit Hemdkragen und Knopfleiste aus Polyester, einfarbig oder bedruckt.")
t("31", "Gefütterte Kinderstiefel im Camouflage-Look für kalte Tage und Schnee. Die Sohle ist weich, rutschhemmend und abriebfest, hinten hilft eine Schlaufe beim Anziehen.",
  ["Obermaterial aus PU in Nubuk-Optik", "Innen weich gefüttert", "Camouflage Blau oder Camouflage Rot", "Grössen 21 bis 32"],
  "Gefütterte Kinderstiefel im Camouflage-Look mit weicher, rutschhemmender Sohle, Grössen 21 bis 32.")
t("33", "Ein weit geschnittener Hoodie aus Sweatshirt-Stoff für den Alltag. Er hat eine Kapuze mit Kordelzug und vorne eine grosse Kängurutasche.",
  ["Weite, entspannte Passform", "Lange Ärmel mit Bündchen", "Kapuze mit Kordelzug", "Viele einfarbige Varianten"],
  "Weiter Damen-Hoodie aus Sweatshirt-Stoff mit Kapuze, Kordelzug und Kängurutasche in vielen Farben.")
t("34", "Ein langes, weit fallendes Kleid mit breiten Trägern und bunten Mustern. Der Stoff ist oben gerafft und fällt darunter locker, ohne die Taille zu betonen.",
  ["Ärmellos mit Trägern", "Stoff aus Milchseide (Kunstfaser)", "Lockere Passform", "Viele Muster, zum Beispiel Blumen, Federn oder Sternenhimmel"],
  "Langes, weites Trägerkleid mit bunten Mustern wie Blumen, Federn oder Sternenhimmel, ärmellos.")
t("35", "Ein Kissenbezug mit Karomuster für Sofa oder Bett. Der gewebte Stoff aus Polyesterfaser hat eine leicht flauschige Oberfläche.",
  ["Aus Polyesterfaser", "Schwarz-Weiss, Grau, Braun, Grün oder Beige", "30 x 50 cm, 40 x 40 cm, 45 x 45 cm, 50 x 50 cm oder 60 x 60 cm", "Karomuster in Würfeln", "Ohne Füllkissen"],
  "Karierter Kissenbezug aus Polyesterfaser in fünf Farben und fünf Grössen von 30 x 50 cm bis 60 x 60 cm.")
t("37", "Ein kurzes, lockeres Kleid im Stil eines Sweatshirts. Es hat einen Stehkragen mit Reissverschluss, lange Ärmel mit Bündchen und unten einen gerüschten Volant.",
  ["Lockere Passform ohne betonte Taille", "Endet deutlich über dem Knie", "Eingrifftaschen seitlich", "Sieben Farben, Grössen S bis XXL"],
  "Lässiges Minikleid mit Stehkragen, Reissverschluss, langen Ärmeln und Volantsaum in sieben Farben, S bis XXL.")
t("41", "Ein leichtes Poloshirt mit kurzen Ärmeln, Kragen und kurzer Knopfleiste für den Sommer. Es sitzt locker und hat unten kleine Schlitze am Saum.",
  ["Dünner Stoff aus einer Baumwoll-Mischung", "Kragen mit Knopfleiste", "Einfarbig in fünf Farben", "Grössen M bis 4XL"],
  "Leichtes Herren-Poloshirt mit kurzen Ärmeln und Knopfleiste für den Sommer, fünf Farben, Grössen M bis 4XL.")
t("43", "Ein bestickter Kissenbezug mit geometrischem Muster für Sofa oder Bett. Die Stickerei liegt leicht erhaben auf dem Stoff und gibt dem Kissen Struktur.",
  ["Geometrisches Muster in Stickerei", "Für Standardkissen gedacht", "Einfach zu pflegen", "Die Bilder zeigen mehrere Muster der Serie; das Hauptbild zeigt die angebotene Ausführung"],
  "Bestickter Kissenbezug mit erhabenem, geometrischem Muster für Sofa oder Bett, einfach zu pflegen.")
t("44", "Ein dicker Überwurf mit gerüschtem Rand, der das ganze Sofa bedeckt. Er besteht aus weichem Baumwollflanell. Miss vor der Bestellung Sitzfläche, Lehne und Armlehnen und wähle danach die Grösse.",
  ["Knitterarm und rutschhemmend", "Maschinenwaschbar", "Beige, Grau oder Kaffeebraun", "Viele Grössen ab 200 × 130 cm"],
  "Dicker Sofa-Überwurf mit Rüschenrand aus Baumwollflanell, waschbar, in Beige, Grau oder Kaffeebraun.")
t("46", "Ein Set aus Kreuzschlitz-Bits für Akkuschrauber und Bohrmaschine. Die langen Bits kommen auch an tief liegende Schrauben, die magnetische Spitze hält die Schraube fest.",
  ["8 Stück in unterschiedlichen Grössen", "S2-Stahl", "Schaft 6,35 mm", "Gewicht rund 100 g"],
  "Magnetische Kreuzschlitz-Bits aus S2-Stahl mit 6,35-mm-Schaft, 8 Stück, für Akkuschrauber und Bohrmaschine.")
t("49", "Zwölf flüssige Eyeliner in leuchtenden Neonfarben für bunte Looks an Fasnacht, Festival oder Party. Unter Schwarzlicht leuchten die Farben besonders stark.",
  ["12 Stifte mit je 1 ml", "Neonfarben wie Gelb, Grün, Pink und Orange, dazu Weiss", "Mattes Finish ohne Schimmer", "Feine Spitze für Linien und Muster"],
  "Eyeliner-Set mit 12 matten Neonfarben zu je 1 ml für Fasnacht, Festival und Party, leuchtet unter Schwarzlicht.")
t("52", "Sechs flüssige Eyeliner in Neonfarben, die unter Schwarzlicht leuchten. Mit der feinen Spitze ziehst du Lidstriche oder malst kleine Muster rund ums Auge.",
  ["6 Stifte mit je 1,5 ml", "Rot, Pink, Grün, Gelb, Orange und Beerenrot", "Mattes Finish, trocknet schnell", "Feine Spitze"],
  "Eyeliner-Set mit 6 matten Neonfarben zu je 1,5 ml, feine Spitze, leuchtet unter Schwarzlicht.")
t("53", "Ein langes, locker fallendes Kleid mit Rundhalsausschnitt, kurzen Ärmeln und Seitentaschen. Der Saum ist an den Seiten leicht gerafft, viele Farben haben ein Blumenmuster.",
  ["Aus Polyestermischung", "Reicht bis zur Wade", "Zwei Taschen an der Seite", "Mehrere Farben, Grössen S bis 3XL"],
  "Langes Kleid mit Rundhals, kurzen Ärmeln und Seitentaschen, viele Muster, Grössen S bis 3XL.")
t("56", "Ein langer, breiter Schal mit Karomuster für kalte Tage. Mit 190 x 60 cm kannst du ihn mehrmals um den Hals legen oder offen über die Schultern tragen.",
  ["Aus Polyester", "Grosses Format 190 x 60 cm", "Fransen an den Enden", "Viele Karofarben zur Auswahl"],
  "Karierter Winterschal aus Polyester mit Fransen, 190 x 60 cm, in vielen Farben.")
t("58", "Ein einteiliger Strampler aus Baumwolle für Babys, mit langen Ärmeln und langen Beinen. Er wird vorne schräg geschlossen, was das Anziehen im Liegen einfacher macht.",
  ["Weiche Baumwolle", "Lange Ärmel und Beine", "Motive wie Zitrone, Kuh, Elefant oder Hase", "Grössen 59 cm bis 90 cm", "Waschbar bei 40 °C"],
  "Dünner Baby-Strampler aus Baumwolle mit langen Ärmeln und Tiermotiven, Grössen 59 cm bis 90 cm.")
t("59", "Ein grosser Rucksack aus Nylon für Velotouren und den Weg zur Arbeit. Unter dem Klappdeckel sitzt eine Rollöffnung, seitlich führt ein Kabelanschluss nach aussen, über den du dein Handy mit der eigenen Powerbank verbindest.",
  ["50 cm hoch, geöffnet 62 cm", "31 cm breit und 15 cm tief", "Gepolstertes Laptopfach", "Fach mit Reissverschluss für Ausweis und Handy", "Keine Powerbank dabei"],
  "Grosser Nylon-Rucksack mit Rollöffnung, Laptopfach und Kabelanschluss, 50 bis 62 cm hoch, für Velo und Alltag.")
t("63", "Eine wasserdichte Tasche aus TPU-Gewebe für Köder und Zubehör beim Angeln. Klein und Gross trägst du als Hüfttasche, die dritte Ausführung ist ein Rucksack für eine Schulter.",
  ["Wasserdichtes TPU-Gewebe", "Ausführungen: Hüfttasche klein, Hüfttasche gross oder Rucksack", "Schlaufen für Werkzeug aussen", "Gewicht ca. 358 g – 800 g je nach Ausführung"],
  "Wasserdichte Angeltasche aus TPU-Gewebe, als Hüfttasche in zwei Grössen oder als Rucksack.")
t("66", "Ein Kissenbezug mit Stickerei in Grün- und Beigetönen für Sofa oder Bett. Zur Wahl stehen sechs Motive, von der Kokospalme bis zum Leopard.",
  ["Aus Polyester, bestickt", "Grösse 45 × 45 cm", "Nur Bezug oder Set mit Kissenkern", "Pflege bei 30 °C"],
  "Bestickter Kissenbezug 45 × 45 cm in Grün und Beige mit sechs Motiven, wahlweise mit Kissenkern.")
t("68", "Ein Armband mit kleinen Totenköpfen für Damen und Herren. Du wählst zwischen schwarzen Steinen, Tigerauge oder einem geflochtenen Band aus Leder.",
  ["Ausführung Achat, Tigerauge oder Leder", "Totenköpfe in Metalloptik", "Armbänder mit Steinkugeln: per Zugband verstellbar", "Unisex"],
  "Totenkopf-Armband mit schwarzen Steinen, Tigerauge oder geflochtenem Leder, für Damen und Herren.")
t("69", "Ein Midikleid in Samtoptik mit langen Ballonärmeln und schwarzer Spitze an Ausschnitt, Ärmeln und Saum. Die Taille ist elastisch gerafft, der Rock fällt weit.",
  ["Aus Polyester", "Schwarze Spitzenkanten", "Schmal am Oberkörper, weiter Rock", "Sechs Farben, Grössen S bis 5XL"],
  "Langarm-Midikleid in Samtoptik mit schwarzer Spitze und weitem Rock, sechs Farben, Grössen S bis 5XL.")
t("70", "Ein ausgefallenes Cocktailglas, das auf dem Kopf zu stehen scheint: Unten sitzt der kegelförmige Bauch, darüber folgen ein langer Stiel und eine flache Schale. ",
  ["Umgedrehte Martini-Form", "Für Cocktails, Wein oder Champagner", "Spülmaschinenfest", "Auch als Geschenk für die Hausbar gedacht"],
  "Umgedrehtes Cocktailglas mit kegelförmigem Bauch und langem Stiel für Cocktails, Wein oder Champagner.")
t("72", "Ein weicher Kissenbezug aus Plüsch für Sofa oder Bett. Je nach Ausführung ist er gepunktet, kariert oder in kleinen Quadraten strukturiert.",
  ["Weiche Plüsch-Oberfläche", "Quadratische Form", "Fünf Ausführungen", "Modell «Kissenbezug» kommt ohne Füllung, Modell «Kissen» mit Kissen"],
  "Weicher Kissenbezug aus Plüsch, gepunktet, kariert oder strukturiert, als Bezug oder als Kissen wählbar.")
t("73", "Ein enges Minikleid mit nur einem Träger. Der Stoff ist rundum gerafft, seitlich fällt ein langer Volant bis fast zum Knie. Es passt zu Party und Sommerfest.",
  ["Aus 100 % Polyester", "One-Shoulder-Schnitt, ärmellos", "Eng anliegende Passform", "Sechs Farben, Grössen S bis XL"],
  "Enges One-Shoulder-Minikleid mit Raffung und seitlichem Volant, aus Polyester, sechs Farben, S bis XL.")
t("74", "Ein kurzes Sommerkleid in hellem Gelb mit feinen Trägern. Am Ausschnitt sitzen plastische Stoffblüten, das Kleid fällt gerade und locker. Dazu passen Sandalen und eine kleine Tasche.",
  ["Aus Polyester", "Schmale Träger", "Stoffblüten am Ausschnitt", "Kurze Länge, Grössen S bis L"],
  "Kurzes, hellgelbes Sommerkleid mit schmalen Trägern und plastischen Stoffblüten, Grössen S bis L.")
t("76", "Ein kurzes, eng anliegendes Kleid mit einem Träger für den Abend. Der Rock ist seitlich gerafft und wird dort von einem Metallteil zusammengehalten, darunter hängt ein Stoffband.",
  ["Elastischer Strickstoff", "One-Shoulder-Ausschnitt", "Raffung mit Metalldetail", "Fünf Farben, Grössen S bis XL"],
  "Enges Minikleid mit One-Shoulder-Ausschnitt, Raffung und Metalldetail in fünf Farben, Grössen S bis XL.")
t("81", "Ein langes Kleid mit V-Ausschnitt und kurzen Ärmeln in A-Linie. Die Taille ist gerafft, auf dem Rock verläuft ein Blumenmuster vom Saum nach oben.",
  ["Aus Polyesterfaser", "Kurze Ärmel", "Hoch sitzende, geraffte Taille", "Hellgrün, Hellblau, Helllila, Pink oder Gelb, S bis 3XL"],
  "Langes Kleid mit V-Ausschnitt, kurzen Ärmeln und Blumenmuster am Rock, fünf Farben, Grössen S bis 3XL.")
t("88", "Ein langes, weit schwingendes Kleid mit kräftigen Mustern aus Pflanzen, Früchten und Blumen. Es hat einen Hemdkragen, lange Ballonärmel und einen Gürtel in der Taille.",
  ["Aus 100 % Polyester", "A-Linie mit hoher Taille", "Fünf Muster zur Auswahl", "Waschbar bei 30 °C, Grössen S bis 3XL"],
  "Langes, bunt gemustertes A-Linien-Kleid mit Hemdkragen, Ballonärmeln und Gürtel, Grössen S bis 3XL.")
t("89", "Ein langes, eng anliegendes Kleid mit freien Schultern. Zwei Stoffbänder kreuzen sich vorne am Hals, die Ärmel sind lang und der Rock reicht bis zu den Knöcheln.",
  ["Aus 100 % Polyester", "Fein gestreifte Struktur", "Schulterfrei mit langen Ärmeln", "Bordeaux oder Schwarz, Grössen S bis XL"],
  "Langes Schlauchkleid mit freien Schultern, gekreuzten Trägern und langen Ärmeln, Bordeaux oder Schwarz.")
t("91", "Ein Trägerkleid mit Corsage aus Spitze und schmalem Rock. Der Saum verläuft schräg: Auf einer Seite endet er kurz, auf der anderen fällt er mit Volants bis zur Wade.",
  ["Oberteil aus Spitze, Rock aus Polyester", "Schmale Träger", "Schräger Saum mit Volants", "Weiss oder Schwarz, Grössen S bis L"],
  "Asymmetrisches Trägerkleid mit Spitzen-Corsage und Volants in Weiss oder Schwarz, Grössen S bis L.")
t("92", "Ein Set mit zwölf matten Konturenstiften für die Lippen, von Nude bis Beere. Du kannst damit die Kontur ziehen oder die ganze Lippe ausmalen, allein oder unter einem Lippenstift.",
  ["12 Farben in einem Set", "Matte Textur", "Insgesamt 9,6 g", "In farbiger Schachtel verpackt"],
  "Lipliner-Set mit 12 matten Farben von Nude bis Beere, für die Kontur oder die ganze Lippe.")
t("93", "Ein elektrisches Handgerät mit schmaler Spitze aus 304-Stahl, das mit Vibration Beläge auf den Zähnen löst. Es hat drei Stufen und lässt sich nach dem Gebrauch abspülen.",
  ["Drei Vibrationsstufen", "Spitze aus 304-Stahl", "Gehäuse aus Kunststoff", "Vorsichtig und ohne Druck anwenden, nicht am Zahnfleisch", "Ersetzt keinen Besuch beim Zahnarzt"],
  "Elektrischer Zahnreiniger mit schmaler Spitze aus 304-Stahl und drei Vibrationsstufen, abspülbar.")
t("94", "Häkelnadeln für tunesisches Häkeln, also für Decken und breite Stücke. Je nach Auswahl bekommst du nur lange Nadeln aus Aluminium, nur Nadeln mit Kabel oder ein Set mit Zubehör.",
  ["Aluminiumnadeln 27 cm lang", "Nadeln mit Kabel 120 cm lang", "Ausführungen mit und ohne Zubehör", "Die gewählte Ausführung bestimmt den Inhalt, siehe Bild"],
  "Tunesische Häkelnadeln aus Aluminium oder mit Kabel, einzeln oder als Set mit Zubehör, für Decken.")
t("105", "Ein breites Armband aus Leder mit geflochtenen Kanten und einer Metallplatte, auf der das ägyptische Horusauge abgebildet ist. Geschlossen wird es mit einer Schnalle.",
  ["Breites Lederband", "Metallplatte mit Horusauge", "Verstellbare Schnalle", "Antiksilber, Antikrotkupfer oder Antikbronze"],
  "Breites Lederarmband für Herren mit Metallplatte, Horusauge und Schnalle in mehreren Ausführungen.")
t("106", "Ein Kugelarmband für Herren mit einem Anhänger in Form einer Krone, eines Totenkopfs oder eines gekrönten Totenkopfs. Zwischen den Kugeln sitzen kleine Zirkonsteine.",
  ["Aus Kupfer mit Zirkon", "Drei Motive zur Auswahl", "Verstellbar von 16 bis 21 cm", "Gewicht 10 g"],
  "Herrenarmband aus Kupfer mit Zirkon und Krone oder Totenkopf, verstellbar von 16 bis 21 cm.")
t("108", "Eine weisse Schüssel aus Porzellan mit Deckel und zwei seitlichen Griffen, zum Beispiel für Suppe, Nudeln oder Reis. Sie fasst 900 ml.",
  ["Fassungsvermögen 900 ml", "Aus Porzellan", "Zwei Griffe und passender Deckel", "Für die Mikrowelle geeignet"],
  "Weisse Porzellanschüssel mit Deckel und zwei Griffen, 900 ml, mikrowellengeeignet, für Suppe und Nudeln.")
t("113", "Eine Saftpresse zum Kurbeln für Weizengras, Ingwer, Gemüse und Obst. Sie wird mit einer Schraubzwinge an der Tischkante befestigt und braucht keinen Strom.",
  ["Aus Edelstahl", "Kurbel mit Griff", "Befestigung per Schraubzwinge", "Gewicht ca. 2,3 kg"],
  "Manuelle Saftpresse aus Edelstahl mit Kurbel und Schraubzwinge für Weizengras, Ingwer, Gemüse und Obst.")
t("118", "Ein langes Kleid im Stil einer Hemdbluse mit Kragen, tiefem V-Ausschnitt und langen Ärmeln. In der Taille sitzt ein breiter Bund mit Knopf, seitlich hat der Rock Schlitze.",
  ["Polyestermischung", "Hoch sitzende Taille", "Lange Ärmel, seitliche Schlitze", "Sieben Farben, Grössen S bis XL"],
  "Langes Hemdblusenkleid mit V-Ausschnitt, breitem Bund und langen Ärmeln, sieben Farben, S bis XL.")
t("119", "Ein ärmelloser Strickpullunder mit V-Ausschnitt, den du über Hemd oder Bluse ziehst. Er ist einfarbig, fein gestrickt und sitzt locker, auch unter einem Blazer.",
  ["Strick aus Wolle", "Ärmellos mit gerippten Kanten", "Normale Dicke", "Sechs Farben, Grössen S bis 3XL"],
  "Ärmelloser Strickpullunder aus Wolle mit V-Ausschnitt, einfarbig in sechs Farben, Grössen S bis 3XL.")
t("128", "Eine Chiffonbluse mit Paisley-Muster, Stehkragen und tiefem V-Ausschnitt. Rüschen in Weinrot fassen den Ausschnitt und die Ärmelenden ein.",
  ["Aus 100 % Polyesterfaser", "Lange Ärmel mit Rüschen", "Stehkragen und V-Ausschnitt", "Grössen XS bis 3XL"],
  "Chiffon-Bluse mit Paisley-Muster, V-Ausschnitt und weinroten Rüschen, langärmlig, Grössen XS bis 3XL.")
t("129", "Ein langes, gerade fallendes Kleid mit V-Ausschnitt und Knöpfen vom Ausschnitt bis zum Rock. Die Ärmel kannst du hochkrempeln, vorne bleibt ein Schlitz offen.",
  ["Stoff aus Baumwollmischung", "Lockere Passform", "Durchgehende Knopfleiste", "Fünf Farben, Grössen S bis 2XL"],
  "Langes V-Ausschnitt-Kleid aus Baumwollmischung mit durchgehender Knopfleiste, fünf Farben, S bis 2XL.")
t("134", "Ein Kleid im Stil der 60er-Jahre mit tiefem V-Ausschnitt, schmaler Taille und weit schwingendem Rock bis zur Wade. Die Ärmel reichen bis zum Ellbogen.",
  ["Baumwolle und Polyester", "Halblange Ärmel", "Weiter Swing-Rock", "Mehrere Farben, Grössen S bis 3XL"],
  "V-Ausschnitt-Kleid im 60er-Stil mit halblangen Ärmeln und weitem Swing-Rock, Grössen S bis 3XL.")
t("136", "Ein kurzes, enges Kleid mit breiten Trägern. Der Ausschnitt ist mit Spitze eingefasst und wird vorne mit einem Band gebunden, der Rock ist gerafft und hat seitlich einen Schlitz.",
  ["Aus 100 % Polyester", "Spitze am Ausschnitt", "Schräger Saum mit Schlitz", "Sieben Farben, Grössen S bis L"],
  "Enges Minikleid mit Spitzenbesatz, breiten Trägern, Raffung und Schlitz in sieben Farben, S bis L.")
t("137", "Ein langes, ärmelloses Abendkleid aus Tüll mit V-Ausschnitt. Glitzernde Stickereien laufen vom Oberteil über die Hüfte, darunter öffnet sich der Rock in Meerjungfrau-Form.",
  ["Tüll mit Glitzerstickerei", "Ärmellos, bodenlang", "Schmal bis zum Knie, unten weit", "Zehn Farben, amerikanische Grössen 2 bis 16"],
  "Langes Abendkleid aus Tüll mit V-Ausschnitt, Glitzerstickerei und Meerjungfrau-Schnitt, zehn Farben.")
t("138", "Ein locker fallendes Kleid mit langen Ärmeln, V-Ausschnitt und kleinen Knöpfen am Ausschnitt. Der Stoff ist mit Blumen und Bordüren bedruckt, das Kleid endet über dem Knie.",
  ["Aus 100 % Polyesterfaser", "Lange Ärmel", "Print mit Blumen und Bordüre", "Orange, Weiss oder Dunkelgrau, Grössen S bis XXL"],
  "Locker fallendes Langarm-Kleid mit V-Ausschnitt, Knöpfen und Blumenprint, Grössen S bis XXL.")
t("143", "Ein weites Kleid mit V-Ausschnitt und halblangen, weiten Ärmeln. Ausschnitt, Ärmel und Saum sind mit hellen Bordüren und Blütenranken gemustert, unten läuft der Saum schräg zu.",
  ["Aus Polyester", "Lockerer Schnitt ohne betonte Taille", "Endet etwa am Knie", "Zehn Ausführungen, Grössen S bis 5XL"],
  "Locker geschnittenes Kleid mit V-Ausschnitt, halblangen Ärmeln und hellen Bordüren, Grössen S bis 5XL.")
# Zweite Titelrunde: «Bambus» bzw. «bluse» im Titel zog die Ware in fremde Kollektionen (nachhaltig-eco, Damen-Blusen)
TITEL2 = {"p19": "Herrenhemd mit Blüten- oder Blättermotiv, langärmlig", "118": "Langes Hemdkleid mit V-Ausschnitt und Taillenbund"}
# Einzelne Wörter (Grammatik aus dem alten Titelgeschlecht, einzelne falsche Angaben); im ganzen HTML, jede Fundstelle
K = {
 "41": [("<strong>Material:</strong> Leinen", "<strong>Material:</strong> Baumwoll-Mischung")],
 "105": [("<strong>Material:</strong> Metall", "<strong>Material:</strong> Leder, Metall")],
 "6": [("eine Lederarmband", "ein Lederarmband"), ("Verstellbare Stahl- oder Lederarmband", "Verstellbares Stahl- oder Lederarmband"), ("6,5 mm dicke Gehäuse", "6,5 mm dickes Gehäuse")],
 "24": [("hält das Overall", "hält der Overall"), ("Es hat lange Ärmel", "Er hat lange Ärmel")],
 "25": [("in den Grössen 66–90 Yards", "in den Grössen 66 bis 90")],
 "30": [("Ein verstellbarer Schüssel", "Eine verstellbare Schüssel")],
 "38": [("Dieses Sweater ist", "Dieser Sweater ist"), ("Es ist aus polarfleece-Material", "Er ist aus Polarfleece")],
 "39": [("unser hochgeschnittenes Jumpsuit", "unseren hochgeschnittenen Jumpsuit"), ("<strong>Muster:</strong> Unifarben", "<strong>Muster:</strong> gemustert")],
 "42": [("Diese Casual-Hoodie ist", "Dieser Casual-Hoodie ist"), ("Sie ist in verschiedenen", "Er ist in verschiedenen")],
 "45": [("Das Material besteht aus Wolle, wobei die Faserdichte nicht angegeben ist. ", "")],
 "61": [("ist aus Silber gefertigt und zeigt", "ist silberfarben und zeigt")],
 "71": [("Das Grüne Stoff-Halsband", "Das grüne Stoff-Halsband"), ("atmungsaktiven Material", "atmungsaktivem Material"), ("Es ist skalierbar und bietet eine leichte, bequeme Tragefähigkeit.", "Es ist verstellbar und leicht zu tragen."), ("Fruitgrün-Stoff", "Stoff in Apfelgrün"), ("Goldene Klinke", "Goldfarbene Schnalle")],
 "75": [("Der handgeflochtene Mantra-Armband ist ein stilvoller und bedeutsamer Schmuck. Er besteht", "Das handgeflochtene Mantra-Armband ist ein Schmuckstück mit Bedeutung. Es besteht")],
 "83": [("Der formumspielende Damen-Midi-Kleid", "Das formumspielende Damen-Midi-Kleid"), ("mit seiner schlankmachenden", "mit seiner schlanken"), ("<strong>Muster:</strong> Unifarben", "<strong>Muster:</strong> gemustert")],
 "97": [("<strong>Material:</strong> Stein", "<strong>Material:</strong> Keramik")],
 "103": [("23\u202fcm hoch und 1\u202fcm dick im Boden", "23\u202fcm hoch")],
 "114": [("Das Geldbörse besteht", "Die Geldbörse besteht"), ("Es ist in den Farben", "Sie ist in den Farben")],
 "133": [("In 13 Farben erhältlich", "In 12 Farben erhältlich"), ("Camel, Weiss", "Camel")],
}
C = "Apparel & Accessories > Clothing > "
HG = "Home & Garden > "
MM = "mm-google-shopping"
# (Kategorie, Tags weg, Tags dazu, {Google-Feld: Wert})
KAT = {
 "p2": ("", "", "sort-herren-hemden", {}), "p6": ("", "", "sort-herren-hemden", {}), "p7": ("", "", "sort-tier-geschirre", {}), "p22": ("", "", "sort-herren-hemden", {}), "p23": ("", "", "sort-herren-hemden", {}),
 "p24": ("", "", "sort-damen-kleider", {}), "p27": ("", "", "such-herren-jacken", {}), "p28": ("aa-1-13-6", "sort-herren-t-shirts", "", {}), "p45": ("", "shirt sort-herren-t-shirts", "sort-herren-hemden", {}),
 "p46": ("", "", "sort-herren-hemden", {}), "p47": ("", "", "sort-herren-pullover-strick such-herren-pullover", {}), "p48": ("", "shirt", "sort-herren-hemden", {}), "p49": ("", "", "sort-damen-kleider", {}),
 "p50": ("", "", "sort-damen-kleider sort-damen-umstandsmode", {}), "p53": ("hg-10-6-18", "werkzeug heimwerken", "haushalt", {"google_product_category": HG + "Household Supplies > Household Cleaning Supplies"}), "p56": ("", "", "sort-damen-kleider", {}),
 "58": ("aa-1-25-10", "", "", {}),
 "1": ("aa-3-3", "", "", {"google_product_category": "Apparel & Accessories > Costumes & Accessories > Costumes"}),
 "14": ("hg-11-3-3", "fitness sport", "", {"google_product_category": HG + "Kitchen & Dining > Food & Beverage Carriers > Coolers"}),
 "18": ("hg-3-57", "kueche", "kat-teppiche", {"google_product_category": HG + "Decor > Rugs"}),
 "29": ("aa-1-13-1", "sort-damen-t-shirts sort-damen-t-shirts-langarm", "sort-damen-blusen-bluse", {}), "128": ("aa-1-13-1", "sort-damen-t-shirts sort-damen-t-shirts-print", "sort-damen-blusen-bluse", {}),
 "37": ("", "sort-damen-kleider-midi", "sort-damen-kleider-mini", {}), "41": ("aa-1-13-6", "sort-herren-t-shirts", "", {}), "45": ("", "kat-kissen", "", {}),
 "46": ("ha-14-4-1", "", "", {"google_product_category": "Hardware > Tool Accessories > Drill & Screwdriver Accessories > Drill & Screwdriver Bits"}),
 "47": ("ha-14-4-1", "", "", {"google_product_category": "Hardware > Tool Accessories > Drill & Screwdriver Accessories > Drill & Screwdriver Bits"}),
 "69": ("", "", "sort-damen-kleider-samt sort-damen-kleider-midi", {}), "73": ("", "", "sort-damen-kleider-mini", {}), "75": ("", "", "", {"gender": "unisex"}), "84": ("", "Wallet herren", "", {}),
 "88": ("", "", "sort-damen-kleider", {}), "89": ("", "", "sort-damen-kleider", {}), "91": ("", "", "sort-damen-kleider", {}), "118": ("", "", "sort-damen-kleider", {}), "134": ("", "", "sort-damen-kleider", {}), "136": ("", "", "sort-damen-kleider sort-damen-kleider-mini", {}),
 "92": ("hb-3-2-6-5-3", "", "", {}), "93": ("hb-3-12", "hautpflege skincare buerste", "sort-mundpflege", {"google_product_category": "Health & Beauty > Personal Care > Oral Care"}),
 "97": ("", "aufbewahrung organizer", "", {}), "106": ("", "damen", "herren", {"gender": "male"}), "113": ("hg-11-7-29", "werkzeug heimwerken", "kueche", {"google_product_category": HG + "Kitchen & Dining > Kitchen Appliances > Juicers"}),
 "129": ("", "such-strickkleid sort-damen-kleider-strick", "", {}), "138": ("", "sort-damen-kleider-midi", "", {}),
}
