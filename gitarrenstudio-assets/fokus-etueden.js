/* Zwei Takte pro Aufgabe. Akzente zählen über die Taktgrenze hinweg ab null. */
window.FokusEtueden=(()=>{
 'use strict';
 const liste=[
   {
     id:'technik1',gruppe:'technik',titel:'Wechsel auf die Eins',
     ziel:'Beide Griffe klingen vom ersten Schlag an klar.',
     warum:'Wenn der erste Akkord lange ausklingt, hörst du genau, wie gross die Lücke vor dem nächsten Griff ist.',
     technik:'Auf «Vier und» löst du den Druck. Die Finger bleiben dicht über den Saiten und landen kurz vor der Eins.',
     kontrolle:'Verstummt der Akkord schon auf der Drei? Dann löst die Greifhand früher, als sie für den Wechsel braucht.',
     tipp:'Lass den ersten Griff bis zur Vier klingen. Setze die Finger für die nächste Eins zusammen auf.',
     start:54,bpm:88,chords:['Am','C'],muster:['D.......','D...D...'],akzente:[0,8]
   },
   {
     id:'technik2',gruppe:'technik',titel:'Der letzte Aufschlag',
     ziel:'Der Rückweg zum ersten Griff dauert nur eine Achtel.',
     warum:'Der helle Aufschlag am Ende zieht dich zur nächsten Eins. Dafür braucht er noch den Klang des zweiten Griffs.',
     technik:'Auf «Vier und» streift das Plektrum die drei dünnen Saiten. Gleich danach wechselt die Greifhand.',
     kontrolle:'Klingen beim letzten Aufschlag plötzlich leere Saiten mit? Vielleicht löst du den Griff schon vor dem Anschlag.',
     tipp:'Im zweiten Takt streifst du auf «Vier und» die drei dünnen Saiten. Dann direkt zum ersten Griff.',
     start:60,bpm:96,chords:['Em','G'],muster:['D...D.D.','D...D..U'],akzente:[0,8,15]
   },
   {
     id:'technik3',gruppe:'technik',titel:'Zwei Wege zum Wechsel',
     ziel:'Die Eins sitzt nach einem Abschlag und nach einem Aufschlag.',
     warum:'Am Ende beider Takte bleibt dein Puls gleich, obwohl du beim zweiten Wechsel nur halb so viel Zeit hast.',
     technik:'Auf «Vier und» schwingst du im ersten Takt frei nach oben. Im zweiten berührst du dabei die Saiten.',
     kontrolle:'Kommt die Eins nach dem Aufschlag später? Ein kürzerer Weg mit dem Plektrum schafft Platz für den Wechsel.',
     tipp:'Takt eins endet abwärts auf Vier. Takt zwei hat danach noch einen Aufschlag. Bleib im Puls.',
     start:66,bpm:108,chords:['D','Am'],muster:['D.DU.UD.','D.DU.UDU'],akzente:[0,5,8,13]
   },
   {
     id:'technik4',gruppe:'technik',titel:'Präzise auf den Bass',
     ziel:'Der erste Abschlag trifft sofort die tiefste Saite des neuen Griffs.',
     warum:'Der tiefste Ton prägt den ganzen Akkord. Eine zusätzliche Basssaite kann den Wechsel harmonisch verwischen.',
     technik:'Nach «Vier und» führst du das Plektrum zur tiefsten Saite des nächsten Griffs. Dort beginnt die Eins.',
     kontrolle:'Hörst du vor dem Akkord ein tiefes Brummen? Beim langsamen Abschlag hörst du, welche Saite zuerst klingt.',
     tipp:'Sieh kurz vor der Eins zur neuen Basssaite. Halte den letzten Aufschlag dicht an der hohen E-Saite.',
     start:72,bpm:124,chords:['G','D'],muster:['DUDU.UDU','D..UDUDU'],akzente:[0,6,8,14]
   },
   {
     id:'timing1',gruppe:'timing',titel:'Nur auf «und»',
     ziel:'Vier Aufschläge tragen den zweiten Takt.',
     warum:'Wenn die Zahlen stumm bleiben, hörst du die Achtel dazwischen als eigenen Rhythmus gegen den Viertelpuls.',
     technik:'Im zweiten Takt geht die Hand auf Eins leer abwärts. Auf «Eins und» streifst du die dünnen Saiten hinauf.',
     kontrolle:'Fällt ein Aufschlag mit deinem Fuss auf eine Zahl? Er gehört genau in die Mitte zwischen zwei Fussschlägen.',
     tipp:'Schwing auf jeder Zahl abwärts. Im zweiten Takt berührst du die Saiten nur auf dem Rückweg.',
     start:58,bpm:94,chords:['Em','Am'],muster:['D..U.UD.','.U.U.U.U'],akzente:[0,6,9,13]
   },
   {
     id:'timing2',gruppe:'timing',titel:'Drei, drei, zwei',
     ziel:'Die Akzente teilen acht Achtel in drei, drei und zwei.',
     warum:'Zwei lange Abstände und ein kurzer erzeugen den Schwung. Die Achtel darunter bleiben gleich lang.',
     technik:'Nach der Eins schwingt die Hand zweimal leer. Auf «Zwei und» setzt du den zweiten Akzent von unten.',
     kontrolle:'Hörst du den letzten Aufschlag als vierten Akzent? Wenn du ihn leichter spielst, treten die drei Akzente klar hervor.',
     tipp:'Betone die Eins, «Zwei und» und die Vier. Der zusätzliche Aufschlag ganz am Schluss bleibt leise.',
     start:64,bpm:108,chords:['C','G'],muster:['D..U..D.','D..U..DU'],akzente:[0,3,6,8,11,14]
   },
   {
     id:'timing3',gruppe:'timing',titel:'Über die Taktgrenze',
     ziel:'Nach zwei leeren Schlägen triffst du die Zwei.',
     warum:'Die ausgelassene Eins hält die Spannung über den Taktstrich. Erst die Zwei gibt der Phrase wieder Gewicht.',
     technik:'Nach «Drei und» schwingt deine Hand zweimal ab und auf. Erst auf Zwei trifft das Plektrum wieder die Saiten.',
     kontrolle:'Landet dein Wiedereinsatz einen Schlag zu früh? Zwischen dem letzten Aufschlag und der Zwei liegen vier leere Achtel.',
     tipp:'Nach «Drei und» im ersten Takt zählst du «Vier und Eins und» leise weiter. Erst auf Zwei anschlagen.',
     start:70,bpm:118,chords:['A','E'],muster:['DUDU.U..','..DUD..U'],akzente:[0,5,10,15]
   },
   {
     id:'timing4',gruppe:'timing',titel:'Akzente auf Wanderschaft',
     ziel:'Durchgehende Achtel im Muster 3 + 3 + 3 + 3 + 2 + 2.',
     warum:'Die Dreiergruppen verschieben die Betonung über den Taktstrich. Zwei kurze Gruppen bringen dich zurück zur Eins.',
     technik:'Im zweiten Takt streifst du die Eins ganz leicht. Auf «Eins und» gibst du dem Aufschlag mehr Gewicht.',
     kontrolle:'Werden die Achtel vor jedem Akzent kürzer? Bei einem gleichmässigen Pendel ändert sich nur die Lautstärke.',
     tipp:'Im zweiten Takt bleibt die Eins leise. Betone das erste Und, dann die Drei und die Vier.',
     start:76,bpm:132,chords:['Am','E'],muster:['DUDUDUDU','DUDUDUDU'],akzente:[0,3,6,9,12,14]
   },
   {
     id:'finger1',gruppe:'finger',titel:'Die Spitze des Arpeggios',
     ziel:'Die hohe E-Saite hebt sich in beiden Takten hörbar ab.',
     warum:'Die kleine Lücke auf der Drei gibt dem höchsten Ton Raum. So hörst du eine Melodie im gebrochenen Akkord.',
     technik:'Auf «Zwei und» zieht der Ringfinger die hohe E-Saite zur Handfläche. Danach bleibt die Fingerspitze frei.',
     kontrolle:'Bricht der hohe Ton auf der Drei ab? Vielleicht setzt der Ringfinger schon wieder auf der Saite auf.',
     tipp:'Zupfe mit dem Ringfinger auf «Zwei und». Lass die Saite klingen, während du zu H und G zurückgehst.',
     start:50,bpm:84,chords:['Em','C'],muster:['pima.mi.','pima.mi.'],akzente:[3,11]
   },
   {
     id:'finger2',gruppe:'finger',titel:'Daumen als Puls',
     ziel:'Der Bass läuft in Vierteln unter wechselnden hohen Tönen.',
     warum:'Ein ruhiger Bass macht hörbar, wie der hohe Akzent im zweiten Takt einen ganzen Schlag nach vorne rückt.',
     technik:'Auf «Drei und» im zweiten Takt zupft der Ringfinger kräftiger. Der Daumen bleibt für die Vier dicht am Bass.',
     kontrolle:'Wird der Bass nach dem hohen Ton ebenfalls lauter? Vielleicht bewegt sich die ganze Hand mit dem Ringfinger.',
     tipp:'Der Daumen spielt auf jeder Zahl. Betone die hohe E-Saite auf «Vier und», im zweiten Takt auf «Drei und».',
     start:56,bpm:96,chords:['Am','G'],muster:['pipmpipa','pmpipapm'],akzente:[7,13]
   },
   {
     id:'finger3',gruppe:'finger',titel:'Vorgezogener Bass',
     ziel:'Der zweite Daumenton rückt um eine Achtel vor.',
     warum:'Im zweiten Takt nimmt der Bass die Drei vorweg. Die hohe Stimme läuft weiter und hält den Puls hörbar.',
     technik:'Auf «Zwei und» spielt der Daumen im zweiten Takt den Bass. Auf Drei übernimmt der Zeigefinger die G-Saite.',
     kontrolle:'Hörst du im zweiten Takt auch auf Drei einen Bass? Dort klingt der vorige Ton weiter, der Daumen ruht.',
     tipp:'Im ersten Takt spielt der Daumen auf Eins und Drei. Im zweiten schon auf Eins und «Zwei und».',
     start:62,bpm:104,chords:['C','D'],muster:['pimapiam','pampimai'],akzente:[0,4,8,11]
   },
   {
     id:'finger4',gruppe:'finger',titel:'Die Innenstimme',
     ziel:'Die H-Saite singt über einem gleichmässigen Achtellauf.',
     warum:'Ein stärkerer Ton in der Mitte des Akkords lässt eine zweite Melodie zwischen Bass und hoher E-Saite entstehen.',
     technik:'Im zweiten Takt zupft der Mittelfinger auf «Zwei und» und «Vier und» etwas kräftiger. Die Hand bleibt ruhig.',
     kontrolle:'Bleibt die hohe E-Saite im Ohr? Ein leichterer Ringfinger lässt die betonte H-Saite deutlicher hervortreten.',
     tipp:'Betone nur den Mittelfinger. Er spielt zuerst auf Zwei und Vier, dann jeweils eine Achtel später.',
     start:66,bpm:116,chords:['G','Am'],muster:['pimapima','piampiam'],akzente:[2,6,11,15]
   },
   {
     id:'technik5',gruppe:'technik',titel:'Bass und Antwort',
     ziel:'Nach den hellen Aufschlägen klingt der neue Griff bis zum Bass.',
     warum:'Die dünnen Saiten antworten auf den vollen Akkord. Die nächste Eins bekommt ihr Gewicht durch den tiefen Ton.',
     technik:'Bei «Vier und» streift die Spitze nur die drei dünnen Saiten. Führe das Plektrum in einem Bogen zur neuen Basssaite.',
     kontrolle:'Klingt die zweite Eins dünn? Spiele nur «Vier und, Eins» und höre auf den ersten tiefen Ton.',
     tipp:'Zwei Aufschläge im ersten Takt, drei im zweiten. Lass auf der nächsten Eins den Bass hören.',
     start:74,bpm:128,chords:['D','G'],muster:['D....U.U','D..U.U.U'],akzente:[0,8]
   },
   {
     id:'technik6',gruppe:'technik',titel:'Auftakt zum Wechsel',
     ziel:'Der kurze Lauf vor der Eins beginnt im zweiten Takt eine Achtel früher.',
     warum:'Bei zwei Anschlägen führt die Hand abwärts, bei dreien aufwärts. In beiden Fällen bleibt gleich viel Zeit für den Griffwechsel.',
     technik:'Beginne den ersten Lauf auf Vier mit einem Abschlag. Im zweiten Takt startest du schon auf «Drei und» von unten.',
     kontrolle:'Wird der zweite Lauf schneller? Sprich «und Vier und Eins» in gleich langen Abständen und spiele die vier Silben mit.',
     tipp:'Erst «Vier und», dann «Drei und, Vier und». Halte den alten Griff bis zum letzten Aufschlag.',
     start:78,bpm:132,chords:['C','D'],muster:['D.....DU','D....UDU'],akzente:[0,6,8,13]
   },
   {
     id:'technik7',gruppe:'technik',titel:'Lautlos zurück',
     ziel:'Der Griffwechsel gelingt nach einem hellen Aufschlag und nach einem vollen Abschlag.',
     warum:'Am Ende des ersten Takts steht das Plektrum schon über den Saiten. Am Ende des zweiten muss es erst lautlos zurück.',
     technik:'Lass «Vier und» im ersten Takt klingen. Im zweiten spielst du die Vier abwärts und holst die Hand knapp vor den Saiten hoch.',
     kontrolle:'Kratzt es nach der letzten Vier? Drehe die Plektrumspitze beim leeren Rückweg ein wenig aus der Saitenebene.',
     tipp:'Wechsle nach «Vier und» direkt. Beim Rückwechsel bleibt «Vier und» ein lautloser Aufschwung.',
     start:82,bpm:136,chords:['E','A'],muster:['D...DU.U','D..U.UD.'],akzente:[0,4,7,8,11,14]
   },
   {
     id:'technik8',gruppe:'technik',titel:'Der ausgelassene Schlag',
     ziel:'Der letzte Aufschlag führt trotz der Lücke auf Drei wieder zur vollen Eins.',
     warum:'Im zweiten Takt klingt «Zwei und» über die Drei hinweg. Diese Bindung gibt der Begleitung Schub.',
     technik:'Spiele ab «Zwei und» fünf Achtel in Folge. Beim zweiten Griff schwingt die Hand auf Drei leer abwärts und trifft auf «Drei und» wieder.',
     kontrolle:'Knackt es auf der zweiten Drei? Lass den Griff bis zur Vier stehen und prüfe, ob die Schlaghand frei vorbeischwingt.',
     tipp:'Betone «Zwei und». Lass die Drei nur im zweiten Takt aus. Die letzte Achtel führt zum Wechsel.',
     start:86,bpm:140,chords:['G','C'],muster:['D..UDUDU','D..U.UDU'],akzente:[0,3,6,8,11,14]
   },
   {
     id:'timing5',gruppe:'timing',titel:'Son-Clave in 3–2',
     ziel:'Drei Schläge im ersten Takt und zwei Antworten im zweiten bilden eine Son-Clave.',
     warum:'Auf der Dreierseite zieht «Zwei und» nach vorn. Die Zweierseite antwortet mit zwei klaren Vierteln und lässt Raum.',
     technik:'Klatsche Eins, «Zwei und», Vier. Zähle die nächste Eins stumm mit und antworte auf Zwei und Drei. Übertrage das auf die Saiten.',
     kontrolle:'Hörst du fünf Schläge? Zwischen der Vier und der Antwort auf Zwei liegt genau der Platz für eine stumme Eins.',
     tipp:'Spiele Eins, «Zwei und», Vier. Lass die nächste Eins frei und antworte auf Zwei und Drei.',
     start:78,bpm:134,chords:['Am','E'],muster:['D..U..D.','..D.D...'],akzente:[0,3,6,10,12]
   },
   {
     id:'timing6',gruppe:'timing',titel:'Eine Achtel später',
     ziel:'Die gleiche Figur rückt im zweiten Takt um eine Achtel nach hinten.',
     warum:'Die Abstände der vier Töne bleiben gleich. Durch die Verschiebung tauschst du bei jedem Ton die Anschlagrichtung.',
     technik:'Spiele Eins, Zwei, «Zwei und» und Vier. Beginne die Antwort auf «Eins und». Die schnelle Zweiergruppe fällt nun auf «Zwei und» und Drei.',
     kontrolle:'Spiele nur den ersten und letzten Ton jedes Takts. Hörst du erst zwei Abschläge und dann zwei Aufschläge?',
     tipp:'Erste Figur von Eins bis Vier. Zweite Figur von «Eins und» bis «Vier und». Der Fuss hält die Viertel.',
     start:80,bpm:136,chords:['A','D'],muster:['D.DU..D.','.U.UD..U'],akzente:[0,6,9,15]
   },
   {
     id:'timing7',gruppe:'timing',titel:'Halftime im Refrain',
     ziel:'Der Puls bleibt gleich, während sich die betonten Schläge halbieren.',
     warum:'Akzente auf Zwei und Vier treiben die Strophe an. Ein einziger Akzent auf Drei lässt den Refrain doppelt so weit wirken.',
     technik:'Lass im ersten Takt auf Zwei und Vier etwas mehr Plektrum in die Saiten eintauchen. Im zweiten gibst du nur der Drei Gewicht.',
     kontrolle:'Bleiben alle sechzehn Anschläge gleich weit auseinander? Zähle beide Takte laut und klopfe nur die Akzente dazu.',
     tipp:'Erst Zwei und Vier, dann nur die Drei betonen. Spiele alle übrigen Achtel so leicht wie möglich.',
     start:82,bpm:138,chords:['C','Am'],muster:['DUDUDUDU','DUDUDUDU'],akzente:[2,6,12]
   },
   {
     id:'timing8',gruppe:'timing',titel:'Fünfer über vier',
     ziel:'Fünf plus fünf plus sechs Achtel füllen zwei Takte.',
     warum:'Der zweite Akzent fällt auf einen Aufschlag. Erst nach dem Taktwechsel landet die Betonung wieder auf einer Zahl.',
     technik:'Betone Eins und «Drei und» im ersten Takt. Gehe leicht über die nächste Eins hinweg und gib erst der Zwei Gewicht.',
     kontrolle:'Fällt die letzte Betonung auf die zweite Eins? Zähle ab «Drei und» fünf Achtel weiter, bis du auf Zwei landest.',
     tipp:'Betone Eins, «Drei und» und im nächsten Takt Zwei. Ab dort bleiben sechs Achtel bis zum Neubeginn.',
     start:84,bpm:140,chords:['Em','D'],muster:['DUDUDUDU','DUDUDUDU'],akzente:[0,5,10]
   },
   {
     id:'finger5',gruppe:'finger',titel:'Sprung zur hohen Saite',
     ziel:'Nach dem Bass klingt die hohe E-Saite klar über den beiden Mittelstimmen.',
     warum:'Der grosse Sprung zwischen den äusseren Stimmen lässt die Melodie über der Begleitung schweben.',
     technik:'Nach dem Bass antwortet der Ringfinger auf «Eins und». Dann folgen H und G. Am Ende des zweiten Takts tauschst du die Reihenfolge der inneren Saiten.',
     kontrolle:'Hörst du zwischen Bass und Melodie einen zusätzlichen Ton? Übe nur Daumen und Ringfinger, bis der Sprung sauber klingt.',
     tipp:'Lass auf «Eins und» und «Drei und» die hohe E-Saite singen. Die beiden inneren Saiten bleiben leise.',
     start:68,bpm:120,chords:['Am','G'],muster:['pamipami','pamipaim'],akzente:[1,5,9,13]
   },
   {
     id:'finger6',gruppe:'finger',titel:'Spiegel im Arpeggio',
     ziel:'Die Melodie kehrt nach dem höchsten Ton in gleichmässigen Achteln zurück.',
     warum:'Wenn der Ringfinger den Wendepunkt betont, hörst du trotz wechselnder Reihenfolge in beiden Takten denselben Bogen.',
     technik:'Der Daumen startet. Zupfe G, H und die hohe E-Saite, dann H und G. Im zweiten Takt tauschen G und H auf beiden Wegen die Plätze.',
     kontrolle:'Bleibt nach dem hohen Ton eine Lücke? Halte den nächsten Finger schon über seiner Saite, während der Ringfinger zupft.',
     tipp:'Der höchste Ton sitzt auf «Zwei und». Auf Vier spielt der Daumen. Die letzte Achtel bleibt frei.',
     start:72,bpm:124,chords:['C','G'],muster:['pimamip.','pmiaimp.'],akzente:[3,11]
   },
   {
     id:'finger7',gruppe:'finger',titel:'Bass in drei Gruppen',
     ziel:'Der Daumen teilt jeden Takt in drei, zwei und drei Achtel.',
     warum:'Die beiden vorgezogenen Basstöne lassen die Oberstimme gegen den Viertelpuls schwingen.',
     technik:'Spiele den Bass auf Eins, «Zwei und» und «Drei und». Zwischen die letzten beiden Bässe passt auf Drei genau ein hoher Ton.',
     kontrolle:'Bleibt der mittlere Abstand kurz? Spiele die drei Bässe allein und sprich dabei «eins zwei drei, eins zwei, eins zwei drei».',
     tipp:'Der Daumen bleibt gleich. Auf Drei antwortet erst der Ringfinger, im zweiten Takt der Mittelfinger.',
     start:76,bpm:130,chords:['D','A'],muster:['pimpapmi','paipmpia'],akzente:[0,3,5,8,11,13]
   },
   {
     id:'finger8',gruppe:'finger',titel:'Melodie gegen den Bass',
     ziel:'Die Melodie auf den dünnen Saiten verschiebt sich über einem stabilen Viertelbass.',
     warum:'Die Basslinie gibt Halt, während die hohen Töne eine eigene Phrase aus drei plus drei plus zwei Offbeats bilden.',
     technik:'Der Daumen spielt alle Zahlen. Auf den acht «und» wechseln Ring-, Mittel- und Zeigefinger reihum. Der Ringfinger setzt dreimal einen Akzent.',
     kontrolle:'Hörst du die hohe E-Saite auf «Eins und», «Vier und» und im zweiten Takt auf «Drei und»? Singe die drei Töne zum Bass.',
     tipp:'Zupfe auf jedem «und» weiter im Kreis. Nach dem Griffwechsel beginnt der Mittelfinger auf der H-Saite.',
     start:80,bpm:136,chords:['G','D'],muster:['papmpipa','pmpipapm'],akzente:[1,7,13]
   }
 ].map(e=>{
   Object.freeze(e.chords);Object.freeze(e.muster);Object.freeze(e.akzente);
   return Object.freeze(e);
 });

 function plan(etude,chords=etude.chords,bpm=etude.start){
   if(!Array.isArray(chords)||!chords.length||!Number.isFinite(bpm)||bpm<=0)throw new RangeError('Griffe oder Tempo fehlen.');
   const bars=[chords[0],chords[1]??chords[0]];
   if(!bars.every(g=>Object.hasOwn(FokusPlan.tab,g)))throw new RangeError('Unbekannter Griff.');
   const typ=etude.gruppe==='finger'?'zupfen':'pop',step=30/bpm,hits=[];
   // FokusPlan liefert Fingersatz, Plektrumrichtung und das Ende jeder
   // Saite. Der zweite Takt bekommt dieselbe Zeitbasis wie der erste.
   for(let i=0;i<2;i++){
     const teil=FokusPlan.plan({chords:bars,pattern:typ,eigen:etude.muster[i]},i,bpm);
     const feld=t=>i*8+Math.round(t/step);
     for(const h of teil.hits){
       const j=feld(h.zeit);
       h.zeit=j*step;
       h.bis=feld(h.bis)*step;
       for(const nr of Object.keys(h.enden))h.enden[nr]=feld(h.enden[nr])*step;
       h.pegel=etude.akzente.includes(j)?(h.auf?1.02:1.14):(h.auf ? .62 : .8);
       hits.push(h);
     }
   }
   return {step,hits,bars,pat:etude.muster.join(''),dauer:16*step,typ};
 }
 return Object.freeze({liste:Object.freeze(liste),plan});
})();
