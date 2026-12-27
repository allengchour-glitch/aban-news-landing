# Sieben Magazin-Ratgeber mit falschen Angaben neu, dazu Einzelstellen. python3 alt7.py -> alt7.json (textlive), alt7_meta.json
import json,html,re
Q={(q['art'],q['handle']):q for q in json.load(open('artfrisch.json'))}
L=lambda h,t:f'<a href="/collections/{h}">{t}</a>'
def faq(F):
    j={"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in F]}
    return '\n<!-- lx-faq -->\n<h2>Häufige Fragen</h2>'+''.join(f'<h3>{html.escape(q,quote=False)}</h3><p>{html.escape(a,quote=False)}</p>' for q,a in F)+'<script type="application/ld+json">'+json.dumps(j,ensure_ascii=False)+'</script>\n<!-- /lx-faq -->'
def block(t):
    i=t.find('<!-- lx-produkte -->');e=t.find('<!-- /lx-produkte -->');return t[i:e+len('<!-- /lx-produkte -->')] if i>=0 else ''
T={}
T['sternenhimmel-projektor-baby-eltern-guide']=(f'''<p>Ein Sternenhimmel an der Decke gehört für viele Kinder zum Abend wie das Lied und das Buch. Damit er ins Kinderzimmer passt, braucht es ein paar Regeln.</p>
<h2>Was er kann und was nicht</h2>
<p>Ein schwaches, ruhiges Licht kann Teil der Abendroutine sein. Ein Einschlafgerät ist es nicht: Kinder schlafen unterschiedlich schnell ein, daran ändert eine Lampe wenig. Wichtiger ist, dass der Abend jeden Tag ähnlich abläuft.</p>
<h2>Kein Laser im Kinderzimmer</h2>
<p>Viele Projektoren erzeugen die scharfen, meist grünen Sternpunkte mit einem Laser. Laserlicht kann die Augen verletzen, wenn jemand direkt hineinschaut. Kinder tun das aus Neugier. Fürs Kinderzimmer nimmst du darum ein Modell, das nur mit LED arbeitet. Steht in der Beschreibung «Laser» oder fehlt die Angabe, gehört das Gerät ins Wohnzimmer.</p>
<h2>Darauf achtest du</h2>
<ul><li><strong>Schwaches, warmes Licht:</strong> am besten dimmbar.</li><li><strong>Ruhige Bilder:</strong> keine Blitze und keine schnellen Farbwechsel.</li><li><strong>Timer:</strong> Nach 30 oder 60 Minuten geht das Licht von selbst aus.</li><li><strong>Leise:</strong> Ein Motor, der surrt, stört beim Einschlafen.</li><li><strong>Strom über USB:</strong> keine Knopfzellen, an die Kinder herankommen.</li></ul>
<h2>So stellst du ihn auf</h2>
<p>Auf ein Regal ausser Reichweite, das Kabel hinter dem Möbel, nie ins Gitterbett. Das Licht zeigt zur Decke, nicht aufs Gesicht.</p>
<h2>Eine einfache Abendroutine</h2>
<ol><li>Deckenlicht aus, {L('nachtlichter-ambiente','kleines Nachtlicht')} an.</li><li>Zähne putzen, Pyjama, ein kurzes Buch.</li><li>Ein Lied oder leise Musik, Timer stellen.</li><li>Gute Nacht sagen und aus dem Zimmer gehen.</li></ol>
<p>Schläft ein Baby über längere Zeit schlecht, hilft die Mütter- und Väterberatung in deiner Gemeinde weiter.</p>
''',[('Ist ein Sternenhimmel-Projektor für Babys geeignet?','Nur ein Modell ohne Laser, mit schwachem Licht und Timer. Es steht ausser Reichweite und leuchtet an die Decke, nicht ins Gesicht.'),('Woran erkenne ich, ob ein Projektor einen Laser hat?','An der Beschreibung. Scharfe grüne Sternpunkte deuten auf einen Laser hin. Fehlt die Angabe, nimm das Gerät nicht fürs Kinderzimmer.'),('Wie lange soll das Licht brennen?','So kurz wie nötig. Mit einem Timer geht es nach 30 oder 60 Minuten von selbst aus.')])
T['uv400-polarisiert-sonnenbrillen-guide']=(f'''<p>Auf Sonnenbrillen stehen zwei Angaben, die oft verwechselt werden. UV400 schützt die Augen. Polarisiert macht das Sehen angenehmer. Du brauchst immer das erste, das zweite je nach Einsatz.</p>
<h2>UV400: der Schutz</h2>
<p>UV400 heisst, dass die Gläser ultraviolette Strahlung bis 400 Nanometer zurückhalten. Mit der Tönung hat das nichts zu tun: Auch ein helles Glas kann vollen UV-Schutz haben, ein dunkles gar keinen. Dunkle Gläser ohne UV-Schutz sind ungünstig, weil sich die Pupille weitet.</p>
<h2>Polarisiert: weniger Spiegelungen</h2>
<p>Ein Polarisationsfilter nimmt Spiegelungen von Wasser, nasser Strasse und Schnee. Das hilft beim Autofahren, am See und beim Angeln. Manche Displays wirken durch polarisierte Gläser dunkel. Auf vereisten Pisten sind glatte Stellen schlechter zu erkennen.</p>
<h2>Welche Tönung passt?</h2>
<table><tr><th>Kategorie</th><th>Wofür</th></tr><tr><td>1</td><td>leicht bewölkt</td></tr><tr><td>2</td><td>wechselhaft, Stadt</td></tr><tr><td>3</td><td>Sommer, Strand, Berge</td></tr><tr><td>4</td><td>Gletscher, Hochgebirge, nicht zum Autofahren</td></tr></table>
<h2>So prüfst du zuhause</h2>
<ul><li><strong>Polarisation:</strong> Schau durch die Brille auf ein Handydisplay und dreh sie langsam. Wird das Bild dunkel, sind die Gläser polarisiert.</li><li><strong>UV-Schutz:</strong> Den misst ein Optikgeschäft in einer Minute mit einem Gerät. Von Auge siehst du ihn nicht.</li><li><strong>Verzerrung:</strong> Halte die Brille vor eine gerade Linie und bewege sie. Bleibt die Linie gerade, sind die Gläser sauber geformt.</li></ul>
<h2>Kurz zusammengefasst</h2>
<p>Für jeden Tag reicht UV400 mit Kategorie 2 oder 3. Fährst du viel Auto oder bist oft am Wasser, lohnt sich ein polarisiertes Modell. Auswahl: {L('sonnenbrillen-alle','Sonnenbrillen')}.</p>
''',[('Was ist wichtiger, UV400 oder polarisiert?','UV400, denn das schützt die Augen. Polarisation macht das Sehen angenehmer, ersetzt den Schutz aber nicht.'),('Sind dunkle Gläser automatisch besser?','Nein. Die Tönung sagt nichts über den UV-Schutz.'),('Wie teste ich, ob eine Brille polarisiert ist?','Auf ein Handydisplay schauen und die Brille drehen. Wird das Bild dunkel, ist sie polarisiert.')])
T['saphirglas-vs-mineralglas-uhrenkauf-guide']=(f'''<p>Zwei Uhren sehen gleich aus, eine kostet deutlich mehr. Ein Grund kann das Glas sein. Hier siehst du, was Saphirglas und Mineralglas unterscheidet und wann sich der Aufpreis lohnt.</p>
<h2>Die drei Glasarten</h2>
<table><tr><th>Glas</th><th>Kratzer</th><th>Stoss</th><th>Preis</th></tr><tr><td>Acryl</td><td>schnell, aber polierbar</td><td>bricht kaum</td><td>günstig</td></tr><tr><td>Mineralglas</td><td>mit der Zeit feine Kratzer</td><td>gut</td><td>mittel</td></tr><tr><td>Saphirglas</td><td>sehr selten</td><td>kann bei hartem Schlag splittern</td><td>höher</td></tr></table>
<h2>Warum Saphirglas so kratzfest ist</h2>
<p>Es besteht aus künstlich gezüchtetem Saphir, also Aluminiumoxid. Auf der Härteskala nach Mohs liegt es bei 9, Diamant bei 10, Mineralglas etwa bei 5 bis 6. Sand enthält Quarz mit Härte 7. Darum bekommt Mineralglas am Strand Kratzer und Saphirglas nicht.</p>
<h2>So erkennst du das Glas</h2>
<ul><li><strong>Angabe suchen:</strong> Auf dem Boden steht oft «Sapphire Crystal» oder «Mineral Crystal». Im Shop steht es in der Beschreibung.</li><li><strong>Wassertropfen:</strong> Auf Saphirglas bleibt ein Tropfen eher als Kugel stehen, auf Mineralglas verläuft er. Ein Hinweis, kein Beweis.</li><li><strong>Nicht kratzen:</strong> Mit Schlüssel oder Münze zu testen, ruiniert im Zweifel die Uhr.</li></ul>
<h2>Wann lohnt sich was?</h2>
<p>Trägst du die Uhr jeden Tag und arbeitest mit den Händen, lohnt sich Saphirglas. Für eine Uhr zum Anzug oder zum Wechseln reicht Mineralglas. Beim Sport ist ein Glas gut, das Stösse verträgt.</p>
<h2>Was noch zählt</h2>
<p>Das Glas ist nur ein Punkt. Achte auch auf Uhrwerk, Dichtheit und Bandanstoss. Mehr dazu im Ratgeber <a href="/blogs/ratgeber/herrenuhr-kaufen-ratgeber-schweiz">Herrenuhr kaufen</a>. Auswahl: {L('uhren-herren','Herrenuhren')} und {L('uhren-damen','Damenuhren')}.</p>
''',[('Ist Saphirglas unzerstörbar?','Nein. Es verkratzt kaum, kann bei einem harten Schlag aber splittern.'),('Lässt sich ein Kratzer im Uhrenglas entfernen?','Bei Acryl oft durch Polieren. Mineralglas und Saphirglas werden meist ausgetauscht.'),('Woran erkenne ich Saphirglas?','An der Angabe auf dem Gehäuseboden oder in der Beschreibung. Der Tropfentest ist nur ein Hinweis.')])
T['echtleder-vs-kunstleder-wallet-kauf-guide']=(f'''<p>Von vorn sehen sich echtes Leder und Kunstleder oft zum Verwechseln ähnlich. An den Kanten, beim Geruch und nach einem Jahr im Alltag zeigt sich der Unterschied.</p>
<h2>Die wichtigsten Begriffe</h2>
<ul><li><strong>Vollnarbenleder:</strong> die oberste Schicht der Haut, kaum bearbeitet. Bekommt mit den Jahren Glanz und Farbe.</li><li><strong>Geschliffenes Narbenleder:</strong> gleichmässiger, dafür mit Beschichtung.</li><li><strong>Spaltleder:</strong> die untere Schicht, oft geprägt. Echtes Leder, aber weniger haltbar.</li><li><strong>PU-Leder oder Kunstleder:</strong> Stoff mit Kunststoffschicht. Leicht, pflegeleicht und ohne Tierhaut.</li></ul>
<h2>So erkennst du den Unterschied</h2>
<ul><li><strong>Kante:</strong> Leder ist innen faserig. Bei Kunstleder siehst du Gewebe unter einer glatten Schicht.</li><li><strong>Geruch:</strong> Leder riecht nach Leder, Kunstleder nach Kunststoff oder gar nicht.</li><li><strong>Falten:</strong> Leder wirft beim Biegen feine, unregelmässige Fältchen. Kunstleder knickt gleichmässig.</li><li><strong>Muster:</strong> Wiederholt sich die Narbung exakt, ist sie geprägt.</li></ul>
<p>Die sichere Angabe steht in der Beschreibung oder auf dem Etikett.</p>
<h2>Was passt zu dir?</h2>
<p>Ein Portemonnaie wird jeden Tag geöffnet, gebogen und getragen. Leder verträgt das länger und wird mit der Zeit schöner. Kunstleder ist günstiger und eine gute Wahl, wenn du ohne tierische Materialien leben willst oder oft wechselst.</p>
<h2>Pflege in einem Satz</h2>
<p>Leder zwei- bis dreimal im Jahr mit etwas Lederpflege einreiben, Kunstleder feucht abwischen. Beides nicht auf der Heizung trocknen. Mehr dazu: <a href="/blogs/ratgeber/echtleder-accessoires-pflegen-anleitung">Leder pflegen</a>. Auswahl: {L('herren-geldboersen-leder','Portemonnaies aus Leder')}.</p>
''',[('Ist «Echtleder» gleich Vollnarbenleder?','Nein. Echtleder sagt nur, dass es aus Tierhaut besteht. Vollnarbenleder ist die oberste, haltbarste Schicht.'),('Ist PU-Leder schlecht?','Nein, es ist ein anderer Werkstoff: leicht, günstig und ohne Tierhaut. Es altert aber schneller als Leder.'),('Wie teste ich Leder, ohne es zu beschädigen?','Kante anschauen, daran riechen und leicht biegen. Lass Tests mit Feuer oder Wasser bleiben.')])
T['5-minuten-morgen-routine-jade-roller-gua-sha']=(f'''<p>Fünf Minuten am Morgen reichen für eine kleine Gesichtsmassage. Sie macht wach und fühlt sich gut an. Wunder darfst du nicht erwarten, eine angenehme Gewohnheit schon.</p>
<h2>Was du brauchst</h2>
<ul><li>einen {L('gua-sha-gesichtsroller','Jade Roller und einen Gua-Sha-Stein')}</li><li>ein paar Tropfen Gesichtsöl oder Serum, damit nichts zieht</li><li>ein sauberes Tuch</li></ul>
<p>Leg den Roller über Nacht in den Kühlschrank, dann ist er am Morgen angenehm kühl.</p>
<h2>Minute 1: vorbereiten</h2>
<p>Gesicht mit lauwarmem Wasser waschen, abtupfen, Öl oder Serum verteilen.</p>
<h2>Minute 2 und 3: der Roller</h2>
<ol><li>Hals: fünfmal von unten nach oben.</li><li>Wangen: fünfmal von der Nase zum Ohr.</li><li>Stirn: fünfmal von der Mitte nach aussen.</li><li>Unter den Augen mit der kleinen Rolle, ganz ohne Druck.</li></ol>
<h2>Minute 4 und 5: der Gua-Sha-Stein</h2>
<p>Halte den Stein flach, etwa in einem Winkel von 15 bis 30 Grad. Zieh ihn langsam am Kiefer entlang bis zum Ohrläppchen und dann unter dem Wangenknochen nach aussen. Drei bis fünf Züge je Seite genügen.</p>
<h2>Wann du es besser lässt</h2>
<p>Bei Sonnenbrand, Entzündungen, offenen Stellen oder nach einer Behandlung beim Hautarzt. Rötet sich die Haut stark, hör auf.</p>
<h2>Reinigen</h2>
<p>Nach jeder Anwendung mit lauwarmem Wasser und milder Seife abwaschen und abtrocknen. Stein nicht fallen lassen, er kann brechen.</p>
''',[('Wie oft darf ich den Jade Roller benutzen?','Einmal am Tag ist kein Problem, solange die Haut sich wohlfühlt.'),('Zuerst Roller oder zuerst Creme?','Zuerst Öl oder Serum, dann der Roller. So gleitet er besser.'),('Was ist der Unterschied zwischen Jade Roller und Gua Sha?','Der Roller gleitet fast von selbst und ist einfacher. Den Gua-Sha-Stein führst du mit der Hand, damit massierst du gezielter.')])
T['ultimative-self-care-routine-wellness-hacks']=(f'''<p>Self-Care muss nichts kosten. Diese sieben Ideen dauern je unter fünf Minuten und passen in einen normalen Tag.</p>
<h2>1. Tageslicht vor dem Handy</h2>
<p>Nach dem Aufstehen zuerst ans Fenster oder auf den Balkon, dann erst die Nachrichten.</p>
<h2>2. Ein Glas Wasser vor dem Kaffee</h2>
<p>Stell es am Abend bereit, dann denkst du daran.</p>
<h2>3. Kühler Roller</h2>
<p>Ein {L('gua-sha-gesichtsroller','Gesichtsroller')} aus dem Kühlschrank, zwei Minuten ohne Druck. Das macht wach.</p>
<h2>4. Pause nach 50 Minuten</h2>
<p>Aufstehen, aus dem Fenster schauen, Schultern kreisen. Stell dir dafür einen Wecker.</p>
<h2>5. Langsam ausatmen</h2>
<p>Vier Sekunden ein, acht Sekunden aus, fünfmal. Gut vor schwierigen Gesprächen.</p>
<h2>6. Weniger Licht am Abend</h2>
<p>Deckenlicht aus, eine {L('nachtlichter-ambiente','kleine Lampe')} an. Der Bildschirm bleibt in der letzten halben Stunde dunkel.</p>
<h2>7. Ein Duft für den Feierabend</h2>
<p>Zwei bis drei Tropfen im {L('aroma-diffuser-duftlampen','Aroma-Diffuser')} reichen. Mit kleinen Kindern, Katzen oder Vögeln im Haushalt lass ätherische Öle besser weg.</p>
<h2>So wird daraus eine Routine</h2>
<p>Fang mit einer Idee an und bleib zwei Wochen dabei. Erst dann kommt die nächste dazu.</p>
''',[('Wie fange ich mit Self-Care an?','Mit einer einzigen kleinen Gewohnheit, die weniger als fünf Minuten braucht.'),('Brauche ich dafür Produkte?','Nein. Wasser, Tageslicht und Pausen kosten nichts. Roller, Lampe oder Diffuser sind eine angenehme Ergänzung.'),('Wie bleibe ich dran?','Häng die neue Gewohnheit an etwas, das du sowieso tust, zum Beispiel ans Kaffeekochen.')])
T['sommer-2026-must-haves-festival-strand-reise']=(f'''<p>Festival, Badi, Ferien: Im Sommer bist du viel unterwegs. Diese sieben Dinge gehören in die Tasche.</p>
<h2>1. Sonnenbrille mit UV-Schutz</h2>
<p>UV400 ist Pflicht, polarisierte Gläser sind am Wasser angenehm. {L('sonnenbrillen-alle','Sonnenbrillen ansehen')}</p>
<h2>2. Trinkflasche</h2>
<p>An vielen Festivals darfst du eine leere Flasche mitnehmen und gratis auffüllen. Prüfe vorher, ob Metall erlaubt ist. {L('trinkflaschen-thermosflaschen','Trinkflaschen')}</p>
<h2>3. Schmales Kartenetui</h2>
<p>Karte, Ausweis und ein paar Noten, mehr brauchst du nicht. {L('kartenhalter-kartenetuis','Kartenetuis')}</p>
<h2>4. Strandtasche</h2>
<p>Aus Mesh fällt der Sand hindurch, aus Stroh sieht sie auch in der Stadt gut aus. {L('strand','Strandtaschen')}</p>
<h2>5. Kopfbedeckung</h2>
<p>Eine Cap schützt das Gesicht, ein Hut mit Krempe auch Ohren und Nacken. {L('damen-kopfbedeckung-caps','Caps')}</p>
<h2>6. Kleiner Ventilator</h2>
<p>Ein Modell mit Akku hilft im Zelt und im Zug. {L('ventilatoren-handventilatoren','Handventilatoren')}</p>
<h2>7. Picknickdecke</h2>
<p>Mit beschichteter Unterseite bleibt sie auf feuchtem Gras trocken. {L('picknick-strand','Picknick und Strand')}</p>
<h2>Nicht vergessen</h2>
<p>Sonnencreme, Pflaster, Ladekabel und ein dünner Pullover für den Abend.</p>
''',[('Was darf ich ans Festival mitnehmen?','Das legt jedes Festival selbst fest. Glasflaschen sind meist verboten, bei Metallflaschen lohnt sich ein Blick auf die Website.'),('Welche Sonnenbrille eignet sich für den Strand?','Eine mit UV400 und Tönungskategorie 3. Polarisierte Gläser nehmen zusätzlich die Spiegelung vom Wasser.'),('Wie lange dauert die Lieferung?','Artikel ab Schweizer Lager sind meist in 2 bis 3 Werktagen da, Direktversand dauert 10 bis 20 Werktage. Bestell also rechtzeitig vor den Ferien.')])
A=[]
for h,(body,F) in T.items():
    alt=Q[('article',h)]['body'];b=body+block(alt)+faq(F);assert 'ß' not in body and '—' not in body,h
    A.append(dict(art='article',h=h,id=Q[('article',h)]['id'],alt=alt,neu=b))
E={}
def r(h,a,n,z=1):
    k=next(x for x in Q if x[0]=='article' and x[1].startswith(h));t=E.get(k,Q[k]['body']);p=re.compile(r'\s+'.join(re.escape(w) for w in a.split()));c=len(p.findall(t))
    if c<1 or(z and c!=z):raise SystemExit(f'{h}: {c} Treffer für {a[:80]}')
    E[k]=p.sub(lambda m:n,t)
exec(open('alt7stellen.py',encoding='utf8').read())
for k,t in E.items():
    if t!=Q[k]['body']:A.append(dict(art='article',h=k[1],id=Q[k]['id'],alt=Q[k]['body'],neu=t))
json.dump(A,open('alt7.json','w'),ensure_ascii=False);print(len(A),[a['h'][:30] for a in A])
