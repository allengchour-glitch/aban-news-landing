/* Mikrofon des Einzelunterrichts. Beatcheck meldet Flanken mit der Audiouhr.
   Nur solange der Schüler spielt, lesen wir ein kurzes Fenster im Browser.
   Der Audiocontext gehört dem Unterricht und wird hier nie geschlossen. */
window.FokusOhr=(()=>{
  'use strict';
  const saiten={E:'tiefe E-Saite',A:'A-Saite',D:'D-Saite',G:'G-Saite',H:'H-Saite',e:'hohe e-Saite'};
  const leer=()=>({abbruch:false,anzahl:0,akkord:'?',saite:'',cents:null,hz:null,treffer:0,quote:0,zeiten:[],hinweis:''});
  const abbruch=()=>({...leer(),abbruch:true,hinweis:'Das Zuhören wurde unterbrochen.'});

  const normal=[40,45,50,55,59,64];
  const noten=['C','Cis','D','Dis','E','F','Fis','G','Gis','A','B','H'];
  // Gehörter Ton und gewählte Zielsaite sind getrennt. Das Mikrofon
  // allein kann zwei gleich hohe Töne auf verschiedenen Saiten nicht unterscheiden.
  function stimmton(hz,{stimmung,kammerton,saite}={}){
    if(!Number.isFinite(hz)||hz<65||hz>510)return null;
    const a=Number.isFinite(kammerton)&&kammerton>=430&&kammerton<=450?kammerton:440;
    const werte=Array.isArray(stimmung)&&stimmung.length===6&&
      normal.every((_,i)=>Number.isInteger(stimmung[i])&&stimmung[i]>=0&&stimmung[i]<=127)?stimmung:normal;
    const ton=69+12*Math.log2(hz/a),midi=Math.round(ton);
    let index=0;
    if(Number.isInteger(saite)&&saite>=1&&saite<=6)index=6-saite;
    else for(let i=1;i<6;i++){
      if(Math.abs(ton-werte[i])<Math.abs(ton-werte[index]))index=i;
    }
    const zielMidi=werte[index],nr=6-index,name=noten[zielMidi%12];
    const beschreibung=nr===6?'tiefe '+name:nr===1?'hohe '+name.toLowerCase():name;
    return {hz,midi,note:noten[midi%12],oktave:Math.floor(midi/12)-1,nr,saite:beschreibung+'-Saite',
      zielHz:a*2**((zielMidi-69)/12),zielMidi,cents:Math.round((ton-zielMidi)*100)||0};
  }

  // Nicht überlappende Fenster. Ein zusätzlicher Anschlag in einer Pause
  // vermindert die Quote ebenso wie ein fehlender Anschlag.
  function timing(antwort,soll){
    const delta=[];
    soll.forEach((zeit,i)=>{
      const fenster=Math.min(.165,.46*(zeit-(soll[i-1]??-1)),.46*((soll[i+1]??Infinity)-zeit));
      let nah=Infinity;
      for(const ist of antwort.zeiten)if(Math.abs(ist-zeit)<Math.abs(nah))nah=ist-zeit;
      if(Math.abs(nah)<=fenster)delta.push(nah);
    });
    const n=antwort.treffer=delta.length;
    antwort.quote=n/Math.max(soll.length,antwort.anzahl);
    if(!n)return 'Versuch zuerst nur den ersten Anschlag genau auf der Eins.';
    if(n<soll.length)return 'Ich höre '+n+' von '+soll.length+' Einsätzen im Zeitfenster. Zähl die leisen Zwischenräume mit.';
    if(n<antwort.anzahl)return 'Ich höre zusätzliche Anschläge. Lass die Hand in den Pausen knapp an den Saiten vorbeigehen.';
    if(n>1&&delta.every(d=>d>.065||d<-.065)){
      if(delta.every(d=>d>0))return 'Deine Einsätze kommen etwas spät an. Mit Bluetooth kann das auch am Gerät liegen.';
      if(delta.every(d=>d<0))return 'Du bist etwas vor dem Puls. Warte einen Augenblick länger auf die Eins.';
    }
    return 'Alle geplanten Einsätze lagen im Zeitfenster.';
  }

  function auswerten(r){
    const a={...leer(),...r.ton,zeiten:r.zeiten,anzahl:r.zeiten.length};
    if(r.typ==='stimmen'){
      if(a.cents===null)a.hinweis='Ich brauche einen klaren Einzelton. Dämpfe die übrigen Saiten und lass eine leere Saite klingen.';
      else {
        a.anzahl=Math.max(1,a.anzahl);
        a.treffer=a.quote=Number(Math.abs(a.cents)<=5);
        a.hinweis='Der Ton für die '+a.saite+(a.quote?' liegt im Stimmbereich.':
          ' liegt etwa '+Math.abs(a.cents)+' Cent zu '+(a.cents>0?'hoch. Stimm vorsichtig tiefer.':'tief. Stimm vorsichtig höher.'));
      }
      return a;
    }
    if(!a.anzahl){
      a.hinweis='Ich habe keinen klaren Anschlag gehört. Spiel noch einmal nah am Mikrofon.';
      return a;
    }
    const erkannt=r.griffe.filter(k=>k!=='?');
    if(r.typ==='frei'||r.mitGriffen)a.griffe=r.griffe.slice();
    const fehler=erkannt.find(k=>k!==r.ziel);
    a.akkord=(r.typ==='akkord'?fehler:null)||erkannt.at(-1)||'?';
    if(a.akkord!=='?')Object.assign(a,{saite:'',cents:null,hz:null});
    if(r.soll.length)a.hinweis=timing(a,r.soll);
    if(r.typ==='akkord'){
      const ohr=window.AkkordOhr;
      if(!Object.hasOwn(ohr.griffe,r.ziel)){
        a.quote=0;
        a.hinweis='Für diesen Griff kann ich nur das Timing prüfen. Lass alle gegriffenen Saiten einzeln klingen.';
      }else if(a.akkord==='?'||fehler){
        a.quote=0;
        a.hinweis=a.akkord==='?'?'Den Akkord höre ich noch nicht deutlich. Lass die Saiten länger klingen.':
          'Das klingt nach '+ohr.name(a.akkord)+'. '+ohr.tipp(r.ziel,a.akkord);
      }else{
        if(!r.soll.length){a.treffer=erkannt.length;a.quote=erkannt.length/a.anzahl}
        a.hinweis='Ich höre '+ohr.name(a.akkord)+'. '+a.hinweis;
      }
    }
    if(!a.hinweis)a.hinweis=a.akkord!=='?'?'Das klingt nach '+window.AkkordOhr.name(a.akkord)+'.':
      a.saite?'Der Ton liegt bei der Stimmung für die '+a.saite+'.':'Ich höre die Anschläge. Lass einen Griff etwas länger stehen.';
    return a;
  }

  function create(ctx){
    const rate=ctx.sampleRate;
    let sitzung=null,runde=null;
    function aktiv(){
      return !!sitzung?.quelle&&sitzung.track.readyState!=='ended'&&ctx.state==='running';
    }
    function beenden(wert){
      if(!runde)return;
      const r=runde;runde=null;
      clearInterval(r.timer);clearTimeout(r.wache);
      r.puffer.fill(0);r.lang?.fill(0);
      r.resolve(wert);
    }
    function freigeben(stream){
      for(const t of stream?.getTracks()||[])t.stop();
    }
    function stop(){
      const s=sitzung;
      sitzung=null;
      beenden(abbruch());
      if(!s)return;
      clearTimeout(s.timer);
      document.removeEventListener('visibilitychange',s.versteckt);
      window.removeEventListener('pagehide',stop);
      s.track?.removeEventListener('ended',stop);
      if(s.knoten?.port)s.knoten.port.onmessage=null;
      if(s.knoten)s.knoten.onaudioprocess=s.knoten.onprocessorerror=null;
      for(const node of [s.quelle,s.analyse,s.knoten])node?.disconnect();
      freigeben(s.mikro);
      s.abbrechen(new DOMException('Zuhören beendet.','AbortError'));
    }
    function melden(r,zeit,info={}){
      try{r.onTon?.({saite:'',hz:null,cents:null,akkord:'?',zeit,...info})}catch{}
    }
    function anschlag(s,{at}){
      const r=runde;
      if(s!==sitzung||!r||!Number.isFinite(at))return;
      // Beim Akkord erreicht der Abschlag die letzte Saite bis zu 75 ms
      // nach der ersten. Es ist dennoch nur ein Einsatz.
      const zeit=at-r.start;
      if(zeit<0||zeit>=r.dauer||zeit-(r.zeiten.at(-1)??-1)<(r.mitGriffen?.105:.072))return;
      // Schwebungen ausklingender Akkorde lösen gelegentlich eine neue kurze
      // Flanke aus. Nur bei tatsächlichem Energieanstieg mitzählen. Der
      // Höhenanteil lässt leise Taps über einem klingenden Bass passieren.
      const p=r.puffer,k=p.length-Math.round((ctx.currentTime-at)*rate);
      const vor=Math.round(rate*.050),nach=Math.round(rate*.016);
      if(k>vor&&k+nach<=p.length){
        s.analyse.getFloatTimeDomainData(p);
        let alt=0,neu=0,hochAlt=0,hochNeu=0;
        for(let j=k-vor;j<k;j++){alt+=p[j]**2;hochAlt+=(p[j]-p[j-1])**2}
        for(let j=k;j<k+nach;j++){neu+=p[j]**2;hochNeu+=(p[j]-p[j-1])**2}
        if(neu/nach<alt/vor*2.15&&hochNeu/nach<hochAlt/vor*2.6)return;
        // Beim Abdämpfen erzeugt die letzte Schwingung kurz viele Höhen.
        // Ein neuer Anschlag hinterlässt auch nach der ersten Flanke Energie.
        if(alt/vor>.0018**2&&neu/nach<alt/vor){
          let rest=0;
          const ab=Math.round(rate*.004);
          for(let j=k+ab;j<k+nach;j++)rest+=p[j]**2;
          if(rest/(nach-ab)<Math.min(.0018**2,alt/vor*.01))return;
        }
      }
      r.zeiten.push(zeit);
      if(r.typ==='rhythmus')melden(r,zeit);
    }
    // Für leise Aufschläge über ausklingendem Bass zusätzlich das kurze
    // Streifgeräusch messen. Die zweite Differenz betont hohe Frequenzen.
    function aufschlaege(r,zeit){
      const p=r.puffer, n=Math.round(rate*.004), schritt=n/rate;
      r.bis=Math.max(r.bis,zeit-(p.length-2*n-2)/rate);
      while(r.bis+5*schritt<=zeit&&r.bis<r.dauer){
        const t=r.bis,k=p.length-Math.round((zeit-t)*rate);
        r.bis+=schritt;
        if(t-(r.zeiten.at(-1)??-1)<(r.mitGriffen?.105:.072)||k<10*n+2||k+5*n>p.length)continue;
        let vorher=0,max=0,nachher=0,pegel=0;
        for(let start=k-10*n;start<k+3*n;start+=n){
          let energie=0;
          for(let i=start;i<start+n;i++)energie+=(p[i]-2*p[i-1]+p[i-2])**2;
          if(start<k){vorher+=energie;max=Math.max(max,energie)}
          else nachher+=energie;
        }
        if(nachher<3*n*(.00015*(48000/rate)**2)**2||nachher<12*(.07*vorher+.3*max))continue;
        // Abgeschnittene Tonenden liefern ebenfalls kurz Hochtonenergie.
        for(let i=k+3*n;i<k+5*n;i++)pegel+=p[i]*p[i];
        if(pegel<2*n*.0018**2)continue;
        r.zeiten.push(t);
        if(r.typ==='rhythmus')melden(r,t);
        if(runde!==r)return;
      }
    }
    function start(){
      if(aktiv())return Promise.resolve(true);
      if(sitzung&&!sitzung.quelle)return sitzung.promise;
      stop();
      if(document.hidden||!navigator.mediaDevices?.getUserMedia)return Promise.reject(Error('Das Mikrofon ist hier nicht verfügbar.'));
      const s=sitzung={};
      const abgebrochen=new Promise((_,reject)=>{
        s.abbrechen=reject;
        s.timer=setTimeout(()=>reject(Error('Keine Mikrofonfreigabe erhalten.')),15000);
      });
      s.versteckt=()=>{if(document.hidden)stop()};
      document.addEventListener('visibilitychange',s.versteckt);
      window.addEventListener('pagehide',stop);
      async function verbinden(){
        const anfrage=navigator.mediaDevices.getUserMedia({video:false,audio:{
          channelCount:1,autoGainControl:false,echoCancellation:false,noiseSuppression:false
        }}).then(stream=>{
          if(sitzung!==s){freigeben(stream);return}
          s.mikro=stream;s.track=stream.getAudioTracks()[0];
          if(!s.track||s.track.readyState==='ended')throw Error('Kein aktives Mikrofon gefunden.');
          s.track.addEventListener('ended',stop);
        });
        const detektor=window.Beatcheck.input(ctx,msg=>anschlag(s,msg)).then(node=>{
          if(sitzung!==s){node.disconnect();return}
          s.knoten=node;node.onprocessorerror=stop;
        });
        await Promise.all([anfrage,detektor,ctx.resume()]);
        if(sitzung!==s||ctx.state!=='running')throw Error('Die Audioverbindung wurde unterbrochen.');
        s.analyse=ctx.createAnalyser();
        s.analyse.fftSize=Math.min(32768,2**Math.ceil(Math.log2(rate*.58)));
        s.quelle=ctx.createMediaStreamSource(s.mikro);
        s.quelle.connect(s.analyse);s.analyse.connect(s.knoten);
        s.knoten.connect(ctx.destination); // Beatcheck gibt ausschliesslich Stille aus.
        clearTimeout(s.timer);
        return true;
      }
      s.promise=Promise.race([abgebrochen,verbinden()]).catch(e=>{if(sitzung===s)stop();throw e});
      return s.promise;
    }
    function messen(r){
      if(runde!==r)return;
      if(!aktiv()){stop();return}
      const zeit=ctx.currentTime-r.start;
      if(zeit<0)return;
      const fertig=zeit>=r.dauer+.055;
      sitzung.analyse.getFloatTimeDomainData(r.puffer);
      // Bei 96 oder 192 kHz ist der Web-Audio-Ringpuffer kürzer als die
      // für tiefe Griffe benötigte Beobachtungszeit. Kurzfenster ergänzen.
      const p=r.lang||r.puffer;
      if(r.lang){
        const sprung=Math.min(p.length,Math.round(zeit*rate)-r.gelesen);
        r.gelesen=Math.round(zeit*rate);
        if(sprung>0){
          p.copyWithin(0,sprung);
          if(sprung>r.puffer.length)p.fill(0,p.length-sprung);
          const n=Math.min(sprung,r.puffer.length);
          p.set(r.puffer.subarray(-n),p.length-n);
        }
      }
      if(r.typ!=='stimmen')aufschlaege(r,zeit);
      if(runde!==r)return;
      if(r.typ!=='rhythmus'||r.mitGriffen){
        // Keine Tonhöhen aus Daniels Vorspiel übernehmen. Der Stimmer
        // bestätigt einen Ton erst nach zwei unabhängigen Messzeitpunkten.
        if(r.pitch&&zeit>.10&&zeit<=r.dauer){
          const messung=r.pitch(r.puffer);
          // Die Live-Anzeige erhält auch stark verstimmte Töne und Stille.
          // Für Unterricht und Sprachkorrektur bleibt das enge Fenster bestehen.
          const ziel=r.stimmer?stimmton(messung?.hz,r.stimmer):null;
          if(r.stimmer){
            try{r.stimmer.onMessung?.(ziel)}catch{}
            if(runde!==r)return;
          }
          if(messung&&Math.abs(ziel?.cents??messung.cents)<=(r.typ==='frei'?35:100)){
            r.ton={saite:ziel?.saite??saiten[messung.note],cents:ziel?.cents??Math.round(messung.cents),hz:messung.hz};
            melden(r,zeit,r.ton);
          }
        }
        if(runde!==r)return;
        if(r.typ==='akkord'||r.typ==='frei'||r.mitGriffen){
          while(r.griffe.length<r.zeiten.length){
            const i=r.griffe.length,an=r.zeiten[i];
            const dauer=Math.min(.42,p.length/rate-.05,(r.zeiten[i+1]??r.dauer)-an);
            if(!fertig&&zeit-an<dauer+.025)break;
            const von=p.length-Math.round((zeit-an)*rate),bis=von+Math.floor(dauer*rate);
            const k=bis-Math.max(0,von)>=rate*.24?window.AkkordOhr.analyse(p.subarray(Math.max(0,von),bis),rate):'?';
            r.griffe.push(k);
            if(k!=='?')melden(r,an,{akkord:k});
            if(runde!==r)return;
          }
        }
      }
      if(fertig)beenden(auswerten(r));
    }
    function hoere({dauer,akkord,zeiten=[],typ='frei',onTon,ab,mitGriffen=false,onMessung,saite,stimmung,kammerton}){
      beenden(abbruch());
      if(!aktiv()||!(dauer>0&&Number.isFinite(dauer)))return Promise.resolve(abbruch());
      const soll=zeiten.filter(t=>Number.isFinite(t)&&t>=0&&t<dauer).sort((a,b)=>a-b);
      return new Promise(resolve=>{
        // Web Audio terminiert die Eins. Langsame UI-Bilder dürfen den Anfang
        // weder hinter die Eins verschieben noch den Einzähler mitbewerten.
        const start=Number.isFinite(ab)?ab:ctx.currentTime;
        const stimmer=typ==='stimmen'&&(onMessung||saite||stimmung||kammerton)?
          {onMessung,saite,stimmung,kammerton}:null;
        const r=runde={resolve,soll,typ,onTon,mitGriffen,dauer,start,ziel:akkord,stimmer,
          zeiten:[],griffe:[],bis:0,puffer:new Float32Array(sitzung.analyse.fftSize),
          pitch:['stimmen','frei'].includes(typ)?window.Tuner.detector(rate,sitzung.analyse.fftSize):null};
        if((typ==='akkord'||typ==='frei'||mitGriffen)&&r.puffer.length<rate*.52){
          r.lang=new Float32Array(Math.ceil(rate*.58));r.gelesen=0;
        }
        r.wache=setTimeout(()=>{if(runde===r)stop()},(start-ctx.currentTime+dauer)*1000+1500);
        r.timer=setInterval(()=>{try{messen(r)}catch{stop()}},40);
      });
    }
    return {start,stop,hoere,get aktiv(){return aktiv()}};
  }
  return Object.freeze({create,stimmton});
})();
