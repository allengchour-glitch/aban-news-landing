import {deskView} from './daytrading_desk.js';
import {chartTime,highlightChange,renderMarketChart} from './daytrading_charts.js';
import {STRATEGIES} from './daytrading_kern.js';

const el=id=>document.getElementById(id);
const panel=el('trade-desk');
const price=new Intl.NumberFormat('de-DE',{minimumFractionDigits:2,maximumFractionDigits:8});
const money=new Intl.NumberFormat('de-DE',{minimumFractionDigits:2,maximumFractionDigits:2});
const signed=new Intl.NumberFormat('de-DE',{minimumFractionDigits:2,maximumFractionDigits:2,signDisplay:'exceptZero'});
const percent=new Intl.NumberFormat('de-DE',{style:'percent',maximumFractionDigits:1});
const localTime=new Intl.DateTimeFormat('de-DE',{timeZone:'Europe/Zurich',hour:'2-digit',minute:'2-digit',second:'2-digit'});
const localDateTime=new Intl.DateTimeFormat('de-DE',{timeZone:'Europe/Zurich',dateStyle:'medium',timeStyle:'short'});
const signatures=new WeakMap();
let latest=null,selected=null;

function text(node,value){if(node.textContent!==value)node.textContent=value;}
function element(tag,value){const node=document.createElement(tag);node.textContent=value;return node;}
function value(format,n){return Number.isFinite(n)?format.format(n):'—';}
function when(time){return value(localTime,time);}
function replaceList(node,rows,render){
  const key=JSON.stringify(rows);
  if(signatures.get(node)===key)return;
  const fragment=document.createDocumentFragment();
  rows.forEach(row=>fragment.append(render(row)));
  node.replaceChildren(fragment);signatures.set(node,key);
}

function showChart(model,mode,symbol){
  const chart=el('desk-chart');
  if(!model){
    if(!chart.querySelector('.chart-placeholder')){
      const empty=element('p','Minutenkerzen werden geprüft.');empty.className='chart-placeholder';
      chart.replaceChildren(empty);
    }
    highlightChange(chart,null,{enabled:false});
    text(el('desk-chart-status'),'Aktueller Kerzenstand unbestätigt.');
    return;
  }
  const gap=Math.abs(model.ticks[1].value-model.ticks[0].value);
  const digits=gap>0?Math.max(2,Math.min(10,Math.ceil(-Math.log10(gap))+1)):8;
  renderMarketChart(chart,model,mode,'desk-'+symbol,{fresh:true,priceDigits:digits,compact:true});
  text(el('desk-chart-status'),model.candles.length+' abgeschlossene 1-Minuten-Kerzen · '+chartTime(model.from,model.range)+'–'+chartTime(model.to,model.range)+' Uhr');
}

function decisionItem(rule){
  const item=document.createElement('li');item.dataset.state=rule.state;
  item.append(element('span',rule.name),element('strong',rule.label),element('small',rule.detail));
  const model=rule.entryEconomics;
  if(model){
    const outcomes='Modell inkl. Gebühren und Slippage · Netto-Ziel '+signed.format(model.targetNet)+' · Stop '+signed.format(-model.stopRisk)+' Papier-USDT.';
    const threshold=model.breakEvenPct===null?' Kein positiver Nettoertrag am Ziel.':
      ' Rechnerischer Kostenausgleich bei '+percent.format(model.breakEvenPct/100)+' Zieltreffern.';
    const detail=element('p',outcomes+threshold);detail.className='desk-entry-economics';item.append(detail);
  }
  return item;
}
function eventItem(event){
  const item=document.createElement('li');item.dataset.type=event.type;
  const title=event.label+(event.symbol?' · '+event.symbol:'')+(event.side?' · '+event.side.toUpperCase():'');
  item.append(element('strong',title),element('time',when(event.time)),element('p',event.message));
  if(Number.isFinite(event.net))item.append(element('small',signed.format(event.net)+' Papier-USDT netto'));
  return item;
}
function positionRow(position){
  const row=document.createElement('tr');
  const fields=[position.symbol,STRATEGIES[position.strategy],position.side.toUpperCase()+(position.pendingClose?' · Schließung vorgemerkt':''),
    value(price,position.entry),value(money,position.amount),value(signed,position.openNet)];
  fields.forEach(field=>row.append(element('td',field)));
  row.lastElementChild.classList.toggle('gain',position.openNet>0);
  row.lastElementChild.classList.toggle('loss',position.openNet<0);
  return row;
}

function renderWallet(wallet){
  el('desk-wallet').hidden=!wallet;
  if(!wallet)return;
  for(const field of ['initialCapital','balance','committed']){
    text(el('desk-wallet-'+field),value(money,wallet[field]));
  }
  const available=Number.isFinite(wallet.available)?Math.max(0,wallet.available):null;
  text(el('desk-wallet-available'),value(money,available));
  let status='Kontostand wird geprüft.';
  if(wallet.state==='waiting')status='Der Bot verwaltet offene Positionen weiter. Neue Einstiege warten auf den Kontostart.';
  if(wallet.state==='active'){
    status='Seit '+localDateTime.format(wallet.activatedAt)+' Uhr · '+signed.format(wallet.realizedNet)+' Papier-USDT aus Abschlüssen';
    if(wallet.available<0)status+=' · Fehlbetrag '+money.format(-wallet.available)+' Papier-USDT';
  }
  text(el('desk-wallet-status'),status);
}

function render(data,now,rows,activity){
  const view=deskView(data,selected,now,rows,activity),market=el('desk-market');
  replaceList(market,view.markets.length?view.markets:[''],symbol=>{
    const option=element('option',symbol||'Markt wird geprüft');option.value=symbol;return option;
  });
  market.disabled=!view.symbol;
  if(view.symbol){selected=view.symbol;market.value=view.symbol;}
  panel.dataset.state=view.service.state;
  text(el('desk-status'),view.service.label+(view.markets.length?' · '+view.markets.length+' Märkte':'')+' · Papierhandel');
  renderWallet(view.wallet);
  text(el('desk-symbol'),view.symbol?view.symbol.replace(/USDT$/,' / USDT'):'—');
  text(el('desk-price'),value(price,view.price));
  text(el('desk-quote-time'),view.quoteTime===null?'Kurs unbestätigt':'Kursmitte · '+when(view.quoteTime)+' Uhr');
  text(el('desk-bid'),value(price,view.bid));
  text(el('desk-ask'),value(price,view.ask));
  const spread=view.spreadBps;
  text(el('desk-spread'),Number.isFinite(spread)?(spread>0&&spread<.01?'< 0,01':money.format(spread))+' bp':'—');
  for(const side of ['buy','sell']){
    const capacity=view.liquidity?.[side],node=el('desk-book-'+side);
    text(node,value(money,capacity?.notional));
    node.classList.toggle('loss',capacity?.covered===false);
    el('desk-book-'+side+'-thin').hidden=capacity?.covered!==false;
  }
  text(el('desk-book-amount'),value(money,view.liquidity?.amount));
  const change=view.chart?.change,tag=el('desk-change');
  tag.hidden=!Number.isFinite(change);
  tag.dataset.direction=!Number.isFinite(change)?'unknown':change>0?'up':change<0?'down':'flat';
  text(tag,Number.isFinite(change)?signed.format(change)+' % im Chartzeitraum':'');
  showChart(view.chart,el('desk-style').value==='line'?'line':'candles',view.symbol);

  text(el('desk-bot-state'),view.service.label);
  text(el('desk-bot-detail'),view.service.detail);
  replaceList(el('desk-decisions'),view.rules,decisionItem);
  replaceList(el('desk-events'),view.events,eventItem);
  el('desk-events-empty').hidden=view.events.length>0;
  const positions=view.positions??[];
  const {budget}=view;
  text(el('desk-budget-in-use'),value(money,budget?.inUse));
  text(el('desk-budget-free'),value(money,budget?.free));
  text(el('desk-budget-limit'),value(money,budget?.limit));
  text(el('desk-budget-detail'),budget?'Papier-USDT · '+money.format(budget.perTrade)+' je Einstieg · vor Risikoprüfung':'Einsatzbudget noch nicht bestätigt.');
  replaceList(el('desk-positions'),positions,positionRow);
  el('desk-position-table').hidden=positions.length===0;
  el('desk-position-table').parentElement.hidden=positions.length===0;
  el('desk-positions-empty').hidden=positions.length>0;
  text(el('desk-positions-count'),view.positions===null?'':positions.length+' offen');
  text(el('desk-positions-empty'),view.positions===null?'Aktueller Positionsstand unbestätigt.':'Keine offenen Strategiepositionen.');
}

export function updateTradeDesk(data,now=Date.now(),rows,activity){
  if(!panel)return;
  latest=data;render(data,now,rows,activity);
}

if(panel){
  el('desk-market').addEventListener('change',event=>{selected=event.target.value;render(latest,Date.now());});
  el('desk-style').addEventListener('change',()=>render(latest,Date.now()));
  el('desk-history').addEventListener('click',()=>{
    if(!el('desk-market').disabled&&selected)window.dispatchEvent(new CustomEvent('aban-observe-market',{detail:{symbol:selected}}));
  });
}
