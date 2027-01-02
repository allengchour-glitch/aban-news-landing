// Jedes Ergebnis öffnet den spielbaren Unterrichtsplan. Tempo und Kapo zählen nicht als eigene Übungen.
window.FokusKatalog=(()=>{
 'use strict';
 const P=FokusPlan,Z=FokusZupfen,M=FokusMeister;
 const stufen={alle:'Alle Stufen',einstieg:'Einstieg',aufbau:'Aufbau',profi:'Profi'};
 const arten={alle:'Alle Techniken',finger:'Zupfen',plektrum:'Plektrum',schlag:'Schlagmuster',beat:'Percussion',wechsel:'Griffwechsel',timing:'Timing',lied:'Lieder & Stücke',solo:'Solo & Tabs',brett:'Griffbrett',skala:'Tonleitern',gehoer:'Gehör',noten:'Noten lesen'};
 const suche={finger:'fingerstyle fingerpicking',plektrum:'pick plektron',schlag:'strumming',beat:'kick tap perkussion',wechsel:'akkordwechsel',timing:'rhythmus',lied:'songs lieder stücke',solo:'melodie riffs tabs',brett:'fretboard griffbrett',skala:'scales tonleitern',gehoer:'ear training gehörbildung',noten:'notenlesen blattspiel'};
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
   aufnehmen(e.id,M.lehrgang(e,e.chords,0,false),'profi',e.gruppe==='technik'?'wechsel':e.gruppe,e.id==='timing1'?'Aufschläge zwischen den Zählzeiten':e.titel,e.ziel);
 }
 for(const [id,z] of Object.entries(window.FokusTechnik||{})){
   aufnehmen('technik-'+id,{title:z.titel,chords:z.griffe.slice(),pattern:id,bpm:z.bpm,aliases:z.woerter},z.stufe,z.gruppe,z.titel,z.ziel);
 }
 for(const quelle of [window.FokusTraining,window.FokusStudien,window.FokusKurse]){
   for(const e of quelle?.liste||[]){
     const w=[e.titel,e.ziel,stufen[e.stufe],arten[e.gruppe],suche[e.gruppe],...(e.woerter||[])];
     liste.push({...e,woerter:w.filter(Boolean).map(P.normal)});
   }
 }
 const gruppen={gehor:'gehoer',gehoer:'gehoer',gehortraining:'gehoer',gehoertraining:'gehoer',gehorbildung:'gehoer',eartraining:'gehoer',
   griffbrett:'brett',fretboard:'brett',tonleiter:'skala',tonleitern:'skala',skalen:'skala',scales:'skala',pentatonik:'skala',
   notenlesen:'noten',blattspiel:'noten',noten:'noten',solo:'solo',soli:'solo',tabs:'solo',schlagmuster:'schlag',perkussion:'beat',percussion:'beat'};
 function wunsch(t){
   const a=P.normal(t).replace(/^(?:zeigmir|ichmochte|ichwill|alle)/,'').replace(/(lernen|uben|zeigen|ubungen)$/,'');
   if(['heute','tagesplan','meintagesplan','wasubichheute','wasubeichheute','wassollichheute'].includes(a))return {modus:'heute'};
   if(['gemerkt','favoriten','meinefavoriten'].includes(a))return {modus:'favoriten'};
   if(Object.hasOwn(gruppen,a))return {technik:gruppen[a]};
   if(a==='einsteiger'||a==='einstieg'||a==='aufbau'||a==='profikurse')return {stufe:a==='aufbau'?a:a==='profikurse'?'profi':'einstieg'};
 }
 const schluessel=()=>window.Schueler?.key('aban.daniel.uebungen.v1')||'aban.daniel.uebungen.v1';
 // In der Cloud liegen nur Kennungen, Zahlen und die Antworten einer
 // unterbrochenen Runde. Aufgaben und Tonmaterial entstehen auf dem Gerät.
 const ids=new Set(liste.map(e=>e.id)),aufgaben=liste.filter(e=>e.erstellen);
 const zeit=v=>Number.isSafeInteger(v)&&v>=0?v:0;
 function auslesen(roh){
   const d=roh?JSON.parse(roh):null;
   const sterne=Array.isArray(d?.sterne)?[...new Set(d.sterne.filter(id=>ids.has(id)))]:[];
   const stufe=['einstieg','aufbau','profi'].includes(d?.stufe)?d.stufe:'einstieg';
   const punkte={},offen={};
   for(const {id} of aufgaben){
     const p=d?.punkte?.[id],o=d?.offen?.[id];
     if(Number.isInteger(p?.richtig)&&Number.isInteger(p.gesamt)&&p.richtig>=0&&p.gesamt>=1&&p.richtig<=p.gesamt&&p.gesamt<=32){
       punkte[id]={richtig:p.richtig,gesamt:p.gesamt,zeit:zeit(p.zeit)};
     }
     if(Number.isInteger(o?.start)&&o.start>0&&o.start<=4294967295&&typeof o.antworten==='string'&&/^[01]{1,24}$/.test(o.antworten)){
       offen[id]={start:o.start,antworten:o.antworten,zeit:zeit(o.zeit)};
     }
   }
   return {sterne,stufe,stufenzeit:zeit(d?.stufenzeit),punkte,offen};
 }
 function mischen(basis,hier,dort){
   const [a,h,d]=[basis,hier,dort].map(auslesen);
   // Ein entfernter Stern bleibt auch dann entfernt, wenn am zweiten Gerät
   // in der Zwischenzeit eine andere Übung dazukam.
   const sterne=[...new Set([...h.sterne,...d.sterne])].filter(id=>
     !a.sterne.includes(id)||h.sterne.includes(id)&&d.sterne.includes(id));
   const stufe=h.stufe===a.stufe?d:d.stufe===a.stufe||h.stufenzeit>=d.stufenzeit?h:d;
   const punkte={},offen={};
   for(const {id} of aufgaben){
     const p=(h.punkte[id]?.zeit??-1)>=(d.punkte[id]?.zeit??-1)?h.punkte[id]:d.punkte[id];
     if(p)punkte[id]=p;
     const o=(h.offen[id]?.zeit??-1)>=(d.offen[id]?.zeit??-1)?h.offen[id]:d.offen[id];
     if(o&&o.zeit>(p?.zeit??-1))offen[id]=o;
   }
   return JSON.stringify({sterne,stufe:stufe.stufe,stufenzeit:stufe.stufenzeit,punkte,offen});
 }
 function lesen(){
   try{return auslesen(localStorage.getItem(schluessel()))}catch{return auslesen()}
 }
 function schreiben(d){
   try{localStorage.setItem(schluessel(),JSON.stringify(d));window.DanielAbgleich?.merken();return true}catch{return false}
 }
 // Eine motorische Aufgabe, eine Hör- oder Leseaufgabe und ein musikalischer Einsatz.
 // Lokales Kalenderdatum, damit der Plan beim erneuten Öffnen gleich bleibt.
 function tagesplan(stufe){
   const d=new Date(),tag=Date.UTC(d.getFullYear(),d.getMonth(),d.getDate())/86400000;
   const auswahl=liste.filter(e=>e.stufe===stufe);
   return [['finger','plektrum','schlag','timing','wechsel','beat'],['gehoer','brett','skala','noten'],['lied','solo']].map((gruppen,i)=>{
     const teil=auswahl.filter(e=>gruppen.includes(e.gruppe));
     return teil.length?teil[(tag+i*7)%teil.length]:auswahl[i];
   }).filter(Boolean);
 }
 function oeffnen(a){
   const {optionen,element,start,anpassen,zurueck,extern}=a;
   const daten=lesen(),dialog=document.getElementById('fBlatt');
   const filter=a.filter||{};
   let modus=filter.modus||'alle';
   optionen('Übungen',zurueck);
   const kopf=element('div','');kopf.id='fkFilter';
   const reihe=element('div','',kopf);reihe.id='fkModus';
   const tabs={alle:'Alle',heute:'Heute',favoriten:'Gemerkt'};
   for(const [k,t] of Object.entries(tabs)){
     const b=element('button',t,reihe);b.dataset.auswahl=k;
     b.onclick=()=>{
       if(modus===k)return;
       modus=k;suchfeld.value='';technik.value='alle';stufe.value=k==='heute'?daten.stufe:'alle';
       zeigen();
     };
   }
   const suchfeld=element('input','',kopf);suchfeld.id='fkSuche';suchfeld.type='search';
   suchfeld.placeholder='Übung, Song oder Akkord';suchfeld.setAttribute('aria-label',suchfeld.placeholder);
   suchfeld.autocomplete='off';suchfeld.maxLength=100;suchfeld.value=filter.suche||'';
   function feld(id,label,optionen){
     const select=element('select','',kopf);select.id=id;select.setAttribute('aria-label',label);
     for(const [v,t] of Object.entries(optionen))select.add(new Option(t,v));
     select.onchange=zeigen;return select;
   }
   const technik=feld('fkTechnik','Spieltechnik',arten),stufe=feld('fkStufe','Stufe',stufen);
   technik.value=filter.technik||'alle';stufe.value=filter.stufe||(modus==='heute'?daten.stufe:'alle');
   const zeile=element('div','');zeile.id='fkKopf';
   const anzahl=element('span','',zeile);anzahl.setAttribute('role','status');
   const neu=element('button','Eigene Übung',zeile);
   const box=element('div','');box.id='fkListe';
   const ort=()=>({modus,technik:technik.value,stufe:stufe.value,suche:suchfeld.value,innen:box.scrollTop,scroll:dialog.scrollTop});
   const wieder=()=>{
     const filter=ort();
     return ()=>oeffnen({...a,filter});
   };
   neu.onclick=()=>anpassen(wieder());
   function ergebnis(id,richtig,gesamt){
     const d=lesen();
     delete d.offen[id];
     if(gesamt)d.punkte[id]={richtig,gesamt,zeit:Date.now()};
     schreiben(d);
   }
   function stand(id,start,antworten){
     const d=lesen();
     d.offen[id]={start,antworten,zeit:Date.now()};
     schreiben(d);
   }
   function starten(e,bpm){
     const rueckweg=wieder();
     if(e.erstellen)FokusAufgabe.oeffnen(e,{...a,zurueck:rueckweg,ergebnis,stand,fortsetzung:lesen().offen[e.id]});
     else if(e.oeffnen)extern(e,rueckweg);
     else start(e.k,bpm,ort());
   }
   function zeigen(){
     const heute=modus==='heute',favoriten=modus==='favoriten';
     for(const b of reihe.children)b.setAttribute('aria-pressed',String(b.dataset.auswahl===modus));
     suchfeld.hidden=technik.hidden=heute;stufe.options[0].hidden=heute;
     kopf.classList.toggle('tag',heute);
     if(heute&&daten.stufe!==stufe.value){daten.stufe=stufe.value;daten.stufenzeit=Date.now();schreiben(daten)}
     const q=suchfeld.value.split(/\s+/).map(P.normal).filter(Boolean);
     const treffer=heute?tagesplan(stufe.value):liste.filter(e=>(!favoriten||daten.sterne.includes(e.id))&&
       (stufe.value==='alle'||e.stufe===stufe.value)&&(technik.value==='alle'||e.gruppe===technik.value)&&
       q.every(t=>e.woerter.some(w=>w.includes(t))));
     anzahl.textContent=heute?'Deine 3 für heute':treffer.length===liste.length?liste.length+' Übungen':treffer.length+' von '+liste.length;
     box.scrollTop=0;box.replaceChildren();
     if(!treffer.length){
       element('p',favoriten&&!daten.sterne.length?'Tippe bei einer Übung auf den Stern, um sie hier zu speichern.':'Keine passende Übung gefunden.',box);
       element('button','Alle Übungen anzeigen',box).onclick=()=>{
         modus='alle';stufe.value=technik.value='alle';suchfeld.value='';zeigen();
       };
     }
     for(const [index,e] of treffer.entries()){
       const zeile=element('div','',box);zeile.className='fkZeile';zeile.dataset.art=e.gruppe;
       const b=element('button','',zeile);b.dataset.kurs=e.id;b.dataset.stufe=e.stufe;
       const name=element('span','',b);
       element('small',heute?(index+1)+' · '+['Einspielen','Hören & lesen','Musik spielen'][index]:arten[e.gruppe]+' · '+stufen[e.stufe],name);
       element('strong',e.titel,name);
       const beschreibung=e.ziel||(P.istBeat(e.k.pattern)?({beat:'Ballen und Fingerspitzen',holz:'Kick mit leisen Taps',backbeat:'Snare auf Zwei und Vier',antwort:'Zwei Motive mit Kick und Tap'})[e.k.pattern]:e.k.chords.join(' → '));
       const rest=daten.offen[e.id];
       element('span',rest?'Weiter bei '+(e.gruppe==='skala'?'Ton ':'Aufgabe ')+(rest.antworten.length+1):beschreibung,name);
       const tempo=e.k?.et?etuedenTempo(e.k):e.k?.bpm||e.bpm;
       const wert=daten.punkte[e.id];
       const zahl=element('span',tempo||(wert?wert.richtig+'/'+wert.gesamt:''),b);
       if(tempo||wert)element('small',tempo?'BPM':'zuletzt',zahl);
       else zahl.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4v16l13-8Z"/></svg>';
       b.onclick=()=>starten(e,tempo);
       const stern=element('button','',zeile);stern.className='fkStern';
       stern.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m12 3 2.9 5.9 6.5 1-4.7 4.5 1.1 6.5-5.8-3-5.8 3 1.1-6.5-4.7-4.5 6.5-1Z"/></svg>';
       stern.setAttribute('aria-pressed',String(daten.sterne.includes(e.id)));stern.setAttribute('aria-label',e.titel+' merken');
       stern.onclick=()=>{
         const ist=daten.sterne.includes(e.id);
         daten.sterne=ist?daten.sterne.filter(id=>id!==e.id):[...daten.sterne,e.id];
         const ok=schreiben(daten);
         stern.setAttribute('aria-pressed',String(!ist));
         if(favoriten)zeigen();
         if(!ok)anzahl.textContent='Speichern gesperrt';
       };
     }
   }
   box.addEventListener('lernstand',()=>{
     const vorher=box.scrollTop;
     Object.assign(daten,lesen());
     if(modus==='heute')stufe.value=daten.stufe;
     zeigen();box.scrollTop=vorher;
   });
   suchfeld.oninput=zeigen;zeigen();
   if(filter.innen)box.scrollTop=filter.innen;
   if(filter.scroll)dialog.scrollTop=filter.scroll;
 }
 function etuedenTempo(k){
   return Math.min(k.bpm,Math.max(M.finde(k.et).start,M.bestwert(k)+4));
 }
 return {oeffnen,wunsch,anzahl:liste.length,auslesen,mischen};
})();
