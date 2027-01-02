/* Spielbare Etüden. Das Notenraster ist zugleich Anschlaghilfe und Zeitachse. */
(()=>{
'use strict';
const P=window.StudienPlan,T=window.StudienTraining;
let training=null;
const gruppen=[
  ['Fingerstyle',window.StudienFinger],['Solo',window.StudienSolo],
  ['Akkorde',window.StudienHarmonie],['Percussion',window.StudienPercussion]
];
const katalog=gruppen.flatMap(([,items])=>items);
const lieder=window.StudienLieder;
const empfohlen=['wellerman','saints','freude','jingle','aura','auld'];
const key=window.Schueler.key('beatstudio.studien.1');
function laden(){
  try{
    const x=JSON.parse(localStorage.getItem(key));
    if(x&&typeof x==='object'&&!Array.isArray(x))return x;
  }catch{}
  return {};
}
function fortschritt(){
  const data=laden();
  return katalog.filter(u=>data[u.id]?.best>=u.bpm).length;
}
const dialog=document.createElement('dialog');
dialog.id='studien';
dialog.setAttribute('aria-labelledby','sdTitel');
dialog.innerHTML=`
 <div class="sdKopf">
  <div class="sdLogo" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M4 16v-5M9 21V5m6 12V3m5 11V8"/></svg></div>
  <div><small>Daniel · Fortgeschritten</small><h2 id="sdTitel">Etüden</h2></div>
  <span id="sdStand"></span>
  <button id="sdZu" type="button" aria-label="Etüden schliessen">×</button>
 </div>
 <div id="sdMain">
  <div id="sdGruppen" role="group" aria-label="Spielweise"></div>
  <div class="sdWechsel"><select id="sdWahl" aria-label="Etüde wählen"></select><button id="sdVor" aria-label="Vorige Etüde">‹</button><button id="sdNach" aria-label="Nächste Etüde">›</button></div>
  <div id="sdArt"></div>
  <button id="sdImLied" type="button"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M9 18V6l12-3v12M9 10l12-3"/><ellipse cx="5.5" cy="18" rx="3.5" ry="2.5"/><ellipse cx="17.5" cy="15" rx="3.5" ry="2.5"/></svg>Im Lied üben <span id="sdVorschlag"></span><span aria-hidden="true">›</span></button>
  <div id="sdLiedwahl" hidden>
    <button id="sdUebung" aria-label="Zurück zur kurzen Übung">‹ Übung</button>
    <select id="sdLied" aria-label="Musikstück auswählen"></select>
  </div>
  <div class="sdPult">
   <section id="sdKamera" aria-label="Daniel in 3D">
    <div id="sdBlick" role="group" aria-label="Kamera">
     <button data-sicht="lehrer" aria-pressed="true">Daniel</button>
     <button data-sicht="links" aria-pressed="false">Greifhand</button>
     <button data-sicht="rechts" aria-pressed="false">Anschlag</button>
     <button data-sicht="ich" aria-pressed="false" aria-label="Greifhand aus eigener Sicht">Ich</button>
    </div>
    <div id="sdBild"><canvas id="sdFilm" aria-label="Daniel spielt die Tabulatur"></canvas><div id="sdPunkte" aria-hidden="true"></div></div>
    <div id="sdErsatz" hidden>3D braucht WebGL 2. Ton, Fingersatz und Tabs bleiben verfügbar.</div>
    <div id="sdSchritte">
     <button id="sdFrueher" aria-label="Voriger Anschlag">‹</button>
     <div id="sdFinger" aria-label="Saite und Bund, Greifhand und Anschlag"></div>
     <button id="sdSpaeter" aria-label="Nächster Anschlag">›</button>
    </div>
   </section>
   <div class="sdNoten">
    <div id="sdZusatz">
      <button id="sdTagBtn" aria-controls="sdTag"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5" width="18" height="16" rx="3"/><path d="M8 3v4m8-4v4M3 10h18m-13 5 3 3 5-5"/></svg>Tagesplan <span id="sdTagZahl"></span></button>
      <button id="sdTonBtn" aria-pressed="false"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 10v4m4-9v14m4-11v8m4-13v18m4-11v4"/></svg><span id="sdTonText"></span></button>
    </div>
    <section id="sdTonLauf" hidden aria-label="Ton für Ton">
      <div class="sdTonKopf">
        <strong id="sdTonNote"></strong>
        <div><small id="sdTonTakt"></small><b id="sdTonOrt"></b></div>
        <div id="sdTonZaehler"></div>
      </div>
      <progress id="sdTonBalken" aria-label="Erkannte Töne"></progress>
      <p id="sdTonInfo" role="status"></p>
      <label id="sdTonOption"><input type="checkbox" id="sdTonCheck"> Mikro vor dem Spielen prüfen</label>
      <div id="sdTonPegel" hidden>
        <div aria-hidden="true"><span id="sdTonAusschlag"></span></div>
        <span id="sdTonPegelText" role="status"></span>
      </div>
      <div id="sdTonTasten">
        <button id="sdTonMic" class="sdGruen" aria-pressed="false">Mikro an</button>
        <button id="sdTonNeu" hidden>Neue Runde</button>
        <button id="sdTonHilfe">Ton hören</button>
        <button id="sdTonFehler" hidden></button>
      </div>
      <small>Das Mikro prüft die Tonhöhe auf deinem Gerät. Daniel zeigt einen passenden Griff.</small>
    </section>
    <div id="sdLernweg">
      <div id="sdEinstieg">
        <button id="sdMitDaniel" aria-expanded="false" aria-controls="sdTraining">
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 17v-3m5 3v-7m5 7V7m5 10V4"/></svg>
          <span>Mit Daniel üben</span><small id="sdEmpfehlung"></small><span aria-hidden="true">›</span>
        </button>
        <button id="sdHeute" aria-expanded="false" aria-controls="sdFaellig" hidden></button>
      </div>
      <div id="sdFaellig" hidden></div>
      <section id="sdTraining" aria-label="Mit Daniel üben" hidden>
        <div class="sdZeile">
          <b id="sdCoachTitel">Mit Daniel üben</b>
          <button id="sdOhr" aria-pressed="false" aria-label="Vorspiel nach Gehör">Gehör</button>
          <button id="sdTrainingZu" aria-label="Zurück zum freien Spielen">×</button>
        </div>
        <div id="sdAuftrag" role="status"></div>
        <div id="sdStelle">
          <label>Von Takt<select id="sdVon"></select></label>
          <label>Bis Takt<select id="sdBis"></select></label>
          <label>Starttempo<select id="sdAnfang"></select></label>
        </div>
        <div id="sdLeiter">
          <label><input id="sdAuto" type="checkbox"> Tempo steigern</label>
          <span id="sdStufen"></span>
        </div>
        <div id="sdSchritteTempo" hidden></div>
        <div id="sdUrteil" hidden>
          <button id="sdNochmal">Noch unsicher</button>
          <button id="sdSicher">Sicher gespielt</button>
        </div>
        <div id="sdAktionen">
          <button id="sdTrainStart">Übung starten</button>
          <button id="sdAnlauf" hidden></button>
        </div>
        <small id="sdEigen"></small>
      </section>
    </div>
  <div id="sdPartitur">
    <div id="sdVerlauf" hidden><span id="sdAbschnitt"></span><span id="sdDanach"></span></div>
    <progress id="sdFort" hidden aria-label="Position im Musikstück"></progress>
    <div class="sdZeile"><b id="sdGriff"></b><span id="sdPhase"></span></div>
    <div id="sdRaster" role="group" aria-label="Anschlag anhören"></div>
    <div class="sdInfo" id="sdTon"></div>
  </div>
  <div class="sdReihe" id="sdBereich" hidden>
    <select id="sdTeil" aria-label="Ganzes Lied, Abschnitt oder einzelner Takt"></select>
    <select id="sdMix" aria-label="Wer spielt deinen Part?"><option value="beide">Zusammen</option><option value="ich">Ich spiele</option><option value="nur">Nur mein Part</option></select>
  </div>
  <div class="sdReihe" id="sdStimmen"><span id="sdStimmenText" hidden>Stimme im Tab</span><div id="sdTakte" role="group" aria-label="Takte wählen"><button>Beide</button><button>Takt 1</button><button>Takt 2</button></div>
    <select id="sdSpur" aria-label="Stimme zum Anhören"></select>
  </div>
  <div class="sdReihe sdSpiel">
    <button id="sdStart" class="sdGruen">Vorspielen</button>
    <select id="sdZeitlupe" aria-label="Zeitlupe für Bild und Ton"><option value="1">1×</option><option value=".5">½×</option><option value=".25">¼×</option></select>
    <div class="sdTempo"><button aria-label="Vier BPM langsamer" id="sdMinus">−</button><button id="sdBpm" aria-label="Originaltempo einstellen"></button><button aria-label="Vier BPM schneller" id="sdPlus">+</button></div>
  </div>
   </div>
  </div>
  <p id="sdZiel"></p>
  <p id="sdQuelle" hidden></p>
  <div class="sdPaar">
    <label>Übeform<select id="sdModus"><option value="beispiel">Vorspiel</option><option value="antwort">Vor &amp; nach</option><option value="schleife">4 Runden</option></select></label>
    <label>Klick<select id="sdKlick"><option value="alle">Alle Viertel</option><option value="24">Nur 2 und 4</option><option value="eins">Nur die Eins</option><option value="luecke">Mit Lücke</option><option value="aus">Ohne Klick</option></select></label>
  </div>
  <p id="sdHinweis" role="status"></p>
  <div class="sdTipps">
    <div class="sdZeile"><b>Daniels Tipp</b><button id="sdSprechen">Anhören</button></div>
    <p id="sdTipp"></p>
    <details id="sdMehr"><summary>Fehler und Profi-Aufgabe</summary><p id="sdFehler"></p><p id="sdExtra"></p></details>
    <details id="sdHilfe"><summary>So liest du die Anzeige</summary><p></p></details>
  </div>
  <div id="sdBilanz">
    <strong>Timing-Test</strong><p id="sdBest"></p>
    <button id="sdTest">Mit Mikrofon üben</button>
  </div>
  <p id="sdSpeicher" role="status"></p>
 </div>
 <section id="sdTag" hidden aria-label="Dein Tagesplan">
   <div class="sdZeile"><button id="sdTagZu">‹ Zurück</button><span id="sdTagDatum"></span></div>
   <h3 id="sdTagZiel"></h3>
   <div id="sdTagListe"></div>
   <p id="sdTagHilfe"></p>
   <strong>Deine letzten sieben Tage</strong>
   <div id="sdWoche"></div>
 </section>
 <div id="sdMessung" hidden>
    <button id="sdZurueck">‹ Zur Etüde</button>
    <p id="sdTestinfo">Mit Kopfhörern spielen. Der Test prüft die Einsätze aller Stimmen zusammen. Gleichzeitige Töne zählen als ein Anschlag. Tonhöhe und Griff bleiben offen.</p>
    <p id="sdZwischen" role="status" hidden></p>
    <section id="sdTaktcoach" aria-label="Rhythmusvergleich" hidden>
      <div id="sdTaktWahl" role="group" aria-label="Takt zum Anhören und Üben"></div>
      <strong id="sdTaktName"></strong>
      <div id="sdTaktAudio">
        <button id="sdVorbild" aria-pressed="false">Vorbild</button>
        <button id="sdNachklang" aria-pressed="false" hidden>Dein Timing</button>
        <button id="sdHalbtakt" aria-label="Vergleich in halbem Tempo" aria-pressed="false">½×</button>
      </div>
      <progress id="sdTaktLauf" aria-label="Wiedergabe im Takt" hidden></progress>
      <small id="sdTaktStatus" role="status"></small>
      <div id="sdTaktVergleich" hidden>
        <div id="sdTaktSkala"><span>← Früh</span><span id="sdTaktFenster"></span><span>Spät →</span></div>
        <div id="sdTaktZeilen" role="group" aria-label="Anschlag für Daniels Tipp wählen"></div>
        <p id="sdTaktRat" role="status"></p>
        <div id="sdTaktWeiter">
          <button id="sdTakt3d"></button>
          <button id="sdTaktNeu">Neu messen</button>
        </div>
      </div>
    </section>
    <div id="sdCheck"></div>
 </div>`;
document.body.append(dialog);
const $=id=>dialog.querySelector('#sd'+id);
const start=$('Start'),raster=$('Raster'),wahl=$('Wahl'),spur=$('Spur'),modus=$('Modus'),klick=$('Klick');
let u,basis,lied,gruppe,position,bpm,wahlTakt=-1,bar=0,felder,lauf=0,aktiv=false,frame,stimme,messId=0;
const labels=['','e','H','G','D','A','E'];
function option(el,wert,text){el.add(new Option(text,wert))}
function druck(el,ja){el.setAttribute('aria-pressed',String(ja))}
const angebote=gruppen.flatMap(([name,items],g)=>items.flatMap((e,j)=>[null,...lieder].map(song=>({
  g,j,song,id:e.id+(song?'--'+song.id:''),name:(song?song.titel+' · ':'')+e.titel,
  n:song?song.teile.reduce((sum,t)=>sum+t.takte.length,0):e.takte.length
}))));
function takte(){return training?.bars||P.auswahl(u,wahlTakt)}
function stimmeZumUeben(){return training||tonlauf.ziel()?'alle':spur.value}
const tag=window.StudienPraxis.tagesplan({$,angebote,laden,taktnamen,
  auswaehlen(a,bars){
    tagZu();trainingZu();aufgabe(a.g,a.j,a.song);trainingOeffnen(bars);
    dialog.scrollTop=0;
  }
});
function tagZu(){
  $('Tag').hidden=true;$('Main').hidden=false;
  $('Titel').textContent=lied?'Musikstücke':'Etüden';
  bilanz();dialog.scrollTop=0;
}
$('TagBtn').onclick=()=>{
  stop();tag.zeige(u.id);dialog.scrollTop=0;
};
$('TagZu').onclick=()=>{
  tagZu();bereit(cursor);$('TagBtn').focus({preventScroll:true});
};
const tonlauf=window.StudienPraxis.tonlauf({$,taktnamen,
  zeigen(z){
    if(z.bar!==bar||!raster.querySelector('.sdZielton'))tafel(z.bar,false);
    zeige(z.i);bereit(z.i);
    raster.querySelector('.sdZielton')?.classList.remove('sdZielton');
    raster.children[z.i+1].children[z.nr].querySelector('b')?.classList.add('sdZielton');
    $('Phase').textContent='Einzeln';
    $('Ton').textContent=P.zaehlzeit(z.i)+' · '+beschreibung([z]);
  },
  abschliessen(tonprobe,bars,teil){
    speichern({tonprobe});
    if(!teil)tag.geuebt(u.id,bars);
  }
});
let vorherigerBlick;
function kamera(sicht){
  blick=sicht;
  for(const b of leiste.children)druck(b,b.dataset.sicht===blick);
}
function tonZu(){
  if(!tonlauf.ziel())return;
  tonlauf.schliessen();kamera(vorherigerBlick);
  dialog.classList.remove('sdEinzelton');druck($('TonBtn'),false);
  $('TonText').textContent='Ton für Ton';
  const i=cursor;tafel(bar,false);zeige(i);
}
$('TonBtn').onclick=()=>{
  if(gruppe===3){pruefen();return}
  const offen=!!tonlauf.ziel();
  stop();
  if(offen){bereit(cursor);return}
  vorherigerBlick=blick;kamera('links');
  dialog.classList.add('sdEinzelton');
  druck($('TonBtn'),true);$('TonText').textContent='‹ Zurück';
  const bars=takte();
  if(!tonlauf.oeffnen(u,bars,laden()[u.id]?.tonprobe)){
    kamera(vorherigerBlick);dialog.classList.remove('sdEinzelton');
    druck($('TonBtn'),false);$('TonText').textContent='Ton für Ton';
    return;
  }
  $('TonMic').focus({preventScroll:true});
};
function terminText(tag){
  const diff=tag-T.heute();
  return diff<=0?'heute':diff===1?'morgen':'in '+diff+' Tagen';
}
function empfehlung(){
  const data=laden(),f=T.faellig(data,angebote);
  const bars=T.einstieg(data[u.id],P.auswahl(u,wahlTakt),u.takte.length);
  $('Empfehlung').textContent=f.length?'':taktnamen(bars);
  $('Heute').hidden=!f.length;
  $('Heute').textContent=f.length+' fällig';
  $('Heute').setAttribute('aria-expanded','false');
  const box=$('Faellig');
  box.hidden=true;box.replaceChildren();
  for(const {a,t} of f){
    const b=document.createElement('button'),bars=T.bereich(t.von,t.bis);
    const titel=document.createElement('strong'),text=document.createElement('span');
    titel.textContent=a.name;
    text.textContent=taktnamen(bars)+' · '+t.bpm+' BPM'+(t.fokus?' · Timing':'');
    b.append(titel,text);
    b.onclick=()=>{
      aufgabe(a.g,a.j,a.song);
      trainingOeffnen(bars);
      dialog.scrollTop=0;
    };
    box.append(b);
  }
}
function neuerBereich(bars,tempo,hinweis){
  const alt=T.auswahl(laden()[u.id],bars,u.takte.length);
  training={bars,alt,fokus:alt?.fokus||hinweis,tempo:tempo??alt?.bpm??Math.max(36,Math.round(Math.min(u.bpm*.75,bpm))),fertig:false};
  $('Von').value=bars[0];$('Bis').value=bars.at(-1);
  $('Anfang').value=training.tempo;
  const f=training.fokus;
  if(training.tempo>=u.bpm)$('Auto').checked=false;
  tafel(bars[0],false);
  const i=f?.bar===bars[0]?f.i:0;
  zeige(i);bereit(i);trainingAnzeigen();
}
function trainingOeffnen(bars=T.einstieg(laden()[u.id],P.auswahl(u,wahlTakt),u.takte.length)){
  stop();
  for(const id of ['Von','Bis']){
    $(id).replaceChildren();
    u.takte.forEach((t,i)=>option($(id),i,i+1));
  }
  $('Anfang').replaceChildren();
  for(let n=36;n<=140;n++)option($('Anfang'),n,n+' BPM');
  $('Auto').checked=false;druck($('Ohr'),false);
  $('Training').hidden=false;
  $('MitDaniel').setAttribute('aria-expanded','true');
  dialog.classList.add('sdGefuehrt');
  neuerBereich(bars);
  $('TrainStart').focus({preventScroll:true});
}
function trainingZu(){
  if(!training)return;
  stop();training=null;
  $('Training').hidden=true;
  $('MitDaniel').setAttribute('aria-expanded','false');
  dialog.classList.remove('sdGefuehrt');
}
function fokusText(f){
  const was=f.grund==='fehlt'?'Einsatz fehlt':f.grund==='extra'?'zusätzlicher Anschlag':
    Math.round(Math.abs(f.delta)*1000)+' ms zu '+(f.grund==='frueh'?'früh':'spät');
  return 'Takt '+(f.bar+1)+' · Schlag '+P.zaehlzeit(f.i)+' · '+was;
}
function tempi(){
  return T.tempostufen(training.tempo,u.bpm,$('Auto').checked);
}
function nachGehoer(){
  return !!training&&$('Ohr').getAttribute('aria-pressed')==='true';
}
$('Ohr').onclick=()=>{
  druck($('Ohr'),!nachGehoer());
  training.hinweis='';trainingAnzeigen();
};
function trainingAnzeigen(){
  if(!training)return;
  const {bars,tempo,alt,fertig,gespielt,hinweis}=training;
  const stufen=tempi(),test=training.fokus;
  $('Ohr').hidden=aktiv||fertig;
  $('CoachTitel').textContent=(fertig?'Wie lief es?':'Mit Daniel üben')+' · '+taktnamen(bars);
  $('Auftrag').textContent=fertig?'Deine Einschätzung bei '+gespielt+' BPM':aktiv?'Vier Klicks, dann spiele ich vor.':
    hinweis||(nachGehoer()?'Hör ohne Tabs und Fingerhilfe zu. Dann spielst du nach.':test?fokusText(test)+'. Achte auf die Markierung.':'Ich spiele vor. Danach spielst du aus dem Kopf.');
  $('Stelle').hidden=aktiv||fertig;
  $('Leiter').hidden=aktiv||fertig;
  $('Auto').disabled=tempo>=u.bpm;
  $('Stufen').textContent=stufen.length>1?stufen.join(' → ')+' BPM':'Ziel '+u.bpm+' BPM';
  $('SchritteTempo').hidden=!aktiv;
  if(aktiv){
    $('SchritteTempo').replaceChildren();
    for(const n of stufen){
      const el=document.createElement('span');el.textContent=n+' BPM';$('SchritteTempo').append(el);
    }
  }
  $('TrainStart').textContent=aktiv?'Stopp':fertig?'Runde wiederholen':stufen.length>1?stufen.length+' Runden starten':'Runde starten';
  $('Urteil').hidden=!fertig;
  if(fertig){
    const gut=T.wertung(alt,bars,gespielt,u.bpm,true);
    $('Sicher').textContent='Sicher · '+(gespielt>=u.bpm?terminText(gut.termin):gut.bpm+' BPM');
    $('Nochmal').textContent='Unsicher · '+Math.max(36,gespielt-6)+' BPM';
  }
  const anlauf=bars.length===1&&bars[0]>0;
  $('Anlauf').hidden=aktiv||fertig||!anlauf&&bars.at(-1)>=u.takte.length-1;
  $('Anlauf').textContent=$('Anlauf').hidden?'':anlauf?'Mit Anlauf':bars.length===1?'Mit Folgetakt':
    taktnamen(T.bereich(bars.at(-1)+1,Math.min(u.takte.length-1,bars.at(-1)+bars.length)))+' ›';
  $('Eigen').textContent=alt?.best?'Selbst bestätigt · '+alt.best+' BPM · Wiederholen '+terminText(alt.termin):
    'Ohne Mikrofon · Der Timing-Test zählt separat.';
}
function einschaetzen(sicher){
  if(!training?.fertig||aktiv)return;
  const {bars,gespielt,alt}=training;
  const t=T.wertung(alt,bars,gespielt,u.bpm,sicher);
  const id=T.kennung(bars);
  speichern({stellen:{...laden()[u.id]?.stellen,[id]:t},zuletzt:id});
  tag.geuebt(u.id,bars);
  training.alt=t;training.fertig=false;
  if(sicher)training.fokus=null;
  training.tempo=t.bpm;$('Anfang').value=t.bpm;
  training.hinweis=sicher?(gespielt>=u.bpm?'Zieltempo geschafft. Wiederholen '+terminText(t.termin)+'.':
    'Nächster Versuch mit '+t.bpm+' BPM. Bleib locker.'):'Zähle leise mit und lass die Hand locker.';
  // Nach einer unsicheren Runde zuerst das langsamere Tempo festigen.
  if(!sicher||t.bpm>=u.bpm)$('Auto').checked=false;
  tafel(bars[0]);trainingAnzeigen();
  $('TrainStart').focus({preventScroll:true});
}
$('MitDaniel').onclick=()=>trainingOeffnen();
$('TrainingZu').onclick=()=>{
  trainingZu();aktualisieren();empfehlung();
  $('MitDaniel').focus({preventScroll:true});
};
$('Heute').onclick=()=>{
  $('Faellig').hidden=!$('Faellig').hidden;
  $('Heute').setAttribute('aria-expanded',String(!$('Faellig').hidden));
};
$('Von').onchange=$('Bis').onchange=e=>{
  let a=Number($('Von').value),b=Number($('Bis').value);
  if(a>b){if(e.target===$('Von'))b=a;else a=b}
  neuerBereich(T.bereich(a,b));
};
$('Anfang').onchange=()=>{
  training.tempo=Number($('Anfang').value);
  training.hinweis='';
  if(training.tempo>=u.bpm)$('Auto').checked=false;
  trainingAnzeigen();
};
$('Auto').onchange=trainingAnzeigen;
$('Anlauf').onclick=()=>{
  const bars=training.bars,n=bars[0],bis=bars.at(-1);
  neuerBereich(bars.length===1&&n>0?[n-1,n]:bars.length===1?[n,n+1]:
    T.bereich(bis+1,Math.min(u.takte.length-1,bis+bars.length)),training.tempo,bars.length===1?training.fokus:null);
};
$('TrainStart').onclick=spielen;
$('Sicher').onclick=()=>einschaetzen(true);
$('Nochmal').onclick=()=>einschaetzen(false);
const leiste=$('Blick'),leinwand=$('Film');
const linksName=['leer','Zeige','Mittel','Ring','Klein'];
const rechtsName={p:'Daumen',i:'Zeige',m:'Mittel',a:'Ring',d:'↓ Abschlag',u:'↑ Aufschlag'};
const schlagTipp={K:'Ballen am Steg',N:'Zwei Kuppen',g:'Leise antippen',T:'Heller Fingertipp',S:'Daumen auf die Saiten',X:'Tiefe E-Saite lösen'};
let breite=0,hoehe=0,blick='lehrer',szene,film,cursor=0,zeit=0,verdeckt=false,vorigeAnzeige='',fehler3D=false;
const fingernamen=['','Zeigefinger','Mittelfinger','Ringfinger','Kleiner Finger'];
function ansicht(a){
  // In den Lücken zwischen den Anschlägen die tatsächlich gedrückten
  // Finger zeigen. Pro Barré genügt eine Angabe für alle seine Saiten.
  const halten=!a.length&&!verdeckt&&!film.perc&&zeit>=0;
  if(halten)a=film.griffe.map(l=>l.find(n=>n.zeit<=zeit&&zeit<=n.ab)).filter(Boolean);
  const id=a.map(n=>n.schlag||[n.nr,n.bund,n.d,n.finger,n.breite].join('/')).join();
  const blindText=nachGehoer()&&$('Phase').textContent!=='Du spielst'?'Nur zuhören':'Du bist dran';
  const key=verdeckt?blindText:zeit<0?'bereit':halten?'halten'+id:id||'pause';
  if(key===vorigeAnzeige)return;
  vorigeAnzeige=key;
  const host=$('Finger');host.replaceChildren();
  host.classList.toggle('sdHalten',halten);
  if(!a.length){host.textContent=verdeckt?blindText:zeit<0?'Bereit':'Kein neuer Anschlag';return}
  for(const n of a){
    const el=document.createElement('span'),k=document.createElement('strong'),v=document.createElement('small');
    if(n.schlag){k.textContent=P.klang[n.schlag];v.textContent=schlagTipp[n.schlag]}
    else if(halten){
      const nr=n.breite?Math.min(...n.nrs)+'–'+Math.max(...n.nrs):n.nr;
      k.textContent=(a.length>2?'S':n.breite?'Saiten ':'Saite ')+nr+' · Bund '+n.bund;
      v.textContent=a.length===1?fingernamen[n.d]+' halten':'Finger '+n.d+' halten';
    }else{
      k.textContent=(a.length<=2?'Saite '+n.nr+' · ':'')+labels[n.nr]+(n.bund?' · Bund '+n.bund:' · leer');
      v.textContent=(a.length<=2?'L '+linksName[n.d]+'  ·  R '+rechtsName[n.finger]:(n.d?linksName[n.d]:'–')+' / '+rechtsName[n.finger]);
      el.title='Saite '+n.nr+' · '+(n.d?fingernamen[n.d]:'leer')+' · '+rechtsName[n.finger];
    }
    el.append(k,v);host.append(el);
  }
}
const punkte=$('Punkte');
const marken=Array.from({length:6},()=>{
  const el=document.createElement('i');el.hidden=true;punkte.append(el);return el;
});
function markieren(proj,treffer){
  let j=0;
  for(const {x,y,z,zeichen,leise} of treffer){
    const [u,v]=proj(x,y,z);
    if(u<.018||u>.982||v<.027||v>.973)continue;
    const el=marken[j++];
    el.style.left=(100*u)+'%';el.style.top=(100*v)+'%';
    el.hidden=false;el.classList.toggle('sdHalten',leise);
    if(el.textContent!==zeichen)el.textContent=zeichen;
  }
  while(j<marken.length)marken[j++].hidden=true;
}
function bild3d(t=zeit,blind=verdeckt){
  zeit=t;verdeckt=blind;
  if(!film||!dialog.open||$('Main').hidden)return;
  const an=blind?[]:film.noten.filter(n=>t>=n.zeit-1e-7&&t<n.zeit+film.step-1e-7);
  const saite=tonlauf.ziel()?.nr;
  ansicht(saite?an.filter(n=>n.nr===saite):an);
  if(fehler3D)return;
  try{
    szene??=window.Nah.create(leinwand);
    const {links,rechts,aktiv:klingend,aktuell,options}=window.StudienHand.haende(film,t,blind,saite);
    options.continuous=aktiv;options.makro=blick!=='lehrer';
    if(blick==='rechts'&&film.solo)options.solo=false;
    punkte.hidden=blind||blick==='lehrer'||film.perc;
    if(!punkte.hidden)options.griffProjektion=proj=>markieren(proj,window.StudienHand.treffer(blick,links,klingend,aktuell));
    breite=leinwand.clientWidth;hoehe=leinwand.clientHeight;
    szene.draw(blick,rechts,links,options);
  }catch(e){
    console.warn('3D-Ansicht nicht verfügbar',e);
    fehler3D=true;leinwand.hidden=true;leiste.hidden=true;punkte.hidden=true;
    $('Ersatz').hidden=false;
  }
}
function bereit(i=0){
  if(aktiv||!u)return;
  // Für Standbilder genügen der aktuelle und die benachbarten Takte.
  const aus=takte(),n=aus.indexOf(bar);
  const umfeld=aus.slice(Math.max(0,n-1),n+2);
  const art=stimmeZumUeben();
  film=window.StudienHand.planen(u,P.ablauf(u,{bpm:training?.tempo??bpm,takt:umfeld,spur:art,klick:'aus'}),art);
  cursor=i;bild3d((i+umfeld.indexOf(bar)*16)*film.step,false);
}
function weiter(d){
  if(tonlauf.ziel()){tonlauf.weiter(d);return}
  stop();
  const punkte=takte().flatMap(n=>P.taktDaten(u,n).flatMap((feld,i)=>
    feld.some(x=>P.stimme(x,stimmeZumUeben()))?[n*16+i]:[]));
  if(!punkte.length)return;
  const j=bar*16+cursor;
  const n=d>0?(punkte.find(x=>x>j)??punkte[0]):(punkte.reverse().find(x=>x<j)??punkte[0]);
  if(bar!==Math.floor(n/16))tafel(Math.floor(n/16),false);
  einzeln(n%16);
}
$('Frueher').onclick=()=>weiter(-1);
$('Spaeter').onclick=()=>weiter(1);
for(const btn of leiste.children)btn.onclick=()=>{
  kamera(btn.dataset.sicht);
  bild3d();
};
$('Zeitlupe').onchange=()=>{stop();bereit(cursor)};
if(window.ResizeObserver)new ResizeObserver(()=>{if(!aktiv&&!leinwand.hidden&&(breite!==leinwand.clientWidth||hoehe!==leinwand.clientHeight))bild3d()}).observe(leinwand);
function speichern(info){
  const data=laden();
  const pro={...data[u.id],...info};
  if(info.best)pro.best=Math.max(info.best,Number(data[u.id]?.best)||0);
  data[u.id]=pro;
  data.aktuell=basis.id;
  data.lied=lied?.id||'';
  try{localStorage.setItem(key,JSON.stringify(data));$('Speicher').textContent=''}
  catch{$('Speicher').textContent='Der Browser erlaubt gerade kein Speichern.'}
}
// Beatcheck prüft höchstens zwei Takte. Beim Lied bilden jeweils zwei
// benachbarte Takte eine Aufgabe, ein einzelner Schlusstakt bleibt spielbar.
function probe(){
  const bars=takte();
  const ab=Math.floor(bars.indexOf(bar)/2)*2;
  return bars.slice(ab,ab+2);
}
function taktnamen(bars){
  return 'Takt '+(bars[0]+1)+(bars.length>1?'–'+(bars.at(-1)+1):'');
}
function prueftaste(){
  $('Test').textContent=training||lied?'Timing testen · '+taktnamen(probe()):'Mit Mikrofon üben';
}
function bilanz(){
  const speicher=laden(),x=speicher[u.id]||{};
  gruppen[gruppe][1].forEach((et,j)=>{
    const geschafft=speicher[et.id]?.best>=et.bpm;
    wahl.options[j].text=(j+1)+' · '+et.titel+(geschafft?' ✓':'');
  });
  if(lied){
    const ziel=Object.values(x.treffer||{}).filter(v=>v>=u.bpm).length;
    $('Stand').textContent=ziel+' / '+u.takte.length+' Takte';
    $('Best').textContent=(x.probe?x.probe+' · '+x.quote+' % bei '+x.tempo+' BPM. ':'')+
      (ziel===u.takte.length?'Deine Einsätze sitzen im ganzen Lied.':
      'Teste mit dem Mikrofon bis zu zwei Takte am Stück. Ab 90 % bei '+u.bpm+' BPM zählen sie zum Ziel für diesen Part.');
    return;
  }
  $('Stand').textContent=fortschritt()+' / '+katalog.length+' im Ziel';
  $('Best').textContent=(Number.isFinite(x.quote)?(x.takt===-1?'Beide Takte':'Takt '+(x.takt+1))+' · '+x.quote+' % bei '+x.tempo+' BPM. ':'')+
    (x.best?'Bestwert über beide Takte · '+x.best+' BPM. ':'')+
    (x.best>=u.bpm?'Timing-Ziel erreicht. Probiere die Profi-Aufgabe.':
     'Ziel sind 90 % über beide Takte bei mindestens '+u.bpm+' BPM. Zusätzliche Anschläge zählen als Fehler.');
}
function bereiche(){
  const teil=$('Teil');
  teil.replaceChildren();
  option(teil,'-1','Ganzes Lied');
  let i=0;
  for(const abschnitt of lied.teile){
    const ende=i+abschnitt.takte.length;
    option(teil,i+':'+ende,(i+1)+'–'+ende+' · '+abschnitt.name.split(' · ')[0]);
    i=ende;
  }
  const einzeln=document.createElement('optgroup');
  einzeln.label='Einzelne Takte';
  u.takte.forEach((t,n)=>einzeln.append(new Option('Takt '+(n+1)+' · '+t.akkord,n)));
  teil.append(einzeln);
}
function bereichWaehlen(bars){
  const wert=Array.isArray(bars)?bars[0]+':'+(bars.at(-1)+1):String(bars);
  if(![...$('Teil').options].some(o=>o.value===wert))option($('Teil'),wert,taktnamen(bars));
  $('Teil').value=wert;
}
function liedfeld(){
  dialog.classList.toggle('sdMitLied',!!lied);
  $('Titel').textContent=lied?'Musikstücke':'Etüden';
  $('Zurueck').textContent=lied?'‹ Zum Lied':'‹ Zur Etüde';
  $('ImLied').hidden=!!lied;
  $('Takte').hidden=!!lied;
  for(const id of ['Liedwahl','Bereich','Quelle','Verlauf','Fort','StimmenText'])$(id).hidden=!lied;
  $('Stimmen').hidden=!!lied&&spur.hidden;
  if(!lied){
    $('Vorschlag').textContent=lieder.find(l=>l.id===empfohlen[position]).titel;
    return;
  }
  $('Lied').value=lied.id;
  $('Art').textContent=u.rolle+' · '+u.tonart+' · '+u.takte.length+' Takte · '+u.bpm+' BPM';
  $('Quelle').textContent=lied.quelle+' · Eigene Gitarrenfassung';
  $('Fort').max=u.takte.length*16;
  bereiche();
}
function aufgabe(nr,index,wahlLied=lied){
  const imTraining=!!training;
  trainingZu();stop();
  gruppe=nr;position=(index+gruppen[nr][1].length)%gruppen[nr][1].length;
  const behalten=wahlLied&&wahlLied===lied&&dialog.open;
  const stuecke=gruppen[nr][1];basis=stuecke[position];
  if(!!wahlLied!==!!lied){
    klick.value=wahlLied?'aus':'alle';modus.value='beispiel';$('Mix').value='beide';
  }
  lied=wahlLied;
  tag.knopf();
  $('TonText').textContent=gruppe===3?'Timing testen':'Ton für Ton';
  u=lied?window.StudienMusik.arrangieren(basis,lied):basis;
  wahl.replaceChildren();
  stuecke.forEach((x,j)=>option(wahl,j,(j+1)+' · '+x.titel));
  wahl.value=position;
  [...$('Gruppen').children].forEach((b,i)=>druck(b,i===nr));
  const data=laden()[u.id];
  bpm=Number.isInteger(data?.bpm)&&data.bpm>=36&&data.bpm<=140?data.bpm:u.bpm;
  $('Bpm').title='Zurück auf '+u.bpm+' BPM';
  $('Art').textContent=u.technik+' · '+u.tonart+' · Ziel '+u.bpm+' BPM';
  $('Ziel').textContent=u.ziel;
  $('Tipp').textContent=u.tipp;
  $('Fehler').textContent=u.fehler;$('Extra').textContent='Profi-Aufgabe · '+u.extra;
  $('Mehr').open=false;$('Hilfe').open=false;
  $('Hilfe').querySelector('p').textContent=gruppe===3?
    'K = Kick mit dem Handballen neben dem Steg. T = heller Tap, N = Snare mit zwei Kuppen, g = leiser Tap. S = Daumen-Slap, X = Snap an gedämpfter Saite. Tippe sanft aufs Schlagbrett oder auf den Oberschenkel.':
    'Die hohe e-Saite steht oben, die tiefe E-Saite unten. Grüne Zahlen sind betont. Zahlen geben den Bund an, 0 bedeutet leer. Übereinander stehende Zahlen erklingen zusammen. Jedes Feld dauert ein Sechzehntel. Unter dem 3D-Bild steht je Saite zuerst der Greiffinger, dann der Anschlagfinger oder die Plektrumrichtung. L und R stehen für linke und rechte Hand. Die Punkte zeigen links 1 bis 4 für Zeige-, Mittel-, Ring- und kleinen Finger. Rechts stehen p, i, m und a für Daumen, Zeige-, Mittel- und Ringfinger. Helle Punkte markieren neue Töne, dunkle stehen für gehaltene Finger. Die Pfeile führen zum nächsten oder vorigen Anschlag. Mit ½× und ¼× laufen Ton und Bewegung langsamer.';
  spur.replaceChildren();
  option(spur,'alle','Alle Stimmen');
  if(gruppe===0){option(spur,'bass','Bass · 4–6');option(spur,'hoch','Oben · 1–3')}
  if(gruppe===3&&u.takte.some(t=>t.noten.some(x=>x[1]==='g')))option(spur,'kern','Ohne Ghosts');
  spur.hidden=spur.length===1;
  liedfeld();
  if(behalten)bereichWaehlen(wahlTakt);else wahlTakt=-1;
  speichern({bpm});bilanz();regler();tafel(P.auswahl(u,wahlTakt)[0]);empfehlung();
  if(imTraining)trainingOeffnen();
}
function regler(){
  $('Bpm').textContent=bpm+' BPM';
  $('Minus').disabled=bpm<=36;$('Plus').disabled=bpm>=140;
  [...$('Takte').children].forEach((b,i)=>druck(b,wahlTakt===i-1));
  const luecke=klick.querySelector('[value=luecke]');
  if(!u)return;
  const lang=P.auswahl(u,wahlTakt).length>1;
  luecke.disabled=!lang&&modus.value==='beispiel';
  if(luecke.disabled&&klick.value==='luecke')klick.value='alle';
  const selbst=lied&&$('Mix').value==='ich';
  const text=selbst?'Nach vier Klicks spielst du zu den anderen Stimmen. Daniel zeigt deinen Part stumm.':modus.value==='antwort'?'Vier Klicks, dann Daniel. Du antwortest genauso lang.':
    modus.value==='schleife'?'Nach vier Klicks folgen vier Durchgänge.':'Tippe eine Spalte an, um den einzelnen Anschlag zu hören.';
  $('Hinweis').textContent=text+(klick.value==='luecke'?(lang?' Jeder zweite Takt ohne Klick.':' Jeder zweite Durchgang ohne Klick.'):'');
  if(!aktiv)start.textContent=selbst?'Mitspielen':modus.value==='beispiel'?'Vorspielen':'Start';
}
function beschreibung(feld){
  return feld.length?feld.map(x=>x.schlag?P.klang[x.schlag]:labels[x.nr]+' '+(x.bund?'Bund '+x.bund:'leer')+' ('+P.ton(x.nr,x.bund)+')').join(' · '):'Kein neuer Anschlag';
}
function zeige(i,stumm=false){
  const alt=raster.querySelector('.sdAktiv');
  if(alt)alt.classList.remove('sdAktiv');
  if(i<0)return;
  cursor=i;
  if(lied)$('Fort').value=bar*16+i+1;
  raster.children[i+1].classList.add('sdAktiv');
  $('Ton').textContent=stumm?'Spiel aus dem Gedächtnis.':P.zaehlzeit(i)+' · '+beschreibung(felder[i].filter(n=>P.stimme(n,stimmeZumUeben())));
}
function liedteil(nr){
  for(const teil of lied.teile){
    if(nr<teil.takte.length)return teil;
    nr-=teil.takte.length;
  }
}
function tafel(nr,zeichnen=true){
  bar=nr;felder=P.taktDaten(u,bar);
  raster.replaceChildren();
  const perc=gruppe===3;
  const fokus=training?.fokus;
  const zeilen=perc?['Hoch','Saite','Bass']:labels.slice(1);
  const spalte=document.createElement('div');
  spalte.className='sdRand';
  for(const text of ['',...zeilen]){const z=document.createElement('span');z.textContent=text;spalte.append(z)}
  raster.classList.toggle('sdDrums',perc);
  raster.append(spalte);
  felder.forEach((feld,i)=>{
    const btn=document.createElement('button');
    btn.type='button';
    btn.setAttribute('aria-label','Schlag '+P.zaehlzeit(i)+' · '+beschreibung(feld));
    const kopf=document.createElement('span');
    kopf.textContent=P.zahlen[i];btn.append(kopf);
    if(i%4===0)btn.className='sdViertel';
    zeilen.forEach((name,j)=>{
      const z=document.createElement('span');
      const ton=feld.find(x=>perc?(x.schlag==='K'?2:'SX'.includes(x.schlag)?1:0)===j:x.nr===j+1);
      if(ton){
        const b=document.createElement('b');b.textContent=perc?ton.schlag:ton.bund;
        if(perc)b.dataset.schlag=ton.schlag;
        else if(ton.pegel>=.95)b.className='sdBetont';
        if(!P.stimme(ton,stimmeZumUeben()))b.className='sdLeise';
        z.append(b);
      }
      btn.append(z);
    });
    if(fokus?.bar===nr&&fokus.i===i){
      btn.classList.add('sdUeben');
      btn.setAttribute('aria-label',btn.getAttribute('aria-label')+' · '+fokusText(fokus));
    }
    btn.onclick=()=>einzeln(i);
    raster.append(btn);
  });
  $('Griff').textContent='Takt '+(nr+1)+' · '+u.takte[nr].akkord;
  if(lied){
    const teil=liedteil(nr);
    $('Abschnitt').textContent=teil.name+' · '+(nr+1)+' / '+u.takte.length;
    const bars=takte();
    $('Danach').textContent=nr===bars.at(-1)?'Ende': 'Danach '+u.takte[nr+1].akkord;
  }
  prueftaste();
  $('Phase').textContent='4/4';
  zeige(0);
  if(zeichnen)bereit();
}
function still(){
  if(stimme){stimme=null;window.speechSynthesis?.cancel()}
  $('Sprechen').textContent='Anhören';
}
function stop(){
  taktcoach?.stop();tonZu();
  ++lauf;aktiv=false;
  cancelAnimationFrame(frame);
  still();window.Sound?.stop();
  raster.inert=false;dialog.classList.remove('sdNurOhr');
  if(raster.classList.contains('sdBlind')){
    raster.classList.remove('sdBlind');zeige(0);bereit();
  }
  $('Phase').textContent='4/4';
  regler();trainingAnzeigen();
}
function plan(){
  const ohneMich=!!lied&&$('Mix').value==='ich';
  return P.ablauf(u,{bpm,takt:wahlTakt,spur:spur.value,modus:modus.value,klick:klick.value,
    begleitung:!!lied&&$('Mix').value!=='nur',ohneMich,einzaehlen:ohneMich});
}
async function einzeln(i){
  if(tonlauf.ziel()){tonlauf.stelle(bar,i);return}
  stop();
  zeige(i);bereit(i);
  const token=lauf;
  const teil=P.ablauf(u,{bpm:60,takt:bar,spur:stimmeZumUeben(),klick:'aus'});
  const noten=teil.ereignisse.filter(x=>x.zeit===i*.25).map(x=>({...x,zeit:0,bis:.89}));
  if(!noten.length)return;
  try{await window.Sound.vorspiel(noten,[],null,{etude:true})}
  catch{if(token===lauf)$('Hinweis').textContent='Dieser Anschlag konnte nicht geladen werden.'}
}
async function spielen(){
  if(aktiv){stop();bereit(cursor);return}
  stop();aktiv=true;
  const anfang=takte()[0];
  if(bar!==anfang)tafel(anfang,false);
  const id=lauf,faktor=training?1:Number($('Zeitlupe').value);
  let runden,tonfolge,dauer;
  try{
    if(training){
      training.fertig=false;training.hinweis='';trainingAnzeigen();
      if(nachGehoer()){
        dialog.classList.add('sdNurOhr');
        raster.classList.add('sdBlind');raster.inert=true;
        $('Ton').textContent='Nur zuhören';
        bild3d(0,true);
      }
      const s=T.serie(u,training.bars,tempi(),!!lied);
      runden=s.runden;tonfolge=s.folge;dauer=s.dauer;
    }else{
      const einzel=plan();
      runden=[{ab:0,plan:einzel,bpm}];dauer=einzel.dauer;
      tonfolge=einzel.ereignisse.map(n=>({...n,zeit:n.zeit/faktor,...(n.bis?{bis:n.bis/faktor}:{})}));
    }
    for(const r of runden)r.film=window.StudienHand.planen(u,r.plan,stimmeZumUeben());
    start.textContent='Stopp';
    $('Phase').textContent='Lädt …';
    const ab=await window.Sound.vorspiel(tonfolge,[],null,{etude:true});
    if(id!==lauf)return;
    if(!Number.isFinite(ab))throw Error();
    let alt=-2,stelle=0,runde=0;
    function bild(){
      if(id!==lauf)return;
      const zeit=(window.Sound.audible()-ab)*faktor;
      if(zeit>=dauer){
        if(training){
          training.fertig=true;
          training.gespielt=runden.at(-1).bpm;
        }
        stop();bereit(cursor);$('Phase').textContent='Fertig';
        if(training)$('Nochmal').focus({preventScroll:true});
        else $('Hinweis').textContent='Vergleiche deinen Anschlag mit Daniels Tipp. Tippe auf die BPM-Zahl für das Originaltempo.';
        return;
      }
      // Die Audiouhr ist massgeblich, auch wenn bei einem Tempowechsel
      // mehrere Bilder ausgelassen werden.
      while(runden[runde+1]?.ab<=zeit){runde++;stelle=0;alt=-2}
      const r=runden[runde],ablauf=r.plan,t=zeit-r.ab;
      film=r.film;
      const i=Math.floor(t/ablauf.step);
      if(i>=0&&i!==alt){
        alt=i;
        if(i<ablauf.vorlauf){
          if(bar!==anfang)tafel(anfang,false);
          raster.classList.toggle('sdBlind',nachGehoer());raster.inert=nachGehoer();
          if(nachGehoer())$('Ton').textContent='Nur zuhören';
          $('Phase').textContent='Einzählen · '+(1+Math.floor(i/4));zeige(-1);
        }else{
          while(ablauf.abschnitte[stelle+1]?.offset<=i)stelle++;
          const teil=ablauf.abschnitte[stelle];
          if(bar!==teil.bar)tafel(teil.bar,false);
          raster.inert=teil.antwort||nachGehoer();
          raster.classList.toggle('sdBlind',raster.inert);
          $('Phase').textContent=teil.antwort?'Du spielst':!training&&modus.value==='schleife'?teil.runde+' / 4':
            !training&&lied&&$('Mix').value==='ich'?'Du spielst':'Daniel';
          zeige(i-teil.offset,raster.inert);
          if(!teil.antwort&&nachGehoer())$('Ton').textContent='Nur zuhören';
        }
        if(training){
          const status=$('Phase').textContent;
          if($('Auftrag').textContent!==status)$('Auftrag').textContent=status;
          [...$('SchritteTempo').children].forEach((s,j)=>s.classList.toggle('sdJetzt',j===runde));
        }
      }
      bild3d(t,ablauf.abschnitte[stelle].antwort||nachGehoer());
      frame=requestAnimationFrame(bild);
    }
    bild();
  }catch{
    if(id!==lauf)return;
    stop();
    $(training?'Auftrag':'Hinweis').textContent='Audio konnte nicht gestartet werden. Bitte erneut versuchen.';
  }
}
let taktcoach;
function testZu(){
  taktcoach?.schliessen();taktcoach=null;
  ++messId;window.Beatcheck?.close();$('Check').replaceChildren();
  $('Messung').hidden=true;$('Main').hidden=false;$('Titel').textContent=lied?'Musikstücke':'Etüden';
  if(training){
    training.alt=T.auswahl(laden()[u.id],training.bars,u.takte.length);
    training.fokus=training.alt?.fokus;
    trainingAnzeigen();tafel(bar);
  }
  bilanz();empfehlung();
}
function schlagUeben(n,e,tempo){
  testZu();trainingZu();
  wahlTakt=n;if(lied)bereichWaehlen(n);
  spur.value='alle';modus.value='beispiel';$('Zeitlupe').value='1';
  kamera('rechts');trainingOeffnen([n]);
  // Der angetippte Schlag hat Vorrang vor dem gespeicherten Vorschlag.
  training.fokus=e.art==='passt'?null:{bar:n,i:e.i,grund:e.art,delta:e.delta};
  training.tempo=tempo;$('Anfang').value=tempo;
  tafel(n,false);zeige(e.i);bereit(e.i);trainingAnzeigen();dialog.scrollTop=0;
}
function pruefen(){
  stop();
  if(training){training.fertig=false;training.hinweis='';trainingAnzeigen()}
  const bars=probe();
  const id=++messId,def=P.pruefung(u,bars);
  $('Testinfo').hidden=false;
  $('Testinfo').textContent=taktnamen(bars)+(lied?' · '+u.rolle:'')+'. '+
    'Mit Kopfhörern spielen. Der Test prüft alle Anschläge in deinen Tabs. Gleichzeitige Töne zählen als ein Anschlag. Tonhöhe und Griff bleiben offen.';
  $('Main').hidden=true;$('Messung').hidden=false;$('Titel').textContent='Timing-Test';
  $('Zurueck').focus();dialog.scrollTop=0;
  const tempo=training?.tempo??bpm;
  if(gruppe===3){
    const legende=Array.from(new Set(def.pattern)).filter(k=>k!=='.').map(k=>k+' = '+P.klang[k]);
    $('Testinfo').textContent=legende.join(' · ')+'. Mit Kopfhörern spielen. Das Mikro misst den Zeitpunkt, die Schlagart gibt Daniel vor.';
    taktcoach=window.StudienTaktcoach.oeffnen({$,def,bars,bpm:tempo,zeigen:schlagUeben});
  }
  const coach=taktcoach;
  window.Beatcheck.open($('Check'),{...def,bpm:tempo,title:u.titel,click:true,
    onStart:coach?.start,onTakt:coach?.zwischen,
    onStep:i=>{if(i===-1&&id===messId)coach?.ende()},
    onGrade(d){
      if(!dialog.open||id!==messId)return;
      const x=P.bilanziere(d,def.firstBar);
      if(!x.messbar)return {message:x.message};
      const ergebnis=P.taktBilanz(d,bars),{sitzt,fokus}=ergebnis;
      const alt=laden()[u.id],voll=bars.length===u.takte.length;
      const info={quote:x.prozent,tempo:d.bpm,...T.messung(alt,ergebnis,d.bpm)};
      if(lied){
        const treffer={...alt?.treffer};
        for(const t of ergebnis.takte)if(t.sitzt)treffer[t.bar]=Math.max(treffer[t.bar]||0,d.bpm);
        speichern({...info,treffer,probe:taktnamen(bars)});
      }else{
        speichern({...info,takt:voll?-1:bars[0],...(sitzt&&voll?{best:d.bpm}:{})});
      }
      tag.geuebt(u.id,bars);bilanz();empfehlung();
      coach?.ergebnis(d,fokus);
      const text=ergebnis.takte.map(t=>'Takt '+(t.bar+1)+' · '+t.genau+' von '+t.gesamt+
        (t.extra?' (+'+t.extra+')':'')).join(' / ');
      if(fokus){
        const tempo=Math.max(36,d.bpm-6);
        return {message:text+'. '+fokusText(fokus)+'.',
          knopf:'Takt '+(fokus.bar+1)+' üben · '+tempo+' BPM',
          weiter(){
            if(!dialog.open||id!==messId)return;
            testZu();trainingZu();
            bpm=tempo;spur.value='alle';modus.value='beispiel';$('Zeitlupe').value='1';
            wahlTakt=fokus.bar;if(lied)bereichWaehlen(wahlTakt);
            speichern({bpm});regler();trainingOeffnen([fokus.bar]);dialog.scrollTop=0;
          }};
      }
      if(!sitzt)return {message:x.message};
      const weiter=!!lied&&d.bpm>=u.bpm;
      const n=weiter?bars.at(-1)+1:bars[0];
      const folge=!lied||n>=u.takte.length?-1:u.takte.slice(n,n+2).map((_,i)=>n+i);
      const tempo=weiter?u.bpm:!lied&&!voll?d.bpm:d.bpm<u.bpm?Math.min(x.tempo,u.bpm):x.tempo;
      const ziel=folge===-1?(lied?'Ganzes Lied':'Beide Takte'):taktnamen(folge);
      return {message:text+'. '+x.message+(!lied&&voll&&d.bpm>=u.bpm?' Timing-Ziel erreicht.':''),
        knopf:ziel+' · '+tempo+' BPM',
        weiter(){
          if(!dialog.open||id!==messId)return;
          testZu();trainingZu();
          bpm=tempo;spur.value='alle';modus.value='beispiel';$('Mix').value='beide';
          if(!lied)klick.value='alle';
          $('Zeitlupe').value='1';speichern({bpm});wahlTakt=folge;
          if(lied)bereichWaehlen(folge);
          aktualisieren();dialog.scrollTop=0;start.focus({preventScroll:true});
        }};
    }
  });
}
function sprich(){
  if(stimme){still();return}
  stop();
  const stelle=training?.fokus;
  const tipp=stelle?fokusText(stelle)+'. '+({
    fehlt:'Zähle die Pause vorher laut mit.',
    extra:'Lass an dieser Stelle Platz und dämpfe die Saiten.',
    frueh:'Warte einen Moment länger auf den Puls.',
    spaet:'Bereite die Bewegung schon auf dem vorigen Schlag vor.'
  })[stelle.grund]+' ':'';
  const plan=training?'Wir üben '+taktnamen(training.bars).replace('–',' bis ')+' bei '+training.tempo+' Schlägen pro Minute. '+
    (nachGehoer()?'Hör erst zu. ':'Schau auf meine Hand. ')+'Danach spielst du allein. ':'';
  const s=new SpeechSynthesisUtterance(plan+tipp+u.ziel+' '+u.tipp);
  s.lang='de-DE';s.rate=.94;
  const de=speechSynthesis.getVoices().filter(v=>v.lang.startsWith('de'));
  if(de.length)s.voice=de.find(v=>v.localService)||de[0];
  s.onend=()=>{if(stimme===s){stimme=null;$('Sprechen').textContent='Anhören'}};
  s.onerror=()=>{if(stimme===s){s.onend();$('Hinweis').textContent='Keine deutsche Stimme verfügbar. Der Tipp steht unter dem Notenbild.'}};
  stimme=s;$('Sprechen').textContent='Stopp';speechSynthesis.speak(s);
}
function oeffnen(ziel){
  if(dialog.open)return;
  window.Studio?.stop();
  window.Studio?.mikroAus?.();
  window.Livebegleiter?.stoppen?.(true);
  window.DanielCoach?.ruhe?.();
  window.DanielCoach?.mikroAus?.();
  window.FragDaniel?.stumm?.();
  const data=laden(),wunsch=katalog.find(x=>x.id===ziel?.uebung)||katalog.find(x=>x.id===data.aktuell)||katalog[0];
  const rhythmus=ziel?.rhythmus==='1'||ziel?.rhythmus==='beide';
  // Ein leeres Lied wählt ausdrücklich die kurze Etüde, auch nach einem Musikstück.
  const musik=lieder.find(x=>x.id===(ziel?.lied??(rhythmus?'':data.lied)))||null;
  const g=gruppen.findIndex(([,list])=>list.includes(wunsch));
  aufgabe(g,gruppen[g][1].indexOf(wunsch),musik);
  dialog.showModal();dialog.scrollTop=0;bild3d();
  const params=new URLSearchParams(location.search);
  if(rhythmus&&gruppe===3){
    wahlTakt=ziel.rhythmus==='1'?0:-1;
    if(lied)bereichWaehlen(wahlTakt);
    regler();tafel(0);pruefen();return;
  }
  if(params.get('mikro')==='1')$('TonCheck').checked=true;
  if(params.get('training')==='1')trainingOeffnen();
  if(params.get('tag')==='1')$('TagBtn').click();
  else if((params.get('ton')==='1'||params.get('mikro')==='1')&&gruppe!==3)$('TonBtn').click();
}
gruppen.forEach(([name],i)=>{
  const b=document.createElement('button');
  b.textContent=name;b.onclick=()=>aufgabe(i,0);$('Gruppen').append(b);
});
[...$('Takte').children].forEach((b,i)=>b.onclick=()=>{stop();wahlTakt=i-1;regler();tafel(Math.max(0,wahlTakt));empfehlung()});
for(const [id,d] of [['Minus',-4],['Plus',4],['Bpm',0]])$(id).onclick=()=>{
  stop();bpm=d?Math.max(36,Math.min(140,bpm+d)):u.bpm;regler();speichern({bpm});bereit(cursor);
};
function aktualisieren(){
  stop();tafel(P.auswahl(u,wahlTakt)[0]);empfehlung();
}
for(const el of [modus,spur,klick,$('Mix')])el.onchange=()=>{
  if(lied&&modus.value==='antwort'&&$('Mix').value==='ich'){
    if(el===modus)$('Mix').value='beide';
    else modus.value='beispiel';
  }
  aktualisieren();
};
for(const l of lieder)option($('Lied'),l.id,l.titel);
$('ImLied').onclick=()=>{
  aufgabe(gruppe,position,lieder.find(x=>x.id===empfohlen[position]));
  $('Lied').focus({preventScroll:true});
};
$('Lied').onchange=()=>aufgabe(gruppe,position,lieder.find(x=>x.id===$('Lied').value));
$('Uebung').onclick=()=>{aufgabe(gruppe,position,null);$('ImLied').focus({preventScroll:true})};
$('Teil').onchange=()=>{
  const [von,bis]=$('Teil').value.split(':').map(Number);
  wahlTakt=bis?Array.from({length:bis-von},(_,i)=>von+i):von;
  aktualisieren();
};
wahl.onchange=()=>aufgabe(gruppe,Number(wahl.value));
$('Vor').onclick=()=>aufgabe(gruppe,position-1);
$('Nach').onclick=()=>aufgabe(gruppe,position+1);
$('Start').onclick=spielen;
$('Sprechen').hidden=!window.speechSynthesis||!window.SpeechSynthesisUtterance;
$('Sprechen').onclick=sprich;
$('Test').onclick=pruefen;
$('Zurueck').onclick=()=>{testZu();dialog.scrollTop=0;$('Test').focus()};
$('Zu').onclick=()=>dialog.close();
dialog.addEventListener('cancel',e=>{
  if(!$('Messung').hidden){e.preventDefault();$('Zurueck').click()}
  else if(!$('Tag').hidden){e.preventDefault();$('TagZu').click()}
  else if(tonlauf.ziel()){e.preventDefault();$('TonBtn').click();$('TonBtn').focus()}
});
dialog.addEventListener('close',()=>{trainingZu();stop();if(!$('Tag').hidden)tagZu();szene?.dispose();szene=null;if(!$('Messung').hidden)testZu();window.Handbild?.wake?.()});
document.addEventListener('visibilitychange',()=>{if(document.hidden&&dialog.open)stop()});
window.addEventListener('pagehide',()=>{if(dialog.open){stop();if(!$('Messung').hidden)testZu()}});
window.DanielStudien=Object.freeze({oeffnen,fortschritt});
document.addEventListener('DOMContentLoaded',()=>{
  for(const id of ['sdDirekt','sdKurs','sdMehrStart'])document.getElementById(id).onclick=oeffnen;
  const params=new URLSearchParams(location.search);
  if(params.get('studien')==='1')window.addEventListener('load',()=>oeffnen({
    uebung:params.get('uebung'),lied:params.get('lied'),rhythmus:params.get('rhythmus')
  }),{once:true});
});
})();
