// Kompakte Dienstansicht: nur vorhandene Papierdaten, keine Abfragen oder Ausführung.
import {activityView,decisionView} from './daytrading_decisions.js';
import {marketModel} from './daytrading_charts.js';
import {PARALLEL,TRADE_SYMBOLS} from './daytrading_forward.js';
import {STRATEGIES,FEE,bookCapacity} from './daytrading_kern.js';
import {scalpPlan} from './daytrading_scalping.js';
import {moneyTotals} from './daytrading_trade_overview.js';

const record=value=>value!==null&&typeof value==='object'&&!Array.isArray(value);
const finite=Number.isFinite;
const stamp=value=>Number.isSafeInteger(value)&&value>=0&&finite(new Date(value).getTime());
const fresh=(value,now)=>stamp(value)&&0<=now-value&&now-value<=10000;
const positive=value=>finite(value)&&value>0;
const near=(a,b)=>finite(a)&&finite(b)&&Math.abs(a-b)<=Math.max(1,Math.abs(a),Math.abs(b))*1e-8;
const numeric=value=>(typeof value==='number'||typeof value==='string'&&value.trim()!=='')&&finite(Number(value));
const quoteFresh=(q,now)=>record(q)&&positive(q.bid)&&positive(q.ask)&&q.ask>=q.bid&&
  fresh(q.time,now)&&fresh(q.bookRequestedAt,now)&&q.bookRequestedAt<=q.time;
function sharedQuote(books,now){
  const q=books[0]?.quote;
  return books.length===4&&new Set(books.map(b=>b.strategy)).size===4&&
    books.every(b=>Object.hasOwn(STRATEGIES,b.strategy)&&quoteFresh(b.quote,now)&&
      ['bid','ask','time','bookRequestedAt'].every(k=>b.quote[k]===q[k]))?q:null;
}

function visibleBook(books,q,amount){
  const side=(name,key)=>books.every(b=>b.quote[key]===q[key])?bookCapacity(q,name,amount):null;
  return {buy:side('buy','askQty'),sell:side('sell','bidQty'),amount};
}

function chartFor(report,coin,now){
  if(!record(coin?.analysis)||!record(report?.input)||!Array.isArray(report.input.rows))return null;
  const rows=report.input.rows;
  if(rows.length<23||rows.length>25)return null;
  for(let i=0;i<rows.length;i++){
    const r=rows[i];
    if(!Array.isArray(r)||r.length!==7||!r.every(numeric))return null;
    const [t,o,h,l,c,v,end]=r.map(Number);
    if(!stamp(t)||t%60000!==0||!stamp(end)||end!==t+59999||end>=report.createdAt||end>=now||
      ![o,h,l,c].every(positive)||v<0||h<Math.max(o,l,c)||l>Math.min(o,c)||
      i>0&&t!==Number(rows[i-1][0])+60000)return null;
  }
  const end=Number(rows.at(-1)[6]);
  if(end!==coin.analysis.candleTime||end!==report.candleTime||now-end>90000)return null;
  try{return marketModel(rows,now,'30');}catch{return null;}
}

function entryEconomics(rule,report,q,atrPct){
  if(!['observed','blocked','waiting'].includes(rule.state)||!positive(atrPct)||
    !Array.isArray(report?.candidates)||q.bookRequestedAt<=report.candleTime)return null;
  const candidate=report.candidates.find(value=>record(value)&&value.strategy===rule.strategy);
  if(!['long','short'].includes(candidate?.side))return null;
  try{
    const {stressReward,stressRisk}=scalpPlan(candidate.side,q,atrPct,report.profile);
    const outcomes=stressRisk+stressReward;
    const breakEvenPct=stressReward>0&&positive(outcomes)?100*(stressRisk/outcomes):null;
    return {targetNet:stressReward,stopRisk:stressRisk,breakEvenPct};
  }catch{return null;}
}

function positionView(data,now,activity,markets,money){
  if(!activity.current||activity.service?.state==='error'||!markets.length||
    typeof data?.desiredRunning!=='boolean'||typeof data?.running!=='boolean')return null;
  if(!money.valid||!money.fresh)return null;
  const result=[];
  for(const book of data.books){
    if(typeof book.pendingClose!=='boolean'||book.pendingClose&&book.position===null)return null;
    const p=book.position;
    if(p===null)continue;
    if(!record(p)||p.symbol!==book.symbol||p.strategy!==book.strategy||!['long','short'].includes(p.side)||
      ![p.entry,p.amount,p.quantity].every(positive)||!stamp(p.time)||p.time>now||
      !near(p.entry*p.quantity,p.amount))return null;
    let openNet=null;
    const q=sharedQuote(data.books.filter(b=>b.symbol===book.symbol),now);
    if(q&&finite(book.openNet)){
      const exit=p.side==='long'?q.bid:q.ask;
      const expected=(exit-p.entry)*p.quantity*(p.side==='long'?1:-1)-(exit*p.quantity+p.amount)*FEE;
      if(near(expected,book.openNet))openNet=book.openNet;
    }
    result.push({symbol:book.symbol,strategy:book.strategy,side:p.side,entry:p.entry,amount:p.amount,
      openNet,pendingClose:book.pendingClose});
  }
  return result;
}

function paperWallet(data,now,activity,money){
  if(data?.paperOnly!==true||data.wallet==null)return null;
  const unconfirmed={state:'unconfirmed',initialCapital:null,activatedAt:null,balance:null,committed:null,available:null,realizedNet:null};
  const wallet=data.wallet;
  if(!activity.current||activity.service?.state==='error'||!money.fresh||!record(wallet))return unconfirmed;
  const {state,initialCapital,activatedAt,balance,committed,available,realizedNet}=wallet;
  if(!positive(initialCapital)||!near(committed,money.positionAmount)||committed<0)return unconfirmed;
  if(state==='waiting'&&[activatedAt,balance,available,realizedNet].every(value=>value===null)){
    return {state,initialCapital,activatedAt,balance,committed,available,realizedNet};
  }
  if(state==='active'&&stamp(activatedAt)&&activatedAt<=now&&finite(realizedNet)&&
    near(balance,initialCapital+realizedNet)&&near(available,balance-committed*(1+FEE))){
    return {state,initialCapital,activatedAt,balance,committed,available,realizedNet};
  }
  return unconfirmed;
}

function paperBudget(data,money,positions,wallet){
  if(positions===null||money.budgetRemaining===null)return null;
  const {amount:perTrade,limits}=data.settings;
  const {parallel}=data;
  const {maxPositions}=parallel;
  if(!positive(perTrade)||parallel.entryAmount!==perTrade||parallel.openPositions!==positions.length||
    !Number.isSafeInteger(maxPositions)||maxPositions<1||maxPositions>PARALLEL.maxPositions||maxPositions!==limits?.maxPositions||
    parallel.maxAmount!==PARALLEL.maxAmount||parallel.maxAmount!==limits?.maxAmount)return null;
  const freeSlots=Math.min(Math.max(0,maxPositions-positions.length),Math.floor(money.budgetRemaining/perTrade));
  if(freeSlots!==parallel.freeEntrySlots)return null;
  let free=freeSlots*perTrade;
  if(wallet?.state==='waiting')free=0;
  if(wallet?.state==='unconfirmed')free=null;
  if(wallet?.state==='active'){
    const walletSlots=Math.floor(Math.max(0,wallet.available)/(perTrade*(1+FEE)));
    free=Math.min(freeSlots,walletSlots)*perTrade;
  }
  return {inUse:money.positionAmount,free,limit:Math.min(maxPositions*perTrade,parallel.maxAmount),perTrade};
}

export function deskView(data,requestedSymbol,now=Date.now(),rows=decisionView(data,now),activity=activityView(data,now,rows)){
  const configured=data?.settings?.markets;
  const markets=Array.isArray(configured)&&configured.length>=2&&configured.length<=20&&
    new Set(configured).size===configured.length&&configured.every(s=>TRADE_SYMBOLS.includes(s))?[...configured]:[];
  const symbol=markets.includes(requestedSymbol)?requestedSymbol:markets[0]??null;
  const coin=Array.isArray(activity.coins)?activity.coins.find(c=>record(c)&&c.symbol===symbol):null;
  const selected=Array.isArray(rows)?rows.filter(r=>record(r)&&r.symbol===symbol):[];
  const states=['unknown','error','pending','open','paused','blocked','waiting','observed'];
  const rules=data?.paperOnly===true&&selected.length===4&&new Set(selected.map(r=>r.strategy)).size===4&&selected.every(r=>
    Object.hasOwn(STRATEGIES,r.strategy)&&r.name===STRATEGIES[r.strategy]&&states.includes(r.state)&&
    ['label','detail','reason'].every(k=>typeof r[k]==='string')&&
    (r.seen===null||stamp(r.seen)&&r.seen<=now)&&
    (r.trades===null||Number.isSafeInteger(r.trades)&&r.trades>=0))?selected.map(r=>({...r})):[];
  const books=Array.isArray(data?.books)?data.books.filter(b=>record(b)&&b.symbol===symbol):[];
  const q=sharedQuote(books,now);
  const quoted=data?.paperOnly===true&&activity.current===true&&activity.service?.state!=='error'&&
    coin&&q&&finite(coin.price)&&
    coin.quoteTime===q.time&&near(coin.price,q.bid+(q.ask-q.bid)/2);
  const report=data?.analysis?.reports?.[symbol];
  const chart=quoted?chartFor(report,coin,now):null;
  if(chart)for(const rule of rules){
    rule.entryEconomics=entryEconomics(rule,report,q,coin.analysis.atrPct);
  }
  const spread=quoted?(q.ask-q.bid)/(q.bid+(q.ask-q.bid)/2)*10000:null;
  const settings=data?.settings,amount=settings?.amount;
  const liquidity=quoted&&settings?.paperOnly===true&&settings.format==='aban-paper-settings'&&
    settings.profile===data.profile&&positive(amount)?visibleBook(books,q,amount):null;
  const money=moneyTotals(data,now);
  const positions=positionView(data,now,activity,markets,money);
  const wallet=paperWallet(data,now,activity,money);
  return {markets,symbol,service:activity.service,rules,price:quoted?coin.price:null,quoteTime:quoted?q.time:null,
    bid:quoted?q.bid:null,ask:quoted?q.ask:null,spreadBps:finite(spread)?spread:null,liquidity,
    trend:quoted&&['up','down','flat'].includes(coin.analysis?.trend)?coin.analysis.trend:null,
    chart,positions,wallet,budget:paperBudget(data,money,positions,wallet),
    events:Array.isArray(activity.events)?activity.events.slice(0,6).map(event=>({...event})):[]};
}
