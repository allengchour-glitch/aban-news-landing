import {test} from 'node:test';
import assert from 'node:assert/strict';
import {signal, STRATEGIES} from './daytrading_kern.js';
import {simulate, compareMarkets, validateBars} from './daytrading_vergleich.js';
const base = Date.UTC(2026, 0, 1);
const bars = values => values.map((c, i) => [base + i * 60000, c, c, c, c, 1, base + i * 60000 + 59999]);
const fixture = (side = 'long', tail = [100]) => bars([...Array(21).fill(100), side === 'long' ? 102 : 98, ...tail]);
test('Vier unterschiedliche feste Regeln erkennen ihre jeweiligen Signale', () => {
  assert.equal(Object.keys(STRATEGIES).length, 4);
  const cases = {cross: [...Array(21).fill(100), 102], breakout: [...Array(21).fill(100), 102],
    pullback: [...Array(20).fill(100), 99, 102], reversion: [...Array(20).fill(100), 90, 100]};
  for (const [strategy, values] of Object.entries(cases)) {
    const b = bars(values), now = Number(b.at(-1)[6]) + 1;
    assert.equal(signal(b, now, strategy).side, 'long', strategy);
    assert.equal(signal(bars(values.map(x => 200 - x)), now, strategy).side, 'short', strategy);
    assert.equal(signal(bars(Array(22).fill(100)), now, strategy).side, null, strategy);
    const future = bars([...values, 150]).at(-1);
    assert.deepEqual(signal([...b, future], now, strategy), signal(b, now, strategy), strategy);
  }
});
test('Ausbruch nutzt vorherige Hochs statt nur vorheriger Schlusskurse', () => {
  const b = bars([...Array(21).fill(100), 102]); b[10][2] = 103;
  assert.equal(signal(b, Number(b.at(-1)[6]) + 1, 'breakout').side, null);
});
test('Einstieg nächste Eröffnung; konstante Preise verlieren genau modellierte Kosten', () => {
  for (const [side, expected] of [['long', -0.1399720055988723], ['short', -0.14002800560111228]]) {
    const b = fixture(side), r = simulate(b, 'cross'), t = r.journal[0];
    assert.equal(r.count, 1);
    assert.equal(t.time, b[22][0]); assert.equal(t.signalTime, b[21][6]);
    assert.ok(t.time > t.signalTime);
    assert.equal(t.entry, side === 'long' ? 100.02 : 99.98);
    assert.ok(Math.abs(t.net - expected) < 1e-10);
    assert.equal(t.reason, 'Vergleichsende');
    assert.ok(Math.abs(r.cash - 10000 - t.net) < 1e-9);
  }
});
test('Keine Folgekerze bedeutet kein Auftrag aus dem letzten Signal', () => {
  const b = bars([...Array(22).fill(100), 102]);
  assert.equal(simulate(b, 'cross').count, 0);
});
test('Stop und Ziel in derselben Kerze: Stop zuerst und Zeitstempel am Kerzenende', () => {
  const b = fixture(); b[22][2] = 104; b[22][3] = 98;
  const r = simulate(b, 'cross'), t = r.journal[0];
  assert.equal(t.reason, 'Stop'); assert.equal(t.closed, b[22][6]);
  assert.ok(t.net < 0); assert.ok(t.closed > t.time);
});
test('Kurslücke durch den Stop: schlechtere Eröffnung statt erfundener Stopfüllung', () => {
  const b = fixture('long', [100, 95]);
  const t = simulate(b, 'cross').journal[0];
  assert.equal(t.reason, 'Stop'); assert.equal(t.exit, 95 * 0.9998);
  assert.equal(t.closed, b[23][0]);
});
test('Zeitlimit schließt nach 15 Minuten an der nächsten Eröffnung', () => {
  const b = fixture('long', Array(16).fill(100));
  const t = simulate(b, 'cross').journal[0];
  assert.equal(t.reason, 'Zeitlimit'); assert.equal(t.closed - t.time, 900000);
});
test('Volle Statistik bleibt trotz 100-Trade-Grenze des Kontokerns erhalten', () => {
  const b = bars(Array.from({length: 5000}, (_, i) => i % 2 ? 102 : 100));
  for (const r of b) { r[2] += 5; r[3] -= 5; }
  const r = simulate(b, 'cross');
  assert.ok(r.count > 100); assert.equal(r.count, r.journal.length);
  assert.ok(Math.abs(r.net - r.journal.reduce((s, t) => s + t.net, 0)) < 1e-7);
  assert.ok(r.blocked > 0);
});
test('Lücken, ungleiche Fenster und nicht abgeschlossene Daten werden abgewiesen', () => {
  const b = fixture(), end = Number(b.at(-1)[6]);
  assert.throws(() => compareMarkets({BTCUSDT: b, ETHUSDT: b}, end));
  const broken = structuredClone(b); broken[3][0] += 60000;
  assert.throws(() => validateBars(broken));
  assert.throws(() => compareMarkets({BTCUSDT: b, ETHUSDT: b.slice(1)}, end + 1));
  assert.throws(() => simulate(b, 'unbekannt'));
});
test('Vergleich ist reproduzierbar, verändert Eingaben nicht und enthält acht getrennte Konten', () => {
  const b = fixture(), original = JSON.stringify(b), now = Number(b.at(-1)[6]) + 1;
  const a = compareMarkets({BTCUSDT: b, ETHUSDT: b}, now);
  const c = compareMarkets({BTCUSDT: b, ETHUSDT: b}, now);
  assert.deepEqual(a, c); assert.equal(a.results.length, 8);
  assert.equal(JSON.stringify(b), original); assert.equal(a.baseline.net, 0);
});
