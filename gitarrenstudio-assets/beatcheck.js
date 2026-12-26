/* Lokaler Timingcheck. Klassisches Script, ebenfalls als AudioWorklet nutzbar.
 * Beatcheck.open(container, {pattern, bpm, steps, title, click, onGrade}) zeigt die Übung.
 * Bei Stücken nummeriert firstBar ab dem gewählten Takt. onStep erhält den
 * lokalen Rasterindex ab 0 und beim Beenden der Messung -1. Mit anzeige
 * {felder, takte} stehen eigene Zeichen in den Feldern und Namen am Takt.
 * onStart meldet einen neuen Versuch, onTakt einen vorläufigen Stand
 * nach dem ersten von zwei Takten. Nur onGrade zählt für den Lernstand.
 * Optional liefert onGrade({result, extra, exact, bpm}) nach der Messung
 * synchron null oder {message, nextBpm}. Die Zeitwerte sind in Sekunden.
 * Erst der Startknopf fragt nach dem Mikrofon. Beatcheck.close() beendet sie.
 * Der Audiothread meldet nur Zeitpunkt und Pegel. Akkorde prüft der
 * Live-Lehrer lokal am selben Eingang. Ein lokaler Mitschnitt
 * ist im Profi-Modus freiwillig und muss je Versuch gewählt werden. */
(function () {
  'use strict';

  // Energie und schnelle Flanke getrennt prüfen. So kann auch ein leiser
  // heller Tap über einem noch klingenden tieferen Ton erkannt werden.
  function detector(rate, send) {
    const block = Math.round(rate * .003), hp = Math.exp(-2 * Math.PI * 36 / rate);
    let last = 0, filtered = 0, n = 0, energy = 0, treble = 0, peak = 0;
    let lock = -1, meter = 0, nextMeter = 0, age = 0;
    let impuls=null;
    const bands = [0, 1].map(() => ({floor:.00035, avg:.00035, tail:0}));
    function attack(b, value) {
      const limit = Math.max(.0018, b.floor * 2.42, b.avg * 2.25, b.tail * .68);
      const trigger = value > limit;
      b.avg += .14 * (value - b.avg);                       // ca. 20 ms
      b.floor += (value < b.floor ? .09 : .006) * (Math.min(value, b.floor*4) - b.floor);
      b.tail = Math.max(value, b.tail * .938);               // Nachklang
      return trigger;
    }
    return function process(samples, first) {
      for (let i = 0; i < samples.length; i++) {
        const x = samples[i], d = x - last;
        last = x;
        filtered = d + hp * filtered;
        energy += filtered*filtered;
        treble += d*d;
        peak = Math.max(peak, Math.abs(filtered));
        if (++n !== block) continue;
        const at = first + (i+1-n)/rate;
        const low = .75*Math.sqrt(energy/n) + .25*peak;
        const high = 2*Math.sqrt(treble/n);
        const a = attack(bands[0], low), b = attack(bands[1], high);
        if (++age > 30 && at >= lock && (a || b)) {
          impuls={at,summe:0,spitze:0,rest:6};
          lock = at + .072; // Ein Akkord mit fünf Saiten zählt als ein Anschlag.
        }
        // Pro Anschlag nur den Effektivwert der ersten ca. 18 ms melden.
        // Der Zeitstempel bleibt am Anfang. Kein Audiopuffer verlässt den Thread.
        if(impuls){
          impuls.summe+=energy;
          impuls.spitze=Math.max(impuls.spitze,peak);
          if(!--impuls.rest){
            send({at:impuls.at,rms:impuls.spitze>=.99?null:Math.sqrt(impuls.summe/(6*block))});
            impuls=null;
          }
        }
        meter = Math.max(meter, peak);
        if (at >= nextMeter) {
          send({level:meter,bis:at});
          nextMeter = at + .05;
          meter = 0;
        }
        n = energy = treble = peak = 0;
      }
    };
  }

  function register(makeDetector) {
    class BeatInput extends AudioWorkletProcessor {
      constructor() {
        super();
        this.analyse = makeDetector(sampleRate, msg => this.port.postMessage(msg));
      }
      process(inputs) {
        const data = inputs[0][0];
        if (data) this.analyse(data, currentFrame / sampleRate);
        // Der standardmässig stumme Ausgang bleibt unangetastet.
        return true;
      }
    }
    registerProcessor('beatcheck-input', BeatInput);
  }
  if (typeof AudioWorkletProcessor === 'function' && typeof registerProcessor === 'function') {
    register(detector);
    return;
  }

  const moduleURL = document.currentScript && document.currentScript.src;
  let active = null;

  // Zeitlich geordnete 1:1-Zuordnung. Zuerst möglichst viele Treffer im
  // Zeitfenster, dann kleinste Gesamtabweichung. Kein doppeltes Anrechnen.
  function evaluate(pattern, step, hits) {
    const windowSize = Math.min(.21, Math.max(.074, .66*step));
    const exact = Math.min(.055, .26*step);
    const targets = [];
    for (let i=0; i<pattern.length; i++) if (pattern[i] !== '.') targets.push(i);
    const width=hits.length+1, total=width*(targets.length+1);
    const plan = new Uint8Array(total), score = new Float64Array(total);
    for (let a=1; a<=targets.length; a++) {
      for (let b=1; b<width; b++) {
        const j=a*width+b, distance=Math.abs(hits[b-1]-targets[a-1]*step);
        score[j]=score[j-width];
        if (score[j-1]>score[j]) { score[j]=score[j-1]; plan[j]=1; }
        const value=score[j-width-1]+10-distance;
        if (distance<=windowSize && value>score[j]) { score[j]=value; plan[j]=2; }
      }
    }
    const result = [], extra = [];
    let a=targets.length, b=hits.length;
    while (a || b) {
      const rule = plan[a*width+b];
      if (!a || rule===1) { extra.push(hits[--b]); continue; }
      const index=targets[--a], delta=rule===2 ? hits[--b]-index*step : null;
      const kind = delta===null ? 'miss' : delta < -exact ? 'early' : delta > exact ? 'late' : 'ok';
      result.push({index, delta, kind});
    }
    return {result:result.reverse(), extra:extra.reverse(), exact, windowSize};
  }

  async function input(ctx, send) {
    if (ctx.audioWorklet && window.AudioWorkletNode) {
      let blob;
      try {
        // Im Offline-Einzel-HTML gibt es keine Script-URL. Nur die beiden
        // Funktionen an den lokalen Audiothread übergeben, nie Mikrofondaten.
        if (!moduleURL || location.protocol==='file:') {
          blob = URL.createObjectURL(new Blob(['(',register.toString(),')(',detector.toString(),');'],
            {type:'application/javascript'}));
        }
        await ctx.audioWorklet.addModule(blob || moduleURL);
        const node = new AudioWorkletNode(ctx,'beatcheck-input',{
          numberOfInputs:1, numberOfOutputs:1, outputChannelCount:[1], channelCount:1, channelCountMode:'explicit'
        });
        node.port.onmessage = e => send(e.data);
        return node;
      } catch (_) {
        // Ältere Browser bzw. strengere Inhaltsrichtlinien.
      } finally {
        if (blob) URL.revokeObjectURL(blob);
      }
    }
    if (typeof ctx.createScriptProcessor !== 'function') throw Error('unsupported');
    // Der Ersatzweg läuft im UI-Thread. Ein Block lässt bei 48 kHz rund 43 ms
    // für das Anzeigen der Zählzeit. Die Treffer nutzen weiterhin die Samplezeit.
    const node=ctx.createScriptProcessor(2048,1,1), analyse=detector(ctx.sampleRate,send);
    node.onaudioprocess = e => {
      e.outputBuffer.getChannelData(0).fill(0);
      analyse(e.inputBuffer.getChannelData(0), ctx.currentTime-e.inputBuffer.duration);
    };
    return node;
  }

  const CSS = `
  .bc{container-type:inline-size;display:grid;gap:12px;margin-top:11px;font-size:14px;line-height:1.48;overflow-wrap:anywhere}
  .bc *{box-sizing:border-box}.bc p{margin:0}.bc [hidden]{display:none!important}
  .bc .bc-sub,.bc .bc-privacy,.bc summary{color:#b8c4bc;font-size:12.5px}
  .bc .bc-panel{background:#101613;border-radius:16px;padding:13px;display:grid;gap:11px}
  .bc .bc-line{display:flex;align-items:center;justify-content:space-between;gap:8px}
  .bc .bc-state{font-size:16px;font-weight:800;letter-spacing:-.02em}
  .bc .bc-griff{display:grid;gap:3px;border-left:3px solid #c2b0ff;padding-left:9px;font-size:13px;line-height:1.4}
  .bc .bc-griff b{color:#d6cbff}.bc .bc-griff[data-wert=passt]{border-color:#b8f672}
  .bc .bc-griff[data-wert=passt] b{color:#b8f672}.bc .bc-griff[data-wert=anders]{border-color:#ffbd74}
  .bc .bc-griff[data-wert=anders] b{color:#ffbd74}.bc.liveShowing .bc-griff{display:none}
  .bc .bc-meter{background:#334039;height:6px;width:58px;border-radius:6px;overflow:hidden}
  .bc .bc-level{height:100%;width:100%;background:#b8f672;transform-origin:left;transform:scaleX(0);transition:transform 55ms}
  .bc .bc-count,.bc .bc-track{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:7px}
  .bc .bc-count span{text-align:center;padding:4px;border-radius:9px;background:#28332d;color:#b8c4bc;font-size:17px;font-weight:800}
  .bc .bc-count .bc-go{background:#b8f672;color:#10210c}
  .bc .bc-bar{display:grid;gap:4px}.bc .bc-caption{font-size:11px;font-weight:750;color:#9daca3;text-transform:uppercase;letter-spacing:.08em}
  .bc .bc-group{display:flex;gap:3px}
  .bc .bc-cell{flex:1 1 0;min-width:0;text-align:center;line-height:1.1;font-variant-numeric:tabular-nums}
  .bc .bc-cell small{display:block;color:#b8c4bc;font-size:11px;margin-bottom:5px}
  .bc .bc-cell strong{display:block;border-radius:6px;font-size:13px;line-height:31px;background:var(--bc-key,#29342e);color:#112016}
  .bc .bc-rest strong{color:#91a298}
  .bc .bc-cell.bc-go strong{outline:2px solid white;outline-offset:1px;box-shadow:0 0 10px #b8f67280}
  .bc .bc-cell.bc-go small{color:white;font-weight:800}
  .bc .bc-mark{display:block;font-size:14px;font-weight:800;height:18px;margin-top:3px;color:#ffbd74}
  .bc .bc-mark[data-key=ok]{color:#b8f672}.bc .bc-mark[data-key=miss]{color:#ff908b}
  .bc .bc-buttons{display:flex;gap:8px}
  .bc button{min-height:46px;display:flex;align-items:center;justify-content:center;gap:6px;font:inherit;font-weight:800;color:inherit;border:0;padding:0 12px;cursor:pointer;border-radius:11px;background:#2a352f;touch-action:manipulation;white-space:normal}
  .bc .bc-click[aria-pressed=true]{color:#b8f672;background:#253529}
  .bc .bc-action{flex:1;background:#b8f672;color:#12220f}
  .bc .bc-stop{background:#ffbd88;color:#321808}
  .bc .bc-feedback{font-size:13px;display:grid;gap:6px}.bc .bc-feedback strong{color:#b8f672;font-size:15px}
  .bc .bc-opt{display:flex;align-items:center;gap:9px;font-weight:700;font-size:13px;min-height:40px;cursor:pointer}
  .bc .bc-opt input{width:20px;height:20px;flex:none;margin:0;accent-color:#b8f672}
  .bc .bc-take{min-width:0;display:grid;gap:8px;padding:10px;background:#101613;border-radius:12px;font-size:13px}
  .bc .bc-take audio{display:block;width:100%;min-width:0}
  .bc .bc-take a{display:inline-flex;align-items:center;min-height:42px;font-weight:800;color:#b8f672}
  .bc .bc-take button{min-height:42px;font-size:13px}
  .bc .bc-recording{color:#ffbd88;font-weight:800;font-size:13px}
  .bc summary{cursor:pointer;padding:6px 0;font-weight:800}
  .bc .bc-detail{display:grid;gap:5px;font-size:13px;font-variant-numeric:tabular-nums}
  .bc .bc-detail div{display:flex;justify-content:space-between;gap:7px;border-bottom:1px solid #354139;padding:5px 0}
  @container (max-width:390px){.bc .bc-track.bc-16{grid-template-columns:repeat(2,minmax(0,1fr))}.bc .bc-panel{padding:10px}.bc .bc-track{gap:5px}.bc .bc-group{gap:2px}.bc .bc-cell strong{font-size:12px;line-height:27px}.bc .bc-buttons button{font-size:13px;padding:0 9px}}
  @container (max-width:315px){.bc .bc-track.bc-12{grid-template-columns:repeat(2,minmax(0,1fr))}}
  @media(prefers-reduced-motion:reduce){.bc .bc-level{transition:none}}
  `;
  const labels={ok:'Im Takt',early:'Früh',late:'Spät',miss:'Verpasst'};
  const marks={ok:'✓',early:'←',late:'→',miss:'×'};
  const colors={N:'#ff97c7',X:'#80dafe',K:'#ffba68',T:'#61decd',g:'#8bbab1',S:'#ff9780',E:'#c2b0ff',A:'#c2b0ff',D:'#c2b0ff'};
  const nameOf = key => /[0-6]/.test(key) ? window.SAITE?.[key]?.name || 'HCDEFGA'[key] : ({E:'Em',A:'Am','.':'·'})[key] || key;

  function open(container,{pattern,bpm,steps,title='',click=true,onGrade,coach,training,firstBar,onStep,anzeige,onStart,onTakt}) {
    close();
    if (typeof pattern!=='string'||!/^[KTgSNXEAD0-6.]+$/.test(pattern)||!/[KTgSNXEAD0-6]/.test(pattern)||
        ![8,12,16].includes(steps)||![steps,2*steps].includes(pattern.length)||!Number.isFinite(bpm)||bpm<30||bpm>140) {
      container.textContent='Wähle einen oder zwei 4/4-Takte mit mindestens einem Anschlag.';
      return;
    }
    const bars=pattern.length/steps, ladder=typeof onGrade==='function';
    const stueck=Number.isSafeInteger(firstBar)&&firstBar>0, nummeriert=stueck||bars===2;
    if(!stueck)firstBar=1;
    function position(index){
      // Ein Fehler in der externen Anzeige darf die Aufnahme nicht blockieren.
      try{onStep?.(index);}catch(_){}
    }
    const zeichen=i=>anzeige?.felder?.[i]??nameOf(pattern[i]);
    const ohr=coach&&/[EAD]/.test(pattern)?window.AkkordOhr:null;
    let beat, step, duration, gate, nextBpm=null;
    let run=null, enabled=Boolean(click);
    const root=document.createElement('section');
    root.className='bc';
    root.innerHTML='<style>'+CSS+'</style>'+ `
      <p class="bc-sub"></p>
      <div class="bc-panel">
        <div class="bc-line"><div class="bc-state">Dein Rhythmus</div>
          <div class="bc-meter" hidden aria-hidden="true"><div class="bc-level"></div></div>
        </div>
        <div class="bc-count" hidden aria-hidden="true"><span>1</span><span>2</span><span>3</span><span>4</span></div>
      </div>
      <div class="bc-buttons">
        <button type="button" class="bc-click"></button>
        <button type="button" class="bc-action">Mikrofon starten</button>
      </div>
      <div class="bc-feedback" role="status"></div>
      <details hidden><summary>Treffer im Detail</summary><div class="bc-detail"></div></details>
      <p class="bc-privacy"></p>`;
    container.replaceChildren(root);
    const $=sel=>root.querySelector(sel);
    const panel=$('.bc-panel'), state=$('.bc-state'), count=$('.bc-count'), level=$('.bc-level');
    const action=$('.bc-action'), toggle=$('.bc-click'), feedback=$('.bc-feedback');
    let puls=training?.puls==='back'?'back':training?.puls==='gap'&&bars===2?'gap':'all';
    const muster=()=>enabled?puls:'off';
    let wahl;
    if(training){
      root.classList.add('pcLive');
      const label=document.createElement('label');
      label.className='pcTakt';label.textContent='Klick';
      wahl=add('select',label,'');
      wahl.id='proPuls';
      for(const [k,name] of Object.entries(ProfiCoach.pulse)){
        if(k==='off'||k==='gap'&&bars===1)continue;
        add('option',wahl,name).value=k;
      }
      wahl.value=puls;
      toggle.before(label);
      const frei=add('label',root,'','pcFrei');
      const ohne=add('input',frei,'');ohne.type='checkbox';
      add('span',frei,'Nach dem Einzählen ohne Bildhilfe spielen');
      root.querySelector('.bc-buttons').before(frei);
      ohne.onchange=()=>root.classList.toggle('pcOhne',ohne.checked);
      wahl.onchange=()=>{
        if(run)return;
        puls=wahl.value;enabled=true;
        training.wechsel(muster());intro();
      };
    }
    const details=$('details'), detail=$('.bc-detail'), meter=$('.bc-meter');
    const tickNames=steps===8?['','&']:steps===12?(ladder?['','te','le']:['','tri','o']):['','e','&','a'];
    const cells=[], locations=[];
    function add(tag,parent,text,cls) {
      const e=document.createElement(tag);
      if (cls) e.className=cls;
      e.textContent=text;
      parent.append(e);
      return e;
    }
    // Die Aufnahme hängt an derselben Mikrofonspur. Der Timingcheck
    // funktioniert auch ohne MediaRecorder oder bei einem Encoderfehler.
    function recordingControls() {
      const supported=typeof window.MediaRecorder==='function' && typeof URL.createObjectURL==='function';
      const label=document.createElement('label');
      label.className='bc-opt';
      const opt=add('input',label,'');
      opt.type='checkbox';
      opt.autocomplete='off';
      opt.checked=false;
      opt.disabled=!supported;
      add('span',label,'Meinen Versuch zum Anhören aufnehmen');
      const status=document.createElement('p');
      status.className='bc-recording';
      status.setAttribute('role','status');
      status.hidden=supported;
      if(!supported)status.textContent='Dieser Browser unterstützt nur den Timingcheck.';
      $('.bc-buttons').before(label,status);
      const box=document.createElement('div');
      box.className='bc-take';
      box.hidden=true;
      feedback.after(box);
      let take=null;
      function discard() {
        const old=take;
        take=null;
        if(old){
          const rec=old.rec;
          rec.ondataavailable=rec.onstop=rec.onerror=null;
          if(rec.state!=='inactive')try{rec.stop();}catch(_){}
          old.chunks.length=0;
          if(old.audio){
            old.audio.pause();
            old.audio.removeAttribute('src');
            old.audio.load();
          }
          if(old.url)URL.revokeObjectURL(old.url);
        }
        box.hidden=true;
        box.replaceChildren();
        if(supported)status.hidden=true;
      }
      function failed(current) {
        if(take!==current)return;
        discard();
        status.hidden=false;
        status.textContent='Aufnahme nicht verfügbar. Der Timingcheck bleibt aktiv.';
      }
      function begin(stream) {
        let current;
        try {
          const rec=new MediaRecorder(stream);
          current=take={rec,chunks:[],complete:false};
          rec.ondataavailable=e=>{
            if(take===current && e.data && e.data.size)current.chunks.push(e.data);
          };
          rec.onerror=()=>failed(current);
          rec.onstop=()=>{
            // Ein spätes Ereignis darf keine alte Aufnahme veröffentlichen.
            if(take!==current || active!==dispose || !root.isConnected || (dialog && !dialog.open))return;
            if(!current.complete || !current.chunks.length){failed(current);return;}
            try{
              const type=current.chunks[0].type||rec.mimeType||'audio/webm';
              const ext=type.includes('mp4')?'m4a':type.includes('ogg')?'ogg':type.includes('wav')?'wav':type.includes('mpeg')?'mp3':'webm';
              current.url=URL.createObjectURL(new Blob(current.chunks,{type}));
              current.chunks.length=0;
              status.hidden=true;
              box.hidden=false;
              add('strong',box,'Dein Versuch · '+bpm+' BPM');
              const audio=current.audio=add('audio',box,'');
              audio.controls=true;
              audio.setAttribute('aria-label','Deinen Versuch anhören');
              audio.src=current.url;
              const row=add('div',box,'','bc-line');
              const download=add('a',row,'Herunterladen');
              download.href=current.url;
              download.download='Gitarrenstudio-'+bpm+'-BPM.'+ext;
              const remove=add('button',row,'Verwerfen');
              remove.type='button';
              remove.onclick=()=>{if(take===current){discard();action.focus();}};
            }catch(_){failed(current);}
          };
          rec.start();
          status.hidden=false;
          status.textContent='● Aufnahme läuft';
        }catch(_){failed(current||null);}
      }
      function arm() {
        discard();
        opt.disabled=true;
        return supported && opt.checked;
      }
      function finish(complete) {
        opt.checked=false;
        opt.disabled=!supported;
        if(!complete){discard();return;}
        if(!take)return;
        take.complete=true;
        status.textContent='Aufnahme wird vorbereitet …';
        try{take.rec.stop();}catch(_){failed(take);}
      }
      return {arm,begin,finish,discard,pause:()=>take?.audio?.pause()};
    }
    const recording=ladder?recordingControls():null;
    $('.bc-privacy').textContent=(ohr?'Timing und Akkordklang bleiben getrennt. Ich kann deine Fingerhaltung nicht hören. ':
      (training?'Ich messe Timing und relative Pegel. Die Schlagarten stammen aus der Aufgabe. ':'Nur Anschläge und Timing, keine Ton- oder Technikerkennung. '))+(ladder?
      'Mit Haken nimmt das Mikrofon diesen Versuch samt Umgebungsgeräuschen auf. Kein Upload. Die Aufnahme bleibt im Browser bis zum Verwerfen, Neustart oder Schliessen. Downloads bleiben auf deinem Gerät.':
      'Lokal im Browser, ohne Aufnahme oder Upload.');
    const griff=ohr?add('div',panel,'','bc-griff'):null;
    let letzterFehler='',versuch=0;
    function bereit(){
      if(!griff)return;
      griff.dataset.wert='';
      const namen=new Set(Array.from(pattern).filter(k=>'EAD'.includes(k)).map(nameOf));
      griff.textContent='Kopfhörer aufsetzen. Ich prüfe '+[...namen].join(' · ')+'.';
    }
    bereit();
    // Nur kurze Ausschnitte ab einem zum Raster passenden Anschlag.
    // Pegelspitzen von Kicks und Taps beenden das Fenster. Zeitangaben
    // sind wie bei der Trefferliste um Geräteverzögerungen bereinigt.
    function akkorde(r,zeit,fertig){
      if(!r.fenster)return;
      for(const {index,delta} of r.ziele){
        if(delta===null||!'EAD'.includes(pattern[index]))continue;
        const start=index*step+delta;
        if(r.griffe[index]?.start===start)continue;
        const rate=r.ctx.sampleRate;
        const folgt=r.ziele.find(z=>z.index>index)?.index??pattern.length;
        const ende=Math.min(folgt*step,r.hits.find(t=>t>start+.09)??duration);
        const laenge=Math.min(.45,r.fenster.length/rate-.045,ende-start-.015);
        if(!fertig&&zeit<start+laenge+.015)continue;
        const von=r.fenster.length-Math.round((zeit-start)*rate);
        const bis=von+Math.floor(laenge*rate);
        let ist='?';
        if(bis-Math.max(0,von)>=.26*rate){
          try{
            r.analyser.getFloatTimeDomainData(r.fenster);
            ist=ohr.analyse(r.fenster.subarray(Math.max(0,von),bis),rate)||'?';
          }catch(_){/* Timing auch bei fehlender Klangmessung weiterführen. */}
        }
        const soll=nameOf(pattern[index]);
        r.griffe[index]={start,ist,kurz:laenge<.26};
        griff.dataset.wert=ist==='?'?'offen':ist===soll?'passt':'anders';
        griff.textContent=locations[index]+' · '+soll+' gesucht';
        add('b',griff,ist==='?'?'Gehört · ?':ohr.name(ist)+' gehört'+(ist===soll?' ✓':''));
      }
    }
    function auswerten(r,result){
      const klang={};
      for(const {index,delta} of result){
        if(delta===null||!'EAD'.includes(pattern[index]))continue;
        const messung=r.griffe[index];
        const ist=messung?.start===index*step+delta?messung.ist:'?';
        klang[index]={index,soll:nameOf(pattern[index]),ist,kurz:messung?.kurz};
      }
      const alle=Object.values(klang),bekannt=alle.filter(x=>x.ist!=='?');
      const fehler=bekannt.find(x=>x.ist!==x.soll);
      const fall=fehler||alle.find(x=>x.ist==='?')||bekannt[0];
      griff.replaceChildren();
      if(!fall){
        griff.dataset.wert='offen';
        griff.textContent='Kein Akkordanschlag im Zeitfenster.';
        return klang;
      }
      const {index,soll,ist}=fall;
      const key=soll+'-'+ist;
      versuch=fehler&&letzterFehler===key?versuch+1:1;
      letzterFehler=fehler?key:'';
      griff.dataset.wert=fehler?'anders':ist==='?'?'offen':'passt';
      const passt=bekannt.filter(x=>x.ist===x.soll).length;
      add('b',griff,fehler||ist==='?'?locations[index]+' · '+soll+' gesucht · '+(fehler?ohr.name(ist)+' gehört':'Klang unklar (?)'):
        passt===1?'Ein Akkord passt.':passt+' Akkorde passen.');
      add('span',griff,fall.kurz?'Zu kurz zum Prüfen. Übe '+soll+' einmal für sich und lass ihn klingen.':
        ist===soll?'Wiederhole die Runde und halte die Schlaghand locker.':
        ohr.tipp(soll,ist,versuch,document.body.classList.contains('fortgeschritten')));
      return klang;
    }
    function setTempo(value) {
      bpm=value;
      beat=60/bpm;
      step=beat*4/steps;
      duration=pattern.length*step;
      gate=evaluate(pattern,step,[]).windowSize;
      $('.bc-sub').textContent=[title,bpm+' BPM',bars===1?'1 Takt':'2 Takte'].filter(Boolean).join(' · ');
    }
    setTempo(bpm);
    for (let bar=0;bar<bars;bar++) {
      const row=add('div',panel,'','bc-bar');
      if(nummeriert)add('div',row,'Takt '+(bar+firstBar)+(anzeige?.takte?.[bar]?' · '+anzeige.takte[bar]:''),'bc-caption');
      const track=add('div',row,'','bc-track bc-'+steps);
      for(let quarter=1;quarter<=4;quarter++){
        const group=add('div',track,'','bc-group');
        tickNames.forEach(sub=>{
          const i=cells.length, key=pattern[i];
          const cell=add('div',group,'','bc-cell'+(key==='.'?' bc-rest':''));
          if(/[0-6]/.test(key))cell.style.setProperty('--bc-key','#8adcf6');
          else if(colors[key])cell.style.setProperty('--bc-key',colors[key]);
          add('small',cell,sub||String(quarter));
          add('strong',cell,zeichen(i));
          const mark=add('span',cell,'','bc-mark');
          mark.hidden=true;
          cells.push({cell,mark});
          locations.push((nummeriert?'T'+(bar+firstBar)+' · ':'')+quarter+(sub?' '+sub:''));
        });
      }
    }
    function intro() {
      if(wahl)wahl.value=puls;
      toggle.textContent=enabled?'Klick an':'Klick aus';
      toggle.setAttribute('aria-pressed',String(enabled));
      if(!details.hidden)return;
      feedback.replaceChildren();
      if(training){
        add('strong',feedback,training.fokus);
        add('p',feedback,enabled?(puls==='gap'?'Im zweiten Takt verstummt der Klick.':Profi.pulseHints[puls])+' Spiele nach vier Klicks mit Kopfhörern.':'Zähle die vier Zahlen auf dem Bildschirm mit.');
        return;
      }
      add('p',feedback,stueck?'Spiele nach der Vier. Nur der Zeitpunkt der Anschläge zählt.':ohr?'Nach der Vier spielen. Lass die Akkorde bis zum nächsten Schlag klingen.':'Nach der Vier je Farbfeld einmal klopfen. Punkte sind Pausen.');
      add('p',feedback,enabled?'Mit Kopfhörern zählt der Klick nicht mit.':'Folge den vier Zahlen auf dem Bildschirm.', 'bc-sub');
    }
    const teacher=coach?.mount(root,{pattern,steps,tempo:()=>bpm,signal,enabled:()=>enabled,puls:()=>puls,
      pauseTake:()=>recording?.pause()});
    intro();
    toggle.onclick=()=>{if(!run){enabled=!enabled;training?.wechsel(muster());intro();}};
    function signal(i) {
      cells.forEach(({cell},j)=>cell.classList.toggle('bc-go',j===i));
      Array.from(count.children).forEach((span,j)=>span.classList.toggle('bc-go',j===i+4));
    }
    function deviation(delta) {
      const ms=Math.round(Math.abs(delta)*1000);
      return ms ? ms+' ms '+(delta<0?'vor':'nach')+' dem Puls' : 'Genau auf dem Puls';
    }
    function grade(r,elapsed,final) {
      const {result,extra,exact,windowSize}=evaluate(pattern,step,r.hits);
      const stats={ok:0,early:0,late:0,miss:0};
      for(const {mark} of cells) {mark.hidden=false;mark.textContent='';mark.dataset.key='';}
      for(const item of result){
        const {index,kind}=item;
        if(!final && kind==='miss' && index*step+windowSize>elapsed)continue;
        const mark=cells[index].mark;
        mark.textContent=marks[kind];mark.dataset.key=kind;
        stats[kind]++;
      }
      for(const t of extra) {
        const near=Math.max(0,Math.min(cells.length-1,Math.round(t/step)));
        const mark=cells[near].mark;
        if(!mark.textContent)mark.textContent='+';
      }
      if(!final){
        if(ohr)r.ziele=result;
        // Die Eins des Folgetakts kann nahe an der letzten Sechzehntel
        // liegen. Erst nach ihrem Zuordnungsfenster eine Vorschau zeigen.
        if(onTakt&&bars===2&&!r.zwischen&&elapsed>=steps*step+windowSize&&r.vorlauf.size<3){
          r.zwischen=true;
          const erster=result.filter(x=>x.index<steps);
          if(erster.length&&erster.filter(x=>x.delta!==null).length>=Math.min(3,erster.length)){
            try{onTakt({result:erster,extra:extra.filter(t=>Math.round(t/step)<steps),exact,bpm})}catch(_){}
          }
        }
        if((teacher||ladder) && r.hits.length && r.displayed!==r.hits.length){
          r.displayed=r.hits.length;
          const last=r.hits[r.hits.length-1];
          const hit=result.find(x=>x.delta!==null && Math.abs(x.index*step+x.delta-last)<1e-6);
          if(!r.ohne)teacher?.heard(hit?.delta??null,hit?.kind);
          feedback.textContent=hit ? locations[hit.index]+' · '+deviation(hit.delta) : 'Zusätzlicher Anschlag';
        }
        return;
      }
      // Ein zufälliges Geräusch ergibt noch keine spielbare Runde. Die
      // Mindestdeckung bezieht sich auf die erwarteten Anschläge, nicht Pausen.
      const matched=result.length-stats.miss;
      // Wenn bereits fast jeder Einzähler mit demselben kleinen Versatz
      // zurückkommt, könnte das Mikrofon den Lautsprecher mitbewerten.
      const offsets=[...r.vorlauf.values()];
      const mean=offsets.reduce((a,b)=>a+b,0)/Math.max(1,offsets.length);
      const echo=offsets.length>=3&&Math.max(...offsets)-Math.min(...offsets)<.025&&
        r.hits.filter(t=>r.klicks.some(k=>Math.abs(t-k-mean)<.025)).length>=Math.max(2,r.hits.length*.6);
      if(echo||teacher&&(matched<Math.min(result.length,Math.max(2,Math.ceil(result.length*.4)))||
          extra.length>Math.max(1,matched*.5))){
        feedback.replaceChildren();
        for(const {mark} of cells)mark.hidden=true;
        state.textContent=r.hits.length?'Signal unklar':'Kein Anschlag erkannt';
        if(griff){griff.dataset.wert='';griff.textContent='Keine sichere Klangmessung.'}
        if(teacher)teacher.feedback({reliable:false,echo,hits:r.hits.length,extra:extra.length,matched,result,stats});
        else feedback.textContent='Ohne Wertung · Das Mikrofon hört vermutlich den Klick mit. Nutze Kopfhörer und spiele erst nach der Vier.';
        feedback.scrollIntoView({block:'nearest',behavior:'instant'});
        return;
      }
      const klang=ohr?auswerten(r,result):null;
      state.textContent=stats.ok+' von '+result.length+' im Takt';
      feedback.replaceChildren();
      let pc=null;
      if(ladder && (r.hits.length||anzeige)){
        // Das Mikrofon ist bereits aus. Fremde Änderungen dürfen die
        // Trefferliste und die Anzeige des aktuellen Tempos nicht verändern.
        try {
          const pegel={};
          for(const {index,delta} of result){
            if(delta===null)continue;
            const j=r.hits.findIndex(t=>Math.abs(t-index*step-delta)<1e-6);
            pegel[index]=r.rms[j];
          }
          const hint=onGrade({result:result.map(item=>({...item})),extra:extra.slice(),exact,bpm,klang,pegel,puls:muster()});
          pc=hint?.pc;
          if(active!==dispose || run || !root.isConnected)return;
          if(!pc&&typeof hint?.message==='string' && hint.message.trim())add('strong',feedback,hint.message);
          if(stueck && typeof hint?.weiter==='function' && hint.knopf){
            const ueben=add('button',feedback,hint.knopf,'bc-ueben');
            ueben.type='button';
            ueben.onclick=()=>{if(!run&&active===dispose)hint.weiter()};
          }
          if(Number.isFinite(hint?.nextBpm) && hint.nextBpm>bpm && hint.nextBpm<=140){
            nextBpm=hint.nextBpm;
            action.textContent='Weiter · '+nextBpm+' BPM';
          }
        }catch(_){
          add('p',feedback,'Die nächste Tempostufe konnte nicht bestimmt werden.');
        }
      }
      if(pc){
        root.classList.add('pcFertig');
        ProfiCoach.karte(feedback,pc,result,btn=>teacher?.probe(btn,pc.index),()=>{
          if(run||active!==dispose)return;
          const plan=pc.weiter;
          if(plan.ganz||plan.ziel!=null){training.transfer(plan);return}
          puls=plan.puls==='off'?puls:plan.puls;enabled=plan.puls!=='off';
          training.wechsel(muster(),plan.bpm);nextBpm=plan.bpm;
          wahl.value=puls;toggle.textContent=enabled?'Klick an':'Klick aus';
          toggle.setAttribute('aria-pressed',String(enabled));
          start();
        },()=>{teacher?.stop();recording?.pause();FragDaniel.oeffnen(true)});
      }
      if(!pc&&!teacher)add('strong',feedback,'← '+stats.early+' früh · → '+stats.late+' spät');
      if(!pc&&!teacher)add('p',feedback,'× '+stats.miss+' verpasst · + '+extra.length+' zusätzlich');
      if(ladder&&!pc){
        const times=result.map(x=>x.delta).filter(t=>t!==null).sort((a,b)=>a-b);
        const n=times.length;
        if(n){
          const median=(times[Math.floor((n-1)/2)]+times[Math.floor(n/2)])/2;
          add('p',feedback,'Median · '+deviation(median),'bc-sub');
        }
      }
      let tip='Stark! Wiederhole den Rhythmus mit lockeren Händen und gleichmässigem Puls.';
      if(!r.hits.length)tip='Kein Anschlag erkannt. Leg das Mikrofon etwa 30 cm vor die Gitarre und tippe kurz und klar.';
      else if(extra.length)tip='Dämpfe nachklingende Saiten. Nutze Kopfhörer oder schalte den Klick aus und versuche es in einem ruhigen Raum.';
      else if(stats.miss)tip='Übe langsamer und klopfe zuerst alle farbigen Felder mit einem einzigen Finger.';
      else if(stats.early>stats.late)tip='Du bist oft etwas voraus. Zähl leise mit und warte auf den nächsten Puls.';
      else if(stats.late>stats.early)tip='Bereite die Hand vor dem Schlag vor. Ein Bluetooth-Kopfhörer kann den Klick verzögern.';
      else if(stats.early)tip='Lass den Fuss gleichmässig mitwippen und probiere es 5 BPM langsamer.';
      if(!teacher&&!pc&&!anzeige)add('p',feedback,tip);
      const focus=teacher?.feedback({stats,extra:extra.length,hits:r.hits.length,result,klang,pc,
        faster:nextBpm!==null,locations,extraTimes:extra,step,exact,ohne:r.ohne});
      if(teacher){
        // Nur abgeschlossene Messungen. Unsichere Akkorde, Rohpegel und
        // Audiodaten gehören nicht in die persönliche Übungshistorie.
        const griffe=Object.values(klang||{}).filter(x=>!x.kurz&&x.ist&&x.ist!=='?');
        document.dispatchEvent(new CustomEvent('atelier:treffer',{detail:{
          hits:stats.ok,total:result.length,extra:extra.length,matched,bpm,steps,pattern,
          puls:muster(),ohne:!!r.ohne,klang:Object.fromEntries(griffe.map(({index,soll,ist})=>[index,{index,soll,ist}])),
          exactMs:Math.round(exact*1000),focusIndex:focus?.index??pc?.index??null,
          result:result.map(({index,kind,delta})=>({index,kind,delta}))
        }}));
        if(active!==dispose||run||!root.isConnected)return;
      }
      details.hidden=false;detail.replaceChildren();
      if(pc||teacher)feedback.scrollIntoView({block:'nearest',behavior:'instant'});
      if(teacher&&!pc)add('p',detail,stats.early+' früh · '+stats.late+' spät · '+stats.miss+' verpasst · '+extra.length+' zusätzlich');
      if(pc){
        add('p',detail,stats.early+' früh · '+stats.late+' spät · '+stats.miss+' verpasst · '+extra.length+' zusätzlich');
        add('p',detail,'Streuung = mittlerer absoluter Abstand zum eigenen Puls (Median). Der Vergleich nutzt dasselbe Tempo, Klickmuster und dieselbe Anzahl Treffer.','bc-sub');
        if(pc.db!==null)add('p',detail,'Pegel der vorgesehenen Snare- und Tap-Felder im Vergleich. Der Mikrofonabstand beeinflusst ihn. Die Schlagart wird nicht erkannt.','bc-sub');
      }
      add('p',detail,'✓ Im Takt bis ±'+Math.round(exact*1000)+' ms. Die Zeitwerte sind Schätzungen. Mikrofon und Kopfhörer können sie verschieben.','bc-sub');
      const events=result.map(x=>({...x,t:x.index*step}));
      for(const t of extra)events.push({t,kind:'extra'});
      for(const e of events.sort((a,b)=>a.t-b.t)){
        const line=add('div',detail,'');
        if(e.kind==='extra'){
          add('span',line,(e.t>=0?'+':'')+e.t.toFixed(2).replace('.',',')+' s');
          add('b',line,'Zusätzlich');
        }else{
          const ton=klang?.[e.index];
          add('span',line,locations[e.index]+' · '+zeichen(e.index)+(ton?' · gehört '+ton.ist:''));
          const ms=Math.round(e.delta*1000);
          add('b',line,labels[e.kind]+(e.delta===null?'':' '+(ms>0?'+':'')+ms+' ms'));
        }
      }
    }
    function stopTracks(stream) {
      if (stream) for (const track of stream.getTracks()) track.stop();
    }
    function shutdown(r,complete=false) {
      if(run!==r)return;
      run=null;
      cancelAnimationFrame(r.frame);
      clearTimeout(r.timer);
      if(r.track)r.track.removeEventListener('ended',r.lost);
      recording?.finish(complete);
      stopTracks(r.stream);
      if(r.node){
        if(r.node.port){r.node.port.onmessage=null;r.node.port.close();}
        else r.node.onaudioprocess=null;
        r.node.disconnect();
      }
      if(r.source)r.source.disconnect();
      if(r.analyser){r.analyser.disconnect();r.fenster=null;}
      if(r.ctx){
        r.ctx.onstatechange=null;
        if(r.ctx.state!=='closed')r.ctx.close().catch(()=>{});
      }
      teacher?.stop();
      meter.hidden=count.hidden=true;
      signal(-10);
      root.classList.remove('pcSpielen');
      action.textContent='Noch einmal';
      action.classList.remove('bc-stop');
      toggle.disabled=false;if(wahl)wahl.disabled=false;
      position(-1);
    }
    function cancel(r,why) {
      if(!r || r!==run)return;
      shutdown(r);
      bereit();
      state.textContent='Mikrofon aus';
      feedback.textContent=why;
      for(const {mark} of cells)mark.hidden=true;
      action.textContent='Erneut starten';
    }
    function explain(e) {
      if(!window.isSecureContext)return 'Öffne das Studio direkt über HTTPS. Hier ist kein Mikrofonzugriff möglich.';
      switch(e.name) {
        case 'NotAllowedError': case 'SecurityError':
          return 'Mikrofon nicht freigegeben. Erlaube es für diese Seite in den Browser-Einstellungen und starte erneut.';
        case 'NotFoundError': case 'DevicesNotFoundError':
          return 'Kein Mikrofon gefunden. Schliesse ein Mikrofon an und starte erneut.';
        case 'NotReadableError': case 'AbortError':
          return 'Das Mikrofon ist gerade nicht erreichbar. Schliesse andere Audio-Apps und versuche es erneut.';
      }
      return 'Hier ist kein Live-Timingcheck möglich. Öffne das Studio in einer aktuellen Version von Chrome, Safari oder Firefox.';
    }
    function metronome(r) {
      r.klicks=[];
      if(!enabled)return;
      const ctx=r.ctx;
      for(let i=-4;i<4*bars;i++) {
        if(i>=0&&(puls==='back'&&i%2===0||puls==='gap'&&i>=4))continue;
        // In den Klickpausen kann ein eigener Treffer kein Echo sein.
        if(i>=0)r.klicks.push(i*beat);
        const at=r.start+i*beat, osc=ctx.createOscillator(), gain=ctx.createGain();
        osc.frequency.value=i%4===0?1320:880;
        gain.gain.setValueAtTime(0,at);
        gain.gain.linearRampToValueAtTime(.11,at+.001);
        gain.gain.exponentialRampToValueAtTime(.0001,at+.046);
        osc.connect(gain);gain.connect(ctx.destination);
        osc.start(at);osc.stop(at+.048);
      }
    }
    function paint(r) {
      if(r!==run)return;
      if(!root.isConnected || (dialog && !dialog.open)){dispose();return;}
      if(document.hidden){pause();return;}
      const time=r.ctx.currentTime-r.start-r.output;
      if(training&&time>=0&&!r.frei){
        r.frei=true;
        root.classList.add('pcSpielen');
        if(root.classList.contains('pcOhne'))feedback.textContent='Dein Puls. Spiele bis zum Schluss weiter.';
      }
      if(r.record && time>=-gate-.05 && time<duration){
        r.record=false;
        recording.begin(r.stream);
      }
      const i=time<0?Math.floor(time/beat):Math.floor(time/step);
      if(r.current!==i){
        r.current=i;
        count.hidden=time>=0;
        if(!r.ohne||i<0){signal(i);teacher?.tick(i)}
        state.textContent=time < -4*beat?'Kurz still halten':time<0?'Einzählen':
          i>=pattern.length?'Auswertung …':'Spielen · '+(nummeriert?'Takt '+(firstBar+Math.floor(i/steps))+' · ':'')+r.hits.length+' erkannt';
        if(i>=0&&i<pattern.length&&!r.ohne)position(i);
        if(r!==run)return;
      }
      if(time>=0) {
        const epoch=Math.floor((time-r.capture-gate)/step);
        if(r.lastCount!==r.hits.length||r.epoch!==epoch){
          r.lastCount=r.hits.length;r.epoch=epoch;
          grade(r,time-r.capture,false);
        }
        if(ohr)akkorde(r,time-r.capture,time>=duration+r.capture+.12);
      }
      if(time>=duration+r.capture+.12) {
        // Pegel und Anschläge kommen geordnet über denselben Port. Bei einer
        // langsamen 3D-Ansicht kann das Bild schon hinter dem Ende liegen,
        // während der letzte Anschlag noch wartet (inkl. 18 ms Pegelfenster).
        if(r.node.port&&!(r.bis>=r.start+r.output+r.capture+duration+.022)){
          r.warteSeit??=performance.now();
          if(performance.now()-r.warteSeit>2500){
            cancel(r,'Die letzten Schläge kamen nicht vollständig an. Wiederhole die Runde ohne Bildhilfe.');
          }else r.frame=requestAnimationFrame(()=>paint(r));
          return;
        }
        shutdown(r,true);
        if(active===dispose&&!run&&root.isConnected)grade(r,duration,true);
      }else r.frame=requestAnimationFrame(()=>paint(r));
    }
    async function start() {
      try{onStart?.()}catch(_){}
      const continuing=nextBpm!==null;
      if(continuing){
        setTempo(nextBpm);
        nextBpm=null;
      }
      root.classList.remove('pcFertig');
      teacher?.prepare();
      bereit();
      const r={hits:[],rms:[],vorlauf:new Map(),ohne:root.classList.contains('pcOhne'),start:Infinity,record:recording?.arm(),griffe:[],ziele:[]};
      run=r;
      const alive=()=>r===run && root.isConnected && !document.hidden;
      for(const {mark} of cells)mark.hidden=true;
      details.hidden=true;details.open=false;
      state.textContent=continuing?'Mikrofon starten':'Mikrofon freigeben';
      action.classList.add('bc-stop');
      action.textContent='Stoppen';
      toggle.disabled=true;if(wahl)wahl.disabled=true;
      feedback.textContent=continuing?'Vier Schläge zählen das neue Tempo ein.':'Erlaube den Zugriff im Browser. Danach zählen vier Schläge ein.';
      try {
        const Audio=window.AudioContext||window.webkitAudioContext;
        if(!Audio||!navigator.mediaDevices||!navigator.mediaDevices.getUserMedia)throw Error('unsupported');
        const ctx=r.ctx=new Audio({latencyHint:'interactive'});
        const permission=navigator.mediaDevices.getUserMedia({
          video:false,audio:{echoCancellation:false,noiseSuppression:false,autoGainControl:false,channelCount:1,latency:.01}
        }).then(stream=>{
          if(!alive()){stopTracks(stream);return;}
          r.stream=stream;
          r.track=stream.getAudioTracks()[0];
          if(!r.track || r.track.readyState==='ended')throw new DOMException('Mikrofon','NotFoundError');
          r.lost=()=>cancel(r,'Mikrofon getrennt. Prüfe die Verbindung und starte erneut.');
          r.track.addEventListener('ended',r.lost);
        });
        function message(data) {
          if(run!==r)return;
          if(data.level!==undefined){
            level.style.transform='scaleX('+Math.min(1,Math.sqrt(data.level*2.5))+')';
            r.seen=true;
            r.bis=data.bis;
          }else{
            const t=data.at-r.start-r.output-r.capture;
            if(enabled&&t<-gate){
              const count=Math.round(t/beat);
              if(count>=-4&&count<=-1&&Math.abs(t-count*beat)<.09)r.vorlauf.set(count,t-count*beat);
            }
            if(t>=-gate && t<duration){r.hits.push(t);r.rms.push(data.rms)}
          }
        }
        // Freigabe und Audiokontext innerhalb derselben Nutzergeste starten.
        const [node]=await Promise.all([input(ctx,message),ctx.resume(),permission]);
        if(!alive()){cancel(r,'Unterbrochen. Starte erneut.');return;}
        if(ctx.state!=='running')await ctx.resume();
        if(!alive()){cancel(r,'Unterbrochen. Starte erneut.');return;}
        r.node=node;
        node.onprocessorerror=r.lost;
        r.source=ctx.createMediaStreamSource(r.stream);
        if(ohr){
          const an=r.analyser=ctx.createAnalyser();
          an.fftSize=Math.min(32768,2**Math.ceil(Math.log2(ctx.sampleRate*.58)));
          r.fenster=new Float32Array(an.fftSize);
          r.source.connect(an);an.connect(node);
        }else r.source.connect(node);
        node.connect(ctx.destination); // ausschliesslich Stille, niemals den Mikrofoneingang
        // Gemeldete Gerätelatenzen berücksichtigen. Bluetooth und manche
        // Mobilbrowser melden unvollständige oder ungenaue Werte.
        const cfg=r.track.getSettings ? r.track.getSettings() : {};
        r.capture=Math.min(.040,Math.max(0,Number(cfg.latency)||0));
        r.output=enabled?Math.min(.20,Math.max(0,(ctx.baseLatency||0)+(ctx.outputLatency||0))):0;
        r.start=ctx.currentTime+.45+4*beat;
        metronome(r);
        teacher?.follow({start:r.start,interval:step,staticView:!node.port||r.ohne,now:()=>ctx.currentTime-r.output});
        ctx.onstatechange=()=>{
          if(run===r && ctx.state!=='running')cancel(r,'Audio unterbrochen. Starte erneut, wenn dein Gerät bereit ist.');
        };
        r.timer=setTimeout(()=>{if(!r.seen)cancel(r,'Kein Mikrofonsignal. Prüfe die Gerätefreigabe und starte erneut.');},1700);
        meter.hidden=false;level.style.transform='scaleX(0)';
        feedback.textContent=stueck?'Spiele jedes farbige Feld. Bei Punkten nicht neu anschlagen.':ohr?'Farbfelder spielen. Bei Punkten pausieren.':'Einmal pro farbigem Feld klopfen. Bei Punkten pausieren.';
        paint(r);
      }catch(e){cancel(r,explain(e));}
    }
    function pause(){
      if(run)cancel(run,'Unterbrochen. Für einen neuen Durchlauf erneut starten.');
      teacher?.stop();recording?.pause();
    }
    function pagehide(){pause();recording?.discard();}
    function visibility(){if(document.hidden)pause();}
    const dialog=container.closest('dialog');
    const observer=new MutationObserver(()=>{if(!container.contains(root))dispose();});
    function dispose(){
      if(active!==dispose)return;
      active=null;
      observer.disconnect();
      document.removeEventListener('visibilitychange',visibility);
      window.removeEventListener('pagehide',pagehide);
      if(dialog)dialog.removeEventListener('close',dispose);
      if(run)shutdown(run);
      teacher?.dispose();recording?.discard();
      action.onclick=toggle.onclick=null;
      root.remove();
    }
    active=dispose;
    observer.observe(container,{childList:true});
    document.addEventListener('visibilitychange',visibility);
    window.addEventListener('pagehide',pagehide);
    if(dialog)dialog.addEventListener('close',dispose);
    action.onclick=()=>{if(run)cancel(run,'Der Durchlauf wurde gestoppt.');else start();};
  }
  function close(){if(active)active();}
  window.Beatcheck=Object.freeze({open,close,evaluate,input});
})();
