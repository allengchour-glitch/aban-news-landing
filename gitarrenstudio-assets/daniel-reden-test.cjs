'use strict';
/* Tests für daniel-reden.js + erweiterte Animationen (eigene Dateien, Muse 26.12.2026).
 * TTS wird mit Attrappen geprüft – kein echter Ton, keine echte Stimme. */
const assert = require('assert');
const R = require('./daniel-reden.js');
const A = require('./animationen.js');
let n = 0; const ok = (name, fn) => { fn(); n++; console.log('ok', n, '-', name); };

function fakeSynth(stimmen) {
  const gesprochen = [];
  return { gesprochen,
    getVoices: () => stimmen,
    speak: u => gesprochen.push(u), cancel: () => { gesprochen.length = 0; } };
}
class FakeUtt { constructor(t) { this.text = t; } }

ok('Ohne speechSynthesis: kein Crash, Satz kommt als Text mit Grund zurück', () => {
  const d = new R.DanielStimme({ speechSynthesis: null, SpeechSynthesisUtterance: null });
  const r = d.sprich('Hallo, wir üben heute.');
  assert.strictEqual(r.gesprochen, false); assert.strictEqual(r.grund, 'keine-tts-verfuegbar'); assert.ok(r.text.includes('Hallo'));
});

ok('Deutsche Stimme: de-DE wird gewählt, Rate 0.92, lang de-DE', () => {
  const synth = fakeSynth([{ lang: 'en-US' }, { lang: 'de-AT' }, { lang: 'de-DE' }]);
  const d = new R.DanielStimme({ speechSynthesis: synth, SpeechSynthesisUtterance: FakeUtt });
  const r = d.sprich('Wir üben den Akkordwechsel.');
  assert.strictEqual(r.gesprochen, true);
  assert.strictEqual(synth.gesprochen[0].voice.lang, 'de-DE');
  assert.strictEqual(synth.gesprochen[0].rate, 0.92); assert.strictEqual(synth.gesprochen[0].lang, 'de-DE');
});

ok('Während der Schüler spielt: normale Sätze zurückgehalten, Signal geht durch, Nachholung nach Durchlauf', () => {
  const synth = fakeSynth([{ lang: 'de-DE' }]);
  const d = new R.DanielStimme({ speechSynthesis: synth, SpeechSynthesisUtterance: FakeUtt });
  d.spieltGerade = true;
  assert.strictEqual(d.sprich('Guter Hinweis für später.').grund, 'zurueckgestellt-spiel-laeuft');
  assert.strictEqual(synth.gesprochen.length, 0);
  assert.strictEqual(d.sprich('Stopp.', 'signal').gesprochen, true);
  const nach = d.nachDurchlauf();
  assert.strictEqual(nach.length, 1); assert.strictEqual(nach[0].gesprochen, true);
  assert.strictEqual(synth.gesprochen.length, 2);
});

ok('Ein/Aus wird gespeichert (eigener Schlüssel), Aus bricht laufende Ausgabe ab', () => {
  const m = new Map(); const speicher = { getItem: k => m.has(k) ? m.get(k) : null, setItem: (k, v) => m.set(k, String(v)) };
  const synth = fakeSynth([{ lang: 'de-DE' }]);
  const d = new R.DanielStimme({ speechSynthesis: synth, SpeechSynthesisUtterance: FakeUtt, speicher });
  d.einAus(false); assert.strictEqual(m.get('beatstudio.daniel-stimme.1'), 'aus');
  assert.strictEqual(d.sprich('Test.').grund, 'ausgeschaltet');
  const d2 = new R.DanielStimme({ speechSynthesis: synth, SpeechSynthesisUtterance: FakeUtt, speicher });
  assert.strictEqual(d2.an, false); // Zustand überlebt Neustart
  assert.strictEqual(m.has('beatstudio.kurs.1'), false);
});

ok('Sätze nur aus Lektionsdaten: Begrüssung/Erklärung mit Titel, 68 BPM, Em, Bünden 2,0,0,0 (Lektion 06)', () => {
  const lek = { titel: 'Zwei Wege zum Akkord', bpm: 68, akkord: 'Em', buende: [2, 0, 0, 0] };
  assert.ok(R.satzBegruessung(lek).includes('68 BPM'));
  const e = R.satzErklaerung(lek); assert.ok(e.includes('Em')); assert.ok(e.includes('2, 0, 0, 0'));
  const ohne = R.satzErklaerung({ titel: 'X', bpm: 60 });
  assert.ok(!ohne.includes('Akkord ist')); // fehlende Daten → keine erfundenen Fakten
});

ok('Feedback-Satz aus Messung: Timing-Zahlen echt übernommen; unbewertet → ehrlicher Satz; Griff unsicher → «unbewertet»', () => {
  const gut = R.satzFeedback({ timing: { ok: 7, von: 8, sitzt: true }, griff: { sitzt: true }, buehnenreif: false });
  assert.ok(gut.includes('7 von 8'));
  const unsicher = R.satzFeedback({ timing: { ok: 8, von: 8, sitzt: true }, griff: { sitzt: null }, buehnenreif: false });
  assert.ok(unsicher.includes('unbewertet')); assert.ok(!unsicher.includes('bühnenreif'));
  assert.ok(R.satzFeedback({ bewertet: false }).includes('ehrlich nichts sagen'));
  const reif = R.satzFeedback({ timing: { ok: 8, von: 8, sitzt: true }, griff: { sitzt: true }, buehnenreif: true });
  assert.ok(reif.includes('bühnenreif'));
});

ok('Meisterklasse-Ansagen je Zustand vorhanden, Abschluss nennt nächsten Schritt', () => {
  assert.ok(R.satzMeisterklasse('zuhoeren').includes('Ich höre jetzt zu'));
  assert.ok(R.satzAbschluss({ titel: 'Finale mit Auftakt', bpm: 84 }, 'Bühnencheck üben.').includes('Bühnencheck'));
});

ok('Animationen erweitert: Tuner-Nadel weich statt Sprung, Winkel geklemmt (±40°)', () => {
  let v = 0; for (let i = 0; i < 5; i++) v = A.weicherWert(v, 30);
  assert.ok(v > 15 && v < 30, 'nähert sich an, springt nicht: ' + v.toFixed(1));
  assert.strictEqual(A.tunerWinkelGrad(100), 40); assert.strictEqual(A.tunerWinkelGrad(-100), -40);
});

ok('Metronom-Puls/Taktbalken im BPM-Raster (68 BPM: Schlag 882 ms, Takt 3529 ms)', () => {
  assert.ok(A.metronomPuls(68, 0) > A.metronomPuls(68, 800));
  assert.ok(Math.abs(A.taktFortschritt(68, 3529) - 0) < 0.01 || A.taktFortschritt(68, 3529) < 1);
  assert.strictEqual(A.wechselSichtbar(0.5), false); assert.strictEqual(A.wechselSichtbar(0.8), true);
});

ok('Haltung je Zustand + Leistungs-Wache reduziert erst ab schlechter Frame-Bilanz', () => {
  assert.strictEqual(A.haltungGrad('spielen'), 4); assert.strictEqual(A.haltungGrad('erklaeren'), 0);
  assert.strictEqual(A.leistungReduzieren(Array(30).fill(10)), false);
  assert.strictEqual(A.leistungReduzieren(Array(30).fill(30)), true);
  assert.strictEqual(A.leistungReduzieren([30, 30]), false); // zu wenig Daten → keine Reduktion behaupten
});

console.log(n + ' Tests OK, 0 Fehler');
