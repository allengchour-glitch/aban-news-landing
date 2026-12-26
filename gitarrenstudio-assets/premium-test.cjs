/* Premium-Einbau-Tests (Node-Simulation, Muse 26.12.2026)
   Prüft Profil-Logik (leer / Bestandsdaten / Weiter-üben / Schwächen /
   Löschen-Liste) und die Übungsstücke-Bibliothek (Vollständigkeit,
   Profi+-Anteil, Empfehlung). Speicher = Attrappe mit localStorage-API. */
'use strict';
const assert = require('assert');
const P = require('./premium.js');

function speicher(init = {}) {
  const m = new Map(Object.entries(init));
  return {
    getItem: k => (m.has(k) ? m.get(k) : null),
    setItem: (k, v) => m.set(k, String(v)),
    removeItem: k => m.delete(k),
    key: i => [...m.keys()][i] ?? null,
    get length() { return m.size; },
    _map: m,
  };
}
let ok = 0; const t = (name, fn) => { fn(); ok++; console.log('OK', name); };

/* 1. Leeres Profil: ehrliche Nullen, Weiter-üben = Gitarre Lektion 1 */
t('leeres Profil', () => {
  const d = P.profilSammeln(speicher());
  assert.strictEqual(d.gesamtGespielt, 0);
  assert.strictEqual(d.weiter.bereich, 'Gitarre');
  assert.strictEqual(d.weiter.lektionNr, 1);
  assert.deepStrictEqual(P.schwaechenRanking(d.fehlerMuster), []);
});

/* 2. Bestandsdaten (echte Schlüssel/Form aus studio.js/profi.js) */
const bestand = speicher({
  'aban.lernprofile.v1': JSON.stringify({ id: 'ich', personen: [{ id: 'ich', name: 'Mein Profil' }] }),
  'aban.gitarrenstudio.v1': JSON.stringify({ nr: 5, done: [0, 1, 2, 3], tempo: { 0: 60, 1: 76 }, best: {} }),
  'aban.profi.v1': JSON.stringify({ nr: 5, done: [0, 1], tempo: {}, best: {}, tests: {
    '5-ab-pad': { log: [{ at: '2026-12-20T10:00:00Z', score: 40 }, { at: '2026-12-21T10:00:00Z', score: 70 }] },
    '2-ab-mic': { log: [{ at: '2026-12-21T11:00:00Z', score: 90 }] },
  } }),
  'aban.studio.path': 'pro',
  'beatstudio.meisterklasse.1': JSON.stringify({ version: 1, bestanden: { 'pro-05': { am: 1, tempo: 80 } }, sitzungen: 2 }),
});
t('Bestandsdaten werden gelesen, nichts geht verloren', () => {
  const d = P.profilSammeln(bestand);
  assert.strictEqual(d.bereiche.gitarre.gespielt, 4);
  assert.strictEqual(d.bereiche.gitarre.bestTempo, 76);
  assert.strictEqual(d.bereiche.profi.gespielt, 2);
  assert.strictEqual(d.meisterklasse.bestanden, 1);
  assert.strictEqual(bestand.getItem('aban.gitarrenstudio.v1') !== null, true); // Lesen löscht nichts
});

/* 3. Weiter-üben zeigt auf den Profi-Bereich, Lektion 6 (nr 5 + 1) */
t('Weiter-üben-Ziel korrekt', () => {
  const d = P.profilSammeln(bestand);
  assert.strictEqual(d.weiter.bereich, 'Profi-Studio');
  assert.strictEqual(d.weiter.lektionNr, 6);
});

/* 4. Schwächen-Ranking aus den Test-Logs: Lektion 6 (Index 5) vor Lektion 3 */
t('Schwächen-Ranking', () => {
  const d = P.profilSammeln(bestand);
  const r = P.schwaechenRanking(d.fehlerMuster);
  assert.strictEqual(r[0].name, 'Lektion 6'); assert.strictEqual(r[0].anzahl, 2);
  assert.strictEqual(r[1].name, 'Lektion 3'); assert.strictEqual(r[1].anzahl, 1);
  const plan = P.stundenPlan(d);
  assert.ok(plan[0].includes('Schwäche zuerst'));
  assert.ok(plan.some(s => s.includes('Weiter üben')));
});

/* 5. Profil-Präfix für Zweitprofil wird respektiert */
t('Profil-Präfix', () => {
  const s = speicher({
    'aban.lernprofile.v1': JSON.stringify({ id: 'abcd1234', personen: [{ id: 'abcd1234', name: 'Lena' }] }),
    'profil.abcd1234.aban.gitarrenstudio.v1': JSON.stringify({ nr: 1, done: [0], tempo: {}, best: {} }),
    'aban.gitarrenstudio.v1': JSON.stringify({ nr: 9, done: [0, 1, 2, 3, 4], tempo: {}, best: {} }),
  });
  const d = P.profilSammeln(s);
  assert.strictEqual(d.profil.name, 'Lena');
  assert.strictEqual(d.bereiche.gitarre.gespielt, 1); // nur Lenas Daten
});

/* 6. Löschen-Liste enthält nur eigene Schlüssel */
t('Eigene Schlüssel für Löschen/Export', () => {
  const s = speicher({ 'aban.gitarrenstudio.v1': '{}', 'beatstudio.stufe.1': '{}', 'fremd.key': 'x' });
  const keys = P.eigeneSchluessel(s);
  assert.ok(keys.includes('aban.gitarrenstudio.v1') && keys.includes('beatstudio.stufe.1'));
  assert.ok(!keys.includes('fremd.key'));
});

/* 7. Übungsstücke: vollständig + Zählung */
const bib = P.etuedenBibliothek();
t('Etüden vollständig (Akkorde/Tempo/Ziel je Stück)', () => {
  assert.ok(bib.length > 100, 'viele Etüden: ' + bib.length);
  assert.ok(P.etuedenVollstaendig(bib));
  assert.ok(bib.every(e => e.herkunft === 'uebungsstueck-daniel'));
  assert.ok(bib.every(e => e.akkorde.every(a => ['Em', 'Am'].includes(a))));
});

/* 8. Profi+ ausreichend vorhanden und anspruchsvoll (mehrteilig, Dynamik) */
t('Profi+-Etüden', () => {
  const profiPlus = bib.filter(e => ['profi', 'meisterklasse', 'ultra-profi'].includes(e.stufe));
  const anf = bib.filter(e => ['einstieg', 'aufbau'].includes(e.stufe));
  console.log('  Zählung: gesamt', bib.length, '| Einstieg/Aufbau', anf.length, '| Profi+', profiPlus.length);
  assert.ok(profiPlus.length >= 60);
  assert.ok(profiPlus.every(e => e.abschnitte.length >= 2));
  assert.ok(profiPlus.filter(e => e.stufe !== 'profi').every(e => e.dynamik));
  assert.ok(profiPlus.every(e => e.bpm >= 84));
});

/* 9. Empfehlung nach Stufe + Schwäche */
t('Etüden-Empfehlung', () => {
  const e = P.etuedeEmpfehlen(bib, 'ultra-profi', 'Am');
  assert.strictEqual(e.stufe, 'ultra-profi');
  assert.ok(e.akkorde.includes('Am'));
});

console.log('\n' + ok + ' Tests OK, 0 Fehler');
