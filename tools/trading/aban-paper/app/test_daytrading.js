import {test} from 'node:test';
import assert from 'node:assert/strict';
import {start, quote, open, close, protect, signal, plan, entryGate, POLICY} from './daytrading_kern.js';
const now = 1800000000000, q = (bid, ask = bid) => ({bid, ask, time: now});
test('Long: Spread und beide Gebühren werden vom Konto abgezogen', () => {
  let s = open(start(), 'long', 1000, 1, 2, q(99, 100), now);
  s = close(s, q(110, 111), 'Manuell', now);
  assert.equal(s.cash, 10098.95);
  assert.ok(Math.abs(s.trades[0].net - 98.95) < 1e-10);
});
test('Short verdient an fallenden Kursen; Ausstieg zum Ask', () => {
  let s = open(start(), 'short', 1000, 1, 2, q(100, 101), now);
  s = close(s, q(89, 90), 'Manuell', now);
  assert.equal(s.cash, 10099.05);
});
test('Kurslücke füllt Stop zum aktuellen Kurs statt zum besseren Stopkurs', () => {
  const s = open(start(), 'long', 1000, 1, 2, q(100), now);
  const closed = protect(s, q(95), now);
  assert.equal(closed.position, null);
  assert.equal(closed.trades[0].exit, 95);
  assert.equal(closed.trades[0].reason, 'Stop');
  assert.equal(s.position.entry, 100);
});
test('Short-Stop und Long-Ziel schließen in richtiger Richtung', () => {
  assert.equal(protect(open(start(), 'short', 1000, 1, 2, q(100), now), q(103), now).trades[0].reason, 'Stop');
  assert.equal(protect(open(start(), 'long', 1000, 1, 2, q(100), now), q(103), now).trades[0].reason, 'Ziel');
});
test('Keine Doppelposition, kein Überziehen, keine ungültigen Beträge', () => {
  const s = open(start(), 'long', 100, 1, 2, q(100), now);
  assert.throws(() => open(s, 'short', 100, 1, 2, q(100), now));
  for (const amount of [10000, NaN, Infinity, -1, 0]) assert.throws(() => open(start(), 'long', amount, 1, 2, q(100), now));
  assert.equal(start().cash, 10000);
});
test('Veraltete oder widersprüchliche Kurse können keinen Auftrag auslösen', () => {
  for (const bad of [q(101, 100), q(NaN), {...q(100), time: now - 10001}, {...q(100), time: now + 1001}]) {
    assert.throws(() => quote(bad, now));
    assert.throws(() => open(start(), 'long', 100, 1, 2, bad, now));
  }
});
function rows(values) { return values.map((c, i) => {const t = now - (values.length - i) * 60000; return [t, c, c, c, c, 1, t + 59999];}); }
test('Auto-Regel erkennt nur neue Kreuzung, kein Einstieg auf konstantem Trend', () => {
  assert.equal(signal(rows(Array(22).fill(100)), now).side, null);
  const cross = rows([...Array(21).fill(100), 102]);
  assert.equal(signal(cross, now).side, 'long');
  assert.equal(signal(rows([...Array(21).fill(100), 98]), now).side, 'short');
});
test('Laufende und zukünftige Kerzen beeinflussen kein Signal', () => {
  const past = rows(Array(22).fill(100));
  const future = [now, 100, 200, 1, 10000, 1, now + 59999];
  assert.deepEqual(signal([...past, future], now), signal(past, now));
});
test('Lücken, alte Kerzen und ungültige Schlusskurse stoppen die Demo-Regel', () => {
  const b = rows(Array(22).fill(100)); b[10][0] -= 60000;
  assert.throws(() => signal(b, now));
  const bad = rows(Array(22).fill(100)); bad[12][4] = Infinity;
  assert.throws(() => signal(bad, now));
  assert.throws(() => signal(rows(Array(22).fill(100)), now + 120000));
});
test('Kosten-Vorschau stimmt mit ausgeführten Long-/Short-Ausstiegen überein', () => {
  for (const side of ['long', 'short']) {
    const p = plan(side, 1000, 1, 2, q(99, 100), now);
    const s = open(start(), side, 1000, 1, 2, q(99, 100), now);
    const target = close(s, q(p.targetPrice), 'Ziel', now);
    const stop = close(s, q(p.stopPrice), 'Stop', now);
    const flat = close(s, q(99, 100), 'Manuell', now);
    assert.ok(Math.abs(target.trades[0].net - p.targetNet) < 1e-9);
    assert.ok(Math.abs(stop.trades[0].net + p.stopLoss) < 1e-9);
    assert.ok(Math.abs(flat.trades[0].net + p.immediateCost) < 1e-9);
    assert.ok(target.trades[0].fees > 0);
  }
});
test('Risiko-Limit berücksichtigt beide Gebühren; unzureichendes Nettoziel wird abgewiesen', () => {
  assert.throws(() => open(start(), 'long', 5000, 1, 2, q(100), now), /0,5/);
  assert.throws(() => open(start(), 'short', 5000, 1, 2, q(100), now), /0,5/);
  assert.throws(() => open(start(), 'long', 1000, 0.1, 2, q(50, 100), now), /Spread/);
  assert.throws(() => open(start(), 'long', 100, 1, 0.01, q(100), now), /Gebühren/);
});
test('Nachgezogener Long-Stop wird nie gelockert und schließt zum beobachteten Kurs', () => {
  let s = open(start(), 'long', 100, 1, 10, q(100), now, {trailingActivation: 1, trailingGap: 0.5});
  const original = s;
  s = protect(s, q(102), now);
  assert.equal(s.position.trailingActive, true);
  assert.equal(original.position.stop, 99);
  s = protect(s, q(103), now);
  const stop = s.position.stop;
  s = protect(s, q(102.6), now);
  assert.equal(s.position.stop, stop);
  s = protect(s, q(102), now);
  assert.equal(s.trades[0].reason, 'Nachgezogener Stop');
  assert.equal(s.trades[0].exit, 102);
});
test('Nachgezogener Short-Stop folgt fallenden Kursen; Gegenbewegung schließt', () => {
  let s = open(start(), 'short', 100, 1, 10, q(100), now, {trailingActivation: 1, trailingGap: 0.5});
  s = protect(s, q(98), now); s = protect(s, q(97), now);
  const stop = s.position.stop;
  s = protect(s, q(97.3), now); assert.equal(s.position.stop, stop);
  s = protect(s, q(98), now); assert.equal(s.trades[0].reason, 'Nachgezogener Stop');
});
test('Zeitlimit gilt an der Grenze; ohne frischen Kurs keine erfundene Ausführung', () => {
  const s = open(start(), 'long', 100, 1, 10, q(100), now, {maxMinutes: 15});
  const end = now + 900000;
  assert.ok(protect(s, {...q(100), time: end - 1}, end - 1).position);
  assert.throws(() => protect(s, q(100), end), /veraltet/);
  assert.equal(protect(s, {...q(100), time: end}, end).trades[0].reason, 'Zeitlimit');
});
test('Verlustpause überlebt Serialisierung und sperrt nur Einstiege', () => {
  let s = start();
  for (let i = 0; i < 2; i++) { s = open(s, 'long', 100, 1, 2, q(100), now); s = close(s, q(99), 'Stop', now); }
  s = JSON.parse(JSON.stringify(s));
  assert.match(entryGate(s, now), /Verlustpause/);
  assert.throws(() => open(s, 'short', 100, 1, 2, q(100), now), /Verlustpause/);
  assert.equal(entryGate(s, now + POLICY.cooldownMs), '');
});
test('Tagesverlustbudget bleibt trotz gekürztem Verlauf erhalten und startet am UTC-Tageswechsel neu', () => {
  let s = start();
  s.risk = {day: new Date(now).toISOString().slice(0, 10), dayStart: 10000, losses: 199, streak: 0, pauseUntil: 0};
  s = open(s, 'long', 1000, 1, 2, q(100), now);
  s = close(s, q(99), 'Stop', now);
  s.trades = [];
  s = JSON.parse(JSON.stringify(s));
  assert.match(entryGate(s, now), /Tagesverlustbudget/);
  const tomorrow = Date.parse(s.risk.day + 'T00:00:00Z') + 86400000;
  assert.equal(entryGate(s, tomorrow), '');
});
test('Gewinne füllen das bereits verbrauchte Tagesverlustbudget nicht wieder auf', () => {
  let s = start();
  s.risk = {day: new Date(now).toISOString().slice(0, 10), dayStart: 10000, losses: 100, streak: 1, pauseUntil: 0};
  s = open(s, 'long', 100, 1, 2, q(100), now);
  s = close(s, q(102), 'Ziel', now);
  assert.equal(s.risk.losses, 100);
  assert.equal(s.risk.streak, 0);
});
test('Ungültige Ausstiegsoptionen ändern das Konto nicht', () => {
  const s = start();
  for (const options of [{maxMinutes: NaN}, {maxMinutes: -1}, {maxMinutes: 1441}, {trailingActivation: Infinity}, {trailingGap: 0}])
    assert.throws(() => open(s, 'long', 100, 1, 2, q(100), now, options));
  assert.deepEqual(s, start());
});

test('Rückwärts laufende Uhr darf weder Ausstieg vor Einstieg noch vorzeitiges Trailing erzeugen',()=>{
 const s=open(start(),'long',100,1,2,q(100,100),now,{trailingActivation:.2,trailingGap:.1});
 const before=JSON.stringify(s);
 assert.throws(()=>close(s,q(98,98),'Stop',now-1));
 assert.throws(()=>protect(s,q(98,98),now-1));
 assert.throws(()=>protect(s,q(101,101),now-1));
 assert.equal(JSON.stringify(s),before);
});
