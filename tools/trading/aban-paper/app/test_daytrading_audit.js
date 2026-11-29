import {test} from 'node:test';
import assert from 'node:assert/strict';
import {start, open, protect, close, plan} from './daytrading_kern.js';
import {validateAccount, persistAccount} from './daytrading_state.js';
const now = 1800000000000, q = p => ({bid: p, ask: p, time: now});
function account() {const s = open(start(), 'long', 100, 1, 2, q(100), now); s.position.symbol = 'BTCUSDT'; return s;}
test('Rechenüberlauf beim Schließen wird ohne Kontoveränderung abgewiesen', () => {
  const s = open(start(), 'long', 1000, 1, 2, q(1), now), original = structuredClone(s);
  assert.throws(() => protect(s, q(1e308), now), /Rechenergebnis/);
  assert.throws(() => close(s, q(1e308), 'Manuell', now), /Rechenergebnis/);
  assert.deepEqual(s, original); assert.equal(JSON.parse(JSON.stringify(s)).cash, s.cash);
});
test('Nicht darstellbare Menge kann kein Konto mit Infinity oder NaN erzeugen', () => {
  assert.throws(() => plan('long', 100, 1, 2, q(Number.MIN_VALUE), now));
  assert.throws(() => open(start(), 'long', 100, 1, 2, q(Number.MIN_VALUE), now));
  assert.throws(() => open(start(), 'long', Number.MIN_VALUE, 1, 2, q(1e308), now));
});
test('Falsche Positionsmenge wird beim Laden und Rechnen erkannt', () => {
  const s = account(); s.position.quantity *= 2;
  const raw = JSON.stringify(s);
  assert.throws(() => validateAccount(s), /widersprechen/);
  assert.throws(() => close(s, q(101), 'Manuell', now), /widersprechen/);
  assert.equal(JSON.stringify(s), raw);
});
test('Normale Float-Rundung und ältere kompatible Konten bleiben lesbar', () => {
  const s = open(start(), 'short', 100, 1, 2, q(67924.01), now); s.position.symbol = 'ETHUSDT';
  assert.equal(validateAccount(s), s);
  const old = {cash: 10000, position: null, trades: [{symbol: 'BTCUSDT', side: 'long', entry: 100, exit: 101, net: 0.8995}]};
  assert.equal(validateAccount(old), old);
  assert.equal(validateAccount(start()).cash, 10000);
});
test('Ungültige Risikofelder und Exit-Optionen können Sperren nicht ausschalten', () => {
  const bad = [s => {s.risk = false;}, s => {s.risk.losses = NaN;}, s => {s.risk.day = '2026-02-31';},
    s => {s.risk.pauseUntil = 1e99;}, s => {s.position.trailingGap = 0;}, s => {s.position.maxMinutes = 1441;},
    s => {s.position.trailingActive = 'ja';}, s => {delete s.position;}, s => {s.closeRequested = true;}];
  for (const corrupt of bad) {const s = account(); corrupt(s); assert.throws(() => validateAccount(s));}
});
test('Speichern wird vollständig zurückgelesen; stille Verluste und Verfälschungen fallen auf', () => {
  let raw;
  const normal = {setItem: (k, value) => {raw = value;}, getItem: () => raw};
  persistAccount(normal, 'papier', account());
  assert.equal(validateAccount(JSON.parse(raw)).position.quantity, 1);
  assert.throws(() => persistAccount({setItem: () => {}, getItem: () => null}, 'papier', account()), /Rückprüfung/);
  assert.throws(() => persistAccount({setItem: () => {}, getItem: () => '{}'}, 'papier', account()), /Rückprüfung/);
});
test('Ungültiges Konto überschreibt den letzten lesbaren Speicherstand nicht', () => {
  const s = account(); let writes = 0;
  s.cash = NaN;
  assert.throws(() => persistAccount({setItem: () => {writes++;}, getItem: () => 'vorher'}, 'papier', s));
  assert.equal(writes, 0);
});
test('Historisch falsch gespeicherte Mengen werden auch im Verlauf erkannt', () => {
  const s = close(account(), q(101), 'Manuell', now);
  assert.equal(validateAccount(s), s);
  s.trades[0].quantity *= 2;
  assert.throws(() => validateAccount(s), /Menge/);
});
