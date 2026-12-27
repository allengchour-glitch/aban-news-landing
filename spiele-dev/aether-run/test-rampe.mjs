// Suite 1: Tempo-Rampe, Distanz-Stufen, Welten, Medaillen, Wochen-Schlüssel.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  STUFEN, tempoBei, distanzStufeBei, weltBei, istPortalReihe,
  medailleFuer, wochenSchluessel,
} from '../../js/aether-run/kern.mjs';

test('Runner-Rampe folgt exakt der Formel', () => {
  assert.equal(tempoBei('runner', 0), 14);
  assert.equal(tempoBei('runner', 100), 14.35);
  assert.equal(tempoBei('runner', 1000), 17.5);
  assert.equal(tempoBei('runner', 4000), 28);
});

test('Kap wird nie überschritten', () => {
  for (const k of Object.keys(STUFEN)) {
    for (const d of [0, 500, 2000, 5000, 20000, 1e6]) {
      assert.ok(tempoBei(k, d) <= STUFEN[k].kap, `${k} bei ${d}`);
      assert.ok(tempoBei(k, d) >= STUFEN[k].start, `${k} Start bei ${d}`);
    }
  }
});

test('Gleiter ist sanfter, Äthersturm ist schneller und steiler', () => {
  assert.equal(tempoBei('gleiter', 0), 12);
  assert.equal(tempoBei('gleiter', 100000), 24);
  assert.equal(tempoBei('sturm', 0), 18);
  assert.equal(tempoBei('sturm', 100), 18.5);
  assert.equal(tempoBei('sturm', 4000), 38); // Kap exakt erreicht
  assert.ok(tempoBei('sturm', 300) > tempoBei('runner', 300));
  assert.ok(tempoBei('gleiter', 300) < tempoBei('runner', 300));
});

test('Unbekannte Stufe wirft ehrlich', () => {
  assert.throws(() => tempoBei('turbo', 0), /unbekannte Stufe/);
});

test('Distanz-Stufen wechseln alle 250 m', () => {
  assert.equal(distanzStufeBei(0), 1);
  assert.equal(distanzStufeBei(249.9), 1);
  assert.equal(distanzStufeBei(250), 2);
  assert.equal(distanzStufeBei(500), 3);
  assert.equal(distanzStufeBei(750), 4);
  assert.equal(distanzStufeBei(1000), 5);
});

test('Welten wechseln alle 500 m und rotieren durch 3', () => {
  assert.equal(weltBei(0), 0);
  assert.equal(weltBei(499), 0);
  assert.equal(weltBei(500), 1);
  assert.equal(weltBei(1000), 2);
  assert.equal(weltBei(1500), 0);
  assert.equal(weltBei(2000), 1);
});

test('Portal-Reihen liegen exakt auf den Welt-Grenzen', () => {
  assert.equal(istPortalReihe(0), false);
  assert.equal(istPortalReihe(49), false);
  assert.equal(istPortalReihe(50), true);
  assert.equal(istPortalReihe(100), true);
});

test('Medaillen-Schwellen (Runner-Massstab)', () => {
  assert.equal(medailleFuer(499), null);
  assert.equal(medailleFuer(500), 'Bronze');
  assert.equal(medailleFuer(999), 'Bronze');
  assert.equal(medailleFuer(1000), 'Silber');
  assert.equal(medailleFuer(2000), 'Gold');
  assert.equal(medailleFuer(5000), 'Gold');
});

test('Wochen-Schlüssel ist ISO und stabil', () => {
  // 26.12.2026 ist ein Samstag in KW 52.
  assert.equal(wochenSchluessel(new Date(2026, 11, 26)), '2026-W52');
  // 1.1.2027 (Freitag) gehört noch zu KW 53 von 2026.
  assert.equal(wochenSchluessel(new Date(2027, 0, 1)), '2026-W53');
  // Montag derselben Woche = gleicher Schlüssel.
  assert.equal(wochenSchluessel(new Date(2026, 11, 21)), '2026-W52');
});
