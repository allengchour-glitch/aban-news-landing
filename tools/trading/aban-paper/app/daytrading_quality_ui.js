import {qualityReport,QUALITY} from './daytrading_quality.js';
import {STRATEGIES} from './daytrading_kern.js';
export function qualityPanel({markets,ready}){
  const $=id=>document.getElementById(id),money=n=>n.toLocaleString('de-DE',{minimumFractionDigits:2,maximumFractionDigits:2});
  const stamp=t=>new Date(t).toLocaleString('de-DE',{timeZone:'Europe/Zurich'});
  let revision=0,report=null;
  function show(value){
    if(value?.format!=='aban-strategie-pruefstand'||value.version!==1||value.results?.length!==8||value.folds?.length!==6)throw Error('Prüfbericht unlesbar.');
    if(value.results.some(r=>![r.net,r.stressNet,r.count,r.fees].every(Number.isFinite)))throw Error('Ungültige Prüfzahlen.');
    report=value;
    $('quality-period').textContent=stamp(value.from)+' bis '+stamp(value.to)+' · '+value.minutesPerMarket+' Minuten je Markt · drei zeitlich folgende Testfenster';
    $('quality-verdict').textContent=value.results.every(r=>r.net<=0)?'Kein positiver Kandidat in den Testfenstern. Nicht handeln bleibt der Vergleich mit 0 USDT.':'Einzelne positive Testwerte sind noch kein unabhängiger Gewinnnachweis.';
    $('quality-coverage').textContent='Beobachtung '+(value.minutesPerMarket/1440).toLocaleString('de-DE',{maximumFractionDigits:2})+' Tage / gesetzte Mindestdauer '+QUALITY.minMinutes/1440+' Tage · mindestens '+QUALITY.minTestTrades+' Testabschlüsse je Kombination. Keine automatische Handelsfreigabe.';
    const body=$('quality-results');body.replaceChildren();
    for(const r of value.results){const tr=document.createElement('tr'),passed=Object.values(r.checks).filter(Boolean).length;
      for(const[i,v]of[r.symbol,r.name,r.count,money(r.net),money(r.stressNet),r.meanNet===null?'—':money(r.meanNet),r.profitFactor===null?'—':r.profitFactor.toLocaleString('de-DE',{maximumFractionDigits:2}),passed+' / 5',r.status==='unabhaengig-weiterpruefen'?'Unabhängig weiterprüfen':'Voraussetzungen fehlen'].entries()){
        const td=document.createElement('td');td.textContent=v;if(i>=2&&i<=7)td.className='number';if(i===3||i===4)td.classList.add((i===3?r.net:r.stressNet)>0?'gain':(i===3?r.net:r.stressNet)<0?'loss':'mut');tr.append(td);
      }body.append(tr);
    }
    const folds=$('quality-folds');folds.replaceChildren();
    for(const f of value.folds){const li=document.createElement('li');li.textContent=f.symbol+' · Fenster '+f.fold+' · Training bis '+stamp(f.trainTo)+' → Test '+stamp(f.testFrom)+' bis '+stamp(f.testTo)+' · Auswahl: '+(STRATEGIES[f.selected]||'Nicht handeln')+' · Test netto '+money(f.testNet)+' / Stress '+money(f.stressNet)+' USDT';folds.append(li);}
    $('quality-export').disabled=false;
  }
  $('quality-run').onclick=()=>{
    try{const input=markets(),value=qualityReport(input);value.markets=structuredClone(input);value.source='Geladene öffentliche Binance-Spotkerzen';revision++;show(value);$('quality-status').textContent='Geladenen Kurzausschnitt geprüft. Er erfüllt keine Langzeitbestätigung und verändert kein Konto.';}
    catch(e){$('quality-status').textContent=e.message;}
  };
  $('quality-export').onclick=()=>{
    if(!report)return;const url=URL.createObjectURL(new Blob([JSON.stringify(report,null,2)],{type:'application/json'}));
    const a=document.createElement('a');a.href=url;a.download='strategie-pruefstand.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
  };
  fetch('/strategie-pruefstand.json',{cache:'no-store'}).then(r=>{if(!r.ok)throw Error('Kein gespeicherter Prüfbericht.');return r.json();}).then(r=>{if(revision===0){show(r);$('quality-status').textContent='Gespeicherte zeitliche Nachspielung geladen. Bereits untersuchte Daten; unabhängige neue Beobachtung fehlt.';}}).catch(e=>{if(revision===0)$('quality-status').textContent=e.message;});
  return{render(){$('quality-run').disabled=!ready();}};
}
