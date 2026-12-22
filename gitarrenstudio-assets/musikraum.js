/* Eigene Musik. Bild und Ton laufen im selben Player mit Tonhöhenerhalt.
   Für die Spielhilfe wird nur der gewählte Abschnitt lokal ausgewertet. */
window.Musikraum = (() => {
  'use strict';
  const $ = id => document.getElementById('mr' + id);
  const icon = id => '<svg aria-hidden="true"><use href="#'+id+'"/></svg>';
  const zahl = (n,min,max,sonst=min) => Number.isFinite(n) ? Math.min(max,Math.max(min,n)) : sonst;
  const uhr = t => Math.floor(t/60)+':'+String(Math.floor(t)%60).padStart(2,'0')+','+Math.floor(t*10)%10;
  const saiten = ['','hohe e','H','G','D','A','tiefe E'];
  const position = ([s,f]) => 'Saite '+s+' ('+saiten[s]+') · '+(f?'Bund '+f:'leer');
  const modi = ['griff','melodie','bass','auto'];
  const akkorde = () => [...Akkord.namen,...Akkord.namen.map(n=>n+'m')];
  const html = `
    <input id="mrDatei" type="file" accept=".mp3,.wav,.m4a,.aac,.flac,.ogg,.webm,.mp4,.mov,audio/*,video/webm,video/mp4,video/quicktime" hidden>
    <div id="mrStart">
      <div id="mrLink"></div>
      <button type="button" id="mrWaehlen">${icon('note')}<span>Musik oder Video wählen<small>MP3, WAV, M4A oder ein Clip mit Ton als MP4, MOV oder WebM</small></span>${icon('next')}</button>
      <p>Bis 80 MB und 10 Minuten. Deine Aufnahme bleibt auf diesem Gerät. Bei Videos kannst du die Hand in Zeitlupe beobachten. Die Spielvorschläge kommen aus der Tonspur.</p>
      <button type="button" id="mrDemo">${icon('play')}Mit einem Gitarrenbeispiel testen</button>
    </div>
    <p id="mrLaden" role="status" hidden></p>
    <div id="mrSpiel" hidden>
      <div class="mrZeile"><bdi id="mrName"></bdi><button type="button" id="mrAndere">Wechseln</button></div>
      <div class="mrWelle">
        <div id="mrBild"><canvas id="mrWav" width="1120" height="136"></canvas><i id="mrAusschnitt"></i><i id="mrPos"></i>
          <input id="mrSuche" type="range" min="0" step=".01" value="0" aria-label="Start des Abschnitts verschieben"></div>
        <div class="mrZeile"><span id="mrBereich"></span><span id="mrLaenge"></span></div>
      </div>
      <div class="mrZeile mrNav">
        <button type="button" id="mrZurueck" aria-label="Voriger Abschnitt">${icon('next')}</button>
        <select id="mrTakte" aria-label="Länge des Abschnitts">
          <option value="1">1 Takt</option><option value="2">2 Takte</option><option value="4">4 Takte</option><option value="8">8 Takte</option>
        </select>
        <button type="button" id="mrWeiter" aria-label="Nächster Abschnitt">${icon('next')}</button>
        <button type="button" id="mrLoop" aria-label="Abschnitt wiederholen" aria-pressed="true">${icon('loop')}</button>
        <select id="mrTempo" aria-label="Wiedergabegeschwindigkeit">
          <option value="0.5">50 %</option><option value="0.65">65 %</option><option value="0.8">80 %</option><option value="0.9">90 %</option><option value="1" selected>100 %</option>
        </select>
      </div>
      <div class="mrZeile mrForm" role="group" aria-label="Spielhilfe">
        <button type="button" id="mrAuto" data-mr="auto">Auto</button>
        <button type="button" data-mr="griff">Akkorde</button>
        <button type="button" data-mr="melodie">Melodie</button>
        <button type="button" data-mr="bass">Bass</button>
      </div>
      <button type="button" id="mrVorbild" hidden>
        <span id="mrClipAktion">${icon('play')}<span>Original</span></span>
      </button>
      <div id="mrPult">
        <div class="mrZeile"><strong id="mrTitel"></strong><span id="mrStand"></span></div>
        <div class="mrZeile" id="mrSicht" role="group" aria-label="Ansicht">
          <button type="button" data-sicht="daniel" id="mrZeigDaniel" hidden>Daniel</button>
          <button type="button" data-sicht="tab">Tabs</button><button type="button" data-sicht="hals">Griffbrett</button>
          <button type="button" data-sicht="hand" id="mrZeigHand">3D-Hand</button>
        </div>
        <div id="mrHand" hidden></div>
        <div class="mrZeile" id="mrKamera" role="group" aria-label="Daniels Kamera" hidden>
          <button type="button" data-blick="lehrer">Lehrer</button><button type="button" data-blick="links">Greifhand</button>
          <button type="button" data-blick="rechts">Schlaghand</button><button type="button" data-blick="ich">Ich-Sicht</button>
        </div>
        <div id="mrHals" aria-hidden="true" hidden></div>
        <div id="mrTabZeile"><div class="mrBund mrKopf"><b>Tab</b>${[...'eHGDAE'].map(k=>'<i>'+k+'</i>').join('')}</div>
        <div id="mrTabs" role="group" aria-label="Vorgeschlagene Töne zum Anhören"></div></div>
        <p id="mrAnweisung"></p>
      </div>
      <div class="mrZeile mrTon">
        <button type="button" id="mrOriginal">${icon('play')}Original</button>
        <button type="button" id="mrGitarre">${icon('play')}Gitarre</button>
        <button type="button" id="mrEcho">${icon('play')}Du dran</button>
      </div>
      <div id="mrTraining" hidden></div>
      <p id="mrStandText" role="status"></p>
      <details id="mrRaster">
        <summary id="mrBpmText"></summary>
        <div class="mrZeile mrSchieben">
          <label><input type="number" min="40" max="200" step=".1" inputmode="decimal" id="mrBpm"> BPM</label>
          <button type="button" data-ms="-50">−50 ms</button><button type="button" data-ms="50">+50 ms</button>
        </div>
        <div class="mrZeile mrSchieben">
          <button type="button" id="mrAnfang">Zum Anfang</button>
          <button type="button" id="mrPuls">Zum Puls</button>
          <button type="button" id="mrEins">Hier ist die Eins</button>
        </div>
        <div id="mrKorrektur"><label>Akkord im gewählten Takt <select id="mrGriff"></select></label></div>
        <p>Im Original auf „Hier ist die Eins“ tippen, sobald der Takt beginnt. Der erste Puls und das Tempo sind Schätzungen für einen gleichmässigen 4/4-Takt.</p>
      </details>
      <details><summary>So lernst du die Stelle</summary>
        <ol><li>Mit der Wellenform eine Stelle wählen. Hör zuerst das Original. Stelle für den Anfang einen Takt und 50 % ein.</li>
        <li>„Gitarre“ spielt die vorgeschlagenen Tabs vor. Oben ist die dünnste Saite. Die Zahl zeigt den Bund, 0 heisst leer. Tippe eine Spalte zum Anhören an.</li>
        <li>„Du dran“ spielt einmal vor. Danach spielst du dieselbe Stelle zum Klick. Schalte die Schleife aus, um im Original weiterzuhören.</li></ol>
        <p>„Auto“ verbindet erkannte Einzeltöne, offene Akkorde und Korpusschläge. Die Richtung des Anschlags ist eine Schätzung. Ohne eine klare Richtung übst du abwärts. Daniel folgt den Anschlägen in der Tonspur. Die Griffposition ist ein Vorschlag für Standardstimmung. Bei unklaren Tönen pausiert er. Unter „Tabs“ lassen sich einzelne Stellen vergleichen.</p>
        <p>Bei Gesang mit Band kann die Schätzung danebenliegen. „?“ bedeutet unklar. „Akkorde“ und „Bass“ schlagen höchstens einen Griff pro Takt vor. B bezeichnet das deutsche B, H den Ton darüber.</p>
      </details>
      <button type="button" id="mrFreigeben">Aufnahme schliessen</button>
    </div>
    <div id="mrRegal"></div>`;
  let link, box, file, buffer, player, analyse, eins=0, a=0, bpm=80, rate=1, takte=2, modus='griff', loop=true;
  let akkordDaten=[], noten=[], karten=[], korrektur={}, aktuell=-1, marke=0;
  let quelle=0, lauf=0, animation=0, art='', pos=0, warten, offen=false, demo=false;
  let clipPause=null,training,trainingston=null;
  const mitBild = () => player?.videoWidth > 0;
  const dauer = () => buffer.duration;
  const takt = () => 240/bpm;
  const ende = () => Math.min(dauer(),a+takte*takt());
  const text = (id,s) => { if ($(id).textContent!==s) $(id).textContent=s; };
  const meldung = s => { $('Laden').hidden=!s; text('Laden',s); };
  const status = s => text('StandText',s);
  const schluessel = zeit => Math.round(zeit*1000)+'-'+bpm;
  const merken = () => {
    if (file && !demo) window.Songregal?.merken({a,b:ende(),bpm,rate,modus,loop,takte,korrektur});
  };

  // Den Basston in tiefer Lage und drei benachbarte Saiten für einen
  // möglichst kleinen Dreiklang verwenden. Die Zahlen sind Bundnummern.
  function dreiklang(code) {
    const grund=code%12;
    const toene=[grund,(grund+(code>=12?3:4))%12,(grund+7)%12];
    let griff, minimum=Infinity;
    for(const g of toene) for(const h of toene) for(const e of toene) {
      if(new Set([g,h,e]).size!==3) continue;
      const fret=[(g+5)%12,(h+1)%12,(e+8)%12], fest=fret.filter(Boolean);
      const spannweite=fest.length>1?Math.max(...fest)-Math.min(...fest):0;
      const wert=Math.max(...fret)+spannweite*2+fest.length*.32;
      if(wert<minimum){minimum=wert;griff=fret.map((f,i)=>[3-i,f]);}
    }
    return griff;
  }
  function bass(code) {
    const f=[4,9,2].map(t=>(code+12-t)%12);
    const bund=Math.min(...f);
    return [[6-f.indexOf(bund),bund]];
  }
  function ermitteln() {
    clipDaten=null;
    const b=ende();
    const anzahl=Math.min(takte,Math.ceil((b-a)/takt()-1e-6));
    akkordDaten=Akkord.analyse(buffer,a,bpm,anzahl).map(({chord,bass},i)=>({
      time:a+i*takt(), end:Math.min(b,a+(i+1)*takt()), bass, code:chord?chord.root+(chord.minor?12:0):null
    }));
    noten=null;
  }
  function melodie() {
    if(noten) return noten;
    noten=[];
    // Die Fenster überlappen, damit der Ton am Übergang erhalten bleibt.
    const b=ende();
    for(let t=a;t<b-.02;t+=7.5){
      const links=Math.max(a,t-.23),rechts=Math.min(b,t+7.73);
      for(const n of MelodieOhr.analyse(buffer,links,rechts)){
        const vor=noten.at(-1);
        if(n.time<t-.001 && n.end>t && vor?.midi===n.midi && vor.end>=t-.04)
          vor.end=Math.max(vor.end,n.end);
        if(n.time<t-.001 || n.time>=t+7.5) continue;
        if(vor && vor.midi===n.midi && n.time<vor.end && t>a && n.time<t+.04) vor.end=n.end;
        else noten.push(n);
      }
    }
    return noten;
  }
  const alsTon=n=>({...n,griff:[[n.string,n.fret]],titel:n.name});
  const alsGriff=k=>[...k.tab].flatMap((b,i)=>b==='x'?[]:[[6-i,+b]]);
  // Ein Anschlag kann zwischen zwei Rasterpunkten liegen. Die kurze
  // Hüllkurve verfeinert den Einsatz und trennt Ausklingen von Pausen.
  let clipDaten=null;
  function clipAnalyse(){
    if(clipDaten)return clipDaten;
    const hz=buffer.sampleRate,b=ende(),von=Math.round(a*hz),bis=Math.round(b*hz);
    const l=buffer.getChannelData(0),r=buffer.numberOfChannels>1?buffer.getChannelData(1):null;
    const mono=new Float32Array(bis-von), sprung=Math.round(hz*.005);
    const pegel=new Float32Array(Math.ceil(mono.length/sprung));
    for(let i=0;i<mono.length;i++){
      const v=mono[i]=r?(l[von+i]+r[von+i])*.5:l[von+i];
      pegel[Math.floor(i/sprung)]+=v*v;
    }
    const frame=t=>Math.max(0,Math.round((t-a)*hz/sprung));
    const zeit=i=>a+i*sprung/hz;
    const schlaege=SongPuls.anschlaege(buffer,a,b).map(t=>{
      let i=frame(t);
      const grenze=.012*Math.max(...pegel.subarray(i,i+5));
      // Bei ganz ausklingender Saite erst nach einer echten Lücke vorziehen.
      for(let j=i-1;j>=Math.max(0,i-8);j--)if(pegel[j]<grenze)return zeit(j+1);
      return t;
    });
    function ausklang(time,end){
      const i=frame(time), min=Math.max(sprung*1e-7,.00035*Math.max(...pegel.subarray(i,i+20)));
      let leise=0;
      for(let j=i;j<Math.min(pegel.length,frame(end));j++){
        leise=pegel[j]<min?leise+1:0;
        if(leise===14)return zeit(j+1-leise);
      }
      return end;
    }
    const solo=melodie().map(n=>{
      const t=schlaege.find(s=>Math.abs(s-n.time)<.062 && s<n.end-.025)??n.time;
      return alsTon({...n,time:t,end:ausklang(t,n.end)});
    });
    const griffe=[],schlagfolge=[];
    for(const [i,t] of schlaege.entries()){
      const stop=schlaege[i+1]??b;
      const fenster=mono.subarray(Math.round((t-a)*hz),Math.round((Math.min(stop,t+.375)-a)*hz));
      const vorschlag=MitspielOhr.schlag(fenster,hz);
      if(vorschlag){
        schlagfolge.push({time:t,end:Math.min(t+.4,stop),titel:vorschlag.name,griff:[],holz:vorschlag});
        continue;
      }
      if(fenster.length<hz*.25)continue;
      const k=window.VorbildOhr?.erkennen(fenster,hz);
      if(!k)continue;
      const end=ausklang(t,stop);
      if(k.art==='griff'){
        griffe.push({time:t,end,titel:k.name,griff:alsGriff(k),offen:{...k,...Anschlag.analyse(fenster,hz,k)}});
      }else if(k.art==='ton'&&!solo.some(n=>n.time<t+.16&&n.end>t+.02)){
        solo.push(alsTon({time:t,end,name:k.name,midi:k.midi,string:k.saite,fret:k.bund}));
      }
    }
    // Ein stabiler Griff hat Vorrang vor einem einzelnen, lauten Oberton.
    const gruppe=[...griffe,...schlagfolge];
    const einzeln=solo.filter(n=>n.end>n.time+.025&&!gruppe.some(g=>n.time>=g.time-.055&&n.time<g.end-.025));
    for(const n of einzeln){
      const von=Math.round((n.time-a)*hz);
      n.pegel=Anschlag.analyse(mono.subarray(von,von+Math.round(.2*hz)),hz,{art:'ton'}).pegel;
    }
    const alle=[...einzeln,...gruppe].sort((x,y)=>x.time-y.time);
    for(let i=1;i<alle.length;i++)alle[i-1].end=Math.min(alle[i-1].end,alle[i].time);
    return clipDaten={alle,griffe,schlaege,solo:solo.sort((x,y)=>x.time-y.time)};
  }
  function muster() {
    if(modus==='auto')return clipAnalyse().alle;
    if(modus==='melodie') return mitBild()?clipAnalyse().solo:melodie().map(alsTon);
    return akkordDaten.map(n=>{
      const code=korrektur[schluessel(n.time)] ?? n.code;
      const grund=modus==='bass';
      const ton=grund?n.bass:code;
      if(ton==null || ton<0) return {...n,griff:[],titel:'?'};
      if(!grund){
        const name=akkorde()[ton],tab=window.AkkordOhr?.griffe[name];
        if(tab){
          const offen={art:'griff',name,tab};
          return {...n,titel:name,griff:alsGriff(offen),offen};
        }
      }
      return {...n,griff:grund?bass(ton):dreiklang(ton),titel:akkorde()[ton]};
    });
  }
  function wellenform() {
    const c=$('Wav'), g=c.getContext('2d'), daten=buffer.getChannelData(0);
    const peaks=[];
    for(let i=0;i<280;i++){
      const von=Math.floor(i*daten.length/280), bis=Math.floor((i+1)*daten.length/280);
      let max=0;
      for(let j=von;j<bis;j++) max=Math.max(max,Math.abs(daten[j]));
      peaks.push(max);
    }
    const hoch=Math.max(.002,...peaks);
    g.clearRect(0,0,c.width,c.height);
    g.fillStyle='#74b5ad';
    peaks.forEach((v,i)=>{
      const h=2+Math.sqrt(v/hoch)*58;
      g.fillRect(i*4,68-h,2.8,2*h);
    });
  }
  function bereich() {
    $('Ausschnitt').style.left=(100*a/dauer())+'%';
    $('Ausschnitt').style.width=(100*(ende()-a)/dauer())+'%';
    text('Bereich',uhr(a)+' – '+uhr(ende()));
    text('Laenge',uhr(dauer()));
    if(Math.abs($('Suche').valueAsNumber-a)>.005)$('Suche').value=a;
    $('Suche').setAttribute('aria-valuetext',uhr(a));
    $('Zurueck').disabled=a<.001;
    $('Weiter').disabled=ende()>=dauer()-.001;
    $('Takte').value=takte;
    $('Tempo').value=rate;
    $('Bpm').value=bpm;
    $('Puls').disabled=!analyse;
    const quelle=demo?'Beispiel':analyse&&analyse.bpm===bpm?'geschätzt':!analyse&&bpm===80?'Startwert':'eingestellt';
    text('BpmText',String(bpm).replace('.',',')+' BPM · '+quelle+' · Anpassen');
    $('Loop').setAttribute('aria-pressed',loop);
    for(const b of box.querySelectorAll('[data-mr]')) b.setAttribute('aria-pressed',b.dataset.mr===modus);
  }
  // Dieselben Saiten und Bünde für die Tabelle, das Griffbrett und den Ton.
  // Die 3D-Hand darf nur exakt vorhandene Griffpositionen vormachen.
  let ansicht='tab', hand=null, spur='', beginn=null;
  let daniel=null,blick='lehrer',bewegungen=null,ohne3D=false;
  function spielton(n){
    const [saite,bund]=n.griff[0]||[];
    return n.offen||n.holz||(n.griff.length===1?{art:'ton',saite,bund,name:n.titel,pegel:n.pegel}:null);
  }
  function spielbar(k){return !!(k.griff.length||k.holz)}
  function anschlag(k,zeit,bis,tempo=1){
    return k.ton?Spieltechnik.klang(k.ton,zeit,bis,tempo):{griff:k.griff,zeit,bis,tempo};
  }
  function einsaetze(){
    const {griffe,schlaege}=clipAnalyse();
    return karten.flatMap(n=>{
      const k=n.ton;
      if(modus==='auto'||modus==='melodie'||(art&&art!=='Original'))return [{...n,k}];
      const imTakt=t=>t>=n.time&&t<n.end;
      if(modus==='griff'&&korrektur[schluessel(n.time)]==null){
        // Bei einem Taktvorschlag nur vorgefundene, passende Griffe spielen.
        return griffe.filter(g=>imTakt(g.time)&&g.titel===n.titel).map(g=>({...g,k:g.offen}));
      }
      const time=schlaege.find(imTakt);
      return k&&time!=null?[{...n,time,k}]:[];
    });
  }
  function zurTabelle(){
    ohne3D=true;
    $('ZeigDaniel').hidden=true;
    umschalten('tab');
    status('3D ist hier nicht verfügbar. Das Original und die Tabs bleiben spielbar.');
  }
  // Derselbe Zeitpunkt steuert das Video, den Griffwechsel und den Anschlag.
  // Die Originalspur bleibt die einzige Tonquelle während des Vergleichs.
  function mitspielen(t){
    if(!daniel)return;
    if(trainingston){
      const [k,zeit,jetzt,o]=trainingston;
      try{daniel.zeige(k,zeit,jetzt,{...o,blick})}catch(_){zurTabelle()}
      return;
    }
    bewegungen??=einsaetze();
    const neu=bewegungen.findIndex(n=>n.time>t);
    const i=neu===-1?bewegungen.length-1:neu-1;
    const n=bewegungen[i],danach=bewegungen[i+1],vorher=bewegungen[i-1];
    // Bei kurzen Absetzpausen die Finger bis zum Umgreifen liegen lassen.
    const k=n&&(n.end>t||danach?.time-n.end<=.18)?n.k:null;
    try{
      const spielt=daniel.zeige(k,n?.time??a,t,{
        halten:!k?n?.k:null,vorher:vorher?.k??null,danach:danach?.k??null,wechsel:danach?.time??Infinity,blick
      });
      if(k){
        text('Titel',n.titel+' · '+(i+1)+' / '+bewegungen.length);
        text('Anweisung',Spieltechnik.anweisung(k)+(spielt===false?' · Nur als Tab':''));
      }else{
        text('Titel',danach?'Als Nächstes · '+danach.titel:'Kein sicherer Einsatz');
        text('Anweisung',danach?hilfe(danach):'Hier bleibt Daniel in Ruhe.');
      }
    }catch(_){zurTabelle()}
  }
  function ablegen(){
    if(daniel){daniel.schliessen();daniel=null}
    if(hand){
      document.getElementById('nah').removeEventListener('webglcontextlost',ersatz);
      hand.release();hand=null;
    }
  }
  function ersatz(){umschalten('hals');}
  function hals(k) {
    if(!k)return;
    const griff=k.griff;
    const von=Math.max(1,...griff.map(([,f])=>f-4));
    let html='<div><i>Bund</i><i>0</i>';
    for(let f=von;f<von+5;f++)html+='<i>'+f+'</i>';
    html+='</div>';
    for(let s=1;s<=6;s++){
      const wert=griff.find(n=>n[0]===s)?.[1];
      html+='<div'+(wert!=null?' class="mrHier"':'')+'><i>'+s+' · '+('eHGDAE'[s-1])+'</i>';
      for(const f of [0,von,von+1,von+2,von+3,von+4])
        html+='<i>'+(wert===f?'<b>'+f+'</b>':'')+'</i>';
      html+='</div>';
    }
    $('Hals').innerHTML=html;
  }
  function bewegung() {
    if(!hand||!spur)return;
    Handbild.stop(true);
    if(beginn==null||!['Original','Gitarre','Echo'].includes(art)) {
      Handbild.reset(spur[Math.max(0,aktuell)],bpm,8);
      return;
    }
    const sek=(ende()-a)/rate;
    const uhr={start:beginn,interval:sek/spur.length,steps:8,zeiten:karten.map(k=>(k.time-a)/rate)};
    if(art==='Original')uhr.now=()=>player?(player.currentTime-a)/rate:0;
    Handbild.reset(spur,bpm*rate,8,true);
    Handbild.run(spur,bpm*rate,uhr,1);
  }
  function umschalten(was) {
    if(was==='hand'&&(!spur||!window.Nah||!window.Handbild))was='hals';
    if(was==='daniel'&&$('ZeigDaniel').hidden)was='tab';
    if((daniel&&was!=='daniel')||(hand&&was!=='hand'))ablegen();
    ansicht=was;
    $('Hand').hidden=was!=='hand'&&was!=='daniel';
    $('Kamera').hidden=was!=='daniel';
    $('Hals').hidden=was!=='hals';
    $('TabZeile').hidden=was!=='tab'||!karten.length;
    if(was==='daniel'){
      try{daniel??=window.MitspielHand.oeffnen($('Hand'))}catch(_){}
      if(!daniel)return zurTabelle();
      for(const b of $('Kamera').children)b.setAttribute('aria-pressed',b.dataset.blick===blick);
    }else{
      text('Titel',kartentitel(aktuell));
      text('Anweisung',hilfe(karten[aktuell]));
    }
    if(was==='hand'){
      if(!hand){
        hand=Handbild.dock($('Hand'));
        document.getElementById('nah').addEventListener('webglcontextlost',ersatz);
        if(!hand.camera('links'))return ersatz();
      }
      bewegung();
    }else if(was==='hals')hals(karten[aktuell]);
    for(const b of $('Sicht').children)b.setAttribute('aria-pressed',b.dataset.sicht===was);
    mitspielen(art==='Original'?player.currentTime:pos);
  }
  function ansichten(){
    const folge=karten.map(k=>window.SAITE.findIndex(n=>n.string===k.string&&n.fret===k.fret));
    spur=modus==='melodie' && folge.every(n=>n>=0)?folge.join(''):'';
    const mitspieler=!!window.MitspielHand&&!ohne3D;
    $('ZeigDaniel').hidden=!mitspieler;
    $('ZeigHand').hidden=!spur||(mitspieler&&mitBild());
    $('Sicht').hidden=!karten.length&&!mitspieler;
    if(!karten.length&&ansicht!=='daniel')ansicht='tab';
    umschalten(ansicht);
  }

  function hilfe(k){
    if(!k&&modus==='auto')return 'Keine sicheren Töne. Versuche eine andere Stelle.';
    if(k?.holz)return Spieltechnik.anweisung(k.holz);
    if(k?.offen)return AkkordOhr.name(k.titel)+' · Bünde '+[...k.offen.tab].join(' ');
    if(!k?.griff.length)return modus==='griff'?'Takt unklar. Probiere Melodie oder wähle unten einen Akkord.':
      modus==='bass'?'Kein sicherer Bass. Probiere Akkorde oder eine andere Stelle.':'Keine klare Einzelmelodie. Versuche Akkorde oder wähle ein Solo.';
    if(k.griff.length===1)return position(k.griff[0]);
    return 'Zusammen zupfen · '+k.griff.map(([s,f])=>saiten[s]+' '+(f||'leer')).join(' · ');
  }
  function kartentitel(i){
    const k=karten[i];
    const art=modus==='auto'?'Einsatz ':modus==='melodie'?'Ton ':'Takt ';
    return k?(k.titel==='?'?'Unklar':k.titel)+'  ·  '+art+(i+1)+' / '+karten.length:'Keine sicheren Töne';
  }
  function waehle(i) {
    if(i===aktuell)return;
    const tabs=$('Tabs');
    if(aktuell>=0)tabs.children[aktuell]?.removeAttribute('aria-current');
    aktuell=i;
    const k=karten[i], el=tabs.children[i];
    // Zum Gitarrenbeispiel und beim Nachspielen das Standbild des Tons zeigen.
    if(k && mitBild() && (art==='Gitarre'||art==='Echo')) player.currentTime=k.time;
    text('Anweisung',hilfe(k));
    if(ansicht==='hals')hals(k);
    text('Titel',kartentitel(i));
    $('Korrektur').hidden=modus!=='griff'||!k;
    if(!k||!el)return;
    if(modus==='griff')$('Griff').value=korrektur[schluessel(k.time)]??'auto';
    el.setAttribute('aria-current','true');
    if(el.offsetLeft<tabs.scrollLeft || el.offsetLeft+el.offsetWidth>tabs.scrollLeft+tabs.clientWidth)
      tabs.scrollLeft=el.offsetLeft-tabs.clientWidth*.35;
  }
  function spielzeit(t) {
    pos=t;
    if(!art && mitBild()) player.currentTime=t;
    $('Pos').style.left=100*t/dauer()+'%';
    const sek=Math.floor(t*10);
    if(sek!==marke){text('Stand',uhr(t));marke=sek;}
    let i=karten.length-1;
    while(i>0&&karten[i].time>t+.006)i--;
    waehle(i);
    mitspielen(t);
  }
  function tafel(index=0) {
    const tabs=$('Tabs');
    training?.zu();trainingston=null;
    karten=muster().map(n=>({...n,ton:spielton(n)}));
    const folge=karten.map(n=>({zeit:n.time,k:n.ton}));
    Spieltechnik.planen(folge);
    training?.setzen(folge.filter(n=>n.k));
    bewegungen=null;
    tabs.replaceChildren();
    tabs.scrollLeft=0;
    for(const [i,k] of karten.entries()){
      const b=document.createElement('button');
      b.type='button';b.className='mrBund';b.dataset.note=i;
      const titel=document.createElement('b');
      titel.textContent=k.holz?.code||(k.ton?.auf!=null&&k.offen?(k.ton.auf?'↑':'↓'):'')+k.titel;b.append(titel);
      b.setAttribute('aria-label',k.titel+', '+hilfe(k));
      for(let s=1;s<=6;s++) {
        const n=k.griff.find(t=>t[0]===s);
        const z=document.createElement('i');
        if(n){ const bund=document.createElement('strong');bund.textContent=n[1];z.append(bund); }
        b.append(z);
      }
      tabs.append(b);
    }
    const vorhanden=karten.some(spielbar);
    $('Gitarre').disabled=$('Echo').disabled=!vorhanden;
    const unklar=karten.some(k=>!spielbar(k));
    status(!vorhanden?'Hör das Original oder ändere die Spielhilfe.':unklar?'„?“ bleibt beim Vorspielen stumm.':'Vorschlag · Tippe eine Spalte zum Anhören an.');
    aktuell=-2; marke=-1;
    spielzeit(art==='Original'?player.currentTime:index?karten[index].time:a);
    ansichten();
    bereich();merken();
  }
  function abschnitt(start,automatisch=false) {
    stopp();
    a=zahl(start,0,Math.max(0,dauer()-.1));
    ermitteln();
    if(automatisch&&!mitBild()&&modus==='auto'&&!clipAnalyse().alle.length)modus='griff';
    if(automatisch && modus==='griff' && !mitBild() && !akkordDaten.some(k=>k.code!=null)){
      if(melodie().length)modus='melodie';
      else if(akkordDaten.some(k=>k.bass!=null))modus='bass';
    }
    if(demo && takte<=2)modus=a<6?'melodie':'griff';
    tafel();
  }
  function knoepfe(){
    for(const id of ['Original','Gitarre','Echo']){
      const b=$(id), an=art===id;
      b.setAttribute('aria-pressed',an);
      b.querySelector('use').setAttribute('href',an?'#stop':'#play');
    }
    $('Eins').disabled=art!=='Original';
    if(mitBild()){
      const an=art==='Original';
      const titel=an?'Pause':clipPause!=null?'Weiter':art?'Standbild · Original starten':'Original';
      $('Vorbild').setAttribute('aria-label',an?'Video pausieren':clipPause!=null?'Video fortsetzen':'Video mit Originalton abspielen');
      $('ClipAktion').querySelector('use').setAttribute('href',an?'#stop':'#play');
      $('ClipAktion').querySelector('span').textContent=titel;
    }
  }
  function stopp(){
    training?.zu();trainingston=null;
    lauf++; cancelAnimationFrame(animation);clearTimeout(warten);
    if(player)player.pause();
    if(art)Sound.stop();
    if(hand)Handbild.stop(true);
    beginn=clipPause=null;
    art='';
    if(box){knoepfe();status('');}
  }
  function unterbrechen(){
    if(!file)return;
    if((mitBild()||daniel) && art==='Original' && player.currentTime>=a && player.currentTime<ende()){
      const t=player.currentTime;
      stopp();spielzeit(t);clipPause=t;knoepfe();
      status(mitBild()?'Video pausiert · Tippe ins Bild zum Weiterspielen.':'Pausiert · Mit „Original“ geht es weiter.');
      return;
    }
    stopp();status('Gestoppt · Starte den Abschnitt erneut.');
  }
  async function solo(i) {
    stopp();
    const k=karten[i];
    bewegungen=null;
    spielzeit(k.time);
    if(k.ton){
      const folge=karten.filter(n=>n.ton).map(n=>({zeit:n.time,k:n.ton}));
      training?.setzen(folge,folge.findIndex(n=>n.k===k.ton));
    }
    if(!spielbar(k)){status('Kein sicherer Ton an dieser Stelle.');return;}
    art='Ton';
    knoepfe();
    const nummer=lauf;
    try{
      const start=await Sound.vorspiel([anschlag(k,0,1.15)]);
      if(start==null||nummer!==lauf)return;
      status(hilfe(k));
      function anschlagen(){
        if(!daniel||!k.ton||nummer!==lauf||training?.offen)return;
        const t=Sound.audible()-start;
        daniel.zeige(k.ton,0,t,{blick,vorher:k.ton});
        if(t<.85)animation=requestAnimationFrame(anschlagen);
      }
      anschlagen();
    }catch(_){if(nummer===lauf){stopp();status('Tippe noch einmal auf den Ton.');}}
  }
  async function starten(id) {
    if(!file)return;
    if(art===id)return unterbrechen();
    const von=id==='Original' && clipPause!=null ? clipPause : a;
    stopp(); art=id;bewegungen=null;knoepfe();
    const nummer=lauf;
    const b=ende(), laenge=(b-a)/rate;
    let start;
    spielzeit(von);
    try {
      if(id==='Original'){
        player.currentTime=von;
        player.preservesPitch=true;
        player.playbackRate=rate;
        await player.play();
      }else{
        if(mitBild() && karten.length)player.currentTime=karten[0].time;
        const folge=karten.filter(spielbar).map(k=>anschlag(k,(k.time-a)/rate,(Math.min(b,k.end)-a)/rate,rate));
        const klicks=[];
        if(id==='Echo') for(let j=0;j*60/bpm<b-a-.015;j++)klicks.push(laenge+j*60/bpm/rate);
        start=await Sound.vorspiel(folge,klicks);
        if(start===null) {if(nummer===lauf)unterbrechen();return;}
      }
      if(nummer!==lauf)return;
      beginn=id==='Original'?0:start;bewegung();
      status(id==='Original'?'Original · '+Math.round(rate*100)+' %':id==='Echo'?'Erst zuhören, dann zum Klick nachspielen.':'Gitarrenvorschlag · '+Math.round(rate*100)+' %');
      function bild() {
        if(nummer!==lauf)return;
        const sek=id==='Original'?(player.currentTime-a)/rate:Math.max(0,Sound.audible()-start);
        if(id==='Original'&&!loop&&sek>=laenge&&b<dauer()-.025&&!player.ended){
          // Der Originalton läuft ohne neuen Start in den nächsten Abschnitt.
          return folgeOriginal(nummer);
        }
        if(sek>=laenge*(id==='Echo'?2:1)-.002 || (id==='Original'&&player.ended)){
          stopp();
          if(loop)starten(id);
          else{spielzeit(a);status('Fertig · Wiederholen oder den nächsten Abschnitt wählen.');}
          return;
        }
        const dran=id==='Echo'&&sek>=laenge;
        if(dran)text('StandText','Jetzt du · Spiele zum Klick.');
        spielzeit(a+Math.max(0,sek-(dran?laenge:0))*rate);
        animation=requestAnimationFrame(bild);
      }
      bild();
    }catch(_){
      if(nummer===lauf){stopp();status(mitBild()?'Der Browser kann den Clip nicht abspielen. Versuche ein anderes Video oder eine Audiodatei.':'Wiedergabe fehlgeschlagen. Probiere MP3 oder WAV.');}
    }
  }
  function folgeOriginal(nummer){
    if(nummer!==lauf)return;
    if(player.ended||player.currentTime>=dauer()-.01){
      stopp();status('Song zu Ende.');return;
    }
    if(player.currentTime>=ende()-.001){
      if(loop){stopp();starten('Original');return;}
      if(ende()<dauer()-.01){
        a=ende();ermitteln();if(demo&&a>=6)modus='griff';tafel();
        status('Original · Weiter zum nächsten Abschnitt');
      }
    }
    spielzeit(player.currentTime);
    animation=requestAnimationFrame(()=>folgeOriginal(nummer));
  }

  function frei(p) {
    if(!p)return;
    p.pause();
    if(p.parentNode===$('Vorbild')){
      p.remove();$('Vorbild').hidden=true;
    }
    URL.revokeObjectURL(p.src);
    p.removeAttribute('src');p.load();
  }
  let kandidat;
  function abbrechen(){
    link?.abbrechen();
    ++quelle;
    if(kandidat){kandidat.abbruch();kandidat=null;}
    meldung('');
  }
  function weg(){
    abbrechen();stopp();ablegen();ansicht='tab';frei(player);
    file=player=buffer=clipDaten=bewegungen=null;noten=[];karten=[];akkordDaten=[];
    $('Spiel').hidden=true;$('Start').hidden=false;
    $('Tabs').replaceChildren();text('Name','');
    window.Songregal?.zeigen(null);
  }
  function pruefen(p) {
    return new Promise((ok,nein)=>{
      const fertig=fn=>{clearTimeout(timer);p.onloadedmetadata=p.onerror=null;fn();};
      const timer=setTimeout(()=>fertig(nein),20000);
      p.onloadedmetadata=()=>fertig(ok);p.onerror=()=>fertig(nein);
      kandidat={abbruch:()=>fertig(nein)};
      p.load();
    });
  }
  async function laden(f,punkt,key,beispiel=false) {
    if(!offen||!f)return;
    abbrechen();stopp();
    const id=quelle;
    if(!f.size||f.size>80000000){meldung('Wähle eine Aufnahme zwischen 1 Byte und 80 MB.');return;}
    const clip=f.type.startsWith('video/') || !f.type.startsWith('audio/') && /\.(mp4|mov|webm)$/i.test(f.name);
    meldung('Ich suche den Puls und die ersten Töne …');
    let p;
    try{
      p=clip?document.createElement('video'):new Audio();
      if(clip)p.playsInline=true;
      p.preload='metadata';p.src=URL.createObjectURL(f);
      await pruefen(p);
      if(id!==quelle)return;
      kandidat=null;
      // WebM-Aufnahmen haben teils erst nach dem Dekodieren eine Dauer.
      if(Number.isFinite(p.duration)&&(p.duration>600.05||p.duration<.3))throw new RangeError();
      const AudioOffline=window.OfflineAudioContext||window.webkitOfflineAudioContext;
      const ctx=new AudioOffline(1,1,16000);
      const bytes=await f.arrayBuffer();
      if(id!==quelle)return;
      const ton=await ctx.decodeAudioData(bytes);
      if(id!==quelle)return;
      if(!Number.isFinite(ton.duration)||ton.duration>600.05||ton.duration<.3)throw new RangeError();
      const puls=beispiel?{bpm:80,offset:0}:SongPuls.analyse(ton);
      if(id!==quelle)return;
      stopp();ablegen();ansicht='tab';frei(player);
      player=p;p=null; buffer=ton;file=f;analyse=puls;demo=beispiel;
      ohne3D=false;blick='lehrer';
      if(!demo)ansicht='daniel';
      if(mitBild()){
        player.id='mrVideo';
        player.preload='auto';
        $('Vorbild').prepend(player);$('Vorbild').hidden=false;
      }
      bpm=zahl(punkt?.bpm,40,200,puls?.bpm||80);
      eins=puls?Math.max(0,puls.offset%(240/bpm)):0;
      if(eins>takt()-.06)eins=0;
      a=zahl(punkt?.a,0,Math.max(0,dauer()-.1),0);
      rate=[.5,.65,.8,.9,1].includes(punkt?.rate)?punkt.rate:1;
      const kurz=!demo&&dauer()<=12.05;
      takte=[1,2,4,8].includes(punkt?.takte)?punkt.takte:kurz?([2,4,8].find(z=>takt()*z>=dauer()-.01)||8):2;
      modus=modi.includes(punkt?.modus)?punkt.modus:demo?'griff':'auto';
      loop=punkt?.loop!==false;
      korrektur={};
      for(const [k,v] of Object.entries(punkt?.korrektur||{})){
        if(/^\d{1,7}-\d{2,3}(\.\d+)?$/.test(k)&&Number.isInteger(v)&&v>=-1&&v<24)korrektur[k]=v;
      }
      text('Name',f.name);
      $('Start').hidden=true;$('Spiel').hidden=false;
      $('Suche').max=Math.max(.1,dauer()-.1);
      $('Raster').open=false;
      $('Spiel').querySelectorAll('details').forEach(d=>d.open=false);
      window.Songregal?.zeigen(demo?null:f,key);
      wellenform();abschnitt(a,!punkt);meldung('');
      if(daniel)status(mitBild()?'Tippe ins Video. Daniel folgt dem Originalton.':
        karten.some(spielbar)?'Mit „Original“ spielt Daniel zum Ton deiner Datei.':'Keine sicheren Töne. Versuche eine andere Stelle.');
      else if(mitBild()&&!ohne3D)status('Tippe ins Bild für das Original. Die Tonspur liefert die Spielvorschläge.');
      else if(clip&&!mitBild())status('Hier lässt sich nur der Ton abspielen.');
      if(demo)status('Takte 1–2 · Hör erst zu. Dann spiel die Melodie nach.');
      $('Name').closest('dialog').scrollTop=0;
    }catch(e){
      if(id!==quelle)return;
      kandidat=null;
      if(player?.src&&file===f&&!p)weg();
      meldung(e instanceof RangeError?'Wähle einen Ausschnitt zwischen 0,3 Sekunden und 10 Minuten.':
        clip?'Bild oder Tonspur nicht lesbar. Wähle einen Clip mit Ton, den dein Browser unterstützt, oder eine MP3- oder WAV-Datei.':
        'Die Datei lässt sich hier nicht lesen. Probiere eine MP3- oder WAV-Datei.');
    }finally{frei(p);}
  }
  function genau(start) {
    if(!buffer)return;
    abschnitt(start);
  }
  function einrichten(){
    box.innerHTML=html;
    training=Wechseltraining.neu($('Training'),{
      vorher(){
        stopp();bewegungen=null;
        if(!$('ZeigDaniel').hidden&&ansicht!=='daniel')umschalten('daniel');
      },
      wechsel(n){
        const i=karten.findIndex(k=>k.ton===n.k);
        if(i!==-1)spielzeit(n.zeit);
        text('Titel',n.k.name);
        text('Anweisung',Spieltechnik.anweisung(n.k));
      },
      zeichnen(k,zeit,jetzt,o){
        trainingston=[k,zeit,jetzt,o];
        mitspielen(pos);
      },
      beendet(){trainingston=null;mitspielen(pos)}
    });
    if(window.ResizeObserver)new ResizeObserver(()=>{
      if(daniel&&offen&&art!=='Original')mitspielen(pos);
    }).observe($('Hand'));
    window.Songregal?.init($('Regal'),{oeffnen:laden});
    link=window.Songlink?.init($('Link'),{vorher:()=>{abbrechen();stopp()},laden});
    $('Waehlen').onclick=()=>{abbrechen();$('Datei').click()};
    $('Andere').onclick=()=>{merken();weg()};
    $('Datei').onchange=e=>{
      const f=e.target.files[0];
      e.target.value='';
      if(f)laden(f);
    };
    $('Demo').onclick=async()=>{
      abbrechen();const id=quelle;
      try{
        meldung('Beispiel wird geladen …');
        const r=await fetch('gitarrenstudio-assets/saitenprobe.mp3?v=1');
        if(!r.ok)throw Error();
        const blob=await r.blob();
        if(id===quelle)await laden(new File([blob],'Saitenprobe.mp3',{type:'audio/mpeg'}),null,null,true);
      }catch(_){if(id===quelle)meldung('Beispiel nicht verfügbar. Wähle eine Aufnahme von deinem Gerät.');}
    };
    $('Freigeben').onclick=weg;
    $('Vorbild').onclick=()=>starten('Original');
    for(const b of $('Kamera').children)b.onclick=()=>{
      blick=b.dataset.blick;
      umschalten('daniel');
    };
    for(const b of $('Sicht').children)b.onclick=()=>umschalten(b.dataset.sicht);
    for(const id of ['Gitarre','Original','Echo'])$(id).onclick=()=>starten(id);
    $('Suche').oninput=()=>{
      stopp();a=zahl($('Suche').valueAsNumber,0,dauer()-.1);bereich();
      if(mitBild())player.currentTime=a;
      // Beim Ziehen nur die Grenzen malen. Erst danach die Tonanalyse starten.
      warten=setTimeout(()=>abschnitt(a),145);
    };
    $('Suche').onchange=()=>abschnitt(Number($('Suche').value));
    $('Takte').onchange=()=>{takte=Number($('Takte').value);abschnitt(a);};
    $('Tempo').onchange=()=>{
      const vor=art;
      const von=(mitBild()||daniel) && vor==='Original'?player.currentTime:clipPause;
      stopp();rate=Number($('Tempo').value);merken();
      if(von!=null&&von>=a&&von<ende()){clipPause=von;knoepfe()}
      if(['Gitarre','Original','Echo'].includes(vor))starten(vor);
    };
    $('Loop').onclick=()=>{
      loop=!loop;bereich();merken();
      status(loop?'Der Abschnitt wiederholt sich.':'Ein Durchlauf · Das Original spielt bis zum Ende.');
    };
    $('Zurueck').onclick=()=>genau(a-takte*takt());
    $('Weiter').onclick=()=>genau(ende());
    $('Anfang').onclick=()=>genau(0);
    $('Puls').onclick=()=>genau(eins);
    $('Eins').onclick=()=>{if(art==='Original')genau(player.currentTime);};
    $('Bpm').onchange=()=>{
      bpm=Math.round(10*zahl($('Bpm').valueAsNumber,40,200,bpm))/10;
      abschnitt(a);
    };
    for(const b of box.querySelectorAll('[data-ms]'))b.onclick=()=>genau(a+Number(b.dataset.ms)/1000);
    for(const b of box.querySelectorAll('[data-mr]'))b.onclick=()=>{
      const laeuft=art==='Original'&&(daniel||mitBild());
      if(!laeuft)stopp();
      modus=b.dataset.mr;tafel();
      if(laeuft)status('Original · '+Math.round(rate*100)+' %');
    };
    $('Griff').replaceChildren(new Option('Automatisch','auto'),new Option('Pause','-1'),
      ...akkorde().map((n,i)=>new Option(n,i)));
    $('Griff').onchange=()=>{
      stopp();
      const key=schluessel(karten[aktuell].time), wert=$('Griff').value;
      if(wert==='auto')delete korrektur[key];
      else korrektur[key]=Number(wert);
      tafel(aktuell);
      if(karten[aktuell].griff.length)solo(aktuell);
    };
    $('Tabs').onclick=e=>{
      const b=e.target.closest('button[data-note]');
      if(b)solo(Number(b.dataset.note));
    };
    document.addEventListener('visibilitychange',()=>{
      if(document.hidden&&offen&&training.offen)stopp();
      if(document.hidden&&offen&&art)unterbrechen();
    });
  }
  function zeigen(ort,probe=false) {
    if(!box){box=ort;einrichten();}
    offen=true;
    window.Songregal?.liste();
    if(file)tafel();
    else if(probe)$('Demo').click();
  }
  function verlassen(){
    if(!offen)return;
    offen=false;abbrechen();stopp();ablegen();merken();
  }
  return Object.freeze({zeigen,verlassen,stopp});
})();
