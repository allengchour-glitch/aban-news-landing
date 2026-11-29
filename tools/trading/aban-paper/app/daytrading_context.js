import {signal,FEE} from './daytrading_kern.js';
import {liveQuote} from './daytrading_live.js';
const symbols=['BTCUSDT','ETHUSDT'];
const finite=(...values)=>{if(!values.every(Number.isFinite))throw Error('Umfeldwert nicht berechenbar.');};
const average=values=>values[0]+values.reduce((s,v)=>s+(v-values[0])/values.length,0);
export function marketMeasures(rows=[],q,now=Date.now(),online=true){
  const result={candleTime:null,quoteTime:null,trend:null,maGapPct:null,atrPct:null,sigmaPct:null,volumeRatio:null,spreadBps:null,roundTripLong:null,roundTripShort:null,stressLong:null,stressShort:null};
  try{
    if(!online)throw Error('Offline');
    const decision=signal(rows,now);if(!decision.candle)throw Error('Kerzen fehlen');
    const bars=rows.filter(r=>Number(r[6])<now).slice(-22),closes=bars.map(r=>Number(r[4]));
    const ma9=average(closes.slice(-9)),ma21=average(closes.slice(-21)),gap=(ma9/ma21-1)*100;
    const returns=closes.slice(1).map((v,i)=>Math.log(v)-Math.log(closes[i])).slice(-20),mean=average(returns);
    const sigma=Math.sqrt(average(returns.map(v=>(v-mean)**2)))*100;
    const ranges=bars.slice(-14).map((r,i)=>{const prior=Number(bars[bars.length-15+i][4]);return Math.max(Number(r[2])-Number(r[3]),Math.abs(Number(r[2])-prior),Math.abs(Number(r[3])-prior));});
    const atr=average(ranges)/closes.at(-1)*100;finite(gap,sigma,atr);
    Object.assign(result,{candleTime:decision.candle,trend:ma9>ma21?'up':ma9<ma21?'down':'flat',maGapPct:gap,atrPct:atr,sigmaPct:sigma});
    const volumes=bars.slice(-21).map(r=>Number(r[5]));
    if(volumes.every(v=>Number.isFinite(v)&&v>=0)){const baseline=average(volumes.slice(0,-1)),ratio=volumes.at(-1)/baseline;if(baseline>0&&Number.isFinite(ratio))result.volumeRatio=ratio;}
  }catch{}
  try{
    if(!online)throw Error('Offline');liveQuote(q,now);const mid=q.bid+(q.ask-q.bid)/2;
    const cost=(side,slip)=>{const entry=side==='long'?q.ask*(1+slip):q.bid*(1-slip),exit=side==='long'?q.bid*(1-slip):q.ask*(1+slip);
      const quantity=100/entry,net=(exit-entry)*quantity*(side==='long'?1:-1)-(100+exit*quantity)*FEE;finite(net);return -net;};
    const costs={spreadBps:(q.ask-q.bid)/mid*10000,roundTripLong:cost('long',0),roundTripShort:cost('short',0),stressLong:cost('long',.0005),stressShort:cost('short',.0005)};
    finite(...Object.values(costs));Object.assign(result,costs,{quoteTime:q.bookRequestedAt});
  }catch{}
  return result;
}
export function marketCorrelation(markets,now=Date.now(),online=true){
  try{
    if(!online)throw Error('Offline');
    const rows=symbols.map(s=>{const r=markets[s]?.rows||[];if(!signal(r,now).candle)throw Error('Kerzen fehlen');return r.filter(b=>Number(b[6])<now).slice(-21);});
    if(rows[0].some((r,i)=>Number(r[6])!==Number(rows[1][i][6])))return null;
    const returns=rows.map(r=>r.slice(1).map((v,i)=>Math.log(Number(v[4]))-Math.log(Number(r[i][4]))));
    const means=returns.map(average),centered=returns.map((r,i)=>r.map(v=>v-means[i]));
    const covariance=centered[0].reduce((s,v,i)=>s+v*centered[1][i],0),denominator=Math.sqrt(centered[0].reduce((s,v)=>s+v*v,0))*Math.sqrt(centered[1].reduce((s,v)=>s+v*v,0));
    const value=covariance/denominator;return denominator>1e-24&&Number.isFinite(value)?Math.max(-1,Math.min(1,value)):null;
  }catch{return null;}
}
// Kalenderzeiten über Intl statt Windows-abhängiger IANA-Daten in Python umrechnen.
function calendarTimeRaw(start,timezone){
  const m=/^(\d{4})(\d{2})(\d{2})T(\d{2})(\d{2})(\d{2})(Z?)$/.exec(start||'');if(!m)return null;
  const parts=m.slice(1,7).map(Number),wall=Date.UTC(parts[0],parts[1]-1,parts[2],...parts.slice(3));
  if(new Date(wall).toISOString().replace(/[-:]/g,'').slice(0,15)!==start.slice(0,15))return null;
  if(m[7]==='Z'&&timezone==='UTC')return wall;
  if(!['US-Eastern','US/Eastern','America/New_York'].includes(timezone)||m[7])return null;
  const format=new Intl.DateTimeFormat('en-GB',{timeZone:'America/New_York',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',second:'2-digit',hourCycle:'h23'});
  const local=t=>{const p=Object.fromEntries(format.formatToParts(t).map(p=>[p.type,p.value]));return Date.UTC(+p.year,+p.month-1,+p.day,+p.hour,+p.minute,+p.second);};
  let utc=wall;for(let i=0;i<4;i++)utc+=wall-local(utc);
  if(local(utc)!==wall||local(utc-3600000)===wall||local(utc+3600000)===wall)return null;
  return utc;
}
const calendarCache=new Map();
export function calendarTime(start,timezone){
  const key=String(start)+'|'+String(timezone);if(calendarCache.has(key))return calendarCache.get(key);
  const value=calendarTimeRaw(start,timezone);if(calendarCache.size>=2000)calendarCache.clear();calendarCache.set(key,value);return value;
}
const validTime=t=>Number.isFinite(t)&&t>=0&&Number.isFinite(new Date(t).getTime());
const domains={coindesk:'coindesk.com',fed:'federalreserve.gov',bls:'bls.gov'};
function safeURL(raw,id){if(!Object.hasOwn(domains,id))return null;try{const u=new URL(raw),d=domains[id];return u.protocol==='https:'&&!u.username&&(u.hostname===d||u.hostname.endsWith('.'+d))?u.href:null;}catch{return null;}}
export function sourceContext(feed,now=Date.now(),online=true){
  const entries=Array.isArray(feed?.sources)?feed.sources:[];
  const sources=Object.keys(domains).map(id=>{
    const raw=entries.find(s=>s?.id===id),time=raw?.fetchedAt;
    const fresh=online&&!!raw&&['ok','loading'].includes(raw.status)&&validTime(time)&&time<=now+1000&&now-time<=600000;
    return {id,name:raw?.name||id,fresh,fetchedAt:validTime(time)?time:null,status:raw?.status||'unknown',error:typeof raw?.error==='string'?raw.error.slice(0,100):null,skipped:Number.isSafeInteger(raw?.skipped)&&raw.skipped>=0?raw.skipped:0};
  });
  const news=[],events=[];
  for(const source of sources){const raw=entries.find(s=>s?.id===source.id);if(!raw||!Array.isArray(raw.items))continue;
    for(const item of raw.items.slice(0,1000)){
      if(!item||typeof item.title!=='string')continue;const url=safeURL(item.url,source.id);if(!url)continue;
      const title=item.title.slice(0,240);
      if(source.id==='bls'){
        const time=calendarTime(item.start,item.timezone);if(time===null)source.skipped++;
        if(time!==null&&time>=now-900000&&time<=now+7*86400000)events.push({title,url,time,source:source.id,fresh:source.fresh});
      }else if(validTime(item.publishedAt)&&item.publishedAt<=now){
        news.push({title,url,publishedAt:item.publishedAt,source:source.id,fresh:source.fresh});
      }
    }
  }
  const sorted=news.sort((a,b)=>b.publishedAt-a.publishedAt);
  const selected=[...sorted.filter(n=>n.source==='fed').slice(0,2),...sorted.filter(n=>n.source==='coindesk').slice(0,6)].sort((a,b)=>b.publishedAt-a.publishedAt);
  return {sources,news:selected,events:events.sort((a,b)=>a.time-b.time).slice(0,12)};
}
export function environmentSnapshot(markets,feed,now=Date.now(),online=true){
  const context=sourceContext(feed,now,online);
  return {version:1,capturedAt:now,role:'observationOnly',markets:Object.fromEntries(symbols.map(s=>[s,marketMeasures(markets[s]?.rows,markets[s]?.quote,now,online)])),
    correlation:marketCorrelation(markets,now,online),sources:context.sources.map(s=>({id:s.id,fresh:online&&s.fresh,fetchedAt:s.fetchedAt})),
    nextEvent:context.events.find(e=>e.fresh&&e.time>=now)||null,
    headlines:context.news.filter(n=>n.fresh&&now-n.publishedAt<=86400000).slice(0,3),
    assumptions:{feePerSide:FEE,stressSlippagePerSide:.0005,referenceAmount:100}};
}

export function validateEnvironment(value){
  const validTime=t=>Number.isFinite(t)&&t>=0&&Number.isFinite(new Date(t).getTime());
  if(!value||value.version!==1||value.role!=='observationOnly'||!validTime(value.capturedAt)||!value.markets||
    !Array.isArray(value.sources)||value.sources.length!==3||!Array.isArray(value.headlines)||value.headlines.length>3||
    (value.correlation!==null&&(!Number.isFinite(value.correlation)||Math.abs(value.correlation)>1)))throw Error('Ungültiger Marktumfeld-Schnappschuss.');
  for(const symbol of symbols){const m=value.markets[symbol];if(!m||![null,'up','down','flat'].includes(m.trend))throw Error('Ungültige Umfeldkennzahlen.');
    for(const key of ['candleTime','quoteTime','maGapPct','atrPct','sigmaPct','volumeRatio','spreadBps','roundTripLong','roundTripShort','stressLong','stressShort'])
      if(m[key]!==null&&!Number.isFinite(m[key]))throw Error('Ungültiger Umfeldwert.');
    for(const key of ['candleTime','quoteTime'])if(m[key]!==null&&!validTime(m[key]))throw Error('Ungültige Umfeldzeit.');
    for(const key of ['atrPct','sigmaPct','volumeRatio','spreadBps','roundTripLong','roundTripShort','stressLong','stressShort'])if(m[key]!==null&&m[key]<0)throw Error('Negativer Umfeldwert.');
  }
  if(new Set(value.sources.map(s=>s.id)).size!==3||value.sources.some(s=>!Object.hasOwn(domains,s.id)||typeof s.fresh!=='boolean'||(s.fetchedAt!==null&&!validTime(s.fetchedAt))))throw Error('Ungültige Umfeldquellen.');
  for(const n of value.headlines)if(!n||typeof n.title!=='string'||n.title.length>240||!safeURL(n.url,n.source)||!validTime(n.publishedAt)||n.publishedAt>value.capturedAt)throw Error('Ungültige Umfeldmeldung.');
  const e=value.nextEvent;if(e!==null&&(!e||typeof e.title!=='string'||e.title.length>240||e.source!=='bls'||!safeURL(e.url,e.source)||!validTime(e.time)||e.time<value.capturedAt))throw Error('Ungültiger Umfeldtermin.');
  const a=value.assumptions;if(!a||a.feePerSide!==FEE||a.stressSlippagePerSide!==.0005||a.referenceAmount!==100)throw Error('Ungültige Umfeldannahmen.');
  return value;
}
