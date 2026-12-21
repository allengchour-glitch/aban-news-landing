/* Der Trainer und die Live-Leiste teilen sich genau ein Mikrofon.
   Im Lernstand landen nur Treffer pro Zielgriff, niemals Audiodaten. */
window.GriffTrainer=(()=>{
  'use strict';
  const $=id=>document.getElementById(id), ohr=window.AkkordOhr;
  const box=$('griffStudio'),ziel=$('griffZiel'),ist=$('griffIst'),rat=$('griffRat'),befund=$('griffBefund');
  const akkorde=Object.keys(ohr.griffe),namen=['E','A','D','G','H','e'];
  const finger={Em:'023000',Am:'x02310',D:'xx0132',E:'023100',A:'x01230',C:'x32010',G:'210003'};
  const speicher=window.Schueler?.key('aban.griffe.v1')||'aban.griffe.v1';
  let kurs='',ziele=[],position=0,studio,version=0,folge=0,fehler=0,stimme='',laut=null,warte=0,rufen;
  let dauer=false,profil={},letzter='',letzteZeit=0,aktiv=false;
  try{
    const alt=JSON.parse(localStorage.getItem(speicher));
    for(const k of akkorde)if(Array.isArray(alt?.[k]))profil[k]=alt[k].filter(x=>x===1||x===0).slice(-12);
  }catch(_){}
  function merken(k,trifft){
    profil[k]=[...(profil[k]||[]),+trifft].slice(-12);
    try{localStorage.setItem(speicher,JSON.stringify(profil))}catch(_){}
  }
  function sicherheit(){
    const griffe=Object.values(profil).filter(a=>a.length>=2);
    const werte=griffe.flat();
    if(griffe.length<2||werte.length<8)return null;
    return Math.round(100*werte.reduce((a,b)=>a+b,0)/werte.length);
  }
  function bilanz(k){
    const werte=profil[k]||[];
    return werte.length?werte.reduce((a,b)=>a+b,0)+' / '+werte.length+' richtig':'Noch offen';
  }
  // Erst das Lektionsziel, sonst einen noch unsicheren Griff wiederholen.
  function naechster(k){
    if(ziele.includes(k)&&ziele.length>1)return ziele[(ziele.indexOf(k)+1)%ziele.length];
    const schwach=akkorde.filter(x=>x!==k&&profil[x]?.length>=2&&profil[x].slice(-3).includes(0));
    const sicherheit=x=>profil[x].reduce((a,b)=>a+b,0)/profil[x].length;
    return schwach.sort((a,b)=>sicherheit(a)-sicherheit(b))[0]||akkorde[(akkorde.indexOf(k)+1)%akkorde.length];
  }
  function stand(){
    $('griffSerie').textContent=bilanz(ziel.value);
    const weiter=$('griffWeiter');
    weiter.hidden=folge<2;
    weiter.textContent='Weiter · '+naechster(ziel.value);
  }
  function ruhe(){
    clearTimeout(rufen);
    if(laut){
      laut.pause();laut.onended=laut.onerror=null;
      URL.revokeObjectURL(laut.src);
      laut.removeAttribute('src');laut.load();
      laut=null;warte=performance.now()+300;
    }
    $('griffTipp').setAttribute('aria-pressed','false');
  }
  const sprachausgabe=new Audio();
  function sprechen(key){
    ruhe();
    const daten=window.GriffStimme?.[key];
    if(!daten){$('griffStatus').textContent='Die Stimme lädt noch. Tippe gleich auf „Tipp“.';return}
    // Die Seite erlaubt als Audioquelle nur lokale Dateien und Blobs.
    const bytes=Uint8Array.from(atob(daten.split(',')[1]),c=>c.charCodeAt(0));
    const uri=URL.createObjectURL(new Blob([bytes],{type:'audio/mpeg'}));
    const clip=laut=sprachausgabe;
    clip.src=uri;
    $('griffTipp').setAttribute('aria-pressed','true');
    clip.onended=()=>{if(laut===clip&&clip.src===uri)ruhe()};
    const fehler=()=>{
      if(laut!==clip||clip.src!==uri)return;
      ruhe();$('griffStatus').textContent='Tippe auf „Tipp“, um den Hinweis anzuhören.';
    };
    clip.onerror=fehler;
    clip.play().catch(fehler);
  }
  function vorstellen(i){
    ruhe();version++;
    const griff=ohr.griffe[ziel.value];
    Sound.stop();
    // Der Mikrofonvergleich ruht beim Vorhören einschliesslich Ausklang.
    warte=Infinity;
    const id=version;
    const ton=i==null?Sound.griff(griff):Sound.tone('n'+(6-i),+griff[i]);
    $('griffStatus').textContent=i==null?'Hör dir den Zielakkord an.':bezeichnung(i);
    ton.catch(()=>{if(id===version)$('griffStatus').textContent='Ton nicht verfügbar.'}).finally(()=>{
      if(id===version)warte=performance.now()+(i==null?1650:2150);
    });
  }
  function bezeichnung(i){
    const k=ziel.value,b=ohr.griffe[k][i];
    return (i===5?'Hohe e':i===0?'Tiefe E':namen[i])+'-Saite · '+(b==='x'?'auslassen':b==='0'?'leer':b+'. Bund · Finger '+finger[k][i]);
  }
  function zeichnen(){
    const k=ziel.value;
    const bild=$('griffBild');
    bild.replaceChildren();
    const lo=Array.from(ohr.griffe[k]);
    lo.forEach((b,i)=>{
      const el=document.createElement('button');
      el.type='button';el.disabled=b==='x';el.title=bezeichnung(i);
      el.setAttribute('aria-label',el.title+(el.disabled?'':', anhören'));
      el.innerHTML='<b>'+namen[i]+'</b><span>'+(b==='x'?'×':b==='0'?'○':'')+'</span>'+
        [1,2,3].map(j=>'<i>'+(+b===j?'<em data-finger="'+finger[k][i]+'">'+finger[k][i]+'</em>':'')+'</i>').join('');
      el.onclick=()=>vorstellen(i);
      bild.append(el);
    });
    $('griffLupe').hidden=!kurs.includes(symbol(k))||$('magnify').disabled;
  }
  function symbol(k){return ({Am:'A',Em:'E',D:'D'})[k]||'-'}
  function auswahl(k){
    version++;ruhe();warte=0;Sound.stop();ziel.value=k;
    folge=fehler=0;stimme=k;ist.textContent='–';
    befund.textContent='Spiele '+ohr.name(k);
    box.dataset.treffer='bereit';
    rat.textContent=ohr.rat('',k)[1];
    $('griffStatus').textContent='Tippe eine Saite zum Hören an.';
    zeichnen();stand();
  }
  function lektion(folge){
    kurs=folge;ziele=[...new Set(Array.from(kurs,ohr.kurs).filter(Boolean))];
    position=0;version++;letzter='';letzteZeit=0;
    const knopf=$('griffAuf');
    knopf.hidden=!ziele.length;
    knopf.querySelector('span').textContent=ziele.join(' · ');
    if(box.open)box.close();
    window.Livebegleiter?.aktualisieren();
  }
  function anzeigen(k){
    if(box.open||!studio)return;
    dauer=!!window.Livebegleiter?.dauerhaft;
    studio.vorbereiten();
    auswahl(akkorde.includes(k)?k:ziele[position]||'Em');
    box.showModal();box.scrollTop=0;
    mikro();
  }
  function mikro(meldung){
    const an=!!window.Livebegleiter?.hoert;
    if(!an&&aktiv){ruhe();letzter='';version++;warte=0}
    aktiv=an;
    $('griffStart').hidden=an;
    $('griffStart').disabled=!!window.Livebegleiter?.wartet;
    $('griffStop').hidden=!an;
    if(!an&&box.open&&!meldung)$('griffStatus').textContent=window.Livebegleiter?.wartet?'Erlaube den Mikrofonzugriff, um zu starten.':'Mikrofon aus · Tippe eine Saite zum Hören an.';
    if(meldung)$('griffStatus').textContent=meldung;
    else if(an)$('griffStatus').textContent='Mikrofon an · Lass jeden Griff eine Sekunde klingen.';
  }
  function antwort(k,gehoert){
    const passt=k===gehoert,offen=gehoert==='?';
    if(!offen){
      merken(k,passt);
      folge=passt?folge+1:0;
      fehler=passt?0:fehler+1;
    }
    const pro=document.body.classList.contains('fortgeschritten');
    const [key,tipp]=ohr.rat(k,gehoert,fehler,pro);
    stimme=folge>=2&&passt?'wechsel':fehler===2&&!offen?'langsam':key;
    ist.textContent=ohr.name(gehoert);
    box.dataset.treffer=offen?'offen':passt?'ja':'probe';
    befund.textContent=offen?'Noch nicht eindeutig':passt?folge===1?'Genau richtig':folge+' Treffer in Folge':'Das klang nach '+ohr.name(gehoert);
    rat.textContent=passt&&folge>=2?'Wechsle jetzt zu '+ohr.name(naechster(k))+' und wieder zurück.':tipp;
    $('griffStatus').textContent=offen?'Unklare Töne zählen nicht als Fehler.':'Mikrofon an · Spiel weiter, sobald du bereit bist.';
    for(const [i,saite] of [...$('griffBild').children].entries()){
      // Nur die isolierte Dur/Moll-Differenz markieren. Das Mikrofon
      // erkennt keine tatsächliche Fingerstellung.
      const paar=(k[0]===gehoert[0]&&!passt&&['E','A'].includes(k[0]));
      saite.classList.toggle('pruefen',paar&&ohr.griffe[k][i]!==ohr.griffe[gehoert][i]);
    }
    stand();
    if($('griffAuto').checked){
      const id=version;
      rufen=setTimeout(()=>{if(aktiv&&box.open&&id===version)sprechen(stimme)},750);
    }
  }
  // Beim Anschlag das Ziel festhalten. Im Nachspiel ist das aktive Feld
  // massgebend, im freien Üben die Reihenfolge der Griffe der Lektion.
  function kontext(){
    if(!studio||document.hidden||window.Sound?.spieltVor?.()||laut||performance.now()<warte)return null;
    if(box.open)return {k:ziel.value,trainer:true,version};
    if(!ziele.length||document.querySelector('dialog[open]')||document.body.dataset.lehrer==='talk'||window.speechSynthesis?.speaking)return null;
    const {action,echo,index,serial}=studio.stand();
    if(action&&!echo&&action!=='check')return null;
    const k=action?ohr.kurs(kurs[index]):ziele[position];
    return k?{k,version,serial,action}:null;
  }
  function eingang(ctx,quelle,meldung){
    const an=ctx.createAnalyser(),sr=ctx.sampleRate;
    an.fftSize=32768;quelle.connect(an);
    const puffer=new Float32Array(an.fftSize),zeit=Math.min(.45,(an.fftSize-16)/sr);
    let wert=null,bis=-1,rest=0,schwelle=.001,vorher=ctx.currentTime;
    return buf=>{
      const t=ctx.currentTime;
      // Bei stockender Grafik auch die letzten, bislang nicht geprüften
      // Abschnitte im Ringpuffer abhören. Pro Anschlag nur eine Wertung.
      const n=Math.round(sr*.016);
      const stuecke=Math.max(1,Math.min(Math.floor(an.fftSize/n),Math.round((t-vorher)*sr/n)));
      vorher=t;
      const lang=stuecke*n>buf.length;
      if(lang)an.getFloatTimeDomainData(puffer);
      const data=lang?puffer:buf;
      for(let j=stuecke;j>=1;j--){
        const start=data.length-j*n,ab=t-j*n/sr;
        let sum=0;for(let i=start;i<start+n;i++)sum+=data[i]*data[i];
        const rms=Math.sqrt(sum/n);
        if(!wert&&ab>=bis&&rms>Math.max(.004,schwelle*2.6,rest*1.65)){
          const ziel=kontext();
          if(ziel){
            clearTimeout(rufen);
            wert={...ziel,t:ab};bis=ab+zeit+.085;
          }
        }
        rest=rms;schwelle+=.15*(rms-schwelle);
      }
      if(wert&&t-wert.t>=zeit){
        const w=wert;wert=null;
        const kon=kontext();
        if(kon&&w.version===version&&w.trainer===kon.trainer&&w.serial===kon.serial&&w.action===kon.action){
          if(!lang)an.getFloatTimeDomainData(puffer);
          const start=puffer.length-Math.round((t-w.t)*sr);
          if(start < -sr*.065){puffer.fill(0);return}
          const klang=puffer.subarray(Math.max(0,start),start+Math.floor(zeit*sr));
          const erkannt=ohr.analyse(klang,sr);
          puffer.fill(0);
          if(w.trainer)antwort(w.k,erkannt);
          else{
            const passt=erkannt===w.k;
            if(erkannt!=='?')merken(w.k,passt);
            if(passt&&!w.action)position=(position+1)%ziele.length;
            letzter=erkannt==='?'?'Akkord ? · Lass ihn länger klingen.':passt?ohr.name(w.k)+' passt.'+
              (ziele.length>1&&!w.action?' Weiter mit '+ohr.name(ziele[position])+'.':''):
              ohr.name(erkannt)+' gehört · '+ohr.tipp(w.k,erkannt,1,document.body.classList.contains('fortgeschritten'));
            letzteZeit=performance.now();meldung();
          }
        }
      }
    };
  }
  function kurz(){
    if(box.open||!ziele.length||!aktiv)return '';
    if(letzter&&performance.now()-letzteZeit<9500)return letzter;
    return 'Spiel '+ohr.name(ziele[position])+'.';
  }
  for(const k of akkorde)ziel.add(new Option(ohr.name(k),k));
  ziel.onchange=()=>auswahl(ziel.value);
  $('griffZu').onclick=()=>box.close();
  $('griffAuf').onclick=$('griffMehr').onclick=()=>anzeigen();
  $('griffStart').onclick=()=>window.Livebegleiter.starten(!dauer);
  $('griffStop').onclick=()=>{dauer=false;window.Livebegleiter.stoppen()};
  $('griffWeiter').onclick=()=>auswahl(naechster(ziel.value));
  $('griffKlang').onclick=()=>vorstellen();
  $('griffTipp').onclick=()=>laut?ruhe():sprechen(stimme);
  $('griffAuto').onchange=()=>{if($('griffAuto').checked)sprechen(stimme);else ruhe()};
  let lupe='';
  $('griffLupe').onclick=()=>{lupe=symbol(ziel.value);box.close()};
  box.onclose=()=>{
    ruhe();version++;warte=0;Sound.stop();
    if(!dauer)window.Livebegleiter.stoppen();
    if(lupe){studio.lupe(lupe);lupe=''}else window.Handbild?.wake()
  };
  window.addEventListener('pagehide',()=>{ruhe();if(box.open)box.close()});
  const link=new URL(location.href).searchParams.get('akkord');
  if(akkorde.includes(link))window.addEventListener('load',()=>{
    if(!document.querySelector('dialog[open]'))anzeigen(link);
  },{once:true});
  return Object.freeze({binden:f=>{studio=f},lektion,mikro,anzeigen,eingang,kurz,sicherheit,
    get offen(){return box.open},get ausgabe(){return !!laut||performance.now()<warte}});
})();
