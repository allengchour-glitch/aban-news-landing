import {scalpRadar,scalpingPolicy} from './daytrading_scalping.js';
export function scalpingPanel({market}) {
  const $=id=>document.getElementById(id),number=(v,d=2)=>Number.isFinite(v)?v.toLocaleString('de-DE',{maximumFractionDigits:d}):'Unbekannt';
  let reports={},signature='',manualProfile=false;
  $('scalping-profile').addEventListener('change',()=>{manualProfile=true;signature='';});
  const readReports=()=>{
    const active=$('autobot-service').dataset.profile;
    if(!manualProfile&&['scalping-v1','scalping-aggressiv-v1','scalping-risiko-v1'].includes(active))$('scalping-profile').value=active;
    return Object.fromEntries(['BTCUSDT','ETHUSDT'].map(symbol=>{const m=market(symbol);return[symbol,scalpRadar(m.rows||[],m.quote,Date.now(),navigator.onLine,$('scalping-profile').value)];}));
  };
  $('scalping-export').onclick=()=>{
    reports=readReports();
    const data={format:'aban-scalping-snapshot',paperOnly:true,observationOnly:true,exportedAt:Date.now(),profile:$('scalping-profile').value,policy:scalpingPolicy($('scalping-profile').value),reports};
    const url=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));
    const a=document.createElement('a');a.href=url;a.download='scalping-radar.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
  };
  return {render(){
    reports=readReports();
    const policy=scalpingPolicy($('scalping-profile').value);
    $('scalping-assumptions').textContent='Forschungsprofil: '+policy.amount+' Papier-USDT, Stop '+number(policy.stopAtr)+' × Minuten-ATR (0,15–0,75 %), Ziel dreifacher Stop-Abstand, Zeitlimit '+policy.maxMinutes+' Minuten. Spread höchstens '+policy.maxSpreadBps+' bp, Volumenratio mindestens '+number(policy.minVolumeRatio)+', Stresskosten/ATR höchstens '+number(policy.maxCostAtrRatio*100)+' %, Netto-/Stress-CRV mindestens '+number(policy.minNetRewardRisk)+'. Gebührenannahme 0,05 % und Stress-Slippage 0,05 % je Richtung; ATR höchstens 1,5 %.';
    const next=JSON.stringify(Object.fromEntries(Object.entries(reports).map(([s,r])=>[s,{...r,createdAt:0}])));
    if(next===signature)return;signature=next;
    const panels=Object.entries(reports).map(([symbol,r])=>{
      const article=document.createElement('article');article.className='scalping-market';article.dataset.symbol=symbol;
      const h=document.createElement('h3');h.textContent=symbol==='BTCUSDT'?'Bitcoin · BTC/USDT':'Ethereum · ETH/USDT';article.append(h);
      const info=document.createElement('p');info.className='mut';
      info.textContent=r.status==='unknown'?r.reason:'Abgeschlossene Minutenkerze · '+new Date(r.candleTime).toLocaleTimeString('de-DE',{timeZone:'Europe/Zurich'});article.append(info);
      if(r.metrics){
        const dl=document.createElement('dl');dl.className='context-metrics';
        for(const[label,value]of [['Spread',number(r.metrics.spreadBps)+' bp'],['ATR / Kurs',number(r.metrics.atrPct,3)+' %'],['Relatives Volumen',number(r.metrics.volumeRatio)+' ×'],['Stresskosten / Minuten-ATR',number(r.metrics.costAtrRatio*100)+' %'],['Stresskosten je '+policy.amount+' USDT',number(r.metrics.tradeStressCost)+' USDT']]){
          const div=document.createElement('div'),dt=document.createElement('dt'),dd=document.createElement('dd');dt.textContent=label;dd.textContent=value;div.append(dt,dd);dl.append(div);
        }article.append(dl);
        const checks=document.createElement('ul');checks.className='scalping-checks';
        for(const check of r.checks){const li=document.createElement('li');li.dataset.passed=check.passed;li.textContent=(check.passed?'✓ ':'× ')+check.label;checks.append(li);}article.append(checks);
        for(const c of r.candidates){
          const box=document.createElement('div');box.className='scalping-candidate';box.dataset.status=c.status;
          const title=document.createElement('h4');title.textContent=c.name;const status=document.createElement('p');
          status.textContent=c.status==='no-signal'?'Kein Einstiegssignal in letzter Kerze':c.status==='blocked'?c.side.toUpperCase()+' · Filter nicht erfüllt':c.side.toUpperCase()+' · nur weiterforschen, keine Handelsfreigabe';box.append(title,status);
          if(c.plan){const detail=document.createElement('p');detail.className='mut';detail.textContent='Stop '+number(c.plan.stopPct,3)+' % · Ziel '+number(c.plan.targetPct,3)+' % · Netto-CRV '+number(c.plan.netRewardRisk)+' / Stress '+number(c.plan.stressRewardRisk)+' · max. '+c.plan.maxMinutes+' Min.';box.append(detail);
            const reasons=document.createElement('p');reasons.className='mut';reasons.textContent=c.checks.filter(g=>!g.passed).map(g=>g.label).join(' · ');box.append(reasons);
          }article.append(box);
        }
      }
      return article;
    });
    $('scalping-markets').replaceChildren(...panels);
    $('scalping-export').disabled=false;
  }};
}
