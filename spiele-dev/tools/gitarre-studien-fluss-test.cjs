// Die Zwischenbilder am tatsächlichen Handmodell prüfen. Abstände in cm.
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
globalThis.window = globalThis;
for (const name of ['links', 'rechts', 'studien-plan', 'studien-finger', 'studien-solo',
  'studien-harmonie', 'studien-percussion', 'fingersatz-finger', 'fingersatz-solo',
  'fingersatz-harmonie', 'fingersatz-schlag', 'studien-3d', 'studien-lieder',
  'studien-begleitung', 'studien-musik']) require('../../gitarrenstudio-assets/' + name + '.js');

function film(id, lied, bpm) {
  const e = [...StudienFinger, ...StudienSolo, ...StudienHarmonie].find(e => e.id === id);
  const u = lied ? StudienMusik.arrangieren(e, StudienLieder.find(l => l.id === lied)) : e;
  return StudienHand.planen(u, StudienPlan.ablauf(u, {bpm:bpm || u.bpm}));
}
const abstand = (a, b) => Math.hypot(a.x-b.x, a.y-b.y, a.z-b.z);

for (const [id, lied, schritt] of [
  ['solo-rauchblau', 'aura', 24], ['solo-rauchblau', 'jingle', 73],
  ['harmonie-dreiklang', 'wellerman', 248], ['harmonie-dreiklang', 'auld', 150],
  ['finger-blaue-stunde', null, 12], ['finger-zwei-ufer', null, 12],
  ['harmonie-nachtzug', null, 22]
]) test(id + ' · ' + (lied || 'Etüde') + ' · Kuppen bleiben beim Wechsel über dem Griffbrett', () => {
  for (const bpm of [36, undefined, 140]) {
    const p = film(id, lied, bpm);
    let davor;
    for (let i = -60; i <= 15; i++) {
      const t = (schritt + i/30)*p.step;
      const pose = StudienHand.ziel(p, t);
      const k = Links.etude(pose).kuppen;
      for (let d = 0; d < 4; d++) {
        const ort = p.bpm + ' BPM, Finger ' + (d+1) + ', t=' + t;
        assert.ok(k[d].z > 1.11, ort);
        assert.ok(abstand(k[d], pose.ziele[d]) < .055, ort);
        if (d) {
          assert.ok(k[d-1].x > k[d].x, ort);
          assert.ok(abstand(k[d-1], k[d]) > 1.03, ort);
        }
        if (davor) assert.ok(abstand(k[d], davor[d]) < 200*p.step/30, ort);
      }
      davor = k;
    }
  }
});

test('Gleicher Barré nach kurzer Pause bleibt dicht an den Saiten', () => {
  const p = film('harmonie-dreiklang');
  const [a,b] = p.griffe[0];
  assert.ok(a.breite && a.bund === b.bund && b.zeit > a.ende);
  for (let i=0; i<=20; i++) {
    const t = a.ende+(b.zeit-a.ende)*i/20;
    const k = Links.etude(StudienHand.ziel(p,t)).kuppen[0];
    assert.ok(Math.hypot(k.x-a.x,k.y-a.y) < .08);
    assert.ok(k.z-a.z < .16);
  }
});

test('Die Position hängt nur von der Musikzeit ab, auch nach einem Sprung zurück', () => {
  const p = film('solo-rauchblau','aura');
  const vorher = Links.etude(StudienHand.ziel(p,4.704)).kuppen;
  for (const t of [0, 1.1, 39.368, 3.1, 2.7]) StudienHand.ziel(p,t);
  assert.deepEqual(Links.etude(StudienHand.ziel(p,4.704)).kuppen, vorher);
});
