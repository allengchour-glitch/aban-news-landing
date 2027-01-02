// Jedes Ergebnis öffnet den spielbaren Unterrichtsplan. Tempo und Kapo zählen nicht als eigene Übungen.
window.FokusKatalog=(()=>{
 'use strict';
 const P=FokusPlan,Z=FokusZupfen,M=FokusMeister;
 const stufen={alle:'Alle Stufen',einstieg:'Einstieg',aufbau:'Aufbau',profi:'Profi'};
 const arten={alle:'Alle Techniken',finger:'Zupfen',plektrum:'Plektrum',schlag:'Schlagmuster',beat:'Percussion',wechsel:'Griffwechsel',timing:'Timing',lied:'Lieder'};
 const suche={finger:'fingerstyle fingerpicking',plektrum:'pick plektron',schlag:'strumming',beat:'kick tap perkussion',wechsel:'akkordwechsel',timing:'rhythmus',lied:'songs'};
 const art=k=>P.istBeat(k)?'beat':P.istPlektrum(k)?'plektrum':P.istZupfen(k)?'finger':'schlag';
 const liste=[];
 function aufnehmen(id,k,stufe,gruppe=art(k.pattern),titel=k.title,ziel=''){
   const woerter=[titel,k.title,stufen[stufe],arten[gruppe],suche[gruppe],k.pattern,arten[art(k.pattern)],
     ziel,...(gruppe==='beat'?[]:k.chords.flatMap(g=>[g,AkkordOhr.name(g)])),...(k.aliases||[])].map(P.normal);
   liste.push({id,k,stufe,gruppe,titel,ziel,woerter});
 }
 // Im ersten Bildschirm verschiedene Spielweisen anbieten.
 const grund=n=>aufnehmen('start'+n,P.lektion(n),n<6?'einstieg':'aufbau',
   ({1:'timing',2:'wechsel',7:'wechsel',9:'timing'})[n]);
 const einzeln=art=>aufnehmen(art,Z.stueck(art),['zupfen','plektrum','wechselschlag'].includes(art)?'einstieg':'aufbau',undefined,Z.muster[art][0]);
 grund(0);einzeln('zupfen');einzeln('plektrum');grund(5);
 aufnehmen('queen',Z.queen(false,3),'aufbau','lied','Bohemian Rhapsody','Queen · 4 Takte vereinfacht · Kapo 3');
 for(const n of [1,2,3,4,6,7,8,9,10])grund(n);
 for(const id of Object.keys(Z.muster))if(!['zupfen','plektrum'].includes(id))einzeln(id);
 for(const id of ['folk','backbeat','antwort'])aufnehmen(id,P.lesen(id),'aufbau');
 // Eigene kleine Studien. Ein Griff pro Takt.
 for(const [id,title,pattern,griffe,bpm,stufe,ziel] of [
   ['kadenz','Drei Griffe in G','easy','G C D G',58,'einstieg','Vom tiefen E über A zur D-Saite'],
   ['auflosen','Die Spannung löst sich','einmal','C Am G7 C',54,'einstieg','Den letzten Ton von G7 bis C tragen'],
   ['blues','Zwölf Takte Blues in A','folk','A A A A D D A A E D A E',78,'aufbau','In Takt neun mit E in die Schlusszeile'],
   ['reggae','Reggae auf den Zwischenzeiten','off','Am G Am G F G Am Am',74,'aufbau','Die Aufschläge kurz klingen lassen'],
   ['bass','Wechselbass in C','wechselbass','C Am Em G C Am G7 C',86,'profi','Die hohen Töne trotz Basswechsel halten'],
   ['sprung','Saitensprünge in Moll','saitensprung','Am G F E Am F G Am',84,'profi','Auch beim kleinen F die H-Saite frei treffen'],
   ['funk','Synkopen über acht Takte','funk','Em Am D G C Am D7 G',104,'profi','Trotz der Lücken gleichmässig weiterschwingen'],
   ['spanien','Andalusischer Schluss','spanisch','Am G F E F E Am Am',92,'profi','Auf Zwei tippen und direkt aufwärts spielen']
 ])aufnehmen(id,{title,pattern,chords:griffe.split(' '),bpm},stufe,['kadenz','auflosen'].includes(id)?'wechsel':undefined,title,ziel);
 P.lieder.forEach((k,i)=>aufnehmen('lied'+i,k,k.bpm>=88?'aufbau':'einstieg','lied',k.title,k.chords.length+' Takte · Begleitung'));
 for(const e of FokusEtueden.liste){
   aufnehmen(e.id,M.lehrgang(e,e.chords,0,false),'profi',e.gruppe==='technik'?'wechsel':e.gruppe,e.titel,e.ziel);
 }
 function oeffnen({optionen,element,start,anpassen,zurueck}){
   optionen('Übungen',zurueck);
   const kopf=element('div','');kopf.id='fkFilter';
   const suchfeld=element('input','',kopf);suchfeld.id='fkSuche';suchfeld.type='search';
   suchfeld.placeholder='Übung, Song oder Akkord';suchfeld.setAttribute('aria-label',suchfeld.placeholder);
   suchfeld.autocomplete='off';suchfeld.maxLength=100;
   function feld(id,label,optionen){
     const select=element('select','',kopf);select.id=id;select.setAttribute('aria-label',label);
     for(const [v,t] of Object.entries(optionen))select.add(new Option(t,v));
     select.onchange=zeigen;return select;
   }
   const technik=feld('fkTechnik','Spieltechnik',arten),stufe=feld('fkStufe','Stufe',stufen);
   const zeile=element('div','');zeile.id='fkKopf';
   const anzahl=element('span','',zeile);anzahl.setAttribute('role','status');
   const neu=element('button','Eigene Übung',zeile);neu.onclick=anpassen;
   const box=element('div','');box.id='fkListe';
   function zeigen(){
     const q=suchfeld.value.split(/\s+/).map(P.normal).filter(Boolean);
     const treffer=liste.filter(e=>(stufe.value==='alle'||e.stufe===stufe.value)&&
       (technik.value==='alle'||e.gruppe===technik.value)&&q.every(t=>e.woerter.some(w=>w.includes(t))));
     anzahl.textContent=treffer.length===liste.length?liste.length+' Übungen':treffer.length+' von '+liste.length;
     box.replaceChildren();
     if(!treffer.length){
       element('p','Keine passende Übung gefunden.',box);
       if(stufe.value!=='alle'&&technik.value!=='alle'){
         element('button',arten[technik.value]+' in allen Stufen',box).onclick=()=>{
           stufe.value='alle';suchfeld.value='';zeigen();
         };
       }
       element('button','Alle Übungen anzeigen',box).onclick=()=>{
         stufe.value=technik.value='alle';suchfeld.value='';zeigen();
       };
     }
     for(const e of treffer){
       const b=element('button','',box);b.dataset.kurs=e.id;b.dataset.stufe=e.stufe;
       const name=element('span','',b);
       element('small',arten[e.gruppe]+' · '+stufen[e.stufe],name);
       element('strong',e.titel,name);
       const beschreibung=e.ziel||(P.istBeat(e.k.pattern)?({beat:'Ballen und Fingerspitzen',holz:'Kick mit leisen Taps',backbeat:'Snare auf Zwei und Vier',antwort:'Zwei Motive mit Kick und Tap'})[e.k.pattern]:e.k.chords.join(' → '));
       element('span',beschreibung,name);
       const tempo=e.k.et?etuedenTempo(e.k):e.k.bpm;
       const zahl=element('span',tempo,b);element('small','BPM',zahl);
       b.onclick=()=>start(e.k,tempo);
     }
   }
   suchfeld.oninput=zeigen;zeigen();
 }
 function etuedenTempo(k){
   return Math.min(k.bpm,Math.max(M.finde(k.et).start,M.bestwert(k)+4));
 }
 return {oeffnen,anzahl:liste.length};
})();
