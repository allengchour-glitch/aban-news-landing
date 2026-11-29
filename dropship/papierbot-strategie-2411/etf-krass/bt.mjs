import fs from 'node:fs';
const L=s=>new Map(JSON.parse(fs.readFileSync(s+'.json')));
const D={};for(const s of ['SPY','QQQ','EFA','EEM','TLT','TQQQ','BIL','CHF_X'])D[s]=L(s);
const dates=[...D.SPY.keys()];
const ret=(s,i)=>{const a=D[s].get(dates[i-1]),b=D[s].get(dates[i]);return a&&b?b/a-1:null};
const cashR=i=>{const r=ret('BIL',i);return r!=null?r:0.03/252};
const lev=(s,i,L)=>{const r=ret(s,i);return r==null?null:L*r-(L-1)*cashR(i)-0.022/252};
const sma=(s,i,n)=>{let t=0,k=0;for(let j=i-n+1;j<=i;j++){const v=D[s].get(dates[j]);if(v==null)return null;t+=v;k++}return t/k};
const COST=0.001;
function run(name,from,decide,lookahead=false){ // decide(i)->{asset,L} using info up to close i
  let v=1,peak=1,mdd=0,prev=null,yr={},trades=0;let start=dates.findIndex(d=>d>=from);
  let pos=decide(start);
  for(let i=start+1;i<dates.length;i++){
    const p=lookahead?decide(i):pos; // lookahead: uses today's close for today's return (Kontrolle)
    let r=p.asset==='CASH'?cashR(i):(p.L>1?lev(p.asset,i,p.L):ret(p.asset,i));if(r==null)r=0;
    v*=1+r; const key=JSON.stringify(p); if(prev&&key!==prev){v*=1-COST;trades++} prev=key;
    peak=Math.max(peak,v);mdd=Math.max(mdd,1-v/peak);const y=dates[i].slice(0,4);yr[y]=yr[y]||{s:null};if(yr[y].s==null)yr[y].s=v/(1+r);yr[y].e=v;
    if(!lookahead)pos=decide(i);
  }
  const yrs=(Date.parse(dates.at(-1))-Date.parse(dates[start]))/3.156e10;const cagr=Math.pow(v,1/yrs)-1;
  const yv=Object.entries(yr).map(([y,o])=>[y,o.e/o.s-1]);const worst=yv.reduce((a,b)=>b[1]<a[1]?b:a);
  // CHF: CHF_X = CHF pro USD
  const fx=d=>{let k=dates.indexOf(d);while(k>0&&!D.CHF_X.get(dates[k]))k--;return D.CHF_X.get(dates[k])};
  const vchf=v*fx(dates.at(-1))/fx(dates[start]);const cagrChf=Math.pow(vchf,1/yrs)-1;
  return {name,ab:dates[start],cagr:(cagr*100).toFixed(1)+'%',cagrCHF:(cagrChf*100).toFixed(1)+'%',maxDD:(mdd*100).toFixed(0)+'%',schlechtestesJahr:worst[0]+' '+(worst[1]*100).toFixed(0)+'%',aus5000CHF:Math.round(5000*vchf),wechsel:trades,jahreImPlus:yv.filter(x=>x[1]>0).length+'/'+yv.length,jahre:Object.fromEntries(yv.map(([y,r])=>[y,(r*100).toFixed(0)]))};
}
const hold=(a,L=1)=>()=>({asset:a,L});
const trend=(a,L,n=200)=>i=>{const m=sma(a,i,n),c=D[a].get(dates[i]);return m&&c>m?{asset:a,L}:{asset:'CASH',L:1}};
const dual=i=>{ // monatlich: beste 12-Monats-Rendite aus SPY QQQ EFA EEM, wenn > Cash, sonst TLT
  const d=dates[i];const lastOfMonth=i+1>=dates.length||dates[i+1].slice(0,7)!==d.slice(0,7);
  if(!lastOfMonth&&dual.prev)return dual.prev;
  const r12=s=>{const a=D[s].get(dates[i-252]),b=D[s].get(d);return a&&b?b/a-1:-9};
  const best=['SPY','QQQ','EFA','EEM'].map(s=>[s,r12(s)]).sort((a,b)=>b[1]-a[1])[0];
  const cash12=(()=>{let v=1;for(let k=i-251;k<=i;k++)v*=1+cashR(k);return v-1})();
  dual.prev=best[1]>cash12?{asset:best[0],L:1}:{asset:'TLT',L:1};return dual.prev;};
const out=[];const F=process.argv[2]||'2001-01-01';
for(const [n,f] of [['S&P 500 halten',hold('SPY')],['Nasdaq 100 halten',hold('QQQ')],['3x Nasdaq halten',hold('QQQ',3)],['Nasdaq Trend 200',trend('QQQ',1)],['2x Nasdaq Trend 200',trend('QQQ',2)],['3x Nasdaq Trend 200',trend('QQQ',3)],['S&P 2x Trend 200',trend('SPY',2)],['Dual Momentum',dual]]){dual.prev=null;out.push(run(n,F,f))}
for(const o of out){const {jahre,...k}=o;console.log(JSON.stringify(k))}
fs.writeFileSync('ergebnis-'+F+'.json',JSON.stringify(out,null,1));
// Kontrollen
dual.prev=null;const la=run('KONTROLLE 3x Trend mit Blick in die Zukunft',F,trend('QQQ',3),true);console.log('Kontrolle Lookahead',la.cagr,la.maxDD);
// Simulation gegen echten TQQQ 2010-02-12..heute
let s=1,t=1,st=dates.findIndex(d=>d>='2010-02-12');for(let i=st+1;i<dates.length;i++){s*=1+lev('QQQ',i,3);const r=ret('TQQQ',i);if(r!=null)t*=1+r}
console.log('Kalibrierung 3x simuliert',s.toFixed(1),'echter TQQQ',t.toFixed(1));
// Variante: Trend nur am Monatsende pruefen (praktisch fuer Handy, weniger Wechsel)
const monat=(a,L)=>{let last=null;return i=>{const d=dates[i];const eom=i+1>=dates.length||dates[i+1].slice(0,7)!==d.slice(0,7);if(!eom&&last)return last;last=trend(a,L)(i);return last}};
for(const [n,f] of [['3x Nasdaq Trend 200 MONATLICH',monat('QQQ',3)],['2x Nasdaq Trend 200 MONATLICH',monat('QQQ',2)]]){const {jahre,...k}=run(n,F,f);console.log(JSON.stringify(k))}
