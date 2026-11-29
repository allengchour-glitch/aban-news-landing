// Getrenntes Papierkonto. Keine Brokerverbindung und kein Hebel.
export const FEE = 0.0005; // SETZUNG: 0,05 % je Richtung, zusätzlich zum aktuellen Spread.
// Forschungs-Vorgaben, kein Nachweis optimaler Risiko- oder Strategieparameter.
export const POLICY = Object.freeze({tradeRisk: 0.005, dailyLoss: 0.02, lossStreak: 2, cooldownMs: 600000});
export function start() { return {cash: 10000, position: null, trades: []}; }
function positiv(x) { return typeof x === 'number' && Number.isFinite(x) && x > 0; }
function finiteMoney(...values) {
  if (!values.every(Number.isFinite)) throw Error('Ungültiges Rechenergebnis. Konto bleibt unverändert.');
}
export function checkPosition(p) {
  if (!p || !['long', 'short'].includes(p.side) ||
      !['entry', 'amount', 'quantity', 'stop', 'target', 'time'].every(k => positiv(p[k])))
    throw Error('Ungültige Position.');
  const notional = p.entry * p.quantity;
  if (!Number.isFinite(notional) || Math.abs(notional - p.amount) > p.amount * 1e-9)
    throw Error('Positionsmenge und Einsatz widersprechen sich.');
  if ((p.side === 'long' && p.target <= p.entry) || (p.side === 'short' && p.target >= p.entry))
    throw Error('Gewinnziel liegt auf der falschen Seite.');
  if ((p.maxMinutes !== undefined && (!Number.isFinite(p.maxMinutes) || p.maxMinutes < 0 || p.maxMinutes > 1440)) ||
      (p.trailingActivation !== undefined && (!Number.isFinite(p.trailingActivation) || p.trailingActivation < 0 || p.trailingActivation > 20)) ||
      (p.trailingGap !== undefined && (!positiv(p.trailingGap) || p.trailingGap > 10)) ||
      (p.trailingActive !== undefined && typeof p.trailingActive !== 'boolean')) throw Error('Ungültige Ausstiegsregeln.');
  return p;
}
function risk(s, now) {
  const day = new Date(now).toISOString().slice(0, 10);
  const previous = s.risk;
  return previous?.day === day ? {...previous} : {day, dayStart: s.cash, losses: 0,
    streak: previous?.streak || 0, pauseUntil: previous?.pauseUntil || 0};
}
export function entryGate(s, now = Date.now()) {
  const r = risk(s, now);
  if (s.cash <= 0 || r.losses >= r.dayStart * POLICY.dailyLoss) return 'Tagesverlustbudget erreicht. Neue Einstiege erst am nächsten UTC-Tag.';
  if (now < r.pauseUntil) return 'Verlustpause bis ' + new Date(r.pauseUntil).toLocaleTimeString('de-DE') + '.';
  return '';
}
export function quote(q, now = Date.now()) {
  if (!Number.isFinite(now) || !Number.isFinite(new Date(now).getTime()) || !q || !positiv(q.bid) || !positiv(q.ask) || q.ask < q.bid ||
      !Number.isFinite(q.time) || now - q.time > 10000 || q.time > now + 1000)
    throw Error('Kurs fehlt oder ist veraltet. Bitte auf neue Kurse warten.');
  return q;
}
// Beobachtung der besten Preisstufe für einen einzelnen modellierten Auftrag.
export function bookCapacity(q, side, amount) {
  if (!['buy', 'sell'].includes(side) || !positiv(amount)) return null;
  const price = side === 'buy' ? q?.ask : q?.bid;
  const quantity = side === 'buy' ? q?.askQty : q?.bidQty;
  if (!positiv(price) || !Number.isFinite(quantity) || quantity < 0) return null;
  const notional = price * quantity;
  if (!Number.isFinite(notional)) return null;
  return {side, price, quantity, notional, amount, covered: quantity >= amount / price};
}
export function plan(side, amount, stop, target, q, now = Date.now()) {
  quote(q, now);
  if (!['long', 'short'].includes(side) || !positiv(amount) ||
      !positiv(stop) || stop > 10 || !positiv(target) || target > 20)
    throw Error('Betrag, Stop oder Ziel ungültig. Stop: bis 10 %, Ziel: bis 20 %.');
  const price = side === 'long' ? q.ask : q.bid;
  const stopPrice = price * (1 + (side === 'long' ? -1 : 1) * stop / 100);
  const targetPrice = price * (1 + (side === 'long' ? 1 : -1) * target / 100);
  const quantity = amount / price, flat = side === 'long' ? q.bid : q.ask;
  const result = {price, stopPrice, targetPrice, stopLoss: amount * stop / 100 + (amount + stopPrice * quantity) * FEE,
    targetNet: amount * target / 100 - (amount + targetPrice * quantity) * FEE,
    immediateCost: Math.abs(flat - price) * quantity + (amount + flat * quantity) * FEE};
  finiteMoney(quantity, ...Object.values(result));
  if (!positiv(quantity) || !positiv(stopPrice) || !positiv(targetPrice)) throw Error('Position numerisch nicht darstellbar.');
  return result;
}
export function open(s, side, amount, stop, target, q, now = Date.now(), options = {}) {
  const gate = entryGate(s, now);
  if (gate) throw Error(gate);
  if (s.position) throw Error('Zuerst die offene Position schließen.');
  const p = plan(side, amount, stop, target, q, now);
  if (amount > s.cash / (1 + FEE)) throw Error('Betrag übersteigt das verfügbare Papierkapital.');
  if (Math.max(p.stopLoss, p.immediateCost) > s.cash * POLICY.tradeRisk) throw Error('Risiko am Stop oder durch Spread über 0,5 % des Kontos. Betrag oder Stop-Abstand verkleinern.');
  if (p.targetNet <= 0) throw Error('Gewinnziel deckt die angenommenen Gebühren nicht.');
  const {maxMinutes = 0, trailingActivation = 0, trailingGap = 0.5} = options;
  if (![maxMinutes, trailingActivation, trailingGap].every(Number.isFinite) || maxMinutes < 0 || maxMinutes > 1440 ||
      trailingActivation < 0 || trailingActivation > 20 || trailingGap <= 0 || trailingGap > 10)
    throw Error('Haltedauer oder nachgezogener Stop ungültig.');
  const price = p.price;
  const position = {
    side, amount, quantity: amount / price, entry: price, time: now,
    stop: p.stopPrice, target: p.targetPrice, maxMinutes, trailingActivation, trailingGap, trailingActive: false,
  };
  checkPosition(position);
  finiteMoney(s.cash - amount * FEE);
  return {...s, risk: risk(s, now), cash: s.cash - amount * FEE, position};
}
export function pnl(s, q) {
  if (!s.position) return 0;
  const p = checkPosition(s.position), price = p.side === 'long' ? q.bid : q.ask;
  const result = (price - p.entry) * p.quantity * (p.side === 'long' ? 1 : -1) - price * p.quantity * FEE;
  finiteMoney(result);
  return result;
}
export function close(s, q, reason = 'Manuell', now = Date.now()) {
  quote(q, now);
  if (!s.position) return s;
  if (now < s.position.time) throw Error('Ausstieg liegt vor dem Einstieg. Systemuhr prüfen.');
  const p = s.position, gain = pnl(s, q), price = p.side === 'long' ? q.bid : q.ask;
  const trade = {...p, exit: price, closed: now, reason, net: gain - p.amount * FEE};
  trade.fees = (p.amount + price * p.quantity) * FEE;
  finiteMoney(s.cash + gain, trade.net, trade.fees);
  const r = risk(s, now);
  r.losses += Math.max(0, -trade.net);
  r.streak = trade.net < 0 ? r.streak + 1 : 0;
  if (r.streak >= POLICY.lossStreak) { r.pauseUntil = now + POLICY.cooldownMs; r.streak = 0; }
  finiteMoney(r.losses, r.streak, r.pauseUntil);
  return {...s, risk: r, cash: s.cash + gain, position: null, trades: [trade, ...s.trades].slice(0, 100)};
}
export function protect(s, q, now = Date.now()) {
  quote(q, now);
  const p = s.position;
  if (!p) return s;
  checkPosition(p);
  if (now < p.time) throw Error('Positionsüberwachung liegt vor dem Einstieg. Systemuhr prüfen.');
  const price = p.side === 'long' ? q.bid : q.ask;
  const stopped = p.side === 'long' ? price <= p.stop : price >= p.stop;
  const reached = p.side === 'long' ? price >= p.target : price <= p.target;
  if (stopped || reached) return close(s, q, stopped ? (p.trailingActive ? 'Nachgezogener Stop' : 'Stop') : 'Ziel', now);
  if (p.maxMinutes > 0 && now - p.time >= p.maxMinutes * 60000) return close(s, q, 'Zeitlimit', now);
  const move = (price / p.entry - 1) * (p.side === 'long' ? 1 : -1) * 100;
  if (p.trailingActivation > 0 && (p.trailingActive || move >= p.trailingActivation)) {
    const candidate = price * (1 + (p.side === 'long' ? -1 : 1) * p.trailingGap / 100);
    const nextStop = p.side === 'long' ? Math.max(p.stop, candidate) : Math.min(p.stop, candidate);
    if (!p.trailingActive || nextStop !== p.stop) return {...s, position: checkPosition({...p, stop: nextStop, trailingActive: true})};
  }
  return s;
}
export const STRATEGIES = Object.freeze({
  cross: 'Durchschnitts-Kreuzung 9/21',
  breakout: 'Ausbruch aus 20-Minuten-Spanne',
  pullback: 'Rücksetzer im 20-Minuten-Trend',
  reversion: 'Rückkehr ins Bollinger-Band 20/2',
});
// Feste Forschungsregeln auf abgeschlossenen Minutenkerzen. Keine Optimierung oder Gewinnzusage.
export function signal(rows, now = Date.now(), strategy = 'cross') {
  if (!Object.hasOwn(STRATEGIES, strategy)) throw Error('Unbekannte Strategie.');
  const bars = rows.filter(r => Number(r[6]) < now);
  if (bars.length < 22) return {side: null, candle: null};
  const recent = bars.slice(-22);
  if (recent.some((r, i) => ![1, 2, 3, 4].every(k => positiv(Number(r[k]))) ||
      Number(r[2]) < Math.max(Number(r[1]), Number(r[4]), Number(r[3])) ||
      Number(r[3]) > Math.min(Number(r[1]), Number(r[4])) || !Number.isFinite(Number(r[0])) ||
      !Number.isFinite(Number(r[6])) || Number(r[6]) !== Number(r[0]) + 59999 ||
      (i && Number(r[0]) !== Number(recent[i - 1][0]) + 60000)))
    throw Error('Minutenkerzen unvollständig oder ungültig.');
  const last = recent.at(-1);
  if (now - Number(last[6]) > 90000) throw Error('Minutenkerzen sind veraltet.');
  const c = recent.map(r => Number(r[4]));
  const avg = (a, n) => a.slice(-n).reduce((s, x) => s + x, 0) / n;
  const before = c.slice(0, -1), old = avg(before, 9) - avg(before, 21), cur = avg(c, 9) - avg(c, 21);
  let side = null;
  if (strategy === 'cross') side = old <= 0 && cur > 0 ? 'long' : old >= 0 && cur < 0 ? 'short' : null;
  if (strategy === 'breakout') {
    const prior = recent.slice(-21, -1);
    side = c.at(-1) > Math.max(...prior.map(r => Number(r[2]))) ? 'long' :
      c.at(-1) < Math.min(...prior.map(r => Number(r[3]))) ? 'short' : null;
  }
  if (strategy === 'pullback') {
    const a = avg(before, 20), b = avg(c, 20);
    side = b > a && before.at(-1) <= a && c.at(-1) > b ? 'long' :
      b < a && before.at(-1) >= a && c.at(-1) < b ? 'short' : null;
  }
  if (strategy === 'reversion') {
    const band = a => {const m = avg(a, 20), sd = Math.sqrt(a.slice(-20).reduce((s, x) => s + (x - m) ** 2, 0) / 20); return [m - 2 * sd, m + 2 * sd];};
    const a = band(before), b = band(c), latest = c.at(-1);
    if (latest >= b[0] && latest <= b[1]) side = before.at(-1) < a[0] ? 'long' : before.at(-1) > a[1] ? 'short' : null;
  }
  return {side, candle: Number(last[6])};
}
