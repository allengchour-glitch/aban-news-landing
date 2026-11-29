// SETZUNG: vor Auswertung festes Forschungsprofil. Keine Handelsfreigabe und keine Optimierung.
import {signal, STRATEGIES, FEE} from './daytrading_kern.js';
import {marketMeasures} from './daytrading_context.js';
import {liveQuote} from './daytrading_live.js';
import {validateBars} from './daytrading_vergleich.js';
export const SCALPING = Object.freeze({version:1,amount:100,maxSpreadBps:3,minVolumeRatio:1,
  maxCostAtrRatio:.35,maxAtrPct:1.5,stopAtr:1.5,minStopPct:.15,maxStopPct:.75,
  grossRewardRisk:3,minNetRewardRisk:1.5,extraSlippagePerSide:.0005,maxMinutes:5});
export const SCALPING_AGGRESSIVE = Object.freeze({...SCALPING,maxSpreadBps:5,minVolumeRatio:.8,maxCostAtrRatio:.6,minNetRewardRisk:1.2,maxMinutes:3});
export const SCALPING_RISK = Object.freeze({...SCALPING_AGGRESSIVE,amount:300});
export function scalpingPolicy(profile='scalping-v1') {
  if(profile==='scalping-v1')return SCALPING;
  if(profile==='scalping-aggressiv-v1')return SCALPING_AGGRESSIVE;
  if(profile==='scalping-risiko-v1')return SCALPING_RISK;
  throw Error('Unbekanntes Scalping-Profil.');
}
const finite = (...v) => {if (!v.every(Number.isFinite)) throw Error('Scalping-Rechnung nicht darstellbar.');};
export function scalpPlan(side,q,atrPct,profile='scalping-v1') {
  const policy=scalpingPolicy(profile);
  if (!['long','short'].includes(side) || !Number.isFinite(atrPct) || atrPct <= 0 ||
      !q || ![q.bid,q.ask].every(v=>Number.isFinite(v)&&v>0) || q.ask<q.bid) throw Error('Scalping-Plandaten fehlen.');
  const stopPct=Math.max(policy.minStopPct,Math.min(policy.maxStopPct,atrPct*policy.stopAtr));
  const direction=side==='long'?1:-1,entry=side==='long'?q.ask:q.bid;
  const stop=entry*(1-direction*stopPct/100),target=entry*(1+direction*stopPct*policy.grossRewardRisk/100);
  function outcome(exit,slip) {
    const e=entry*(1+direction*slip),x=exit*(1-direction*slip),qty=policy.amount/e;
    return (x-e)*qty*direction-(policy.amount+x*qty)*FEE;
  }
  const reward=outcome(target,0),risk=-outcome(stop,0),stressReward=outcome(target,policy.extraSlippagePerSide),stressRisk=-outcome(stop,policy.extraSlippagePerSide);
  finite(entry,stop,target,stopPct,reward,risk,stressReward,stressRisk);
  if (risk<=0||stressRisk<=0) throw Error('Scalping-Risiko ungültig.');
  const netRewardRisk=reward/risk,stressRewardRisk=stressReward/stressRisk;finite(netRewardRisk,stressRewardRisk);
  return {side,entry,stop,target,stopPct,targetPct:stopPct*policy.grossRewardRisk,
    reward,risk,stressReward,stressRisk,netRewardRisk,stressRewardRisk,maxMinutes:policy.maxMinutes};
}
export function scalpRadar(rows,q,now=Date.now(),online=true,profile='scalping-v1') {
  const policy=scalpingPolicy(profile);
  const text=value=>value.toLocaleString('de-DE');
  const base={format:'aban-scalping-radar',version:1,paperOnly:true,observationOnly:true,
    independentForwardConfirmed:false,createdAt:now,profile,policy,feePerSide:FEE,metrics:null,candidates:[],checks:[]};
  try {
    if (!online) throw Error('Offline: keine aktuellen Setups bewerten.');
    liveQuote(q,now);
    const closed=rows.filter(r=>Array.isArray(r)&&Number(r[6])<now);validateBars(closed);
    const m=marketMeasures(closed,q,now,true);
    if ([m.atrPct,m.volumeRatio,m.spreadBps,m.roundTripLong,m.roundTripShort,m.stressLong,m.stressShort].some(v=>!Number.isFinite(v))||m.atrPct<=0||m.candleTime===null)
      throw Error('Aktuelle Kerzen, ATR oder belastbare Volumenbasis fehlen.');
    // marketMeasures berechnet Kosten für 100 USDT: beide Größen auf denselben Einsatz beziehen.
    const per100=Math.max(m.stressLong,m.stressShort),stressCost=per100*policy.amount/100,costAtrRatio=per100/(100*m.atrPct/100);
    finite(costAtrRatio);
    const checks=[
      {id:'causal',passed:q.bookRequestedAt>m.candleTime,label:'Kurs nach Signal-Kerzenschluss'},
      {id:'spread',passed:m.spreadBps<=policy.maxSpreadBps,label:'Spread höchstens '+policy.maxSpreadBps+' Basispunkte'},
      {id:'volume',passed:m.volumeRatio>=policy.minVolumeRatio,label:'Minutenvolumen mindestens '+text(policy.minVolumeRatio)+' × Vorgänger-Durchschnitt'},
      {id:'cost-atr',passed:costAtrRatio<=policy.maxCostAtrRatio,label:'Stresskosten höchstens '+text(policy.maxCostAtrRatio*100)+' % einer Minuten-ATR'},
      {id:'volatility',passed:m.atrPct<=policy.maxAtrPct,label:'Minuten-ATR höchstens '+policy.maxAtrPct+' %'}];
    const candidates=Object.entries(STRATEGIES).map(([strategy,name])=>{
      const decision=signal(closed,now,strategy),plan=decision.side?scalpPlan(decision.side,q,m.atrPct,profile):null;
      const aligned=decision.side===null?null:decision.side==='long'?m.trend==='up':m.trend==='down';
      const gates=[...checks,...(plan?[
        {id:'trend',passed:aligned,label:'Signal stimmt mit MA9/21-Richtung überein'},
        {id:'net-rr',passed:plan.netRewardRisk>=policy.minNetRewardRisk,label:'Netto-Chance/Risiko mindestens '+text(policy.minNetRewardRisk)},
        {id:'stress-rr',passed:plan.stressRewardRisk>=policy.minNetRewardRisk,label:'Auch mit Slippage mindestens '+text(policy.minNetRewardRisk)}]:[])];
      return {strategy,name,side:decision.side,candle:decision.candle,plan,checks:gates,
        status:!decision.side?'no-signal':gates.every(g=>g.passed)?'research-only':'blocked'};
    });
    return {...base,status:'observed',input:{rows:closed.slice(-25).map(r=>r.slice(0,7)),quote:{...q}},candleTime:m.candleTime,quoteTime:q.bookRequestedAt,
      metrics:{...m,costAtrRatio,tradeStressCost:stressCost,costBasisAmount:100},checks,candidates};
  } catch(error) {return {...base,status:'unknown',reason:error.message};}
}
