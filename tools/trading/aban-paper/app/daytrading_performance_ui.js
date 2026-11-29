import {STRATEGIES} from './daytrading_kern.js';
const el=id=>document.getElementById(id),number=(x,d=2)=>Number.isFinite(x)?x.toLocaleString('de-DE',{minimumFractionDigits:d,maximumFractionDigits:d}):'—';
let report=null;
el('performance-load').addEventListener('click',async()=>{
  el('performance-load').disabled=true;el('performance-export').disabled=true;
  report=null;el('performance-summary').hidden=true;el('performance-table').hidden=true;
  window.dispatchEvent(new CustomEvent('aban-performance',{detail:{state:'loading',report:null}}));
  el('performance-status').textContent='Vollständiges gespeichertes Abschlussjournal wird geprüft …';
  try {
    const response=await fetch('/api/autobot/performance',{cache:'no-store',signal:AbortSignal.timeout(12000)});
    if(!response.ok)throw Error();
    const value=await response.json();
    if(value.format!=='aban-paper-performance'||!Array.isArray(value.books)||(value.books.length<8||value.books.length>80||value.books.length%4!==0))throw Error();
    report=value;
    const s=value.summary;
    el('performance-status').textContent=(value.complete?'Abschlussjournal vollständig zu den gespeicherten Kontozählern.':'Unvollständige oder widersprüchliche Abschlüsse: Gesamtergebnis nicht bestätigt.')+
      ' Profil '+value.profile+' · Stand '+new Date(value.createdAt).toLocaleString('de-DE',{timeZone:'Europe/Zurich'})+' · Journal-ID '+value.throughJournalId+'. Keine automatische Strategieauswahl.';
    el('performance-summary').replaceChildren(...[['Abgeschlossenes Netto',number(s.closedNet)],['Modellierte Abschlussgebühren',number(s.modeledClosedFees)],['Geprüfte Abschlüsse',String(s.count)],['Ø Netto / Abschluss',number(s.meanNet)]].map(([label,text])=>{
      const div=document.createElement('div');div.className='card';const small=document.createElement('small'),strong=document.createElement('strong');small.textContent=label;strong.textContent=text;div.append(small,strong);return div;
    }));
    el('performance-summary').hidden=false;el('performance-table').hidden=false;
    el('performance-books').replaceChildren(...value.books.map(book=>{
      const tr=document.createElement('tr');
      const values=[book.symbol+' · '+STRATEGIES[book.strategy],book.count+' / '+book.expectedCount,number(book.closedNet),number(book.modeledClosedFees),Number.isFinite(book.winRate)?number(book.winRate*100)+' %':'—',number(book.profitFactor),number(book.meanNet),book.complete?String(book.maxLossStreak):'—'];
      for(const text of values){const td=document.createElement('td');td.textContent=text;tr.append(td);}return tr;
    }));
    el('performance-export').disabled=false;
    window.dispatchEvent(new CustomEvent('aban-performance',{detail:{state:'ready',report}}));
  } catch {
    report=null;el('performance-summary').hidden=true;el('performance-table').hidden=true;
    el('performance-status').textContent='Abschlussbericht nicht bestätigt. Keine alten Ergebnisse als aktuell anzeigen; Journal oder Dienst prüfen.';
    window.dispatchEvent(new CustomEvent('aban-performance',{detail:{state:'error',report:null}}));
  } finally {el('performance-load').disabled=false;}
});
el('performance-export').addEventListener('click',()=>{
  if(!report)return;
  const url=URL.createObjectURL(new Blob([JSON.stringify(report,null,2)],{type:'application/json'}));const a=document.createElement('a');a.href=url;a.download='papier-abschlussbericht.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
});
