/* Tipps vom Lehrer: je Lektion sechs Tipps, ein Tipp des Tages und ein passender Tipp nach jedem Takt-Test.
   Texte aus tipps-<kurs>.json, Daniels Aufnahmen aus tipps/t<kennung>.js (erst beim Öffnen der Lektion). */
window.TippsUI=(()=>{
  'use strict';
  const KURSE=['kurs','percussion','meister','reise'],V='2';
  const daten={},pakete=new Map();
  let jetzt=null; // {k, nr, tipps}
  const $=id=>document.getElementById(id);
  const id=(k,nr,i)=>10000+k*1000+nr*10+i;
  const tag=()=>Math.floor(Date.now()/864e5);
  const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[c]);

  function json(k){
    if(!daten[k])daten[k]=fetch('gitarrenstudio-assets/tipps-'+KURSE[k]+'.json?v='+V).then(r=>r.ok?r.json():{}).catch(()=>({}));
    return daten[k];
  }
  function paket(basis){
    if(pakete.has(basis))return pakete.get(basis);
    const p=new Promise(ok=>{
      const s=document.createElement('script');
      s.src='gitarrenstudio-assets/tipps/t'+basis+'.js?v='+V;
      s.onload=()=>{s.remove();ok(!!window.Lehrertipps?.[basis])};
      s.onerror=()=>{s.remove();pakete.delete(basis);ok(false)};
      document.head.append(s);
    });
    pakete.set(basis,p);
    return p;
  }
  // Tipp nach dem Takt-Test: 0 alles sitzt, 1 fast, 2 zu früh, 3 zu spät, 4 noch unsicher.
  const NACH={0:['Tempo','Mut'],1:['Hören','Übe-Idee'],2:['Tempo','Hören'],3:['Tempo','Haltung'],4:['Häufiger Fehler','Übe-Idee']};

  // Für Fortgeschrittene: Grundlagen-Tipps (Haltung, Mut) nicht zeigen.
  const GRUND=['Haltung','Mut'];
  const profiModus=()=>document.body.classList.contains('fortgeschritten');
  const passend=t=>t.map((x,i)=>i).filter(i=>!profiModus()||!GRUND.includes(t[i].art));
  function knopf(i){return '<button class="text tippHoeren" data-tipp="'+i+'" hidden aria-label="Tipp anhören">Hören</button>'}
  function zeichnen(){
    const box=$('lehrerTipps'),tt=$('tippTag');
    if(!box||!tt)return;
    const t=jetzt?.tipps;
    box.hidden=tt.hidden=!t?.length;
    if(!t?.length)return;
    const wahl=passend(t),heute=wahl[tag()%wahl.length];
    tt.dataset.i=heute;
    tt.querySelector('span').innerHTML='<em>'+esc(t[heute].art)+'</em> '+esc(t[heute].text)+' '+knopf(heute);
    box.querySelector('ol').innerHTML=t.map((x,i)=>'<li data-art="'+esc(x.art)+'"><em>'+esc(x.art)+'</em> '+esc(x.text)+' '+knopf(i)+'</li>').join('');
    const {k,nr}=jetzt;
    paket(id(k,nr,0)).then(da=>{
      if(!da||jetzt?.k!==k||jetzt?.nr!==nr)return;
      document.querySelectorAll('.tippHoeren').forEach(b=>b.hidden=!window.Lehrertipps?.[id(k,nr,Number(b.dataset.tipp))]);
    });
  }
  async function zeigen(k,nr){
    jetzt={k,nr,tipps:null};
    const j=await json(k);
    if(jetzt.k!==k||jetzt.nr!==nr)return;
    jetzt.tipps=Array.isArray(j[nr])?j[nr]:null;
    zeichnen();
  }
  function nachVersuch(fb){
    const r=$('result'),t=jetzt?.tipps;
    if(!r||!t?.length)return;
    const arten=NACH[fb]||NACH[4];
    const gut=arten.filter(a=>!profiModus()||!GRUND.includes(a));
    const i=Math.max(0,t.findIndex(x=>x.art===(gut.length?gut:['Übe-Idee'])[tag()%(gut.length||1)])),p=document.createElement('p');
    p.className='tippVersuch';
    p.innerHTML='<b>Tipp vom Lehrer</b> '+esc(t[i].text)+' '+knopf(i);
    r.append(p);
    const b=p.querySelector('button');
    if(window.Lehrertipps?.[id(jetzt.k,jetzt.nr,i)])b.hidden=false;
  }
  function hoeren(i){
    if(jetzt)spielen(id(jetzt.k,jetzt.nr,i));
  }
  function spielen(n){
    if(!window.Lehrertipps?.[n]||!window.Sound)return false;
    window.Handbild?.prepare?.(true);
    document.body.dataset.lehrer='talk';
    Sound.voice(n,()=>{window.Handbild?.stop?.();document.body.dataset.lehrer=''},window.Handbild?.speak).catch(()=>{document.body.dataset.lehrer=''});
    return true;
  }
  document.addEventListener('click',e=>{
    const b=e.target.closest('.tippHoeren');
    if(b){e.preventDefault();hoeren(Number(b.dataset.tipp))}
  });
  function neu(){if(jetzt?.tipps)zeichnen()}
  return Object.freeze({zeigen,neu,nachVersuch,hoeren,spielen,paket,id,kurse:KURSE});
})();
/* Schalter «Fortgeschritten»: blendet die Einstiegs-Stufe und Grundlagen-Tipps aus (gespeichert). */
(()=>{
  const K=window.Schueler?.key('aban.fortgeschritten.v1')||'aban.fortgeschritten.v1';
  const b=document.getElementById('fortgeschritten');
  let an=false;try{an=localStorage.getItem(K)==='1'}catch(_){}
  const setzen=v=>{an=v;document.body.classList.toggle('fortgeschritten',v);if(b){b.setAttribute('aria-pressed',String(v));b.textContent=v?'Fortgeschritten: Grundlagen einblenden':'Fortgeschritten: Grundlagen ausblenden'}
    try{localStorage.setItem(K,v?'1':'0')}catch(_){}window.TippsUI?.neu()};
  setzen(an);
  if(b)b.onclick=()=>{setzen(!an);document.getElementById('mehr')?.removeAttribute('open')};
})();
