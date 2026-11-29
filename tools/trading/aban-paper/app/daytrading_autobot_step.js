// Zustandsübergänge des Papierdienstes; dieselben festen Regeln wie im Browser.
import fs from 'node:fs';
import {executionSettings} from './daytrading_settings.js';
import {ENTRY_BOOK_LIQUIDITY,SYMBOLS,createArena, validateArena, parallelState, armArena, pauseArena, stopArena,
  tickArenaQuote, tickArenaBars, sampleArena, arenaSummary, activatePaperWallet, paperWalletState, paperDailyRisk} from './daytrading_forward.js';
import {scalpRadar,scalpingPolicy} from './daytrading_scalping.js';
import {liveQuote} from './daytrading_live.js';
import {signal,STRATEGIES,entryGate,POLICY} from './daytrading_kern.js';

const input = JSON.parse(fs.readFileSync(0, 'utf8'));
const {action, now, markets = {}, symbol, profile = 'standard', maxPositions = 8, continuous = false, requireEntryLiquidity = false} = input;
const symbols=input.symbols??SYMBOLS;
let arena = input.arena ?? createArena(now,symbols), analysis;
// Erweiterung nur vor dem Neustart-Pausieren; bestehende Bücher unverändert übernehmen.
validateArena(arena);
if(action==='pause'&&symbols.some(s=>!arena.books.some(b=>b.symbol===s))){
  const fresh=createArena(now,symbols);const keys=new Set(arena.books.map(b=>b.symbol+':'+b.strategy));
  arena={...arena,books:[...arena.books,...fresh.books.filter(b=>!keys.has(b.symbol+':'+b.strategy))]};
}

validateArena(arena);
if (action === 'arm') arena = armArena(arena, markets, now);
else if (action === 'paper-wallet') arena = activatePaperWallet(arena, now);
else if (action === 'pause') arena = pauseArena(arena, 'Einstiege pausiert; offene Positionen werden weiter überwacht.', now);
else if (action === 'stop') arena = stopArena(arena, now);
else if (action === 'quote') arena = tickArenaQuote(arena, symbol, markets[symbol].quote, now);
else if (action === 'bars') arena = tickArenaBars(arena, symbol, markets[symbol].rows, markets[symbol].quote, now, profile, maxPositions, requireEntryLiquidity);
else if (action === 'scan') {
  const reports=Object.fromEntries(symbols.map(name=>{
    const market=markets[name];
    if(profile!=='standard')return[name,scalpRadar(market?.rows||[],market?.quote,now,true,profile)];
    try {
      liveQuote(market?.quote,now);
      const candidates=Object.keys(STRATEGIES).map(strategy=>({strategy,...signal(market?.rows||[],now,strategy)}));
      if(candidates.some(c=>c.candle===null))throw Error('Kerzen fehlen.');
      return[name,{status:'observed',profile,candidates,quoteTime:market.quote.bookRequestedAt}];
    } catch(error){return[name,{status:'unknown',reason:error.message,candidates:[]}];}
  }));
  analysis={createdAt:now,profile,paperOnly:true,reports,books:arena.books.map(b=>({symbol:b.symbol,strategy:b.strategy,trades:b.totals.count,seen:b.seen,gate:entryGate(b.account,now)}))};
}
else if (action === 'validate') {
  for (const market of Object.values(markets)) {
    if (signal(market.rows, now).candle === null) throw Error('Mindestens 22 aktuelle Kerzen fehlen.');
  }
} else if (action !== 'init') throw Error('Unbekannte Dienstaktion.');
const quotes = Object.fromEntries(Object.entries(markets).filter(([, m]) => m.quote).map(([s, m]) => [s, m.quote]));
if(action!=='scan'&&action!=='paper-wallet')arena = sampleArena(arena, quotes, now);
const wallet = paperWalletState(arena);
const dailyRisk = paperDailyRisk(arena, now);
const settings = executionSettings(profile,maxPositions,continuous,symbols);
if(wallet?.state==='active')settings.execution.sharedPaperWalletInitial=wallet.initialCapital;
if(dailyRisk)settings.risk.sharedDailyLossFraction=POLICY.dailyLoss;
if(requireEntryLiquidity)settings.execution.entryBookLiquidity=ENTRY_BOOK_LIQUIDITY;
console.log(JSON.stringify({arena, analysis, settings, wallet, dailyRisk, parallel:parallelState(arena,maxPositions,profile==='standard'?100:scalpingPolicy(profile).amount), ...arenaSummary(arena, quotes, now)}));
