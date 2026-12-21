/* Lange Takes mit derselben Anschlagerkennung wie im Einzelunterricht.
   Die Audiouhr zählt durch. Ein Treffer gehört genau einer Taktposition. */
window.Buehnencheck=(()=>{
  'use strict';
  const key=window.Schueler?.key('aban.buehne.v1')||'aban.buehne.v1';
  const puls={voll:'Viertel',back:'Nur 2 und 4',pause:'2 Takte mit, 2 ohne',eins:'Nur die Eins',frei:'Nur Einzählen'};
  const klar={K:'Kick',T:'Tap',S:'Slap',N:'Snare',X:'Snap',g:'Leiser Tap',E:'Em',A:'Am',D:'D'};
  const lied=i=>['asphalt','mondbucht','stromschnellen','asphalt','stromschnellen','mondbucht','feuerfalter','nachtfahrt'][i];
  const deckel=(n,a,b)=>Math.max(a,Math.min(b,n));
  function median(v){
    const s=v.slice().sort((a,b)=>a-b),n=s.length;
    return n?(s[(n-1)>>1]+s[n>>1])/2:null;
  }
  function klick(i,art){
    return i<0||art==='voll'||art==='back'&&i%2===1||art==='eins'&&i%4===0||art==='pause'&&i%16<8;
  }
  function serie(r){
    return r&&Number.isInteger(r.nr)&&MEISTER[r.nr]&&[8,16,32].includes(r.laenge)&&
      ['mic','pad'].includes(r.quelle)&&[20,30,50].includes(r.grenze)&&Object.hasOwn(puls,r.puls)&&
      typeof r.blind==='boolean'&&Number.isInteger(r.bpm)&&r.bpm>=40&&r.bpm<=140;
  }
  let historie=[];
  try{
    const alt=JSON.parse(localStorage.getItem(key));
    if(Array.isArray(alt))historie=alt.filter(r=>serie(r)&&Number.isFinite(r.zeit)&&Number.isFinite(r.quote)&&Number.isFinite(r.streuung));
  }catch{}
  function gleich(a,b){return ['nr','quelle','bpm','laenge','grenze','puls','blind'].every(k=>a[k]===b[k])}
  const tag=t=>new Date(t).toLocaleDateString('sv-SE');
  function folgetag(r,zahl){
    const d=new Date(r.zeit);
    d.setDate(d.getDate()+zahl);
    return tag(d);
  }
  // Eine bestandene Stelle erst an einem anderen Tag in einen längeren Abstand setzen.
  function empfehlung(nr){
    const heute=tag(Date.now()),offen=[];
    for(let i=0;i<MEISTER.length;i++){
      const alle=historie.filter(x=>x.nr===i),r=alle.at(-1);
      if(!r||tag(r.zeit)===heute)continue;
      const tage=new Set();
      for(const x of alle.reverse()){
        if(!gleich(r,x))continue;
        if(!x.sicher)break;
        tage.add(tag(x.zeit));
      }
      const faellig=folgetag(r,[1,1,3,7,14][Math.min(tage.size,4)]);
      if(faellig<=heute)offen.push({nr:i,faellig,grund:r.sicher?'Aus dem Gedächtnis · '+r.bpm+' BPM':'Noch einmal · '+r.laenge+' Takte'});
    }
    return offen.sort((a,b)=>a.faellig.localeCompare(b.faellig))[0]||{nr,grund:'Bühnencheck · Ausdauer'};
  }
  function stelle(index,schritte){
    const v=schritte/4;
    return (index>=schritte?'B':'A')+' · '+(1+Math.floor(index%schritte/v))+({2:['',' und'],3:['',' te',' le'],4:['',' e',' und',' a']})[v][index%v];
  }
  function auswerten(cfg,zeiten,vorlauf=[]){
    const {nr,bpm,laenge,grenze,quelle}=cfg,l=MEISTER[nr],folge=l.a+l.b,n=l.a.length;
    const schritt=240/bpm/n,pattern=folge.repeat(laenge/2);
    // Ein Klick-Echo im Einzähler und in der Aufnahme ist kein Leistungstest.
    const nullpunkt=median(vorlauf);
    if(quelle==='mic'&&vorlauf.length>=3&&Math.max(...vorlauf)-Math.min(...vorlauf)<.025&&
      zeiten.filter(t=>{const i=Math.round(t*bpm/60);return i>=0&&i<4*laenge&&klick(i,cfg.puls)&&Math.abs(t-i*60/bpm-nullpunkt)<.025}).length>=Math.max(2,zeiten.length*.55))
      return {fehler:'Der Einzähler ist im Mikrofon zu hören. Nimm Kopfhörer und spiel erst nach der Vier.'};
    const {result,extra}=Beatcheck.evaluate(pattern,schritt,zeiten);
    const werte=result.filter(x=>x.delta!==null).map(x=>1000*x.delta);
    if(werte.length<.50*result.length||extra.length>werte.length*.50)
      return {fehler:werte.length?'Zu wenige eindeutige Einsätze. Prüfe Lautstärke und Tempo.':'Kein Anschlag erkannt. Prüfe den Eingang oder versuche die Tippfläche.'};
    const mitte=median(werte),streuung=Math.round(median(werte.map(x=>Math.abs(x-mitte))));
    const takte=Array.from({length:laenge},()=>({gut:0,gesamt:0,extra:0,werte:[]}));
    const orte=new Map();
    for(const {index,delta} of result){
      const t=takte[Math.floor(index/n)],i=index%folge.length;
      if(!orte.has(i))orte.set(i,{index:i,frueh:0,spaet:0,fehlt:0,werte:[]});
      const ort=orte.get(i);
      t.gesamt++;
      if(delta==null){ort.fehlt++;continue}
      const ms=delta*1000;
      t.werte.push(ms);ort.werte.push(ms);
      if(Math.abs(ms)<=grenze+1e-6)t.gut++;
      else if(ms<0)ort.frueh++;
      else ort.spaet++;
    }
    for(const x of extra)takte[deckel(Math.floor(x/(n*schritt)),0,laenge-1)].extra++;
    const gesamt=result.length,gut=takte.reduce((s,x)=>s+x.gut,0);
    const quote=Math.round(100*gut/(gesamt+extra.length));
    const erste=takte.slice(0,laenge/4).flatMap(t=>t.werte),letzte=takte.slice(-laenge/4).flatMap(t=>t.werte);
    const drift=Math.min(erste.length,letzte.length)>=gesamt/8?Math.round(median(letzte)-median(erste)):null;
    const ort=[...orte.values()].map(x=>({...x,zahl:Math.max(x.frueh,x.spaet,x.fehlt)}))
      .sort((a,b)=>b.zahl-a.zahl||b.fehlt-a.fehlt)[0];
    const versatz=streuung<13&&Math.abs(mitte)>grenze&&werte.length>=gesamt*.9;
    const problem=ort.zahl>=Math.max(2,laenge/4);
    const sicher=!problem&&gut/(gesamt+extra.length)>=.95&&streuung<=grenze*.55&&drift!==null&&Math.abs(drift)<=grenze;
    let rat,fokus=ort.index,grund;
    if(versatz){
      grund='Gleichmässiger Versatz';
      rat='Prüfe die Verzögerung mit Kabelkopfhörern. Halte deine Bewegung zunächst bei.';
    }else if(problem){
      const fehlt=ort.fehlt===ort.zahl,frueh=ort.frueh===ort.zahl;
      grund=stelle(fokus,n)+' · '+klar[folge[fokus]]+' '+ort.zahl+' von '+laenge/2+' Mal '+(fehlt?'verpasst':frueh?'früh':'spät');
      rat=fehlt?'Beginne einen Schlag davor. Sprich die Unterteilung bis zum nächsten Einsatz mit.':
        frueh?'Lass die Pause davor stehen. Zähle sie laut und lande erst dann auf dem Feld.':
        'Bereite die Hand schon auf dem vorherigen Schlag vor. Verkürze den Weg zum Anschlag.';
    }else if(drift!==null&&Math.abs(drift)>grenze){
      grund='Am Ende '+Math.abs(drift)+' ms '+(drift<0?'früher':'später');
      rat='Spiele die letzten zwei Takte mit Viertelpuls im Fuss. Lass den letzten Anschlag vor der Eins ausklingen.';
    }else if(extra.length){
      grund=extra.length+(extra.length===1?' zusätzlicher Anschlag':' zusätzliche Anschläge');
      rat='Dämpfe das Nachklingen und lass die Pausen frei. Bei Übersprechen helfen Kopfhörer.';
    }else if(sicher){
      grund='Der Puls hält über '+laenge+' Takte';
      rat='Spiele jetzt zur zweiten Gitarre. Versuche den gleichen Puls morgen ohne vorheriges Anhören.';
    }else{
      grund='Abstände festigen';
      rat='Spiele zuerst nur die Hauptschläge. Ergänze dann die Zwischenschläge mit kleinerer Bewegung.';
    }
    const eintrag={...cfg,zeit:Date.now(),quote,streuung,drift,sicher,grund};
    return {eintrag,takte,gesamt,gut,extra:extra.length,mitte:Math.round(mitte),rat,fokus:problem&&!versatz?fokus:null};
  }
  function oeffnen(root,nr,tempo,api){
    const pop=root.closest('dialog'),l=MEISTER[nr],n=l.a.length,folge=l.a+l.b;
    const vorher=historie.filter(x=>x.nr===nr),letzte=vorher.at(-1);
    let aktiv=null,probe=false;
    const box=document.createElement('div');
    box.className='lang';
    box.innerHTML=`
      <div class="lgKopf"><div><small></small><h3></h3></div><button type="button" data-id="demo"><svg><use href="#play"/></svg>Hören</button></div>
      <div class="lgMuster" aria-label="A und B im Wechsel"></div>
      <div class="lgHinweis"></div>
      <form class="lgWahl">
        <label>Takte<select name="laenge"><option>8</option><option>16</option><option>32</option></select></label>
        <label>Tempo · BPM<input type="number" min="40" max="140" step="1" name="bpm" required inputmode="numeric"></label>
        <label>Im Puls<select name="grenze"><option value="50">±50 ms</option><option value="30">±30 ms</option><option value="20">±20 ms</option></select></label>
        <label>Klick<select name="puls"></select></label>
        <label class="lgCheck"><input type="checkbox" name="blind">Ohne Bildhilfe spielen</label>
        <p class="lgAlt"></p>
        <div class="lgStart"><button type="submit" value="mic"><svg><use href="#mic"/></svg>Gitarre messen</button><button type="submit" value="pad">Mit Tippen</button></div>
        <p class="lgInfo">Vier Schläge zählen ein. Spiele A und B im Wechsel. Kopfhörer verhindern Echos. Nur die Einsatzzeiten zählen. Ton und Schlagart bleiben offen.</p>
      </form>
      <div class="lgLauf" hidden>
        <div class="lgPuls" aria-hidden="true"><b>1</b><b>2</b><b>3</b><b>4</b></div>
        <div class="lgStand" role="status"></div>
        <div class="lgMeter" aria-hidden="true"><i></i></div>
        <button data-id="pad">Hier tippen · auch Leertaste</button>
        <button data-id="stopp">Abbrechen</button>
      </div>
      <div class="lgMeldung" role="status"></div>
      <div class="lgErgebnis" hidden></div>
      <details class="lgHilfe"><summary>Legende und Messung</summary><p></p><p>Die Toleranz gilt für jeden Einsatz. Die Quote zählt Treffer geteilt durch alle Sollschläge und zusätzliche Anschläge. Die Streuung ist der mittlere absolute Abstand vom eigenen Median (MAD). Der Trend vergleicht das letzte Viertel des Takes mit dem ersten.</p>
      <p>Für die Wiederholung zählen mindestens 95 % im Fenster, Streuung bis 55 % der Toleranz und ein Trend innerhalb dieser Toleranz. Das sind Übeziele. Geräteverzögerungen können die Zeiten verschieben.</p>
      <p>Vergleiche gelten für dasselbe Profil, Tempo, Klickmuster, Taktzahl, Zeitfenster, Bildhilfe und dieselbe Eingabeart. Nur Ergebnisse bleiben im Browser. Es wird kein Ton gespeichert.</p></details>`;
    root.replaceChildren(box);
    const find=s=>box.querySelector(s),taste=s=>find('[data-id="'+s+'"]');
    const form=find('form'),f=form.elements,muster=find('.lgMuster'),status=find('.lgStand'),live=find('.lgLauf');
    const result=find('.lgErgebnis'),hinweis=find('.lgHinweis'),meldung=find('.lgMeldung'),demo=taste('demo');
    const add=(node,tag,text,cls)=>{
      const el=document.createElement(tag);
      if(cls)el.className=cls;
      if(text!=null)el.textContent=text;
      node.append(el);return el;
    };
    const vorzeichen=x=>(x>0?'+':'')+x;
    find('.lgKopf small').textContent='Übung '+String(nr+1).padStart(2,'0')+'   /   Ausdauer';
    find('h3').textContent=l.title;
    find('.lgHilfe p').textContent=[...new Set(folge.replaceAll('.',''))].map(k=>k+' = '+klar[k]).join(' · ')+'. Punkte sind Pausen.';
    const zellen=[];
    for(const [name,pattern] of [['A',l.a],['B',l.b]]){
      const line=add(muster,'div');
      add(line,'b',name);
      for(let i=0;i<4;i++){
        const beat=add(line,'span');
        for(const k of pattern.slice(i*n/4,(i+1)*n/4)){
          const z=add(beat,'i',k==='.'?'·':k);
          if(k!=='.'){z.dataset.note=k;z.title=klar[k]}
          zellen.push(z);
        }
      }
    }
    for(const [key,text] of Object.entries(puls))add(f.puls,'option',text).value=key;
    f.laenge.value=letzte?.laenge||16;f.grenze.value=letzte?.grenze||30;
    f.bpm.value=letzte?.bpm||deckel(tempo,40,140);f.puls.value=letzte?.puls||'back';f.blind.checked=!!letzte?.blind;
    const neu=quelle=>({nr,quelle,laenge:+f.laenge.value,grenze:+f.grenze.value,puls:f.puls.value,blind:f.blind.checked,bpm:+f.bpm.value});
    function stand(){
      const cfg=neu(letzte?.quelle||'mic'),sec=Math.round(240*cfg.laenge/cfg.bpm);
      hinweis.textContent=serie(cfg)?'A + B   × '+cfg.laenge/2+'   ·   '+Math.floor(sec/60)+':'+String(sec%60).padStart(2,'0')+' min   ·   '+puls[cfg.puls]:'Wähle 40 bis 140 BPM.';
      const alt=vorher.filter(x=>gleich(cfg,x)).at(-1);
      find('.lgAlt').textContent=alt?(tag(Date.now())!==tag(alt.zeit)?'Heute neu prüfen · ':'Letzter Take · ')+(alt.quelle==='mic'?'Mikrofon':'Tippen')+' · '+alt.quote+' % · '+alt.grund:l.focus;
    }
    stand();
    form.oninput=stand;
    function leuchten(i){
      zellen.forEach((z,j)=>z.classList.toggle('lgAn',i>=0&&j===i%folge.length));
    }
    function hoerende(){
      if(!probe)return;
      probe=false;Sound.stop();leuchten(-1);
      demo.innerHTML='<svg><use href="#play"/></svg>Hören';
    }
    demo.onclick=async()=>{
      if(probe){hoerende();return}
      if(aktiv||!form.reportValidity())return;
      probe=true;demo.textContent='Stopp';
      try{
        await Sound.start({pattern:folge,bpm:+f.bpm.value,steps:n,metronome:true,onStep:leuchten,onDone:hoerende});
      }catch{hoerende();meldung.textContent='Die Hörprobe konnte nicht starten.'}
    };
    function ausgabe(daten){
      if(daten.fehler){meldung.textContent=daten.fehler+' Kein Wert gespeichert.';return}
      const {eintrag:r,takte,gesamt,gut,extra,rat,fokus,mitte}=daten;
      const bisher=vorher.filter(x=>gleich(x,r)).slice(-5);
      const alt=bisher.at(-1);
      historie.push(r);historie=historie.slice(-256);vorher.push(r);
      try{localStorage.setItem(key,JSON.stringify(historie))}catch{meldung.textContent='Das Ergebnis gilt nur für diese Sitzung.'}
      api.gemessen();
      result.replaceChildren();result.hidden=false;
      form.hidden=muster.hidden=demo.hidden=true;
      hinweis.textContent=(r.quelle==='mic'?'Mikrofon':'Tippen')+'  ·  '+r.bpm+' BPM  ·  '+puls[r.puls]+'  ·  ±'+r.grenze+' ms';
      const zeile=add(result,'div',null,'lgZahlen');
      for(const [a,b] of [[r.quote+' %','Im Takt'],[r.streuung+' ms','Streuung'],[r.drift==null?'–':vorzeichen(r.drift)+' ms','Trend']]){
        const x=add(zeile,'div');add(x,'b',a);add(x,'small',b);
      }
      const graf=add(result,'div',null,'lgDiagramm');
      graf.style.gridTemplateColumns='repeat('+Math.min(16,r.laenge)+',1fr)';
      const wert=add(result,'p',null,'lgLesen');
      wert.role='status';
      const knoepfe=takte.map((t,i)=>{
        const anteil=t.gut/(t.gesamt+t.extra);
        const knopf=add(graf,'button');
        knopf.type='button';
        const balken=add(knopf,'i');
        balken.style.height=Math.max(2,anteil*44)+'px';
        if(anteil!==1)balken.className='lgFehler';
        add(knopf,'small',i+1);
        const mittel=median(t.werte);
        const text='Takt '+(i+1)+' ('+(i%2?'B':'A')+') · '+t.gut+'/'+t.gesamt+' im Puls'+(t.extra?' · '+t.extra+' extra':'')+
          (mittel==null?'':' · Median '+vorzeichen(Math.round(mittel))+' ms');
        knopf.setAttribute('aria-label',text);knopf.title=text;
        knopf.onclick=()=>{
          for(const k of knoepfe)k.setAttribute('aria-pressed',String(k===knopf));
          wert.textContent=text;
          zeigen.textContent=(i%2?'B':'A')+' mit Daniel üben';
          zeigen.onclick=()=>api.zeigen(i%2?'b':'a',uebtempo);
        };
        return knopf;
      });
      wert.textContent=gut+' von '+gesamt+' im Puls · '+extra+' extra · Median '+vorzeichen(mitte)+' ms';
      add(result,'small','Tippe für Details auf einen Takt. Minus bedeutet früh, Plus spät.');
      if(alt){
        add(result,'p','Gleicher Test · '+[...bisher,r].map(x=>x.quote+' %').join(' → ')+(r.streuung===alt.streuung?'':' · Streuung '+vorzeichen(r.streuung-alt.streuung)+' ms'),'lgVergleich');
      }
      const feedback=add(result,'div',null,'lgRat');
      add(feedback,'b',r.grund);
      add(feedback,'p',rat);
      const uebtempo=Math.max(30,Math.round(r.bpm*.85));
      const knopfzeile=add(result,'div',null,'lgStart');
      const zeigen=add(knopfzeile,'button');
      const takt=fokus==null?'ab':fokus<n?'a':'b';
      zeigen.textContent=r.sicher?'Ins Stück':(takt==='ab'?'Beide Takte':takt.toUpperCase())+' · '+uebtempo+' BPM';
      zeigen.onclick=()=>r.sicher?api.spiel(lied(nr)):api.zeigen(takt,uebtempo);
      const nochmal=add(knopfzeile,'button','Neu prüfen');
      nochmal.onclick=()=>start(r.quelle);
      const zurueck=add(result,'button','Einstellungen ändern','lgZurueck');
      zurueck.onclick=()=>{zuruecksetzen();stand();f.laenge.focus()};
      pop.scrollTop=0;
    }
    function zuruecksetzen(){
      demo.hidden=form.hidden=muster.hidden=false;
      result.hidden=live.hidden=true;
      box.classList.remove('lgBlind','lgSpielt');
      leuchten(-1);
      meldung.textContent='';
    }
    function ende(r,text=''){
      if(aktiv!==r)return;
      aktiv=null;
      cancelAnimationFrame(r.frame);
      clearTimeout(r.timeout);
      r.stream?.getTracks().forEach(t=>t.stop());
      if(r.node?.port){r.node.port.onmessage=null;r.node.port.close()}
      else if(r.node)r.node.onaudioprocess=null;
      r.node?.disconnect();r.source?.disconnect();
      if(r.ctx&&r.ctx.state!=='closed')r.ctx.close().catch(()=>{});
      zuruecksetzen();
      meldung.textContent=text;
    }
    function einsatz(r,t){
      if(!Number.isFinite(t))return;
      if(t< -r.gate){
        const i=Math.round(t/r.beat);
        if(i>=-4&&i<0&&Math.abs(t-i*r.beat)<.09)r.vorlauf.set(i,t-i*r.beat);
      }else if(t<r.dauer)r.hits.push(t);
    }
    function tippen(){
      const r=aktiv;
      if(!r||r.cfg.quelle!=='pad'||!r.beginn)return;
      const t=r.ctx.currentTime-r.beginn-r.aus;
      if(t< -r.gate||t-r.letzter<.050)return;
      r.letzter=t;einsatz(r,t);
      taste('pad').textContent=r.cfg.blind?'Getippt':'Getippt · '+r.hits.length;
    }
    const keydown=e=>{
      if(aktiv?.cfg.quelle==='pad'&&e.code==='Space'){
        e.preventDefault();
        if(!e.repeat)tippen();
      }
    };
    taste('pad').onpointerdown=e=>{if(e.button===0)tippen()};
    taste('pad').onclick=e=>{if(e.detail===0)tippen()};
    taste('stopp').onclick=()=>{if(aktiv)ende(aktiv,'Abgebrochen. Kein Wert gespeichert.')};
    const pulse=[...find('.lgPuls').children],meter=find('.lgMeter i');
    function bild(r){
      if(aktiv!==r)return;
      if(document.hidden||!pop.open||!root.contains(box)){ende(r);return}
      const t=r.ctx.currentTime-r.beginn-r.aus;
      const i=Math.floor(t/r.beat),schritt=Math.floor(t/r.beat*n/4);
      if(r.pos!==schritt){
        r.pos=schritt;
        const blind=t>=0&&r.cfg.blind;
        const takt=Math.floor(i/4);
        box.classList.toggle('lgBlind',blind);
        leuchten(blind?-1:schritt);
        pulse.forEach((x,j)=>x.classList.toggle('lgAn',j===(i+4)%4));
        status.textContent=t<0?(i< -4?'Bereit':'Einzählen · '+(i+5)):t>=r.dauer?'Auswertung …':
          blind?'Im eigenen Puls weiterspielen':(takt%2?'B':'A')+' · Takt '+(takt+1)+' / '+r.cfg.laenge+
          (r.cfg.puls==='pause'&&takt%4>=2?' · ohne Klick':'');
        if(r.cfg.quelle==='pad')meter.style.width=deckel(t/r.dauer*100,0,100)+'%';
      }
      if(t>=r.dauer+r.ein+.12){
        if(!r.node?.port||r.bis>=r.beginn+r.aus+r.ein+r.dauer+.022){
          ende(r);ausgabe(auswerten(r.cfg,r.hits,[...r.vorlauf.values()]));return;
        }
        if(t>r.dauer+2.6){ende(r,'Das Ende war unvollständig. Kein Wert gespeichert.');return}
      }
      r.frame=requestAnimationFrame(()=>bild(r));
    }
    async function start(quelle){
      if(aktiv)return;
      const cfg=neu(quelle);
      if(!serie(cfg))return;
      hoerende();zuruecksetzen();
      const beat=60/cfg.bpm,mic=quelle==='mic';
      const r=aktiv={cfg,beat,hits:[],vorlauf:new Map(),letzter:-Infinity,bis:0,dauer:4*beat*cfg.laenge,
        gate:Math.min(.21,Math.max(.074,.66*4*beat/n)),ein:0,aus:0};
      const stop=text=>ende(r,text);
      form.hidden=demo.hidden=true;live.hidden=false;taste('pad').hidden=mic;
      box.classList.add('lgSpielt');meter.style.width='0%';
      taste('pad').textContent='Hier tippen · auch Leertaste';
      status.textContent=mic?'Mikrofon freigeben':'Bereit';
      pop.scrollTop=0;
      try{
        const ctx=r.ctx=new (window.AudioContext||window.webkitAudioContext)({latencyHint:'interactive'});
        const an=ctx.resume();
        if(mic){
          if(!navigator.mediaDevices?.getUserMedia){an.catch(()=>{});stop('Das Mikrofon ist nicht verfügbar. Mit Tippen kannst du direkt üben.');return}
          const erlaubt=navigator.mediaDevices.getUserMedia({video:false,audio:{
            echoCancellation:false,noiseSuppression:false,autoGainControl:false,channelCount:1,latency:.01
          }}).then(stream=>{
            if(aktiv!==r){stream.getTracks().forEach(t=>t.stop());return}
            r.stream=stream;
            const track=stream.getAudioTracks()[0];
            if(!track||track.readyState==='ended')throw Error('Mikrofon');
            r.ein=deckel(Number(track.getSettings?.().latency)||0,0,.04);
            track.addEventListener('ended',()=>stop('Mikrofon getrennt.'),{once:true});
          });
          const node=Beatcheck.input(ctx,msg=>{
            if(aktiv!==r||!r.beginn)return;
            if(msg.level!==undefined){
              r.bis=msg.bis;
              meter.style.width=Math.min(100,Math.sqrt(msg.level*2.5)*100)+'%';
            }else einsatz(r,msg.at-r.beginn-r.aus-r.ein);
          });
          const [processor]=await Promise.all([node,an,erlaubt]);
          if(aktiv!==r)return;
          r.node=processor;
          processor.onprocessorerror=()=>stop('Audio unterbrochen. Kein Wert gespeichert.');
          r.source=ctx.createMediaStreamSource(r.stream);
          r.source.connect(processor);processor.connect(ctx.destination);
          r.timeout=setTimeout(()=>{if(!r.bis)stop('Kein Mikrofonsignal. Prüfe die Eingabe.')},2000);
        }else await an;
        if(aktiv!==r)return;
        r.aus=deckel((ctx.baseLatency||0)+(ctx.outputLatency||0),0,.2);
        r.beginn=ctx.currentTime+.32+4*beat;
        for(let i=-4;i<4*cfg.laenge;i++){
          if(!klick(i,cfg.puls))continue;
          const at=r.beginn+i*beat,ton=ctx.createOscillator(),gain=ctx.createGain();
          ton.frequency.value=i%4===0?1175:784;
          gain.gain.setValueAtTime(0,at);
          gain.gain.linearRampToValueAtTime(.095,at+.0015);
          gain.gain.exponentialRampToValueAtTime(.0001,at+.038);
          ton.connect(gain);gain.connect(ctx.destination);ton.start(at);ton.stop(at+.04);
        }
        ctx.onstatechange=()=>{if(ctx.state!=='running')stop('Audio unterbrochen. Kein Wert gespeichert.')};
        bild(r);
      }catch(e){stop(e.name==='NotAllowedError'?'Mikrofon nicht freigegeben. Mit Tippen kannst du direkt üben.':'Audio konnte nicht starten. Prüfe das Eingabegerät.')}
    }
    form.onsubmit=e=>{e.preventDefault();start(e.submitter?.value==='mic'?'mic':'pad')};
    const pause=()=>{hoerende();if(aktiv)ende(aktiv,'Unterbrochen. Kein Wert gespeichert.')};
    const sicht=()=>{if(document.hidden)pause()};
    const entfernt=new MutationObserver(()=>{if(!root.contains(box)||!pop.open)schliessen()});
    function schliessen(){
      pause();entfernt.disconnect();
      document.removeEventListener('keydown',keydown,true);
      document.removeEventListener('visibilitychange',sicht);
      window.removeEventListener('pagehide',pause);
    }
    entfernt.observe(root,{childList:true});entfernt.observe(pop,{attributes:true,attributeFilter:['open']});
    document.addEventListener('keydown',keydown,true);
    document.addEventListener('visibilitychange',sicht);
    window.addEventListener('pagehide',pause);
  }
  return Object.freeze({oeffnen,auswerten,empfehlung,lied});
})();
