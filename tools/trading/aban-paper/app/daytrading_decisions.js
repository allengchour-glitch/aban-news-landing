// Nur Anzeige: keine Order, keine eigene Risiko-/Signalberechnung.
import {STRATEGIES} from './daytrading_kern.js';
import {TRADE_SYMBOLS} from './daytrading_forward.js';
import {moneyTotals} from './daytrading_trade_overview.js';
const fresh=(time,now,max)=>Number.isFinite(time)&&now>=time&&now-time<=max;
const record=value=>value!==null&&typeof value==='object'&&!Array.isArray(value);
const list=value=>Array.isArray(value)?value:[];
const validMarkets=value=>Array.isArray(value)&&value.length>=2&&value.length<=20&&new Set(value).size===value.length&&value.every(s=>typeof s==='string'&&/^[A-Z0-9]{2,16}USDT$/.test(s));
export const marketSymbols=data=>validMarkets(data?.settings?.markets)?data.settings.markets:['BTCUSDT','ETHUSDT'];
export function serviceFresh(data,now=Date.now()){
  return data?.available===true&&record(data.health)&&data.health.state==='recent'&&
    fresh(data.lastTick,now,20000)&&fresh(data.health.lastCheck,now,20000);
}
export function serviceView(data,now=Date.now()){
  const current=serviceFresh(data,now);
  const controls=typeof data?.desiredRunning==='boolean'&&typeof data?.running==='boolean';
  const retry=Number.isFinite(data?.retryUntil)&&data.retryUntil>now?Math.ceil((data.retryUntil-now)/1000):0;
  const issue=typeof data?.error==='string'&&data.error?data.error:data?.incident?.active===true?'Eine aktive Dienststörung ist gemeldet.':'';
  const analysisFresh=current&&controls&&!issue&&!retry&&data?.analysisFresh===true&&record(data.analysis)&&record(data.analysis.reports)&&fresh(data.analysis.createdAt,now,10000);
  const analysisComplete=analysisFresh&&(data?.settings?.markets===undefined||validMarkets(data.settings.markets))&&marketSymbols(data).every(symbol=>{const report=data.analysis.reports[symbol];return record(report)&&report.status==='observed'&&report.profile===(data.profile||'standard')&&Array.isArray(report.candidates);});
  const view=(state,label,detail)=>({state,label,detail,fresh:current,analysisFresh,analysisComplete,retrySeconds:retry});
  const wait=retry?' Anbieter-Wartefrist: noch '+retry+' s. Der Dienst wartet die Frist ab; frische Kurse müssen danach erneut bestätigt werden.':'';
  if(data?.available!==true)return view('offline','Nicht verfügbar','Dienststatus noch nicht bestätigt. Serververbindung prüfen.');
  if(issue)return view('error','Prüfung nötig',issue+wait+' Störungsanzeige und Serverstatus prüfen.');
  if(!current)return view('waiting','Warte auf Bestätigung','Überwachung aktuell nicht bestätigt. Dienststatus und Server prüfen.'+wait);
  if(!controls)return view('waiting','Steuerzustand unbestätigt','Start- oder Pausenzustand fehlt beziehungsweise ist ungültig. Dienststatus erneut prüfen.');
  if(retry)return view('waiting','Anbieterpause',wait.trim()+' Ohne frische Kurse sind Ausstiege nicht bestätigt.');
  if(Number.isSafeInteger(data.pendingClosures)&&data.pendingClosures>0)return view('waiting','Schließung ausstehend',data.pendingClosures+' Papierpositionen warten auf einen frischen Ausstiegskurs.');
  if(!data.desiredRunning)return view('paused','Pausiert','Neue Einstiege sind AUS. Offene Positionen werden weiter überwacht.');
  if(!data.running)return view('waiting','Startet','Start vorgemerkt · warte auf frische Kurse und Kerzen.');
  if(!analysisFresh)return view('waiting','Analyse wird aktualisiert','Papier-Autobot läuft. Analyseergebnis noch nicht aktuell bestätigt.');
  if(!analysisComplete)return view('waiting','Analyse teils unbestätigt','Papier-Autobot läuft. Für mindestens einen konfigurierten Markt fehlt ein bestätigtes Analyseergebnis; Marktstatus unten beachten.');
  return view('running','Aktiv','Papier-Autobot läuft.');
}
export function decisionView(data,now=Date.now()){
  const current=serviceFresh(data,now)&&(data?.settings?.markets===undefined||validMarkets(data.settings.markets));
  const analysis=data?.analysis;
  const recent=current&&data.analysisFresh===true&&fresh(analysis?.createdAt,now,10000);
  const symbols=marketSymbols(data);
  return symbols.flatMap(symbol=>Object.entries(STRATEGIES).map(([strategy,name])=>{
    const matches=list(data?.books).filter(b=>record(b)&&b.symbol===symbol&&b.strategy===strategy);
    const book=matches.length===1?matches[0]:null;
    const row={symbol,strategy,name,state:'unknown',label:'Stand unbestätigt',
      reason:typeof book?.decision==='string'?book.decision:'Keine bestätigte Entscheidung.',
      seen:Number.isFinite(book?.seen)?book.seen:null,trades:Number.isSafeInteger(book?.trades)?book.trades:null};
    const set=(state,label,detail)=>Object.assign(row,{state,label,detail});
    if(!current||!book)return set('unknown','Stand unbestätigt','Dienst- oder Strategiestand fehlt beziehungsweise ist veraltet.');
    if(data.error||data.incident?.active===true)return set('error','Dienststörung','Neue Ausführungen und Überwachung anhand des Dienststatus prüfen.');
    if(typeof data.desiredRunning!=='boolean'||typeof data.running!=='boolean')
      return set('unknown','Steuerzustand unbestätigt','Start- oder Pausenzustand fehlt beziehungsweise ist ungültig. Dienststatus erneut prüfen.');
    if(book.position!=null&&(!record(book.position)||!['long','short'].includes(book.position.side)))
      return set('unknown','Positionsstand unbestätigt','Positionsdaten sind unvollständig oder ungültig.');
    if(book.pendingClose!==undefined&&typeof book.pendingClose!=='boolean')
      return set('unknown','Schließwunsch unbestätigt','Der Schließzustand ist ungültig.');
    if(book.pendingClose)return set('pending','Schließung vorgemerkt','Ein bestätigter Ausstieg benötigt einen frischen Kurs.');
    if(book.position)return set('open','Position offen','Details, Kursalter und Bewertung im Positionsmonitor.');
    if(Number.isFinite(data.retryUntil)&&data.retryUntil>now)return set('pending','Anbieterpause','Wartefrist: noch '+Math.ceil((data.retryUntil-now)/1000)+' s. Danach frische Kurse bestätigen.');
    if(!data.desiredRunning)return set('paused','Einstiege pausiert','Die Daueranalyse kann unabhängig weiterlaufen.');
    if(!data.running)return set('pending','Start vorgemerkt','Der Dienst wartet auf einen bestätigten Startstand.');
    if(data.wallet?.state==='waiting')return set('pending','Papierkonto wartet','Neue Einstiege beginnen nach Abschluss der bisherigen Strategiepositionen.');
    const gates=list(analysis?.books).filter(b=>record(b)&&b.symbol===symbol&&b.strategy===strategy);
    const gate=gates.length===1?gates[0]:null;
    if(!recent||!gate||gate.trades!==book.trades||gate.seen!==book.seen||typeof gate.gate!=='string')
      return set('unknown','Analyse nicht aktuell','Risiko- und Signalstand für dieses Konto noch nicht zusammen bestätigt.');
    if(gate.gate)return set('blocked','Verlustsperre',gate.gate);
    const market=record(analysis.reports)?analysis.reports[symbol]:null;
    const candidates=list(market?.candidates).filter(c=>record(c)&&c.strategy===strategy);
    const candidate=candidates.length===1?candidates[0]:null;
    if(market?.status!=='observed'||market.profile!==(data.profile||'standard')||!candidate)return set('unknown','Marktdaten nicht bestätigt','Kein aktueller, eindeutig zugeordneter Signalkandidat.');
    if(candidate.side===null)return set('waiting','Wartet auf Signal','In der zuletzt analysierten Kerze kein Einstiegssignal.');
    if(!['long','short'].includes(candidate.side))return set('unknown','Signal nicht bestätigt','Richtung nicht eindeutig.');
    if(Number.isFinite(candidate.candle)&&Number.isFinite(book.seen)&&candidate.candle<=book.seen){
      if(row.reason.startsWith('Kapitalgrenze · '))return set('blocked','Papierkapital reicht nicht',row.reason.slice('Kapitalgrenze · '.length));
      const dailyRiskPrefix='Tagesrisikogrenze · ';
      if(candidate.candle===book.seen&&row.reason.startsWith(dailyRiskPrefix))
        return set('blocked','Tagesrisikogrenze',row.reason.slice(dailyRiskPrefix.length));
      const orderBookPrefix='Orderbuchfilter · ';
      if(candidate.candle===book.seen&&row.reason.startsWith(orderBookPrefix)){
        const detail=row.reason.slice(orderBookPrefix.length).trim();
        if(detail)return set('blocked','Orderbuchmenge',detail);
      }
      return set('waiting','Wartet auf nächste Kerze','Dieses Signal wurde bereits verarbeitet. Der letzte Entscheid erklärt den Ausgang; ein neuer Einstieg braucht eine neue abgeschlossene Kerze.');
    }
    if(market.profile!=='standard'&&candidate.status!=='research-only')return set('blocked','Profilfilter',list(candidate.checks).filter(c=>record(c)&&c.passed===false&&typeof c.label==='string').map(c=>c.label).join(' · ')||'Profilbedingungen nicht bestätigt.');
    return set('observed',candidate.side.toUpperCase()+' beobachtet','Signalkandidat, keine Ausführungszusage. Kerzenstand, Plätze und letzter Entscheid bleiben maßgeblich.');
  }));
}

const FILTER_LABELS=Object.freeze({causal:'Kurs nach Kerzenschluss',spread:'Spread',volume:'Minutenvolumen',
  'cost-atr':'Kosten im Verhältnis zur ATR',volatility:'Volatilität',trend:'Trendrichtung',
  'net-rr':'Netto-Chance/Risiko','stress-rr':'Chance/Risiko mit Slippage'});
// Nur vorhandene Radar-Beobachtungen anzeigen; keine neue Signal- oder Handelsfreigabe.
function currentMarketAnalysis(report,q,books,data,analysisTime,now){
  if(analysisTime===null||!q||!record(report)||!record(report.metrics)||
    !['scalping-v1','scalping-aggressiv-v1','scalping-risiko-v1'].includes(data.profile)||
    data.analysis?.profile!==data.profile||data.analysis?.paperOnly!==true||
    report.format!=='aban-scalping-radar'||report.version!==1||report.paperOnly!==true||report.observationOnly!==true||
    report.profile!==data.profile||report.status!=='observed'||report.createdAt!==analysisTime||
    !fresh(report.createdAt,now,10000)||!Number.isSafeInteger(report.candleTime)||report.candleTime<0||
    !fresh(report.candleTime,now,90000)||report.candleTime>=report.createdAt||
    report.quoteTime!==q.bookRequestedAt||q.bookRequestedAt>q.time||q.time>report.createdAt||
    !record(report.input)||!record(report.input.quote)||
    !['bid','ask','time','bookRequestedAt'].every(key=>report.input.quote[key]===q[key]))return null;
  const strategies=Object.keys(STRATEGIES),m=report.metrics;
  if(books.length!==strategies.length||new Set(books.map(b=>b.strategy)).size!==strategies.length||
    books.some(b=>!Object.hasOwn(STRATEGIES,b.strategy))||
    (m.candleTime!==undefined&&m.candleTime!==report.candleTime)||
    (m.quoteTime!==undefined&&m.quoteTime!==report.quoteTime))return null;
  const trend=m.trend??null;
  if(trend!==null&&!['up','down','flat'].includes(trend))return null;
  const metrics={spreadBps:m.spreadBps??null,atrPct:m.atrPct??null,volumeRatio:m.volumeRatio??null};
  if(Object.values(metrics).some(v=>v!==null&&(!Number.isFinite(v)||v<0))||metrics.atrPct===0)return null;
  const spread=(q.ask-q.bid)/(q.bid+(q.ask-q.bid)/2)*10000;
  if(metrics.spreadBps!==null&&(!Number.isFinite(spread)||
    Math.abs(metrics.spreadBps-spread)>Math.max(1,spread)*1e-8))return null;
  if(!Array.isArray(report.candidates)||report.candidates.length!==strategies.length)return null;
  const counts=Object.fromEntries(Object.keys(FILTER_LABELS).map(id=>[id,0])),seen=new Set();
  for(const candidate of report.candidates){
    if(!record(candidate)||!Object.hasOwn(STRATEGIES,candidate.strategy)||seen.has(candidate.strategy)||
      candidate.candle!==report.candleTime||!Array.isArray(candidate.checks)||candidate.checks.length>32||
      !(candidate.side===null&&candidate.status==='no-signal'||
        ['long','short'].includes(candidate.side)&&['blocked','research-only'].includes(candidate.status)))return null;
    seen.add(candidate.strategy);
    const checks=new Map();
    for(const check of candidate.checks){
      if(!record(check)||typeof check.id!=='string'||typeof check.passed!=='boolean'||
        checks.has(check.id)&&checks.get(check.id)!==check.passed)return null;
      checks.set(check.id,check.passed);
    }
    const failed=[...checks.values()].some(passed=>passed===false);
    if(candidate.status==='blocked'&&!failed||candidate.status==='research-only'&&failed)return null;
    if(candidate.status==='blocked')for(const [id,passed] of checks)
      if(passed===false&&Object.hasOwn(counts,id))counts[id]++;
  }
  return {candleTime:report.candleTime,trend,...metrics,
    filters:Object.entries(FILTER_LABELS).filter(([id])=>counts[id]>0).map(([id,label])=>({id,label,count:counts[id]}))
      .sort((a,b)=>b.count-a.count)};
}

// Aktuelle Kurse und gespeicherte Ereignisse bleiben getrennt; keine neuen Signale berechnen.
export function activityView(data,now=Date.now(),decisions=decisionView(data,now)){
  const paper=data?.paperOnly===true, service=serviceView(data,now);
  const configured=validMarkets(data?.settings?.markets)&&data.settings.markets.every(s=>TRADE_SYMBOLS.includes(s));
  const current=paper&&configured&&service.fresh;
  const money=moneyTotals(data,now), sums={closed:money.closed,open:current?money.open:null,count:money.count,positions:current?money.positions:null};
  if(!paper)Object.keys(sums).forEach(key=>{sums[key]=null;});
  const priority=['error','unknown','pending','open','observed','blocked','paused','waiting'];
  const coins=(configured?data.settings.markets:[]).map(symbol=>{
    const rows=decisions.filter(row=>row.symbol===symbol), books=list(data?.books).filter(book=>record(book)&&book.symbol===symbol);
    const primary=priority.map(state=>rows.find(row=>row.state===state)).find(Boolean);
    const complete=current&&rows.length===Object.keys(STRATEGIES).length&&rows.every(row=>!['unknown','error'].includes(row.state));
    const quotes=books.map(book=>book.quote);
    const quoted=current&&books.length===Object.keys(STRATEGIES).length&&quotes.every(q=>record(q)&&Number.isFinite(q.bid)&&q.bid>0&&Number.isFinite(q.ask)&&q.ask>=q.bid&&fresh(q.time,now,10000)&&fresh(q.bookRequestedAt,now,10000))&&quotes.every(q=>['bid','ask','time','bookRequestedAt'].every(key=>q[key]===quotes[0][key]));
    const price=quoted?quotes[0].bid+(quotes[0].ask-quotes[0].bid)/2:null;
    const opens=complete?books.filter(book=>record(book.position)).length:null;
    const candidates=complete?rows.filter(row=>row.state==='observed').length:null;
    const report=record(data?.analysis?.reports)?data.analysis.reports[symbol]:null;
    const analysisTime=paper&&service.analysisFresh&&report?.status==='observed'&&report.profile===(data.profile||'standard')?data.analysis.createdAt:null;
    const analysis=quoted?currentMarketAnalysis(report,quotes[0],books,data,analysisTime,now):null;
    return {symbol,price:Number.isFinite(price)?price:null,quoteTime:quoted?quotes[0].time:null,analysisTime,analysis,
      state:paper?primary?.state||'unknown':'unknown',label:paper?primary?.label||'Stand unbestätigt':'Stand unbestätigt',
      detail:paper&&primary?primary.name+' · '+primary.detail:'Papierdienst noch nicht bestätigt.',opens,candidates};
  });
  const raw=paper?list(data?.events):[], ids=new Map();
  for(const event of raw)if(record(event))ids.set(event.id,(ids.get(event.id)||0)+1);
  let invalidEvents=paper&&!Array.isArray(data?.events)?1:0;
  const kinds={entry:'Einstieg',exit:'Abschluss',filter:'Signal gefiltert',limit:'Einsatzgrenze',fault:'Dienststörung',recovered:'Dienst wiederhergestellt',start:'Start',pause:'Pause',stop:'Stopp','wallet-activated':'Gemeinsames Papierkonto gestartet'};
  const events=[];
  for(const event of raw){
    if(!record(event)||!Number.isSafeInteger(event.id)||event.id<=0||ids.get(event.id)!==1||!Number.isFinite(event.time)||event.time<0||event.time>now||!record(event.data)) {invalidEvents++;continue;}
    if(!Object.hasOwn(kinds,event.type))continue;
    const payload=event.data, tradeEvent=['entry','exit'].includes(event.type);
    const marketEvent=tradeEvent||['filter','limit'].includes(event.type);
    if(marketEvent&&(!TRADE_SYMBOLS.includes(payload.symbol)||!Object.hasOwn(STRATEGIES,payload.strategy))){invalidEvents++;continue;}
    let confirmed=true,net=null,side=null;
    if(tradeEvent){
      const trade=event.type==='exit'?payload.trade:payload.position;
      confirmed=record(trade)&&trade.symbol===payload.symbol&&trade.strategy===payload.strategy&&['long','short'].includes(trade.side)&&['entry','amount','quantity'].every(key=>Number.isFinite(trade[key])&&trade[key]>0)&&Number.isFinite(trade.time)&&trade.time>=0&&trade.time<=event.time;
      if(confirmed){
        side=trade.side;
        const closeEnough=(a,b)=>Number.isFinite(a)&&Number.isFinite(b)&&Math.abs(a-b)<=Math.max(1,Math.abs(a),Math.abs(b))*1e-8;
        confirmed=closeEnough(trade.entry*trade.quantity,trade.amount);
        if(event.type==='exit'){
          confirmed=confirmed&&trade.symbol===payload.symbol&&trade.strategy===payload.strategy&&Number.isFinite(trade.exit)&&trade.exit>0&&Number.isFinite(trade.fees)&&trade.fees>=0&&Number.isFinite(trade.net)&&Number.isFinite(trade.time)&&trade.time>=0&&Number.isFinite(trade.closed)&&trade.closed>=trade.time&&trade.closed<=event.time&&closeEnough((trade.exit-trade.entry)*trade.quantity*(side==='long'?1:-1)-trade.fees,trade.net);
          if(confirmed)net=trade.net;
        }
      }
      if(!confirmed)invalidEvents++;
    }
    events.push({id:event.id,time:event.time,type:event.type,label:kinds[event.type]+(confirmed?'':' · unbestätigt'),
      symbol:marketEvent?payload.symbol:null,strategy:marketEvent?STRATEGIES[payload.strategy]:null,side:confirmed?side:null,net,
      message:typeof payload.message==='string'?payload.message.slice(0,280):'Keine gespeicherte Erläuterung.',confirmed});
  }
  return {service:paper?service:{...service,state:'waiting',label:'Papierdienst unbestätigt',fresh:false},current,coins,sums,
    events:events.sort((a,b)=>b.id-a.id).slice(0,8),invalidEvents,lastTick:paper&&Number.isFinite(data?.lastTick)?data.lastTick:null};
}
