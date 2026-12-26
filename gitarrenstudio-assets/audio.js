/**
 * Sound – lokales Web Audio für die Übungsseite, alle Zeiten in Sekunden.
 * pad(symbol) spielt K T g S N X F E A D, click, accent oder n6 … n1 zusätzlich.
 * tone('n6', 3) spielt Saite 6 im 3. Bund, für n1 … n6 und Bund 0 … 5.
 * voice(index, onDone) und start(options) ersetzen die bisherige Wiedergabe.
 * Im Tipp-/Klickereignis aufrufen. Das Promise meldet den Start
 * (false bei Abbruch vor dem Start), Dekodierfehler werden abgewiesen.
 * stop() beendet auch ausstehende Aufrufe. now() nutzt die Uhr des Audiogeräts.
 * start({pattern, bpm, steps:8|12|16, rounds:1|…|Infinity, metronome, practice,
 *        onReady({start, interval}), onStep(index, round), onDone()})
 * pattern enthält Schritte inkl. "." für Pausen. Index und Runde ab null.
 * Bei practice zuerst vier Viertel (-4 … -1, Runde 0), dann ohne Vorspiel.
 * start ist der Zeitpunkt von Schritt 0. clicks(bool) schaltet das Metronom
 * auch im laufenden Takt. Der Einzähler bleibt immer hörbar.
 * backing:true legt beim Mitspielen die Begleitung (begleitung.js) auf dieselbe Uhr.
 */
(function () {
  'use strict';
  const notes = new Map(), voices = new Map(), playing = new Set();
  const chords = new Set(['E', 'A', 'D', ...Object.keys(SAITE)]);
  // Tab von hoher e nach tiefer E. Griffanzeige und Anschlag lesen dieselbe Tabelle.
  const tab=Object.freeze({E:'0002  ',A:'01220 ',D:'2320  '});
  const offen=[0,64,59,55,50,45,40];
  const farben=new Map();
  let anriss=null;
  let ctx, bus, transport, generation = 0, lastDamp = 0, serial = 0;
  let hold = null, pausendauer = 0;
  // Auch Atmung, Blick und Gesten beim Fortsetzen am selben Bild halten.
  const bewegungszeit = () => ((hold?.seit ?? performance.now()) - pausendauer) / 1000;
  function pauseBeenden() {
    if (!hold) return;
    pausendauer += performance.now() - hold.seit;
    hold = null;
  }

  function now() { return ctx ? ctx.currentTime : 0; }

  // An die Ausgabe im Lautsprecher annähern. Nicht alle Treiber melden eine Laufzeit.
  function audible() {
    if (hold) return hold.at;
    if(!ctx || ctx.state!=='running') return now();
    if(typeof ctx.getOutputTimestamp==='function'){
      const t=ctx.getOutputTimestamp();
      if(t.contextTime>0 && t.performanceTime>0){
        const clock=t.contextTime+(performance.now()-t.performanceTime)/1000;
        if(clock>=now()-.45 && clock<=now()+.025)return Math.min(now(),clock);
      }
    }
    return now()-Math.min(.3,(ctx.baseLatency||0)+(ctx.outputLatency||0));
  }

  // Erst aus einer echten Nutzergeste heraus erstellen und entsperren.
  function unlock() {
    if (!ctx || ctx.state === 'closed') {
      const Audio = window.AudioContext || window.webkitAudioContext;
      if (!Audio) throw new Error('Dieser Browser unterstützt keine Web-Audio-Wiedergabe.');
      ctx = new Audio({latencyHint: 'interactive'});
      farben.clear();
      anriss=null;
      holz.clear();
      bus = ctx.createGain();
      // Linear bis 0,76. Gleichzeitige Treffer oberhalb davon weich begrenzen,
      // ohne die zusätzliche Verzögerung eines Kompressors.
      const limiter = ctx.createWaveShaper();
      bus.gain.value = 0.25;
      const curve = new Float32Array(4097);
      for (let i = 0; i < curve.length; i++) {
        const x = (i - 2048) / 512, a = Math.abs(x);
        curve[i] = a <= 0.76 ? x : Math.sign(x) * (0.76 + 0.22 * Math.tanh((a - 0.76) / 0.22));
      }
      limiter.curve = curve;
      bus.connect(limiter);
      limiter.connect(ctx.destination);
    }
    return ctx.state === 'running' ? Promise.resolve() : ctx.resume();
  }

  async function decode(uri, label) {
    try {
      if (typeof uri !== 'string' || !/^data:audio\/(?:mpeg|wav);base64,/i.test(uri)) throw Error();
      const text = atob(uri.slice(uri.indexOf(',') + 1));
      const bytes = new Uint8Array(text.length);
      for (let i = 0; i < text.length; i++) bytes[i] = text.charCodeAt(i);
      // Älteres WebKit nutzt Callbacks. Chromium gibt zusätzlich ein Promise
      // zurück, dessen Fehler auch bei angegebenem Callback behandelt werden muss.
      return await new Promise((ok, fail) => {
        const result = ctx.decodeAudioData(bytes.buffer, ok, fail);
        if (result && typeof result.then === 'function') result.then(ok, fail);
      });
    } catch (_) {
      throw new Error('Audiodatei „' + label + '“ fehlt oder konnte nicht gelesen werden.');
    }
  }

  function sample(key, speech = false) {
    const cache = speech ? voices : notes;
    if (cache.has(key)) return cache.get(key);
    const custom=speech&&window.Unterricht?.clip(key);
    const src = custom ? 'data:audio/mpeg;base64,'+custom.audio : !speech ? (typeof key==='number'?window.AKUSTIK?.[key]:window.KLANG?.[key]) : key<36 ? window.STIMME?.[key] :
      key<46 ? window.LOB?.[key-36] : key<68 ? window.TIPPS?.[key-46]?.mp3 : key<73 ? window.NOTENSTIMME?.[key-68] :
      key<81 ? window.SOLOSTIMME?.[key-73]?.mp3 : key<133 ? window.PERCSTIMME?.[key-81] :
      key<141 ? window.SNAPSTIMME?.[key-133] : window.DRUMMINGSTIMME?.[key-141];
    const task = decode(src, speech ? 'Ansage ' + (key + 1) : key);
    cache.set(key, task);
    // Nur zwei der längeren Ansagen im Arbeitsspeicher behalten.
    if (speech && cache.size > 2) cache.delete(cache.keys().next().value);
    task.catch(() => { if (cache.get(key) === task) cache.delete(key); });
    return task;
  }

  function release(node, at, length = 0.022) {
    if (at >= node.fade || at >= node.end) return;
    node.fade = at;
    node.done = null;
    const gain = node.level.gain;
    if (at <= node.at) {
      // Noch nicht gestartete Noten dürfen bei Abbruch gar nicht erst erklingen.
      node.level.disconnect();
      node.src.stop(at);
    } else {
      gain.cancelScheduledValues(at);
      gain.setValueAtTime(node.volume * Math.min(1, (at - node.at) / 0.0005), at);
      gain.linearRampToValueAtTime(0, at + length);
      node.src.stop(at + length);
    }
  }

  // Leiser gezupfte Saiten haben einen weicheren Anschlag. Die drei
  // Klangfarben teilen sich ihre Filter, auch bei langen Wiederholungen.
  // Das Plektrum reisst härter an als die Kuppe: mehr Höhen, weniger Wärme.
  function klangfarbe(staerke,nr,plektrum){
    if(!staerke||!ctx.createBiquadFilter)return bus;
    const db=plektrum?(staerke<.75?4.6:6.4):staerke<.91?-3.2:staerke<1?-.9:.6;
    const pos=db+'/'+nr;
    if(!farben.has(pos)){
      const filter=ctx.createBiquadFilter();
      filter.type='highshelf';
      filter.frequency.value=plektrum?2300:3200;
      filter.gain.value=db;
      // Schmale Stereobreite wie vor dem Schallloch. Die Saiten bleiben
      // auch beim Zusammenlegen beider Kanäle auf dem Handy hörbar.
      if(ctx.createStereoPanner){
        const stereo=ctx.createStereoPanner();
        stereo.pan.value=(nr-3.5)*.055;
        filter.channelCountMode='explicit';
        filter.channelCount=2;
        filter.connect(stereo);
        stereo.connect(bus);
      }else filter.connect(bus);
      farben.set(pos,filter);
    }
    return farben.get(pos);
  }

  // Kurzes Klicken der Plektrumkante auf dem Draht, 14 ms gefiltertes
  // Rauschen. Fester Startwert, damit jeder Schlag gleich beginnt.
  function kante(){
    if(anriss)return anriss;
    const sr=ctx.sampleRate,n=Math.round(.014*sr),b=ctx.createBuffer(1,n,sr),d=b.getChannelData(0);
    let z=71,alt=0;
    for(let i=0;i<n;i++){
      z=z*16807%2147483647;
      const r=z/1073741823.5-1;
      d[i]=.5*(r-alt)*Math.exp(-i/(.0032*sr))*Math.min(1,i/(.0004*sr));
      alt=r;
    }
    return anriss=b;
  }

  // Eine eigene akustische Aufnahme pro Tonhöhe. Bei fehlendem Zusatzpaket
  // bleibt die bestehende Bank mit den sechs offenen Saiten spielbar.
  async function saite(nr,bund){
    const midi=offen[nr]+bund;
    if(window.AKUSTIK?.[midi]){
      try{return {buffer:await sample(midi),rate:1,nr}}
      catch(_){/* Einzelne Aufnahme beschädigt. Offene Saite transponieren. */}
    }
    return {buffer:await sample('n'+nr),rate:2**(bund/12),nr};
  }
  // Vier getrennte Mikrofonaufnahmen pro Schlag, im Kreis gespielt.
  const holz = new Map();
  const koerper = {K:true,T:true,g:true,N:true,S:true,X:true};
  let mix=window.KORPUS_STUDIO?'studio':'natur';
  try{if(localStorage.getItem('aban.korpus.v1')==='natur')mix='natur'}catch(_){}
  function klang(wahl){
    if(wahl==='natur'||wahl==='studio'&&window.KORPUS_STUDIO){
      if(wahl!==mix)holz.clear();
      mix=wahl;
      try{localStorage.setItem('aban.korpus.v1',mix)}catch(_){}
    }
    return mix;
  }
  function holzbank(key) {
    if(!holz.has(key)) {
      const gruppe=mix==="studio"?window.KORPUS_STUDIO:window.KORPUS;
      const task=Promise.all(gruppe[key].map(wave=>decode(wave,key)))
        .then(takes=>({takes,pos:0}));
      holz.set(key,task);
      task.catch(()=>{if(holz.get(key)===task) holz.delete(key)});
    }
    return holz.get(key);
  }
  async function laden(key,bund=0,lupe=false,vergleich=false){
    // Eigene Korpusschläge ersetzen nur die entsprechende Spielart.
    // Pads, Unterricht, Stücke und Zeitlupe benutzen dieselbe Aufnahme.
    if(!vergleich && window.Eigenklang && /^[KTgSN]$/.test(key)){
      const buffer=await window.Eigenklang.ton(key,ctx);
      if(buffer)return [{buffer,rate:1}];
    }
    if(window.KORPUS?.[key]?.length && ctx.createBuffer)return [{bank:await holzbank(key),rate:1}];
    if(tab[key]&&(lupe||window.AKUSTIK)){
      return Promise.all(Array.from(tab[key].trimEnd(),(f,i)=>saite(i+1,Number(f))).reverse());
    }
    const note=SAITE[key];
    if(note)return [await saite(note.string,note.fret)];
    if(/^n[1-6]$/.test(key))return [await saite(Number(key[1]),bund)];
    return [{buffer:await sample(key),rate:1}];
  }
  // Dasselbe Zeitfenster wie die Greifhand. Beim letzten Tap hält sie
  // den Akkord noch, auch wenn der Abschlag schon länger zurückliegt.
  const saitenabstand=.015;
  function griffzeit(davor,zu,gap){
    const strich=(tab[davor]?.trimEnd().length||1)-1;
    const frei=Math.max(0,gap-strich*saitenabstand-.005);
    const vorlauf=Math.min(zu==='X'?.10:.014,frei*.27);
    return {duration:Math.max(.001,Math.min(.29,gap*.79,frei-vorlauf)),vorlauf};
  }
  // Relativ zum nächsten Abschlag. Eine freigegebene Saite verstummt
  // beim Abheben, eine offene beim Aufsetzen der neuen Fingerkuppe.
  // Bleibt sie frei oder gegriffen, schwingt sie bis zum Daumen weiter.
  function loesezeit(von,zu,nr,gap,davor=von){
    if(!tab[von]||!tab[zu]||!Number.isInteger(nr)||nr<1||nr>6)return 0;
    const alt=tab[von][nr-1],neu=tab[zu][nr-1];
    const anschlag=Math.max(0,tab[zu].trimEnd().length-nr)*saitenabstand;
    if(von===zu||alt==='0'&&neu==='0')return anschlag;
    const [ab,auf]=window.Links?.kontakt?.(von,zu,nr)??[.14,neu===' '?1:.84];
    const phase=alt==='0'?auf:ab;
    // Bei Am nach D liegt auf der fünften Saite keine Kuppe. Den Bass
    // bis zur ersten D-Saite ausblenden, damit kein D/A stehen bleibt.
    if(phase===1)return neu===' '?-Math.min(.022,gap*.5):anschlag;
    const {duration,vorlauf}=griffzeit(davor,zu,gap);
    return -vorlauf-(1-phase)*duration;
  }
  // Beim Anschlag das Lösen bereits mitplanen. Auch bei kurzem
  // Audiovorlauf kann die Hand lange vor dem nächsten Ton abheben.
  function folgegriff(t,slot,date){
    const muster=t.pattern;
    let davor=muster[slot%muster.length],zeit=date(slot);
    for(let i=slot+1;i<t.total&&i<=slot+muster.length;i++){
      const key=muster[i%muster.length];
      if(key==='.')continue;
      if(tab[key])return {key,at:date(i),gap:date(i)-zeit,davor};
      if(key==='K'||key==='S'||key==='X'||SAITE[key])break;
      davor=key;zeit=date(i);
    }
  }
  function anschlag(key,noten,at,staerke=1,{damp=true,zeitlupe=false,folge}={}){
    // Erst die Basssaite, zuletzt die hohe e. Nur der erste Ton dämpft
    // den vorherigen Griff, die übrigen Saiten schwingen gemeinsam weiter.
    const schritt=zeitlupe?.060:saitenabstand;
    noten.forEach(({buffer,rate,nr,bank},i)=>{
      if(bank)buffer=bank.takes[bank.pos++%bank.takes.length];
      const pegel=noten.length>1?[0,.34,.37,.40,.42,.44,.45][nr]:nr?.82:1;
      const ton=play(key,buffer,at+i*schritt,pegel*staerke,{rate,damp:damp&&i===0,nr,staerke});
      if(folge){
        ton.wechsel=folge.at;
        release(ton,folge.at+loesezeit(key,folge.key,nr,folge.gap,folge.davor));
      }
    });
  }

  function play(key, buffer, at, volume = 1, {done = null, rate = 1, damp = true, loop = false, nr, staerke, plektrum = false} = {}) {
    const src = ctx.createBufferSource(), level = ctx.createGain();
    const node = {src, level, at, volume, done, nr, end: at + buffer.duration / rate, fade: Infinity,
                  vorgabe: key==='voice'||!!nr||chords.has(key), chord: chords.has(key), damp: damp && (chords.has(key) || key === 'K' || key === 'S' || key === 'X')};
    src.buffer = buffer;
    src.loop = loop;
    src.playbackRate.value = rate;
    src.connect(level);
    level.connect(nr?klangfarbe(staerke,nr,plektrum):bus);
    level.gain.setValueAtTime(0, at);
    level.gain.linearRampToValueAtTime(volume, at + 0.0005);
    src.onended = () => {
      src.disconnect();
      level.disconnect();
      playing.delete(node);
      if (node.done) node.done();
    };
    src.start(at);
    // Ein Pad kann zeitlich vor einem schon vorausgeplanten Schlag liegen.
    for (const other of playing) {
      // Beim vorbereiteten Wechsel hat jede Saite bereits ihr eigenes Ende.
      if (node.damp && other.chord && other.at <= at && other.wechsel!==at) {
        // Bei Saitenwechsel etwas Resonanz mitnehmen, auf derselben
        // Saite den vorigen Ton schon mit dem nächsten Anschlag lösen.
        const wechsel=nr&&other.nr&&nr!==other.nr;
        release(other,at,wechsel?.064:.022);
      }
      if (node.chord && other.damp && other.at > at && other.fade > other.at) release(node, other.at);
    }
    playing.add(node);
    return node;
  }

  function stop() {
    generation++;
    if (transport) clearTimeout(transport.timer);
    transport = null;
    if (window.Begleitung) window.Begleitung.stop();
    const at = now();
    for (const node of playing) {
      // Sonst würde beim nächsten Start noch der alte Ton ausblenden.
      if (hold) node.level.disconnect();
      release(node, at, 0.014);
    }
    pauseBeenden();
  }

  // Nur im geführten Unterricht. Die Audiouhr und damit alle bereits
  // geplanten Schläge und Ansagen halten an derselben Stelle an.
  async function setPaused(pause) {
    if (pause) {
      if (hold || !ctx) return;
      hold = {at:audible(), seit:performance.now()};
      if (transport) clearTimeout(transport.timer);
      await ctx.suspend();
    } else if (hold) {
      const saved = hold;
      await ctx.resume();
      if (hold !== saved) return; // Inzwischen beendet oder Teil gewechselt.
      pauseBeenden();
      if (saved.next) saved.next();
      else if (transport?.start != null) pump(transport);
    }
  }

  async function hit(symbol, bund=0, amTon) {
    if (hold) return false;
    const token = generation, order = ++serial;
    const [, noten] = await Promise.all([unlock(), laden(symbol,bund)]);
    if (token !== generation) return false;
    // Beim ersten Tipp können verschiedene MP3s in anderer Reihenfolge fertig werden.
    if (chords.has(symbol) && order < lastDamp) return false;
    if (chords.has(symbol) || symbol === 'K' || symbol === 'S' || symbol === 'X') lastDamp = Math.max(lastDamp, order);
    const at=now()+.002;
    anschlag(symbol,noten,at,1,{damp:order>=lastDamp});
    if(amTon)amTon(at);
    return true;
  }

  // Ein Griff zum Vorhören, von der tiefsten gespielten Saite aufwärts.
  // Aus derselben lokalen Bank wie Toncheck, Unterricht und Zeitlupe.
  async function griff(tab) {
    if (!/^[x0-5]{6}$/.test(tab)) return false;
    stop();
    const id=generation;
    const teile=Array.from(tab,(b,i)=>b==='x'?null:saite(6-i,+b)).filter(Boolean);
    const [,noten]=await Promise.all([unlock(),Promise.all(teile)]);
    if(id!==generation)return false;
    const at=now()+.018;
    noten.forEach(({buffer,rate,nr},i)=>{
      const t=at+i*.024;
      release(play('griff',buffer,t,.37,{rate,nr}),t+1.15,.08);
    });
    return true;
  }
  // Freie Übestelle. Alle Saiten und die Antwortpause auf einer Audiouhr
  // planen, auch wenn der Browser beim ersten Laden mehrere Töne dekodiert.
  async function vorspiel(folge, klicks = [], schleife = null) {
    stop();
    const id = generation;
    const bereit = unlock();
    const stimmen = await Promise.all(folge.map(e => {
      if(e.schlag)return laden(e.schlag);
      // Aufwärts von der hohen e-Saite aus. Das gespeicherte Griffbild
      // und die Reihenfolge einzelner, frei gewählter Töne nicht ändern.
      const reihe=typeof e.auf==='boolean'?[...e.griff].sort(([a],[b])=>e.auf?a-b:b-a):e.griff;
      return Promise.all(reihe.map(([nr,bund])=>saite(nr,bund)));
    }));
    const klick = klicks.length ? await sample('click') : null;
    await bereit;
    if (id !== generation) return null;
    const start = now()+.055;
    // Die nächste Runde mit denselben Puffern einplanen. Die Grenze
    // liegt auf der Audiouhr und ist unabhängig von der Bildrate.
    function spielen(ab){
      if(id!==generation||ab<now()-.020)return false;
      for (const [i,e] of folge.entries()) {
        const griff = stimmen[i];
        if(e.schlag){anschlag(e.schlag,griff,ab+e.zeit);continue}
        const tempo=Number.isFinite(e.tempo)?Math.max(.25,Math.min(2,e.tempo)):1;
        const kraft=Number.isFinite(e.pegel)?Math.max(0,Math.min(1.3,e.pegel)):(.91+.07*(i%4===0));
        const farbe=e.anschlag??(Number.isFinite(e.pegel)?kraft:.97);
        griff.forEach(({buffer,rate,nr},j) => {
          const at=ab+e.zeit+.015*j/tempo;
          const pegel=kraft/Math.sqrt(griff.length);
          const ton=play('vorlage',buffer,at,pegel,{rate,nr,staerke:farbe,damp:false,plektrum:!!e.plektrum});
          if(e.plektrum&&ctx.createBuffer)play('kante',kante(),at,.16*pegel,{damp:false});
          release(ton,Math.max(at+.026,ab+(e.enden?.[nr]??e.bis)-.02),griff.length>1?.044:.03);
        });
      }
      for (const zeit of klicks) play('click',klick,ab+zeit,.42,{damp:false});
      return true;
    }
    if(schleife)schleife.anlegen=spielen;
    spielen(start);
    return start;
  }

  function pad(symbol,amTon) { return hit(symbol,0,amTon); }

  async function tone(symbol, frets, amTon) {
    if (!/^n[1-6]$/.test(symbol) || !Number.isInteger(frets) || frets < 0 || frets > 5) {
      throw new Error('Bitte Saite n1 bis n6 und Bund 0 bis 5 wählen.');
    }
    return hit(symbol, frets, amTon);
  }

  async function voice(index, onDone, onReady) {
    if (!Number.isInteger(index) || index < 0) throw new Error('Ungültige Nummer der Ansage.');
    stop();
    const token = generation;
    const [, buffer] = await Promise.all([unlock(), sample(index, true)]);
    if (token !== generation) return false;
    const at=now()+.035;
    play('voice', buffer, at, 1, {done: () => {
      if (generation !== token || !onDone) return;
      // Ein kurz vor der Pause eingetroffenes Tonende erst danach ausführen.
      if (hold) hold.next = onDone;
      else onDone();
    }});
    if(onReady)onReady(index,at,buffer.duration);
    return true;
  }

  function clickFor(t, event) {
    const {slot, at} = event;
    const count = slot < 0;
    if(count&&t.numbers){
      if(!event.tick){
        const {buffer,rate}=t.numbers[slot+4];
        event.tick=play('voice',buffer,at,1,{rate});
      }
      return;
    }
    if (!count && slot % (t.steps / 4)) return;
    const gap=t.pulse==='gap'&&Math.floor(slot/t.steps)%2===1;
    const skip=t.pulse==='back'&&slot%(t.steps/2)===0;
    if (!count && (!t.metronome||gap||skip)) {
      if (event.tick) release(event.tick, now(), 0.007);
      event.tick = null;
    } else if (!event.tick) {
      const key = slot === -4 || slot % t.steps === 0 ? 'accent' : 'click';
      // Platz für den Anschlag auf der Zahl lassen. Der Einzähler und
      // der Klick zum alleinigen Mitspielen behalten ihren Pegel.
      const gewicht = koerper[t.pattern[slot % t.pattern.length]] ? .57 : 1;
      event.tick = play(key, t.bank[key], at, count ? 1.85 : t.practice ? 1.45 : gewicht*.49);
    }
  }

  function clicks(enabled) {
    const t = transport;
    if (!t) return;
    t.metronome = Boolean(enabled);
    for (const event of t.pending) {
      if (event.at > now()) clickFor(t, event);
    }
  }

  // Noten auf der Audio-Uhr vorausplanen. Die Oberfläche bekommt die Schritte
  // erst an der jeweiligen Zeitgrenze. Kein Aufsummieren von Timerfehlern.
  function gewicht(key,slot,steps){
    const viertel=steps/4;
    // Die Zahl trägt den Puls, auf „tri“ und „o“ bleibt Luft. Die
    // Positionen der Finger und die Zeitpunkte der Schläge bleiben exakt.
    if(key==='g')return steps===12 && slot%3===1 ? .90 : 1;
    if(koerper[key])return slot%steps===0?1.04:slot%viertel===0?1:.88;
    if(SAITE[key])return slot%viertel===0?1.08:slot%(viertel/2)===0?.95:.84;
    return tab[key]?(slot%steps===0?1.04:slot%viertel===0?1:.92):1;
  }
  // Die zweite Gitarre läuft auf derselben Uhr wie die sichtbare Hand.
  // Beim Abbruch greift die gemeinsame Ausblende auch für vorgemerkte Töne.
  function zweiteGitarre(t,slot,at){
    for(const {note,level,dur,delay} of t.arrangement[slot%t.arrangement.length]){
      const {buffer,rate}=t.instrument.get(note);
      const start=at+delay;
      const node=play('duett',buffer,start,level,{rate,damp:false,nr:note<51?6:5,staerke:.86});
      const beat=t.treppe?t.treppe.stufe(slot).interval*t.steps/4:t.beat;
      const ende=at+dur*beat;
      release(node,Math.max(start+.018,ende-.045),.045);
    }
  }
  async function begleitbank(t,arrangement,backing){
    const midi=Object.keys(window.AKUSTIK||{}).map(Number);
    if(!midi.length || t.practice || (!arrangement && !backing))return;
    const saiten=new Map();
    if(!arrangement){
      await Promise.all(midi.map(async m=>saiten.set(m,await sample(m).catch(()=>null))));
      t.saiten=saiten;
      return;
    }
    const noten=new Set(arrangement.flat().map(e=>e.note));
    await Promise.all(Array.from(noten,async note=>{
      for(const m of [...midi].sort((a,b)=>Math.abs(a-note)-Math.abs(b-note))){
        const buffer=await sample(m).catch(()=>null);
        if(buffer){saiten.set(note,{buffer,rate:2**((note-m)/12)});return}
      }
      throw Error('Die Aufnahmen der zweiten Gitarre fehlen.');
    }));
    t.instrument=saiten;
    t.arrangement=arrangement;
  }
  function pump(t) {
    if (transport !== t) return;
    const time = now();
    const {start, interval, beat, pattern, total, pending} = t;
    const date = slot => start + (slot < 0 ? slot*beat : t.treppe ? t.treppe.zeit(slot) : slot*interval);
    // Nach längerer Hintergrunddrosselung ohne Schwall veralteter Treffer fortfahren.
    if (time - date(t.next) > 0.25) {
      const slot = t.treppe && time >= start ? t.treppe.slot(time-start)
        : Math.floor((time - start) / (time < start ? beat : interval));
      t.next = Math.min(total, Math.max(t.next, slot));
    }
    // Kurze Vorführungen und Tests vollständig im Audiothread vorplanen.
    // So gehen bei langsamen 3D-Bildern keine schnellen Einzelnoten verloren.
    const horizon=total===Infinity ? time+4 : Infinity;
    while (t.next < total && date(t.next) <= horizon) {
      const slot = t.next++, at = date(slot);
      const event = {slot, at};
      pending.push(event);
      if (at < time - 0.045) continue;
      clickFor(t, event);
      if (slot >= 0 && !t.practice) {
        if(t.arrangement) zweiteGitarre(t,slot,at);
        const key = pattern[slot % pattern.length];
        if (key !== '.') {
          const weight=gewicht(key,slot+t.offset,t.steps);
          const folge=tab[key]&&t.bank[key].length>1?folgegriff(t,slot,date):null;
          anschlag(key,t.bank[key],at,weight,{folge});
        }
      }
    }
    // Auch bei einer Pause im Ladevorgang steht der Einzähler schon bereit.
    if (hold) return;
    const heard=audible();
    while (pending.length && pending[0].at <= heard + 0.0005) {
      const {slot, at} = pending.shift();
      if ((!pending.length || pending[0].at > heard + 0.0005) && t.onStep) {
        t.onStep(slot < 0 ? slot : slot % pattern.length, slot < 0 ? 0 : Math.floor(slot / pattern.length));
        if (transport !== t) return;
      }
    }
    if (heard >= date(total)) {
      transport = null;
      if (t.onDone) t.onDone();
      return;
    }
    const wake = pending.length ? pending[0].at : date(t.next);
    t.timer = setTimeout(() => pump(t), Math.max(2, Math.min(25, (wake - heard) * 1000 - 3)));
  }

  // Die Begleitung und die Schläge verwenden dieselbe Audio-Uhr. Nur die
  // ausgewählten zwei Takte kopieren und an den Schnittkanten kurz abblenden.
  function loopSong({buffer,offset},at,duration){
    if(!Number.isFinite(offset)||offset<0||offset+duration>buffer.duration){
      throw new Error('Die zwei Takte passen nicht mehr in die Datei.');
    }
    const rate=buffer.sampleRate, n=Math.floor(duration*rate);
    const first=Math.floor(offset*rate);
    const clip=ctx.createBuffer(Math.min(2,buffer.numberOfChannels),n,rate);
    const edge=Math.ceil(.004*rate);
    for(let channel=0;channel<clip.numberOfChannels;channel++){
      const output=clip.getChannelData(channel);
      output.set(buffer.getChannelData(channel).subarray(first,first+n));
      for(let i=0;i<edge;i++){
        output[i]*=i/edge;
        output[n-1-i]*=i/edge;
      }
    }
    const node=play('song',clip,at,.78,{rate:clip.duration/duration,loop:true});
    node.end=Infinity;
  }

  // Kurze Zählwörter auf den hörbaren Beginn und das gewählte Tempo ausrichten.
  function numberClip(buffer,id,beat){
    const wave=buffer.getChannelData(0), hz=buffer.sampleRate;
    let a=0,b=wave.length;
    while(a<b&&Math.abs(wave[a])<.008)a++;
    while(b>a&&Math.abs(wave[b-1])<.005)b--;
    if(b<=a)throw Error('Der Einzähler enthält keinen Ton.');
    const first=Math.max(0,a-Math.ceil(.009*hz)),end=Math.min(wave.length,b+Math.ceil(.02*hz));
    const cut=ctx.createBuffer(1,end-first,hz);
    cut.copyToChannel(wave.subarray(first,end),0);
    return {buffer:cut,id,offset:first/hz,rate:Math.max(1,cut.duration/(beat*.94))};
  }

  async function start({pattern, bpm, offset = 0, steps = 8, rounds = 1, metronome = false, song = null, countIn = false, pulse = 'all',
                        practice = false, vergleich = false, backing = false, arrangement = null, bandPattern = null, treppe = null, ansetzen = false, onStep, onDone, onReady}) {
    if (typeof pattern !== 'string' || !/^[KTgSNXFEAD0-6.]+$/.test(pattern) ||
        ![8, 12, 16].includes(steps) || !Number.isFinite(bpm) || bpm <= 0 || bpm > 1200 ||
        !(rounds === Infinity || (Number.isSafeInteger(rounds) && rounds > 0))) {
      throw new Error('Bitte Rhythmus, Tempo, Taktteilung und Wiederholungen prüfen.');
    }
    stop();
    const token = generation;
    // Zum direkten Hörvergleich spielt die erste Gitarre allein.
    if(vergleich)backing=false;
    const bank = Object.create(null), keys = new Set(['accent', 'click']);
    if (!practice) for (const key of pattern) if (key !== '.') keys.add(key);
    const t = {pattern, steps, offset, metronome, pulse, practice, onStep, onDone, bank, pending: [],
               treppe,
               next: practice||countIn ? -4 : 0, total: rounds * pattern.length};
    transport = t;
    try {
      await Promise.all([unlock(), begleitbank(t,song?null:arrangement,!song && backing), ...Array.from(keys, async key => { bank[key] = key==='accent'||key==='click' ? await sample(key) : await laden(key,0,false,vergleich); })]);
      if (token !== generation) return false;
      t.beat = 60 / bpm;
      t.interval = t.beat * 4 / steps;
      if(countIn){
        const ids=[154,155,156,157];
        t.numbers=await Promise.all(ids.map(async id=>numberClip(await sample(id,true),id,t.beat)));
        if (token !== generation) return false;
      }
      // Vor dem ersten Snap muss die Kuppe an die Saite, bevor sie zieht.
      // Einzählen und Auftaktpausen liefern schon Vorlauf auf derselben Uhr.
      const erster = pattern.search(/[^.]/);
      // Die sichtbare Hand braucht aus der Ruhepose Zeit zum Ansetzen.
      // Pads und Mitspieltests behalten ihre direkte Reaktion.
      const anlauf = pattern[erster] === 'X' ? .36 : ansetzen ? .215 : 0;
      const vorlauf = !practice && !countIn && erster >= 0
        ? Math.max(.045, anlauf - erster * t.interval) : .045;
      t.start = now() + vorlauf + (practice||countIn ? 4 * t.beat : 0);
      if(song&&rounds===Infinity&&!practice)loopSong(song,t.start,t.interval*pattern.length);
      pump(t);
      // Begleitung nur beim Mitspielen: nie im Takt-Test (Mikrofon) und nie über einem Song.
      if (backing && !song && !practice && window.Begleitung) {
        if (!arrangement) window.Begleitung.plan({saiten:t.saiten, pattern:bandPattern||pattern, probe:!!bandPattern, steps, start:t.start, interval:t.interval, total:t.total}, ctx, bus);
      }
      if (onReady) onReady({start:t.start, interval:t.interval, steps, offset, numbers:t.numbers});
      return token === generation;
    } catch (error) {
      if (token !== generation) return false;
      stop();
      throw error;
    }
  }

  // Beim langsamen Abschlag die einzelnen Saiten auf derselben Uhr
  // vorplanen. Vierfacher Abstand, die Tonhöhe bleibt erhalten.
  async function strike(symbol,delay,onReady){
    stop();
    const token=generation;
    const [,noten]=await Promise.all([unlock(),laden(symbol,0,true)]);
    if(token!==generation)return;
    const at=now()+delay+.035;
    anschlag(symbol,noten,at,1,{zeitlupe:true});
    onReady(at);
  }

  function spieltVor(){
    if(!playing.size)return false;
    const t=now();
    for(const node of playing)if(node.vorgabe&&node.at<=t&&node.end>t)return true;
    return false;
  }
  window.Sound = Object.freeze({klang,tab, griffzeit, loesezeit, gewicht, unlock, griff, vorspiel, spieltVor, pad, tone, stop, voice, start, now, audible, clicks, setPaused, strike,
    bewegungszeit, paused:()=>hold!==null, clearVoices:()=>voices.clear()});
})();
