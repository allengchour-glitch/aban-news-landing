// Suite 6: Profil – Rekorde je Stufe getrennt, Geist nur vom Rekordlauf,
// Wochen-Distanz, kaputte Speicherstände fallen ehrlich auf 0 zurück.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  SPEICHER_KEY, standardProfil, ladeProfil, speichereProfil, vermerkeLauf,
} from '../../js/aether-run/profil.mjs';

function fakeSpeicher() {
  const m = new Map();
  return {
    getItem: k => (m.has(k) ? m.get(k) : null),
    setItem: (k, v) => m.set(k, String(v)),
    _map: m,
  };
}

test('Leerer Speicher = Standard-Profil mit Nullen', () => {
  const p = ladeProfil(fakeSpeicher());
  assert.deepEqual(p, standardProfil());
  assert.equal(p.beste.runner.distanz, 0);
  assert.equal(p.einstellungen.ton, true);
});

test('Speichern und Laden ist ein ehrlicher Rundlauf', () => {
  const s = fakeSpeicher();
  const p = standardProfil();
  p.beste.runner = { distanz: 1234, punkte: 987 };
  p.einstellungen.neigung = true;
  assert.equal(speichereProfil(p, s), true);
  const q = ladeProfil(s);
  assert.equal(q.beste.runner.distanz, 1234);
  assert.equal(q.beste.runner.punkte, 987);
  assert.equal(q.einstellungen.neigung, true);
  assert.equal(q.beste.sturm.distanz, 0);
});

test('Kaputter Speicherstand fällt auf Standard zurück statt zu crashen', () => {
  const s = fakeSpeicher();
  s.setItem(SPEICHER_KEY, '{kaputt');
  assert.deepEqual(ladeProfil(s), standardProfil());
  s.setItem(SPEICHER_KEY, '{"beste":{"runner":{"distanz":"viel","punkte":-3}}}');
  const p = ladeProfil(s);
  assert.equal(p.beste.runner.distanz, 0);
  assert.equal(p.beste.runner.punkte, 0);
});

test('Rekorde je Stufe getrennt; Geist nur bei Distanz-Rekord erneuert', () => {
  const p = standardProfil();
  const proben = [[0, 0, 0, 0], [0.25, 0.5, 0, 0]];
  let r = vermerkeLauf(p, { stufe: 'runner', distanz: 800, punkte: 500, proben }, new Date(2026, 11, 26));
  assert.deepEqual(r, { rekordDistanz: true, rekordPunkte: true });
  assert.equal(p.geister.runner.distanz, 800);
  // Schlechterer Lauf: kein Rekord, Geist bleibt der alte.
  r = vermerkeLauf(p, { stufe: 'runner', distanz: 300, punkte: 900, proben: [] }, new Date(2026, 11, 26));
  assert.deepEqual(r, { rekordDistanz: false, rekordPunkte: true });
  assert.equal(p.beste.runner.distanz, 800);
  assert.equal(p.beste.runner.punkte, 900);
  assert.equal(p.geister.runner.distanz, 800);
  // Andere Stufe bleibt unberührt.
  assert.equal(p.beste.sturm.distanz, 0);
  assert.equal(p.geister.sturm, undefined);
});

test('Wochen-Distanz summiert ehrlich und startet in neuer Woche bei 0', () => {
  const p = standardProfil();
  vermerkeLauf(p, { stufe: 'runner', distanz: 500, punkte: 1, proben: [] }, new Date(2026, 11, 21)); // Mo KW52
  vermerkeLauf(p, { stufe: 'gleiter', distanz: 300, punkte: 1, proben: [] }, new Date(2026, 11, 26)); // Sa KW52
  assert.equal(p.woche.schluessel, '2026-W52');
  assert.equal(p.woche.meter, 800);
  vermerkeLauf(p, { stufe: 'runner', distanz: 100, punkte: 1, proben: [] }, new Date(2026, 11, 28)); // Mo KW53
  assert.equal(p.woche.schluessel, '2026-W53');
  assert.equal(p.woche.meter, 100);
});

test('Unbekannte Stufe im Vermerk wirft ehrlich', () => {
  const p = standardProfil();
  assert.throws(
    () => vermerkeLauf(p, { stufe: 'turbo', distanz: 1, punkte: 1, proben: [] }),
    /unbekannte Stufe/,
  );
});
