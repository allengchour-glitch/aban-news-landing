import {marketMeasures,marketCorrelation,sourceContext,environmentSnapshot} from './daytrading_context.js';
const symbols=['BTCUSDT','ETHUSDT'];
export function contextPanel({market,canWrite}){
  const $=id=>document.getElementById(id),format=(n,d=2)=>n===null?'unbekannt':n.toLocaleString('de-DE',{minimumFractionDigits:d,maximumFractionDigits:d});
  const stamp=n=>new Date(n).toLocaleString('de-DE',{timeZone:'Europe/Zurich'});
  let feed=null,started=false,error='';const signatures={};
  const markets=()=>Object.fromEntries(symbols.map(s=>[s,market(s)]));
  function snapshot(){return environmentSnapshot(markets(),feed,Date.now(),navigator.onLine);}
  function render(){
    const now=Date.now();
    for(const symbol of symbols){const m=marketMeasures(market(symbol).rows,market(symbol).quote,now,navigator.onLine),id=symbol+'-context-';
      $(id+'trend').textContent=m.trend===null?'unbekannt':m.trend==='up'?'MA 9 über MA 21':m.trend==='down'?'MA 9 unter MA 21':'MA 9 und 21 gleich';
      $(id+'atr').textContent=format(m.atrPct)+' %';$(id+'sigma').textContent=format(m.sigmaPct,3)+' %';$(id+'volume').textContent=format(m.volumeRatio)+' ×';
      $(id+'cost').textContent='Long '+format(m.roundTripLong)+' / Short '+format(m.roundTripShort)+' USDT';
      $(id+'stress').textContent='Long '+format(m.stressLong)+' / Short '+format(m.stressShort)+' USDT';
      $(id+'time').textContent=m.candleTime===null?'Keine aktuellen Kerzen': 'Kerzenschluss '+stamp(m.candleTime);
    }
    const correlation=marketCorrelation(markets(),now,navigator.onLine);$('context-correlation').textContent=correlation===null?'BTC/ETH-Korrelation: unbekannt (fehlende oder konstante Daten)':'BTC/ETH-Korrelation der letzten 20 Minutenrenditen: '+format(correlation);
    const data=sourceContext(feed,now,navigator.onLine),fresh=data.sources.filter(s=>s.fresh).length;
    $('context-sources').textContent=data.sources.map(s=>s.name+': '+(s.fresh?'abgerufen '+stamp(s.fetchedAt):s.status==='loading'?'wird geladen':s.error?'nicht verfügbar ('+s.error+')':'unbekannt/veraltet')+(s.skipped?' · '+s.skipped+' ungeklärte Einträge':'')).join(' · ');
    $('context-status').textContent=error||(!navigator.onLine?'Offline · externe Quellen nicht aktuell.':feed?.enabled===false?'Externe Quellen in diesem Prüflauf deaktiviert.':fresh+' von 3 Quellen aktuell abgerufen. Es ist kein vollständiger Nachrichten- oder Terminkalender.');
    const near=data.events.find(e=>e.fresh&&Math.abs(e.time-now)<=15*60000);
    $('context-event-warning').hidden=!near;
    if(near)$('context-event-warning').textContent=(near.time>=now?'BLS-Veröffentlichung in '+Math.ceil((near.time-now)/60000)+' Minuten: ':'BLS-Veröffentlichung vor '+Math.ceil((now-near.time)/60000)+' Minuten: ')+near.title+'. Keine Prognose zur Kursrichtung.';
    const list=(id,items,calendar)=>{const signature=JSON.stringify(items);if(signatures[id]===signature)return;signatures[id]=signature;const target=$(id);target.replaceChildren();
      for(const item of items){const li=document.createElement('li'),a=document.createElement('a'),small=document.createElement('small');
        a.href=item.url;a.target='_blank';a.rel='noopener noreferrer';a.textContent=item.title;
        small.textContent=(calendar?'BLS':item.source==='fed'?'Federal Reserve':'CoinDesk')+' · '+stamp(calendar?item.time:item.publishedAt)+(item.fresh?'':' · Quelle nicht aktuell');
        li.append(a,small);target.append(li);
      }
      if(!items.length){const li=document.createElement('li');li.textContent=calendar?'Keine bestätigten Termine im geladenen Sieben-Tage-Ausschnitt. Abdeckung prüfen.':'Keine bestätigten Meldungen geladen.';target.append(li);}
    };
    list('context-news',data.news,false);list('context-events',data.events,true);
  }
  async function refresh(){
    if(!canWrite())return;
    let delay=300000;
    if(navigator.onLine)try{
      const r=await fetch('/api/market-context',{cache:'no-store',signal:AbortSignal.timeout(5000)});if(!r.ok)throw Error('HTTP '+r.status);
      const raw=await r.json();if(raw?.version!==1||!Array.isArray(raw.sources))throw Error('Unlesbare Quellenantwort');feed=raw;error='';
      if(raw.sources.some(s=>s.status==='loading'))delay=5000;
    }catch(e){error='Umfeldquellen nicht aktualisiert: '+e.message;}
    render();setTimeout(refresh,delay);
  }
  return {snapshot,render,start(){if(!started){started=true;refresh();}}};
}
