/* Ein Übergang aus der laufenden Lektion. Die Positionen sind Rasterplätze,
   keine Symbolsuche. So bleibt derselbe Griff im zweiten Takt unterscheidbar. */
window.Kurswechsel=(()=>{
  'use strict';
  const akkord=k=>/^[EAD]$/.test(k);
  const melodie=k=>/^[0-6]$/.test(k);
  const namen=['','hohes e','H','G','D','A','tiefes E'];
  const finger=['','Zeigefinger','Mittelfinger','Ringfinger','kleiner Finger'];
  const tipp={
    EA:'Mittel- und Ringfinger gemeinsam eine Saite höher setzen. Der Zeigefinger landet auf H im ersten Bund.',
    AE:'Zeigefinger lösen. Mittel- und Ringfinger zusammen im zweiten Bund zu den dickeren Saiten bewegen.',
    AD:'Den Zeigefinger von H auf G führen. Der Ringfinger landet auf H im dritten Bund. Die D-Saite bleibt frei.',
    DA:'Den Zeigefinger auf H zurücksetzen. Mittel- und Ringfinger landen nebeneinander auf D und G.',
    ED:'Ziele mit dem Ringfinger auf H im dritten Bund. Die hohe e greift der Mittelfinger im zweiten Bund.',
    DE:'Den Zeigefinger anheben. Mittel- und Ringfinger setzen auf A und D auf. Der Daumen streicht ab Saite vier.',
    K:'Der weiche Handballen federt direkt neben dem Steg zurück.',
    T:'Zeige- und Mittelfinger landen mit den Kuppen auf dem Schlagbrett.',
    g:'Beide Kuppen bleiben dicht über dem Schlagbrett. Der Tap ist kaum hörbar.',
    N:'Der Akzent kommt aus dem Handgelenk. Zwei Fingerkuppen treffen das Schlagbrett gleichzeitig.',
    S:'Links die Saiten locker dämpfen. Der Daumen federt von der tiefen E-Saite zurück.',
    X:'Die tiefe E-Saite leicht anheben und auf die Bünde zurückschnellen lassen. Links dämpfen.',
    F:'Den Mittelfinger am Daumen vorbeischnippen.'
  };
  const ort={K:'Am Steg',T:'Schlagbrett',g:'Schlagbrett',N:'Schlagbrett',S:'Saite 6',X:'Saite 6',F:'In der Luft'};
  function paare(muster){
    const alle=[...muster].map((k,i)=>({k,i})).filter(p=>p.k!=='.');
    const toene=alle.filter(p=>akkord(p.k)||melodie(p.k));
    const liste=toene.length>1?toene:alle;
    const folge=[];
    for(let i=1;i<liste.length;i++){
      const von=liste[i-1],zu=liste[i];
      if(von.k!==zu.k)folge.push({von,zu,teil:muster.slice(von.i,zu.i+1)});
    }
    return folge;
  }
  function takt(i,schritte,bar,pro){
    const n=schritte/4,platz=i%schritte;
    const teil=({2:['',' &'],3:pro?['',' te',' le']:['',' tri',' o'],4:['',' e',' &',' a']})[n];
    return 'Takt '+(bar==='b'||i>=schritte?2:1)+' · '+(1+Math.floor(platz/n))+teil[platz%n];
  }
  function hinweis(a,b){
    if(melodie(b)){
      const {string,fret,pose}=SAITE[b],griff=Griffziele.griffe[pose][0][0];
      const links=fret?finger[griff]+' auf Saite '+string+' im '+fret+'. Bund.':'Saite '+string+' leer schwingen lassen.';
      return links+' Rechts zupft der '+(string===1?'Mittelfinger':'Zeigefinger')+'.';
    }
    if(tipp[a+b])return tipp[a+b];
    if(akkord(b))return 'Den Griff vor dem Ton vorbereiten. Der Daumen beginnt auf Saite '+Sound.tab[b].trimEnd().length+'.';
    return tipp[b]||'Beide Bewegungen langsam verbinden.';
  }
  // Klassisches Griffdiagramm. Saiten 6 bis 1 von links nach rechts.
  // Auch bei einem Teilabschlag die gesamte Greifhand zeigen.
  function diagramm(k){
    const hand=Griffziele.griffe[k],ab=Sound.tab[k].trimEnd().length;
    let bild='<svg class="kwGriff" viewBox="0 0 100 75" aria-hidden="true">';
    for(let i=0;i<4;i++)bild+='<path d="M10 '+(14+18*i)+'h80" stroke-width="'+(i?1:3)+'"/>';
    for(let s=6;s>=1;s--){
      const x=10+(6-s)*16,p=hand.find(g=>g[1]===s);
      bild+='<path d="M'+x+' 14v54" opacity="'+(s<=ab?1:.4)+'"/>';
      if(s>ab)bild+='<path d="M'+(x-3)+' 4l6 6m0-6-6 6"/>';
      else if(!p)bild+='<circle cx="'+x+'" cy="7" r="3"/>';
      if(p){
        const y=5+p[2]*18;
        bild+='<circle class="kwKuppe" cx="'+x+'" cy="'+y+'" r="7.6"/><text x="'+x+'" y="'+(y+4)+'">'+p[0]+'</text>';
      }
    }
    return bild+'</svg>';
  }
  function init(kurs){
    const $=id=>document.getElementById(id);
    const start=$('kwStart'),box=$('kurswechsel'),stage=start.closest('.stage');
    const regler=$('kwZeit'),los=$('kwLos'),uhr=$('kwUhr'),beat=$('kwBeat'),loop=$('kwLoop');
    const tempi=[...box.querySelectorAll('[data-kw-tempo]')];
    const gedrueckt=(b,v)=>b.setAttribute('aria-pressed',String(v));
    let liste=[],index=0,schritte,bar,tempo=.75,mitBeat=true,kreis=false,original,haltung;
    let lauf=0,frame=0,aktiv=false,einzelton=false,blick,letzteZelle=-1,zeit=0;
    function planen(muster,n,abschnitt,frei){
      schritte=n;bar=abschnitt;original=muster;
      liste=frei?paare(muster):[];
      start.hidden=!liste.length;
    }
    function tempoJetzt(){return kurs.bpm()*tempo}
    function raster(){return 240/(tempoJetzt()*schritte)}
    function folge(){
      const {teil}=liste[index];
      return mitBeat?teil:teil[0]+'.'.repeat(teil.length-2)+teil.at(-1);
    }
    function karte(knopf,p){
      const k=p.k,ton=SAITE[k];
      const name=akkord(k)||ton?kurs.sign(k):kurs.names[k];
      const wo=ton?'Saite '+ton.string+' · '+(ton.fret?'Bund '+ton.fret:'leer'):
        akkord(k)?'↓ '+Sound.tab[k].trimEnd().length+' → 1':ort[k];
      const klein=takt(p.i,schritte,bar,kurs.pro?.());
      knopf.innerHTML='<span><small>'+klein+'</small><b>'+name+'</b><em>'+wo+'</em></span>'+
        (akkord(k)?diagramm(k):'');
      const hand=akkord(k)?Griffziele.griffe[k].map(([f,s,n])=>finger[f]+' auf '+namen[s]+', Bund '+n).join('. '):'';
      knopf.setAttribute('aria-label',klein+', '+kurs.names[k]+' anhören. '+wo+'. '+hand);
    }
    function beschriften(){
      const {von,zu,teil}=liste[index];
      haltung=Handbild.griffAn(original,von.i).ziel;
      $('kwTitel').textContent='Wechsel '+(index+1)+' / '+liste.length;
      $('kwVor').disabled=index===0;
      $('kwNach').disabled=index===liste.length-1;
      karte($('kwVon'),von);karte($('kwZuGriff'),zu);
      const text=hinweis(von.k,zu.k);
      $('kwText').textContent=mitBeat&&/[SX]/.test(teil.slice(1,-1))?
        'Zwischen den Griffen kurz alle Saiten dämpfen. '+hinweis('',zu.k):text;
      $('kwText').dataset.tipp=$('kwText').textContent;
      beat.hidden=!/[KTgNSXF]/.test(teil.slice(1,-1));
      gedrueckt(beat,mitBeat);gedrueckt(loop,kreis);
      tempi.forEach(b=>gedrueckt(b,Number(b.dataset.kwTempo)===tempo));
      const muster=folge();
      regler.max=Math.round(1000*raster()*(muster.length-1));
      $('kwMarken').innerHTML=[...muster].map((c,i)=>c==='.'?'':'<i style="left:'+100*i/(muster.length-1)+'%"></i>').join('');
      letzteZelle=-1;
    }
    function position(t){
      const {von,zu}=liste[index];
      const dt=raster(),dauer=dt*(zu.i-von.i);
      zeit=t>=dauer-1e-7?dauer:Math.max(0,t);
      regler.value=Math.round(1000*zeit);
      const pos=von.i+Math.floor(zeit/dt+1e-7);
      if(pos!==letzteZelle){
        letzteZelle=pos;
        kurs.markieren(pos);
        const platz=takt(pos,schritte,bar,kurs.pro?.());
        $('status').textContent=platz+' · '+Number(tempoJetzt().toFixed(2))+' BPM';
        uhr.value=platz;
        regler.setAttribute('aria-valuetext',platz);
      }
      const punkt=zeit===0?'von':zeit===dauer?'zu':'weg';
      if(box.dataset.punkt!==punkt)box.dataset.punkt=punkt;
    }
    function symbol(an){
      aktiv=an;
      box.dataset.spielt=String(an);
      for(const btn of [los,$('listen')]){
        btn.querySelector('use').setAttribute('href',an?'#stop':'#play');
        btn.setAttribute('aria-label',an?'Wechsel anhalten':'Wechsel abspielen');
      }
      los.lastElementChild.textContent=an?'Anhalten':'Vorspielen';
    }
    function halt(){
      lauf++;einzelton=false;cancelAnimationFrame(frame);
      window.DanielCoach?.ruhe();
      Sound.stop();symbol(false);
    }
    // An den Enden einen tatsächlich gegriffenen Finger einzeln anhören.
    // Während des Umgreifens sind die gestrichelten Zielpunkte noch frei.
    function fingerTon(nr){
      const {von,zu}=liste[index],k=zeit===0?von.k:zu.k;
      const pose=SAITE[k]?.pose||k;
      const griff=Griffziele.griffe[pose]?.find(g=>g[1]===nr);
      if(!griff)return;
      halt();
      const [f,,bund]=griff;
      const saite={nr,bund};
      zeigen(zeit,saite);
      $('kwText').textContent=(f?finger[f]+' · ':'')+'Saite '+nr+' ('+namen[nr]+') · '+(bund?bund+'. Bund':'leer')+
        (akkord(k)&&nr>Sound.tab[k].trimEnd().length?'. Beim Abschlag bleibt diese Saite stumm.':'.');
      const id=lauf;
      einzelton=true;
      Sound.tone('n'+nr,bund,at=>{
        if(id!==lauf)return;
        saite.start=at;
        Handbild.wake();
      }).catch(()=>fehler(id));
    }
    function zeigen(t,saite=null){
      const rat=$('kwText');
      if(rat.textContent!==rat.dataset.tipp)rat.textContent=rat.dataset.tipp;
      position(t);
      const {von,zu}=liste[index],k=zeit===0?von.k:zeit===(zu.i-von.i)*raster()?zu.k:null;
      const tippen=k&&(akkord(k)||melodie(k))?fingerTon:null;
      Handbild.run(folge(),tempoJetzt(),{interval:raster(),steps:schritte,start:0,now:()=>zeit,
        standbild:true,offset:von.i,haltung,tippen,saite},1);
    }
    function punkt(ende,ton=true){
      halt();
      const muster=folge(),k=ende?muster.at(-1):muster[0];
      zeigen(ende?(muster.length-1)*raster():0);
      if(ton){
        const id=lauf;
        einzelton=true;
        Sound.pad(k).catch(()=>fehler(id));
      }
    }
    function mitte(){
      halt();
      zeigen(Handbild.griffmitte(folge(),raster(),haltung));
    }
    function fehler(id){
      if(id!==lauf)return;
      halt();$('kwText').textContent='Ton nicht verfügbar. Die Bewegung kannst du am Regler ansehen.';
    }
    function vorspiel(){
      halt();symbol(true);
      $('kwText').textContent=$('kwText').dataset.tipp;
      const id=lauf,dt=raster(),teil=folge(),bpm=tempoJetzt();
      const muster=teil+'.'.repeat(Math.max(0,Math.ceil(.65/dt)-1));
      position(0);
      Sound.start({pattern:muster,steps:schritte,bpm,ansetzen:true,offset:liste[index].von.i,
        onReady(uhr){
          if(id!==lauf)return;
          Handbild.run(muster,bpm,{...uhr,haltung},1);
          function tick(){
            if(id!==lauf)return;
            position(Sound.audible()-uhr.start);
            frame=requestAnimationFrame(tick);
          }
          tick();
        },
        onDone(){
          if(id!==lauf)return;
          cancelAnimationFrame(frame);
          if(kreis){vorspiel();return}
          symbol(false);zeigen(dt*(teil.length-1));
        }
      }).catch(()=>fehler(id));
    }
    function spielen(){
      if(!aktiv){vorspiel();return}
      halt();zeigen(zeit);
    }
    function ausschnitt(i,abspielen){
      index=i;beschriften();
      if(abspielen)vonVorn();else punkt(false,false);
    }
    function vonVorn(){zeigen(0);vorspiel()}
    function oeffnen(i=0,auto=true){
      if(!liste[i]||!box.hidden)return false;
      kurs.beginnen();
      stage.classList.add('wechselAktiv');
      box.hidden=false;start.setAttribute('aria-expanded','true');
      const p=liste[i];
      blick=Handbild.wechselblick(akkord(p.zu.k)||melodie(p.zu.k)?'links':'rechts');
      ausschnitt(i,auto&&!matchMedia('(prefers-reduced-motion: reduce)').matches);
      $('photo').scrollIntoView({block:'start',behavior:'instant'});
      los.focus({preventScroll:true});
      return true;
    }
    function schliessen(){
      if(box.hidden)return;
      halt();kreis=false;mitBeat=true;
      box.hidden=true;start.setAttribute('aria-expanded','false');
      stage.classList.remove('wechselAktiv');
      blick?.();blick=null;
    }
    function aus(){kurs.stop();start.focus({preventScroll:true})}
    function durch(d){
      if(liste[index+d])ausschnitt(index+d,aktiv);
    }
    function tempoSetzen(t){
      const fort=aktiv,anteil=zeit/raster();
      halt();tempo=t;beschriften();
      if(fort)vonVorn();else zeigen(anteil*raster());
    }
    function rat(){
      if(aktiv)spielen();else if(einzelton)halt();
      window.DanielCoach?.sage($('kwText').textContent);
    }
    start.onclick=()=>oeffnen();
    $('kwVor').onclick=()=>durch(-1);
    $('kwNach').onclick=()=>durch(1);
    $('kwZu').onclick=aus;
    $('kwVon').onclick=()=>punkt(false);
    $('kwZuGriff').onclick=()=>punkt(true);
    $('kwRat').onclick=rat;
    $('kwWeg').onclick=mitte;
    los.onclick=spielen;
    regler.oninput=()=>{
      const t=regler.valueAsNumber;
      if(aktiv||einzelton||window.DanielCoach?.spricht)halt();
      zeigen(t===Number(regler.max)?raster()*(folge().length-1):t/1000);
    };
    for(const b of tempi)b.onclick=()=>tempoSetzen(Number(b.dataset.kwTempo));
    beat.onclick=()=>{mitBeat=!mitBeat;beschriften();vonVorn()};
    loop.onclick=()=>{kreis=!kreis;gedrueckt(loop,kreis);if(kreis&&!aktiv)vonVorn()};
    document.addEventListener('keydown',e=>{
      if(box.hidden||e.key!=='Escape'||document.querySelector('dialog[open]')||$('photo').classList.contains('grossBild'))return;
      e.preventDefault();aus();
    });
    function befehl(ziel,aktion){
      if(box.hidden)return /^(?:wechsel|wechsel hier|wechsel in der lektion|diesen wechsel)$/.test(ziel)&&oeffnen();
      if(aktion==='stopp'||aktion==='schliessen'||ziel==='wechsel beenden')aus();
      else if(aktion==='naechster'||ziel==='naechster wechsel')durch(1);
      else if(aktion==='zurueck'||ziel==='voriger wechsel')durch(-1);
      else if(aktion==='pause'){if(aktiv)spielen()}
      else if(aktion==='wiederholen'||aktion==='spielen'||aktion==='weiter')vorspiel();
      else if(aktion==='langsamer'||aktion==='schneller')tempoSetzen(Math.max(.5,Math.min(1,tempo+(aktion==='langsamer'?-.25:.25))));
      else if(aktion==='tipp')rat();
      else if(ziel==='erster griff'||ziel==='erster anschlag')punkt(false);
      else if(ziel==='zielgriff'||ziel==='zweiter anschlag')punkt(true);
      else if(ziel==='umgreifen'||ziel==='bewegung anhalten')mitte();
      else if(ziel==='halbes tempo')tempoSetzen(.5);
      else if(ziel==='volles tempo')tempoSetzen(1);
      else return false;
      return true;
    }
    return {planen,oeffnen,schliessen,spielen,befehl};
  }
  return {init,paare,takt};
})();
