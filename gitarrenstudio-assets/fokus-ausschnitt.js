/* Übestellen bleiben im aktuellen Tab. Nur der gewählte Griffplan wird
   von der normalen Stundenverwaltung im jeweiligen Profil gespeichert. */
window.FokusAusschnitt=(()=>{
 'use strict';
 const S=FokusSong;
 const zeit=t=>Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0');
 const begrenze=(n,min,max)=>Math.min(max,Math.max(min,n));
 function create({blatt,wahl,meister,datei,fenster,zurueck}){
   let song,stoppen,aufnahme,pausieren;
   const stopp=()=>{stoppen?.();stoppen=pausieren=null};
   function weg(){
     stopp();
     if(song)URL.revokeObjectURL(song.url);
     song=null;zurueck.hidden=true;
   }
   function neu(ton,file,titel,start=0){
     const p=S.puls(ton);
     const ab=start>0&&start<ton.duration-.5?start:p.offset||0;
     weg();
     song={ton,url:URL.createObjectURL(file),titel:titel.slice(0,80),tempo:p.bpm||80,
       quelle:p.bpm?p.sicher?'Tempo geschätzt':'Tempo unsicher':'Startwert · Puls unklar',
       ab,anzahl:4,rate:1,art:'easy',gehoert:null};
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
       <div class="fsRaster">
         <label>Ab Sekunde<input id="fsVon" type="number" step=".01" min="0" inputmode="decimal"></label>
         <label>Tempo · BPM<input id="fsTempo" type="number" step=".1" min="40" max="200" inputmode="decimal"></label>
         <label>Takte<select id="fsTakte"><option>1</option><option>2</option><option>4</option><option>8</option></select></label>
       </div>
       <div class="fsZeile">
         <button id="fsVor" aria-label="Vorherige Stelle">‹</button>
         <button id="fsOriginal" aria-pressed="false">▶︎ Original im Loop</button>
         <select id="fsRate" aria-label="Geschwindigkeit des Originals"><option value="1">1×</option><option value=".75">¾×</option><option value=".5">½×</option></select>
         <button id="fsNach" aria-label="Nächste Stelle">›</button>
       </div>
       <h3 id="fsQuelle"></h3>
       <div id="fsListe"></div>
       <p id="fsTipp" role="status"></p>
       <button id="fsUeben" class="fHaupt"></button>
       <div class="fsZeile">
         <select id="fsArt" aria-label="Übung für die Stelle"><option value="easy">Abschläge</option><option value="pop">Pop-Strumming</option><option value="zupfen">Zupfen</option></select>
         <button id="fsGriff">Einzelgriff</button>
       </div>
       <button id="fsWechsel">Griffwechsel trainieren</button>
       <p class="fsHilfe">Schätzung pro 4/4-Takt. Tippe einen Akkord an, um ihn zu ändern. B entspricht B♭, H dem englischen B. Die Schlagmuster sind Übevorschläge.</p>
       <div class="fsZeile"><button id="fsDatei">Andere Datei</button><button id="fsWeg">Aufnahme entfernen</button></div>`;
     const $=id=>bereich.querySelector('#fs'+id);
     const rand=Math.max(0,ende-.35),raster=$('Suche'),original=$('Original');
     const audio=new Audio(s.url);
     audio.preload='metadata';audio.preservesPitch=true;
     let raf,bis,spielt=false,aktuell=-1;
     function anhalten(){
       cancelAnimationFrame(raf);audio.pause();spielt=false;aktuell=-1;
       original.textContent='▶︎ Original im Loop';original.setAttribute('aria-pressed','false');
       bereich.querySelector('.fsAktiv')?.classList.remove('fsAktiv');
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
     function starten(griffe,kapo,einzeln){
       if(griffe.includes('?')||!griffe.length)return;
       anhalten();zurueck.hidden=false;
       const name=(einzeln?griffe[0]+' · ':zeit(s.ab)+' · ')+s.titel;
       wahl({title:name.slice(0,61),chords:griffe,kapo,pattern:einzeln?'einmal':s.art,
         bpm:begrenze(Math.round(s.tempo*s.rate),40,156)});
     }
     function vorschlag(){
       const kapo=S.kapo(s.gehoert),griffe=S.griffe(s.gehoert,kapo);
       const luecke=s.gehoert.includes('?'),teil=griffe.includes('?');
       $('Tipp').textContent=luecke?'? ist unklar. Ergänze den Akkord oder wähle einen einzelnen Griff.':
         teil?'Für diese Folge gibt es noch keinen gemeinsamen offenen Fingersatz. Übe die Griffe einzeln.':
         kapo?'Kapo an Bund '+kapo+' · Daniel zeigt die Griffe ab Kapo.':'Ohne Kapo · Übe die ganze Stelle oder einen Einzelgriff.';
       $('Ueben').disabled=teil;
       $('Ueben').textContent=teil?'Stelle ergänzen':'Üben · '+griffe.join('  ')+'   ›';
       $('Ueben').setAttribute('aria-label','Stelle üben mit Daniel · '+griffe.join(' '));
       $('Ueben').onclick=()=>starten(griffe,kapo,false);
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
       $('Quelle').textContent='Akkorde · '+s.quelle+(bis-s.ab<s.anzahl*dauer()-.05?' · bis Liedende':'');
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
         aktuell=i;Array.from($('Liste').children).forEach((e,j)=>e.classList.toggle('fsAktiv',i===j));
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
     $('Art').onchange=()=>{s.art=$('Art').value};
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
