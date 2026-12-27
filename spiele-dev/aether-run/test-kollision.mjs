// Suite 3: Kollisions-Matrix – jede Hindernis-Art × jede Aktion.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { pruefeReihe, ringGesammelt } from '../../js/aether-run/kern.mjs';

const R = (typ, spuren = [], ring = null) => ({ r: 99, z: 990, typ, spuren, ring, sicher: 0 });
const stand = { y: 0, gleiten: false, gleitflug: false };
const sprung = { y: 1.3, gleiten: false, gleitflug: false };
const sprungTief = { y: 0.5, gleiten: false, gleitflug: false };
const gleit = { y: 0, gleiten: true, gleitflug: false };
const flug = { y: 1.5, gleiten: false, gleitflug: true };

test('Freie Arten lassen jeden durch', () => {
  for (const typ of ['leer', 'nebel', 'portal']) {
    for (const z of [stand, sprung, gleit, flug]) {
      assert.equal(pruefeReihe(R(typ), 0, z), 'durch', typ);
    }
  }
  assert.equal(pruefeReihe(R('rampe'), 0, stand), 'rampe');
});

test('Wand: Treffer in der Spur, Nah-dran daneben, frei zwei Spuren weg', () => {
  const w = R('wand', [-1]);
  assert.equal(pruefeReihe(w, -1, stand), 'sturz');
  assert.equal(pruefeReihe(w, -1, sprung), 'sturz'); // Wand ist hoch – Sprung hilft nicht
  assert.equal(pruefeReihe(w, 0, stand), 'nah');
  assert.equal(pruefeReihe(w, 1, stand), 'durch');
});

test('Stein verhält sich wie eine Wand auf seiner Heimat-Spur', () => {
  const s = R('stein', [1]);
  assert.equal(pruefeReihe(s, 1, stand), 'sturz');
  assert.equal(pruefeReihe(s, 0, stand), 'nah');
  assert.equal(pruefeReihe(s, -1, stand), 'durch');
});

test('Barriere: nur mit genug Höhe passierbar', () => {
  const b = R('barriere', [0]);
  assert.equal(pruefeReihe(b, 0, stand), 'sturz');
  assert.equal(pruefeReihe(b, 0, sprungTief), 'sturz'); // 0,5 m reicht nicht
  assert.equal(pruefeReihe(b, 0, sprung), 'durch');
  assert.equal(pruefeReihe(b, 0, flug), 'durch');      // Gleitflug fliegt darüber
  assert.equal(pruefeReihe(b, 1, stand), 'durch');     // freie Spur
});

test('Balken: nur Gleiten hilft (oder freie Spur)', () => {
  const b = R('balken', [-1, 0, 1]);
  assert.equal(pruefeReihe(b, 0, gleit), 'durch');
  assert.equal(pruefeReihe(b, 0, stand), 'sturz');
  assert.equal(pruefeReihe(b, 0, sprung), 'sturz'); // Kopf an den Balken
  assert.equal(pruefeReihe(b, 0, flug), 'sturz');   // Gleitflug ist zu hoch
  const teil = R('balken', [1]);
  assert.equal(pruefeReihe(teil, -1, stand), 'durch');
});

test('Lücke: Sprung oder Gleitflug, sonst Fall', () => {
  const l = R('luecke', [-1, 0, 1]);
  assert.equal(pruefeReihe(l, 0, sprung), 'durch');
  assert.equal(pruefeReihe(l, 0, flug), 'durch');
  assert.equal(pruefeReihe(l, 0, stand), 'sturz');
  assert.equal(pruefeReihe(l, 0, gleit), 'sturz'); // Rutschen füllt kein Loch
});

test('Ring: Spur + kein Sturz; hinter Barriere braucht es Höhe', () => {
  const frei = R('leer', [], 0);
  assert.equal(ringGesammelt(frei, 0, stand, 'durch'), true);
  assert.equal(ringGesammelt(frei, 1, stand, 'durch'), false);
  assert.equal(ringGesammelt(frei, 0, stand, 'sturz'), false);
  const hinterBarriere = R('barriere', [0], 0);
  assert.equal(ringGesammelt(hinterBarriere, 0, sprung, 'durch'), true);
  assert.equal(ringGesammelt(hinterBarriere, 0, stand, 'sturz'), false);
  assert.equal(ringGesammelt(R('leer', [], null), 0, stand, 'durch'), false);
});
