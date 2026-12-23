/* Der Trainer und die Live-Leiste teilen sich genau ein Mikrofon.
   Im Lernstand landen nur Treffer pro Zielgriff, niemals Audiodaten. */
window.GriffTrainer=(()=>{
  'use strict';
  const $=id=>document.getElementById(id), ohr=window.AkkordOhr;
  const box=$('griffStudio'),ziel=$('griffZiel'),ist=$('griffIst'),rat=$('griffRat'),befund=$('griffBefund');
  const akkorde=Object.keys(ohr.griffe),namen=['E','A','D','G','H','e'];
  const finger={Em:'023000',Am:'x02310',D:'xx0132',E:'023100',A:'x01230',C:'x32010',G:'210004'};
  const speicher=window.Schueler?.key('aban.griffe.v1')||'aban.griffe.v1';
  let kurs='',ziele=[],position=0,studio,version=0,folge=0,fehler=0,stimme='',laut=null,warte=0,rufen;
  let dauer=false,profil={},letzter='',letzteZeit=0,aktiv=false;
  try{
    const alt=JSON.parse(localStorage.getItem(speicher));
    for(const k of akkorde)if(Array.isArray(alt?.[k]))profil[k]=alt[k].filter(x=>x===1||x===0).slice(-12);
  }catch(_){}
  const Plan=window.GriffPlan,merkKey=window.Schueler?.key('aban.griffplan.v1')||'aban.griffplan.v1',plan={};
  try{
    const alt=JSON.parse(localStorage.getItem(merkKey));
    for(const k of akkorde){const e=Plan.lesen(alt?.[k]);if(e)plan[k]=e}
  }catch(_){}
  const geuebt=()=>akkorde.filter(k=>plan[k]||profil[k]?.length);
  const dran=()=>{const heute=Plan.tag();return geuebt().filter(k=>Plan.faellig(plan[k],heute))};
  const mischen=zuvor=>Plan.runde(dran(),geuebt(),['Em','Am','D'],zuvor);
  const form={Em:'E',Am:'A',D:'D',G:'G',C:'C',E:'EDur',A:'ADur'};
  const wahl=['Em','Am','D','G','C','E','A'];
  const reihen=[
    ['Em-Am','Grundwechsel'],['Am-C','Zwei Finger bleiben'],['Em-E','Moll und Dur'],
    ['C-G','Basswechsel'],['D-G','Saitensprung'],['E-A','Enge Bünde'],
    ['Em-Am-D-G','Vier Takte'],['G-D-Em-C','Pop'],['C-G-Am-E','Wechselbass'],['A-D-E-D','Blues'],
    ['Am-G-C-D','Folk'],['Em-C-G-D','Ballade']
  ];
  // Sieben Griffe ergeben 42 Wechsel mit eigener Richtung. Im Menü
  // bleiben nur die vorbereiteten Übungen und die aktuelle Auswahl.
  const paar=wahl.flatMap(a=>wahl.filter(b=>a!==b).map(b=>a+'-'+b));
  const erlaubt=id=>id==='mix'||paar.includes(id)||reihen.some(([k])=>k===id);
  const modus=$('gSequenz'),tempo=$('gTempo'),art=$('gArt'),zeigen=$('gSpielen');
  const verhalten=matchMedia('(prefers-reduced-motion:reduce)');
  const tastennamen=['','Zeigefinger','Mittelfinger','Ringfinger','Kleiner Finger'];
  const planKey=window.Schueler?.key('aban.wechsel.v1')||'aban.wechsel.v1';
  let griffe=null,idx=0,treffer=0,versuche=0,kamera=null,blick='ich',nah=false;
  let demo=null,frame=0,bewegung=null,fokus=0,letzteSzene='',verlauf={};
  try{
    const alt=JSON.parse(localStorage.getItem(planKey));
    for(const id of new Set(['mix',...paar,...reihen.map(([k])=>k)])){
      const x=alt?.[id];
      if(Number.isSafeInteger(x?.runden)&&x.runden>=0&&Number.isSafeInteger(x?.best)&&x.best>=0&&x.best<=100)
        verlauf[id]={runden:x.runden,best:x.best};
    }
    if(erlaubt(alt?.reihe))modus.dataset.letzte=alt.reihe;
    if([...tempo.options].some(o=>o.value===alt?.tempo))tempo.value=alt.tempo;
  }catch(_){}
  function speichern(){
    try{localStorage.setItem(planKey,JSON.stringify({...verlauf,tempo:tempo.value,reihe:modus.value}))}catch(_){}
  }
  function vorschlag(){
    const kandidaten=reihen.filter(([id])=>id.split('-').length===2);
    const schwierig=k=>((profil[k]||[]).slice(-5).filter(x=>!x).length);
    const punkte=id=>id.split('-').reduce((a,k)=>a+schwierig(k),0)-Math.min(3,verlauf[id]?.runden||0);
    return kandidaten.sort(([a],[b])=>punkte(b)-punkte(a))[0][0];
  }
  function reihenliste(id){
    const passend=vorschlag();
    const offen=dran();
    modus.replaceChildren(new Option('Gemischt — '+(offen.length?'heute dran: '+offen.join(' · '):'Griffe zufällig'),'mix'),...reihen.map(([key,t])=>{
      const name=key.split('-').join(' · ');
      return new Option((key===passend?'★ ':'')+name+' — '+t+(verlauf[key]?' ✓':''),key);
    }));
    if(paar.includes(id)&&!reihen.some(([k])=>k===id)){
      modus.add(new Option(id.replace('-',' → ')+' — Eigener Wechsel',id));
    }
    modus.add(new Option('Eigenen Wechsel wählen …','eigen'));
    modus.value=erlaubt(id)?id:passend;
    modus.dataset.letzte=modus.value;
  }
  function hilfe(a,b){
    const paar=[a,b].sort().join('/');
    if(paar==='Am/C')return 'Zeige- und Mittelfinger bleiben liegen. Nur der Ringfinger wechselt die Saite.';
    if(paar==='E/Em')return 'Mittel- und Ringfinger bleiben liegen. Der Zeigefinger entscheidet über Dur und Moll.';
    if(paar==='Am/Em')return 'Lass die Finger dicht am Griffbrett. Beim Wechsel tauschen Mittel- und Ringfinger die D-Saite.';
    if(paar==='C/G')return 'Setze die beiden Bassfinger zuerst. Lass den kleinen Finger beim G zur hohen e-Saite folgen.';
    if(paar==='A/E')return 'Halte die Finger rund. Beim A passen drei Kuppen dicht nebeneinander in den zweiten Bund.';
    if(b==='D')return 'Bereite die Dreiecksform über den drei dünnen Saiten vor. Spiele erst ab der D-Saite.';
    const bass=ohr.griffe[b].search(/[0-9]/);
    return 'Beim '+ohr.name(b)+' beginnt der Anschlag auf Saite '+(6-bass)+' ('+namen[bass]+'). Nimm den Druck kurz vor dem Wechsel weg.';
  }
  const stoppbild=()=>{cancelAnimationFrame(frame);frame=0;bewegung=null};
  function aktualisiereBild(){
    if(!box.open||!kamera)return;
    const von=bewegung?.von||ziel.value,nach=bewegung?.nach||von,mix=bewegung?.mix??1;
    const bassSaite=6-ohr.griffe[ziel.value].search(/[0-9]/);
    const zupfer=demo?.finger||(blick!=='rechts'?null:art.value==='zupfen'?{string:fokus||bassSaite,phase:0,speed:1}:
      {plektrum:{von:fokus||bassSaite,bis:fokus||bassSaite},seit:0,bis:9});
    const key=[blick,von,nach,mix,fokus,nah,!!demo,art.value,zupfer?.phase,zupfer?.seit].join(':');
    if(letzteSzene===key)return;
    letzteSzene=key;
    const tab=ohr.griffe[ziel.value];
    const saiten=Array(6).fill(0),bund=Array(6).fill(0);
    if(fokus&&tab[6-fokus]!=='x'){saiten[fokus-1]=1;bund[fokus-1]=+tab[6-fokus]}
    try{
      kamera.zeichnen({blick,von:form[von],nach:form[nach],mix,nah,fokus,zupfer,klang:demo?.klang,spur:{saiten,bund},
        tippen:demo||bewegung?null:nr=>vorstellen(6-nr)});
    }catch(_){abbauen();$('gSchema').open=true}
  }
  function abbauen(){
    kamera?.freigeben();kamera=null;
    $('gKamera').hidden=true;
    letzteSzene='';
  }
  function ansicht(view){
    $('gRechte').hidden=!griffe||art.value==='lupe';
    musterzeile();
    if(view==='rechts'&&$('gRechte').hidden)view='ich';
    blick=view;
    $('gRechte').setAttribute('aria-pressed',String(view==='rechts'));
    $('gIch').setAttribute('aria-pressed',String(view==='ich'));
    $('gFront').setAttribute('aria-pressed',String(view==='links'));
    $('gZoom').setAttribute('aria-pressed',String(nah));
    aktualisiereBild();
  }
  function uebergang(von,nach){
    stoppbild();
    if(!kamera||verhalten.matches||!von||von===nach){aktualisiereBild();return}
    const start=performance.now();
    function malen(t){
      const mix=Math.max(0,(t-start)/630);
      bewegung=mix<1?{von,nach,mix}:null;
      aktualisiereBild();
      if(bewegung)frame=requestAnimationFrame(malen);
    }
    malen(start);
  }
  function fokusSaite(nr){
    fokus=nr;
    [...$('griffBild').children].forEach((b,i)=>b.classList.toggle('gKlingt',6-i===nr));
  }
  function reiter(){
    const keys=griffe||wahl;
    $('gAkkorde').replaceChildren(...keys.map((k,i)=>{
      const b=document.createElement('button');
      b.textContent=k;
      b.setAttribute('aria-label',(griffe?'Takt '+(i+1)+' · ':'')+ohr.name(k));
      b.onclick=()=>schritt(i);
      return b;
    }));
  }
  function takt(viertel=-1){
    const zielIndex=griffe?idx:wahl.indexOf(ziel.value);
    [...$('gAkkorde').children].forEach((b,i)=>{
      b.setAttribute('aria-pressed',String(i===zielIndex));
      b.classList.toggle('gFertig',!!griffe&&!demo&&treffer>0&&(idx-1-i+griffe.length)%griffe.length<treffer);
    });
    if(!griffe)return;
    [...$('gPuls').children].forEach((b,i)=>b.classList.toggle('an',i===viertel));
    const k=griffe[idx],n=griffe[(idx+1)%griffe.length];
    $('gTakt').textContent='Takt '+(idx+1)+' / '+griffe.length+'  ·  '+k+' → '+n;
    const statistik=verlauf[modus.value];
    $('griffSerie').textContent=treffer?'Richtig · '+treffer+' / '+griffe.length:
      statistik?statistik.runden+'× gespielt · Bestwert '+statistik.best+' %':'Erste Runde';
  }
  function schritt(i){
    beenden();
    if(griffe){
      idx=(i+griffe.length)%griffe.length;
      treffer=versuche=0;
      auswahl(griffe[idx]);
    }else auswahl(wahl[i]);
  }
  function modusWahl(folge,start){
    beenden();
    griffe=folge?modus.value==='mix'?mischen():modus.value.split('-'):null;
    idx=treffer=versuche=0;
    $('gEinzeln').setAttribute('aria-pressed',String(!folge));
    $('gFolge').setAttribute('aria-pressed',String(folge));
    $('gWahl').hidden=$('gAblauf').hidden=!folge;
    if(!folge)$('gPaar').hidden=true;
    ziel.disabled=folge;
    reiter();
    ansicht(blick);
    auswahl(griffe?griffe[0]:start||ziel.value||'Em');
    if(folge)speichern();
  }
  function knoepfe(){
    zeigen.innerHTML=demo?'<svg><use href="#stop"/></svg>Stopp':'<svg><use href="#play"/></svg>Vorspielen';
    for(const el of [tempo,art,$('griffKlang'),$('griffTipp'),$('griffStart')])el.disabled=!!demo;
  }
  function beenden(){
    stoppbild();hoerenZu();
    if(!demo)return;
    demo=null;version++;musterzeile();
    Sound.stop();warte=performance.now()+360;
    knoepfe();fokusSaite(0);
    takt();aktualisiereBild();
  }
  const Muster=window.Schlagmuster;
  // Acht Felder: was die Hand auf jeder Achtel macht.
  function musterzeile(jetzt=-1){
    const form=griffe&&Muster.muster[art.value],feld=$('gMuster');
    feld.hidden=!form;$('gHoeren').hidden=!form||!!messung;
    if(!form)return;
    if(feld.dataset.form!==art.value){
      feld.dataset.form=art.value;
      feld.replaceChildren(...Array.from(form,(z,i)=>{
        const el=document.createElement('span'),b=document.createElement('b'),s=document.createElement('small');
        b.textContent=z==='D'?'↓':z==='U'?'↑':'·';s.textContent=i%2?'und':String(i/2+1);
        el.append(b,s);return el;
      }));
      feld.setAttribute('aria-label','Schlagmuster: '+Array.from(form,(z,i)=>z==='.'?'':(z==='D'?'ab':'auf')+' auf '+Muster.zaehlzeit(i)).filter(Boolean).join(', '));
    }
    [...feld.children].forEach((el,i)=>el.classList.toggle('an',i===jetzt));
  }
  // Daniel hört zwei Takte lang zu. Gemessen wird nur, wann die Schläge
  // kommen. Ob die Hand ab- oder aufschlägt, verrät der Ton nicht.
  let messung=null;
  function hoerenZu(){
    if(!messung)return;
    messung=null;Beatcheck.close();
    if(warte===Infinity)warte=performance.now()+300;
    $('gMessung').hidden=true;musterzeile();
  }
  function hoeren(bpm=+tempo.value,ab=idx-idx%2){
    beenden();ruhe();Sound.stop();
    const name=art.value,form=griffe&&Muster.muster[name];
    if(!form)return;
    const folge=[ab,ab+1].map(i=>i%griffe.length),ich=messung={};
    const zeigen=i=>{
      if(ziel.value===griffe[i]&&idx===i)return;
      const von=ziel.value;
      idx=i;ziel.value=griffe[i];
      zeichnen();uebergang(von,griffe[i]);
    };
    treffer=versuche=0;zeigen(folge[0]);takt();musterzeile();
    befund.textContent='Zwei Takte · '+folge.map(i=>griffe[i]).join(' → ');
    rat.textContent='Starte das Mikrofon und spiel nach der Vier. Mit Kopfhörern zählt der Klick nicht mit.';
    $('gHinweis').textContent='Daniel hört, wann deine Schläge kommen.';
    $('gMessung').hidden=false;
    Beatcheck.open($('gMessung'),{pattern:(form+form).replace(/D/g,'T').replace(/U/g,'X'),steps:8,firstBar:folge[0]+1,bpm,
      title:art.selectedOptions[0].textContent,
      anzeige:{felder:Array.from(form+form,z=>z==='D'?'↓':z==='U'?'↑':'·'),takte:folge.map(i=>ohr.name(griffe[i]))},
      onStep:i=>{
        if(messung!==ich)return;
        if(i<0){musterzeile();zeigen(folge[0]);takt();return}
        if(i%8===0)zeigen(folge[i>>3]);
        if(i%2===0)takt((i%8)/2);
        musterzeile(i%8);
        const z=form[i%8];
        $('gHinweis').textContent=(z==='.'?'Hand schwingt mit':(z==='D'?'Abschlag':'Aufschlag')+' auf '+Muster.zaehlzeit(i%8))+' · '+ohr.name(ziel.value);
      },
      onGrade:({result,extra,exact,bpm:schnell})=>{
        if(messung!==ich)return null;
        const u=Muster.urteil(name,{result,extra,exact,bpm:schnell,step:30/schnell});
        befund.textContent=result.filter(x=>x.kind==='ok').length+' von '+result.length+' im Takt';
        rat.textContent=u.message;
        $('gHinweis').textContent='Daniel hat zugehört.';
        if(u.stimme){
          // Solange Daniel spricht, wertet der Live-Lehrer nichts.
          warte=Infinity;
          const frei=()=>{warte=performance.now()+300};
          Sound.voice(u.stimme,frei).then(ok=>{if(ok===false)frei()},frei);
        }
        if(u.langsamer){
          u.knopf='Noch einmal · '+u.langsamer+' BPM';
          u.weiter=()=>hoeren(u.langsamer,ab);
        }else if(u.nextBpm&&griffe.length>2){
          const zu=(ab+2)%griffe.length;
          u.knopf='Weiter ab Takt '+(zu+1);
          u.weiter=()=>hoeren(schnell,zu);
        }
        return u;
      }});
    $('gMessung').scrollIntoView({block:'nearest',behavior:verhalten.matches?'instant':'smooth'});
  }
  const silben=['','hohes e','H','G','D','A','tiefes E'];
  const zupfen=['','Ringfinger','Mittelfinger','Zeigefinger','Daumen','Daumen','Daumen'];
  function ablauf(ids,zeit,art,reihe){
    if(Muster.muster[art])return Muster.noten(ids.map(k=>ohr.griffe[k]),zeit,art);
    const noten=[],dauer=zeit*4;
    const weiter=['53214213','63214132','53214231','63125231'];
    for(const [i,k] of ids.entries()){
      const tab=ohr.griffe[k],t=i*dauer;
      const finger=Array.from(tab,(f,j)=>[6-j,+f]).filter(([,f])=>Number.isFinite(f));
      if(art==='lupe'){
        noten.push({zeit:t,bis:t+zeit*2.7,griff:finger});
        continue;
      }
      const bass=finger[0][0],offen=({Em:1,Am:5,D:4,G:3,C:3,E:1,A:1})[k];
      const saiten=reihe==='C-G-Am-E'?Array.from(weiter[i],Number):[bass,3,2,1,2,3,2,offen];
      for(const [j,nr] of saiten.entries()){
        const wieder=saiten.indexOf(nr,j+1);
        const f=+tab[6-nr],ab=t+j*zeit/2;
        const bis=t+(wieder<0?(f?3.48:4):wieder/2)*zeit;
        const pegel=[.94,.65,.72,.82,.74,.62,.71,.56][j];
        noten.push({zeit:ab,bis:Math.min(bis,ab+1.45),griff:[[nr,f]],pegel,anschlag:pegel,plektrum:art==='plektrum',
          strich:{von:nr,bis:nr,auf:art==='plektrum'&&j%2===1}});
      }
    }
    return noten;
  }
  async function vorspiel(){
    beenden();ruhe();version++;
    const sek=60/+tempo.value,form=art.value,toene=form==='zupfen'||form==='plektrum';
    const noten=ablauf(griffe,sek,form,modus.value);
    const auftrag=demo={};
    $('griffWeiter').hidden=true;
    treffer=versuche=idx=0;
    warte=Infinity;knoepfe();
    $('griffStatus').textContent='Daniel spielt vor · Die Erkennung pausiert.';
    $('griffIst').textContent='–';box.dataset.treffer='bereit';
    befund.textContent=form==='lupe'?'Beobachte den Wechsel':Muster.muster[form]?'Schwing gleichmässig mit':'Hör auf die Basssaite';
    try{
      const start=await Sound.vorspiel(noten,[],auftrag);
      if(auftrag!==demo||!box.open)return;
      if(!Number.isFinite(start))throw Error();
      const dauer=griffe.length*4*sek;
      let alt=-1,letzteNote=-1,durchlauf=0,geplant=1;
      function spielen(){
        if(auftrag!==demo||!box.open)return;
        const gesamt=Math.max(0,Sound.audible()-start),runde=Math.floor(gesamt/dauer);
        const wieder=$('gLoop').getAttribute('aria-pressed')==='true';
        if(wieder&&gesamt>=geplant*dauer-1&&auftrag.anlegen?.(start+geplant*dauer))geplant++;
        if(runde>=geplant||runde>durchlauf&&!wieder){
          beenden();
          idx=0;auswahl(griffe[0]);
          befund.textContent='Jetzt du · Starte mit '+griffe[0];
          return;
        }
        durchlauf=runde;
        const t=gesamt-runde*dauer;
        const bar=Math.min(griffe.length-1,Math.floor(t/(4*sek)));
        const imTakt=t/sek-4*bar;
        const k=griffe[bar],nach=griffe[(bar+1)%griffe.length];
        if(alt!==bar){
          alt=idx=bar;
          ziel.value=k;
          zeichnen();
          rat.textContent=hilfe(k,nach);
        }
        const note=Math.min(7,Math.floor(imTakt*2));
        if(letzteNote!==bar*8+note){
          letzteNote=bar*8+note;
          takt(Math.floor(imTakt));
          musterzeile(note);
          const zug=Muster.muster[form]?.[note];
          const nr=toene?noten[letzteNote].griff[0][0]:0;
          fokusSaite(nr);
          $('gHinweis').textContent=nr?(form==='plektrum'?note%2?'Aufschlag':'Abschlag':zupfen[nr])+' · Saite '+nr+' ('+silben[nr]+') · '+(ohr.griffe[k][6-nr]==='0'?'leer':ohr.griffe[k][6-nr]+'. Bund'):
            zug&&zug!=='.'?(zug==='D'?'Abschlag':'Aufschlag')+' auf '+Muster.zaehlzeit(note)+' · '+ohr.name(k):
            zug&&form!=='schlag'?'Hand schwingt mit · '+ohr.name(k):
            ohr.name(k)+' → '+ohr.name(nach);
        }
        if(toene){
          const ton=noten[letzteNote],alter=Math.max(0,t-ton.zeit);
          const [nr,bund]=ton.griff[0];
          const naechster=noten[letzteNote+1]||(wieder?noten[0]:null);
          const ab=naechster?.zeit>ton.zeit?naechster.zeit:dauer;
          auftrag.finger=form==='plektrum'?{plektrum:ton.strich,danach:naechster?.strich,
            seit:verhalten.matches?0:alter,bis:verhalten.matches?9:Math.max(0,ab-t)}:{string:nr,nextString:naechster?.griff[0][0],speed:1/sek,
            phase:verhalten.matches?0:Math.min(1,alter*2/sek)};
          auftrag.klang=[{nr,bund,solo:true,alter,kraft:ton.pegel}];
        }else if(Muster.muster[form]){
          // Ton und Durchgang der Plektrumspitze liegen auf derselben Uhr,
          // 15 ms je Saite. Dazwischen schwingt die Hand zurück.
          let n=0;
          while(n+1<noten.length&&noten[n+1].zeit<=t)n++;
          const ton=noten[n],folgt=noten[n+1]||(wieder?noten[0]:null);
          const bis=(noten[n+1]?.zeit??dauer)-t;
          auftrag.finger={plektrum:ton.strich,danach:folgt?.strich,
            seit:verhalten.matches?0:Math.max(0,t-ton.zeit),bis:verhalten.matches?9:Math.max(0,bis)};
          auftrag.klang=Muster.klang(noten,t);
        }
        const laenge=form==='lupe'?2:.45;
        const mix=verhalten.matches?0:Math.max(0,Math.min(1,1-(4-imTakt)/laenge));
        bewegung=mix?{von:k,nach,mix}:null;
        aktualisiereBild();
        frame=requestAnimationFrame(spielen);
      }
      spielen();
    }catch(_){
      if(auftrag===demo){beenden();auswahl(griffe[0]);$('griffStatus').textContent='Ton nicht verfügbar. Bitte erneut versuchen.'}
    }
  }
  function merken(k,trifft){
    profil[k]=[...(profil[k]||[]),+trifft].slice(-12);
    plan[k]=Plan.notieren(plan[k],trifft,Plan.tag());
    try{
      localStorage.setItem(speicher,JSON.stringify(profil));
      localStorage.setItem(merkKey,JSON.stringify(plan));
    }catch(_){}
  }
  function sicherheit(){
    const griffe=Object.values(profil).filter(a=>a.length>=2);
    const werte=griffe.flat();
    if(griffe.length<2||werte.length<8)return null;
    return Math.round(100*werte.reduce((a,b)=>a+b,0)/werte.length);
  }
  function bilanz(k){
    const werte=profil[k]||[];
    return werte.length?werte.reduce((a,b)=>a+b,0)+' / '+werte.length+' richtig'+(plan[k]?' · '+Plan.wann(plan[k],Plan.tag()):''):'Noch offen';
  }
  // Erst das Lektionsziel, sonst einen noch unsicheren Griff wiederholen.
  function naechster(k){
    if(ziele.includes(k)&&ziele.length>1)return ziele[(ziele.indexOf(k)+1)%ziele.length];
    const schwach=akkorde.filter(x=>x!==k&&profil[x]?.length>=2&&profil[x].slice(-3).includes(0));
    const sicherheit=x=>profil[x].reduce((a,b)=>a+b,0)/profil[x].length;
    return schwach.sort((a,b)=>sicherheit(a)-sicherheit(b))[0]||
      dran().find(x=>x!==k)||akkorde[(akkorde.indexOf(k)+1)%akkorde.length];
  }
  function stand(){
    $('griffSerie').textContent=bilanz(ziel.value);
    const weiter=$('griffWeiter');
    weiter.hidden=!!griffe||folge<2;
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
    if(demo)return;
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
    if(demo)return;
    stoppbild();hoerenZu();ruhe();version++;
    fokusSaite(i==null?0:6-i);aktualisiereBild();
    $('gHinweis').textContent=i==null?ohr.name(ziel.value)+' · von der Basssaite zur hohen e-Saite':
      (finger[ziel.value][i]==='0'?'Leersaite':tastennamen[finger[ziel.value][i]])+' · Saite '+(6-i)+' ('+namen[i]+') · '+
      (+ohr.griffe[ziel.value][i]?ohr.griffe[ziel.value][i]+'. Bund':'leer');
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
      el.type='button';el.disabled=b==='x'||!!demo;el.title=bezeichnung(i);
      el.setAttribute('aria-label',el.title+(el.disabled?'':', anhören'));
      el.innerHTML='<b>'+namen[i]+'</b><span>'+(b==='x'?'×':b==='0'?'○':'')+'</span>'+
        [1,2,3].map(j=>'<i>'+(+b===j?'<em data-finger="'+finger[k][i]+'">'+finger[k][i]+'</em>':'')+'</i>').join('');
      el.onclick=()=>vorstellen(i);
      bild.append(el);
    });
    $('griffLupe').hidden=!!griffe||!kurs.includes(symbol(k))||$('magnify').disabled;
  }
  function symbol(k){return ({Am:'A',Em:'E',D:'D'})[k]||'-'}
  function auswahl(k){
    const alt=ziel.value;
    version++;ruhe();warte=Math.max(Number.isFinite(warte)?warte:0,performance.now()+250);Sound.stop();ziel.value=k;fokus=0;
    folge=fehler=0;stimme=k;ist.textContent='–';
    befund.textContent='Spiele '+ohr.name(k);
    box.dataset.treffer='bereit';
    rat.textContent=ohr.rat('',k)[1];
    $('griffStatus').textContent=aktiv?'Mikrofon an · Lass jeden Griff eine Sekunde klingen.':'Tippe eine Saite zum Hören an.';
    $('gHinweis').textContent=griffe?hilfe(k,griffe[(idx+1)%griffe.length]):kamera?'Tippe eine Fingernummer an, um die Saite zu hören.':'Tippe im Griffdiagramm eine Saite an.';
    zeichnen();stand();takt();uebergang(alt,k);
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
  function anzeigen(k,reihe){
    if(box.open||!studio)return;
    dauer=!!window.Livebegleiter?.dauerhaft;
    studio.vorbereiten();
    box.showModal();box.scrollTop=0;
    $('gKamera').hidden=false;
    kamera=window.Handbild?.griffplatz?.($('gHand'));
    $('gSchema').open=!kamera||innerWidth>760;
    if(!kamera)abbauen();
    const wunsch=new URL(location.href).searchParams.get('kamera');
    blick=['links','rechts'].includes(wunsch)?wunsch:'ich';
    $('gPaar').hidden=true;
    reihenliste(reihe||modus.dataset.letzte);
    const start=akkorde.includes(k)?k:ziele[position]||'Em';
    ziel.value=reihe&&modus.value!=='mix'?modus.value.split('-')[0]:start;
    modusWahl(!!reihe,start);
    ansicht(blick);mikro();
  }
  function mikro(meldung){
    const an=!!window.Livebegleiter?.hoert;
    if(!an&&aktiv){ruhe();letzter='';version++;warte=0}
    aktiv=an;
    $('griffStart').hidden=an;
    $('griffStart').disabled=!!demo||!!window.Livebegleiter?.wartet;
    $('griffStop').hidden=!an;
    if(!an&&box.open&&!meldung)$('griffStatus').textContent=window.Livebegleiter?.wartet?'Erlaube den Mikrofonzugriff, um zu starten.':'Mikrofon aus · „Live üben“ prüft deine Akkorde.';
    if(meldung)$('griffStatus').textContent=meldung;
    else if(an)$('griffStatus').textContent='Mikrofon an · Lass jeden Griff eine Sekunde klingen.';
  }
  // Der neue Griff ist erst nach einem eindeutigen Anschlag an der Reihe.
  // Schweigen, Nachhall oder ein Fragezeichen starten keine neue Aufgabe.
  function fortschritt(k){
    const fertig=++treffer===griffe.length;
    const zahl=treffer;
    idx=(idx+1)%griffe.length;
    let nach=griffe[idx];
    let info=zahl+' / '+griffe.length+' · '+ohr.name(k)+' stimmt';
    if(fertig){
      const quote=Math.round(100*treffer/versuche),alt=verlauf[modus.value];
      verlauf[modus.value]={runden:1+(alt?.runden||0),best:Math.max(alt?.best||0,quote)};
      speichern();reihenliste(modus.value);
      info='Runde geschafft · '+quote+' % richtig';
      treffer=versuche=0;
      // Jede gemischte Runde bekommt eine neue Folge.
      if(modus.value==='mix'){
        griffe=mischen(k);idx=0;nach=griffe[0];reiter();
        document.dispatchEvent(new CustomEvent('griffe:runde'));
      }
    }
    auswahl(nach);
    ist.textContent=ohr.name(k);box.dataset.treffer='ja';
    befund.textContent=info;
    rat.textContent='Jetzt '+ohr.name(nach)+' · '+hilfe(k,nach);
    $('griffStatus').textContent='Mikrofon an · Nimm dir Zeit für den nächsten Griff.';
    if($('griffAuto').checked){
      const id=version;
      rufen=setTimeout(()=>{if(aktiv&&box.open&&id===version)sprechen(nach)},420);
    }
  }
  function antwort(k,gehoert){
    const passt=k===gehoert,offen=gehoert==='?';
    if(!offen){
      merken(k,passt);
      if(griffe){versuche++;if(passt){fortschritt(k);return}}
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
    stand();takt();
    if($('griffAuto').checked){
      const id=version;
      rufen=setTimeout(()=>{if(aktiv&&box.open&&id===version)sprechen(stimme)},750);
    }
  }
  // Beim Anschlag das Ziel festhalten. Im Nachspiel ist das aktive Feld
  // massgebend, im freien Üben die Reihenfolge der Griffe der Lektion.
  function kontext(){
    if(!studio||demo||document.hidden||window.Sound?.spieltVor?.()||laut||performance.now()<warte)return null;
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
  ziel.onchange=()=>{if(!griffe)schritt(wahl.indexOf(ziel.value))};
  $('gEinzeln').onclick=()=>modusWahl(false,ziel.value);
  $('gFolge').onclick=()=>modusWahl(true);
  $('gVor').onclick=()=>schritt(idx-1);
  $('gNach').onclick=()=>schritt(idx+1);
  $('gIch').onclick=()=>ansicht('ich');
  $('gFront').onclick=()=>ansicht('links');
  $('gRechte').onclick=()=>ansicht('rechts');
  art.onchange=()=>{hoerenZu();ansicht(blick)};
  $('gHoeren').onclick=()=>hoeren();
  $('gZoom').onclick=()=>{nah=!nah;ansicht(blick)};
  $('gLoop').onclick=()=>{const b=$('gLoop');b.setAttribute('aria-pressed',String(b.getAttribute('aria-pressed')!=='true'))};
  for(const id of ['gVon','gZu']){
    const el=$(id);
    for(const k of wahl)el.add(new Option(ohr.name(k),k));
    el.onchange=()=>{
      const a=$('gVon'),b=$('gZu');
      if(a.value===b.value){
        const frei=el===a?b:a;
        frei.value=wahl[(wahl.indexOf(el.value)+1)%wahl.length];
      }
      reihenliste(a.value+'-'+b.value);
      modusWahl(true);
    };
  }
  modus.onchange=()=>{
    const eigen=modus.value==='eigen';
    $('gPaar').hidden=!eigen;
    if(eigen){
      const a=ziel.value,b=griffe?.[(idx+1)%griffe.length]||'Am';
      $('gVon').value=a;$('gZu').value=a===b?'Em':b;
      reihenliste(a+'-'+$('gZu').value);
    }
    modusWahl(true);
  };
  tempo.onchange=()=>{hoerenZu();speichern()};
  zeigen.onclick=()=>{if(demo){beenden();auswahl(griffe[idx])}else vorspiel()};
  if(window.ResizeObserver)new ResizeObserver(()=>{
    if(!box.open)return;
    letzteSzene='';aktualisiereBild();
  }).observe($('gHand'));
  document.addEventListener('visibilitychange',()=>{
    if(document.hidden&&box.open&&demo){beenden();auswahl(griffe[idx])}
  });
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
    beenden();abbauen();
    ruhe();version++;warte=0;Sound.stop();
    if(!dauer)window.Livebegleiter.stoppen();
    if(lupe){studio.lupe(lupe);lupe=''}else window.Handbild?.wake()
  };
  window.addEventListener('pagehide',()=>{ruhe();if(box.open)box.close()});
  const suche=new URL(location.href).searchParams,link=suche.get('akkord');
  const reihe=suche.get('wechsel');
  if(akkorde.includes(link)||erlaubt(reihe))window.addEventListener('load',()=>{
    if(!document.querySelector('dialog[open]'))anzeigen(link,reihe);
  },{once:true});
  return Object.freeze({form:k=>Object.hasOwn(form,k)?form[k]:null,binden:f=>{studio=f},lektion,mikro,anzeigen,eingang,kurz,sicherheit,dran,
    get offen(){return box.open},get ausgabe(){return !!laut||performance.now()<warte}});
})();
