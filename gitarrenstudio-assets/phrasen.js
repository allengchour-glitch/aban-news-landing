/* Zwei Durchgänge je Tempo. Die Zeittabelle gilt für beide Gitarren,
   den Klick und die Anzeige. Am Übergang bleibt kein Takt frei. */
window.Phrasen=(()=>{
  'use strict';
  function treppe({start,ziel,plus},laenge,steps) {
    if(!plus || start>=ziel) return null;
    const block=2*laenge, stufen=[];
    let zeit=0;
    for(let bpm=start; ; bpm=Math.min(ziel,bpm+plus)) {
      const interval=240/(bpm*steps);
      stufen.push({bpm,zeit,interval,beginn:stufen.length*block});
      if(bpm>=ziel) break;
      zeit+=interval*block;
    }
    const stufe=i=>stufen[Math.min(stufen.length-1,Math.floor(i/block))];
    return {
      stufe,
      zeit(i) {
        const s=stufe(i);
        return s.zeit+(i-s.beginn)*s.interval;
      },
      // Nach einem inaktiven Tab sofort in den richtigen Takt springen.
      slot(t) {
        let i=stufen.length-1;
        while(i>0 && t<stufen[i].zeit) i--;
        const s=stufen[i];
        return s.beginn+Math.floor((t-s.zeit)/s.interval);
      }
    };
  }
  function einrichten(starten,beenden) {
    const box=document.createElement('details');
    box.id='stPhrase';
    box.innerHTML=`
      <summary><b>A–B</b><span>Takte üben</span><small>Mit Tempotreppe</small></summary>
      <div class="phPlan">
        <label>Von Takt<select name="von"></select></label>
        <label>Bis Takt<select name="bis"></select></label>
        <label>Start · BPM<input name="start" type="number" min="30" max="160" inputmode="numeric" required></label>
        <label>Ziel · BPM<input name="ziel" type="number" min="30" max="160" inputmode="numeric" required></label>
        <label class="phPlus">Alle 2 Runden<select name="plus"></select></label>
        <button type="button" class="phLos"><svg aria-hidden="true"><use href="#play"/></svg>Schleife starten</button>
      </div>`;
    const aus=document.createElement('button');
    aus.type='button'; aus.id='phEnde'; aus.textContent='Beenden';
    const reihe=document.createElement('div');
    reihe.className='phLeiste';
    reihe.append(box,aus);
    document.getElementById('stueckStatus').after(reihe);
    const {von,bis,start,ziel,plus}=Object.fromEntries([...box.querySelectorAll('[name]')].map(el=>[el.name,el]));
    const los=box.querySelector('.phLos');
    const schritte=[0,1,2,4,6,8];
    plus.replaceChildren(...schritte.map(i=>new Option(i?'+'+i+' BPM':'Konstant',i)));
    function pruefen() {
      ziel.disabled=Number(plus.value)===0;
      ziel.setCustomValidity(!ziel.disabled&&+ziel.value<+start.value?'Das Zieltempo liegt unter dem Starttempo.':'');
    }
    von.onchange=()=>{vorgabe=false;if(+von.value>+bis.value)bis.value=von.value};
    bis.onchange=()=>{vorgabe=false;if(+bis.value<+von.value)von.value=bis.value};
    plus.onchange=start.oninput=ziel.oninput=pruefen;
    aus.onclick=beenden;
    // Beim ersten Öffnen an der aktuellen Stelle ansetzen. Die gespeicherte
    // Auswahl oder schon bearbeitete Felder bleiben danach unberührt.
    box.ontoggle=()=>{
      if(!box.open||!vorgabe)return;
      const nr=+document.getElementById('stTakt').value;
      if(nr>0) {
        von.value=nr;
        bis.value=Math.min(bis.options.length,nr+1);
      }
      vorgabe=false;
    };
    let vorgabe=false;
    los.onclick=()=>{
      pruefen();
      if(!start.reportValidity() || !ziel.reportValidity())return;
      box.open=false;
      starten({von:+von.value,bis:+bis.value,start:+start.value,ziel:ziel.disabled?+start.value:+ziel.value,plus:+plus.value});
    };
    const tempo=x=>Number.isInteger(x)&&x>=30&&x<=160;
    function laden(alt,nr,anzahl,bpm,original) {
      box.open=false;
      const takt=n=>Number.isInteger(n)&&n>0&&n<=anzahl;
      vorgabe=!takt(alt?.von);
      const werte=()=>Array.from({length:anzahl},(_,i)=>new Option(i+1,i+1));
      von.replaceChildren(...werte()); bis.replaceChildren(...werte());
      von.value=takt(alt?.von)?alt.von:nr;
      bis.value=takt(alt?.bis)&&alt.bis>=+von.value?alt.bis:Math.min(anzahl,+von.value+1);
      plus.value=schritte.includes(alt?.plus)?alt.plus:4;
      start.value=tempo(alt?.start)?alt.start:Math.max(30,Math.min(bpm,Math.round(original*.8)));
      ziel.value=tempo(alt?.ziel)?Math.max(+start.value,alt.ziel):Math.max(+start.value,original);
      pruefen();
    }
    function zeigen(mit,aktiv) {
      reihe.hidden=!mit;
      if(!mit)box.open=false;
      aus.hidden=!aktiv;
      reihe.classList.toggle('phAktiv',!!aktiv);
      box.querySelector('summary span').textContent=aktiv?'Takt '+aktiv.von+(aktiv.bis===aktiv.von?'':'–'+aktiv.bis):'Takte üben';
      box.querySelector('small').textContent=aktiv?(aktiv.plus&&aktiv.start<aktiv.ziel?'→ '+aktiv.ziel+' BPM':'Konstant'):'Mit Tempotreppe';
    }
    return {laden,zeigen};
  }
  return Object.freeze({einrichten,treppe});
})();
