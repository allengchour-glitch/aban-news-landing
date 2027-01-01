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
