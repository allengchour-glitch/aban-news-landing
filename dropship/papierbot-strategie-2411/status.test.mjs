import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { antwort, botName } from './steuerung.mjs';

// Jeder Test benutzt ausschliesslich erfundene, voneinander getrennte Papierdaten.
const zeit = Date.parse('2026-12-20T10:00:00Z');
function beispiel(t) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'aban-status-'));
  t.after(() => fs.rmSync(dir, { recursive: true, force: true }));
  const speichern = (name, wert) => fs.writeFileSync(path.join(dir, name),
    typeof wert === 'string' ? wert : JSON.stringify(wert));
  const stand = () => fs.readdirSync(dir).sort().map(name =>
    [name, fs.readFileSync(path.join(dir, name), 'utf8')]);
  const frage = (text, ms = 0) => antwort(text, dir, zeit + ms);
  return { speichern, stand, frage };
}

function konten(speichern) {
  const basis = { paperOnly: true, start: 1000, trades: 3, fees: 4 };
  speichern('ledger-btc-trend.json', { ...basis, cash: 0, btc: 0.02,
    history: [{ date: '2026-12-19', equity: 920 }] });
  speichern('ledger-korb.json', { ...basis, cash: 400, hold: { SOLUSDT: 2, ETHUSDT: 0.2 },
    history: [{ date: '2026-12-17', equity: 990 }, { date: '2026-12-18', equity: 1100 }] });
  speichern('steuerung.json', { pausiert: ['korb'] });
}

test('Übersicht trennt Modelle, Datenstand, Pause und offene Bestände', t => {
  const { speichern, stand, frage } = beispiel(t);
  konten(speichern);
  const vorher = stand();
  const text = frage('/bstatus');
  assert.match(text, /Papier-USDT/i);
  assert.match(text, /2026-12-19|19\.12\.2026/);
  assert.match(text, /2026-12-18|18\.12\.2026/);
  assert.match(text, /920[.,]00/);
  assert.match(text, /\b(?:BTC|Bitcoin)\b(?!-Trend)/i);
  assert.match(text, /Korb[^\n]*paus/i);
  assert.match(text, /kein Ledger|fehlt/i);
  assert.doesNotMatch(text, /Gesamt|Summe|2[’' ]?020[.,]00/i);
  assert.deepEqual(stand(), vorher);
});

test('Einzelansicht zeigt den letzten Stand des Korbs samt Gebühren und Coins', t => {
  const { speichern, stand, frage } = beispiel(t);
  konten(speichern);
  const vorher = stand();
  const text = frage('/bstatus korb');
  assert.match(text, /Korb/i);
  assert.match(text, /1[’' ]?100[.,]00/);
  assert.match(text, /\+10[.,]0+\s*%/);
  assert.match(text, /Geb(?:ü|ue)hren\s+4[.,]00/i);
  assert.match(text, /\bSOL\b/);
  assert.match(text, /\bETH\b/);
  assert.doesNotMatch(text, /Bitcoin|Momentum|Ausbruch|Donchian|R(?:ü|ue)ckkehr|990[.,]00/i);
  assert.deepEqual(stand(), vorher);
});

test('Fehlende, beschädigte oder unvollständige Konten ergeben keine erfundene Null', t => {
  const { speichern, frage } = beispiel(t);
  for (const wert of [undefined, '{', { start: 1000, cash: 400, history: [{ date: '2026-12-19' }] }]) {
    if (wert !== undefined) speichern('ledger-korb.json', wert);
    const text = frage('/bstatus korb');
    assert.match(text, /kein Ledger|fehlt|unklar|unlesbar|ungültig|unbestätigt/i);
    assert.doesNotMatch(text, /\b(?:0|400)[.,]00\b|NaN|Infinity|-100[.,]0/i);
  }
});

test('Geerbte Objektnamen und zusätzliche Argumente lösen keine Änderung aus', t => {
  const { speichern, stand, frage } = beispiel(t);
  konten(speichern);
  const vorher = stand();
  for (const name of ['constructor', '__proto__']) {
    assert.equal(botName(name), null);
    for (const cmd of ['/bpause', '/breset']) {
      frage(cmd + ' ' + name);
      assert.deepEqual(stand(), vorher);
    }
  }
  frage('/bweiter alle morgen');
  assert.deepEqual(stand(), vorher);
});

test('Ein Lesefehler darf gespeicherte Pausen nicht überschreiben', t => {
  const { speichern, stand, frage } = beispiel(t);
  speichern('steuerung.json', '{"pausiert":["korb"');
  const vorher = stand();
  for (const cmd of ['/bstatus', '/bweiter alle', '/bpause momentum', '/breset korb', '/bja']) {
    assert.match(frage(cmd), /unlesbar|beschädigt|ungültig|unklar|nicht lesbar/i);
    assert.deepEqual(stand(), vorher);
  }
});

test('Ohne bestehendes Ledger meldet der Reset keine erfolgreiche Sicherung', t => {
  const { stand, frage } = beispiel(t);
  frage('/breset korb');
  const text = frage('/bja', 1000);
  assert.doesNotMatch(text, /(?:altes )?Ledger (?:wurde )?gesichert|Sicherung (?:erstellt|angelegt)/i);
  assert.ok(stand().every(([name]) => !name.startsWith('ledger-korb.json')));
});
