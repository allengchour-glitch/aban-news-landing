/* Üben ohne Zeitdruck. Daniel zeigt den Fingersatz aus den Tabs.
   Nur eine vollständig gespielte Folge zählt für den Tagesplan. */
(function(g){
'use strict';
const D=g.StudienTag,T=g.StudienTraining,N=g.StudienTon;
function tagesplan({$,angebote,laden,taktnamen,auswaehlen}){
  const key=g.Schueler.key('beatstudio.tag.1');
  let ersatz=null;
  function lesen(){
    let x=ersatz;
    if(!x)try{x=JSON.parse(localStorage.getItem(key))}catch{}
    const tag=T.heute(),woche={};
    for(let i=tag-6;i<=tag;i++){
      const n=x?.woche?.[i];
      if(Number.isInteger(n)&&n>=0&&n<=3)woche[i]=n;
    }
    return {plan:D.stabilisieren(x?.plan,angebote,tag)?x.plan:null,woche};
  }
  const anzahl=plan=>plan?.aufgaben.filter(x=>x.fertig).length||0;
  function sichern(plan,woche){
    woche[plan.tag]=anzahl(plan);
    try{localStorage.setItem(key,JSON.stringify({plan,woche}));ersatz=null}
    catch{ersatz={plan,woche}}
  }
  function knopf(plan=lesen().plan){
    const n=anzahl(plan);
    $('TagZahl').textContent=n+'/3';
    $('TagBtn').classList.toggle('sdFertig',n===3);
  }
  function geuebt(id,bars){
    const {plan,woche}=lesen();
    if(!plan)return;
    const neu=D.abschliessen(plan,id,bars);
    if(neu!==plan){sichern(neu,woche);knopf(neu)}
  }
  function zeige(id){
    let {plan,woche}=lesen();
    if(!plan){plan=D.bauen(laden(),angebote,id);sichern(plan,woche)}
    knopf(plan);
    const n=anzahl(plan);
    $('Titel').textContent='Tagesplan';
    $('Stand').textContent=n+' / 3 geübt';
    $('TagDatum').textContent=new Date().toLocaleDateString('de-CH',{weekday:'long',day:'numeric',month:'long'});
    $('TagZiel').textContent=n===3?'Alle drei geschafft!':n?'Hier geht’s weiter':'Deine drei Aufgaben';
    $('TagHilfe').textContent=(n===3?'Morgen wartet ein neuer Plan. Heute kannst du jede Stelle noch einmal spielen.':
      'Spiel eine Runde und schätze sie ein. Auch ein kompletter Tonlauf oder ein ausgewerteter Timing-Test zählt.')+
      (ersatz?' Dieser Plan bleibt nur bis zum Schliessen der Seite erhalten.':'');
    const liste=$('TagListe');
    liste.replaceChildren();
    const dran=plan.aufgaben.find(x=>!x.fertig);
    plan.aufgaben.forEach((x,i)=>{
      const a=angebote.find(e=>e.id===x.id),bars=T.bereich(x.von,x.bis);
      const b=document.createElement('button');
      b.type='button';b.classList.toggle('sdFertig',x.fertig);
      if(x===dran)b.setAttribute('aria-current','step');
      const nr=document.createElement('span'),text=document.createElement('span'),info=document.createElement('small');
      nr.textContent=x.fertig?'✓':i+1;
      info.textContent=x.art+' · '+taktnamen(bars)+(x.fertig?' · geübt':'');
      text.append(info,a.name);b.append(nr,text);
      b.onclick=()=>auswaehlen(a,bars);
      liste.append(b);
    });
    const tage=$('Woche');
    tage.replaceChildren();
    for(let j=plan.tag-6;j<=plan.tag;j++){
      const d=new Date(j*86400000);
      const feld=document.createElement('div');
      const tag=d.toLocaleDateString('de-CH',{weekday:'short',timeZone:'UTC'}).slice(0,2);
      const name=document.createElement('span');name.textContent=tag;feld.append(name);
      if(j===plan.tag)feld.setAttribute('aria-current','date');
      feld.setAttribute('role','img');
      feld.setAttribute('aria-label',tag+' · '+(woche[j]||0)+' von 3 Aufgaben geübt');
      for(let i=0;i<3;i++)feld.append(document.createElement(i<woche[j]?'b':'i'));
      tage.append(feld);
    }
    $('Tag').hidden=false;$('Main').hidden=true;
    (liste.querySelector('[aria-current]')||$('TagZu')).focus({preventScroll:true});
  }
  return {knopf,geuebt,zeige};
}

function tonlauf({$,zeigen,abschliessen,taktnamen}){
  let noten,folge,idx,bars,pruefer,mikro=false,kennung=0,solo,erkannt,schwierig,nurFehler;
  const ziel=()=>noten?.[folge[idx]];
  function meldung(text,art=''){
    const el=$('TonInfo');
    if(el.textContent!==text)el.textContent=text;
    el.dataset.art=art;
  }
  const check=$('TonCheck'),anzeige=$('TonPegel');
  function startText(){
    $('TonMic').textContent=check.checked?'Mikro testen':'Mikro an';
  }
  check.onchange=()=>{
    startText();
    meldung(check.checked?'Dämpfe beim Start alle Saiten für eine Sekunde. Dann spielen wir los.':
      'Spiel die markierte Saite einzeln. Ich warte auf dich.');
  };
  function mikroAus(){
    ++kennung;
    if(mikro)g.Tuner.stop();
    mikro=false;
    anzeige.hidden=true;$('TonOption').hidden=false;startText();
    $('TonMic').setAttribute('aria-pressed','false');
  }
  function fortschritt(){
    $('TonZaehler').textContent=erkannt.size+' / '+folge.length+' erkannt';
    $('TonBalken').max=folge.length;$('TonBalken').value=erkannt.size;
  }
  function waehlen(i){
    idx=(i+folge.length)%folge.length;
    const z=ziel();
    $('TonNote').textContent=N.name(z.midi);
    fortschritt();
    $('TonOrt').textContent='Saite '+z.nr+' · '+(z.bund?'Bund '+z.bund:'leer');
    $('TonTakt').textContent=(nurFehler?'Wiederholung':'Ton '+(idx+1))+' · Takt '+(z.bar+1);
    zeigen(z);
  }
  function beginnen(auswahl){
    mikroAus();g.Sound?.stop();
    nurFehler=!!auswahl;
    folge=auswahl||noten.map((_,i)=>i);
    erkannt=new Set();schwierig=new Set();pruefer=N.pruefer();
    $('TonMic').hidden=false;$('TonNeu').hidden=true;$('TonFehler').hidden=true;
    waehlen(0);
    meldung(check.checked?'Dämpfe beim Start alle Saiten für eine Sekunde. Dann spielen wir los.':
      nurFehler?'Nur die schwierigen Stellen. Spiel jede Saite einzeln.':
      taktnamen(bars)+' · Spiel die markierte Saite einzeln. Ich warte auf dich.');
  }
  function oeffnen(u,bereich,alt){
    noten=N.folge(u,bereich);
    if(!noten.length){noten=null;return false}
    solo=u.id.startsWith('solo-');bars=bereich;
    $('TonLauf').hidden=false;
    beginnen();
    if(alt?.bereich===T.kennung(bars)&&alt.anzahl===noten.length&&Array.isArray(alt.fehl)){
      const offen=[...new Set(alt.fehl.filter(i=>Number.isInteger(i)&&i>=0&&i<noten.length))];
      if(offen.length)wiederholen(offen);
    }
    return true;
  }
  function wiederholen(liste){
    $('TonFehler').hidden=false;
    $('TonFehler').textContent=liste.length===1?'1 Stelle üben':liste.length+' Stellen üben';
    $('TonFehler').onclick=()=>beginnen(liste);
  }
  function fertig(){
    mikroAus();fortschritt();
    const fehl=[...schwierig].sort((a,b)=>a-b);
    abschliessen({bereich:T.kennung(bars),anzahl:noten.length,fehl},bars,nurFehler);
    $('TonMic').hidden=true;$('TonNeu').hidden=false;$('TonOption').hidden=true;
    if(fehl.length)wiederholen(fehl);
    meldung(fehl.length?'Alle Töne gefunden. Vertiefe die Stellen, bei denen du nachkorrigiert hast.':
      'Alle Töne getroffen! Jetzt im Rhythmus spielen.','gut');
  }
  const hilfe={
    messen:'Raumpegel · Saiten dämpfen',
    daempfen:'Saiten dämpfen · Musik oder Brummen prüfen',
    raum:'Umgebung zu laut · Musik kurz pausieren',
    start:'Bereit zum Spielen',
    bereit:'Mikro aktiv',
    klar:'Einzelton erkannt',
    still:'Kein Ton · Mikrofon und Abstand prüfen',
    leise:'Zu leise · Handy näher zur Gitarre',
    laut:'Zu laut · Mehr Abstand zur Gitarre',
    unklar:'Ton unklar · Andere Saiten dämpfen',
    fehlt:'Mikrofon erneut starten'
  };
  function zeigePegel({status,wert}){
    $('TonAusschlag').style.transform='scaleX('+wert/100+')';
    if(anzeige.dataset.status===status)return;
    anzeige.dataset.status=status;
    $('TonPegelText').textContent=hilfe[status];
    if(status==='start'){
      meldung('Jetzt '+N.name(ziel().midi)+' spielen. Der erste Treffer zählt.','gut');
    }
  }
  function hoeren(hz,zeit){
    const z=ziel(),r=pruefer.hoere(hz,z.midi,zeit);
    if(r.status==='passt'){
      erkannt.add(idx);
      if(erkannt.size===folge.length){fertig();return}
      let i=(idx+1)%folge.length;
      while(erkannt.has(i))i=(i+1)%folge.length;
      waehlen(i);
      meldung(N.name(z.midi)+' passt ✓  ·  Weiter mit '+N.name(ziel().midi),'gut');
    }else if(r.status==='falsch'){
      if(!erkannt.has(idx))schwierig.add(folge[idx]);
      const d=Math.abs(r.midi-z.midi);
      const delta=d&&Math.abs(Math.abs(r.cent)-d*100)<=25?(d===1?'1 Halbton':d+' Halbtöne'):Math.abs(r.cent)+' Cent';
      meldung('Ich höre '+N.name(r.midi)+' · '+delta+(r.cent>0?' zu hoch':' zu tief'),'daneben');
    }else if(r.status==='daempfen'&&z.midi===r.midi){
      meldung('Dämpfe kurz ab und spiel denselben Ton noch einmal.');
    }
  }
  $('TonMic').onclick=async()=>{
    if(mikro){mikroAus();meldung('Mikro aus · Deine Stelle bleibt erhalten.');return}
    g.Sound?.stop();pruefer.reset();
    const id=++kennung,vorab=check.checked,messen=N.mikrotest(vorab);
    mikro=true;$('TonOption').hidden=true;
    $('TonMic').textContent='Abbrechen';
    meldung('Warte auf die Mikrofonfreigabe …');
    const ok=await g.Tuner.start((p,pegel)=>{
      if(kennung!==id)return;
      const zeit=performance.now(),eingang=messen(pegel,p?.hz||0,zeit);
      zeigePegel(eingang);
      hoeren(eingang.hz,zeit);
    },text=>{
      if(kennung===id){mikroAus();meldung(text,'daneben')}
    },{hoheToene:true,pegel:true});
    if(id!==kennung)return;
    if(!ok){mikroAus();meldung('Kein Mikrofon verfügbar. Du kannst jeden Ton anhören.');return}
    $('TonMic').textContent='Mikro aus';$('TonMic').setAttribute('aria-pressed','true');
    zeigePegel({status:vorab?'messen':'bereit',wert:0});anzeige.hidden=false;
    meldung(vorab?'Eine Sekunde Ruhe, bitte. Ich prüfe die Umgebung.':'Ich höre zu. Lass nur die markierte Saite klingen.');
  };
  $('TonHilfe').onclick=async()=>{
    const z=ziel();mikroAus();g.Sound?.stop();
    const id=kennung;
    $('TonOption').hidden=$('TonMic').hidden;
    meldung('Vorbild '+N.name(z.midi)+' · Mikro aus');
    try{
      await g.Sound.vorspiel([{zeit:0,bis:.82,griff:[[z.nr,z.bund]],pegel:.88,plektrum:solo}],[],null,{etude:true});
    }catch{if(kennung===id)meldung('Der Vergleichston konnte nicht geladen werden.')}
  };
  $('TonNeu').onclick=()=>beginnen();
  function springen(i){
    if(i<0)return;
    g.Sound?.stop();waehlen(i);
    meldung(erkannt.has(idx)?'Diesen Ton hast du schon getroffen.':mikro?'Ich höre zu.':'Zum Mithören Mikro einschalten.');
  }
  function schliessen(){
    mikroAus();noten=null;
    $('TonLauf').hidden=true;
    $('TonFehler').onclick=null;
  }
  return {oeffnen,schliessen,ziel,weiter:d=>springen((idx+d+folge.length)%folge.length),
    stelle:(bar,i)=>springen(folge.findIndex(k=>noten[k].bar===bar&&noten[k].i===i))};
}
g.StudienPraxis=Object.freeze({tagesplan,tonlauf});
})(globalThis);
