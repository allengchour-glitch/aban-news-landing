import {decisionView,activityView} from './daytrading_decisions.js';
import {highlightChange} from './daytrading_charts.js';
import {updateTradeDesk} from './daytrading_desk_ui.js';
const container=document.getElementById('decision-cards'),cards=new Map();
let latest=null;
export function updateDecisions(data,now=Date.now()){
  latest=data;
  const rows=decisionView(data,now),market=document.getElementById('decision-market').value,state=document.getElementById('decision-state').value;
  updateActivity(data,now,rows);
  const activeKeys=new Set(rows.map(r=>r.symbol+':'+r.strategy));
  for(const [key,card] of cards)if(!activeKeys.has(key)){card.remove();cards.delete(key);}
  let visible=0;
  const labels={open:'offen',blocked:'gesperrt / gefiltert',observed:'Signalkandidaten',unknown:'unbestätigt',paused:'pausiert',waiting:'warten auf Signal',pending:'vorgemerkt',error:'mit Störung'};
  const summary='Alle '+rows.length+' Konten · '+Object.entries(labels).map(([state,label])=>{const count=rows.filter(r=>r.state===state).length;return count?count+' '+label:null;}).filter(Boolean).join(' · ');
  for(const row of rows){
    const key=row.symbol+':'+row.strategy;
    let card=cards.get(key);
    if(!card){
      card=document.createElement('article');card.className='decision-card';
      for(const tag of ['h4','strong','p'])card.append(document.createElement(tag));
      const detail=document.createElement('details'),summary=document.createElement('summary'),reason=document.createElement('p');
      summary.textContent='Letzten Entscheid ansehen';detail.append(summary,reason);card.append(detail,document.createElement('small'));
      cards.set(key,card);container.append(card);
    }
    const values=[row.symbol+' · '+row.name,row.label,row.detail,'Letzter gespeicherter Entscheid: '+row.reason,
      (row.seen===null?'Signalprüfung nicht bestätigt':'Signalprüfung: '+new Date(row.seen).toLocaleTimeString('de-DE',{timeZone:'Europe/Zurich'}))+' · Abschlüsse: '+(row.trades??'—')];
    card.dataset.state=row.state;
    card.hidden=!(market==='all'||market===row.symbol)||!(state==='all'||state===row.state);
    if(!card.hidden)visible++;
    values.forEach((text,i)=>{const node=i===3?card.children[3].querySelector('p'):card.children[i];if(node.textContent!==text)node.textContent=text;});
  }
  const text=summary+(market!=='all'||state!=='all'?' · '+visible+' angezeigt':'');
  if(document.getElementById('decision-summary').textContent!==text)document.getElementById('decision-summary').textContent=text;
  document.getElementById('decision-empty').hidden=visible>0;
}
for(const id of ['decision-market','decision-state'])document.getElementById(id).addEventListener('change',()=>updateDecisions(latest,Date.now()));

const coinCards=new Map(),eventCards=new Map();
let eventCursor=null,activityBasis=null;
const text=(node,value)=>{if(node.textContent!==value)node.textContent=value;};
const localTime=time=>Number.isFinite(time)?new Date(time).toLocaleString('de-DE',{timeZone:'Europe/Zurich',day:'2-digit',month:'2-digit',hour:'2-digit',minute:'2-digit',second:'2-digit'}):'—';
const amount=(value,price=false)=>Number.isFinite(value)?value.toLocaleString('de-DE',{minimumFractionDigits:price?2:2,maximumFractionDigits:price?8:2}):'—';
function activityNumber(id,value,enabled){
  const node=document.getElementById(id);text(node,(Number.isFinite(value)&&value>0?'+':'')+amount(value));
  node.classList.toggle('gain',Number.isFinite(value)&&value>0);node.classList.toggle('loss',Number.isFinite(value)&&value<0);
  highlightChange(node,node.textContent,{enabled:enabled&&Number.isFinite(value),tone:value>0?'up':value<0?'down':'neutral'});
}
function updateCoinAnalysis(card,analysis,now){
  let block=card.querySelector('.activity-coin-analysis');
  if(!block){
    block=document.createElement('div');block.className='activity-coin-analysis';
    const trend=document.createElement('strong');trend.className='activity-coin-trend';
    const metrics=document.createElement('dl');metrics.className='activity-coin-metrics';
    for(const [key,label] of [['spread','Spread'],['atr','Minuten-ATR'],['volume','Rel. Volumen']]){
      const group=document.createElement('div'),name=document.createElement('dt'),value=document.createElement('dd');
      name.textContent=label;value.className='activity-coin-'+key;group.append(name,value);metrics.append(group);
    }
    const filters=document.createElement('p');filters.className='activity-coin-filters';
    const stamp=document.createElement('small');stamp.className='activity-coin-analysis-time';
    block.append(trend,metrics,filters,stamp);card.append(block);
  }
  const current=analysis!==null&&typeof analysis==='object'&&!Array.isArray(analysis)&&Number.isFinite(analysis.candleTime)&&analysis.candleTime>=0&&analysis.candleTime<=now;
  block.dataset.state=current?'confirmed':'unknown';
  const direction=current&&['up','down','flat'].includes(analysis.trend)?analysis.trend:'unknown';
  const trend=block.querySelector('.activity-coin-trend');trend.dataset.direction=direction;
  text(trend,{up:'Aufwärts (MA9/21)',down:'Abwärts (MA9/21)',flat:'Seitwärts (MA9/21)',unknown:'Trend unbestätigt'}[direction]);
  for(const [key,value,unit,decimals] of [['spread',analysis?.spreadBps,'bp',2],['atr',analysis?.atrPct,'%',3],['volume',analysis?.volumeRatio,'×',2]]){
    const precision={minimumFractionDigits:decimals,maximumFractionDigits:decimals};
    const smallest=10**-decimals;
    const label=current&&Number.isFinite(value)&&value>=0?
      (value>0&&value<smallest?'< '+smallest.toLocaleString('de-DE',precision):value.toLocaleString('de-DE',precision))+' '+unit:'—';
    text(block.querySelector('.activity-coin-'+key),label);
  }
  const filters=current&&Array.isArray(analysis.filters)?analysis.filters.filter(filter=>filter&&typeof filter.label==='string'&&Number.isSafeInteger(filter.count)&&filter.count>0&&filter.count<=4):null;
  const reasons=filters?.slice(0,3).map(filter=>filter.label+' ('+filter.count+' '+(filter.count===1?'Strategie':'Strategien')+')');
  text(block.querySelector('.activity-coin-filters'),!filters?'Analyse nicht aktuell bestätigt.':filters.length?'Filter: '+reasons.join(' · ')+(filters.length>3?' · '+(filters.length-3)+' weitere Filter':''):'Keine geblockten Signalkandidaten · kein Einstieg zugesagt.');
  text(block.querySelector('.activity-coin-analysis-time'),current?'Letzte geschlossene Minutenkerze: '+localTime(analysis.candleTime):'Kerzenschluss nicht aktuell bestätigt');
}
function updateActivity(data,now,rows){
  const panel=document.getElementById('bot-activity');if(!panel)return;
  const view=activityView(data,now,rows), moving=view.current&&view.service.state!=='error';
  updateTradeDesk(data,now,rows,view);
  const basis=JSON.stringify([typeof data?.profile==='string'?data.profile:null,typeof data?.settingsHash==='string'?data.settingsHash:null,
    view.coins.map(coin=>coin.symbol),data?.settings?.initialPaperCashPerAccount??null]);
  if(basis!==activityBasis){
    for(const id of ['activity-closed','activity-open','activity-counts'])highlightChange(document.getElementById(id),null,{enabled:false});
    for(const card of coinCards.values())highlightChange(card.children[1],null,{enabled:false});
    for(const card of eventCards.values())highlightChange(card,null,{enabled:false});
    eventCursor=null;activityBasis=basis;
  }
  panel.dataset.state=view.service.state;
  text(document.getElementById('activity-status'),view.service.label+' · '+(view.lastTick===null?'Dienstprüfung nicht bestätigt':'Dienstprüfung '+localTime(view.lastTick)));
  activityNumber('activity-closed',view.sums.closed,moving);activityNumber('activity-open',view.sums.open,moving);
  const counts=document.getElementById('activity-counts'), countText=(view.sums.positions??'—')+' / '+(view.sums.count??'—');
  text(counts,countText);highlightChange(counts,countText,{enabled:moving&&view.sums.positions!==null&&view.sums.count!==null});
  const coinContainer=document.getElementById('activity-coins'),keys=new Set(view.coins.map(coin=>coin.symbol));
  for(const [key,card] of coinCards)if(!keys.has(key)){card.remove();coinCards.delete(key);}
  for(const coin of view.coins){
    let card=coinCards.get(coin.symbol);
    if(!card){
      card=document.createElement('article');card.className='activity-coin';card.dataset.symbol=coin.symbol;
      for(const tag of ['h5','strong','small','p','p','small'])card.append(document.createElement(tag));
      card.children[1].className='activity-price';card.children[3].className='activity-coin-state';card.children[4].className='activity-coin-reason';
      coinCards.set(coin.symbol,card);coinContainer.append(card);
    }
    card.dataset.state=coin.state;
    const summary=coin.opens===null?'Positions- / Signalstand unbestätigt':coin.opens+' offen · '+coin.candidates+' Signalkandidaten';
    [coin.symbol,amount(coin.price,true),coin.quoteTime===null?'Kurs nicht frisch bestätigt':'Kurs '+localTime(coin.quoteTime),coin.label+' · '+summary,coin.detail,
      coin.analysisTime===null?'Analysezeit nicht aktuell bestätigt':'Analyse '+localTime(coin.analysisTime)].forEach((value,i)=>text(card.children[i],value));
    updateCoinAnalysis(card,coin.analysis,now);
    highlightChange(card.children[1],card.children[1].textContent,{enabled:moving&&coin.price!==null});
  }
  document.getElementById('activity-coins-empty').hidden=view.coins.length>0;
  const ids=new Set(view.events.map(event=>event.id)),eventContainer=document.getElementById('activity-events');
  for(const [key,node] of eventCards)if(!ids.has(key)){node.remove();eventCards.delete(key);}
  for(const event of view.events){
    let item=eventCards.get(event.id),created=false;
    if(!item){
      item=document.createElement('li');item.className='activity-event';item.dataset.eventId=event.id;
      for(const tag of ['strong','span','p','time'])item.append(document.createElement(tag));
      item.children[1].className='activity-event-value';eventCards.set(event.id,item);created=true;
    }
    item.dataset.type=event.type;item.dataset.confirmed=String(event.confirmed);
    const title=event.label+(event.symbol?' · '+event.symbol:'')+(event.side?' · '+event.side.toUpperCase():'');
    [title,event.net===null?(event.strategy||'Papierdienst'):(event.net>0?'+':'')+amount(event.net)+' Papier-USDT netto',event.message,localTime(event.time)+' · #'+event.id].forEach((value,i)=>text(item.children[i],value));
    item.children[1].classList.toggle('gain',event.net>0);item.children[1].classList.toggle('loss',event.net!==null&&event.net<0);
    item.children[3].dateTime=new Date(event.time).toISOString();
    const index=view.events.indexOf(event),at=eventContainer.children[index];if(at!==item)eventContainer.insertBefore(item,at||null);
    // Der erste Abruf ist Historie. Nur eine neue, zeitnahe Journal-ID darf kurz aufleuchten.
    const isNew=created&&eventCursor!==null&&event.id>eventCursor&&now>=event.time&&now-event.time<=20000&&event.confirmed&&moving;
    if(isNew){highlightChange(item,'before');highlightChange(item,'event:'+event.id,{tone:event.type==='exit'?(event.net>0?'up':event.net<0?'down':'neutral'):'neutral'});}
    if(!moving)highlightChange(item,null,{enabled:false});
  }
  if(view.events.length)eventCursor=Math.max(eventCursor||0,...view.events.map(event=>event.id));
  else if(view.current&&Array.isArray(data?.events)&&data.events.length===0)eventCursor=0;
  text(document.getElementById('activity-events-status'),(view.current?'Letzte gespeicherte Ereignisse, neueste zuerst.':'Historischer Ausschnitt · Dienststand aktuell unbestätigt.')+(view.invalidEvents?' '+view.invalidEvents+' Ereignisdatensätze unbestätigt.':''));
  document.getElementById('activity-events-empty').hidden=view.events.length>0;
}
