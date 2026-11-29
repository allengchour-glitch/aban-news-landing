import {validateEnvironment} from './daytrading_context.js';
import {checkPosition, POLICY} from './daytrading_kern.js';
const symbols = ['BTCUSDT', 'ETHUSDT', 'SOLUSDT', 'BNBUSDT', 'XRPUSDT', 'DOGEUSDT', 'ADAUSDT', 'AVAXUSDT', 'LINKUSDT', 'DOTUSDT', 'LTCUSDT', 'BCHUSDT', 'TRXUSDT', 'XLMUSDT', 'NEARUSDT', 'UNIUSDT', 'ATOMUSDT', 'AAVEUSDT', 'SHIBUSDT', 'SUIUSDT'];
const object = x => x !== null && typeof x === 'object' && !Array.isArray(x);
const positive = x => Number.isFinite(x) && x > 0;
const time = x => Number.isFinite(x) && x >= 0 && Number.isFinite(new Date(x).getTime());

export function validateAccount(s) {
  if (!object(s) || !Number.isFinite(s.cash) || !Array.isArray(s.trades) || s.trades.length > 100 ||
      !Object.hasOwn(s, 'position')) throw Error('Ungültiges Papierkonto.');
  if (s.position !== null) {
    if (!object(s.position) || !symbols.includes(s.position.symbol)) throw Error('Ungültiger Positionsmarkt.');
    checkPosition(s.position);
    if (s.position.environment !== undefined) validateEnvironment(s.position.environment);
  }
  for (const t of s.trades) {
    if (!object(t) || !symbols.includes(t.symbol) || !['long', 'short'].includes(t.side) ||
        !positive(t.entry) || !positive(t.exit) || !Number.isFinite(t.net) ||
        (t.fees !== undefined && (!Number.isFinite(t.fees) || t.fees < 0))) throw Error('Ungültiger Trade-Verlauf.');
    if (t.environment !== undefined) validateEnvironment(t.environment);
    // Ältere minimale Verlaufseinträge ohne Mengenfelder bleiben lesbar.
    if (t.amount !== undefined || t.quantity !== undefined) {
      const notional = t.quantity * t.entry;
      if (!positive(t.amount) || !positive(t.quantity) || !Number.isFinite(notional) || Math.abs(notional - t.amount) > t.amount * 1e-9)
        throw Error('Ungültige Menge im Trade-Verlauf.');
    }
  }
  if (s.risk !== undefined) {
    const r = s.risk;
    if (!object(r) || typeof r.day !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(r.day) ||
        !Number.isFinite(Date.parse(r.day + 'T00:00:00Z')) ||
        new Date(r.day + 'T00:00:00Z').toISOString().slice(0, 10) !== r.day ||
        !['dayStart', 'losses'].every(k => Number.isFinite(r[k]) && r[k] >= 0) ||
        !Number.isInteger(r.streak) || r.streak < 0 || r.streak >= POLICY.lossStreak || !time(r.pauseUntil))
      throw Error('Ungültiger Risikostand.');
  }
  if (['halted', 'closeRequested'].some(k => s[k] !== undefined && typeof s[k] !== 'boolean') ||
      (s.closeRequested && (!s.halted || !s.position)) ||
      (s.marketPauseUntil !== undefined && !time(s.marketPauseUntil))) throw Error('Ungültiger Betriebszustand.');
  return s;
}

export function persistAccount(storage, key, state) {
  validateAccount(state);
  const raw = JSON.stringify(state);
  storage.setItem(key, raw);
  if (storage.getItem(key) !== raw) throw Error('Speicher-Rückprüfung fehlgeschlagen.');
}
