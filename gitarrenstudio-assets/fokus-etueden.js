/* Zwei Takte pro Aufgabe. Akzente zählen über die Taktgrenze hinweg ab null. */
window.FokusEtueden=(()=>{
 'use strict';
 const liste=[
   {
     id:'technik1',gruppe:'technik',titel:'Wechsel auf die Eins',
     ziel:'Beide Griffe klingen vom ersten Schlag an klar.',
     tipp:'Lass den ersten Griff bis zur Vier klingen. Setze die Finger für die nächste Eins zusammen auf.',
     start:54,bpm:88,chords:['Am','C'],muster:['D.......','D...D...'],akzente:[0,8]
   },
   {
     id:'technik2',gruppe:'technik',titel:'Der letzte Aufschlag',
     ziel:'Der Rückweg zum ersten Griff dauert nur eine Achtel.',
     tipp:'Im zweiten Takt streifst du auf «Vier und» die drei dünnen Saiten. Dann direkt zum ersten Griff.',
     start:60,bpm:96,chords:['Em','G'],muster:['D...D.D.','D...D..U'],akzente:[0,8,15]
   },
   {
     id:'technik3',gruppe:'technik',titel:'Zwei Wege zum Wechsel',
     ziel:'Die Eins sitzt nach einem Abschlag und nach einem Aufschlag.',
     tipp:'Takt eins endet abwärts auf Vier. Takt zwei hat danach noch einen Aufschlag. Bleib im Puls.',
     start:66,bpm:108,chords:['D','Am'],muster:['D.DU.UD.','D.DU.UDU'],akzente:[0,5,8,13]
   },
   {
     id:'technik4',gruppe:'technik',titel:'Präzise auf den Bass',
     ziel:'Der erste Abschlag trifft sofort die tiefste Saite des neuen Griffs.',
     tipp:'Sieh kurz vor der Eins zur neuen Basssaite. Halte den letzten Aufschlag dicht an der hohen E-Saite.',
     start:72,bpm:124,chords:['G','D'],muster:['DUDU.UDU','D..UDUDU'],akzente:[0,6,8,14]
   },
   {
     id:'timing1',gruppe:'timing',titel:'Nur auf «und»',
     ziel:'Vier Aufschläge tragen den zweiten Takt.',
     tipp:'Schwing auf jeder Zahl abwärts. Im zweiten Takt berührst du die Saiten nur auf dem Rückweg.',
     start:58,bpm:94,chords:['Em','Am'],muster:['D..U.UD.','.U.U.U.U'],akzente:[0,6,9,13]
   },
   {
     id:'timing2',gruppe:'timing',titel:'Drei, drei, zwei',
     ziel:'Die Akzente teilen acht Achtel in drei, drei und zwei.',
     tipp:'Betone die Eins, «Zwei und» und die Vier. Der zusätzliche Aufschlag ganz am Schluss bleibt leise.',
     start:64,bpm:108,chords:['C','G'],muster:['D..U..D.','D..U..DU'],akzente:[0,3,6,8,11,14]
   },
   {
     id:'timing3',gruppe:'timing',titel:'Über die Taktgrenze',
     ziel:'Nach zwei leeren Schlägen triffst du die Zwei.',
     tipp:'Nach «Drei und» im ersten Takt zählst du «Vier und Eins und» leise weiter. Erst auf Zwei anschlagen.',
     start:70,bpm:118,chords:['A','E'],muster:['DUDU.U..','..DUD..U'],akzente:[0,5,10,15]
   },
   {
     id:'timing4',gruppe:'timing',titel:'Akzente auf Wanderschaft',
     ziel:'Durchgehende Achtel im Muster 3 + 3 + 3 + 3 + 2 + 2.',
     tipp:'Im zweiten Takt bleibt die Eins leise. Betone das erste Und, dann die Drei und die Vier.',
     start:76,bpm:132,chords:['Am','E'],muster:['DUDUDUDU','DUDUDUDU'],akzente:[0,3,6,9,12,14]
   },
   {
     id:'finger1',gruppe:'finger',titel:'Die Spitze des Arpeggios',
     ziel:'Die hohe E-Saite hebt sich in beiden Takten hörbar ab.',
     tipp:'Zupfe mit dem Ringfinger auf «Zwei und». Lass die Saite klingen, während du zu H und G zurückgehst.',
     start:50,bpm:84,chords:['Em','C'],muster:['pima.mi.','pima.mi.'],akzente:[3,11]
   },
   {
     id:'finger2',gruppe:'finger',titel:'Daumen als Puls',
     ziel:'Der Bass läuft in Vierteln unter wechselnden hohen Tönen.',
     tipp:'Der Daumen spielt auf jeder Zahl. Betone die hohe E-Saite auf «Vier und», im zweiten Takt auf «Drei und».',
     start:56,bpm:96,chords:['Am','G'],muster:['pipmpipa','pmpipapm'],akzente:[7,13]
   },
   {
     id:'finger3',gruppe:'finger',titel:'Vorgezogener Bass',
     ziel:'Der zweite Daumenton rückt um eine Achtel vor.',
     tipp:'Im ersten Takt spielt der Daumen auf Eins und Drei. Im zweiten schon auf Eins und «Zwei und».',
     start:62,bpm:104,chords:['C','D'],muster:['pimapiam','pampimai'],akzente:[0,4,8,11]
   },
   {
     id:'finger4',gruppe:'finger',titel:'Die Innenstimme',
     ziel:'Die H-Saite singt über einem gleichmässigen Achtellauf.',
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
