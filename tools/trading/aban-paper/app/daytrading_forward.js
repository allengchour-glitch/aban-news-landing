import {scalpRadar,scalpingPolicy} from './daytrading_scalping.js';
import {start, open, close, protect, pnl, signal, entryGate, bookCapacity, STRATEGIES, FEE, POLICY, plan as tradePlan} from './daytrading_kern.js';
import {validateAccount} from './daytrading_state.js';
import {liveQuote} from './daytrading_live.js';

// Getrennte Vorwärts-Papierkonten. Keine Optimierung, kein Broker, kein Nachholen.
export const ENTRY_PRIORITY='fewest-closed-trades-per-market-v1';
export const ENTRY_BOOK_LIQUIDITY='best-price-shared-per-side-v1';
export const PAPER_SYMBOLS=Object.freeze(['BTCUSDT','ETHUSDT','SOLUSDT','BNBUSDT','XRPUSDT','DOGEUSDT']);
export const TRADE_SYMBOLS=Object.freeze(["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "XRPUSDT", "DOGEUSDT", "ADAUSDT", "AVAXUSDT", "LINKUSDT", "DOTUSDT", "LTCUSDT", "BCHUSDT", "TRXUSDT", "XLMUSDT", "NEARUSDT", "UNIUSDT", "ATOMUSDT", "AAVEUSDT", "SHIBUSDT", "SUIUSDT"]);
export const SYMBOLS = Object.freeze(['BTCUSDT', 'ETHUSDT']);
// SETZUNG: gemeinsame Papier-Grenzen, kein garantierter maximaler Verlust bei Kurslücken.
export const PARALLEL = Object.freeze({maxPositions:8,maxAmount:800,maxStopRisk:12});
export function parallelState(arena,maxPositions=PARALLEL.maxPositions,entryAmount=100) {
  validateArena(arena);
  if (!Number.isInteger(maxPositions)||maxPositions<1||maxPositions>8) throw Error('Parallelgrenze muss zwischen 1 und 8 liegen.');
  if(!Number.isFinite(entryAmount)||entryAmount<=0)throw Error('Ungültiger Einsatz für Parallelübersicht.');
  const positions=arena.books.filter(b=>b.account.position).map(b=>b.account.position);
  let amount=0,stopRisk=0;
  for(const p of positions){amount+=p.amount;const result=(p.stop-p.entry)*p.quantity*(p.side==='long'?1:-1)-(p.amount+p.stop*p.quantity)*FEE;stopRisk+=Math.max(0,-result);}
  finite(amount,stopRisk);
  return {maxPositions,openPositions:positions.length,freeSlots:Math.max(0,maxPositions-positions.length),entryAmount,freeEntrySlots:Math.min(Math.max(0,maxPositions-positions.length),Math.max(0,Math.floor((PARALLEL.maxAmount-amount)/entryAmount))),amount,stopRisk,maxAmount:PARALLEL.maxAmount,maxStopRisk:PARALLEL.maxStopRisk};
}
export const RULES = Object.freeze({amount: 100, stop: 1, target: 2, maxMinutes: 15});
const WALLET_INITIAL_CAPITAL = 1000;
const BOOK_INITIAL_CAPITAL = start().cash;
const object = x => x !== null && typeof x === 'object' && !Array.isArray(x);
const validTime = x => Number.isFinite(x) && x >= 0 && Number.isFinite(new Date(x).getTime());
const count = x => Number.isSafeInteger(x) && x >= 0;
const priceText = x => x.toLocaleString('de-DE', {maximumFractionDigits: 6});
function clock(now) { if (!validTime(now)) throw Error('Ungültiger Beobachtungszeitpunkt.'); }
function symbolOK(symbol) { if (!TRADE_SYMBOLS.includes(symbol)) throw Error('Unbekannter Beobachtungsmarkt.'); }
function finite(...values) { if (!values.every(Number.isFinite)) throw Error('Beobachtungsrechnung nicht darstellbar.'); }

export function createArena(now = Date.now(),symbols=SYMBOLS) {
  clock(now);
  if(!Array.isArray(symbols)||!symbols.length||new Set(symbols).size!==symbols.length||symbols.some(s=>!TRADE_SYMBOLS.includes(s)))throw Error('Ungültige Papiermärkte.');
  return {version: 1, startedAt: null, running: false,
    books: symbols.flatMap(symbol => Object.keys(STRATEGIES).map(strategy => ({symbol, strategy,
      account: start(), seen: null, pendingClose: false,
      totals: {count: 0, wins: 0, fees: 0, peak: 10000, drawdown: 0, manualExits: 0}, lastDecision: 'Noch nicht gestartet'}))),
    events: [], sequence: 0, samples: []};
}

export function validateArena(arena) {
  if (!object(arena) || arena.version !== 1 || typeof arena.running !== 'boolean' ||
      (arena.startedAt !== null && !validTime(arena.startedAt)) ||
      (arena.running && arena.startedAt === null) || !Array.isArray(arena.books) || (arena.books.length<8||arena.books.length>80||arena.books.length%4!==0) ||
      !Array.isArray(arena.events) || arena.events.length > 250 || !count(arena.sequence))
    throw Error('Ungültige Vorwärtsbeobachtung.');
  if (arena.samples !== undefined) {
    if (!Array.isArray(arena.samples) || arena.samples.length > 720) throw Error('Ungültiger Nettoverlauf.');
    let previousTime = -1;
    for (const point of arena.samples) {
      if (!object(point) || !validTime(point.time) || point.time <= previousTime || arena.startedAt === null ||
          point.time < arena.startedAt || (point.net !== null && !Number.isFinite(point.net))) throw Error('Ungültiger Verlaufspunkt.');
      previousTime = point.time;
    }
  }
  const keys = new Set();
  for (const book of arena.books) {
    if (!object(book) || !TRADE_SYMBOLS.includes(book.symbol) || !Object.hasOwn(STRATEGIES, book.strategy) ||
        (book.seen !== null && !validTime(book.seen)) || typeof book.pendingClose !== 'boolean' ||
        typeof book.lastDecision !== 'string' || !object(book.totals)) throw Error('Ungültiges Beobachtungsbuch.');
    const key = book.symbol + ':' + book.strategy;
    if (keys.has(key)) throw Error('Doppeltes Beobachtungsbuch.');
    keys.add(key);
    validateAccount(book.account);
    if ((book.pendingClose && (!book.account.position || arena.running)) ||
        (book.account.position && (book.account.position.symbol !== book.symbol || book.account.position.strategy !== book.strategy)) ||
        book.account.trades.some(t => t.symbol !== book.symbol || (t.strategy !== undefined && t.strategy !== book.strategy)))
      throw Error('Positionszuordnung im Beobachtungsbuch ungültig.');
    const t = book.totals;
    if ((t.manualExits !== undefined && (!count(t.manualExits) || t.manualExits > t.count)) || !count(t.count) || !count(t.wins) || t.wins > t.count || t.count < book.account.trades.length ||
        !Number.isFinite(t.fees) || t.fees < 0 || !Number.isFinite(t.peak) || t.peak < 10000 ||
        !Number.isFinite(t.drawdown) || t.drawdown < 0) throw Error('Ungültige Beobachtungsstatistik.');
  }
  const markets=new Set(arena.books.map(b=>b.symbol));
  if(markets.size*Object.keys(STRATEGIES).length!==arena.books.length||SYMBOLS.some(s=>!markets.has(s)))throw Error('Papiermärkte unvollständig.');
  if (Object.hasOwn(arena, 'paperWallet')) {
    const wallet = arena.paperWallet;
    if (!object(wallet) || wallet.initialCapital !== WALLET_INITIAL_CAPITAL ||
        (wallet.activatedAt === null ? wallet.baselineClosedNet !== null :
          !validTime(wallet.activatedAt) || !Number.isFinite(wallet.baselineClosedNet))) {
      throw Error('Gemeinsames Papierkapital ungültig.');
    }
  }
  let previous = arena.sequence + 1;
  for (const e of arena.events) {
    if (!object(e) || !Number.isSafeInteger(e.seq) || e.seq < 1 || e.seq >= previous || e.seq > arena.sequence ||
        !validTime(e.time) || typeof e.type !== 'string' || !e.type || typeof e.message !== 'string' ||
        (e.symbol !== undefined && !TRADE_SYMBOLS.includes(e.symbol)) ||
        (e.strategy !== undefined && !Object.hasOwn(STRATEGIES, e.strategy))) throw Error('Ungültiges Beobachtungsjournal.');
    previous = e.seq;
  }
  return arena;
}

function event(arena, type, message, now, book) {
  if (!Number.isSafeInteger(arena.sequence + 1)) throw Error('Beobachtungsjournal ist voll.');
  arena.sequence++;
  arena.events.unshift({seq: arena.sequence, time: now, ...(book ? {symbol: book.symbol, strategy: book.strategy} : {}), type, message});
  arena.events.length = Math.min(arena.events.length, 250);
}
function finish(original, next) {
  validateArena(next);
  return JSON.stringify(original) === JSON.stringify(next) ? original : next;
}

function cashChange(arena) {
  return arena.books.reduce((net, book) => net + (book.account.cash - BOOK_INITIAL_CAPITAL), 0);
}

function walletState(arena) {
  const wallet = arena.paperWallet;
  if (!wallet) return null;
  const {initialCapital, activatedAt, baselineClosedNet} = wallet;
  const committed = arena.books.reduce((amount, book) => amount + (book.account.position?.amount ?? 0), 0);
  finite(committed);
  if (activatedAt === null) {
    return {state: 'waiting', initialCapital, activatedAt, balance: null, committed, available: null, realizedNet: null};
  }
  // Die Analysebücher ziehen beim Einstieg nur die Gebühr ab. Den Einsatz zusätzlich binden.
  const cashNet = cashChange(arena) - baselineClosedNet;
  const realizedNet = cashNet + committed * FEE;
  const balance = initialCapital + realizedNet;
  const available = initialCapital + cashNet - committed;
  finite(realizedNet, balance, available);
  return {state: 'active', initialCapital, activatedAt, balance, committed, available, realizedNet};
}

export function paperWalletState(arena) {
  validateArena(arena);
  return walletState(arena);
}

function dailyRisk(arena, now, openStopRisk) {
  const wallet = arena.paperWallet;
  if (!wallet || wallet.activatedAt === null) return null;
  const day = new Date(now).toISOString().slice(0, 10);
  const limit = wallet.initialCapital * POLICY.dailyLoss;
  // Das Risiko zählt alle Verlustabschlüsse des UTC-Tags, auch vor der Kontoaktivierung.
  // Die gespeicherten Buchzähler enthalten auch Abschlüsse außerhalb der gekürzten Verlaufslisten.
  const realizedLosses = arena.books.reduce((sum, {account}) =>
    sum + (account.risk?.day === day ? account.risk.losses : 0), 0);
  finite(realizedLosses);
  const available = Math.max(0, limit - realizedLosses - openStopRisk);
  return {day, limit, realizedLosses, openStopRisk, available};
}

export function paperDailyRisk(arena, now = Date.now()) {
  clock(now);
  return dailyRisk(arena, now, parallelState(arena).stopRisk);
}

function completeWalletActivation(arena, now) {
  const wallet = arena.paperWallet;
  if (!wallet || wallet.activatedAt !== null || arena.books.some(book => book.account.position)) return;
  const baselineClosedNet = cashChange(arena);
  finite(baselineClosedNet);
  wallet.activatedAt = now;
  wallet.baselineClosedNet = baselineClosedNet;
  event(arena, 'wallet-activated', 'Gemeinsames Startkapital von 1.000 Papier-USDT aktiviert.', now);
}

export function activatePaperWallet(arena, now = Date.now()) {
  validateArena(arena); clock(now);
  if (arena.paperWallet && (arena.paperWallet.activatedAt !== null || arena.books.some(book => book.account.position))) return arena;
  const next = structuredClone(arena);
  next.paperWallet ??= {initialCapital: WALLET_INITIAL_CAPITAL, activatedAt: null, baselineClosedNet: null};
  completeWalletActivation(next, now);
  return finish(arena, next);
}

function baseline(rows, now) {
  const result = signal(rows, now);
  if (result.candle === null) throw Error('Vorwärtsstart benötigt mindestens 22 aktuelle abgeschlossene Kerzen.');
  return result.candle;
}

export function armArena(arena, markets, now = Date.now()) {
  validateArena(arena); clock(now);
  if (arena.books.some(b => b.pendingClose)) throw Error('Vorgemerkte Papier-Schließungen zuerst ausführen lassen.');
  const seen = {};
  for (const symbol of new Set(arena.books.map(b=>b.symbol))) {
    liveQuote(markets?.[symbol]?.quote, now);
    seen[symbol] = baseline(markets[symbol].rows, now);
  }
  if (arena.running) return arena;
  if (arena.startedAt !== null && now < arena.startedAt) throw Error('Beobachtungsuhr läuft rückwärts.');
  const next = structuredClone(arena);
  next.running = true; next.startedAt ??= now;
  for (const book of next.books) {
    book.seen = Math.max(book.seen ?? 0, seen[book.symbol]);
    book.lastDecision = 'Gestartet · wartet auf eine neue abgeschlossene Kerze.';
  }
  event(next, 'start', 'Papierbücher beobachten ab jetzt; vergangene Signale werden nicht nachgeholt.', now);
  return finish(arena, next);
}

export function pauseArena(arena, reason, now = Date.now()) {
  validateArena(arena); clock(now);
  if (typeof reason !== 'string' || !reason.trim()) throw Error('Pausengrund fehlt.');
  if (!arena.running) return arena;
  const next = structuredClone(arena); next.running = false;
  for (const book of next.books) book.lastDecision = 'Pausiert · ' + reason;
  event(next, 'pause', reason, now);
  return finish(arena, next);
}

export function stopArena(arena, now = Date.now()) {
  validateArena(arena); clock(now);
  const next = structuredClone(arena); next.running = false;
  for (const book of next.books) {
    book.pendingClose = !!book.account.position;
    book.lastDecision = book.pendingClose ? 'Stopp · Schließung beim nächsten frischen Kurs vorgemerkt.' : 'Gestoppt · keine offene Position.';
  }
  event(next, 'stop', 'Vorwärtsbeobachtung gestoppt; offene Papierpositionen schließen mit frischem Kurs.', now);
  return finish(arena, next);
}

function mark(book, q) {
  const equity = book.account.cash + pnl(book.account, q);
  finite(equity);
  const peak = Math.max(book.totals.peak, equity), drawdown = Math.max(book.totals.drawdown, (peak - equity) / peak);
  finite(peak, drawdown);
  book.totals.peak = peak; book.totals.drawdown = drawdown;
}
function applyAccount(arena, book, account, q, now) {
  if (book.account.position && !account.position) {
    const t = account.trades[0];
    book.totals.count++; book.totals.wins += t.net > 0 ? 1 : 0; book.totals.fees += t.fees;
    finite(book.totals.fees);
    book.pendingClose = false;
    book.lastDecision = 'Geschlossen · ' + t.reason + ' · Netto ' + t.net.toFixed(4) + ' USDT · Gebühren ' + t.fees.toFixed(4) + ' USDT';
    event(arena, 'exit', book.lastDecision, now, book);
    const liquidity = bookCapacity(q, t.side === 'long' ? 'sell' : 'buy', t.exit * t.quantity);
    if (liquidity) arena.events[0].bookLiquidity = liquidity;
  }
  book.account = account;
}

export function tickArenaQuote(arena, symbol, q, now = Date.now()) {
  validateArena(arena); symbolOK(symbol); clock(now); liveQuote(q, now);
  const next = structuredClone(arena);
  for (const book of next.books.filter(b => b.symbol === symbol)) {
    const position = book.account.position;
    if (position && now < position.time) throw Error('Positionsüberwachung liegt vor dem Einstieg. Systemuhr prüfen.');
    // Eine verspätete Antwort von vor dem Einstieg darf weder schließen noch den Stop/Buchwert verändern.
    // Andere, schon vorher offene Bücher desselben Markts bleiben mit dieser Quote geschützt.
    if (position && (q.bookRequestedAt < position.time || q.time < position.time)) continue;
    if (book.account.position) {
      const account = book.pendingClose ? close(book.account, q, 'Beobachtung gestoppt', now) : protect(book.account, q, now);
      applyAccount(next, book, account, q, now);
    }
    mark(book, q);
  }
  completeWalletActivation(next, now);
  return finish(arena, next);
}

export function tickArenaBars(arena, symbol, rows, q, now = Date.now(), profile = 'standard', maxPositions = 8, requireEntryLiquidity = false) {
  parallelState(arena,maxPositions);
  if (!['standard','scalping-v1','scalping-aggressiv-v1','scalping-risiko-v1'].includes(profile)) throw Error('Unbekanntes Ausführungsprofil.');
  validateArena(arena); symbolOK(symbol); clock(now); liveQuote(q, now);
  // Alle Regeln erst rechnen/validieren; bei einem Fehler bleibt das Original unverändert.
  const decisions = Object.fromEntries(Object.keys(STRATEGIES).map(strategy => [strategy, signal(rows, now, strategy)]));
  if (!arena.running) return arena;
  const policy = profile==='standard' ? null : scalpingPolicy(profile);
  const radar = policy ? scalpRadar(rows,q,now,true,profile) : null;
  const next = structuredClone(arena);
  completeWalletActivation(next, now);
  // Der letzte Start steht am Anfang des Journals. Nach dessen Kürzung liegt seen ohnehin später.
  const activeSince = next.events.find(e => e.type === 'start')?.time ?? next.startedAt;
  const strategies=Object.keys(STRATEGIES);
  const candidates=next.books.filter(b=>b.symbol===symbol).sort((a,b)=>
    a.totals.count-b.totals.count || strategies.indexOf(a.strategy)-strategies.indexOf(b.strategy));
  // Alle neuen Einstiege dieses Markts teilen die sichtbare Menge ihrer Buchseite.
  const usedQuantity = {buy: 0, sell: 0};
  for (const book of candidates) {
    const decision = decisions[book.strategy];
    if (decision.candle === null || decision.candle <= (book.seen ?? -1)) continue;
    // Ein noch frischer, aber vor Kerzenschluss abgerufener Kurs ist kein kausaler Ausführungskurs.
    // seen bleibt offen, damit derselbe neue Signalstand mit einer späteren Quote handelbar bleibt.
    if (q.bookRequestedAt <= decision.candle) {
      book.lastDecision = 'Neue Kerze · warte auf einen danach abgerufenen Kurs.';
      continue;
    }
    book.seen = decision.candle;
    if (decision.candle <= activeSince) {book.lastDecision = 'Vor dem Start abgeschlossene Kerze übersprungen.'; continue;}
    if (book.account.position) {book.lastDecision = 'Position offen · kein zusätzlicher Einstieg.'; continue;}
    const gate = entryGate(book.account, now);
    if (gate) {book.lastDecision = gate; continue;}
    if (!decision.side) {book.lastDecision = 'Neue Kerze · kein Einstiegssignal.'; continue;}
    const candidate = radar?.candidates.find(c=>c.strategy===book.strategy);
    if (radar && candidate?.status !== 'research-only') {
      book.lastDecision = 'Scalping gesperrt · ' + (radar.status === 'unknown' ? radar.reason : candidate?.checks.filter(g=>!g.passed).map(g=>g.label).join(' · ') || 'Kein geprüftes Setup.');
      event(next,'filter',book.lastDecision,now,book);
      next.events[0].profile = profile;
      next.events[0].filterDetails = {candleTime:radar.candleTime ?? decision.candle,quoteTime:radar.quoteTime ?? q.bookRequestedAt,
        checks:candidate?.checks || [],metrics:radar.metrics,reason:radar.reason ?? null};
      continue;
    }
    const rules = candidate ? {amount:policy.amount,stop:candidate.plan.stopPct,target:candidate.plan.targetPct,maxMinutes:policy.maxMinutes} : RULES;
    const parallel = parallelState(next,maxPositions,rules.amount), preview = tradePlan(decision.side,rules.amount,rules.stop,rules.target,q,now);
    const wallet = walletState(next);
    const fundingLimit = wallet?.state === 'waiting' ? 'Gemeinsames Papierkapital wartet auf den Abschluss der bisherigen Positionen.' :
      wallet?.activatedAt > now ? 'Handelszeit liegt vor dem Start des gemeinsamen Papierkapitals.' :
      wallet?.available < rules.amount * (1 + FEE) ? 'Freies Papierkapital reicht für Einsatz und Einstiegsgebühr nicht aus.' : '';
    const limit = parallel.openPositions>=maxPositions ? 'Alle '+maxPositions+' Plätze belegt.' :
      parallel.amount+rules.amount>PARALLEL.maxAmount ? 'Gesamteinsatz würde 800 Papier-USDT überschreiten.' :
      parallel.stopRisk+preview.stopLoss>PARALLEL.maxStopRisk ? 'Modelliertes Stoprisiko würde 12 Papier-USDT überschreiten.' : '';
    if (fundingLimit || limit) {
      book.lastDecision = fundingLimit ? 'Kapitalgrenze · ' + fundingLimit : 'Parallelgrenze · ' + limit;
      event(next, 'limit', book.lastDecision, now, book);
      next.events[0].parallel = parallel;
      if (fundingLimit) next.events[0].paperWallet = wallet;
      continue;
    }
    const side = decision.side === 'long' ? 'buy' : 'sell';
    const liquidity = bookCapacity(q, side, rules.amount);
    const remaining = liquidity ? Math.max(0, liquidity.quantity - usedQuantity[side]) : null;
    if (requireEntryLiquidity && (!liquidity || remaining < rules.amount / liquidity.price)) {
      const label = liquidity ? 'Sichtbare Restmenge am besten Kurs reicht für den Einstieg nicht aus.' :
        'Sichtbare Menge am besten Kurs fehlt für diese Buchseite.';
      book.lastDecision = 'Orderbuchfilter · ' + label;
      event(next, 'filter', book.lastDecision, now, book);
      next.events[0].profile = profile;
      next.events[0].filterDetails = {candleTime: decision.candle, quoteTime: q.bookRequestedAt,
        checks: [{id: 'book-liquidity', passed: false, label}], metrics: radar?.metrics ?? null};
      next.events[0].entryLiquidity = {side, remainingQuantity: remaining, requiredAmount: rules.amount};
      continue;
    }
    const risk = dailyRisk(next, now, parallel.stopRisk);
    const entryRisk = Math.max(preview.stopLoss, preview.immediateCost);
    const projectedLosses = risk ? risk.realizedLosses + risk.openStopRisk + entryRisk : null;
    if (risk && projectedLosses > risk.limit) {
      const label = 'Verlustsumme und modelliertes Risiko würden ' + priceText(risk.limit) +
        ' Papier-USDT im UTC-Tag überschreiten.';
      book.lastDecision = 'Tagesrisikogrenze · ' + label;
      event(next, 'filter', book.lastDecision, now, book);
      next.events[0].profile = profile;
      next.events[0].filterDetails = {candleTime: decision.candle, quoteTime: q.bookRequestedAt,
        checks: [{id: 'paper-daily-risk', passed: false, label}], metrics: radar?.metrics ?? null};
      next.events[0].dailyRisk = {...risk, entryRisk, projectedLosses};
      continue;
    }
    const account = open(book.account, decision.side, rules.amount, rules.stop, rules.target, q, now, {maxMinutes: rules.maxMinutes});
    if (requireEntryLiquidity) usedQuantity[side] += account.position.quantity;
    if (candidate) account.position.scalping = {profile,policy,checks:candidate.checks,plan:candidate.plan,
      candleTime:radar.candleTime,quoteTime:radar.quoteTime,metrics:radar.metrics};
    account.position.symbol = symbol; account.position.strategy = book.strategy;
    book.account = account; book.lastDecision = 'Papier-Einstieg · ' + decision.side.toUpperCase() + ' bei ' + priceText(account.position.entry) + ' · Stop ' + priceText(account.position.stop) + ' · Ziel ' + priceText(account.position.target);
    event(next, 'entry', book.lastDecision, now, book);
    if (liquidity) next.events[0].bookLiquidity = liquidity;
    next.events[0].selection={policy:ENTRY_PRIORITY,scope:symbol,closedTradesBefore:book.totals.count};
    mark(book, q);
  }
  return finish(arena, next);
}

// Ein bewusster Einzel-Ausstieg lässt andere Bücher und die laufende Regel unverändert.
export function closeArenaBook(arena, symbol, strategy, q, now = Date.now()) {
  validateArena(arena); symbolOK(symbol); clock(now); liveQuote(q, now);
  if (!Object.hasOwn(STRATEGIES, strategy)) throw Error('Unbekannte Beobachtungsstrategie.');
  const book = arena.books.find(b => b.symbol === symbol && b.strategy === strategy);
  if (!book.account.position) return arena;
  if (now < book.account.position.time || q.bookRequestedAt < book.account.position.time)
    throw Error('Ausstiegskurs liegt vor dem Einstieg.');
  const next = structuredClone(arena), selected = next.books.find(b => b.symbol === symbol && b.strategy === strategy);
  applyAccount(next, selected, close(selected.account, q, 'Einzeln geschlossen', now), q, now);
  selected.totals.manualExits = (selected.totals.manualExits || 0) + 1;
  mark(selected, q);
  completeWalletActivation(next, now);
  return finish(arena, next);
}

// Unbekannte offene Werte niemals als Null oder als Teilergebnis summieren.
export function arenaSummary(arena, quotes = {}, now = Date.now(), online = true) {
  validateArena(arena); clock(now);
  const summary = {initialCapital: arena.books.length*10000, closedNet: 0, openNet: 0, net: 0, bookedFees: 0,
    closedTrades: 0, wins: 0, manualExits: 0, openPositions: 0, longAmount: 0, shortAmount: 0, unknownPositions: 0};
  const books = arena.books.map(book => {
    const p = book.account.position, entryFee = p ? p.amount * FEE : 0;
    const row = {symbol: book.symbol, strategy: book.strategy, closedNet: book.account.cash - 10000 + entryFee,
      openNet: 0, net: null, bookedFees: book.totals.fees + entryFee, closedTrades: book.totals.count,
      wins: book.totals.wins, manualExits: book.totals.manualExits || 0, position: p ? structuredClone(p) : null, quote: null};
    summary.closedNet += row.closedNet; summary.bookedFees += row.bookedFees;
    summary.closedTrades += row.closedTrades; summary.wins += row.wins; summary.manualExits += row.manualExits;
    if (p) {
      summary.openPositions++; summary[p.side + 'Amount'] += p.amount;
      try {
        if (!online) throw Error('Offline.');
        const q = liveQuote(quotes[book.symbol], now);
        row.openNet = pnl(book.account, q) - entryFee;
        finite(row.openNet, row.closedNet + row.openNet);
        row.quote = {bid: q.bid, ask: q.ask, time: q.time, bookRequestedAt: q.bookRequestedAt};
      } catch {row.openNet = null; summary.unknownPositions++;}
    }
    row.net = row.openNet === null ? null : row.closedNet + row.openNet;
    if (row.openNet !== null) summary.openNet += row.openNet;
    return row;
  });
  finite(...Object.values(summary));
  if (summary.unknownPositions) {summary.openNet = null; summary.net = null;}
  else {summary.net = summary.closedNet + summary.openNet; finite(summary.net);}
  return {summary, books};
}

export function arenaReport(arena, quotes = {}, now = Date.now(), online = true) {
  const result = arenaSummary(arena, quotes, now, online);
  return {format: 'aban-vorwaertstest-bericht', version: 1, exportedAt: now, paperOnly: true,
    model: {rules: {...RULES}, feePerSide: FEE, spread: 'beobachteter Bid/Ask', extraSlippage: 0,
      funding: false, timezone: 'Europe/Zurich'},
    limits: {tradesPerBook: 100, journalEvents: 250, curveSamples: 720, browserMustStayOpen: true, independentAccounts: arena.books.length},
    ...result, arena: structuredClone(arena)};
}

// Pro UTC-Minute der letzte beobachtete Wert; Wechsel zu/von unbekannt bleibt als Lücke erhalten.
export function sampleArena(arena, quotes = {}, now = Date.now(), online = true) {
  validateArena(arena); clock(now);
  if (arena.startedAt === null || now < arena.startedAt) return arena;
  const last = arena.samples?.at(-1);
  if (last && now < last.time) return arena; // Rückwärts laufende Uhr überschreibt keine neueren Beobachtungen.
  let net;
  try {net = arenaSummary(arena, quotes, now, online).summary.net;} catch {net = null;}
  if (last?.net === null && net === null) return arena;
  if (!online && !arena.books.some(b => b.account.position)) return arena;
  if (last?.time === now && last.net === net) return arena;
  const next = structuredClone(arena); next.samples ??= [];
  const sameMinute = last && Math.floor(now / 60000) === Math.floor(last.time / 60000);
  if (last && (last.time === now || (sameMinute && (last.net === null) === (net === null)))) next.samples.pop();
  next.samples.push({time: now, net});
  next.samples = next.samples.slice(-720);
  return finish(arena, next);
}
