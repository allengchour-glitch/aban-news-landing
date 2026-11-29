import {test} from 'node:test';
import assert from 'node:assert/strict';
import {start, open, close, FEE, STRATEGIES} from './daytrading_kern.js';
import {createArena, validateArena, activatePaperWallet, paperWalletState, paperDailyRisk, armArena, pauseArena, stopArena, tickArenaQuote, tickArenaBars, closeArenaBook, arenaSummary, arenaReport, sampleArena} from './daytrading_forward.js';

const T = 1800000000000;
const q = (price = 100, now = T) => ({bid: price, ask: price + 0.01, time: now, bookRequestedAt: now});
function rows(values, end = T) {return values.map((c, i) => {const t = end - (values.length - i) * 60000; return [t, c, c, c, c, 1, t + 59999];});}
const flat = end => rows(Array(22).fill(100), end);
const markets = now => Object.fromEntries(['BTCUSDT', 'ETHUSDT'].map(symbol => [symbol, {quote: q(100, now), rows: flat(now)}]));
function armed(now = T) {return armArena(createArena(now), markets(now), now);}
function cross(arena = armed(), symbol = 'BTCUSDT', now = T + 60000) {
  return tickArenaBars(arena, symbol, rows([...Array(21).fill(100), 102], now), q(102, now), now);
}
function openBook(arena, symbol = 'BTCUSDT', strategy = 'cross', now = T) {
  const a = structuredClone(arena), book = a.books.find(b => b.symbol === symbol && b.strategy === strategy);
  book.account = open(start(), 'long', 100, 1, 2, q(100, now), now, {maxMinutes: 15});
  book.account.position.symbol = symbol; book.account.position.strategy = strategy;
  return a;
}

test('Acht unabhängige Bücher starten leer und holen vorhandene Signale nicht nach', () => {
  const initial = createArena(T), original = JSON.stringify(initial), a = armed();
  assert.equal(initial.books.length, 8); assert.equal(initial.startedAt, null); assert.equal(a.startedAt, T);
  assert.equal(new Set(a.books.map(b => b.symbol + b.strategy)).size, 8);
  assert.ok(a.books.every(b => !b.account.position && b.seen === T - 1));
  const same = tickArenaBars(a, 'BTCUSDT', flat(T), q(), T);
  assert.equal(same, a); assert.equal(JSON.stringify(initial), original);
  assert.ok(a.books.every(b => b.account !== initial.books[0].account));
});

test('Neue Kreuzung öffnet mehrere passende Regeln nur im gewählten Markt, nie doppelt', () => {
  const a = armed(), b = cross(a);
  assert.deepEqual(b.books.filter(x => x.account.position).map(x => x.strategy), ['cross', 'breakout', 'pullback']);
  assert.ok(b.books.filter(x => x.symbol === 'ETHUSDT').every(x => !x.account.position));
  const again = cross(b);
  assert.equal(again, b);
  assert.ok(a.books.every(x => !x.account.position));
  assert.equal(b.books[0].account.position.amount, 100);
  assert.equal(b.books[0].account.position.maxMinutes, 15);
});

test('Neue Einstiege teilen die beste Preisstufe je Seite und verbrauchen dieselbe Kerze nur einmal', () => {
  const time = T + 60000, base = armed();
  for (const [close, side, quote] of [
    [102, 'buy', {...q(102, time), askQty: 1.97, bidQty: 100}],
    [98, 'sell', {...q(98, time), bidQty: 2.05, askQty: 100}],
  ]) {
    const candles = rows([...Array(21).fill(100), close], time);
    const next = tickArenaBars(base, 'BTCUSDT', candles, quote, time, 'standard', 8, true);
    const opened = next.books.filter(book => book.account.position);
    assert.equal(opened.length, 2);
    assert.ok(opened.reduce((sum, book) => sum + book.account.position.quantity, 0) <= (side === 'buy' ? quote.askQty : quote.bidQty));
    const rejected = next.events.filter(event => event.type === 'filter');
    assert.equal(rejected.length, 1);
    assert.equal(rejected[0].entryLiquidity.side, side);
    assert.ok(rejected[0].entryLiquidity.remainingQuantity > 0);
    assert.equal(rejected[0].filterDetails.checks[0].id, 'book-liquidity');
    assert.equal(tickArenaBars(next, 'BTCUSDT', candles, quote, time, 'standard', 8, true), next);
  }
});

test('Fehlende oder unzureichende Menge sperrt im Dienst die betreffende Seite, ohne Altquellen umzudeuten', () => {
  const time = T + 60000, base = armed();
  const candles = rows([...Array(21).fill(100), 102], time);
  for (const askQty of [undefined, false, 0, 0.01]) {
    const quote = {...q(102, time), bidQty: 100, askQty};
    const blocked = tickArenaBars(base, 'BTCUSDT', candles, quote, time, 'standard', 8, true);
    assert.equal(blocked.books.filter(book => book.account.position).length, 0);
    assert.equal(blocked.events.filter(event => event.type === 'filter').length, 3);
    assert.equal(blocked.events[0].entryLiquidity.remainingQuantity, Number.isFinite(askQty) ? askQty : null);
  }
  assert.equal(cross(base).books.filter(book => book.account.position).length, 3);
});

test('Gemeinsames Startkapital übernimmt keine alten Abschlüsse und wird nicht erneut gesetzt', () => {
  const t = T + 1000;
  const legacy = closeArenaBook(openBook(armed()), 'BTCUSDT', 'cross', q(103, t), t);
  assert.equal(paperWalletState(legacy), null);
  assert.ok(legacy.books[0].account.trades[0].net > 0);
  const active = activatePaperWallet(legacy, t);
  assert.deepEqual(active.books, legacy.books);
  assert.deepEqual(paperWalletState(active), {
    state: 'active', initialCapital: 1000, activatedAt: t, balance: 1000, committed: 0, available: 1000, realizedNet: 0,
  });
  assert.equal(active.events[0].type, 'wallet-activated');
  assert.equal(activatePaperWallet(active, t + 1), active);
  const stored = JSON.parse(JSON.stringify(active));
  assert.deepEqual(paperWalletState(stored), paperWalletState(active));
  assert.throws(() => validateArena({...stored, paperWallet: null}), /Papierkapital/);
});

test('Kapitalstart wartet auf alte Positionen und blockiert in der Wartezeit neue Einstiege', () => {
  const legacy = openBook(armed());
  const pending = activatePaperWallet(legacy, T + 1000);
  assert.equal(paperDailyRisk(pending, T + 1000), null);
  assert.deepEqual(pending.books, legacy.books);
  assert.deepEqual(paperWalletState(pending), {
    state: 'waiting', initialCapital: 1000, activatedAt: null, balance: null, committed: 100, available: null, realizedNet: null,
  });
  assert.equal(activatePaperWallet(pending, T + 2000), pending);

  const waiting = cross(JSON.parse(JSON.stringify(pending)), 'ETHUSDT');
  assert.equal(waiting.books.filter(book => book.account.position).length, 1);
  assert.match(waiting.events[0].message, /Kapitalgrenze.*bisherigen Positionen/);
  const t = T + 61000;
  const active = tickArenaQuote(waiting, 'BTCUSDT', q(95, t), t);
  assert.deepEqual(active.events.slice(0, 2).map(event => event.type), ['wallet-activated', 'exit']);
  assert.ok(active.books[0].account.trades[0].net < 0);
  assert.equal(active.books[0].account.position, null);
  assert.equal(paperWalletState(active).available, 1000);
  assert.equal(paperWalletState(active).realizedNet, 0);
});

test('Gespeicherte Verlustabschlüsse mehrerer Märkte sperren das gemeinsame Risiko bis zum nächsten UTC-Tag', () => {
  const t = Date.UTC(2027, 0, 15, 23, 54);
  const legacy = armed(t);
  assert.equal(paperDailyRisk(legacy, t), null);
  let arena = activatePaperWallet(legacy, t);
  assert.deepEqual(paperDailyRisk(arena, t), {day: '2027-01-15', limit: 20, realizedLosses: 0, openStopRisk: 0, available: 20});
  const losses = [];
  for (const symbol of ['BTCUSDT', 'ETHUSDT']) {
    arena = openBook(arena, symbol, 'cross', t + 1000);
    arena = tickArenaQuote(arena, symbol, q(90.4, t + 2000), t + 2000);
    losses.push(-arena.books.find(book => book.symbol === symbol && book.strategy === 'cross').account.trades[0].net);
  }
  const stored = JSON.parse(JSON.stringify(arena));
  const now = t + 60000;
  const risk = paperDailyRisk(stored, now);
  assert.equal(risk.realizedLosses, losses[0] + losses[1]);
  assert.ok(risk.realizedLosses < risk.limit && risk.available < 1);
  const blocked = cross(stored, 'ETHUSDT', now);
  assert.ok(blocked.books.every(book => !book.account.position));
  assert.equal(blocked.events.filter(event => event.type === 'filter' && event.dailyRisk).length, 3);
  assert.equal(blocked.events[0].filterDetails.checks[0].id, 'paper-daily-risk');
  assert.ok(blocked.events[0].dailyRisk.projectedLosses > risk.limit);
  assert.equal(blocked.events[0].dailyRisk.realizedLosses, risk.realizedLosses);
  assert.equal(cross(blocked, 'ETHUSDT', now), blocked);

  const nextDay = Date.UTC(2027, 0, 16, 0, 1);
  assert.equal(paperDailyRisk(blocked, nextDay).realizedLosses, 0);
  assert.equal(cross(blocked, 'ETHUSDT', nextDay).books.filter(book => book.account.position).length, 3);
});

test('Offenes Stoprisiko bindet Tagesbudget und Ausstiege bleiben auch an der Risikogrenze möglich', () => {
  const exitAt = T + 2000;
  const legacy = closeArenaBook(openBook(armed()), 'BTCUSDT', 'cross', q(82, exitAt), exitAt);
  const active = activatePaperWallet(legacy, exitAt);
  const now = T + 60000;
  const before = paperDailyRisk(active, now);
  assert.equal(before.realizedLosses, -legacy.books[0].account.trades[0].net);
  assert.equal(cross(active, 'BTCUSDT', now).books.filter(book => book.account.position).length, 1);
  const reserved = openBook(active, 'ETHUSDT', 'cross', T+3000);
  const risk = paperDailyRisk(reserved, now);
  assert.ok(risk.openStopRisk > 0 && risk.available < before.available);
  const blocked = cross(reserved, 'BTCUSDT', now);
  assert.equal(blocked.books.filter(book => book.account.position).length, 1);
  assert.equal(blocked.events[0].dailyRisk.openStopRisk, risk.openStopRisk);
  const closed = tickArenaQuote(blocked, 'ETHUSDT', q(103, now + 1000), now + 1000);
  assert.equal(closed.events[0].type, 'exit');
  assert.ok(closed.books.find(book => book.symbol === 'ETHUSDT' && book.strategy === 'cross').account.trades[0].net > 0);
  assert.deepEqual(paperDailyRisk(closed, now + 1000), before);
  assert.equal(cross(closed, 'BTCUSDT', now + 60000).books.filter(book => book.account.position).length, 1);
});

test('Tagesgrenze berücksichtigt auch unmittelbare Kosten, wenn diese über dem modellierten Stoprisiko liegen', () => {
  const exitAt = T + 2000;
  const legacy = closeArenaBook(openBook(armed()), 'BTCUSDT', 'cross', q(81.75, exitAt), exitAt);
  const active = activatePaperWallet(legacy, exitAt);
  const now = T + 60000;
  const candles = rows([...Array(21).fill(100), 102], now);
  const narrow = cross(active);
  const wide = tickArenaBars(active, 'BTCUSDT', candles, {...q(102, now), ask: 104}, now);
  assert.equal(narrow.books.filter(book => book.account.position).length, 1);
  assert.ok(wide.books.every(book => !book.account.position));
  const riskEvents = wide.events.filter(event => event.dailyRisk);
  assert.equal(riskEvents.length, 3);
  assert.ok(riskEvents.every(event => event.dailyRisk.entryRisk > 2));
});

test('Einsatz und Gebühren aller Märkte teilen ein Budget und Abschlüsse geben Kapital frei', () => {
  const funded = activatePaperWallet(armed(), T);
  // Modellierter realisierter Verlust seit Start lässt genau einen neuen Einstieg zu.
  funded.books[0].account.cash -= 799.93;
  const t = T + 60000;
  const shortRows = rows([...Array(21).fill(100), 98], t);
  const btc = tickArenaBars(funded, 'BTCUSDT', shortRows, q(98, t), t, 'standard', 1);
  assert.equal(btc.books[0].account.position.side, 'short');
  const combined = cross(btc, 'ETHUSDT', t);
  assert.ok(combined.books.filter(book => book.symbol === 'ETHUSDT').every(book => book.account.position === null));
  assert.match(combined.events[0].message, /Kapitalgrenze.*Einstiegsgebühr/);
  const beforeClose = paperWalletState(combined);
  assert.equal(beforeClose.committed, 100);
  assert.ok(Math.abs(beforeClose.balance - 200.07) < 1e-8);
  assert.ok(Math.abs(beforeClose.available - 100.02) < 1e-8);
  const closed = closeArenaBook(combined, 'BTCUSDT', 'cross', q(97, t + 1000), t + 1000);
  const afterClose = paperWalletState(closed);
  const trade = closed.books[0].account.trades[0];
  assert.equal(afterClose.committed, 0);
  assert.ok(Math.abs(afterClose.realizedNet - (beforeClose.realizedNet + trade.net)) < 1e-8);
  assert.ok(Math.abs(afterClose.available - (beforeClose.available + 100 * (1 + FEE) + trade.net)) < 1e-8);
  assert.equal(cross(closed, 'ETHUSDT', t + 60000).books.filter(book => book.account.position).length, 2);
});

test('Papierdefizit nach einer Kurslücke bleibt sichtbar und sperrt neue Einstiege', () => {
  const t = T + 60000;
  const arena = activatePaperWallet(armed(), T);
  const shortRows = rows([...Array(21).fill(100), 98], t);
  const opened = tickArenaBars(arena, 'BTCUSDT', shortRows, q(98, t), t, 'standard', 1);
  const closed = tickArenaQuote(opened, 'BTCUSDT', q(1200, t + 1000), t + 1000);
  assert.equal(closed.books[0].account.position, null);
  const wallet = paperWalletState(closed);
  assert.ok(wallet.available < 0);
  assert.equal(wallet.available, wallet.balance);
  const blocked = cross(closed, 'ETHUSDT', t + 60000);
  assert.ok(blocked.books.every(book => book.account.position === null));
  assert.equal(blocked.events[0].paperWallet.available, wallet.available);
  assert.equal(activatePaperWallet(blocked, t + 60001), blocked);
});

test('Einstiegsjournal prüft die beobachtete Menge auf der passenden Buchseite', () => {
  const arena = armed(), now = T + 60000;
  for (const [close, side] of [[102, 'buy'], [98, 'sell']]) {
    const candles = rows([...Array(21).fill(100), close], now), quote = q(close, now);
    const legacy = tickArenaBars(arena, 'BTCUSDT', candles, quote, now);
    const withSize = tickArenaBars(arena, 'BTCUSDT', candles, {...quote, bidQty: 2, askQty: 0}, now);
    assert.deepEqual(withSize.books, legacy.books);
    assert.equal(legacy.events.find(event => event.type === 'entry').bookLiquidity, undefined);
    const entries = withSize.events.filter(event => event.type === 'entry');
    assert.ok(entries.length > 0);
    for (const entry of entries) {
      const price = side === 'buy' ? quote.ask : quote.bid, quantity = side === 'buy' ? 0 : 2;
      assert.deepEqual(entry.bookLiquidity, {side, price, quantity, notional: price * quantity, amount: 100, covered: side === 'sell'});
    }
  }
});

test('Vor Kerzenschluss abgerufene frische Quote verbraucht kein Signal; spätere Quote kann es handeln', () => {
  const a = armed(), now = T + 60000, candles = rows([...Array(21).fill(100), 102], now);
  const early = {...q(102, now), bookRequestedAt: now - 2}; // gültig frisch, aber vor closeTime=now-1
  const waiting = tickArenaBars(a, 'BTCUSDT', candles, early, now);
  assert.ok(waiting.books.every(b => !b.account.position));
  assert.equal(waiting.books[0].seen, a.books[0].seen);
  assert.match(waiting.books[0].lastDecision, /danach abgerufenen/);
  const boundary = tickArenaBars(a, 'BTCUSDT', candles, {...q(102, now), bookRequestedAt: now - 1}, now);
  assert.equal(boundary.books[0].seen, a.books[0].seen);
  const later = tickArenaBars(waiting, 'BTCUSDT', candles, q(102, now + 1), now + 1);
  assert.equal(later.books[0].account.position.side, 'long');
  assert.equal(later.books[0].seen, now - 1);
  assert.ok(a.books.every(b => !b.account.position));
});

test('Bollinger-Rückkehr nutzt eine andere Signalart als den Ausbruch', () => {
  const baseline = rows([...Array(21).fill(100), 90], T);
  const m = markets(T); m.BTCUSDT.rows = baseline;
  let a = armArena(createArena(T), m, T);
  a = tickArenaBars(a, 'BTCUSDT', rows([...Array(20).fill(100), 90, 100], T + 60000), q(100, T + 60000), T + 60000);
  assert.ok(a.books.find(b => b.symbol === 'BTCUSDT' && b.strategy === 'reversion').account.position);
  assert.equal(a.books.find(b => b.symbol === 'BTCUSDT' && b.strategy === 'breakout').account.position, null);
});

test('Start und Wiederaufnahme überspringen auch verspätet gelieferte bereits abgeschlossene Kerzen', () => {
  const now = T + 15000, initial = markets(now); initial.BTCUSDT.rows = initial.ETHUSDT.rows = flat(T - 60000);
  const a = armArena(createArena(now), initial, now);
  const r = rows([...Array(21).fill(100), 102], T); // vor dem Start geschlossen
  const b = tickArenaBars(a, 'BTCUSDT', r, q(102, now), now);
  assert.ok(b.books.every(x => !x.account.position));
  assert.equal(b.books[0].seen, T - 1); assert.match(b.books[0].lastDecision, /Vor dem Start/);
  const paused = pauseArena(a, 'Testpause', now), resumed = armArena(paused, markets(T + 60000), T + 60000);
  assert.equal(resumed.startedAt, now); assert.equal(resumed.books[0].seen, T + 59999);
});

test('Fallende Signale eröffnen synthetische Shorts; Quote-Ticks eröffnen niemals neue Positionen', () => {
  const a = armed(), later = T + 60000;
  assert.equal(tickArenaQuote(a, 'BTCUSDT', q(98, later), later), a);
  const b = tickArenaBars(a, 'BTCUSDT', rows([...Array(21).fill(100), 98], later), q(98, later), later);
  assert.equal(b.books[0].account.position.side, 'short');
  assert.ok(b.books.filter(x => x.symbol === 'ETHUSDT').every(x => !x.account.position));
});

test('Stopp ohne Kurs persistiert Schließwunsch; frischer Kurs schließt ohne Wiedereröffnung', () => {
  const a = openBook(armed()), stopped = stopArena(a, T + 1000);
  assert.equal(stopped.running, false); assert.equal(stopped.books[0].pendingClose, true);
  const saved = JSON.parse(JSON.stringify(stopped));
  assert.equal(validateArena(saved), saved);
  assert.throws(() => armArena(saved, markets(T + 2000), T + 2000), /Schließungen/);
  const closed = tickArenaQuote(saved, 'BTCUSDT', q(101, T + 2000), T + 2000);
  assert.equal(closed.books[0].pendingClose, false); assert.equal(closed.books[0].account.position, null);
  assert.equal(closed.books[0].totals.count, 1); assert.equal(closed.books[0].totals.wins, 1);
  assert.ok(closed.books[0].totals.fees > 0); assert.equal(closed.running, false);
  assert.equal(tickArenaBars(closed, 'BTCUSDT', flat(T + 60000), q(100, T + 60000), T + 60000), closed);
});

test('Pausierte Beobachtung schützt offene Positionen weiter; Pause erzeugt nur einmal Ereignis', () => {
  const a = openBook(armed()), paused = pauseArena(a, 'Offline', T + 1000);
  assert.equal(pauseArena(paused, 'Noch offline', T + 2000), paused);
  const next = tickArenaQuote(paused, 'BTCUSDT', q(95, T + 2000), T + 2000);
  assert.equal(next.books[0].account.position, null);
  assert.equal(next.books[0].account.trades[0].reason, 'Stop');
  assert.equal(next.books[0].totals.count, 1);
  assert.ok(next.books[0].totals.drawdown > 0);
});

function positionAccount(side, now = T + 500, options = {}) {
  const account = open(start(), side, 100, 1, 2, {bid:100,ask:100,time:now,bookRequestedAt:now}, now, options);
  account.position.symbol = 'BTCUSDT'; account.position.strategy = 'cross';
  return account;
}

test('Vor Einstieg angeforderte oder empfangene Quote schließt weder Long noch Short', () => {
  for (const side of ['long', 'short']) {
    const a = armed(); a.books[0].account = positionAccount(side);
    const before = JSON.stringify(a);
    for (const price of [95, 105]) { // Stop und Ziel bleiben bei alten Antworten gleichermaßen unangetastet.
      for (const stamps of [
        {bookRequestedAt:T,time:T+100},
        {bookRequestedAt:T,time:T+900}, // Alte Anfrage, verspätete Antwort nach dem Einstieg.
        {bookRequestedAt:T+900,time:T+100}, // Widersprüchlicher Empfang darf ebenfalls nicht ausführen.
      ]) {
        const result = tickArenaQuote(a, 'BTCUSDT', {bid:price,ask:price,...stamps}, T+1000);
        assert.equal(result, a); assert.equal(JSON.stringify(a), before);
      }
    }
  }
});

test('Vorgemerkter Stopp wartet bei vor Einstieg angeforderter Quote auf einen kausalen Kurs', () => {
  for (const side of ['long', 'short']) {
    const a = armed(); a.books[0].account = positionAccount(side);
    const stopped = stopArena(a, T+800), before = JSON.stringify(stopped);
    const price = side === 'long' ? 95 : 105;
    const waiting = tickArenaQuote(stopped, 'BTCUSDT', {bid:price,ask:price,bookRequestedAt:T,time:T+900}, T+1000);
    assert.equal(waiting, stopped); assert.equal(waiting.books[0].pendingClose, true);
    assert.equal(JSON.stringify(stopped), before);
    const closed = tickArenaQuote(waiting, 'BTCUSDT', {bid:price,ask:price,bookRequestedAt:T+1100,time:T+1200}, T+1200);
    assert.equal(closed.books[0].pendingClose, false); assert.equal(closed.books[0].account.position, null);
    assert.equal(closed.books[0].account.trades[0].reason, 'Beobachtung gestoppt');
    assert.equal(closed.books[0].account.trades[0].exit, price);
    assert.equal(closed.running, false);
  }
});

test('Frische Stop-Kurslücke schließt Long/Short am tatsächlichen Bid/Ask inklusive beider Gebühren', () => {
  for (const side of ['long', 'short']) {
    const a = armed(); a.books[0].account = positionAccount(side);
    const book = a.books[0], price = side === 'long' ? 95 : 105;
    const next = tickArenaQuote(a, 'BTCUSDT', {bid:price,ask:price,bookRequestedAt:T+900,time:T+1000}, T+1000);
    const trade = next.books[0].account.trades[0], fees = (100+price)*.0005;
    assert.equal(trade.reason, 'Stop'); assert.equal(trade.exit, price);
    assert.notEqual(trade.exit, book.account.position.stop);
    assert.ok(Math.abs(trade.fees-fees) < 1e-12);
    assert.ok(Math.abs(trade.net-(-5-fees)) < 1e-12);
    assert.equal(next.books[0].totals.count, 1); assert.equal(next.books[0].totals.wins, 0);
    assert.equal(a.books[0].account.position.entry, 100);
  }
});

test('Quote exakt zum Einstieg bleibt für automatischen und manuellen Ausstieg erlaubt', () => {
  const a = armed(); a.books[0].account = positionAccount('long');
  const equal = {bid:95,ask:95,bookRequestedAt:T+500,time:T+500};
  const automatic = tickArenaQuote(a, 'BTCUSDT', equal, T+1000);
  const manual = closeArenaBook(a, 'BTCUSDT', 'cross', equal, T+1000);
  assert.equal(automatic.books[0].account.position, null); assert.equal(manual.books[0].account.position, null);
  assert.equal(automatic.books[0].account.trades[0].net, manual.books[0].account.trades[0].net);
});

test('Automatische und manuelle Ausstiege protokollieren die Gegenseite und den Ausstiegsgegenwert', () => {
  const now = T+1000;
  for (const positionSide of ['long', 'short']) {
    const arena = armed(); arena.books[0].account = positionAccount(positionSide);
    const quote = {...q(positionSide === 'long' ? 95 : 105, now), bidQty: 0.5, askQty: 1};
    const side = positionSide === 'long' ? 'sell' : 'buy', price = side === 'sell' ? quote.bid : quote.ask;
    const expected = {side, price, quantity: side === 'sell' ? 0.5 : 1, notional: price * (side === 'sell' ? 0.5 : 1), amount: price, covered: side === 'buy'};
    for (const result of [tickArenaQuote(arena, 'BTCUSDT', quote, now), closeArenaBook(arena, 'BTCUSDT', 'cross', quote, now)]) {
      assert.equal(result.events[0].type, 'exit');
      assert.deepEqual(result.events[0].bookLiquidity, expected);
      assert.equal(result.books[0].account.trades[0].exit, price);
    }
  }
});

test('Uhr vor Einstieg bleibt ein Fehler und wird nicht als verspäteter Kurs übergangen', () => {
  const a = armed(); a.books[0].account = positionAccount('long');
  const before = JSON.stringify(a), old = {bid:95,ask:95,bookRequestedAt:T,time:T+100};
  assert.throws(() => tickArenaQuote(a, 'BTCUSDT', old, T+499), /Systemuhr/);
  assert.equal(JSON.stringify(a), before);
});

test('Alte Antwort schützt frühere Position desselben Markts ohne spätere Bücher zu verändern', () => {
  const a = armed(); a.books[0].account = positionAccount('long', T);
  a.books[1].account = positionAccount('long', T+500);
  a.books[1].account.position.strategy = a.books[1].strategy;
  const before = structuredClone(a);
  const result = tickArenaQuote(a, 'BTCUSDT', {bid:95,ask:95,bookRequestedAt:T+250,time:T+900}, T+1000);
  assert.equal(result.books[0].account.position, null); assert.equal(result.books[0].totals.count, 1);
  assert.deepEqual(result.books.slice(1), before.books.slice(1));
  assert.equal(result.events[0].type, 'exit'); assert.equal(result.events[0].strategy, 'cross');
  assert.deepEqual(a, before); assert.equal(result.running, a.running);
});

test('Alte Quote verschiebt weder Trailing-Stop noch Peak, spätere frische Quote funktioniert', () => {
  for (const side of ['long', 'short']) {
    const a = armed(); a.books[0].account = positionAccount(side, T+500, {trailingActivation:.2,trailingGap:.1});
    const price = side === 'long' ? 101.5 : 98.5;
    const waiting = tickArenaQuote(a, 'BTCUSDT', {bid:price,ask:price,bookRequestedAt:T,time:T+900}, T+1000);
    assert.equal(waiting, a); assert.equal(waiting.books[0].account.position.trailingActive, false);
    assert.equal(waiting.books[0].totals.peak, 10000);
    const updated = tickArenaQuote(waiting, 'BTCUSDT', {bid:price,ask:price,bookRequestedAt:T+1100,time:T+1200}, T+1200);
    assert.equal(updated.books[0].account.position.trailingActive, true);
    assert.notEqual(updated.books[0].account.position.stop, a.books[0].account.position.stop);
    assert.ok(updated.books[0].totals.peak > 10000);
  }
});

test('Verlustpause eines Buches sperrt nicht die anderen Regeln', () => {
  let a = armed(); const b = a.books[0];
  b.account.risk = {day: new Date(T).toISOString().slice(0, 10), dayStart: 10000, losses: 2, streak: 0, pauseUntil: T + 600000};
  a = cross(a);
  assert.equal(a.books[0].account.position, null); assert.match(a.books[0].lastDecision, /Verlustpause/);
  assert.ok(a.books.find(b => b.symbol === 'BTCUSDT' && b.strategy === 'breakout').account.position);
});

test('Abschlusszähler bleiben nach 100 Verlaufseinträgen vollständig', () => {
  const a = openBook(armed()), book = a.books[0];
  const trade = close(book.account, q(101), 'Test', T).trades[0];
  book.account.trades = Array.from({length: 100}, () => structuredClone(trade));
  book.totals = {count: 137, wins: 100, fees: 13.7, peak: 10000, drawdown: 0};
  const next = tickArenaQuote(stopArena(a, T), 'BTCUSDT', q(101), T);
  assert.equal(next.books[0].account.trades.length, 100);
  assert.equal(next.books[0].totals.count, 138); assert.equal(next.books[0].totals.wins, 101);
  assert.ok(next.books[0].totals.fees > 13.7);
});

test('Ungültige/alte Quotes und Überläufe ändern kein einziges Buch', () => {
  const a = armed(), book = a.books[0];
  book.account = open(start(), 'long', 1000, 1, 2, q(1), T, {maxMinutes: 15});
  book.account.position.symbol = book.symbol; book.account.position.strategy = book.strategy;
  const raw = JSON.stringify(a);
  assert.throws(() => tickArenaQuote(a, 'BTCUSDT', q(100, T - 10001), T));
  assert.throws(() => tickArenaQuote(a, 'BTCUSDT', q(1e308), T));
  assert.equal(JSON.stringify(a), raw);
});

test('Gleiche Eingaben liefern gleiche Arena und monoton begrenztes Journal', () => {
  const a = armed(); assert.deepEqual(cross(a), cross(structuredClone(a)));
  let b = a;
  for (let i = 0; i < 140; i++) {
    b = pauseArena(b, 'Probe', T + i * 2);
    b = armArena(b, markets(T + i * 2 + 1), T + i * 2 + 1);
  }
  assert.equal(b.events.length, 250);
  assert.ok(b.events.every((e, i) => !i || e.seq < b.events[i - 1].seq));
  assert.equal(validateArena(b), b);
});

test('Beschädigte oder doppelte Bücher werden nicht zurückgesetzt oder akzeptiert', () => {
  const a = armed(), bad = structuredClone(a);
  bad.books[1] = structuredClone(bad.books[0]); assert.throws(() => validateArena(bad));
  const damaged = structuredClone(a); damaged.books[0].totals.count = NaN; assert.throws(() => validateArena(damaged));
  assert.equal(a.books.length, 8);
});


test('Einzelner Ausstieg betrifft nur das gewählte Buch und erhält laufende Beobachtung', () => {
  const a = cross(), before = JSON.stringify(a), now = T + 61000;
  const b = closeArenaBook(a, 'BTCUSDT', 'cross', q(103, now), now);
  assert.equal(b.running, true); assert.equal(b.books[0].account.position, null);
  assert.equal(b.books[0].totals.count, 1); assert.equal(b.books[0].totals.manualExits, 1); assert.ok(b.books[0].totals.fees > 0);
  assert.equal(b.books[0].account.trades[0].reason, 'Einzeln geschlossen');
  assert.deepEqual(b.books.slice(1), a.books.slice(1));
  assert.equal(b.events[0].type, 'exit'); assert.equal(JSON.stringify(a), before);
  assert.equal(closeArenaBook(b, 'BTCUSDT', 'cross', q(103, now), now), b);
  // Derselbe Signalstand eröffnet die bewusst geschlossene Position nicht erneut.
  assert.equal(cross(b).books[0].account.position, null);
});

test('Einzelausstieg mit altem oder vor Einstieg abgerufenem Kurs verändert nichts', () => {
  const a = cross(), before = JSON.stringify(a), now = T + 61000;
  assert.throws(() => closeArenaBook(a, 'BTCUSDT', 'cross', q(103, T), now));
  assert.throws(() => closeArenaBook(a, 'BTCUSDT', 'cross', {...q(103, now), bookRequestedAt: T + 59999}, now), /vor dem Einstieg/);
  assert.throws(() => closeArenaBook(a, 'BTCUSDT', 'fehlt', q(103, now), now));
  assert.equal(JSON.stringify(a), before);
});

test('Gesamtübersicht trennt Long/Short, realisiertes und offenes Netto samt beider Gebühren', () => {
  let a = openBook(armed());
  const b = a.books.find(b => b.symbol === 'ETHUSDT' && b.strategy === 'cross');
  b.account = open(start(), 'short', 100, 1, 2, q(100), T, {maxMinutes:15});
  b.account.position.symbol = b.symbol; b.account.position.strategy = b.strategy;
  const quotes = {BTCUSDT:q(101), ETHUSDT:q(99)}, result = arenaSummary(a, quotes, T);
  const expected = a.books.reduce((sum, b) => sum + b.account.cash - 10000 + (b.account.position ?
    (b.account.position.side === 'long' ? (101 - b.account.position.entry) * b.account.position.quantity - 101 * b.account.position.quantity * .0005 :
      (b.account.position.entry - 99.01) * b.account.position.quantity - 99.01 * b.account.position.quantity * .0005) : 0), 0);
  assert.ok(Math.abs(result.summary.net - expected) < 1e-9);
  assert.equal(result.summary.initialCapital, 80000); assert.equal(result.summary.openPositions, 2);
  assert.equal(result.summary.longAmount, 100); assert.equal(result.summary.shortAmount, 100);
  assert.ok(Math.abs(result.summary.closedNet) < 1e-9); assert.equal(result.summary.bookedFees, .1);
  a = closeArenaBook(a, 'BTCUSDT', 'cross', quotes.BTCUSDT, T);
  const after = arenaSummary(a, quotes, T).summary;
  assert.equal(after.closedTrades, 1); assert.equal(after.wins, 1); assert.equal(after.manualExits, 1);
  assert.ok(Math.abs(after.net - expected) < 1e-9); assert.ok(after.closedNet > 0);
});

test('Ein fehlender oder offline nicht aktueller offener Kurs macht die Gesamtsumme unbekannt', () => {
  const a = cross(), good = {BTCUSDT:q(103, T + 61000)};
  const offline = arenaSummary(a, good, T + 61000, false).summary;
  assert.equal(offline.unknownPositions, 3); assert.equal(offline.net, null); assert.equal(offline.openNet, null);
  assert.equal(offline.longAmount, 300); assert.ok(Math.abs(offline.bookedFees - .15) < 1e-12);
  assert.equal(arenaSummary(a, {}, T + 61000).summary.net, null);
  assert.equal(arenaSummary(a, good, T + 80000).summary.net, null);
  assert.ok(arenaSummary(a, good, T + 61000).summary.net > 0);
  assert.equal(arenaSummary(armed(), {}, T, false).summary.net, 0);
  const mixed = openBook(a, 'ETHUSDT', 'cross', T + 60000);
  const partial = arenaSummary(mixed, good, T + 61000).summary;
  assert.equal(partial.unknownPositions, 1); assert.equal(partial.net, null);
});

test('Bericht ist JSON-sicher, enthält Modell und Grenzen und teilt keine veränderlichen Zustände', () => {
  const a = cross(), before = JSON.stringify(a), now = T + 61000;
  const report = arenaReport(a, {}, now, false), encoded = JSON.stringify(report);
  assert.equal(report.paperOnly, true); assert.equal(report.summary.net, null);
  assert.equal(report.books.length, 8); assert.equal(report.model.feePerSide, .0005);
  assert.equal(report.limits.tradesPerBook, 100); assert.equal(report.limits.journalEvents, 250);
  assert.equal(report.model.rules.maxMinutes, 15); assert.equal(report.exportedAt, now);
  assert.deepEqual(JSON.parse(encoded), report);
  report.arena.books[0].account.cash = 0; report.books[0].position.entry = 0;
  assert.equal(JSON.stringify(a), before);
});


test('Verlauf speichert den letzten Wert je Minute und lässt ältere Beobachtungen unverändert', () => {
  const original = armed(), a = sampleArena(original, {}, T);
  assert.deepEqual(a.samples, [{time:T,net:0}]); assert.deepEqual(original.samples, []);
  const b = sampleArena(a, {}, T + 1000);
  assert.deepEqual(b.samples, [{time:T + 1000,net:0}]);
  const c = sampleArena(b, {}, T + 60000);
  assert.equal(c.samples.length, 2); assert.equal(sampleArena(c, {}, T), c);
  assert.equal(sampleArena(c, {}, T + 60000), c);
  assert.equal(sampleArena(createArena(T), {}, T).samples.length, 0);
});

test('Unbekannte offene Bewertungen bleiben als Lücken auch innerhalb derselben Minute erhalten', () => {
  const now = T + 61000, a = sampleArena(cross(), {BTCUSDT:q(103, now)}, now);
  const b = sampleArena(a, {}, now + 1000, false);
  assert.equal(b.samples.at(-1).net, null); assert.ok(b.samples[0].net > 0);
  assert.equal(sampleArena(b, {}, now + 2000, false), b);
  const c = sampleArena(b, {BTCUSDT:q(103, now + 3000)}, now + 3000);
  assert.equal(c.samples.length, 3); assert.equal(c.samples[1].net, null);
  assert.ok(c.samples[2].net > 0);
});

test('Verlauf ist auf 720 Punkte begrenzt; alte Konten bleiben lesbar und Bericht enthält die Messreihe', () => {
  const a = armed(); delete a.samples; validateArena(a);
  const b = sampleArena(a, {}, T); assert.equal(b.samples.length, 1);
  b.samples = Array.from({length:720}, (_,i) => ({time:T + i * 60000,net:i}));
  const c = sampleArena(b, {}, T + 720 * 60000);
  assert.equal(c.samples.length, 720); assert.equal(c.samples[0].time, T + 60000);
  const report = arenaReport(c, {}, T + 720 * 60000);
  assert.equal(report.limits.curveSamples, 720); assert.deepEqual(report.arena.samples, c.samples);
  const bad = structuredClone(c); bad.samples[1].time = bad.samples[0].time;
  assert.throws(() => validateArena(bad), /Verlauf/);
  bad.samples = [{time:T,net:Infinity}]; assert.throws(() => validateArena(bad), /Verlauf/);
});

test('Nicht summierbare Extremkonten werden im Verlauf unbekannt und blockieren keine Zustandsübernahme', () => {
  const a = armed(); for (const b of a.books) b.account.cash = Number.MAX_VALUE;
  const b = sampleArena(a, {}, T);
  assert.equal(b.samples[0].net, null); assert.equal(a.samples.length, 0);
});

test('Knapper Platz bevorzugt passende Strategie mit weniger Abschlüssen je Markt',()=>{
  const a=armed();a.books.find(b=>b.symbol==='BTCUSDT'&&b.strategy==='cross').totals.count=5;
  const now=T+60000, candles=rows([...Array(21).fill(100),102],now);
  const b=tickArenaBars(a,'BTCUSDT',candles,q(102,now),now,'standard',1);
  assert.equal(b.books.find(b=>b.account.position)?.strategy,'breakout');
  assert.equal(b.books.filter(b=>b.account.position).length,1);
  const entry=b.events.find(e=>e.type==='entry');
  assert.equal(entry.selection.policy,'fewest-closed-trades-per-market-v1');
  assert.equal(entry.selection.scope,'BTCUSDT');assert.equal(entry.selection.closedTradesBefore,0);
  assert.ok(a.books.every(b=>!b.account.position));
});
test('Gleichstand nutzt feste Strategie-Reihenfolge unabhängig von gespeicherter Buchreihenfolge',()=>{
  const a=armed();a.books.reverse();
  const now=T+60000;
  const b=tickArenaBars(a,'BTCUSDT',rows([...Array(21).fill(100),102],now),q(102,now),now,'standard',1);
  assert.equal(b.books.find(b=>b.account.position)?.strategy,'cross');
});

test('Bevorzugte Strategie in Verlustpause verbraucht keinen knappen Platz',()=>{
  const a=armed(), blocked=a.books.find(b=>b.symbol==='BTCUSDT'&&b.strategy==='cross');
  blocked.account.risk={day:new Date(T).toISOString().slice(0,10),dayStart:10000,losses:2,streak:0,pauseUntil:T+600000};
  a.books.find(b=>b.symbol==='BTCUSDT'&&b.strategy==='breakout').totals.count=1;
  const now=T+60000;
  const b=tickArenaBars(a,'BTCUSDT',rows([...Array(21).fill(100),102],now),q(102,now),now,'standard',1);
  assert.equal(b.books.find(b=>b.account.position)?.strategy,'pullback');
  assert.match(b.books.find(b=>b.strategy==='cross'&&b.symbol==='BTCUSDT').lastDecision,/Verlustpause/);
  assert.equal(b.books.filter(b=>b.account.position).length,1);
});
