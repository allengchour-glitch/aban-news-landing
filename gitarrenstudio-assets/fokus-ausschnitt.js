/* Übestellen bleiben im aktuellen Tab. Nur der gewählte Griffplan wird
   von der normalen Stundenverwaltung im jeweiligen Profil gespeichert. */
window.FokusAusschnitt=(()=>{
 'use strict';
 const S=FokusSong;
 const zeit=t=>Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0');
 const begrenze=(n,min,max)=>Math.min(max,Math.max(min,n));
 function create({blatt,wahl,kurz,meister,datei,fenster,zurueck}){
   let song,stoppen,aufnahme,pausieren;
   const stopp=()=>{stoppen?.();stoppen=pausieren=null};
   function weg(){
     stopp();
     if(song)URL.revokeObjectURL(song.url);
     song=null;zurueck.hidden=true;
   }
   function neu(ton,file,titel,start=0){
     const p=S.puls(ton);
     const zuSpaet=start>Math.max(0,ton.duration-.35);
     const ab=start>0&&!zuSpaet?start:p.offset||0;
     weg();
     song={ton,url:URL.createObjectURL(file),titel:titel.slice(0,80),tempo:p.bpm||80,
       quelle:p.bpm?p.sicher?'Tempo geschätzt':'Tempo unsicher':'Startwert · Puls unklar',
       ab,zuSpaet,anzahl:4,rate:1,art:'easy',gehoert:null};
     oeffnen();
   }
   function oeffnen(){
     if(!song)return;
     stopp();blatt('Deine Songstelle');
     const s=song,ende=s.ton.duration,bereich=document.createElement('div');
     bereich.id='fsSong';
     document.getElementById('fInhalt').append(bereich);
     bereich.innerHTML=`
       <div class="fsInfo"><strong id="fsName"></strong><span id="fsZeit"></span></div>
       <div class="fsWelle">
         <canvas width="750" height="84" aria-hidden="true"></canvas>
         <input id="fsSuche" aria-label="Anfang im Lied verschieben" type="range" min="0" step="0.01">
       </div>
       <div class="fsZeile">
         <button id="fsVor" aria-label="Vorherige Stelle">‹</button>
         <button id="fsOriginal" aria-pressed="false">▶︎ Original im Loop</button>
         <select id="fsRate" aria-label="Geschwindigkeit des Originals"><option value="1">1×</option><option value=".75">¾×</option><option value=".5">½×</option></select>
         <button id="fsNach" aria-label="Nächste Stelle">›</button>
       </div>
       <h3 id="fsQuelle"></h3>
       <div id="fsFolge" aria-label="Geschätzte Akkorde"></div>
       <p id="fsTipp" role="status"></p>
       <label id="fsTechnik">Begleitung
         <select id="fsArt" aria-label="Übung für die Stelle">
           <optgroup label="Akkorde">
             <option value="easy">Abschläge</option><option value="pop">Pop-Strumming</option>
             <option value="folk">Folk-Schlag</option><option value="off">Offbeat</option>
             <option value="funk">Synkopen</option><option value="spanisch">Spanischer Rhythmus</option>
           </optgroup>
           <optgroup label="Mit den Fingern">
             <option value="zupfen">Zupfen</option><option value="wechselbass">Wechselbass</option>
             <option value="wechselschlag">Zwei Finger im Wechsel</option><option value="ballade">Zupfballade</option>
             <option value="pedalton">Pedalton</option><option value="ruecklauf">Rückwärts zupfen</option>
           </optgroup>
           <optgroup label="Mit Plektrum">
             <option value="plektrum">Plektrum · Auf und ab</option><option value="plektrumballade">Plektrum-Ballade</option>
             <option value="saitensprung">Saitensprünge</option><option value="bassmelodie">Bass und Melodie</option>
           </optgroup>
           <optgroup label="Percussion">
             <option value="beat">Drei Kicks, eine Snare</option><option value="holz">Leise Zwischenschläge</option>
             <option value="backbeat">Backbeat</option><option value="antwort">Frage und Antwort</option>
           </optgroup>
         </select>
       </label>
       <button id="fsUeben" class="fHaupt"></button>
       <button id="fsKurz">Erster Takt als Kurzlektion</button>
       <details id="fsAnpassen">
       <summary>Anpassen</summary>
       <div class="fsRaster">
         <label>Ab Sekunde<input id="fsVon" type="number" step=".01" min="0" inputmode="decimal"></label>
         <label>Tempo · BPM<input id="fsTempo" type="number" step=".1" min="40" max="200" inputmode="decimal"></label>
         <label>Takte<select id="fsTakte"><option>1</option><option>2</option><option>4</option><option>8</option></select></label>
       </div>
       <div id="fsListe"></div>
       <p class="fsHilfe">Ein Vorschlag pro 4/4-Takt. Tippe auf einen Akkord, um ihn zu ändern. B entspricht B♭, H dem englischen B.</p>
       <div class="fsZeile"><button id="fsGriff">Einzelgriff</button></div>
       <button id="fsWechsel">Griffwechsel trainieren</button>
       <div class="fsZeile"><button id="fsDatei">Andere Datei</button><button id="fsWeg">Aufnahme entfernen</button></div>
       </details>`;
     const $=id=>bereich.querySelector('#fs'+id);
     FokusPlan.stilwahl($('Art'));
     const rand=Math.max(0,ende-.35),raster=$('Suche'),original=$('Original');
     const audio=new Audio(s.url);
     audio.preload='metadata';audio.preservesPitch=true;
     let raf,bis,spielt=false,aktuell=-1;
     function anhalten(){
       cancelAnimationFrame(raf);audio.pause();spielt=false;aktuell=-1;
       original.textContent='▶︎ Original im Loop';original.setAttribute('aria-pressed','false');
       bereich.querySelectorAll('.fsAktiv').forEach(e=>e.classList.remove('fsAktiv'));
     }
     pausieren=anhalten;
     stoppen=()=>{anhalten();audio.removeAttribute('src');audio.load()};
     $('Name').textContent=s.titel;
     $('Von').max=raster.max=rand;
     $('Tempo').value=s.tempo;$('Takte').value=s.anzahl;$('Art').value=s.art;
     $('Rate').value=String(s.rate).replace(/^0\./,'.');
     const c=bereich.querySelector('canvas'),ctx=c.getContext('2d');
     const pcm=s.ton.getChannelData(0),d=pcm.length/150;
     const pegel=Array.from({length:150},(_,i)=>{
       let max=0;
       for(let j=Math.floor(i*d);j<(i+1)*d;j+=Math.max(1,Math.floor(d/250)))max=Math.max(max,Math.abs(pcm[j]));
       return max;
     });
     const spitze=Math.max(.001,...pegel);
     const dauer=()=>240/s.tempo;
     function welle(von){
       const bis=Math.min(ende,von+s.anzahl*dauer());
       $('Zeit').textContent=zeit(von)+' – '+zeit(bis);
       if(!ctx)return;
       ctx.clearRect(0,0,c.width,c.height);
       ctx.fillStyle='#345f51';ctx.fillRect(von/ende*750,0,Math.max(5,(bis-von)/ende*750),84);
       pegel.forEach((p,i)=>{
         const h=Math.max(2,p/spitze*76);
         ctx.fillStyle=i*ende/150>=von&&i*ende/150<bis?'#d2fa86':'#73aa9b';
         ctx.fillRect(5*i,42-h/2,3,h);
       });
       ctx.fillStyle='#d2fa86';ctx.fillRect(von/ende*750,0,4,84);
     }
     function starten(griffe,kapo,einzeln,von=0,aktion=wahl){
       if(griffe.includes('?')||!griffe.length)return;
       anhalten();zurueck.hidden=false;
       const name=(einzeln?griffe[0]+' · ':zeit(s.ab+von*dauer())+' · ')+s.titel;
       aktion({title:name.slice(0,61),chords:griffe,kapo,pattern:einzeln?'einmal':s.art,
         bpm:begrenze(Math.round(s.tempo*s.rate),40,156)});
     }
     function vorschlag(){
       // Lücken nicht mit erfundenen Akkorden füllen. Der längste Abschnitt
       // mit einem gemeinsamen Kapo gewinnt, bei gleicher Länge die tiefste Lage.
       let von=0,kapo=0,griffe=[];
       for(let bund=0;bund<=11;bund++){
         const alle=S.griffe(s.gehoert,bund);
         let anfang=0;
         for(let i=0;i<alle.length;i++){
           if(alle[i]==='?'){anfang=i+1;continue}
           if(i+1-anfang>griffe.length){
             von=anfang;kapo=bund;griffe=alle.slice(von,i+1);
           }
         }
       }
       const teil=griffe.length<s.gehoert.length,kein=!griffe.length,rhythmus=FokusPlan.istBeat(s.art);
       $('Folge').replaceChildren(...s.gehoert.map((akkord,i)=>{
         const feld=document.createElement('span');
         feld.textContent=akkord;
         feld.className=akkord==='?'?'fsUnklar':!rhythmus&&i>=von&&i<von+griffe.length?'fsTeil':'';
         feld.setAttribute('aria-label','Takt '+(i+1)+' · '+(akkord==='?'?'unklar':akkord));
         return feld;
       }));
       const takt='Takt '+(von+1)+(griffe.length>1?'–'+(von+griffe.length):'');
       $('Tipp').textContent=rhythmus?'Ein Takt auf dem Gitarrenkorpus. Die Saiten bleiben stumm.':
         kein?'Noch kein Akkord erkennbar. Wähle eine andere Stelle oder ergänze einen Griff.':
         (teil?(s.gehoert.includes('?')?'? bedeutet unklar. ':'Kein gemeinsamer Griffplan. ')+'Wir üben '+takt+'. ':'')+
         (kapo?'Kapo an Bund '+kapo+' · '+griffe.join('  '):'');
       if(kein&&!rhythmus)$('Anpassen').open=true;
       $('Ueben').textContent=rhythmus?'Rhythmus üben':kein?'Akkord wählen':teil?takt+' üben':'Mit Daniel üben';
       $('Ueben').setAttribute('aria-label',$('Ueben').textContent+(kein||rhythmus?'':' · '+griffe.join(' ')));
       $('Ueben').onclick=()=>{
         if(rhythmus){starten(['Em'],0,false);return}
         if(kein){$('Anpassen').open=true;$('Liste').querySelector('select')?.focus();return}
         starten(griffe,kapo,false,von);
       };
       $('Kurz').hidden=!kurz||kein&&!rhythmus;
       $('Kurz').textContent='Takt '+(rhythmus?1:von+1)+' als Kurzlektion';
       $('Kurz').onclick=()=>rhythmus?starten(['Em'],0,false,0,kurz):starten(griffe,kapo,false,von,kurz);
       $('Wechsel').hidden=teil||new Set(griffe).size<2;
       $('Wechsel').onclick=()=>{
         anhalten();zurueck.hidden=false;
         meister({chords:griffe,kapo},'technik');
       };
       $('Griff').disabled=s.gehoert.every(x=>x==='?');
       $('Griff').onclick=()=>{
         anhalten();
         const liste=$('Einzeln');
         if(!liste.hidden){liste.hidden=true;return}
         liste.hidden=false;liste.replaceChildren();
         for(const akkord of new Set(s.gehoert)){
           if(akkord==='?')continue;
           const k=teil?S.kapo([akkord]):kapo,g=S.griffe([akkord],k);
           const b=document.createElement('button');
           b.textContent=k?akkord+' · '+g[0]+' mit Kapo '+k:akkord;
           b.onclick=()=>starten(g,k,true);liste.append(b);
         }
       };
       $('Einzeln').hidden=true;
     }
     const einzeln=document.createElement('div');einzeln.id='fsEinzeln';
     $('Griff').parentElement.after(einzeln);
     function aktualisieren(neu=true){
       anhalten();s.ab=begrenze(s.ab,0,rand);
       $('Von').value=raster.value=Number(s.ab.toFixed(2));
       bis=Math.min(ende,s.ab+s.anzahl*dauer());
       $('Vor').disabled=s.ab<.001;$('Nach').disabled=bis>=ende-.05;
       welle(s.ab);
       const zahl=Math.min(s.anzahl,Math.max(1,Math.ceil((bis-s.ab)/dauer()-.02)));
       if(neu||!s.gehoert)s.gehoert=S.akkorde(s.ton,s.ab,s.tempo,zahl);
       if(neu)s.zuSpaet=false;
       $('Quelle').textContent=(s.zuSpaet?'Die Startzeit liegt zu nah am Liedende oder dahinter. ':'')+
         'Akkordvorschlag · '+Math.round(s.tempo)+' BPM'+(/unklar|unsicher/.test(s.quelle)?' · Puls unklar':'');
       $('Liste').replaceChildren(...s.gehoert.map((a,i)=>{
         const feld=document.createElement('label'),wahl=document.createElement('select');
         feld.textContent='Takt '+(i+1);wahl.className='fsAkkord';
         for(const name of ['?',...S.namen])wahl.add(new Option(name,name));
         wahl.value=a;wahl.onchange=()=>{s.gehoert[i]=wahl.value;vorschlag()};
         feld.append(wahl);return feld;
       }));
       vorschlag();
     }
     function tick(){
       if(!spielt)return;
       if(audio.currentTime>=bis||audio.ended){
         audio.currentTime=s.ab;
         if(audio.paused)audio.play().catch(anhalten);
       }
       const i=Math.floor((audio.currentTime-s.ab)/dauer());
       if(i!==aktuell){
         aktuell=i;
         for(const id of ['Liste','Folge'])Array.from($(id).children).forEach((e,j)=>e.classList.toggle('fsAktiv',i===j));
       }
       raf=requestAnimationFrame(tick);
     }
     original.onclick=async()=>{
       if(spielt){anhalten();return}
       try{
         spielt=true;audio.currentTime=s.ab;audio.playbackRate=s.rate;
         original.textContent='Ⅱ Pause';original.setAttribute('aria-pressed','true');
         await audio.play();
         if(spielt)tick();
       }catch{anhalten();$('Tipp').textContent='Die Wiedergabe ist hier blockiert. Eine MP3 oder WAV funktioniert meist.'}
     };
     $('Rate').onchange=()=>{s.rate=Number($('Rate').value);audio.playbackRate=s.rate};
     $('Art').onchange=()=>{s.art=$('Art').value;vorschlag()};
     raster.oninput=()=>{anhalten();$('Von').value=raster.value;welle(+raster.value)};
     raster.onchange=()=>{s.ab=+raster.value;aktualisieren()};
     $('Von').onchange=()=>{s.ab=Number($('Von').value);aktualisieren()};
     $('Tempo').onchange=()=>{
       s.tempo=begrenze(Number($('Tempo').value)||s.tempo,40,200);
       s.quelle='Tempo gewählt';$('Tempo').value=s.tempo;aktualisieren();
     };
     $('Takte').onchange=()=>{s.anzahl=Number($('Takte').value);aktualisieren()};
     $('Vor').onclick=()=>{s.ab-=s.anzahl*dauer();aktualisieren()};
     $('Nach').onclick=()=>{s.ab=bis;aktualisieren()};
     $('Datei').onclick=datei;
     $('Weg').onclick=()=>{weg();bereich.remove();fenster.close()};
     aktualisieren(false);
   }

   // Entweder Tab-Ton oder Mikrofon. Der Recorder erhält genau eine
   // Tonspur, nie den Bildschirm. Späte Freigaben sofort wieder schliessen.
   function teilen(uebernehmen,melden,mikro=false){
     if(aufnahme)return;
     const art=mikro?'Mikrofon':'Tab-Ton',dauer=mikro?16:30;
     let abbruch=false,stream,rec,timer;
     const sichtbar=()=>{
       if(document.hidden){
         abbrechen();
         melden('Mikrofon beim Verlassen der Seite geschlossen.');
       }
     };
     function fertig(){
       document.removeEventListener('visibilitychange',sichtbar);
       clearTimeout(timer);stream?.getTracks().forEach(t=>t.stop());
       if(aufnahme===abbrechen)aufnahme=null;
     }
     function ende(){if(rec?.state==='recording')rec.stop()}
     function abbrechen(){abbruch=true;ende();fertig()}
     aufnahme=abbrechen;
     if(mikro)document.addEventListener('visibilitychange',sichtbar);
     melden(mikro?'Mikrofon freigeben und das Lied laut abspielen.':'Wähle den Tab mit dem Lied und aktiviere «Tab-Audio teilen».',null,true);
     async function start(){
       stream=await (mikro?navigator.mediaDevices.getUserMedia({
         audio:{echoCancellation:false,noiseSuppression:false,autoGainControl:false},video:false
       }):navigator.mediaDevices.getDisplayMedia({
         audio:true,video:{displaySurface:'browser'},preferCurrentTab:false,
         selfBrowserSurface:'exclude',systemAudio:'exclude',monitorTypeSurfaces:'exclude'
       }));
       if(abbruch||!fenster.open){fertig();return}
       const bild=stream.getVideoTracks()[0],ton=stream.getAudioTracks()[0];
       if(!ton||!mikro&&bild?.getSettings().displaySurface!=='browser')throw Error();
       bild?.stop();
       const teile=[];
       rec=new MediaRecorder(new MediaStream([ton]));
       rec.ondataavailable=e=>{if(e.data.size)teile.push(e.data)};
       rec.onerror=()=>{abbrechen();melden(art+' nicht lesbar. Wähle eine eigene Datei.')};
       rec.onstop=()=>{
         fertig();if(abbruch||!fenster.open)return;
         if(!teile.length){melden('Kein Ton empfangen. Prüfe die Freigabe.');return}
         uebernehmen(new File(teile,art,{type:teile[0].type}));
       };
       ton.onended=ende;
       rec.start();timer=setTimeout(ende,dauer*1000);
       melden(art+' läuft · höchstens '+dauer+' Sekunden',ende);
     }
     start().catch(()=>{
       fertig();if(!abbruch)melden(mikro?'Kein Mikrofon freigegeben. Du kannst das Video als Datei wählen.':
         'Kein Tab mit Ton freigegeben. Probiere es mit einer eigenen Aufnahme.');
     });
     return abbrechen;
   }
   const schliessen=()=>{stopp();aufnahme?.()};
   fenster.addEventListener('close',schliessen);
   document.addEventListener('visibilitychange',()=>{if(document.hidden)pausieren?.()});
   window.addEventListener('pagehide',schliessen);
   zurueck.onclick=oeffnen;
   return {neu,oeffnen,teilen,weg,vorhanden:()=>!!song};
 }
 return {create};
})();
