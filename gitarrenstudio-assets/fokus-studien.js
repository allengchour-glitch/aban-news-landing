// Die Bibliothek öffnet dieselben Tabs, Kameras und gespeicherten Übestände wie das Studio.
window.FokusStudien=(()=>{
 'use strict';
 const liste=[];
 function spieler(id,zeigen){
   return zurueck=>{
     const dialog=document.getElementById(id);
     if(!dialog||dialog.open)return false;
     zeigen();
     if(!dialog.open)return false;
     // Erst zurück, wenn der Spieler seine Audiouhr und die 3D-Kamera freigegeben hat.
     dialog.addEventListener('close',()=>zurueck?.(),{once:true});
     return true;
   };
 }
 const studie=(uebung,lied='')=>spieler('studien',()=>window.DanielStudien.oeffnen({uebung,lied}));
 if(window.DanielStudien&&window.StudienMusik){
   const aufbau=new Set(['finger-blaue-stunde','solo-rauchblau','harmonie-anker','perc-drei','perc-sechs','perc-slap']);
   for(const [gruppe,kurs,technik] of [
     ['finger',window.StudienFinger,'Fingerstyle Fingerpicking Zupfen'],
     ['solo',window.StudienSolo,'Plektrum Wechselschlag Melodie'],
     ['wechsel',window.StudienHarmonie,'Akkorde Harmonie Stimmführung'],
     ['beat',window.StudienPercussion,'Percussion Rhythmus Drumming']
   ]){
     for(const u of kurs){
       const titel=u.id==='perc-drei'?'Drei Kicks mit Ghost Notes':u.titel;
       liste.push({
         id:'studie-'+u.id,titel,gruppe,stufe:aufbau.has(u.id)?'aufbau':'profi',bpm:u.bpm,
         ziel:'2 Takte · '+u.technik,
         woerter:['Etüden Etueden 3D Tabs',technik,u.titel,u.tonart,...u.takte.map(t=>t.akkord)],
         oeffnen:studie(u.id)
       });
     }
   }
   // Die übrigen drei Lieder haben bereits einen Eintrag in FokusPlan.
   // In der Liedansicht kann man zwischen allen vier Rollen und sechs Mustern wechseln.
   for(const l of window.StudienLieder){
     if(!['wellerman','aura','auld'].includes(l.id))continue;
     const takte=l.teile.reduce((n,t)=>n+t.takte.length,0);
     liste.push({
       id:'studie-lied-'+l.id,titel:l.titel,gruppe:'lied',stufe:'aufbau',bpm:l.bpm,
       ziel:takte+' Takte · Melodie mit zweiter Gitarre',
       woerter:['3D Tabs Solo Plektrum Begleitung Fingerstyle Akkorde Percussion',l.quelle,l.tonart],
       oeffnen:studie('solo-wendepunkt',l.id)
     });
   }
 }
 if(window.Stuecke&&window.STUECKE){
   // Bereits enthaltene Lieder, auch mit übersetztem Titel oder anderer Begleitung.
   const vorhanden=new Set(['saints','freude','freudebeat','glocken','jakobbeat','funkel','sternbeat','blauestunde']);
   const einstieg={auftritt:'Em, Am und D mit Kick und Tap',stomp:'Kick und Snare mit Akkorden',abendlied:'Melodie auf H und hohem E'};
   for(const s of window.STUECKE){
     if(vorhanden.has(s.id)||s.link)continue;
     const stufe=s.profi||s.stufe==='Profi'?'profi':s.stufe==='Start'||s.id==='abendlied'?'einstieg':'aufbau';
     const takte=window.Stuecke.ablauf(s).length;
     liste.push({
       id:'studie-stueck-'+s.id,titel:s.titel,gruppe:'lied',stufe,bpm:s.bpm,
       ziel:takte+' Takte · '+(einstieg[s.id]||s.art),
       woerter:['3D Tabs Stück',s.stil||'',s.stil==='Groove'?'Percussion Drumming':'',s.art],
       oeffnen:spieler('stuecke',()=>window.Stuecke.oeffnen(s.id))
     });
   }
 }
 return {liste};
})();
