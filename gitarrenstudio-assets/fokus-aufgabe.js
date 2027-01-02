// Das Mikrofon misst die gespielte Tonhöhe. Eine andere Lage derselben
// Tonhöhe ist akustisch nicht zuverlässig zu unterscheiden.
window.FokusAufgabe=(()=>{
 'use strict';
 const T=FokusTraining;
 function note(m){
   const stufe=T.stamm(m)-T.stamm(52),y=39+Math.min(12,Math.max(-8,4-stufe))*5;
   const linien=[0,2,4,6,8].map(i=>'<path d="M10 '+(59-i*5)+'h200"/>');
   for(let i=-2;i>=stufe;i-=2)linien.push('<path d="M119 '+(59-i*5)+'h30"/>');
   return '<svg viewBox="0 0 220 105" aria-label="Gitarrennote im Violinschlüssel" role="img">'+
     '<g stroke="currentColor" stroke-width="1">'+linien.join('')+'</g>'+
     '<path d="M39 56 C25 39 59 34 48 9 C27 25 60 80 38 77 Q30 76 33 70 M45 24 C44 36 22 39 30 55 C36 67 57 60 54 48 C52 36 34 42 40 52" stroke="currentColor" stroke-width="2.8" fill="none"/>'+
     '<ellipse cx="134" cy="'+y+'" rx="7.5" ry="5" transform="rotate(-20 134 '+y+')" fill="currentColor"/>'+
     '<path d="M'+(stufe>=4?127:141)+' '+y+'v'+(stufe>=4?30:-30)+'" stroke="currentColor" stroke-width="1.9"/></svg>';
 }
 function brett([nr,bund]){
   const ab=Math.max(1,bund-3),x=bund?68+(bund-ab)*47:31;
   return '<svg viewBox="0 0 300 113" aria-hidden="true">'+
     Array.from({length:6},(_,i)=>'<text x="11" y="'+(28+i*15)+'">'+'eHGDAE'[i]+'</text><path d="M25 '+(24+i*15)+'h255" stroke="#a5bfb7" stroke-width="'+(.6+i*.35)+'"/>').join('')+
     Array.from({length:6},(_,i)=>'<path d="M'+(45+i*47)+' 20v84" stroke="#87a89b" stroke-width="'+(!i&&ab===1?4:1.5)+'"/>'+(i<5?'<text x="'+(68+i*47)+'" y="13">'+(ab+i)+'</text>':'')).join('')+
     '<circle fill="#ffd190" cx="'+x+'" cy="'+(9+nr*15)+'" r="7.3"/></svg>';
 }
 function oeffnen(e,{element,optionen,zurueck,aufraeumen,bereit,ergebnis,stand:merken,fortsetzung}){
   optionen(e.titel,zurueck);
   const box=element('section','');box.id='fuSpiel';
   const skala=e.gruppe==='skala';
   const text=(tag,id,ziel=box)=>{const k=element(tag,'',ziel);k.id='fu'+id;return k};
   const knopf=(id,titel,ziel=box)=>{const b=text('button',id,ziel);b.textContent=titel;return b};
   const oben=text('div','Oben'),schritt=text('span','Stand',oben),punkte=text('span','Punkte',oben);
   const spur=text('div','Spur'),frage=text('strong','Frage'),detail=text('p','Tipp');
   const bild=text('div','Bild');
   const werk=text('div','Werkzeug');
   const probe=knopf('Ton','Anhören',werk),mikro=knopf('Mikro','Mikro an',werk);
   const antwort=text('div','Antwort'),rat=text('p','Rat');rat.setAttribute('role','status');
   const weiter=knopf('Weiter','Weiter');weiter.className='fHaupt';
   const nochmal=knopf('Nochmal','Wiederholen');
   const hilfe=text('p','Hilfe');
   const startwert=fortsetzung?.start||1+Math.floor(Math.random()*4294967295);
   const aufgaben=T.fortsetzen(e,startwert),laenge=aufgaben.length;
   let i=0,punkt=0,aktiv=true,gesperrt=false,gehört=0,treffer=0,bisher=0;
   let ohr,mikroAn=false,kennung=0,ab=0,letzt=0,von=0,anlauf,fehler=false;
   let sequenz=0,frame,antworten='';
   function zaehlen(richtig){
     if(i<laenge){
       if(richtig)punkt++;
       else if(!skala)aufgaben.push(aufgaben[i]);
     }else if(richtig)bisher++;
     if(skala&&richtig)treffer++;
     antworten+=richtig?'1':'0';
   }
   for(const z of fortsetzung?.antworten||''){
     if(i>=aufgaben.length)break;
     zaehlen(z==='1');i++;
   }
   function sichern(){
     if(antworten.length===aufgaben.length){
       ergebnis(e.id,skala?treffer:punkt,skala&&!treffer?0:laenge);
     }else merken(e.id,startwert,antworten);
   }
   const stand=()=>{punkte.textContent=skala?treffer+' gespielt':punkt+' richtig'};
   function zeigeTon(j){
     if(!skala||!aufgaben[j])return;
     frage.textContent=aufgaben[j].frage;
     bild.innerHTML=brett(aufgaben[j].position);
     for(const [n,k] of Array.from(spur.children).entries())k.classList.toggle('hoeren',n===j&&j!==i);
   }
   function tonAus(){
     sequenz++;cancelAnimationFrame(frame);Sound.stop();
     if(probe.getAttribute('aria-pressed')==='true')zeigeTon(i);
     probe.setAttribute('aria-pressed','false');
   }
   function mikroAus(){
     kennung++;mikroAn=false;ohr?.stop();ohr=null;von=letzt=0;
     mikro.textContent='Mikro an';mikro.setAttribute('aria-pressed','false');
   }
   function pause(){clearTimeout(anlauf);tonAus();mikroAus()}
   function zu(){aktiv=false;pause();document.removeEventListener('visibilitychange',sichtbar)}
   function sichtbar(){if(document.hidden)pause()}
   document.addEventListener('visibilitychange',sichtbar);aufraeumen(zu);
   function anzeigen(){
     tonAus();clearTimeout(anlauf);von=letzt=0;fehler=false;gesperrt=false;
     const q=aufgaben[i];
     if(!q){fertig();return}
     const wieder=i>=laenge;
     schritt.textContent=wieder?'Wiederholung '+(i-laenge+1)+' von '+(aufgaben.length-laenge):
       (skala?'Ton ':'Aufgabe ')+(i+1)+' von '+laenge;
     stand();
     spur.replaceChildren(...aufgaben.map((_,j)=>{
       const mark=document.createElement('i');mark.className=j<i?'fertig':j===i?'aktiv':'';return mark;
     }));
     frage.textContent=q.frage;detail.textContent=q.detail||'';detail.hidden=!q.detail;
     bild.hidden=!q.note&&!skala;bild.innerHTML=q.note?note(q.note):skala?brett(q.position):'';
     mikro.hidden=!q.position;werk.hidden=false;
     probe.textContent=skala?'Folge hören':'Anhören';
     antwort.hidden=skala;antwort.replaceChildren();rat.textContent='';
     for(const [j,antworttext] of (q.wahl||[]).entries()){
       const b=knopf('Wahl'+j,antworttext,antwort);b.onclick=()=>loesen(j===q.richtig,false,j);
     }
     hilfe.textContent=q.position?'Standardstimmung ohne Kapo. Das Mikrofon prüft die Tonhöhe.':
       'Hör dir die Aufgabe so oft an, wie du möchtest.';
     weiter.hidden=!skala;weiter.textContent=skala?'Ohne Wertung weiter':'Weiter';
     nochmal.hidden=true;
     weiter.onclick=()=>{if(skala&&!gesperrt){zaehlen(false);sichern()}i++;anzeigen()};
     ab=performance.now()+240;
     if(e.gruppe==='gehoer')vorspiel();
   }
   async function vorspiel(){
     tonAus();
     const s=sequenz;
     probe.setAttribute('aria-pressed','true');
     const folge=skala?T.einzeln(aufgaben.map(q=>q.position),.64):aufgaben[i].klang;
     try{
       const start=await Sound.vorspiel(folge,[],null,{etude:true});
       if(s!==sequenz||!aktiv)return;
       if(start===null)throw Error();
       let zuletzt=-1;
       function animation(){
         if(s!==sequenz||!aktiv)return;
         const t=Sound.audible()-start;
         if(t>=folge.at(-1).bis){
           probe.setAttribute('aria-pressed','false');ab=performance.now()+375;
           zeigeTon(i);
           return;
         }
         if(skala&&t>=0){
           const j=Math.min(folge.length-1,Math.floor(t/.64));
           if(j!==zuletzt){
             zeigeTon(j);zuletzt=j;
           }
         }
         frame=requestAnimationFrame(animation);
       }
       animation();
     }catch{if(s===sequenz){tonAus();rat.textContent='Noch kein Ton. Tippe auf «Anhören».'}}
   }
   probe.onclick=()=>vorspiel();
   function loesen(ok,gespielt,j){
     if(!aktiv||gesperrt)return;
     const q=aufgaben[i];gesperrt=true;
     zaehlen(skala?gespielt:ok&&(!fehler||i>=laenge));sichern();
     if(!skala){
       for(const [index,b] of Array.from(antwort.children).entries()){
         b.disabled=true;
         if(index===q.richtig)b.className='richtig';
         else if(index===j)b.className='falsch';
       }
       rat.textContent=(ok?'Richtig. ':'Richtig ist '+q.wahl[q.richtig]+'. ')+q.tipp;
       if(q.position&&!q.note){bild.hidden=false;bild.innerHTML=brett(q.position)}
     }else rat.textContent='Ton getroffen · '+T.name(T.ton(q.position));
     stand();weiter.hidden=false;weiter.textContent=i+1===aufgaben.length?'Ergebnis':'Weiter';
     if(gespielt)anlauf=setTimeout(()=>{if(aktiv){i++;anzeigen()}},skala?380:1550);
   }
   function messen(t){
     const jetzt=performance.now(),q=aufgaben[i];
     if(!aktiv||gesperrt||!mikroAn||!q?.position||jetzt<ab||probe.getAttribute('aria-pressed')==='true'||!t){
       von=0;return;
     }
     const soll=T.ton(q.position);
     const c=1200*Math.log2(t.hz/440)-(soll-69)*100;
     if(!von||t.midi!==gehört||jetzt-letzt>160){von=jetzt;gehört=t.midi}
     letzt=jetzt;
     if(jetzt-von<175)return;
     if(Math.abs(c)<=38){loesen(true,true);return}
     if(jetzt-von<340)return;
     fehler=true;
     rat.textContent='Gehört · '+t.note+t.oktave+' · '+(c>0?'Spiel tiefer.':'Spiel höher.');
   }
   mikro.onclick=async()=>{
     if(mikroAn){mikroAus();return}
     tonAus();ab=performance.now()+420;
     mikroAn=true;const k=++kennung;
     mikro.setAttribute('aria-pressed','true');mikro.textContent='Stopp';
     try{
       const neu=await bereit();
       if(!aktiv||k!==kennung)return;
       ohr=neu;await ohr.start();
       while(aktiv&&k===kennung){
         const r=await ohr.hoere({typ:'stimmen',dauer:8,onMessung:messen});
         if(r.abbruch)throw Error();
       }
     }catch{
       if(aktiv&&k===kennung){mikroAus();rat.textContent='Kein Mikrofon. Du kannst ohne Messung weiterüben.'}
     }
   };
   function fertig(){
     pause();gesperrt=true;werk.hidden=antwort.hidden=bild.hidden=hilfe.hidden=true;
     for(const k of spur.children)k.className='fertig';
     schritt.textContent='Runde beendet';punkte.textContent='';
     const extra=aufgaben.length-laenge;
     frage.textContent=skala?treffer+' von '+laenge+' Tönen erkannt':punkt+' von '+laenge+' auf Anhieb';
     detail.hidden=false;detail.textContent=skala?'Die Zählung umfasst nur Töne, die das Mikrofon erkannt hat.':
       extra?bisher+' von '+extra+' in der Wiederholung richtig.':'Alle Aufgaben beim ersten Versuch gelöst.';
     rat.textContent='';

     weiter.hidden=nochmal.hidden=false;
     weiter.textContent='Zur Übungsauswahl';weiter.onclick=zurueck;
     nochmal.textContent='Neue Runde';nochmal.onclick=()=>oeffnen(e,{element,optionen,zurueck,aufraeumen,bereit,ergebnis,stand:merken});
   }
   anzeigen();
 }
 return {oeffnen};
})();
