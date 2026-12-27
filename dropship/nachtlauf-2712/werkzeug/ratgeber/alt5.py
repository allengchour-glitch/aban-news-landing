# Fuenf alte Texte neu: nannten Artikel und Preise, die es nicht (mehr) gibt. python3 alt5.py -> alt5.json (textlive) + alt5_meta.json (artmetaset)
import json,html
Q={(q['art'],q['handle']):q for q in json.load(open('arttexte.json'))}
live={(o['art'],o['h']):o['neu'] for o in json.load(open('texthand.json'))}
L=lambda h,t:f'<a href="/collections/{h}">{t}</a>'
def faq(F):
    j={"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in F]}
    return '\n<!-- lx-faq -->\n<h2>Häufige Fragen</h2>'+''.join(f'<h3>{html.escape(q,quote=False)}</h3><p>{html.escape(a,quote=False)}</p>' for q,a in F)+'<script type="application/ld+json">'+json.dumps(j,ensure_ascii=False)+'</script>\n<!-- /lx-faq -->'
def block(t):
    i=t.find('<!-- lx-produkte -->');e=t.find('<!-- /lx-produkte -->');return t[i:e+len('<!-- /lx-produkte -->')] if i>=0 else ''
T={}
T['article','wellness-routine-100-chf']=('Wellness-Routine für zuhause: in vier Schritten zum kleinen Spa','Wellness-Routine für zuhause in vier Schritten | LuxeStyle','Morgens zwei Minuten fürs Gesicht, abends Licht und Duft: So baust du dir eine Wellness-Routine, die du auch nach einem langen Tag schaffst.',
'Für einen ruhigen Abend brauchst du keinen Spa-Eintritt. Vier kleine Schritte und ein, zwei Dinge, die du gern benutzt, reichen.',
f'''<p>Für einen ruhigen Abend brauchst du keinen Spa-Eintritt. Eine halbe Stunde, warmes Wasser und ein, zwei Dinge, die du gern benutzt, reichen. So baust du dir eine Routine, die du auch nach einem langen Tag noch schaffst.</p>
<h2>Morgens: zwei Minuten fürs Gesicht</h2>
<p>Wasch das Gesicht mit lauwarmem Wasser und trag deine Creme auf. Danach rollst du mit einem gekühlten {L('gua-sha-gesichtsroller','Gesichtsroller')} von der Mitte nach aussen, ohne Druck. Das fühlt sich frisch an und macht wach. Eine Behandlung ersetzt es nicht.</p>
<h2>Tagsüber: kurze Pausen für den Nacken</h2>
<p>Steh zweimal am Tag auf, kreise die Schultern und leg einen {L('faszienrollen-massagebaelle','Massageball')} zwischen Rücken und Wand. Zwei Minuten langsam rollen genügen. Schmerzen, die bleiben, gehören in ärztliche Hände.</p>
<h2>Abends: Licht runter, Duft an</h2>
<p>Schalte das Deckenlicht aus und nimm eine {L('nachtlichter-ambiente','kleine Lampe mit warmem Licht')}. Ein {L('aroma-diffuser-duftlampen','Aroma-Diffuser')} verteilt den Duft im Raum, zwei bis drei Tropfen Öl reichen am Anfang. Mit kleinen Kindern, Katzen oder Vögeln im Haushalt lass ätherische Öle besser weg.</p>
<h2>Vor dem Schlafen: warm und dunkel</h2>
<p>Ein warmes Fussbad, danach dicke Socken. Das Handy bleibt in einem anderen Zimmer. Eine {L('schlafmasken-nackenkissen','Schlafmaske')} hilft, wenn die Strassenlampe ins Zimmer scheint.</p>
<h2>Womit du anfängst</h2>
<ul><li><strong>Zuerst:</strong> ein Licht oder ein Duft, den du magst.</li><li><strong>Später:</strong> eine Rolle oder ein Ball für Rücken und Waden.</li><li><strong>Nie nötig:</strong> alles auf einmal.</li></ul>
<p>Kauf ein einziges Stück und benutz es zwei Wochen lang. Erst dann lohnt sich das nächste.</p>
<h2>So bleibst du dran</h2>
<p>Häng die neue Gewohnheit an etwas, das du sowieso tust, zum Beispiel ans Zähneputzen. Fünf Minuten jeden Tag bringen mehr als eine Stunde am Sonntag, die dann doch ausfällt.</p>
''',[('Wie viel Zeit braucht eine Wellness-Routine?','Fünf bis dreissig Minuten. Fang mit fünf an und verlängere, wenn es dir guttut.'),('Welches Produkt lohnt sich zuerst?','Das, was du am ehesten jeden Abend benutzt. Für viele ist das ein warmes Licht oder ein Duft, für andere ein Massageball.'),('Wie reinige ich einen Aroma-Diffuser?','Leer ihn nach jedem Gebrauch und wisch den Tank mit einem weichen Tuch trocken. Etwa alle zwei Wochen gibst du einen Schuss Essig ins Wasser und spülst danach gründlich. Beachte die Anleitung deines Geräts.')])
T['article','geschenke-die-eindruck-machen']=('Geschenke, die Eindruck machen, ohne dass du ein Vermögen ausgibst','Geschenke, die Eindruck machen: 7 Ideen bis CHF 30','Sieben Geschenkideen bis etwa CHF 30 für Freundin, Teenager, Kollege oder Paar, und warum eine handgeschriebene Karte mehr zählt als der Preis.',
'Die besten Geschenke sind selten die teuersten. In Erinnerung bleiben die, bei denen jemand nachgedacht hat. Sieben Ideen bis etwa CHF 30.',
f'''<p>Die teuersten Geschenke sind selten die, an die sich Leute erinnern. In Erinnerung bleiben die, bei denen sie spüren: Da hat jemand nachgedacht. Hier sind sieben Ideen bis etwa CHF 30, sortiert nach Menschen statt nach Produkten.</p>
<h2>1. Für die, die nie Zeit für sich hat</h2>
<p>Ein {L('gua-sha-gesichtsroller','Gesichtsroller')} für zwei ruhige Minuten am Morgen. Schreib dazu, wann du auf die Kinder aufpasst, damit sie ihn auch benutzen kann.</p>
<h2>2. Für Teenager</h2>
<p>Ein {L('licht-nachtlicht-projektor','Sternenlicht-Projektor')} macht aus dem Zimmer einen Ort, an den man Freunde einlädt. Achte auf Timer und Fernbedienung, beides steht in der Beschreibung.</p>
<h2>3. Für gemütliche Abende</h2>
<p>{L('kerzen-kerzenhalter','Kerzenhalter')} passen in jede Wohnung. Zusammen mit einer Kerze aus dem Dorfladen wird daraus ein Geschenk, das nach dir aussieht.</p>
<h2>4. Für den Schreibtisch</h2>
<p>Ein kleiner {L('aroma-diffuser-duftlampen','Aroma-Diffuser')} mit USB-Anschluss braucht kaum Platz. Frag vorher, ob im Büro jemand empfindlich auf Düfte reagiert.</p>
<h2>5. Für die Küche</h2>
<p>Eine <a href="/products/keramik-tasse-selbst-gestalten">Tasse mit eurem Foto</a> steht jeden Morgen auf dem Tisch. Nimm ein helles Bild und lass den Bereich am Henkel frei.</p>
<h2>6. Für den Kollegen</h2>
<p>Ein {L('kartenhalter-kartenetuis','schmales Kartenetui')} ist praktisch und nicht zu persönlich. Schwarz oder Braun geht immer.</p>
<h2>7. Für Paare</h2>
<p>Zwei Tassen oder zwei Shirts, die zusammengehören, findest du unter {L('partner-paare','Partner und Paare')}. Für den 14. Februar gibt es eine eigene Seite: {L('valentinstag','Geschenke zum Valentinstag')}.</p>
<h2>Der wichtigste Tipp</h2>
<p><strong>Schreib eine Karte von Hand dazu.</strong> Drei Zeilen reichen: «Ich wollte dir etwas geben, das du wirklich brauchen kannst.» Das bleibt oft länger als das Geschenk.</p>
<p>Mehr Auswahl findest du unter {L('%F0%9F%8E%81-geschenke-bis-chf-30','Geschenke bis CHF 30')}.</p>
''',[('Welches Geschenk passt für Teenager?','Ein Sternenlicht-Projektor kommt gut an, weil er das Zimmer verändert. Achte auf Timer und Fernbedienung.'),('Wie mache ich ein Geschenk persönlicher?','Mit einer Karte von Hand. Drei Zeilen darüber, warum du genau das ausgesucht hast, reichen.'),('Wie lange dauert die Lieferung?','Artikel ab Schweizer Lager sind meist in 2 bis 3 Werktagen da, Direktversand dauert 10 bis 20 Werktage. Die Lieferzeit steht auf jeder Produktseite.')])
T['article','welcher-aroma-diffuser-passt-zu-dir-guide-2026']=('Welcher Aroma-Diffuser passt zu dir? Fünf Arten im Vergleich','Welcher Aroma-Diffuser passt zu dir? 5 Arten erklärt','Flammen-Effekt, Holzoptik, App oder Mini mit USB: Fünf Arten von Aroma-Diffusern, für welchen Raum sie passen und worauf du beim Tank achtest.',
'Flammen-Effekt, Holzoptik, App-Steuerung oder Mini mit USB: Hier siehst du, welche Art Diffuser zu deinem Raum und zu deinem Alltag passt.',
f'''<p>Ein Aroma-Diffuser zerstäubt Wasser mit ein paar Tropfen Duftöl. Die Technik ist bei den meisten gleich. Unterschiede gibt es bei Tank, Licht und Bedienung. Hier siehst du, welche Art zu deinem Raum passt.</p>
<h2>Die fünf Arten im Überblick</h2>
<h3>1. Mit Flammen-Effekt</h3>
<p>LED-Licht scheint von unten durch den Nebel, das sieht aus wie ein kleines Kaminfeuer. Schön im Wohnzimmer und auf dem Sideboard. Eine echte Flamme gibt es nicht. {L('aroma-diffuser-duftlampen','Diffuser ansehen')}</p>
<h3>2. In Holzoptik</h3>
<p>Der Klassiker für Schlafzimmer und Bad. Er fällt kaum auf und passt zu hellen Möbeln. {L('aroma-diffuser-holz','Diffuser in Holzoptik')}</p>
<h3>3. Mit App</h3>
<p>Du stellst Zeiten und Stärke am Handy ein. Praktisch, wenn der Duft schon da sein soll, bevor du nach Hause kommst.</p>
<h3>4. Mini mit USB</h3>
<p>Für Schreibtisch und Auto. Der Tank ist klein, dafür läuft das Gerät an der Powerbank oder am Laptop.</p>
<h3>5. Kombigerät mit Luftbefeuchter</h3>
<p>Grosser Tank, mehr Nebel. Sinnvoll im Winter, wenn die Heizungsluft trocken ist. {L('luftbefeuchter-raumbefeuchter','Luftbefeuchter ansehen')}</p>
<h2>So findest du den richtigen</h2>
<h3>Wie gross ist der Raum?</h3>
<ul><li><strong>Schreibtisch oder kleines Zimmer:</strong> rund 100 ml Tank</li><li><strong>Schlafzimmer:</strong> rund 200 bis 300 ml, damit er durch den Abend reicht</li><li><strong>Wohnzimmer:</strong> 500 ml oder zwei kleine Geräte</li></ul>
<p>Das sind Richtwerte. Wie lange ein Modell läuft, steht in seiner Beschreibung.</p>
<h3>Wo soll er stehen?</h3>
<p>Auf einer ebenen Fläche, nicht direkt neben Holz, Büchern oder Elektronik. Feiner Nebel setzt sich ab und hinterlässt sonst Flecken.</p>
<h3>Wie viel Öl?</h3>
<p>Zwei bis drei Tropfen auf 100 ml Wasser. Mit kleinen Kindern, Katzen oder Vögeln im Haushalt lass ätherische Öle besser weg. Für den Anfang gibt es ein <a href="/products/6er-set-atherische-ole-16061b">Set mit sechs ätherischen Ölen</a>.</p>
''',[('Welcher Aroma-Diffuser eignet sich für grosse Räume?','Einer mit grossem Tank, etwa 500 ml, oder zwei kleine Geräte an verschiedenen Stellen. Prüfe in der Beschreibung Tankgrösse und Laufzeit.'),('Wie viele Tropfen Öl gehören in den Diffuser?','Zwei bis drei Tropfen auf 100 ml Wasser reichen für den Anfang. Mehr Duft gibt es durch Nachfüllen, nicht durch mehr Öl auf einmal.'),('Wie lange dauert der Versand?','Artikel ab Schweizer Lager sind meist in 2 bis 3 Werktagen da, Direktversand dauert 10 bis 20 Werktage. Die Lieferzeit steht auf jeder Produktseite.')])
T['article','diffuser-kaufen-schweiz-2026']=('Diffuser kaufen: Worauf du in der Schweiz achten solltest','Diffuser kaufen: 6 Punkte, auf die es ankommt | LuxeStyle','Tank, Lautstärke, Licht, Abschaltung, Strom und Pflege: sechs Punkte, die du vor dem Kauf eines Aroma-Diffusers prüfen solltest, mit Checkliste.',
'Tank, Lautstärke, Licht, Abschaltung, Strom und Pflege: Diese sechs Punkte prüfst du am besten, bevor du einen Diffuser kaufst.',
f'''<p>Aroma-Diffuser sehen sich ähnlich und unterscheiden sich doch deutlich. Diese sechs Punkte prüfst du am besten vor dem Kauf.</p>
<h2>1. Tank: Wie lange läuft er?</h2>
<p>Je grösser der Tank, desto seltener füllst du nach. Als Richtwerte:</p>
<table><tr><th>Tank</th><th>Laufzeit am Stück</th><th>Passt für</th></tr><tr><td>100 ml</td><td>3 bis 4 Stunden</td><td>Schreibtisch, Auto</td></tr><tr><td>200 ml</td><td>6 bis 8 Stunden</td><td>Schlafzimmer, Büro</td></tr><tr><td>500 ml</td><td>10 bis 12 Stunden</td><td>Wohnzimmer</td></tr></table>
<p>Die genaue Angabe steht beim einzelnen Modell.</p>
<h2>2. Lautstärke: Kannst du damit schlafen?</h2>
<p>Unter 30 Dezibel hört man ein Gerät im Schlafzimmer kaum. Zwischen 30 und 40 Dezibel ist es hörbar und im Wohnzimmer in Ordnung. Fehlt die Angabe, frag nach.</p>
<h2>3. Licht: Lässt es sich ausschalten?</h2>
<p>Farbwechsel ist hübsch, nachts aber störend. Achte darauf, dass du eine feste Farbe wählen und das Licht ganz ausschalten kannst.</p>
<h2>4. Abschaltung: Was passiert, wenn der Tank leer ist?</h2>
<p>Gute Geräte schalten sich dann selbst aus. Das schont die Technik und du kannst den Diffuser am Abend laufen lassen, ohne daran zu denken.</p>
<h2>5. Strom: USB oder Steckdose?</h2>
<p>Geräte mit USB laufen an Laptop, Powerbank oder am Ladegerät, das du schon hast. Bei Geräten mit Netzteil schau, ob der Stecker in Schweizer Steckdosen passt. Ein flacher Eurostecker mit zwei Stiften passt.</p>
<h2>6. Pflege: Wie leicht ist er zu reinigen?</h2>
<p>Ein Tank mit grosser Öffnung lässt sich auswischen. Leer das Wasser nach jedem Gebrauch und reinige den Tank etwa alle zwei Wochen mit einem Schuss Essig im Wasser.</p>
<h2>Checkliste vor dem Kauf</h2>
<ul><li>Passt die Tankgrösse zum Raum?</li><li>Lässt sich das Licht ganz ausschalten?</li><li>Schaltet das Gerät bei leerem Tank ab?</li><li>Gibt es einen Timer?</li><li>USB oder Netzteil mit passendem Stecker?</li><li>Steht die Lieferzeit auf der Seite?</li></ul>
<p>Du bist unsicher, welche Art zu dir passt? Hier siehst du die {L('aroma-diffuser-duftlampen','Auswahl an Aroma-Diffusern')}, und im Ratgeber <a href="/blogs/magazin/welcher-aroma-diffuser-passt-zu-dir-guide-2026">Welcher Aroma-Diffuser passt zu dir?</a> findest du die fünf Arten im Vergleich.</p>
''',[('Wie laut darf ein Diffuser im Schlafzimmer sein?','Unter 30 Dezibel hörst du ihn kaum. Zwischen 30 und 40 Dezibel ist er hörbar.'),('Wie lange läuft ein Diffuser?','Mit 100 ml meist 3 bis 4 Stunden, mit 500 ml 10 bis 12 Stunden. Die genaue Laufzeit steht beim Modell.'),('Passt ein Eurostecker in Schweizer Steckdosen?','Ja, der flache Eurostecker mit zwei Stiften passt. Der runde Schukostecker passt nicht.')])
T['page','hochzeitsgeschenke-unter-100']=('Hochzeitsgeschenke unter CHF 100: zehn Ideen','Hochzeitsgeschenke unter CHF 100: 10 Ideen | LuxeStyle','Zehn Hochzeitsgeschenke unter CHF 100, von der Kuscheldecke bis zur Tasse mit Foto, dazu Tipps zu Wunschliste, Karte und Lieferzeit.','',
f'''<p>Ein gutes Hochzeitsgeschenk muss nicht viel kosten. Es sollte in den Alltag der beiden passen. Hier sind zehn Ideen, die es unter CHF 100 gibt.</p>
<h2>Zehn Ideen</h2>
<ol><li><strong>{L('decken-kuscheldecken','Kuscheldecke')}</strong> für den ersten Winter in der gemeinsamen Wohnung</li><li><strong>{L('partner-paare','Zwei Tassen, die zusammengehören')}</strong></li><li><strong><a href="/products/keramik-tasse-selbst-gestalten">Tasse mit einem Foto</a></strong> vom Antrag oder vom ersten Ausflug</li><li><strong>{L('bar-wein-weinzubehoer','Weingläser oder Dekanter')}</strong>, dazu eine Flasche vom Winzer im Dorf</li><li><strong>{L('bar-cocktail','Cocktail-Shaker')}</strong> mit eurem Lieblingsrezept auf einer Karte</li><li><strong>{L('vasen-blumenvasen','Vase')}</strong>, gleich mit Blumen gefüllt</li><li><strong>{L('bettwaesche-sets','Bettwäsche')}</strong>, vorher nach der Grösse fragen</li><li><strong>{L('kerzen-kerzenhalter','Kerzenhalter')}</strong> für lange Abende am Tisch</li><li><strong>{L('picknick-strand','Picknickdecke oder Kühltasche')}</strong> für die Flitterwochen vor der Haustür</li><li><strong>{L('aroma-diffuser-duftlampen','Aroma-Diffuser')}</strong> fürs Schlafzimmer</li></ol>
<h2>So triffst du daneben nicht</h2>
<ul><li><strong>Wunschliste zuerst.</strong> Gibt es eine, halte dich daran. Kein Geschenk ist so willkommen wie eines, das gebraucht wird.</li><li><strong>Zusammenlegen.</strong> Zu viert reicht das Budget für etwas Grösseres.</li><li><strong>Karte von Hand.</strong> Drei Sätze zu einem gemeinsamen Moment lesen die beiden auch in zehn Jahren noch.</li><li><strong>Lieferzeit einrechnen.</strong> Ab Schweizer Lager dauert es meist 2 bis 3 Werktage, Direktversand 10 bis 20 Werktage. Die Angabe steht auf jeder Produktseite.</li></ul>
<p>Mehr Auswahl findest du unter {L('hochzeitsgeschenke','Hochzeitsgeschenke')}. Mit dem Code <strong>HOCHZEIT15</strong> sparst du 15 %.</p>
''',None)

OEL='<a href="/products/6er-set-atherische-ole-16061b">Set mit sechs ätherischen Ölen</a>'
SICHER='<h2>Sicher im Umgang</h2><ul><li>Nie unverdünnt auf die Haut geben und nicht einnehmen.</li><li>Mit kleinen Kindern, Katzen oder Vögeln im Haushalt lass ätherische Öle besser weg. Teebaumöl ist für Katzen giftig.</li><li>In der Schwangerschaft und bei Asthma vorher ärztlich nachfragen.</li><li>Fläschchen gut verschliessen und für Kinder unerreichbar aufbewahren.</li></ul>'
T['article','atherische-ole-guide-schweiz']=('Ätherische Öle: Welcher Duft passt wofür?','Ätherische Öle: Welcher Duft passt wofür? | LuxeStyle','Lavendel für den Abend, Pfefferminze am Morgen: Welche ätherischen Öle wie riechen, wie viele Tropfen reichen und was du im Umgang beachtest.',
'Lavendel für den Abend, Pfefferminze am Morgen: Hier siehst du, wie die bekanntesten Öle riechen, wie viele Tropfen reichen und worauf du achtest.',
f'''<p>Ätherische Öle sind Duftstoffe aus Pflanzen. Sie machen einen Raum angenehm, sind aber keine Medizin: Sie heilen nichts und ersetzen keine Behandlung. Hier siehst du, wie die bekanntesten riechen und wann sie passen.</p>
<h2>Die bekanntesten Düfte</h2>
<table><tr><th>Öl</th><th>So riecht es</th><th>Passt gut</th></tr><tr><td>Lavendel</td><td>weich, blumig</td><td>am Abend, im Schlafzimmer</td></tr><tr><td>Pfefferminze</td><td>kühl, frisch</td><td>am Morgen, im Homeoffice</td></tr><tr><td>Orange</td><td>süss, fruchtig</td><td>im Wohnzimmer, wenn Besuch kommt</td></tr><tr><td>Zitronengras</td><td>frisch, zitronig</td><td>in Küche und Bad</td></tr><tr><td>Rosmarin</td><td>krautig, klar</td><td>am Schreibtisch</td></tr><tr><td>Teebaum</td><td>herb, würzig</td><td>sparsam, im Bad</td></tr><tr><td>Eukalyptus</td><td>kräftig, kühl</td><td>an kalten Tagen, kurz und gut gelüftet</td></tr></table>
<h2>So dosierst du richtig</h2>
<p>Fang mit zwei bis drei Tropfen auf 100 ml Wasser im {L('aroma-diffuser-duftlampen','Aroma-Diffuser')} an. Nach dreissig Minuten gewöhnt sich die Nase an den Duft. Mehr Öl hilft dann nicht, eine Pause schon.</p>
<h2>Mischen für den Anfang</h2>
<ul><li>Zwei Tropfen Lavendel und ein Tropfen Orange für den Abend</li><li>Ein Tropfen Pfefferminze und zwei Tropfen Zitronengras für den Morgen</li><li>Ein Tropfen Rosmarin und zwei Tropfen Orange für den Nachmittag</li></ul>
{SICHER}
<h2>Womit du anfängst</h2>
<p>Ein {OEL} zu je 10 ml reicht, um herauszufinden, was du magst. Kauf danach nur die Düfte nach, die du wirklich benutzt.</p>
''',[('Was sind ätherische Öle?','Duftstoffe, die aus Pflanzen gewonnen werden, zum Beispiel aus Blüten, Blättern oder Schalen. Sie sind stark konzentriert, deshalb reichen wenige Tropfen.'),('Wie viele Tropfen gehören in den Diffuser?','Zwei bis drei Tropfen auf 100 ml Wasser reichen für den Anfang.'),('Sind ätherische Öle für Katzen gefährlich?','Ja, vor allem Teebaumöl ist für Katzen giftig. Mit Katzen im Haushalt lass ätherische Öle besser ganz weg.'),('Kann ich ätherische Öle unverdünnt auf die Haut geben?','Nein. Unverdünnt können sie die Haut reizen.')])
T['article','lavendel-wellness-champion-schweiz']=('Lavendel: So nutzt du den Klassiker unter den Düften','Lavendel zuhause nutzen: Duft, Dosierung, Sorten | LuxeStyle','Lavendel im Diffuser, im Säckchen oder als Tee: So nutzt du den Klassiker unter den Düften, so viel brauchst du, und das solltest du vermeiden.',
'Lavendel riecht mild und blumig, viele verbinden ihn mit Ruhe. So nutzt du den Duft zuhause, und das solltest du dabei vermeiden.',
f'''<p>Lavendel riecht mild und blumig, und viele verbinden ihn mit Ruhe. Darum gehört er für manche fest zum Abend. Ein Schlafmittel ist er nicht. Wer über längere Zeit schlecht schläft, klärt das besser in der Arztpraxis ab.</p>
<h2>Drei einfache Wege</h2>
<h3>Im Diffuser</h3>
<p>Zwei bis drei Tropfen auf 100 ml Wasser, eine halbe Stunde vor dem Zubettgehen. Dann ausschalten und kurz lüften. {L('aroma-diffuser-duftlampen','Aroma-Diffuser ansehen')}</p>
<h3>Im Säckchen</h3>
<p>Getrocknete Blüten in einem Stoffsäckchen duften im Schrank oder neben dem Kissen monatelang. Drück das Säckchen ab und zu, dann kommt der Duft zurück.</p>
<h3>Als Tee</h3>
<p>Dafür nimmst du Blüten in Lebensmittelqualität aus der Drogerie, nie ätherisches Öl. Ein Teelöffel auf eine Tasse, fünf Minuten ziehen lassen.</p>
<h2>Welche Sorten es gibt</h2>
<ul><li><strong>Echter Lavendel</strong> (Lavandula angustifolia) riecht am feinsten.</li><li><strong>Lavandin</strong> ist eine Kreuzung mit mehr Ertrag. Der Duft ist kräftiger und etwas herber.</li><li><strong>Speiklavendel</strong> riecht scharf, mit einer Note von Kampfer.</li></ul>
<p>Welche Sorte in einem Fläschchen steckt, steht mit dem lateinischen Namen auf der Etikette.</p>
{SICHER}
<h2>Eine Abendroutine mit Lavendel</h2>
<ol><li>Hauptlicht aus, {L('nachtlichter-ambiente','kleine Lampe')} an.</li><li>Diffuser starten, Handy in ein anderes Zimmer legen.</li><li>Zehn Minuten lesen oder einfach sitzen.</li><li>Diffuser aus, Fenster kurz auf, schlafen.</li></ol>
''',[('Wie viele Tropfen Lavendel brauche ich?','Zwei bis drei Tropfen auf 100 ml Wasser im Diffuser reichen.'),('Hilft Lavendel beim Einschlafen?','Viele empfinden den Duft als beruhigend. Ein Schlafmittel ist er nicht. Schläfst du über längere Zeit schlecht, frag in der Arztpraxis nach.'),('Darf Lavendelöl direkt auf die Haut?','Nicht unverdünnt, es kann die Haut reizen.')])
T['article','schweizer-wohlfuhl-geheimnisse']=('Zur Ruhe kommen: sieben kleine Rituale für den Alltag','Zur Ruhe kommen: 7 kleine Rituale für den Alltag | LuxeStyle','Tee im Halbdunkel, kaltes Wasser am Morgen, langsames Ausatmen: sieben kleine Rituale, die kaum Zeit brauchen und in jede Wohnung passen.',
'Tee im Halbdunkel, kaltes Wasser am Morgen, langsames Ausatmen: sieben kleine Rituale, die kaum Zeit und fast kein Material brauchen.',
f'''<p>Zur Ruhe kommen braucht kein Heilbad. Diese sieben Rituale passen in eine normale Wohnung und in einen normalen Tag. Nimm eines, das dir gefällt, und mach es zwei Wochen lang.</p>
<h2>1. Tee im Halbdunkel</h2>
<p>Eine Stunde vor dem Schlafen eine Tasse Melissentee, das Deckenlicht aus, kein Bildschirm. Die Pause zählt, nicht die Teesorte.</p>
<h2>2. Kaltes Wasser am Morgen</h2>
<p>Zwei Handvoll kaltes Wasser ins Gesicht, danach Creme. Wer es sanfter mag, nimmt einen gekühlten {L('gua-sha-gesichtsroller','Gesichtsroller')}.</p>
<h2>3. Langsam ausatmen</h2>
<p>Vier Sekunden einatmen, acht Sekunden ausatmen, fünfmal. Das geht im Zug, im Lift und vor dem Zahnarzt.</p>
<h2>4. Ein Licht für den Abend</h2>
<p>Ab acht Uhr brennt nur noch eine {L('nachtlichter-ambiente','kleine Lampe mit warmem Licht')}. Der Raum wird ruhiger, und du merkst eher, dass du müde bist.</p>
<h2>5. Fenster auf, Musik an</h2>
<p>Drei Minuten Stosslüften und ein Lied, das du magst. Danach fühlt sich die Wohnung anders an.</p>
<h2>6. Warme Füsse</h2>
<p>Ein Fussbad von zehn Minuten, abtrocknen, dicke {L('socken-strumpfe','Socken')}. Mit einer {L('decken-kuscheldecken','Kuscheldecke')} dazu ist der Abend gemacht.</p>
<h2>7. Drei Zeilen aufschreiben</h2>
<p>Was war heute gut, was kann bis morgen warten, worauf freust du dich? Danach das Heft zuklappen.</p>
<h2>So bleibst du dran</h2>
<p>Wähle ein Ritual und häng es an etwas, das du ohnehin tust, zum Beispiel ans Zähneputzen. Erst wenn es sitzt, kommt das nächste dazu.</p>
''',[('Welches Ritual ist das einfachste?','Das langsame Ausatmen. Es braucht nichts, dauert eine Minute und geht überall.'),('Wie lange dauert es, bis eine Gewohnheit sitzt?','Das ist verschieden. Plane zuerst zwei Wochen mit einem einzigen Ritual ein.'),('Brauche ich dafür besondere Produkte?','Nein. Eine kleine Lampe, eine Decke oder ein Gesichtsroller machen es angenehmer, nötig sind sie nicht.')])
T['article','5-minuten-selfcare-rituale']=('5-Minuten-Selfcare. Für die, die keine Stunde haben.','5-Minuten-Selfcare: 7 kleine Rituale | LuxeStyle','Sieben kleine Pausen zwischen einer und fünf Minuten, vom Espresso ohne Handy bis zur Handmassage. Für alle, die keine Stunde Zeit haben.',
'Selfcare muss nicht eine Stunde dauern. Sieben kleine Pausen zwischen einer und fünf Minuten, die auch in einen vollen Tag passen.',
f'''<p>Wer Kinder, Beruf und Haushalt unter einen Hut bringt, hat selten eine Stunde für sich. Fünf Minuten gehen fast immer. Hier sind sieben kleine Pausen für einen vollen Tag.</p>
<h2>Am Morgen</h2>
<h3>Der Espresso ohne Handy (4 Minuten)</h3>
<p>Nur trinken. Keine Mails, keine Nachrichten. Riechen, schmecken, aus dem Fenster schauen.</p>
<h3>Der kühle Roller (3 Minuten)</h3>
<p>Leg den {L('gua-sha-gesichtsroller','Gesichtsroller')} über Nacht in den Kühlschrank. Am Morgen rollst du ohne Druck von der Mitte nach aussen.</p>
<h2>Unter Tags</h2>
<h3>Langsam atmen (1 Minute)</h3>
<p>Vier Sekunden ein, acht Sekunden aus, fünfmal. Gut vor einer Sitzung oder einem schwierigen Anruf.</p>
<h3>Handmassage (3 Minuten)</h3>
<p>Ein wenig Handcreme, dann mit dem Daumen kreisend über Handfläche und Ballen. Beide Hände, langsam.</p>
<h3>Rücken an die Wand (2 Minuten)</h3>
<p>Ein {L('faszienrollen-massagebaelle','Massageball')} zwischen Schulterblatt und Wand, leicht in die Knie, langsam rollen.</p>
<h2>Am Abend</h2>
<h3>Licht runter (1 Minute)</h3>
<p>Deckenlicht aus, {L('nachtlichter-ambiente','kleine Lampe')} an. Das ist das Zeichen, dass der Tag fertig ist.</p>
<h3>Drei Zeilen (3 Minuten)</h3>
<p>Schreib auf, was gut war und was bis morgen warten kann.</p>
<h2>Der wichtigste Tipp</h2>
<p>Nimm nicht alle sieben. Wähle eine Pause und mach sie zwei Wochen lang jeden Tag. Kurz und regelmässig bringt mehr als lang und selten.</p>
''',[('Wie lange dauert ein Selfcare-Ritual?','Die Ideen hier brauchen zwischen einer und vier Minuten.'),('Womit fange ich an?','Mit der Pause, die am wenigsten Vorbereitung braucht, zum Beispiel dem Espresso ohne Handy oder dem langsamen Atmen.'),('Wie baue ich das in meinen Alltag ein?','Häng es an etwas, das du sowieso tust, etwa ans Kaffeekochen oder Zähneputzen, und bleib zwei Wochen dabei.')])
T['article','aromatherapie-fur-anfanger']=('Aromatherapie für Anfänger: ein 7-Tage-Plan zum Ausprobieren','Aromatherapie für Anfänger: 7-Tage-Plan | LuxeStyle','Jeden Tag ein Duft: Mit diesem 7-Tage-Plan findest du heraus, welche ätherischen Öle du magst. Mit Tropfenzahl und Hinweisen zur Sicherheit.',
'Jeden Tag ein Duft: Nach sieben Tagen weisst du, welche ätherischen Öle du magst. Mit Tropfenzahl und Hinweisen zur Sicherheit.',
f'''<p>Welcher Duft dir guttut, findest du nur heraus, wenn du ihn ausprobierst. Dieser Plan führt dich in sieben Tagen durch sechs Öle. Es geht um Düfte und Gewohnheiten, nicht um Medizin.</p>
<h2>Was du brauchst</h2>
<p>Einen {L('aroma-diffuser-duftlampen','Aroma-Diffuser')} und ein {OEL}. Darin sind Lavendel, Pfefferminze, Orange, Teebaum, Rosmarin und Zitronengras zu je 10 ml.</p>
<h2>Der Plan</h2>
<ol><li><strong>Montag, Lavendel:</strong> drei Tropfen am Abend, eine halbe Stunde vor dem Schlafen.</li><li><strong>Dienstag, Pfefferminze:</strong> zwei Tropfen am Morgen, während du dich anziehst.</li><li><strong>Mittwoch, Orange:</strong> drei Tropfen im Wohnzimmer, wenn alle nach Hause kommen.</li><li><strong>Donnerstag, Zitronengras:</strong> zwei Tropfen nach dem Kochen in der Küche.</li><li><strong>Freitag, Rosmarin:</strong> zwei Tropfen am Schreibtisch.</li><li><strong>Samstag, Teebaum:</strong> ein Tropfen im Bad, danach lüften. Der Duft ist herb, nicht alle mögen ihn.</li><li><strong>Sonntag, mischen:</strong> zwei Tropfen von deinem Liebling und ein Tropfen Orange.</li></ol>
<p>Schreib jeden Abend ein Wort auf: angenehm, zu stark, langweilig. Nach einer Woche siehst du, welche zwei oder drei Düfte bleiben.</p>
<h2>So bleibt es angenehm</h2>
<ul><li>Zwei bis drei Tropfen auf 100 ml Wasser reichen.</li><li>Nach dreissig Minuten ausschalten und kurz lüften.</li><li>Tank nach jedem Gebrauch leeren und trocken wischen.</li></ul>
{SICHER}
''',[('Was brauche ich für den 7-Tage-Plan?','Einen Diffuser und ein Set mit ein paar Ölen. Mehr ist für den Anfang nicht nötig.'),('Wie viele Tropfen nehme ich?','Zwei bis drei Tropfen auf 100 ml Wasser.'),('Für wen eignen sich ätherische Öle nicht?','Mit kleinen Kindern, Katzen oder Vögeln im Haushalt lass sie besser weg. In der Schwangerschaft und bei Asthma vorher ärztlich nachfragen.')])
A=[];M=[]
for (art,h),(titel,seo,besch,ausz,body,F) in T.items():
    alt=live.get((art,h),Q[(art,h)]['text']);b=body+(('\n'+block(alt)) if art=='article' else '')+(faq(F) if F else '')
    assert 'ß' not in b and '—' not in body and len(seo)<=62 and len(besch)<=160,(h,len(seo),len(besch))
    A.append(dict(art=art,h=h,id=Q[(art,h)]['id'],alt=alt,neu=b));M.append(dict(art=art,h=h,id=Q[(art,h)]['id'],titel=titel,seo=seo,besch=besch,ausz=ausz))
json.dump(A,open('alt5.json','w'),ensure_ascii=False);json.dump(M,open('alt5_meta.json','w'),ensure_ascii=False)
print([(m['h'][:20],len(m['seo']),len(m['besch'])) for m in M])
