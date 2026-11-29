import {start, open, close, protect, pnl, signal, STRATEGIES, FEE, entryGate} from './daytrading_kern.js';

// Vor dem ersten Vergleich festgelegte Annahmen, keine Parameteroptimierung.
export const COMPARISON = Object.freeze({amount: 100, stop: 1, target: 2, maxMinutes: 15,
  halfSpread: 0.0001, slippage: 0.0001, fee: FEE});

export function validateBars(rows) {
  if (!Array.isArray(rows) || rows.length < 23) throw Error('Mindestens 23 abgeschlossene Minutenkerzen nötig.');
  for (let i = 0; i < rows.length; i++) {
    const r = rows[i], [t, o, h, l, c] = r.map(Number);
    if (![t, o, h, l, c, Number(r[6])].every(Number.isFinite) || !Number.isInteger(t) || t % 60000 ||
        Math.min(o, h, l, c) <= 0 || h < Math.max(o, l, c) || l > Math.min(o, c) ||
        Number(r[6]) !== t + 59999 || (i && t !== Number(rows[i - 1][0]) + 60000))
      throw Error('Minutenkerzen müssen gültig, lückenlos und eindeutig aufsteigend sein.');
  }
}

export function simulate(rows, strategy, slippage = COMPARISON.slippage) {
  validateBars(rows);
  if (!Number.isFinite(slippage) || slippage < 0 || slippage > .01) throw Error('Ungültige Slippage-Annahme.');
  if (!Object.hasOwn(STRATEGIES, strategy)) throw Error('Unbekannte Strategie.');
  const adverse = COMPARISON.halfSpread + slippage;
  const bid = mid => mid * (1 - adverse), ask = mid => mid * (1 + adverse);
  const quote = (mid, time) => ({bid: bid(mid), ask: ask(mid), time});
  let state = start(), peak = state.cash, drawdown = 0, signals = 0, blocked = 0;
  const journal = [];
  function update(next) {
    if (state.position && !next.position) journal.push(next.trades[0]);
    state = next;
  }
  for (let i = 22; i < rows.length; i++) {
    const r = rows[i].map(Number), [time, o, h, l, c] = r, hadPosition = !!state.position;
    // Ausschließlich das Ende der Vorgängerkerze ist für den Einstieg bekannt.
    if (hadPosition) update(protect(state, quote(o, time), time));
    if (!hadPosition) {
      const s = signal(rows.slice(i - 22, i), time, strategy);
      if (s.side) {
        signals++;
        if (entryGate(state, time)) blocked++;
        else {
          update(open(state, s.side, COMPARISON.amount, COMPARISON.stop, COMPARISON.target,
            quote(o, time), time, {maxMinutes: COMPARISON.maxMinutes}));
          state.position.strategy = strategy;
          state.position.signalTime = Number(rows[i - 1][6]);
        }
      }
    }
    const p = state.position;
    if (p) {
      const long = p.side === 'long';
      const stopTouched = long ? bid(l) <= p.stop : ask(h) >= p.stop;
      const targetTouched = long ? bid(h) >= p.target : ask(l) <= p.target;
      // Unbekannte Reihenfolge innerhalb einer Kerze: Stop hat Vorrang.
      if (stopTouched) {
        const price = long ? Math.min(bid(o), p.stop) : Math.max(ask(o), p.stop);
        const closed = r[6]; // Nur H/L bekannt: Ausführung erst zum Kerzenende belegen.
        const q = long ? {bid: price, ask: price * (1 + adverse) / (1 - adverse), time: closed} :
          {ask: price, bid: price * (1 - adverse) / (1 + adverse), time: closed};
        update(close(state, q, 'Stop', closed));
      } else if (targetTouched) {
        const price = p.target;
        const closed = r[6];
        const q = long ? {bid: price, ask: price * (1 + adverse) / (1 - adverse), time: closed} :
          {ask: price, bid: price * (1 - adverse) / (1 + adverse), time: closed};
        update(close(state, q, 'Ziel', closed));
      }
    }
    // Drawdown nur an Kerzenschlüssen, inklusive hypothetischer Ausstiegsgebühr.
    const equity = state.cash + pnl(state, quote(c, r[6]));
    peak = Math.max(peak, equity); drawdown = Math.max(drawdown, (peak - equity) / peak);
  }
  const last = rows.at(-1).map(Number);
  if (state.position) update(close(state, quote(last[4], last[6]), 'Vergleichsende', last[6]));
  const positive = journal.filter(t => t.net > 0).reduce((s, t) => s + t.net, 0);
  const negative = journal.filter(t => t.net < 0).reduce((s, t) => s - t.net, 0);
  return {strategy, name: STRATEGIES[strategy] || strategy, count: journal.length,
    net: state.cash - 10000, fees: journal.reduce((s, t) => s + t.fees, 0),
    winRate: journal.length ? journal.filter(t => t.net > 0).length / journal.length : null,
    profitFactor: negative ? positive / negative : null, drawdownAtCloses: drawdown,
    signals, blocked, cash: state.cash, journal};
}

export function compareMarkets(markets, now = Date.now()) {
  const symbols = ['BTCUSDT', 'ETHUSDT'];
  for (const symbol of symbols) {
    validateBars(markets[symbol]);
    if (Number(markets[symbol].at(-1)[6]) >= now) throw Error('Vergleich enthält eine noch nicht abgeschlossene Kerze.');
  }
  if (markets.BTCUSDT.length !== markets.ETHUSDT.length || Number(markets.BTCUSDT[0][0]) !== Number(markets.ETHUSDT[0][0]))
    throw Error('Beide Märkte benötigen dasselbe Zeitfenster.');
  return {createdAt: new Date(now).toISOString(), assumptions: COMPARISON,
    from: new Date(Number(markets.BTCUSDT[0][0])).toISOString(), to: new Date(Number(markets.BTCUSDT.at(-1)[6])).toISOString(),
    rowsPerMarket: markets.BTCUSDT.length, baseline: {name: 'Nicht handeln (unverzinst)', net: 0, fees: 0},
    warning: 'Kurzer historischer Spot-Vergleich mit synthetischen Shorts. Kein unabhängiger Holdout, kein Futures- oder Renditenachweis.',
    results: symbols.flatMap(symbol => Object.keys(STRATEGIES).map(strategy => ({symbol, ...simulate(markets[symbol], strategy)})))};
}
