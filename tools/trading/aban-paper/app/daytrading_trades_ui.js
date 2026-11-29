import {tradeTotals,moneyTotals,moneyPerformance,moneyHistory} from './daytrading_trade_overview.js';
import {STRATEGIES} from './daytrading_kern.js';
import {highlightChange} from './daytrading_charts.js';
const el=id=>document.getElementById(id),number=(x,d=2)=>Number.isFinite(x)?x.toLocaleString('de-DE',{minimumFractionDigits:d,maximumFractionDigits:d}):'—';
const date=t=>Number.isFinite(t)?new Date(t).toLocaleString('de-DE',{timeZone:'Europe/Zurich'}):'—';
let latest=null,page=null,loading=false,attempted=false,generation=0,profile=null,stack=[null],index=0,view='all',requestedCount=null,snapshotCount=null;
let moneyReport=null,moneyReportState='idle',moneyBasis=null;
let historyKey=null,historySelect=null,historyCurrent=null,historyWidth=null;
const movingMoney=['money-equity','money-return','money-fees','money-position-amount','money-positions','trades-closed-net','trades-open-net','trades-total-net','trades-total-count'];
function setMoney(id,value,{percent=false,sign=false,animate=false}={}){
  const node=el(id);if(!node)return;
  node.textContent=Number.isFinite(value)?(sign&&value>0?'+':'')+number(value)+(percent?' %':''):'—';
  node.classList.toggle('gain',sign&&Number.isFinite(value)&&value>0);node.classList.toggle('loss',sign&&Number.isFinite(value)&&value<0);
  highlightChange(node,node.textContent,{enabled:animate&&Number.isFinite(value),tone:sign?(value>0?'up':value<0?'down':'neutral'):'neutral'});
}
function updateMoney(data,now){
  if(!el('money-initial'))return;
  const values=moneyTotals(data,now);
  const basis=values.valid?JSON.stringify([data.profile,data.settings.markets,values.initial]):null;
  if(basis!==moneyBasis){for(const id of movingMoney)highlightChange(el(id),null,{enabled:false});moneyBasis=basis;}
  const animate=values.valid&&values.fresh;
  setMoney('money-initial',values.initial);setMoney('money-equity',values.equity,{animate});
  setMoney('money-return',values.returnPct,{percent:true,sign:true,animate});setMoney('money-fees',values.fees,{animate});
  setMoney('money-position-amount',values.positionAmount,{animate});
  el('money-accounts').textContent=values.valid?values.accountCount+' getrennte Konten × '+number(data.settings.initialPaperCashPerAccount)+' Papier-USDT':'Startkapital noch nicht bestätigt';
  el('money-return-amount').textContent=values.equity!==null?(values.total>0?'+':'')+number(values.total)+' Papier-USDT nach modellierten Kosten':'Aktuelle Veränderung nicht bestätigt';
  el('money-positions').textContent=values.positions===null?'—':String(values.positions);
  highlightChange(el('money-positions'),values.positions,{enabled:animate});
  el('money-budget').textContent=data?.wallet?'Gemeinsames freies Kapital im Handelsdashboard':values.budgetRemaining===null?'Einsatzbudget nicht bestätigt':number(values.budgetRemaining)+' Papier-USDT Einsatzbudget frei · vor Risikoprüfung';
  const status=el('money-status');status.dataset.state=values.equity===null?'unknown':'known';
  status.textContent=!values.valid?'Papierkontostand nicht bestätigt. Startkonfiguration und Kontodaten müssen zusammenpassen.':
    !values.fresh?'Dienststand nicht frisch bestätigt. Gespeicherte Ergebnisse bleiben erkennbar; eine aktuelle Bewertung fehlt.':
    values.equity===null?'Für mindestens ein Konto fehlt ein bestätigter Wert oder frischer Kurs. Gesamtkontowert daher nicht aktuell bestätigt.':
    'Kontowert nach Kosten bestätigt · '+date(data.lastTick)+'. '+(values.positions?'Offene Trades werden mit frischen Kursen bewertet.':'Keine offenen Positionen.');
  const stats=moneyPerformance(moneyReport,data,now);
  const reportButton=el('money-report-load');reportButton.disabled=data?.available!==true||moneyReportState==='loading';
  el('money-report-status').textContent=moneyReportState==='loading'?'Vollständiges Abschlussjournal wird geprüft …':stats?
    stats.count+' geprüfte Abschlüsse · Bericht vom '+date(stats.createdAt)+'. Gebühren sind enthalten.':
    moneyReport?'Bericht passt nicht zum aktuellen Kontostand oder ist unvollständig. Erneut prüfen.':
    moneyReportState==='error'?'Abschlussbericht nicht bestätigt. Erneut prüfen.':'Kennzahlen benötigen das vollständig geprüfte Abschlussjournal.';
  setMoney('money-winrate',stats?.winRate==null?null:stats.winRate*100,{percent:true});
  setMoney('money-mean',stats?.meanNet,{sign:true});setMoney('money-holding',stats?.meanHoldingMinutes);
  el('money-wins').textContent=stats?stats.wins+' Gewinne · '+stats.losses+' Verluste · '+stats.flat+' unverändert':'Noch kein passender geprüfter Bericht';
  el('money-extremes').textContent=stats?.count?(stats.bestTrade>0?'+':'')+number(stats.bestTrade)+' / '+(stats.worstTrade>0?'+':'')+number(stats.worstTrade):'—';
  updateHistory(data,now);
}
window.addEventListener('aban-performance',event=>{
  moneyReport=event.detail?.report??null;moneyReportState=event.detail?.state??'error';
  updateMoney(latest,Date.now());
});
el('money-report-load')?.addEventListener('click',()=>el('performance-load')?.click());
const dayLabel=value=>new Date(value+'T00:00:00Z').toLocaleDateString('de-DE',{timeZone:'UTC'});
const signed=value=>(value>0?'+':'')+number(value);
function updateHistory(data,now){
  if(!el('money-history'))return;
  const result=moneyReportState==='ready'?moneyHistory(moneyReport,data,now,Number(el('money-history-range').value)):null;
  const status=el('money-history-status');status.dataset.state=result?'confirmed':'unknown';
  status.textContent=moneyReportState==='loading'?'Abschlussjournal und Kontostände werden geprüft …':result?
    'Geprüfter Abschlussbericht vom '+date(result.createdAt)+' · Journal-ID '+result.throughJournalId+' · nur Abschlüsse bis zu diesem Bericht.':
    moneyReport?'Ergebnisverlauf nicht zum aktuellen Dienststand bestätigt. Abschlussbericht erneut prüfen.':
    moneyReportState==='error'?'Abschlussbericht nicht verfügbar. Erneut prüfen.':'Der Verlauf erscheint nach Prüfung des vollständigen Abschlussjournals.';
  if(!result){
    if(historyKey!==null||el('money-history-chart').querySelector('svg')){const p=document.createElement('p');p.textContent='Keine bestätigte Ergebnisreihe.';el('money-history-chart').replaceChildren(p);}
    historyKey=null;historySelect=null;historyCurrent=null;
    el('money-history-values').hidden=true;el('money-history-table').hidden=true;el('money-history-rows').replaceChildren();
    for(const id of ['money-history-net','money-history-count','money-history-fees'])el(id).textContent='—';
    el('money-history-window').textContent='Zeitraum noch nicht bestätigt.';el('money-history-opening').textContent='';
    el('money-history-selected').textContent='Kein bestätigter Tagesstand verfügbar.';el('money-history-point').disabled=true;
    return;
  }
  const group=el('money-history-group').value==='month'?'month':'day',key=JSON.stringify([result,group]);
  if(key===historyKey)return;
  const previousDay=el('money-history-selected').dataset.date;
  historyKey=key;el('money-history-values').hidden=false;el('money-history-table').hidden=false;
  setMoney('money-history-net',result.net,{sign:true});el('money-history-count').textContent=String(result.count);setMoney('money-history-fees',result.fees);
  el('money-history-window').textContent=dayLabel(result.startDate)+' – '+dayLabel(result.endDate)+' · '+result.days.length+' Kalendertage · Europe/Zurich'+(result.count===0?' · Keine gespeicherten Abschlüsse in diesem Zeitraum.':'');
  el('money-history-opening').textContent='Übertrag vor '+dayLabel(result.startDate)+': '+signed(result.openingNet)+' Papier-USDT aus '+result.openingCount+' früheren Abschlüssen. Enthaltene Gebühren: '+number(result.openingFees)+' Papier-USDT. Die Kurve beginnt bei diesem Übertrag.';
  const tableRows=group==='month'?result.months:result.days;
  el('money-history-table-caption').textContent=(group==='month'?'Monatsabschnitte':'Tagesergebnisse')+' im gewählten Zeitraum · Papier-USDT · neueste zuerst';
  el('money-history-rows').replaceChildren(...[...tableRows].reverse().map(row=>{
    const tr=document.createElement('tr');
    const label=group==='month'?new Date(row.month+'-01T00:00:00Z').toLocaleDateString('de-DE',{timeZone:'UTC',month:'long',year:'numeric'})+(row.partial?' · Teilmonat':''):dayLabel(row.date)+(row.date===result.endDate?' · bis Bericht':'');
    for(const value of [label,String(row.count),signed(row.net),number(row.fees)]){const td=document.createElement('td');td.textContent=value;tr.append(td);}
    tr.children[2].classList.toggle('gain',row.net>0);tr.children[2].classList.toggle('loss',row.net<0);return tr;
  }));
  renderHistoryChart(result,previousDay);
}
function renderHistoryChart(result,previousDay){
  const target=el('money-history-chart'),ns='http://www.w3.org/2000/svg';
  const focused=target.querySelector('svg')===document.activeElement;
  historyCurrent=result;historyWidth=Math.round(target.clientWidth);
  const width=Math.max(240,Math.min(760,historyWidth||760)),left=18,right=width-64,plotWidth=right-left;
  const node=(tag,attrs={})=>{const element=document.createElementNS(ns,tag);for(const [key,value] of Object.entries(attrs))element.setAttribute(key,String(value));return element;};
  const svg=node('svg',{viewBox:'0 0 '+width+' 260',role:'img',tabindex:0,'aria-label':'Kumuliertes abgeschlossenes Netto in Papier-USDT. Pfeiltasten wählen einen Tag, Escape den letzten. Kein Kontowert.'});
  const values=[0,result.openingNet,...result.days.map(day=>day.cumulativeNet)],scale=Math.max(1,...values.map(Math.abs));
  const low=Math.min(...values)/scale,high=Math.max(...values)/scale,span=Math.max(.02,high-low),bottom=low-span*.08,top=high+span*.08;
  const y=value=>211-(value/scale-bottom)/(top-bottom)*182,x=index=>left+(index+1)/result.days.length*plotWidth;
  const color=result.totalClosedNet>=result.openingNet?'#59dfb0':'#ff8b9c';
  for(const fraction of [0,.5,1]){
    const normalized=bottom+(top-bottom)*fraction,yy=211-fraction*182,value=normalized*scale;
    svg.append(node('line',{x1:left,x2:right,y1:yy,y2:yy,stroke:'#334658','stroke-dasharray':'3 6'}));
    const label=node('text',{x:width-6,y:yy+4,'text-anchor':'end',fill:'#9caabd','font-size':11});label.textContent=Number.isFinite(value)?number(value):'—';svg.append(label);
  }
  let path='M '+left+' '+y(result.openingNet);
  for(const [index,day] of result.days.entries())path+=' H '+x(index)+' V '+y(day.cumulativeNet);
  svg.append(node('path',{d:path,fill:'none',stroke:color,'stroke-width':2.5,'stroke-linejoin':'round','data-history-curve':'closed-net'}));
  for(const [label,xx,anchor] of [[dayLabel(result.startDate),left,'start'],[dayLabel(result.endDate),right,'end']]){const text=node('text',{x:xx,y:246,fill:'#a9b9ca','font-size':11,'text-anchor':anchor});text.textContent=label;svg.append(text);}
  const guide=node('line',{y1:24,y2:214,stroke:'#a8bed4','stroke-dasharray':'3 4','pointer-events':'none'}),dot=node('circle',{r:4,fill:color,stroke:'#e7f6ef','stroke-width':1,'pointer-events':'none'});
  svg.append(guide,dot);target.replaceChildren(svg);
  const slider=el('money-history-point');slider.min='0';slider.max=String(result.days.length-1);slider.disabled=result.days.length<2;
  let selected=Math.max(0,result.days.findIndex(day=>day.date===previousDay));if(!previousDay||!result.days.some(day=>day.date===previousDay))selected=result.days.length-1;
  historySelect=index=>{
    selected=Math.max(0,Math.min(result.days.length-1,index));const day=result.days[selected];
    guide.setAttribute('x1',x(selected));guide.setAttribute('x2',x(selected));dot.setAttribute('cx',x(selected));dot.setAttribute('cy',y(day.cumulativeNet));
    slider.value=String(selected);slider.setAttribute('aria-valuetext',dayLabel(day.date)+' · '+signed(day.net)+' Papier-USDT netto');
    el('money-history-selected').dataset.date=day.date;
    el('money-history-selected').textContent=dayLabel(day.date)+' · '+day.count+' Abschlüsse · Tagesnetto '+signed(day.net)+' · Gebühren '+number(day.fees)+' (enthalten) · kumuliert '+signed(day.cumulativeNet)+' Papier-USDT.';
  };
  historySelect(selected);
  svg.addEventListener('keydown',event=>{
    if(event.key==='ArrowLeft'||event.key==='ArrowRight'){event.preventDefault();historySelect(selected+(event.key==='ArrowLeft'?-1:1));}
    else if(event.key==='Escape'){event.preventDefault();historySelect(result.days.length-1);}
  });
  svg.addEventListener('pointermove',event=>{
    const matrix=svg.getScreenCTM();if(!matrix)return;const point=svg.createSVGPoint();point.x=event.clientX;point.y=event.clientY;
    const local=point.matrixTransform(matrix.inverse());if(local.x<left||local.x>right||local.y<24||local.y>214)return;
    historySelect(Math.round((local.x-left)/plotWidth*result.days.length)-1);
  });
  if(focused)svg.focus({preventScroll:true});
}
el('money-history-point')?.addEventListener('input',event=>historySelect?.(Number(event.target.value)));
for(const id of ['money-history-range','money-history-group'])el(id)?.addEventListener('change',()=>updateHistory(latest,Date.now()));
if(el('money-history-chart')&&typeof ResizeObserver==='function')new ResizeObserver(()=>{
  if(historyCurrent&&Math.round(el('money-history-chart').clientWidth)!==historyWidth)renderHistoryChart(historyCurrent,el('money-history-selected').dataset.date);
}).observe(el('money-history-chart'));
function controls(){
  const available=latest?.available===true;
  el('trades-reload').disabled=loading||!available;
  el('trades-older').disabled=loading||!available||!page||page.nextBefore===null;
  el('trades-newer').disabled=loading||!available||index===0;
}
function clear(){page=null;attempted=false;stack=[null];index=0;generation++;el('trades-rows').replaceChildren();el('trades-page').textContent='Noch kein bestätigter Abschlussstand.';}
async function load(cursor=null,through=null,targetIndex=0){
  if(loading||latest?.available!==true)return;
  const epoch=generation;loading=true;attempted=true;requestedCount=latest.closedTrades;controls();
  el('trades-status').textContent='Gespeicherte Abschlüsse werden geladen …';el('trades-rows').replaceChildren();
  try{
    const params=new URLSearchParams();if(cursor!==null)params.set('before',cursor);if(through!==null)params.set('through',through);
    const response=await fetch('/api/autobot/trades'+(params.size?'?'+params:''),{cache:'no-store',signal:AbortSignal.timeout(10000)});
    if(!response.ok)throw Error();
    const result=await response.json();
    if(epoch!==generation)return;
    if(result.format!=='aban-paper-trades'||result.paperOnly!==true||result.profile!==profile||!Array.isArray(result.items)||!Number.isSafeInteger(result.totalRecords))throw Error();
    page=result;index=targetIndex;if(through===null)snapshotCount=result.expectedClosedAtRead;if(targetIndex===0)stack=[null];else stack[targetIndex]=cursor;
    el('trades-rows').replaceChildren(...result.items.map(item=>{
      const tr=document.createElement('tr'),t=item.valid?item.trade:null;
      const values=t?[date(t.time),date(t.closed),t.symbol,STRATEGIES[t.strategy],t.side.toUpperCase(),number(t.amount),number(t.entry,6),number(t.exit,6),number(t.fees,4),number(t.net,4),t.reason||'—']:
        [date(item.time),'Unbestätigt','—','—','—','—','—','—','—','—',item.issue||'Abschlussdaten nicht bestätigt.'];
      for(const text of values){const td=document.createElement('td');td.textContent=text;tr.append(td);}
      if(t){tr.children[9].classList.toggle('gain',t.net>0);tr.children[9].classList.toggle('loss',t.net<0);}
      return tr;
    }));
    const first=result.items.length?index*50+1:0,last=index*50+result.items.length;
    el('trades-page').textContent=first+'–'+last+' von '+result.totalRecords+' gespeicherten Abschlussdatensätzen · Journalstand '+result.throughId;
    const invalid=result.items.filter(i=>!i.valid).length;
    el('trades-status').textContent=!result.items.length?'Noch keine abgeschlossenen Papier-Trades.':invalid?invalid+' Abschlussdatensätze auf dieser Seite unbestätigt.':'Abschlüsse mit modellierten Gebühren. Netto enthält die Gebühren bereits.';
    if(index===0&&result.totalRecords!==result.expectedClosedAtRead)el('trades-status').textContent+=' Journal- und Kontozähler stimmen nicht überein; Abschlussbericht prüfen.';
  }catch{
    if(epoch!==generation)return;
    page=null;el('trades-rows').replaceChildren();el('trades-page').textContent='Abschlussstand nicht bestätigt.';
    el('trades-status').textContent='Abschlüsse nicht bestätigt. Erneut laden; keine früheren Werte als aktuell anzeigen.';
  }finally{loading=false;controls();}
}
export function updateTradeOverview(data,now=Date.now()){
  const nextProfile=data?.profile??'standard';
  if(nextProfile!==profile||data?.available!==true&&latest?.available===true)clear();
  profile=nextProfile;latest=data;
  updateMoney(data,now);
  const totals=tradeTotals(data,now),money=moneyTotals(data,now);
  for(const [field,id] of [['closed','trades-closed-net'],['open','trades-open-net'],['total','trades-total-net'],['count','trades-total-count']]){
    const node=el(id),value=totals[field];node.textContent=field==='count'?(value??'—'):number(value);
    node.classList.toggle('gain',field!=='count'&&Number.isFinite(value)&&value>0);node.classList.toggle('loss',field!=='count'&&Number.isFinite(value)&&value<0);
    highlightChange(node,node.textContent,{enabled:money.valid&&money.fresh&&Number.isFinite(value),tone:field==='count'?'neutral':value>0?'up':value<0?'down':'neutral'});
  }
  const changed=page&&data?.closedTrades!==snapshotCount;
  el('trades-new').textContent=changed?'Der Abschlusszähler hat sich verändert. „Neueste laden“ zeigt den neuen Stand.':'';
  if(data?.available!==true)el('trades-status').textContent='Dienst nicht erreichbar · Abschlussstand nicht aktuell bestätigt.';
  controls();
  if(data?.available===true&&(!attempted||changed&&index===0&&el('trades-auto').checked&&requestedCount!==data.closedTrades&&view!=='open'&&!document.hidden))load();
}
el('trades-reload').addEventListener('click',()=>load());
el('trades-older').addEventListener('click',()=>{if(page)load(page.nextBefore,page.throughId,index+1);});
el('trades-newer').addEventListener('click',()=>{if(page&&index>0)load(stack[index-1],page.throughId,index-1);});
for(const button of document.querySelectorAll('[data-trade-view]'))button.addEventListener('click',()=>{
  view=button.dataset.tradeView;
  for(const tab of document.querySelectorAll('[data-trade-view]'))tab.setAttribute('aria-pressed',String(tab===button));
  el('trade-open-panel').hidden=view==='closed';el('trade-history-panel').hidden=view==='open';
  updateTradeOverview(latest);
});
