// Bestätigte Parameter aus denselben Konstanten wie die Ausführung, kein behauptetes Profi-/Gewinnpreset.
import {POLICY,FEE,STRATEGIES,start} from './daytrading_kern.js';
import {PARALLEL,RULES,SYMBOLS,TRADE_SYMBOLS,ENTRY_PRIORITY} from './daytrading_forward.js';
import {scalpingPolicy} from './daytrading_scalping.js';
export function executionSettings(profile='standard',maxPositions=8,continuous=false,markets=SYMBOLS) {
  if(!Array.isArray(markets)||(markets.length<2||markets.length>20)||new Set(markets).size!==markets.length||markets.some(s=>!TRADE_SYMBOLS.includes(s))||SYMBOLS.some(s=>!markets.includes(s)))throw Error("Ungültige Papiermärkte.");
  if(!Number.isInteger(maxPositions)||maxPositions<1||maxPositions>PARALLEL.maxPositions||typeof continuous!=='boolean')throw Error('Ungültige Ausführungseinstellungen.');
  const policy=profile==='standard'?null:scalpingPolicy(profile),amount=policy?.amount??RULES.amount;
  return {format:'aban-paper-settings',version:1,profile,paperOnly:true,
    markets:[...markets],independentAccounts:markets.length*Object.keys(STRATEGIES).length,initialPaperCashPerAccount:start().cash,
    amount,continuousAnalysis:continuous,
    exits:policy?{kind:'atr',atrMultiplier:policy.stopAtr,minStopPct:policy.minStopPct,maxStopPct:policy.maxStopPct,
      targetMultiple:policy.grossRewardRisk,maxMinutes:policy.maxMinutes}:{kind:'fixed',stopPct:RULES.stop,targetPct:RULES.target,maxMinutes:RULES.maxMinutes},
    filters:policy?{...policy}:null,
    limits:{maxPositions,maxAmount:PARALLEL.maxAmount,maxStopRisk:PARALLEL.maxStopRisk,
      maxPositionsByAmount:Math.min(maxPositions,Math.floor(PARALLEL.maxAmount/amount))},
    risk:{perEntryAccountFraction:POLICY.tradeRisk,dailyRealizedLossFraction:POLICY.dailyLoss,
      lossesBeforePause:POLICY.lossStreak,cooldownMs:POLICY.cooldownMs,scope:'each-independent-paper-account'},
    costs:{feePerSide:FEE,actualAccountFeeVerified:false,spread:'observed-bid-ask',bookedExtraSlippage:0,
      stressSlippagePerSide:policy?.extraSlippagePerSide??0},
    execution:{entryPriority:ENTRY_PRIORITY,marketScheduling:'rotating-per-observed-minute-v1',signalBars:'closed-1m',entry:'fresh-quote-after-signal',
      automaticExitQuote:'request-and-receipt-at-or-after-entry',pollTargetMs:5000,
      computerAndServerRequired:true,browserRequired:false,privateOrders:false,
      venueFiltersVerified:false,depthAndPartialFillsModeled:false,fundingAndBorrowModeled:false},
    evidence:{independentForwardConfirmed:false,profitabilityConfirmed:false}};
}
