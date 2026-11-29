import {TRADE_SYMBOLS} from './daytrading_forward.js';
import {STRATEGIES} from './daytrading_kern.js';
// Vorhandene Kontowerte zusammenfassen, keine neue Handels-/Kostenrechnung.
export function tradeTotals(data,now=Date.now()){
  const unknown={closed:null,open:null,total:null,count:null,positions:null};
  if(data?.available!==true||!Array.isArray(data.books)||(data.books.length<8||data.books.length>80||data.books.length%4!==0))return unknown;
  if(data.books.some(b=>!b||typeof b!=='object'||Array.isArray(b)))return unknown;
  if(new Set(data.books.map(b=>b.symbol+':'+b.strategy)).size!==data.books.length||data.books.some(b=>!TRADE_SYMBOLS.includes(b.symbol)||!Object.hasOwn(STRATEGIES,b.strategy)))return unknown;
  if(new Set(data.books.map(b=>b.symbol)).size*4!==data.books.length)return unknown;
  let closed=0,open=0,positions=0;
  const freshTick=Number.isFinite(data.lastTick)&&now>=data.lastTick&&now-data.lastTick<=20000&&data.health?.state!=='stopped';
  for(const book of data.books){
    closed=Number.isFinite(closed)&&Number.isFinite(book.closedNet)?closed+book.closedNet:null;
    if(!book.position)continue;
    positions++;
    const q=book.quote;
    const fresh=freshTick&&q&&[q.time,q.bookRequestedAt].every(t=>Number.isFinite(t)&&now>=t&&now-t<=10000);
    open=Number.isFinite(open)&&fresh&&Number.isFinite(book.openNet)?open+book.openNet:null;
  }
  if(!Number.isFinite(closed))closed=null;if(!Number.isFinite(open))open=null;
  const total=closed!==null&&open!==null&&Number.isFinite(closed+open)?closed+open:null;
  return {closed,open,total,positions,count:Number.isSafeInteger(data.closedTrades)&&data.closedTrades>=0?data.closedTrades:null};
}

const finite=Number.isFinite;
const count=value=>Number.isSafeInteger(value)&&value>=0;
const near=(a,b)=>finite(a)&&finite(b)&&Math.abs(a-b)<=Math.max(1,Math.abs(a),Math.abs(b))*1e-8;

// Kontostart kommt aus der bestätigten Ausführungskonfiguration, nicht aus einer UI-Konstante.
export function moneyTotals(data,now=Date.now()){
  const result={valid:false,fresh:false,initial:null,equity:null,returnPct:null,closed:null,open:null,total:null,
    fees:null,positionAmount:null,budgetRemaining:null,positions:null,accountCount:null,count:null};
  const totals=tradeTotals(data,now),settings=data?.settings;
  if(data?.paperOnly!==true||totals.positions===null||settings?.format!=='aban-paper-settings'||settings.paperOnly!==true||
    settings.profile!==data.profile||!Array.isArray(settings.markets)||new Set(settings.markets).size!==settings.markets.length||
    settings.independentAccounts!==data.books.length||!finite(settings.initialPaperCashPerAccount)||settings.initialPaperCashPerAccount<=0)return result;
  if(data.books.some(book=>book.position!==null&&(!book.position||typeof book.position!=='object'||Array.isArray(book.position)||
    !['long','short'].includes(book.position.side)||!['amount','entry','quantity'].every(key=>finite(book.position[key])&&book.position[key]>0))))return result;
  const markets=new Set(data.books.map(book=>book.symbol));
  if(settings.markets.length!==markets.size||settings.markets.some(symbol=>!markets.has(symbol)))return result;
  const initial=settings.initialPaperCashPerAccount*settings.independentAccounts;
  if(!finite(initial))return result;
  const fresh=data.health?.state==='recent'&&[data.lastTick,data.health?.lastCheck].every(t=>finite(t)&&now>=t&&now-t<=20000);
  const total=totals.total;
  const equity=fresh&&total!==null&&finite(initial+total)?initial+total:null;
  const returnPct=equity!==null&&finite(total/initial*100)?total/initial*100:null;
  let amount=0;
  for(const book of data.books){
    if(book.position==null)continue;
    if(typeof book.position!=='object'||Array.isArray(book.position)||!['long','short'].includes(book.position.side)||
      !finite(book.position.amount)||book.position.amount<=0){amount=null;break;}
    amount+=book.position.amount;
  }
  if(!finite(amount))amount=null;
  const limit=data.parallel?.maxAmount;
  const budgetRemaining=amount!==null&&finite(limit)&&limit>=amount&&near(data.parallel?.amount,amount)?limit-amount:null;
  const booksCount=data.books.every(book=>count(book.trades))?data.books.reduce((sum,book)=>sum+book.trades,0):null;
  return {...result,valid:true,fresh,initial,equity,returnPct,closed:totals.closed,open:totals.open,total:totals.total,
    fees:finite(data.fees)&&data.fees>=0?data.fees:null,positionAmount:amount,budgetRemaining,positions:totals.positions,
    accountCount:data.books.length,count:booksCount!==null&&count(booksCount)&&booksCount===totals.count?booksCount:null};
}

// Kennzahlen erst bei vollständigem Journal und passendem aktuellen Kontostand verwenden.
export function moneyPerformance(report,data,now=Date.now()){
  const total=moneyTotals(data,now),s=report?.summary;
  if(!total.valid||report?.format!=='aban-paper-performance'||report.paperOnly!==true||report.complete!==true||
    report.profile!==data.profile||!s||!Array.isArray(report.books)||report.books.length!==data.books.length||
    !finite(report.createdAt)||report.createdAt>now||!count(report.throughJournalId)||!count(data.journalLastId)||
    report.throughJournalId>data.journalLastId||!count(s.count)||s.count!==total.count||!near(s.closedNet,total.closed))return null;
  const expected=new Map(data.books.map(book=>[book.symbol+':'+book.strategy,book.trades]));
  for(const book of report.books){
    if(!book||typeof book!=='object')return null;
    const key=book.symbol+':'+book.strategy,n=expected.get(key);
    if(n===undefined||book.complete!==true||book.count!==n||book.expectedCount!==n)return null;
    expected.delete(key);
  }
  if(expected.size||![s.wins,s.losses,s.flat].every(count)||s.wins+s.losses+s.flat!==s.count)return null;
  if(s.count===0)return {count:0,wins:0,losses:0,flat:0,winRate:null,meanNet:null,bestTrade:null,worstTrade:null,meanHoldingMinutes:null,createdAt:report.createdAt};
  if(!finite(s.winRate)||!near(s.winRate,s.wins/s.count)||!finite(s.meanNet)||!near(s.meanNet,s.closedNet/s.count)||
    !finite(s.bestTrade)||!finite(s.worstTrade)||s.bestTrade<s.worstTrade||
    !finite(s.meanHoldingMinutes)||s.meanHoldingMinutes<0)return null;
  return {count:s.count,wins:s.wins,losses:s.losses,flat:s.flat,winRate:s.winRate,meanNet:s.meanNet,
    bestTrade:s.bestTrade,worstTrade:s.worstTrade,meanHoldingMinutes:s.meanHoldingMinutes,createdAt:report.createdAt};
}

const calendarDay=value=>{
  if(typeof value!=='string'||!/^\d{4}-\d{2}-\d{2}$/.test(value))return null;
  const stamp=Date.parse(value+'T00:00:00Z');
  return finite(stamp)&&stamp>=0&&new Date(stamp).toISOString().slice(0,10)===value?stamp:null;
};
const zurichDay=stamp=>{
  if(!finite(stamp)||!finite(new Date(stamp).getTime()))return null;
  const parts=Object.fromEntries(new Intl.DateTimeFormat('en-CA',{timeZone:'Europe/Zurich',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(stamp).map(part=>[part.type,part.value]));
  return parts.year+'-'+parts.month+'-'+parts.day;
};
function historyMonths(days,endDate){
  const months=[];
  for(const day of days){
    const month=day.date.slice(0,7);let row=months.at(-1);
    if(row?.month!==month){row={month,count:0,net:0,fees:0,cumulativeNet:day.cumulativeNet,partial:day.date.slice(-2)!=='01'||month===endDate.slice(0,7)};months.push(row);}
    row.count+=day.count;row.net+=day.net;row.fees+=day.fees;row.cumulativeNet=day.cumulativeNet;
  }
  return months;
}

// Nur abgeschlossene Ergebnisse aus demselben geprüften Bericht; keine Kontowertkurve.
export function moneyHistory(report,data,now=Date.now(),range=30){
  if(![7,30,90,366].includes(range))return null;
  const totals=moneyTotals(data,now),stats=moneyPerformance(report,data,now),h=report?.history;
  if(!totals.valid||!totals.fresh||!stats||
    h?.format!=='aban-paper-closed-history'||h.version!==1||h.timezone!=='Europe/Zurich'||h.scope!=='closed-trades-only'||
    h.complete!==true||h.reason!==null||h.maxDays!==366||h.zeroDaysMean!=='no-recorded-closed-trades'||
    !Array.isArray(h.days)||!h.days.length||h.days.length>366||!Array.isArray(h.months)||h.months.length>13||
    !finite(h.openingNet)||!count(h.openingCount)||!finite(h.openingFees)||h.openingFees<0||
    !finite(report.summary?.modeledClosedFees)||report.summary.modeledClosedFees<0)return null;
  const start=calendarDay(h.startDate),end=calendarDay(h.endDate),step=86400000;
  if(start===null||end===null||end<start||end-start>365*step||h.endDate!==zurichDay(report.createdAt)||h.days.length!==(end-start)/step+1||
    h.openingCount===0&&(h.openingNet!==0||h.openingFees!==0)||h.openingCount>0&&start!==end-365*step)return null;
  let cumulative=h.openingNet,closedCount=h.openingCount,fees=h.openingFees;
  for(const [index,day] of h.days.entries()){
    if(!day||typeof day!=='object'||Array.isArray(day)||calendarDay(day.date)!==start+index*step||!count(day.count)||
      !finite(day.net)||!finite(day.fees)||day.fees<0||!finite(day.cumulativeNet)||day.count===0&&(day.net!==0||day.fees!==0))return null;
    cumulative+=day.net;closedCount+=day.count;fees+=day.fees;
    if(!finite(cumulative)||!count(closedCount)||!finite(fees)||!near(cumulative,day.cumulativeNet))return null;
  }
  if(closedCount!==stats.count||!near(cumulative,totals.closed)||!near(fees,report.summary.modeledClosedFees))return null;
  const months=historyMonths(h.days,h.endDate);
  if(months.length!==h.months.length||months.some((month,index)=>{
    const actual=h.months[index];return !actual||actual.month!==month.month||actual.count!==month.count||actual.partial!==month.partial||
      !near(actual.net,month.net)||!near(actual.fees,month.fees)||!near(actual.cumulativeNet,month.cumulativeNet);
  }))return null;
  const offset=Math.max(0,h.days.length-range),days=h.days.slice(offset).map(day=>({...day}));
  const openingNet=offset?h.days[offset-1].cumulativeNet:h.openingNet;
  const openingCount=h.openingCount+h.days.slice(0,offset).reduce((sum,day)=>sum+day.count,0);
  const openingFees=h.openingFees+h.days.slice(0,offset).reduce((sum,day)=>sum+day.fees,0);
  const period=days.reduce((s,day)=>({count:s.count+day.count,net:s.net+day.net,fees:s.fees+day.fees}),{count:0,net:0,fees:0});
  if(![openingNet,openingFees,period.net,period.fees].every(finite))return null;
  return {days,months:historyMonths(days,h.endDate),startDate:days[0].date,endDate:h.endDate,openingNet,openingCount,openingFees,
    ...period,totalClosedNet:cumulative,createdAt:report.createdAt,throughJournalId:report.throughJournalId,range};
}
