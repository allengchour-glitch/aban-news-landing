"""Berichtigungen des Prüfers, 22.12.2026: Titel (id-Endung → neuer Titel) und Verkaufstexte (Absatz, Punkte, Suchtext). Beleg: Bilder, Optionen, bisheriger Text."""
TITEL, TEXT = {}, {}


def n(k, titel, absatz=None, punkte=(), seo=""):
    TITEL[k] = titel
    if absatz:
        TEXT[k] = ("<p>" + absatz + "</p><h3>Das zeichnet es aus</h3><ul>" + "".join(f"<li>{x}</li>" for x in punkte) + "</ul>", seo)


# --- aus den 103 als «passt» gesichteten
n("8659207", "Langes Chiffon-Kleid in Orange mit Stickerei")
n("6831367", "Ring mit rosa Zirkonia in Wickelform", "Ein auffälliger Ring mit einem grossen rosa Stein. Das silberfarbene Metall legt sich in mehreren Bögen um den Finger und fasst den Stein mit schmalen Krallen ein.",
  ["Aus galvanisiertem Kupfer", "Ein grosser Stein aus rosa Zirkonia", "Mehrreihige, offene Wickelform", "Glänzende, silberfarbene Oberfläche"], "Silberfarbener Ring in Wickelform mit grossem rosa Zirkonia, aus galvanisiertem Kupfer.")
n("1812103", "Statement-Halskette mit Strasssteinen", "Eine breite, silberfarbene Halskette für festliche Anlässe. Strasssteine und fein gearbeitete Metallteile füllen den Ausschnitt. Die Bilder zeigen mehrere Ausführungen im gleichen Stil.",
  ["Aus einer Metall-Legierung", "Mit Strasssteinen besetzt", "Kurze, breite Form", "Einzeln verpackt"], "Breite, silberfarbene Halskette aus Metall-Legierung mit Strasssteinen für festliche Anlässe.")
n("9441287", "Paddelsicherungsleine aus Nylon mit Karabiner")
n("0960135", "Holzfigur Mensch mit Tier, Dekoration", "Eine schlichte Holzfigur für Regal, Schreibtisch oder Wohnzimmer. Sie zeigt einen Menschen und ein Tier, die einander zugewandt sind. Die Bilder zeigen mehrere Motive, zum Beispiel mit Hund oder Hase.",
  ["Aus natürlichem Massivholz", "Handgeschnitzt", "Helles und dunkles Holz", "Zum Aufstellen in Innenräumen"], "Holzfigur aus natürlichem Massivholz: ein Mensch und ein Tier, handgeschnitzt, zum Aufstellen in Innenräumen.")

# --- offene Meldungen aus dem Tageslauf
n("9131399", "Weihnachtsbaum-Decke aus Polyester, rund", "Eine runde Decke, die du unter den Weihnachtsbaum legst. Sie verdeckt den Baumständer und fängt Nadeln auf. Der Druck zeigt weihnachtliche Motive, je nach Auswahl in anderen Farben.",
  ["Aus Polyestergewebe", "Runde Form", "Drei Grössen: 92, 122 und 183 cm", "Neun Ausführungen, geliefert wird ein Stück"], "Runde Decke für unter den Weihnachtsbaum aus Polyester mit weihnachtlichem Druck, drei Grössen von 92 bis 183 cm.")
n("8877191", "Faltbarer Laptop-Ständer aus Aluminium", "Ein schmaler Ständer, der den Laptop schräg stellt und den Bildschirm höher bringt. Unter dem Gerät bleibt Platz, damit Luft zirkulieren kann. Zusammengefaltet nimmst du ihn leicht mit.",
  ["Aus Aluminiumlegierung", "Gefaltet 266 × 60 × 24 mm", "Faltbar und leicht zu transportieren", "Silber oder Grau, zwei Modelle"], "Faltbarer Laptop-Ständer aus Aluminiumlegierung, gefaltet 266 × 60 × 24 mm, in Silber oder Grau.")
n("9008263", "Leuchtender Gelstift in Pilzform")
n("2780551", "Schreibfeder-Set mit Siegelstempel in Geschenkbox", "Ein Set für Briefe und Karten im alten Stil. In der Box liegen eine Schreibfeder, Ersatzspitzen, Siegelwachs, ein Löffel zum Schmelzen und ein Siegelstempel, dazu ein kleines Fläschchen.",
  ["Feder 25 bis 26 cm lang, 30 g", "Box 28,5 × 20,5 × 4 cm", "Fläschchen für 15 ml, ohne Tinte geliefert", "Weiss, Schwarz, Rot, Grün oder Blau"], "Schreibfeder-Set mit Siegelwachs, Löffel und Siegelstempel in der Geschenkbox, Federn in fünf Farben, ohne Tinte.")
n("2977159", "Schaffell für Sofa, Bett oder Sessel", "Ein weisses Fell in Naturform, das du über Sofa, Bett oder Sessel legst. Die langen, weichen Haare geben eine warme Unterlage und bringen Struktur in den Raum.",
  ["Aus 100 % Schafwolle", "Unregelmässige, natürliche Form", "Sechs Grössen von 90 × 40 bis 140 × 70 cm", "Als Auflage oder kleiner Teppich"], "Weisses Schaffell in Naturform als Auflage für Sofa, Bett oder Sessel, sechs Grössen von 90 × 40 bis 140 × 70 cm.")
n("3206535", "Silikonhülle für Apple Pencil 2", "Eine weiche Hülle, die du über den Apple Pencil 2 ziehst. Der Stift bekommt weniger Kratzer ab und liegt rutschfest in der Hand. Das magnetische Laden bleibt möglich.",
  ["Aus weichem Silikon", "Passend für Apple Pencil 2", "Mit Kappe für die Spitze", "Geliefert wird die Hülle, der Stift ist nicht dabei"], "Weiche Silikonhülle mit Kappe für Apple Pencil 2, rutschfest, in sieben Farben, ohne Stift.")
n("3304839", "Gestreifte Strickdecke oder Kissen mit Quasten", "Eine gestrickte Wohndecke mit bunten Querstreifen und Fransen an den Rändern. Zur Auswahl steht auch das passende Kissen im gleichen Muster.",
  ["Aus einer Wollmischung", "Geflochtene Strickstruktur", "Decke 130 × 160 cm", "Kissen 45 × 45 cm", "Mit Quasten am Rand"], "Gestrickte Wohndecke 130 × 160 cm mit bunten Streifen und Quasten, passend dazu das Kissen 45 × 45 cm.")
n("2769031", "Gemusterter Flanell-Überwurf fürs Sofa", "Ein Überwurf aus Flanell, der Staub und Tierhaare von der Couch fernhält. Du legst ihn in einem Stück über Sitzfläche und Lehne und nimmst ihn zum Waschen einfach ab.",
  ["Aus Polyesterfaser-Mischung", "Maschinenwaschbar", "Zwölf Grössen von 180 × 130 bis 180 × 420 cm", "Beige, Hellgrau, Metallicgrau oder Orange"], "Sofa-Überwurf aus Flanell mit Muster, maschinenwaschbar, zwölf Grössen von 180 × 130 bis 180 × 420 cm.")
n("6311943", "Transparente Stiftetasche aus Mesh")
n("9893383", "Schreibwaren-Set im Geschenkbeutel, 29- oder 31-teilig")
n("4565895", "Weihnachtskissenbezug mit Winterlandschaft, 45 × 45 cm", "Ein heller Kissenbezug für die Weihnachtszeit. Das Motiv zeigt eine verschneite Landschaft mit Tannen. Die Bilder zeigen zwei Ausführungen, mit Häusern oder mit Hirschen.",
  ["Aus Polyester", "Masse 45 × 45 cm", "Für Sofa oder Bett", "Einfach zu reinigen", "Geliefert wird der Bezug"], "Heller Weihnachtskissenbezug aus Polyester mit Tannen und Winterlandschaft, 45 × 45 cm.")
n("6096647", "Kunstfell-Auflage für Stuhl oder Sessel", "Eine flauschige Auflage, die du über Stuhl oder Sessel legst. Sie reicht über Lehne und Sitzfläche und macht harte Möbel weich und warm.",
  ["Aus Polyester", "Maschinenwaschbar", "Fünf Grössen von 60 × 90 bis 60 × 130 cm", "In mehreren Farben, zum Beispiel Weiss, Rosa, Rot oder Schwarz"], "Flauschige Kunstfell-Auflage für Stuhl oder Sessel, maschinenwaschbar, fünf Grössen von 60 × 90 bis 60 × 130 cm.")
n("8193799", "Sitzkissen aus Cord mit Schaumstofffüllung", "Ein gepolstertes Kissen für Stühle in Küche und Esszimmer. Der Bezug aus Cord ist fein gerippt, Steppknöpfe halten die Füllung an ihrem Platz.",
  ["Bezug aus Cord, einfarbig", "Füllung aus Schaumstoff", "39 × 40 cm oder 43 × 45 cm", "Als 1, 2 oder 4 Stück wählbar"], "Gepolstertes Sitzkissen aus Cord mit Schaumstofffüllung, 39 × 40 oder 43 × 45 cm, als 1, 2 oder 4 Stück.")
n("6337927", "Chenille-Kissenbezug im nordischen Stil")
n("4478087", "Schutzweste für Hunde mit Stacheln")
n("4543623", "Hundeweste mit Hasenohren und Bommel", "Eine weiche Weste für Hunde mit zwei langen Hasenohren und einem weissen Bommel am Rücken. Sie wärmt auf Spaziergängen und ist schnell übergezogen. Am Hals schliesst sie mit einem Knopf.",
  ["Aus Baumwolle", "Ohne Ärmel", "Grau, Braun oder Blau", "Grössen XS bis 2XL"], "Weiche Hundeweste aus Baumwolle mit Hasenohren und weissem Bommel, Grau, Braun oder Blau, Grössen XS bis 2XL.")
n("0646407", "Digitaler Wecker im Cartoon-Design mit Licht", "Ein kleiner Wecker in abgerundeter Dreiecksform. Das Display zeigt Uhrzeit und Temperatur, oben leuchtet ein gelbes Licht mit einer kleinen Figur. An der Schlaufe trägst du ihn von Raum zu Raum.",
  ["Gehäuse aus Kunststoff", "Digitale Anzeige", "Gelbes Licht oben", "Mit Trageschlaufe"], "Digitaler Wecker im Cartoon-Design mit Anzeige von Uhrzeit und Temperatur, gelbem Licht und Trageschlaufe.")
n("1694983", "Bohrfutter-Aufsatz für 100er-Winkelschleifer", "Mit diesem Bohrfutter spannst du Bohrer in einen Winkelschleifer der Grösse 100. Du schraubst es auf die Spindel und ziehst den Bohrer mit dem Schlüssel fest.",
  ["Aus Metall", "Nur für 100er-Winkelschleifer", "Festziehen mit Schlüssel", "Nach der Montage 1 Minute im Leerlauf prüfen, ob alles fest sitzt"], "Bohrfutter aus Metall zum Aufschrauben auf 100er-Winkelschleifer, wird mit dem Schlüssel festgezogen.")
n("4152583", "Transparentes Stiftemäppchen mit viel Platz", "Ein grosses Mäppchen, bei dem du durch die durchsichtigen Seiten siehst, was drin ist. Mehrere Fächer trennen Stifte, Lineal und Kleinteile. Der Deckel klappt weit auf.",
  ["Masse 200 × 80 × 100 mm", "Für bis zu 80 Stifte", "Fünf Farben zur Auswahl", "Dazu 5 Stifte"], "Grosses, durchsichtiges Stiftemäppchen mit mehreren Fächern für bis zu 80 Stifte, 200 × 80 × 100 mm, fünf Farben.")
n("4873479", "Bleistiftspitzer mit sechs Öffnungen", "Ein handbetriebener Spitzer mit sechs Öffnungen nebeneinander. Der durchsichtige Behälter fängt die Späne beim Spitzen auf. Zur Auswahl stehen der Spitzer und die Klinge als Ersatzteil.",
  ["Gehäuse aus ABS", "Sechs Öffnungen", "Für Bleistifte, von Hand"], "Handbetriebener Bleistiftspitzer aus ABS mit sechs Öffnungen und Behälter für die Späne.")
n("0471431", "Eingabestift für Grafiktablett CTL-471", "Ein Eingabestift zum Zeichnen und Schreiben auf dem Grafiktablett. Die Liste der passenden Modelle findest du auf den Bildern. Vergleiche vor dem Kauf die Nummer auf deinem Tablett.",
  ["Aus Kunststoff", "Farbe Schwarz", "Mit Tasten am Schaft", "Ersatzstift ohne Tablett"], "Schwarzer Eingabestift als Ersatz für Grafiktabletts zum Zeichnen und Schreiben, passende Modelle siehe Bilder.")
n("0602503", "Haltungsstütze für den Schreibtisch, für Kinder", "Eine Stütze, die du an der Tischkante befestigst. Sie hält beim Schreiben und Lesen Abstand zum Heft und erinnert Kinder daran, aufrecht zu sitzen.",
  ["Aus Silikon und ABS", "Blau oder Rosa", "Zwei Modelle zur Auswahl", "Geliefert wird ein Stück"], "Stütze für die Tischkante, die Kinder beim Schreiben an aufrechtes Sitzen erinnert, Blau oder Rosa.")
n("1323399", "Griffverdickungen für Besteck und Stifte, 6 oder 9 Stück", "Weiche Schläuche, die du über dünne Griffe schiebst. Löffel, Stifte oder Zahnbürsten werden dadurch dicker und liegen sicherer in der Hand.",
  ["Aus Gummi, rutschfest", "Innen 10 mm oder 18 mm", "6 oder 9 Stück pro Packung", "Rot, Gelb und Blau gemischt"], "Weiche Griffverdickungen aus Gummi für Besteck, Stifte und Zahnbürsten, 6 oder 9 Stück, innen 10 oder 18 mm.")
n("8329991", "Abziehbare Whiteboard-Folie für die Wand", "Eine weisse Folie, die aus der Wand im Kinderzimmer eine Schreibfläche macht. Du klebst sie auf, malst mit abwischbaren Stiften darauf und ziehst sie bei Bedarf wieder ab.",
  ["Aus PP-Kunststoff", "Einfarbig weiss", "Mehrere Grössen ab 45 × 200 cm", "Geliefert wird ein Stück"], "Weisse Whiteboard-Folie für die Wand zum Beschreiben und Abwischen, wieder abziehbar, mehrere Grössen ab 45 × 200 cm.")
n("0590983", "Gel-Kissen aus TPE mit Wabenstruktur", "Ein rechteckiges Kissen aus elastischem Gel. Die offene Wabenstruktur gibt unter dem Kopf nach und lässt Luft durch.",
  ["Aus TPE-Gel", "Rechteckig, für eine Person", "39 × 26 cm oder 43 × 29 cm", "Höhe 5,1 bis 10 cm", "Blau, Rosa oder Violett", "Geliefert wird ein Kissen"], "Rechteckiges Gel-Kissen aus TPE mit offener Wabenstruktur, zwei Grössen, in Blau, Rosa oder Violett.")
n("7464711", "Externes USB-Laufwerk für Discs fürs Android-Autoradio", "Ein externes Laufwerk für Autoradios mit Android, die keinen eigenen Disc-Schacht haben. Du schliesst es per USB an, die Wiedergabe läuft über das Radio.",
  ["Für Geräte mit Android-System", "Anschluss über USB", "Farbe Schwarz", "Gehäuse aus Kunststoff"], "Externes Disc-Laufwerk mit USB-Anschluss für Autoradios mit Android, die Wiedergabe läuft über das Radio.")
n("7000199", "Digitaler Messschieber, Auflösung 0,01 mm", "Mit diesem Messschieber misst du Werkstücke aussen und innen. Das Ergebnis liest du direkt auf der digitalen Anzeige ab. Zur Aufbewahrung gibt es laut Bild ein festes Etui.",
  ["Aus rostfreiem Edelstahl", "Auflösung 0,01 mm, Abweichung bis ±0,03 mm", "Messbereich bis 150, 200 oder 300 mm", "Einsatz bei 0 bis 40 °C"], "Digitaler Messschieber aus rostfreiem Edelstahl, Auflösung 0,01 mm, Messbereich bis 150, 200 oder 300 mm.")
n("9172615", "Haftnotizen 12 × 8 cm, 150 Blatt", "Grosse, selbstklebende Notizzettel für Büro, Schule oder Küche. Sie haften an Papier, Monitor oder Whiteboard. Die Bilder zeigen sechs gedeckte Farben, von Rot bis Hellblau.",
  ["Masse 12 × 8 cm", "150 Blatt pro Packung", "Selbstklebend", "Sechs Farbvarianten"], "Grosse, selbstklebende Haftnotizen in gedeckten Farben, 12 × 8 cm, 150 Blatt pro Packung.")
n("6815495", "Gelstifte im Set, 6 oder 12 Stück", "Schlanke Stifte mit feiner Spitze für Schule und Büro. Der Schaft ist hell und halb durchsichtig, die durchsichtige Kappe sitzt fest auf der Spitze.",
  ["Schaft aus Kunststoff", "Blau, Rosa oder Schwarz", "6 oder 12 Stück", "Feine Spitze für kleine Schrift"], "Schlanke Gelstifte mit feiner Spitze für Schule und Büro, im Set mit 6 oder 12 Stück, drei Farben.")
n("0878727", "Klemmbaustein-Set Geländewagen, 17 × 8 × 8 cm", "Aus vielen kleinen Klemmbausteinen baust du einen kantigen Geländewagen. Die Anleitung zeigt die einzelnen Schritte. Die Bilder zeigen das Modell in mehreren Farben.",
  ["Steine aus Kunststoff", "Fertiges Modell 17 × 8 × 8 cm", "Mit Bauanleitung", "Zum Spielen oder fürs Regal"], "Klemmbaustein-Set für einen Geländewagen, fertig 17 × 8 × 8 cm gross, mit Bauanleitung.")
n("0977031", "Hundegeschirr im Denim-Design", "Ein weiches Geschirr in Jeans-Optik, das um Brust und Rücken liegt. Der Gurt schliesst mit einer Schnalle, an den Metallringen hängst du die Leine ein.",
  ["Aus Denim und Polyester", "Einfach zu reinigen", "Mit Sternen, Hellblau oder Dunkelblau", "Grössen S, M und L"], "Weiches Hundegeschirr in Jeans-Optik mit Schnalle und Metallringen, drei Farben, Grössen S bis L.")
n("5003911", "Kugelschreiber aus Metall mit rutschfestem Griff")
n("6642311", "Outline-Stifte mit Doppellinie, 12 oder 24 Farben", "Diese Stifte ziehen in einem Zug eine Linie mit andersfarbigem Rand. Du verzierst damit Karten, Tagebuch oder Geschenkanhänger. Vor dem ersten Gebrauch schüttelst du den Stift und drückst die Spitze an.",
  ["12 oder 24 Farben im Set", "Runde Spitze", "Stiftmass 12 × 10 × 120 mm", "In Plastik verpackt"], "Outline-Stifte mit Linie und andersfarbigem Rand für Karten und Tagebuch, Set mit 12 oder 24 Farben.")
n("8936071", "Thermo-Etiketten auf Rolle, mehrere Formate", "Weisse Etiketten auf der Rolle für Thermodrucker. Du druckst damit Preise, Barcodes oder Beschriftungen für Lager, Laden und Haushalt. Format und Stückzahl je Rolle siehst du am Bild zu deiner Auswahl.",
  ["Für den Druck ohne Tinte", "Reissfest beschichtet", "Mit Schutzfilm, der Abrieb mindert", "Zwölf Ausführungen zur Auswahl"], "Weisse Thermo-Etiketten auf der Rolle für Preise und Barcodes, reissfest, zwölf Ausführungen in mehreren Formaten.")
n("0279559", "Schlüsselanhänger aus Metall in Auto-Form", "Ein kleines Sportwagen-Modell als Anhänger für den Schlüsselbund. Es hängt an einem festen Ring, je nach Auswahl gibt es dazu eine farbige Schlaufe.",
  ["Aus Zinklegierung", "Form eines Sportwagens", "Acht Ausführungen, drei davon mit Schlaufe", "Geliefert wird ein Stück"], "Schlüsselanhänger aus Zinklegierung in Form eines Sportwagens, acht Ausführungen, teils mit farbiger Schlaufe.")
n("5686279", "Retro-Rucksack aus Kunstleder in Braun", "Eine weiche Tasche in Braun, die du auf dem Rücken oder über der Schulter trägst. Das Kunstleder hat eine gewachste, leicht unregelmässige Oberfläche im Retro-Stil.",
  ["Aus PU-Kunstleder", "Innenfutter aus Polyester", "Reissverschluss", "Hohe, eckige Form"], "Brauner Rucksack im Retro-Stil aus PU-Kunstleder mit Reissverschluss, auch als Schultertasche tragbar.")
n("5882887", "Stiftetui aus Canvas mit viel Platz")
n("8045575", "Mechanisches Zahlenpad mit Bluetooth")
n("7214855", "Armband für Apple Watch, 38 bis 45 mm")
n("9737991", "Hundehalsband mit Ziersteinen für kleine Hunde", "Ein schmales Halsband in zartem Farbverlauf, besetzt mit Ziersteinen und Metallnieten. Du schliesst es mit einer Schnalle. Je nach Auswahl hängt ein glitzerndes Herz daran.",
  ["Aus Kunststoff", "1,8 cm breit", "XS 26 cm, S 30 cm, M 34 cm, L 37,5 cm lang", "Ohne Anhänger oder mit Herz in Weiss oder Rosa"], "Schmales Hundehalsband mit Ziersteinen und Schnalle, wahlweise mit Herzanhänger, Grössen XS bis L.")
n("6127751", "Nackenstützkissen mit Baumwollbezug")
n("2669831", "Malset für Kinder mit 50 Malvorlagen")
n("2627719", "Dekokissen oder Bezug mit grafischem Muster", "Ein Kissen für Sofa oder Bett mit glänzend gewebtem Muster. Je nach Auswahl zeigt es Fächer, Wellen oder feine Linien. Du wählst nur den Bezug oder das Kissen mit Füllung.",
  ["Bezug aus Mischgewebe", "Füllung aus PP-Baumwolle", "Eckig, in mehreren Grössen", "Drei Muster zur Auswahl"], "Dekokissen mit glänzend gewebtem, grafischem Muster, als Bezug oder mit Füllung, drei Muster und mehrere Grössen.")
n("2693255", "Füllfederhalter aus Metall mit Relief", "Ein schwerer Füllfederhalter mit rundum geprägtem Relief. Die Kappe endet in einem Tierkopf mit grünen Augen. Ein Schreibgerät für Briefe, Unterschriften oder die Sammlung.",
  ["Gehäuse aus Metall", "Fühlbares Relief", "Gold oder Antiksilber", "Geliefert wird ein Stück"], "Füllfederhalter aus Metall mit Relief und Tierkopf an der Kappe, in Gold oder Antiksilber.")
n("2758791", "Ärmelloses langes Kleid aus Organza mit Blumendruck")
n("5303175", "Langes weisses Strandkleid aus Baumwolle", "Ein luftiges, bodenlanges Strandkleid in Weiss. Es ist vorne offen und wird in der Taille gebunden, ein durchbrochenes Band betont die Mitte. Du trägst es über Bikini oder Badeanzug.",
  ["Aus 100 % Baumwolle", "Halblange, weite Ärmel", "V-Ausschnitt und Bindeband", "Grössen S bis 3XL"], "Luftiges, langes Strandkleid aus Baumwolle in Weiss, vorne offen und in der Taille gebunden, Grössen S bis 3XL.")
n("6187911", "Schulterfreies Spitzenkleid in Weiss oder Schwarz")
n("0451719", "Langer Cardigan oder langes Kleid, langärmlig", "Ein bodenlanger, offener Cardigan mit Bindegürtel und langen Ärmeln. Zur Auswahl steht auch das schlichte lange Kleid zum Darunterziehen. In der Farbauswahl bedeutet «Cardigan» den Mantel und «Dress» das Kleid.",
  ["Aus Polyester, einfarbig", "Lockerer Schnitt", "Cardigan mit Bindegürtel", "Sechs Farben"], "Bodenlanger, offener Cardigan mit Bindegürtel oder passendes langes Kleid, einfarbig in sechs Farben.")
n("1926279", "Trägerloses langes Kleid mit Plissee")
n("6999559", "Langer Spitzen-Überwurf für Damen mit Stickerei")
n("8932871", "Kurzes rückenfreies Kleid mit Schleife", "Ein kurzes Kleid mit breiten Trägern und eckigem Ausschnitt. Der Rücken ist offen, eine grosse Schleife sitzt in der Taille. Der Rock ist weit ausgestellt und schwingt beim Gehen mit.",
  ["Aus Polyester", "Ohne Ärmel", "Weiss oder Pink", "Grössen S bis L"], "Kurzes, rückenfreies Kleid mit eckigem Ausschnitt, Schleife in der Taille und weitem Rock, Weiss oder Pink.")
n("9195015", "Wasserdichte Reisetasche mit 30, 60 oder 90 L")
n("2832263", "Duschvorhang aus Polyester mit Motivdruck")
n("9420807", "Kissen oder Bezug im Boho-Muster mit Quasten", "Ein Kissen fürs Sofa mit getuftetem Rautenmuster in Weinrot, Senfgelb und Dunkelblau. An den Ecken hängen Quasten. Du wählst nur den Bezug (Without Core) oder das Kissen mit Füllung (Cored).",
  ["45 × 45 cm oder 30 × 50 cm", "Füllung aus PP-Baumwolle", "Quasten an den Ecken", "Boho-Stil"], "Kissen im Boho-Stil mit Rautenmuster und Quasten, 45 × 45 oder 30 × 50 cm, als Bezug oder mit Füllung.")
n("5712263", "Ausziehbares Kosmetikregal, 1 oder 2 Stück", "Ein durchsichtiges Regal mit zwei Etagen für Bad oder Schminktisch. Das untere Fach ziehst du heraus und kommst so auch an die hinteren Fläschchen. Oben stehen kleine Dosen und Tiegel.",
  ["Aus PET", "Zwei Etagen", "Unteres Fach ausziehbar", "1 oder 2 Stück wählbar"], "Durchsichtiges Kosmetikregal mit zwei Etagen und ausziehbarem Fach für Bad oder Schminktisch, 1 oder 2 Stück.")
n("9343751", "Laptoptasche aus Rindsleder, 13,3 bis 15 Zoll", "Eine flache Hülle im Stil eines Briefumschlags. Der Laptop liegt unterwegs weich eingepackt, vorne hat sie ein zusätzliches Fach. Die Klappe hält mit Knopf und Band.",
  ["Aus zweilagigem Rindsspaltleder", "Für 13,3, 14 oder 15 Zoll", "Grün, Blau oder Schwarz", "Mit Vorderfach"], "Flache Laptoptasche aus Rindsspaltleder im Umschlag-Stil mit Vorderfach, für 13,3, 14 oder 15 Zoll.")
n("0833799", "Notfalltaschen-Set fürs Auto, 5-teilig", "Ein Taschen-Set, das Verbandsmaterial und Kleinteile im Auto ordnet. Die grosse Rückenplatte hängst du an den Vordersitz, die Taschen befestigst du daran.",
  ["Aus Oxford-Gewebe", "Passt an die meisten Autositze", "Set mit 5 Teilen", "Geliefert werden die Taschen"], "Taschen-Set aus Oxford-Gewebe für den Autositz, ordnet Verbandsmaterial und Kleinteile, 5-teilig.")
n("8501511", "Tragbarer Mixer mit Edelstahlgehäuse")
n("0683015", "Kurzes Kleid mit langen Ärmeln und Schlitz", "Ein kurzes, enges Kleid mit schmalen Trägern im Nacken und langen Ärmeln. Der Rock ist gerafft und seitlich geschlitzt, die Ärmel laufen weit aus.",
  ["95 % Polyamid, 5 % Elastan", "Leicht drapierter Ausschnitt", "Fünf Farben", "Grössen XS bis XL"], "Kurzes, enges Kleid mit langen Ärmeln, Raffung und seitlichem Schlitz, fünf Farben, Grössen XS bis XL.")
n("2780167", "Schulterfreies Minikleid mit langen Ärmeln", "Ein kurzes, enges Kleid mit freien Schultern und langen Ärmeln. Am Saum sitzt seitlich ein kleiner Reissverschluss. Der Stoff ist stark dehnbar.",
  ["Schwarz oder Weiss", "Grössen S, M und L (USA)", "S 89 cm, M 90 cm, L 91 cm lang", "Ärmel 46 bis 48 cm"], "Kurzes, enges und schulterfreies Kleid mit langen Ärmeln, stark dehnbar, Schwarz oder Weiss, Grössen S bis L.")
n("8742151", "Kurzes Bodycon-Kleid mit hohem Kragen")
# einzelne Wörter: (id, [(alt, neu)])
WORT = {
 "8659207": [], "9441287": [],
 "9008263": [("Silikon‑Gel", "Silikon")],
 "9893383": [],
 "6337927": [("Das Muster ist ein klassisches Herringbone in einer einfarbigen Variante.", "Der Bezug ist einfarbig und am Rand abgesetzt.")],
 "4478087": [("Die verfügbare Grösse ist M.", "Die Grössen reichen von XS bis M.")],
 "5882887": [("Die Farbe ist A1 White Dots.", "Zur Wahl stehen zwölf Modelle, das Motiv siehst du am Bild.")],
 "8045575": [("ist in mehreren Farben erhältlich", "ist mit roten, braunen oder grünen Schaltern erhältlich")],
 "6127751": [("Das Kissen ist in der Farbe blau erhältlich", "Das Kissen ist in Blau oder Schwarz erhältlich"), ("Lieferumfang: 1 Kissen.", "Du wählst 1, 2 oder 3 Stück.")],
 "2669831": [("Das Zeichenbrett eignet sich", "Das Set eignet sich")],
 "2758791": [("Die blaue Oberfläche zeigt", "Der Stoff zeigt"), ("Blauer Farbton mit mittlerer Taille", "Blau, Rot oder Gelb, mittlere Taille")],
 "6187911": [("off‑shoulder Schnitt", "schulterfreiem Schnitt")],
 "1926279": [("dieses blaue Kleid", "dieses Kleid"), ("Farbe Blau", "Blau oder Weiss")],
 "9195015": [("Das Modell fasst 30 Liter Volumen für deine Ausrüstung.", "Es gibt sie mit 30, 60 oder 90 Litern Volumen."), ("Fassungsvermögen von 30 Litern", "Fassungsvermögen von 30, 60 oder 90 Litern")],
 "2832263": [("und trägt ein Sternenhimmel-Muster mit Mandala-Motiv", "und zeigt je nach Auswahl Mandala, Dinosaurier oder Hirsch"), ("Mit den Massen von 180 × 180 cm deckt er den Duschbereich grossflächig ab.", "Es gibt ihn in 150 × 180, 180 × 180 und 180 × 200 cm."), ("Breite 180 cm, Höhe 180 cm", "Drei Grössen"), ("Dunkles Sternenhimmel-Design mit Mandala-Druck", "Drei Motive zur Auswahl")],
 "8501511": [("Edelstahlgehäuse in Rosa", "Edelstahlgehäuse, Rot oder Rosa")],
 "8742151": [("Klassisches Schwarz", "Schwarz oder Marineblau")],
 "7382663": [("Ausgeführt als eng anliegendes Hüftkleid", "Eng anliegender Schnitt")],
}
FEHLALARM = {"9696135": "Titel vollständig", "6947719": "142 mm ist die Länge, Optionen sind Minen", "9781255": "Optionen sind Einlagen, keine Farben", "4916103": "Titel nennt die ganze Spanne", "2608647": "Bild 1 zeigt den Luftreiniger, Bild 2 das Zubehör"}
OFFEN = {"9459079": "Heizung auf keinem Bild, im Text aber beschrieben: nur das CJ-Datenblatt klärt es"}
BELEG = {"3206535": "Bild und Text: Apple Pencil 2"}
# Kategorie-Kennung, Google-Kategoriefeld, Tags weg, Tags dazu — nur wo die alte Warenart falsch war
_B = "buero homeoffice schreibwaren schule"
KAT = {
 "5303175": ("aa-1-4", "Apparel & Accessories > Clothing > Dresses", "kategorie-rock rock", "kategorie-kleid"),
 "2780167": ("aa-1-4", "Apparel & Accessories > Clothing > Dresses", "kategorie-rock rock", "kategorie-kleid"),
 "2977159": ("hg-3-57", "Home & Garden > Decor > Rugs", "kat-kissen", ""),
 "6096647": ("", "", "kat-kissen", ""),
 "0646407": ("hg-3-17-1", "Home & Garden > Decor > Clocks > Alarm Clocks", _B, "wohnen"),
 "1694983": ("ha-14-4-4", "Hardware > Tool Accessories > Drill & Screwdriver Accessories", _B, "werkzeug heimwerken"),
 "7000199": ("ha-15-36-5", "Hardware > Tools > Measuring Tools & Sensors", _B, "werkzeug heimwerken"),
 "7464711": ("", "Vehicles & Parts > Vehicle Parts & Accessories", _B, ""),
 "0279559": ("aa-4-1", "Apparel & Accessories > Handbag & Wallet Accessories > Keychains", _B + " anhaenger", ""),
 "7214855": ("aa-6-10-1", "Apparel & Accessories > Jewelry > Watch Accessories > Watch Bands", _B + " armband", ""),
 "0878727": ("tg-5-7-12", "Toys & Games > Toys > Building Toys > Interlocking Blocks", "", ""),
 "0977031": ("ap-2-17-4", "Animals & Pet Supplies > Pet Supplies > Pet Collars & Harnesses", "", ""),
 "2693255": ("os-11-11-7-3-3", "", "", ""),
 "8877191": ("el-7-8-3-4", "Electronics > Electronics Accessories > Computer Accessories", "schreibwaren", ""),
 "7415431": ("", "Home & Garden > Decor", "kueche", ""),
 "0960135": ("", "", "kueche", ""),
}

# --- Runde 2: Meldungen des Probelaufs 11:50 UTC und Fehler aus 48 zufälligen «ok»-Produkten
n("4306823", "Kurzes Tunikakleid in Weiss mit weiten Ärmeln", "Ein kurzes, luftiges Tunikakleid in Weiss für Strand und Sommertage. Es hat weite, halblange Ärmel, einen V-Ausschnitt und durchbrochene Zierbänder. Vorne schliesst es mit Knöpfen.",
  ["Aus Rayon-Jacquard", "Knopfleiste vorne", "Weite Ärmel", "Einheitsgrösse, etwa 200 g leicht"], "Kurzes, luftiges Tunikakleid in Weiss mit Knopfleiste, weiten Ärmeln und Zierbändern, Einheitsgrösse.")
n("3801991", "Mauspad XL aus Stoff, 70 × 30 oder 90 × 30 cm", "Eine grosse Unterlage, auf der Tastatur und Maus nebeneinander Platz haben. Die Oberseite ist aus weichem Stoff mit feinem Muster, der Rand ist umnäht.",
  ["700 × 300 mm oder 900 × 300 mm", "3 mm dick", "Rutschfest, zusammenrollbar", "Einseitig bedruckt"], "Grosses Mauspad aus weichem Stoff für Tastatur und Maus, 3 mm dick, 700 × 300 oder 900 × 300 mm.")
n("3998599", "Schreiblernhefte für Kinder mit Rillen und Stift", "Übungshefte, in denen Kinder Buchstaben, Zahlen und Formen nachfahren. Vertiefte Rillen führen den Stift über die Linie. Die Hefte sind auf Englisch und mit Spirale gebunden.",
  ["Vertiefte Rillen zum Nachfahren", "Dazu ein Stift", "10 Ersatzminen", "Motive für das Vorschulalter"], "Englische Übungshefte für Kinder mit vertieften Rillen zum Nachfahren von Buchstaben und Zahlen, mit Stift und 10 Minen.")
n("5330567", "Magnetische Messerleiste aus Bambus", "Eine Leiste aus Bambus für die Küchenwand, an der Messer und Schere griffbereit hängen. Der Magnet sitzt verdeckt im Holz, die Klingen berühren nur Bambus. Die gezeigten Messer sind nicht dabei.",
  ["Aus Bambus mit sichtbarer Maserung", "Oberfläche lackiert", "Abriebfest", "Für die Wand"], "Magnetische Messerleiste aus Bambus für die Küchenwand, lackiert, ohne Messer geliefert.")
n("7028743", "3D-Mauspad mit Hunde-Motiv und Handauflage")
n("7290887", "Schmale Umhängetasche aus Rindsleder für Herren", "Eine schmale Ledertasche, die du quer über Brust oder Rücken trägst. Der Reissverschluss läuft über die ganze Breite, innen ist Platz für Handy, Portemonnaie und ein kleines Tablet.",
  ["Aus Rindsleder", "Futter aus Polyester und Baumwolle", "36 × 17 × 10 cm", "Fach für Geräte bis 8 Zoll"], "Schmale Umhängetasche für Herren aus Rindsleder mit Reissverschluss, 36 × 17 × 10 cm, Fach für Geräte bis 8 Zoll.")
n("7684103", "Rundes Dekokissen in Ballform, 25 cm")
n("9906567", "Brusttasche aus Polyester mit Schultergurt")
n("0791303", "Kleine gesteppte Tasche mit Reissverschluss", "Eine kleine, quadratische Tasche aus gestepptem Stoff. Sie ordnet Kosmetik, Hygieneartikel, Kabel oder Kleingeld in der Handtasche und schliesst mit einem Reissverschluss.",
  ["Aussen Textilgewebe, innen Polyester", "Gesteppte Oberfläche", "Weiss, Rosa, Mint oder mit Hasenmotiv", "Nur etwa 50 g schwer"], "Kleine, gesteppte Tasche mit Reissverschluss für Kosmetik und Kleinteile, Weiss, Rosa, Mint oder mit Hasenmotiv.")
n("7562759", "Vase aus Naturmarmor, 27 cm hoch")
n("6095495", "Clutch mit Strasssteinen und Kette", "Eine kleine Abendtasche mit gesteppter Oberfläche. Auf der Klappe sitzen dicht an dicht glitzernde Strasssteine, getragen wird sie an der Kette oder in der Hand.",
  ["Aus PU-Kunstleder", "Mit Strasssteinen besetzt", "Schwarz, Silber oder Gold", "Drei Grössen"], "Kleine Abendtasche aus Kunstleder mit Strasssteinen auf der Klappe und Kette, Schwarz, Silber oder Gold.")
n("6685319", "Grosse Schultertasche für Damen aus Kunstleder", "Eine geräumige Shopper-Tasche für Büro und Einkauf. Die zwei Henkel sind lang genug für die Schulter, oben schliesst ein Reissverschluss. Innen gibt es Fächer für Handy und Ausweise.",
  ["Aussen PU mit feiner Prägung", "Futter aus Polyester", "Zwei Henkel mit Schnallen", "Reissverschlussfach innen"], "Geräumige Schultertasche für Damen aus Kunstleder mit zwei Henkeln, Reissverschluss und Innenfächern.")
n("0945159", "Besteck-Set aus Edelstahl, goldfarben")
n("2485255", "Langes Neckholder-Kleid mit Palmenprint", "Ein langes Sommerkleid mit grossem Blätterdruck. Es wird im Nacken gebunden, der Ausschnitt ist tief und in der Mitte offen. Der weite Rock ist vorne geschlitzt.",
  ["Ohne Ärmel, Neckholder", "Weiter, schwingender Rock", "Länge 119 bis 122 cm", "Taille 64 bis 78 cm", "Grössen S bis XL"], "Langes Sommerkleid mit Palmenprint, im Nacken gebunden, weiter Rock mit Schlitz, Grössen S bis XL.")
n("6022407", "Kurzes Tweed-Trägerkleid oder weisse Schleifenbluse")
n("7791879", "Kurzes Sommerkleid mit gebundenen Trägern")
n("9129607", "Isolierflasche aus Edelstahl, 600 bis 1500 ml", "Eine Trinkflasche mit doppelter, vakuumisolierter Wand für unterwegs. Der Schraubdeckel hat eine Schlaufe zum Tragen, die breite Öffnung lässt sich gut reinigen.",
  ["Aus 304-Edelstahl, lackiert", "Dichtung aus Silikon", "600, 800, 1100 oder 1500 ml", "1100 ml: 8,7 × 27,8 cm"], "Vakuumisolierte Trinkflasche aus Edelstahl mit Trageschlaufe, 600, 800, 1100 oder 1500 ml, vier Farben.")
n("0669703", "Gestrickter Poncho mit flauschigem Rand und Bommeln")
n("1423367", "Poncho-Umhang mit Fransen und Ethno-Muster", "Ein weiter, vorne offener Umhang für kühle Tage. Das eingewebte geometrische Muster läuft über den ganzen Rücken, unten schliessen Fransen ab. Du legst ihn locker über Pullover oder Mantel.",
  ["Aus Kaschmir-Imitat", "Offene Form ohne Knöpfe", "Fransen am Saum", "Etwa 300 g schwer"], "Weiter, offener Poncho-Umhang aus Kaschmir-Imitat mit geometrischem Muster und Fransen.")
n("8485767", "Portemonnaie aus Rindsleder mit Prägung", "Ein langes Portemonnaie mit umlaufendem Reissverschluss und geprägtem Muster. Mit der Schlaufe trägst du es am Handgelenk. Innen haben Karten, Münzen und Noten ihren eigenen Platz.",
  ["Aus echtem Rindsleder", "19,5 × 10 × 2,5 cm", "Münzfach und Kartenfächer", "Sechs Farben"], "Langes Portemonnaie aus Rindsleder mit Prägung, Reissverschluss und Handschlaufe, 19,5 × 10 × 2,5 cm.")
n("7628551", "Handfächer aus Bambus mit Stickerei, 7 Zoll", "Ein klappbarer Handfächer für heisse Tage. Auf dem zarten Stoff sitzt ein gesticktes Motiv, die Stäbe sind aus Bambus und durchbrochen gearbeitet. Unten hängt eine Quaste.",
  ["Gestell aus Bambus", "7 Zoll, rund 18 cm", "Von Hand gefertigt", "Sechs Motive zur Auswahl"], "Klappbarer Handfächer aus Bambus mit gesticktem Motiv und Quaste, 7 Zoll, sechs Motive.")
n("9256967", "Kleine Reisetasche, 24 × 14,5 × 11 cm")
n("7061511", "Gepunkteter Sofaüberzug aus Samt, rutschfest")
n("8058375", "Stifterolle aus Canvas, 29 × 19,5 cm", "Ein weiches Etui zum Aufrollen. Stifte und Pinsel steckst du nebeneinander hinein, rollst alles zusammen und bindest es mit dem Band zu. In der Schultasche braucht es wenig Platz.",
  ["Aus Canvas", "Ausgerollt 19,5 × 29 cm", "Mit Band zum Zubinden", "Etwa 50 g leicht"], "Stifterolle aus Canvas zum Aufrollen und Zubinden, ausgerollt 19,5 × 29 cm, für Stifte und Pinsel.")
n("8831879", "Flanelldecke mit Druckmotiv, bis 150 × 200 cm")
n("0877703", "Kurzes graues Neckholder-Kleid mit Cut-out")
n("1290631", "Hundegeschirr aus Oxford-Gewebe mit Griff")
n("6216967", "Stiftetui mit 3D-Motiv und grossem Fach")
n("8897543", "Brusttasche für Herren mit verstellbarem Gurt")
WORT.update({
 "7028743": [("das ergonomische Mauspad mit Corgi-Design", "das ergonomische Mauspad mit Hunde-Motiv")],
 "6022407": [("Mit schmalen Trägern gefertigt", "Kleid in Tweed-Optik, Schleifenbluse einzeln wählbar")],
 "7791879": [("und reicht bis zur mittleren Beinlänge", "und endet über dem Knie"), ("Mittlere Rocklänge", "Kurzer, weiter Rock")],
 "0669703": [("dieses gestrickte Accessoire deinen Halsbereich", "dieser gestrickte Poncho Schultern und Rücken"), ("integrierten Pelzkragen", "flauschigen Rand"), ("Mit Pelzkragen gefertigt", "Mit flauschigem Rand")],
 "9256967": [("Das Modell ist in einer grossen Ausführung gehalten.", "Damit passt sie als Kulturtasche oder für Kleinteile in den Koffer.")],
 "7061511": [("Polka-Dot-Velvet-Sitzkissenbezug aus weichem Baumwollvelvet.", "Gepunkteter Sofaüberzug aus weichem Baumwollsamt.")],
 "0877703": [("Halter‑Ausschnitt betont die Schultern", "Im Nacken gekreuzte Träger")],
 "1290631": [("Das Gurtband besteht", "Das Geschirr besteht"), ("Das Produkt wird als einzelnes Gurtband geliefert.", "Geliefert wird ein Geschirr.")],
 "8897543": [("Das Aussenmaterial ist Derm.", "")],
})
FEHLALARM2 = {"9372295": "ausgestanzte Blumen sind zu sehen", "7321607": "Lautsprecher in Baseball-Form", "1986183": "endet am Knie, «kurz» vertretbar"}
KAT.update({
 "2485255": ("aa-1-4", "Apparel & Accessories > Clothing > Dresses", "kategorie-rock rock", "kategorie-kleid"),
 "4306823": ("aa-1-4", "Apparel & Accessories > Clothing > Dresses", "", "kategorie-kleid"),
})

# --- Runde 3: Fehlübersetzungen im Bestand seit 14.12. (Wortliste UNSINN, alle Bilder angesehen)
n("4182407", "Cordhemd-Jacke für Herren mit Brusttaschen")
n("9880455", "Hemdjacke aus Cord für Herren, langärmlig")
n("0567815", "Flauschiger Sofaüberwurf mit Wellenmuster", "Ein weicher Überwurf für Sofa oder Sofaecke mit plastischem Wellenmuster. Du legst ihn über Sitz und Lehne, die Unterseite ist rutschfest.",
  ["Aus Baumwoll-Fleece", "Grösse 180 × 90 cm", "Unterseite rutschfest", "Von Hand waschbar", "Die Bilder zeigen Beige, Kaffeebraun und Dunkelgrau"], "Weicher Sofaüberwurf aus Baumwoll-Fleece mit Wellenmuster und rutschfester Unterseite, 180 × 90 cm.")
n("1976839", "Samtiger Kissenbezug mit Golddruck, 45 × 45 cm")
n("3269255", "Hundehalsband aus Samt mit Leine und Schleife")
n("5520519", "Mädchen-Set: Langarmshirt und Cordrock")
n("6143111", "Silberne Bauchtasche, 46 × 17,5 × 6,5 cm", "Eine silberfarbene Bauchtasche, die du um die Hüfte oder quer über der Brust trägst. Vorne sitzt ein zweites Fach mit Reissverschluss, der Gurt lässt sich verstellen.",
  ["Aus 100 % Polyesterfaser", "46 × 17,5 × 6,5 cm", "Verstellbarer Gurt mit Schnalle", "Zusätzliches Vorderfach", "Geliefert wird ein Stück"], "Silberfarbene Bauchtasche aus Polyester mit Vorderfach und verstellbarem Gurt, 46 × 17,5 × 6,5 cm.")
n("1950343", "Gepunkteter Strickpullover für Hunde und Katzen")
n("2423175", "Kopfkissen mit Polyesterfüllung, gesteppt")
n("5709447", "Langes rückenfreies Trägerkleid für Damen", "Ein langes, schmales Trägerkleid mit weich fallendem Ausschnitt. Der Rücken ist tief ausgeschnitten, dünne Bänder werden dort gebunden.",
  ["Aus Polyester", "Schmale Träger zum Binden", "Offener Rücken", "Zwölf Farben", "Grössen S bis XL, asiatische Grössen fallen kleiner aus"], "Langes, schmales Trägerkleid mit offenem Rücken und Bindebändern, zwölf Farben, Grössen S bis XL.")
n("2404103", "Bauchtasche für Herren aus Rindsleder")
n("2104711", "Gepunkteter Baby-Overall mit langen Ärmeln", "Ein weicher Einteiler für Babys mit schwarzen Punkten auf hellem Stoff. Vorne schliesst er mit Knöpfen, im Schritt mit Druckknöpfen. Bündchen halten Ärmel und Beine an ihrem Platz.",
  ["95 % Baumwolle", "Lange Ärmel", "Druckknöpfe im Schritt", "Grössen 66, 73, 80 und 90 cm"], "Weicher Baby-Overall mit Punkten aus 95 % Baumwolle, lange Ärmel, Druckknöpfe im Schritt, Grössen 66 bis 90 cm.")
