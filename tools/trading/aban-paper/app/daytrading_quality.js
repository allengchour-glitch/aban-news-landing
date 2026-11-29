import {simulate,validateBars,COMPARISON} from './daytrading_vergleich.js';
import {STRATEGIES} from './daytrading_kern.js';
// SETZUNG: Forschungsprotokoll vor Auswertung festgelegt; keine Echtgeldfreigabe oder Profitgarantie.
export const QUALITY = Object.freeze({version:1,initialTrainingFraction:.5,folds:3,minMinutes:43200,minTestTrades:100,extraSlippagePerSide:.0005});
const SYMBOLS=['BTCUSDT','ETHUSDT'];
function finite(...v){if(!v.every(Number.isFinite))throw Error('Prüfergebnis nicht darstellbar.');}
function brief(result){return {strategy:result.strategy,count:result.count,net:result.net,fees:result.fees,profitFactor:Number.isFinite(result.profitFactor)?result.profitFactor:null,drawdownAtCloses:result.drawdownAtCloses,
  grossWins:result.journal.filter(t=>t.net>0).reduce((s,t)=>s+t.net,0),grossLosses:result.journal.filter(t=>t.net<0).reduce((s,t)=>s-t.net,0)};}
export function qualityReport(markets,now=Date.now()){
  if(!Number.isFinite(now)||!Number.isFinite(new Date(now).getTime()))throw Error('Ungültige Prüfuhr.');
  for(const symbol of SYMBOLS){validateBars(markets?.[symbol]);if(Number(markets[symbol].at(-1)[6])>=now)throw Error('Prüfung enthält nicht abgeschlossene Kerzen.');}
  const rows=markets.BTCUSDT,length=rows.length,initial=Math.floor(length*QUALITY.initialTrainingFraction);
  if(length<48||SYMBOLS.some(s=>markets[s].length!==length||Number(markets[s][0][0])!==Number(rows[0][0])))throw Error('Mindestens 48 gleiche abgeschlossene Minuten je Markt nötig.');
  const folds=[],results=[];
  for(let fold=0;fold<QUALITY.folds;fold++){
    const from=initial+Math.floor((length-initial)*fold/QUALITY.folds),end=initial+Math.floor((length-initial)*(fold+1)/QUALITY.folds);
    for(const symbol of SYMBOLS){
      const input=markets[symbol],training=Object.keys(STRATEGIES).map(s=>brief(simulate(input.slice(0,from),s)));
      // Cash gewinnt auch bei Gleichstand. Keine Wahl aus Ergebnissen der folgenden Testkerzen.
      let selection={strategy:'cash',net:0};for(const r of training)if(r.net>selection.net)selection={strategy:r.strategy,net:r.net};
      const testRows=input.slice(from-22,end),checks=[];
      for(const strategy of Object.keys(STRATEGIES)){
        const base=brief(simulate(testRows,strategy)),stress=brief(simulate(testRows,strategy,COMPARISON.slippage+QUALITY.extraSlippagePerSide));
        finite(base.net,base.fees,stress.net,stress.fees,base.grossWins,base.grossLosses);
        checks.push({strategy,base,stress});
      }
      const chosen=checks.find(c=>c.strategy===selection.strategy);
      folds.push({fold:fold+1,symbol,trainFrom:Number(input[0][0]),trainTo:Number(input[from-1][6]),testFrom:Number(input[from][0]),testTo:Number(input[end-1][6]),
        training,selected:selection.strategy,trainingNet:selection.net,testNet:chosen?.base.net??0,stressNet:chosen?.stress.net??0,testCount:chosen?.base.count??0,checks});
    }
  }
  for(const symbol of SYMBOLS)for(const strategy of Object.keys(STRATEGIES)){
    const selected=folds.filter(f=>f.symbol===symbol).map(f=>f.checks.find(r=>r.strategy===strategy));
    const sum=key=>selected.reduce((s,r)=>s+r.base[key],0),net=sum('net'),count=sum('count'),fees=sum('fees'),grossWins=sum('grossWins'),grossLosses=sum('grossLosses');
    const stressNet=selected.reduce((s,r)=>s+r.stress.net,0),stressCount=selected.reduce((s,r)=>s+r.stress.count,0),drawdownAtCloses=Math.max(...selected.map(r=>r.base.drawdownAtCloses));
    finite(net,count,fees,grossWins,grossLosses,stressNet,stressCount,drawdownAtCloses);
    const checks={positiveNet:net>0,positiveStress:stressNet>0,allTestWindowsPositive:selected.every(r=>r.base.net>0),enoughTrades:count>=QUALITY.minTestTrades,enoughMinutes:length>=QUALITY.minMinutes};
    results.push({symbol,strategy,name:STRATEGIES[strategy],count,net,fees,stressNet,stressCount,meanNet:count?net/count:null,profitFactor:grossLosses&&Number.isFinite(grossWins/grossLosses)?grossWins/grossLosses:null,drawdownAtCloses,checks,
      status:Object.values(checks).every(Boolean)?'unabhaengig-weiterpruefen':'voraussetzungen-fehlen'});
  }
  return {format:'aban-strategie-pruefstand',version:1,createdAt:now,paperOnly:true,policy:QUALITY,assumptions:{...COMPARISON,stressSlippage:COMPARISON.slippage+QUALITY.extraSlippagePerSide},
    from:Number(rows[0][0]),to:Number(rows.at(-1)[6]),minutesPerMarket:length,testMinutesPerMarket:length-initial,
    baseline:{strategy:'cash',net:0,fees:0},independentForwardConfirmed:false,
    limitations:['Zeitlich getrennte Nachspielung; keine unabhängige neue Vorwärtsbestätigung.','Jedes Testfenster beginnt ohne Position mit 10.000 Papier-USDT; Risikozähler werden zurückgesetzt.',
      '22 Vorgängerkerzen wärmen das Testfenster auf; Signale führen frühestens an der nächsten Eröffnung aus.','Kostenstress wird vollständig neu simuliert; Trade-Anzahl und Ausstiege können sich ändern.',
      'Drawdown ist das größte Kerzenschluss-Ergebnis eines einzelnen Testfensters.','Spotdaten mit synthetischen Shorts; Funding, Leihkosten, Teilfüllungen und heutige Nachrichten sind nicht eingerechnet.',
      'Mindestdauer und Trade-Zahl sind Forschungsannahmen, kein statistischer Beweis. Keine automatische Auswahl für reale Aufträge.'],
    folds,results};
}

// Kostenempfindlichkeit aufgezeichneter Abschlüsse; feste Ein-/Ausstiege, keine erneute Signalsimulation.
export function tradeQuality(trades) {
  if(!Array.isArray(trades)||trades.length>100)throw Error('Höchstens 100 aufgezeichnete Abschlüsse nötig.');
  let net=0,positive=0,negative=0,stressNet=0,stressCount=0;
  for(const t of trades){
    if(!t||!Number.isFinite(t.net))throw Error('Ungültiges Netto im Qualitätsfenster.');
    net+=t.net;if(t.net>0)positive+=t.net;else negative-=t.net;
    const a=t.amount,entry=t.entry,exit=t.exit,side=t.side,slip=QUALITY.extraSlippagePerSide;
    if(![a,entry,exit].every(v=>Number.isFinite(v)&&v>0)||!['long','short'].includes(side))continue;
    const nominal=(exit-entry)*(a/entry)*(side==='long'?1:-1)-(a+exit*(a/entry))*COMPARISON.fee;
    if(!Number.isFinite(nominal)||Math.abs(nominal-t.net)>Math.max(1,Math.abs(nominal),Math.abs(t.net))*1e-8)continue;
    const e=entry*(side==='long'?1+slip:1-slip),x=exit*(side==='long'?1-slip:1+slip),qty=a/e;
    const stressed=(x-e)*qty*(side==='long'?1:-1)-(a+x*qty)*COMPARISON.fee;
    if(!Number.isFinite(stressed))continue;stressNet+=stressed;stressCount++;
  }
  finite(net,positive,negative,stressNet);
  return {count:trades.length,net,meanNet:trades.length?net/trades.length:null,profitFactor:negative&&Number.isFinite(positive/negative)?positive/negative:null,
    stressNet:stressCount===trades.length&&trades.length?stressNet:null,stressCount,scope:'latest-100-closed',stressMode:'fixed-entry-exit-sensitivity'};
}
