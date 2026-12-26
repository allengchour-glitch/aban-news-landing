/* Rhythmusvergleich mit Gitarrenklängen. Die Messung liefert die Einsätze,
   die Aufgabe liefert die vorgesehenen Klänge. Es ist kein Mitschnitt nötig. */
(function(g){
'use strict';
const R=g.StudienRhythmus,P=g.StudienPlan;
const name=e=>P.klang[e.schlag]||'Zusatz';
const wann=e=>P.zaehlzeit(e.i);
function zeit(e){
  if(e.art==='fehlt')return 'fehlt';
  if(e.art==='extra')return 'zusätzlich';
  const ms=Math.round(Math.abs(e.delta)*1000);
  if(e.art==='passt')return ms?'✓ '+(e.delta<0?'−':'+')+ms+' ms':'✓ genau';
  return ms+' ms '+(e.art==='frueh'?'früh':'spät');
}
const technik={
  K:'Lass den Handballen neben dem Steg direkt zurückfedern.',
  N:'Die beiden Fingerkuppen landen zusammen auf dem Schlagbrett.',
  T:'Tippe mit der Fingerkuppe aus kurzer Distanz.',
  g:'Halte die Kuppe nah am Schlagbrett. Der Zwischenschlag bleibt leise.',
  X:'Hebe die gedämpfte Basssaite nur wenig an und lass sie los.',
  S:'Drehe den Unterarm leicht und lass den Daumen zurückfedern.'
};
function tipp(e){
  if(e.art==='extra')return 'Ich höre einen zusätzlichen Einsatz bei '+wann(e)+'. Dämpfe nach und lass die Pause stehen.';
  const aktion={frueh:'Warte noch einen Moment.',spaet:'Bereite die Hand etwas früher vor.',
    fehlt:'Hier fehlt ein Einsatz.',passt:'Im Zeitfenster.'};
  return name(e)+' auf '+wann(e)+' · '+aktion[e.art]+' '+technik[e.schlag];
}
function oeffnen({$,def,bars,bpm,zeigen}){
  const box=$('Taktcoach'),bereich=$('TaktVergleich'),tasten=$('TaktWahl');
  const vor=$('Vorbild'),nach=$('Nachklang'),halb=$('Halbtakt'),liste=$('TaktZeilen');
  const vorlage=R.vorlage(def,bars,bpm);
  let takte=vorlage,nummer=0,langsam=false,version=0,frame,aktiv,auswahl;
  const gemessen=()=>takte!==vorlage;
  const takt=()=>takte[nummer];
  function stop(){
    ++version;cancelAnimationFrame(frame);
    if(!aktiv)return;
    g.Sound?.stop();
    aktiv.textContent=aktiv===vor?'Vorbild':'Dein Timing';
    aktiv.setAttribute('aria-pressed','false');
    aktiv=null;
    $('TaktLauf').hidden=true;
  }
  function status(text){$('TaktStatus').textContent=text}
  async function abspielen(eigen){
    const knopf=eigen?nach:vor,pausieren=aktiv===knopf;
    stop();
    if(pausieren)return;
    for(const audio of $('Check').querySelectorAll('audio'))audio.pause();
    const id=version;
    aktiv=knopf;knopf.textContent='Stopp';knopf.setAttribute('aria-pressed','true');
    const {folge,klicks,dauer}=R.vorspiel(takt(),eigen,langsam);
    try{
      const start=await g.Sound.vorspiel(folge,klicks,null,{etude:true});
      if(id!==version)return;
      if(!Number.isFinite(start)){stop();return}
      const lauf=$('TaktLauf');
      lauf.hidden=false;lauf.max=dauer;
      function bild(){
        if(id!==version)return;
        const t=g.Sound.audible()-start;
        lauf.value=Math.max(0,t);
        if(t<dauer)frame=requestAnimationFrame(bild);
        else stop();
      }
      bild();
    }catch{
      if(id===version){stop();status('Die Gitarrenklänge konnten nicht geladen werden.')}
    }
  }
  function waehlen(e,knopf){
    auswahl=e;
    for(const k of liste.children)k.setAttribute('aria-pressed',String(k===knopf));
    $('TaktRat').textContent=tipp(e);
    const tempo=Math.max(36,bpm-(e.art==='passt'?0:6));
    const ansicht=$('Film').hidden?' üben':' in 3D';
    $('Takt3d').textContent='Schlag '+wann(e)+ansicht+' · '+tempo+' BPM';
  }
  function anzeigen(){
    stop();
    const t=takt();
    tasten.replaceChildren();
    takte.forEach((x,i)=>{
      const b=document.createElement('button');b.type='button';
      b.textContent='Takt '+(x.bar+1)+(gemessen()?' · '+x.genau+'/'+x.gesamt+(x.extra?' (+'+x.extra+')':''):'');
      b.setAttribute('aria-pressed',String(i===nummer));
      b.onclick=()=>{nummer=i;anzeigen();tasten.children[i].focus({preventScroll:true})};
      tasten.append(b);
    });
    tasten.hidden=takte.length===1;
    nach.hidden=bereich.hidden=!gemessen();
    liste.replaceChildren();
    const titel='Takt '+(t.bar+1)+' · '+def.anzeige.takte[nummer];
    $('TaktName').textContent=titel;
    status(gemessen()?'«Dein Timing» spielt die gemessenen Einsätze mit den Klängen der Aufgabe nach.'+
      (t.extra?' Ein heller Klick markiert Extras.':''):(takte.length===2?
        'Hör dir die Takte einzeln an. Im Test spielst du beide nacheinander.':
        'Hör den Takt einmal an. Nach dem Einzählen spielst du selbst.'));
    if(!gemessen())return;
    $('TaktFenster').textContent='Im Takt ±'+Math.round(1000*t.exact)+' ms';
    // Ein Balken pro Anschlag. Die Mitte ist sein Sollzeitpunkt.
    const rand=Math.max(.10,...t.ereignisse.map(e=>Math.abs(e.delta||0)))*1.15;
    liste.style.setProperty('--fenster',100*t.exact/rand+'%');
    for(const e of t.ereignisse){
      const b=document.createElement('button');b.type='button';b.dataset.art=e.art;
      b.setAttribute('aria-label','Schlag '+wann(e)+' · '+name(e)+' · '+zeit(e).replace('✓','im Takt'));
      const z=document.createElement('b'),klang=document.createElement('span'),spur=document.createElement('span'),wert=document.createElement('span');
      z.textContent=wann(e);klang.textContent=name(e);wert.textContent=zeit(e);
      spur.className='sdZeitspur';spur.setAttribute('aria-hidden','true');
      const punkt=document.createElement('i');
      punkt.style.left=(50+50*(e.delta||0)/rand)+'%';
      spur.append(punkt);b.append(z,klang,spur,wert);liste.append(b);
      b.onclick=()=>waehlen(e,b);
    }
    if(t.ereignisse.length){
      const e=t.fokus||t.ereignisse[0];
      const knopf=liste.children[t.ereignisse.indexOf(e)];
      waehlen(e,knopf);
      // Nur die Liste verschieben, damit der ganze Taktkopf stehen bleibt.
      liste.scrollTop=0;
      const unten=knopf.getBoundingClientRect().bottom-liste.getBoundingClientRect().bottom;
      if(unten>0)liste.scrollTop=unten+2;
    }
    $('Takt3d').hidden=$('TaktRat').hidden=!t.ereignisse.length;
  }
  function schliessen(){
    stop();box.hidden=true;$('Zwischen').hidden=true;
    $('Check').removeEventListener('play',stop,true);
    vor.onclick=nach.onclick=halb.onclick=$('Takt3d').onclick=$('TaktNeu').onclick=null;
    tasten.replaceChildren();liste.replaceChildren();
  }
  $('Check').addEventListener('play',stop,true);
  vor.onclick=()=>abspielen(false);
  nach.onclick=()=>abspielen(true);
  halb.setAttribute('aria-pressed','false');
  halb.onclick=()=>{
    stop();langsam=!langsam;
    halb.setAttribute('aria-pressed',String(langsam));
  };
  $('TaktNeu').onclick=()=>{
    const knopf=$('Check').querySelector('.bc-action');
    if(knopf&&!knopf.classList.contains('bc-stop')){
      knopf.focus({preventScroll:true});
      knopf.click();
    }
  };
  $('Takt3d').onclick=()=>{
    stop();zeigen(takt().bar,auswahl,Math.max(36,bpm-(auswahl.art==='passt'?0:6)));
  };
  box.hidden=false;anzeigen();
  return {
    stop,schliessen,
    start(){
      stop();box.hidden=true;$('Zwischen').hidden=true;
      $('Testinfo').hidden=false;takte=vorlage;box.closest('dialog').scrollTop=0;
    },
    zwischen(d){
      const t=R.auswerten(def,d,bars)[0];
      if(!t||!t.gesamt)return;
      const e=t.fokus;
      $('Zwischen').textContent='Takt '+(t.bar+1)+' · '+t.genau+'/'+t.gesamt+' im Takt'+
        (e?' · '+name(e)+' auf '+wann(e)+' '+zeit(e):' ✓');
      $('Zwischen').hidden=false;
    },
    ende(){
      $('Zwischen').hidden=true;box.hidden=false;anzeigen();
    },
    ergebnis(d,fokus){
      const neu=R.auswerten(def,d,bars);
      if(!neu.length)return;
      takte=neu;nummer=Math.max(0,bars.indexOf(fokus?.bar));
      $('Testinfo').hidden=true;box.hidden=false;anzeigen();
      box.closest('dialog').scrollTop=0;
    }
  };
}
g.StudienTaktcoach=Object.freeze({oeffnen});
})(globalThis);
