import fs from 'node:fs';
const S=['SPY','QQQ','IWM','EFA','EEM','TLT','GLD','TQQQ','QLD','ACWI','BIL','CHF=X'];
for(const s of S){const r=await fetch(`https://query1.finance.yahoo.com/v8/finance/chart/${encodeURIComponent(s)}?period1=946684800&period2=${Math.floor(Date.now()/1000)}&interval=1d&events=div%2Csplit`,{headers:{'User-Agent':'Mozilla/5.0'}});
 if(!r.ok){console.log(s,'HTTP',r.status);continue}const j=await r.json();const c=j.chart.result[0];const adj=c.indicators.adjclose?.[0]?.adjclose||c.indicators.quote[0].close;
 const rows=c.timestamp.map((t,i)=>[new Date(t*1000).toISOString().slice(0,10),adj[i]]).filter(x=>x[1]!=null);
 fs.writeFileSync(s.replace('=','_')+'.json',JSON.stringify(rows));console.log(s,rows.length,rows[0][0],rows.at(-1)[0]);}
