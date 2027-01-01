/* Ein Vorschlag pro 4/4-Takt. Tonhöhe der Aufnahme und Griffe am Kapo
   getrennt halten. Fehlende Töne werden nicht aus Nachbartakten ergänzt. */
window.FokusSong=(()=>{
 'use strict';
 const namen=Object.freeze([...Akkord.namen,...Akkord.namen.map(n=>n+'m')]);
 function puls(buffer){
   const p=SongPuls.analyse(buffer);
   if(!p)return {bpm:null,offset:0,sicher:false};
   const schlag=60/p.bpm,takt=4*schlag;
   let offset=p.offset;
   // Eine lautere Stelle kann als erster Puls erscheinen. Vorangehende
   // ganze Takte nur bei hörbarer Eins und zwei weiteren Schlägen einbeziehen.
   if(offset>=takt&&offset<=40){
     const anschlaege=SongPuls.anschlaege(buffer,0,offset);
     const trifft=t=>anschlaege.some(a=>Math.abs(a-t)<.045);
     while(offset>=takt-.005){
       const vor=Math.max(0,offset-takt);
       if(!trifft(vor)||[1,2,3].filter(i=>trifft(vor+i*schlag)).length<2)break;
       offset=vor;
     }
   }
   return {bpm:p.bpm,offset,sicher:p.confidence>=.67};
 }
 function akkorde(buffer,startSeconds,bpm,takte=4){
   const anzahl=Number.isInteger(takte)?Math.min(8,Math.max(0,takte)):0;
   if(!Number.isFinite(startSeconds)||startSeconds<0||!Number.isFinite(bpm)||bpm<=0)
     return Array(anzahl).fill('?');
   return Akkord.analyse(buffer,startSeconds,bpm,anzahl).map(({chord})=>
     chord?namen[chord.root+(chord.minor?12:0)]:'?');
 }

 // Deutsche Schreibweise mit B und H. Auch F# und Gb ergeben Fis.
 const anders=new Map(Object.entries({
   'C#':'Cis',Db:'Cis',Des:'Cis','D#':'Es',Eb:'Es',Dis:'Es',
   'F#':'Fis',Gb:'Fis',Ges:'Fis','G#':'As',Ab:'As',Gis:'As',
   'A#':'B',Bb:'B',Ais:'B'
 }));
 function griff(akkord,kapo){
   if(typeof akkord!=='string'||!Number.isInteger(kapo)||kapo<0||kapo>11)return '?';
   const ton=akkord.trim().replace('♯','#').replace('♭','b');
   const moll=ton.endsWith('m'),grund=moll?ton.slice(0,-1):ton;
   const nr=Akkord.namen.indexOf(anders.get(grund)||grund);
   if(nr<0)return '?';
   const name=namen[(nr+12-kapo)%12+(moll?12:0)];
   return Object.hasOwn(FokusPlan.tab,name)?name:'?';
 }
 function griffe(akkorde,kapo=0){
   return akkorde.map(a=>griff(a,kapo));
 }
 function kapo(akkorde){
   // Ein Kapo für die ganze Stelle. Die tiefste Lage mit den meisten
   // spielbaren Takten gewinnt. Bereits spielbare Stellen bleiben offen.
   let bund=0,beste=0;
   for(let i=0;i<12;i++){
     const anzahl=griffe(akkorde,i).filter(g=>g!=='?').length;
     if(anzahl>beste){bund=i;beste=anzahl}
   }
   return bund;
 }
 return Object.freeze({puls,akkorde,griffe,kapo,namen});
})();
