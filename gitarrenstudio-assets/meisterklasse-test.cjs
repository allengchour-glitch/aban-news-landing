'use strict';
/* Simulationstest für die Meisterklasse-Logik (eigene Datei, Muse 26.12.2026).
 * Die Mess-Objekte hier sind SYNTHETISCHE Testeingaben für die Logik –
 * sie beweisen keine echte Tonerkennung (die läuft nur am Gerät mit Mikrofon). */
const assert = require('assert');
const { MeisterklasseSitzung, MK_SCHLUESSEL } = require('./meisterklasse.js');

let n = 0; const ok = (name, fn) => { fn(); n++; console.log('ok', n, '-', name); };
const speicher = () => { const m = new Map(); return { getItem: k => m.has(k) ? m.get(k) : null, setItem: (k, v) => m.set(k, String(v)), _m: m }; };

ok('Start nur mit bekannter Etappe, Phase Aufwärmen, Zieltempo aus Projektdaten (pro-06 = 68 BPM)', () => {
  const s = new MeisterklasseSitzung({ speicher: speicher() });
  assert.throws(() => s.starten('gibt-es-nicht'));
  const r = s.starten('pro-06');
  assert.strictEqual(r.phase, 'aufwaermen'); assert.strictEqual(s.zielTempo, 68); assert.strictEqual(s.tempo, 68);
});

ok('Phasenfolge Aufwärmen → Vormachen → Zuhören → Feedback → Bewertung, kein Überspringen aus «bereit»', () => {
  const s = new MeisterklasseSitzung({ speicher: speicher() });
  assert.throws(() => s.weiter());
  s.starten('pro-05');
  assert.strictEqual(s.weiter().phase, 'vormachen');
  assert.strictEqual(s.weiter().phase, 'zuhoeren');
  assert.strictEqual(s.weiter().phase, 'feedback');
});

ok('Timing-Fehler (+120 ms) wird konkret gemeldet und Takt als schwach markiert', () => {
  const s = new MeisterklasseSitzung({ speicher: speicher() });
  s.starten('pro-06'); s.weiter(); s.weiter();
  const f = s.messungAnnehmen({ takt: 3, timingMs: 120, erwartet: { saite: 4, bund: 2 }, gehoert: { saite: 4, bund: 2 }, dynamik: 0.6, sicherheit: 0.9 });
  assert.strictEqual(f.schwach, true); assert.ok(f.hinweise.join(' ').includes('zu spät'));
});

ok('Falsche Saite/Bund wird konkret benannt (gehört 3/0 statt erwartet 4/2)', () => {
  const s = new MeisterklasseSitzung({ speicher: speicher() });
  s.starten('pro-06'); s.weiter(); s.weiter();
  const f = s.messungAnnehmen({ takt: 1, timingMs: 10, erwartet: { saite: 4, bund: 2 }, gehoert: { saite: 3, bund: 0 }, dynamik: 0.6, sicherheit: 0.95 });
  assert.ok(f.hinweise.join(' ').includes('Saite 3, Bund 0')); assert.strictEqual(f.schwach, true);
});

ok('Unsichere Erkennung (Sicherheit 0.3 / gehört null): ehrliche Grenze + Fallback, KEINE Griff-Aussage, Takt nicht als Griff-Fehler markiert', () => {
  const s = new MeisterklasseSitzung({ speicher: speicher() });
  s.starten('pro-06'); s.weiter(); s.weiter();
  const f = s.messungAnnehmen({ takt: 2, timingMs: 5, erwartet: { saite: 4, bund: 2 }, gehoert: null, dynamik: null, sicherheit: 0.3 });
  const text = f.hinweise.join(' ');
  assert.ok(text.includes('nicht sicher hören')); assert.ok(text.includes('Takt-Modus'));
  assert.strictEqual(f.schwach, false);
});

ok('Tempo-Anpassung: Fehler → −6 BPM; zwei saubere Läufe → +4 BPM, nie über Zieltempo', () => {
  const s = new MeisterklasseSitzung({ speicher: speicher() });
  s.starten('pro-05'); s.weiter(); s.weiter(); // Ziel 80
  s.messungAnnehmen({ takt: 1, timingMs: 200, erwartet: { saite: 1, bund: 0 }, gehoert: { saite: 1, bund: 0 }, dynamik: 0.5, sicherheit: 0.9 });
  let a = s.durchlaufAuswerten(); assert.strictEqual(a.richtung, 'runter'); assert.strictEqual(s.tempo, 74);
  const sauber = () => s.messungAnnehmen({ takt: 1, timingMs: 5, erwartet: { saite: 1, bund: 0 }, gehoert: { saite: 1, bund: 0 }, dynamik: 0.5, sicherheit: 0.9 });
  s.schwacheTakte.clear(); s.messungen = []; sauber(); a = s.durchlaufAuswerten(); assert.strictEqual(a.richtung, 'gleich');
  s.messungen = []; sauber(); a = s.durchlaufAuswerten(); assert.strictEqual(a.richtung, 'rauf'); assert.strictEqual(s.tempo, 78);
});

ok('Schwache Stelle wiederholen: nur mit Messung, Tempo −6, Takte sortiert', () => {
  const s = new MeisterklasseSitzung({ speicher: speicher() });
  s.starten('pro-07'); s.weiter(); s.weiter();
  assert.strictEqual(s.stelleWiederholen().ok, false);
  s.messungAnnehmen({ takt: 5, timingMs: -150, erwartet: { saite: 2, bund: 2 }, gehoert: { saite: 2, bund: 2 }, dynamik: 0.5, sicherheit: 0.9 });
  const r = s.stelleWiederholen(); assert.strictEqual(r.ok, true); assert.deepStrictEqual(r.takte, [5]); assert.strictEqual(s.phase, 'zuhoeren');
});

ok('Bewertung ohne Messungen: ehrlich keine Bewertung', () => {
  const s = new MeisterklasseSitzung({ speicher: speicher() });
  s.starten('pro-08');
  const b = s.bewerten(); assert.strictEqual(b.bewertet, false);
});

ok('Bewertung: saubere Takte im Zieltempo = bühnenreif; Fortschritt unter eigenem Schlüssel gespeichert, bestehender Schlüssel unberührt', () => {
  const sp = speicher();
  const s = new MeisterklasseSitzung({ speicher: sp, jetzt: () => 123 });
  s.starten('pro-06'); s.weiter(); s.weiter();
  for (let t = 1; t <= 8; t++) s.messungAnnehmen({ takt: t, timingMs: 12, erwartet: { saite: 4, bund: 2 }, gehoert: { saite: 4, bund: 2 }, dynamik: 0.6, sicherheit: 0.9 });
  const b = s.bewerten();
  assert.strictEqual(b.bewertet, true); assert.strictEqual(b.buehnenreif, true);
  const gespeichert = JSON.parse(sp.getItem(MK_SCHLUESSEL));
  assert.strictEqual(gespeichert.bestanden['pro-06'].tempo, 68);
  assert.strictEqual(sp.getItem('beatstudio.kurs.1'), null); // fremder Schlüssel nie angefasst
});

ok('Bewertung mit nur unsicheren Griff-Messungen: Griff «unbewertet», nicht bühnenreif, nächster Schritt nennt Kopfhörer/Ruhe', () => {
  const s = new MeisterklasseSitzung({ speicher: speicher() });
  s.starten('pro-06'); s.weiter(); s.weiter();
  for (let t = 1; t <= 4; t++) s.messungAnnehmen({ takt: t, timingMs: 5, erwartet: { saite: 4, bund: 2 }, gehoert: null, dynamik: null, sicherheit: 0.2 });
  const b = s.bewerten();
  assert.strictEqual(b.griff.sitzt, null); assert.strictEqual(b.buehnenreif, false);
  assert.ok(b.naechsteSchritte.join(' ').includes('Kopfhörern'));
});

console.log(n + ' Tests OK, 0 Fehler');
