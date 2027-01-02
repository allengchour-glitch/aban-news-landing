// Der Unterricht und das Stimmgerät teilen sich den AudioContext. Eine Saite
// zählt erst nach einem durchgehend stabilen Ton. Es wird kein Ton gespeichert.
window.FokusStimmen=(()=>{
 'use strict';
 const lagen={
   standard:['Standard',40,45,50,55,59,64],dropd:['Drop D',38,45,50,55,59,64],
   halb:['Halbton tiefer',39,44,49,54,58,63],tief:['Ganzton tiefer',38,43,48,53,57,62],
   dadgad:['DADGAD',38,45,50,55,57,62],openG:['Open G',38,43,50,55,59,62],openD:['Open D',38,45,50,54,57,62]
 };
 const name=m=>['C','Cis','D','Es','E','F','Fis','G','As','A','B','H'][m%12];
 const hz=(m,a)=>a*2**((m-69)/12);
 const wert=x=>x.toFixed(1).replace('.',',')+' Hz';
 function zeigen({element,optionen,bereit,aufraeumen,ansage}){
   optionen('Gitarre stimmen');
   const box=element('section','');box.id='ftTuner';
   box.innerHTML=`
     <div id="ftOben"><select id="ftPreset" aria-label="Stimmung"></select>
       <button id="ftAuto" aria-pressed="true">Auto</button></div>
     <div id="ftAnzeige">
       <div id="ftSkala" aria-hidden="true">
         <span>−50</span><span>0</span><span>+50</span>
         <div><i></i></div>
       </div>
       <div id="ftZahl"><strong id="ftNote"></strong><span id="ftCent"></span></div>
       <strong id="ftHinweis" role="status"></strong>
       <small id="ftFrequenz"></small>
     </div>
     <div id="ftSaiten" aria-label="Saiten von tief nach hoch"></div>
     <div id="ftStand" role="status"></div>
     <div id="ftTasten"><button id="ftTon"></button><button id="ftStart" class="fHaupt">Mikro an</button></div>
     <p id="ftInfo"></p>
     <details><summary>Stimmton &amp; Optionen</summary>
       <label>Kammerton A <select id="ftA"></select></label>
       <p>Der Vergleichston wird synthetisch erzeugt. Die Gitarrenübungen sind auf Standard mit 440 Hz ausgelegt.</p>
       <button id="ftSprechen">Daniel sagt die Richtung · Standard</button>
     </details>`;
   const el=k=>box.querySelector('#ft'+k);
   const preset=el('Preset'),a=el('A'),start=el('Start'),ton=el('Ton'),anzeige=el('Anzeige');
   const anzeigen=(k,v)=>{if(el(k).textContent!==v)el(k).textContent=v};
   for(const [k,[titel]] of Object.entries(lagen))preset.add(new Option(titel,k));
   for(let i=430;i<=450;i++)a.add(new Option(i+' Hz',i));
   a.value='440';
   const geschafft=new Set();
   const tasten=[];
   let nummer=6,auto=true,ohr,an=false,offen=true,version=0;
   let anfang=null,zuletzt=0,vergleich,bis=0,weg=0;
   const stimmung=()=>lagen[preset.value].slice(1);
   const midi=()=>stimmung()[6-nummer];
   const ziel=()=>hz(midi(),Number(a.value));
   const info=()=>anzeigen('Info',preset.value==='standard'&&a.value==='440'?
     'Ohne Kapo stimmen. Über die Saitennummer wählst du eine Saite fest aus.':
     'Andere Stimmung. Vor der nächsten Lektion wieder auf Standard mit 440 Hz stimmen.');
   function farben(){
     el('Auto').setAttribute('aria-pressed',String(auto));
     for(const b of tasten){
       const nr=Number(b.dataset.saite),m=stimmung()[6-nr],ok=geschafft.has(nr);
       b.querySelector('strong').textContent=name(m);
       b.setAttribute('aria-pressed',String(nr===nummer));
       b.classList.toggle('ftRichtig',ok);
       b.setAttribute('aria-label','Saite '+nr+' · '+name(m)+(ok?' · gestimmt':''));
     }
     anzeigen('Stand',geschafft.size===6?'Alle sechs Saiten gestimmt':geschafft.size+' von 6 gestimmt');
     anzeigen('Ton',name(midi())+' hören');
     anzeigen('Note',name(midi()));
   }
   function meldung(hinweis){
     anfang=null;zuletzt=weg=0;
     anzeige.dataset.art='wartet';anzeige.style.setProperty('--ft','50%');
     anzeigen('Cent','Saite '+nummer);anzeigen('Hinweis',hinweis);
     anzeigen('Frequenz','Ziel '+wert(ziel()));
   }
   function reset(){
     farben();
     meldung(an?(auto?'Eine Saite anschlagen':'Saite '+nummer+' einzeln spielen'):'Zum Stimmen Mikro einschalten');
   }
   function stopTon(){
     if(vergleich){vergleich.stop();vergleich=null}
     bis=0;
   }
   function umstellen(){
     stopTon();geschafft.clear();reset();info();
   }
   preset.onchange=a.onchange=umstellen;
   el('Auto').onclick=()=>{auto=true;stopTon();reset()};
   for(let i=6;i>=1;i--){
     const b=element('button','',el('Saiten'));b.dataset.saite=i;tasten.push(b);
     element('small',i,b);element('strong','',b);
     b.onclick=()=>{auto=false;nummer=i;stopTon();reset()};
   }
   function messen(w){
     const jetzt=performance.now();
     if(!offen||!an||jetzt<bis)return;
     if(!w){
       anfang=null;
       if(zuletzt&&jetzt-zuletzt>780)reset();
       return;
     }
     const m=FokusOhr.stimmton(w.hz,{stimmung:stimmung(),kammerton:Number(a.value),saite:auto?0:nummer});
     if(!m)return;
     if(m.nr!==nummer){nummer=m.nr;anfang=null;weg=0;farben()}
     if(jetzt-zuletzt>145)anfang=null;
     zuletzt=jetzt;
     const ct=m.cents,abstand=Math.abs(ct);
     anzeige.style.setProperty('--ft',Math.min(99,Math.max(1,50+ct))+'%');
     anzeigen('Cent',(ct>0?'+':'')+ct+' Cent');
     anzeigen('Frequenz',wert(m.hz)+' · Ziel '+wert(m.zielHz));
     if(abstand>5){
       anfang=null;anzeige.dataset.art='drehen';
       if(abstand>10&&++weg>=5&&geschafft.delete(nummer))farben();
       anzeigen('Hinweis',abstand>150?'Saite prüfen · '+(ct<0?'zu tief':'zu hoch'):ct<0?'Zu tief · höher stimmen':'Zu hoch · tiefer stimmen');
       return;
     }
     weg=0;
     anfang??=jetzt;
     const stabil=jetzt-anfang>=450;
     anzeige.dataset.art=stabil?'passt':'halten';
     anzeigen('Hinweis',stabil?'Saite '+nummer+' stimmt':'Kurz klingen lassen');
     if(stabil&&!geschafft.has(nummer)){geschafft.add(nummer);farben()}
   }
   function stopp(){
     an=false;version++;ohr?.stop();ohr=null;
     start.textContent='Mikro an';start.setAttribute('aria-pressed','false');
     reset();
   }
   start.onclick=async()=>{
     if(an){stopp();return}
     stopTon();an=true;
     const n=++version;
     start.textContent='Stopp';start.setAttribute('aria-pressed','true');meldung('Mikrofon öffnen …');
     try{
       const geraet=await bereit();
       if(!an||!offen||version!==n)return;
       ohr=geraet;await ohr.start();
       if(!an||!offen||version!==n)return;
       info();reset();
       while(an&&offen&&version===n){
         const r=await ohr.hoere({typ:'stimmen',dauer:8,onMessung:messen});
         if(r.abbruch)throw Error();
       }
     }catch{
       if(!offen||version!==n)return;
       stopp();meldung('Kein Mikrofon');
       anzeigen('Info','Mikrofon im Browser freigeben oder über den Vergleichston stimmen.');
     }
   };
   ton.onclick=async()=>{
     stopTon();
     const nr=nummer,f=ziel();
     try{
       await Sound.unlock();
       if(!offen||nummer!==nr||ziel()!==f)return;
       const ctx=Sound.kontext(),jetzt=ctx.currentTime;
       const quelle=ctx.createOscillator(),pegel=ctx.createGain();
       quelle.frequency.value=f;
       quelle.setPeriodicWave(ctx.createPeriodicWave(new Float32Array(5),new Float32Array([0,1,.34,.15,.05])));
       pegel.gain.setValueAtTime(0,jetzt);pegel.gain.linearRampToValueAtTime(.14,jetzt+.026);
       pegel.gain.exponentialRampToValueAtTime(.0001,jetzt+1.48);
       quelle.connect(pegel);pegel.connect(ctx.destination);vergleich=quelle;
       quelle.onended=()=>{quelle.disconnect();pegel.disconnect();if(vergleich===quelle){vergleich=null;reset()}};
       bis=performance.now()+1780;
       meldung('Vergleichston · Saite '+nr);
       quelle.start();quelle.stop(jetzt+1.5);
     }catch{meldung('Vergleichston nicht verfügbar')}
   };
   function verlassen(){
     offen=false;stopTon();stopp();document.removeEventListener('visibilitychange',unterbrechen);
   }
   function unterbrechen(){if(document.hidden){stopTon();stopp()}}
   document.addEventListener('visibilitychange',unterbrechen);
   aufraeumen(verlassen);
   el('Sprechen').onclick=()=>{verlassen();ansage()};
   reset();info();
 }
 return {zeigen};
})();
