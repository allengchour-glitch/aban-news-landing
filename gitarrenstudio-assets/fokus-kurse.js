// Die Kursnummern entsprechen den gespeicherten Lektionen im Studio.
// Takte, Tempo und Lernstand gehören weiterhin dem jeweiligen Kurs.
window.FokusKurse=(()=>{
 'use strict';
 const liste=[];
 if(window.FokusPortabel||!window.Studio?.waehlen)return {liste};

 // Der vorhandene Knopf holt Daniel samt 3D-Szene zurück. Danach
 // stellt der Katalog die Suche und die zuletzt gewählte Zeile wieder her.
 let aufraeumen;
 function oeffnen(kurs,index,zurueck){
   const knopf=document.getElementById('fZurStunde');
   if(!knopf||typeof zurueck!=='function')return false;
   aufraeumen?.();
   if(!Studio.waehlen(kurs,index))return false;
   const inhalt=[...knopf.childNodes];
   const alt=knopf.getAttribute('aria-label');
   function fertig(){
     knopf.removeEventListener('click',zurListe);
     window.removeEventListener('hashchange',wechsel);
     knopf.replaceChildren(...inhalt);
     if(alt===null)knopf.removeAttribute('aria-label');
     else knopf.setAttribute('aria-label',alt);
     aufraeumen=null;
   }
   function zurListe(){fertig();zurueck()}
   function wechsel(){if(document.documentElement.classList.contains('fokusAn'))fertig()}
   aufraeumen=fertig;
   knopf.innerHTML='<svg aria-hidden="true"><use href="#next" transform="rotate(180 12 12)"/></svg>Übungen';
   knopf.setAttribute('aria-label','Zurück zur Übungsauswahl');
   knopf.addEventListener('click',zurListe);
   window.addEventListener('hashchange',wechsel);
   knopf.focus({preventScroll:true});
   // Auf kurzen Handys verdeckt die untere Navigation sonst den Startknopf.
   requestAnimationFrame(()=>{
     if(aufraeumen!==fertig||!matchMedia('(max-width:950px)').matches)return;
     const start=document.getElementById('listen'),buehne=start?.closest('.stage');
     if(!buehne||start.getBoundingClientRect().bottom<=knopf.parentElement.getBoundingClientRect().top)return;
     const kopf=document.getElementById('danielPlatz')?.offsetHeight||0;
     window.scrollBy({top:Math.max(0,buehne.getBoundingClientRect().top-kopf-4),behavior:'instant'});
   });
   return true;
 }

 const namen={reise:'Übungsreise',gitarre:'Gitarrenkurs',perc:'Percussion A–Z',pro:'Profi-Studio'};
 const material={reise:window.REISE,gitarre:window.KURS,perc:window.PERCUSSION,pro:window.MEISTER};
 const klang={K:'Kick Bass',T:'Tap',N:'Snare',g:'Ghost Notes',S:'Slap',X:'Snap',E:'Em E-Moll',A:'Am A-Moll',D:'D D-Dur'};
 function kurs(art,einstieg,profi,gruppen,ziele,titel={}){
   const zuordnung=new Map();
   for(const [gruppe,nummern] of Object.entries(gruppen))for(const nr of nummern)zuordnung.set(nr,gruppe);
   for(const [i,takt] of (material[art]||[]).entries()){
     // Die durchgehenden drei Kicks mit Snare gibt es bereits bei Daniel.
     if(takt.slug==='drumming')continue;
     const nr=i+1,gruppe=takt.solo?'solo':zuordnung.get(nr)||'beat';
     const stufe=einstieg.includes(nr)?'einstieg':profi.includes(nr)?'profi':'aufbau';
     const woerter=[namen[art],takt.title];
     if(takt.solo)woerter.push('Melodie Noten Tabs Einzelton');
     else{
       woerter.push('Percussion Drumming Korpus');
       for(const c of new Set(takt.a+takt.b))if(klang[c])woerter.push(klang[c]);
       if(takt.a.length===12)woerter.push('Triolen');
       if(takt.a.length===16)woerter.push('Sechzehntel');
     }
     liste.push({id:'kurs-'+art+'-'+nr,titel:titel[nr]||takt.title,stufe,gruppe,
       ziel:ziele[nr]||takt.aim,bpm:takt.bpm,woerter,
       oeffnen:zurueck=>oeffnen(art,i,zurueck)});
   }
 }

 // Die ersten Melodien brauchen nur die zwei dünnsten Saiten.
 // Der Einstieg dort setzt die schnellen Korpusübungen nicht voraus.
 kurs('reise',[1,2,3,4,5,13,19,20,25,26],[24,33,34,35,36],{
   timing:[1,2,4,6,9,11,16,18],wechsel:[19,20,21,22,23,24]
 },{
   1:'Die Drei auslassen, die Snare auf Vier treffen',
   2:'Den Kick auf «zwei und» verschieben',
   3:'Zwei kurze Kicks vor der Pause spielen',
   4:'Von der späten Snare direkt zur Eins',
   5:'Nach der Snare einen hellen Tap ergänzen',
   6:'Den zweiten Takt auf «eins und» beginnen',
   7:'Nach dem Daumenschlag leise tippen',
   8:'Den Snap um eine Achtel versetzen',
   9:'Die Drei mit einem leisen Tap vorbereiten',
   10:'Mit leisen Taps zum Kick und zur Snare',
   11:'Den Kick nach dem Snap verzögern',
   12:'Snare und zwei Taps auf der Vier verbinden',
   13:'E-Moll über den Klopfschlägen halten',
   14:'E-Moll zwischen zwei Snares setzen',
   15:'Direkt vom Abschlag zur Snare wechseln',
   16:'E-Moll auf «drei und» anschlagen',
   17:'Leise und laute Taps mit E-Moll verbinden',
   18:'Vom letzten Abschlag in den Kick wechseln',
   19:'E-Moll und A-Moll mit dem gleichen Tap',
   20:'Von A-Moll ab A zu D-Dur ab D',
   21:'E-Moll, A-Moll und D-Dur im Puls verbinden',
   22:'A-Moll auf «drei und» treffen',
   23:'Während des Kicks den Griff vorbereiten',
   24:'Drei Griffe mit Snare und leisem Tap',
   25:'H, C und E vorwärts und rückwärts spielen',
   26:'Vom C und D zum leeren E wechseln',
   27:'Dasselbe Motiv einen Ton tiefer beginnen',
   28:'Über die H-Saite zum G im dritten Bund',
   29:'Auf «zwei und» wieder einsetzen',
   30:'Auf der hohen E-Saite zum fünften Bund',
   31:'Das H im zweiten Takt leiser als das E spielen',
   32:'Das hohe A zwischen den Schlägen betonen',
   33:'Vom leeren E über D zum offenen H',
   34:'Acht Töne in zwei Dreier und einen Zweier teilen',
   35:'Zwei Sechzehntelläufe gleichmässig verbinden',
   36:'Vom hohen A im schnellen Lauf zurück zur H-Saite'
 },{19:'Zwei Ufer · Em und Am',32:'Zwischen den Schlägen · hohes A'});

 kurs('gitarre',[1,2,3,4,5,6,8,9,37],[22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,40],{
   timing:[3,5,7,15,16,17,18,19,20,21,24,26,29,33,35],wechsel:[31,32,34,36]
 },{
   37:'E, F und G auf der hohen E-Saite',
   38:'Über H, C und D zum hohen E',
   39:'Das hohe A nach einer Pause erreichen',
   40:'Sechzehntel mit Saitenwechsel bei 104 BPM'
 },{16:'Anlauf zur Eins · E-Moll',21:'Drei, drei, zwei · mit E-Moll'});

 kurs('perc',[1,2,3,4,5,6,27],[19,20,21,22,23,24,25,26,30],{
   timing:[4,7,9,13,14,15,16,17,19,21,22,23,24],wechsel:[18,20,25,26]
 },{
   1:'Mit dem Handballen neben den Steg tippen',
   2:'Mit zwei Fingerkuppen einen Ton erzeugen',
   3:'Tiefe Kicks und helle Taps abwechseln',
   4:'Nach der stillen Vier wieder einsetzen',
   5:'Den Daumen auf gedämpfte Saiten federn lassen',
   6:'Kick, Tap und Slap hörbar unterscheiden',
   7:'Einen zusätzlichen Kick genau dazwischen setzen',
   8:'Leise Taps zwischen den Vierteln spielen',
   9:'Zwei Kicks direkt vor der Pause verbinden',
   10:'E-Moll ab der D-Saite mit Taps kombinieren',
   11:'Kick, Tap, Slap und Tap ohne Pause',
   12:'Auf den ersten Takt mit einem Wirbel antworten',
   13:'Vier gleich lange Silben pro Schlag fühlen',
   14:'Leise Taps um die Zwei verschieben',
   15:'Tap und Slap in Dreiergruppen tauschen',
   16:'Drei gleich lange Schläge pro Viertel',
   17:'Die Lücke im Dreierpuls offen lassen',
   18:'E-Moll und A-Moll mit einem Slap stoppen',
   19:'Trotz verschobener Einsätze den Puls halten',
   20:'Von E-Moll zu A-Moll mit leisen Zwischentönen',
   21:'Laute Taps gegen die Viertel verschieben',
   22:'Die Bassbetonung bei gleichem Tempo halbieren',
   23:'Slap und Tap im Dreierpuls abwechseln',
   24:'Vom letzten Slap zur stummen Eins',
   25:'Nach dem Fill direkt auf D-Dur wechseln',
   26:'E-Moll, A-Moll und D-Dur mit Slap verbinden',
   27:'Den Tap zur kräftigen Snare steigern',
   28:'Die gedämpfte Basssaite kurz loslassen',
   29:'Zwischen Kick und Snare einen Snap einfügen',
   30:'Die Zwischenräume mit leisen Taps füllen'
 },{6:'Drei Klangfarben · mit Slap',12:'Frage und Antwort · mit Slap',15:'Drei, drei, zwei · Tap und Slap'});

 kurs('pro',[],[1,2,3,4,5,6,7,8],{
   timing:[1,3,4,7],wechsel:[6,8]
 },{
   1:'Den dritten Kick durch einen leisen Tap verzögern',
   2:'Den Snap um ein Viertel vorziehen',
   3:'Den leisen Tap innerhalb der Triole verschieben',
   4:'Den Kick zwischen Drei und Vier platzieren',
   5:'Triolen mit Slap, Snare und Snap verbinden',
   6:'Drei Griffe auf versetzten Sechzehnteln',
   7:'Alle Akzente eine Sechzehntel später setzen',
   8:'Beim Griffwechsel von Snap zu Slap wechseln'
 });
 return {liste};
})();
