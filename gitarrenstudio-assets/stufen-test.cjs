'use strict';
/* Tests: Stufen/Auswahl/Übungs-Pool (eigene Datei, Muse 26.12.2026). */
const assert = require('assert');
const S = require('./stufen.js');
let n = 0; const ok = (name, fn) => { fn(); n++; console.log('ok', n, '-', name); };

ok('Stufenweg lückenlos: Einstieg→Aufbau→Profi→Meisterklasse→Ultra Profi, jede mit Ziel/Prüfung/Übergang, keine Sackgasse', () => {
  assert.deepStrictEqual(S.STUFEN.map(s => s.id), ['einstieg', 'aufbau', 'profi', 'meisterklasse', 'ultra-profi']);
  for (const s of S.STUFEN) { assert.ok(s.ziel && s.pruefung && s.uebergang, s.id); assert.ok(s.daniel.bewertung.timingFensterMs > 0); }
  assert.strictEqual(S.naechsteStufe('profi').id, 'meisterklasse');
  assert.strictEqual(S.naechsteStufe('ultra-profi'), null);
});

ok('Daniel passt sich an: Anfänger langsameres Tempo + mehr Hilfen + weicheres Fenster; Ultra Profi knapp + streng (50 ms / 90 %)', () => {
  const a = S.stufe('einstieg').daniel, u = S.stufe('ultra-profi').daniel;
  assert.ok(a.tempoFaktor < 1 && a.hilfen.length >= 3 && a.bewertung.timingFensterMs === 120);
  assert.strictEqual(u.tempoFaktor, 1); assert.strictEqual(u.bewertung.timingFensterMs, 50); assert.strictEqual(u.bewertung.quote, 0.9); assert.strictEqual(u.ansagen, 'knapp');
});

ok('Einstufung ist Vorschlag aus echten Daten: 0 Lektionen→Einstieg, 8 Lektionen+Timing→Profi, Bühnencheck→Meisterklasse, Meisterklasse reif→Ultra Profi', () => {
  assert.strictEqual(S.einstufen({}).stufe, 'einstieg');
  assert.strictEqual(S.einstufen({ bestandeneLektionen: 8, timingQuote: 0.8 }).stufe, 'profi');
  assert.strictEqual(S.einstufen({ buehnencheckBestanden: true }).stufe, 'meisterklasse');
  assert.strictEqual(S.einstufen({ meisterklasseReif: true }).stufe, 'ultra-profi');
});

ok('Stufenstand speichert unter eigenem Schlüssel, Wechsel jederzeit, fremde Schlüssel unberührt', () => {
  const m = new Map(); const sp = { getItem: k => m.has(k) ? m.get(k) : null, setItem: (k, v) => m.set(k, String(v)) };
  const st = new S.StufenStand(sp);
  st.wechseln('profi', 42); assert.strictEqual(JSON.parse(m.get('beatstudio.stufe.1')).aktuell, 'profi');
  assert.throws(() => st.wechseln('super-profi'));
  assert.strictEqual(m.has('beatstudio.kurs.1'), false);
});

ok('Übungs-Pool: nur vorhandenes Material (Em/Am, 5 Muster, 6 Tempi, Anschläge K/N/T/g/S/X), jede Übung vormachbar mit Ziel, ehrliche Zählung', () => {
  const { uebungen, zaehlung } = S.uebungsPool();
  console.log('   Pool-Zählung:', JSON.stringify(zaehlung));
  assert.strictEqual(zaehlung.gesamt, uebungen.length);
  assert.strictEqual(zaehlung.gesamt, 60 + 48 + 36 + 24); // Wechsel 60 + Saiten 48 + Rhythmus 36 + Anschläge 24
  assert.ok(uebungen.every(u => u.vormachbar && u.ziel && u.bpm && S.TEMPI.includes(u.bpm)));
  assert.ok(uebungen.every(u => !/Hölderlin|erfunden/i.test(u.titel)));
});

ok('Gute Auswahl: «Für dich jetzt» liefert genau eine Empfehlung, Schwäche-Thema wird vorgezogen, zuletzt Geübtes ausgeschlossen', () => {
  const { uebungen } = S.uebungsPool();
  const e = S.empfehleJetzt(uebungen, { stufe: 'einstieg', schwaechen: ['finger'] });
  assert.strictEqual(e.ueberschrift, 'Für dich jetzt'); assert.strictEqual(e.uebung.thema, 'finger');
  const e2 = S.empfehleJetzt(uebungen, { stufe: 'einstieg', zuletztId: e.uebung.id });
  assert.notStrictEqual(e2.uebung.id, e.uebung.id);
});

ok('Stunde ziehen: gewünschte Anzahl, keine Übung zweimal in Folge, Schwächen kommen öfter vor (jede 2. Übung)', () => {
  const { uebungen } = S.uebungsPool();
  const stunde = S.stundeZiehen(uebungen, { anzahl: 6, stufe: 'einstieg', schwaechen: ['akkorde'] });
  assert.strictEqual(stunde.length, 6);
  for (let i = 1; i < stunde.length; i++) assert.notStrictEqual(stunde[i].id, stunde[i - 1].id);
  assert.ok(stunde[1].thema === 'akkorde' && stunde[3].thema === 'akkorde' && stunde[5].thema === 'akkorde');
});

console.log(n + ' Tests OK, 0 Fehler');
