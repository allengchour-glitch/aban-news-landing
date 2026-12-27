'use strict';
/* Tests: Live-Video-Gespräch + Satz-Varianten (eigene Dateien, Muse 26.12.2026).
 * Medien/TTS sind Attrappen – geprüft wird Logik (Zustände, Intents, Track-Stopp,
 * Fallbacks, Varianten-Sperre), NICHT echte Kamera/Mikrofon/Erkennung. */
const assert = require('assert');
const { LiveGespraech } = require('./live-gespraech.js');
const { SatzMaschine, BAUSTEINE, KORREKTUR_TEXTE } = require('./satz-varianten.js');
let n = 0; const ok = (name, fn) => { const r = fn(); if (r && r.then) return r.then(() => { n++; console.log('ok', n, '-', name); }); n++; console.log('ok', n, '-', name); };
const tests = [];
const T = (name, fn) => tests.push([name, fn]);

function fakeStream() {
  const mk = kind => ({ kind, readyState: 'live', enabled: true, stop() { this.readyState = 'ended'; this.gestoppt = true; } });
  const tracks = [mk('audio'), mk('video')];
  return { tracks, getTracks: () => tracks, getAudioTracks: () => tracks.filter(t => t.kind === 'audio'), getVideoTracks: () => tracks.filter(t => t.kind === 'video') };
}

T('Gesprächs-Fluss: Start → Begrüssung → Vormachen → Spielen → Feedback → Abschluss → Beendet', async () => {
  const stream = fakeStream();
  const g = new LiveGespraech({ medien: { getUserMedia: async () => stream }, lektion: { titel: 'Zwei Wege zum Akkord', bpm: 68 } });
  const s = await g.starten({});
  assert.strictEqual(s.modus, 'video'); assert.strictEqual(g.zustand, 'begruessung');
  assert.ok(g.verlauf.at(-1).text.includes('KI-Lehrer')); // Kennzeichnung in der Begrüssung
  assert.strictEqual(g.schuelerSagt('Zeig mir das bitte').aktion, 'vormachen'); assert.strictEqual(g.zustand, 'vormachen');
  g.schuelerSagt('Jetzt der Toncheck'); assert.strictEqual(g.zustand, 'spielen');
  g.spielErgebnis({ akkord: 'Em', fehler: 'Takt 3 zu spät', tempo: 68 }); assert.strictEqual(g.zustand, 'feedback');
  g.schuelerSagt('Danke, das war es für heute'); assert.strictEqual(g.zustand, 'abschluss');
  const ende = g.beenden(); assert.strictEqual(ende.tracksGestoppt, 2);
  assert.ok(stream.tracks.every(t => t.gestoppt && t.readyState === 'ended'), 'alle Tracks wirklich gestoppt');
});

T('Fallbacks: Freigabe verweigert → nur-text, kein Crash; ohne getUserMedia → Hinweis HTTPS/Freigabe', async () => {
  const g = new LiveGespraech({ medien: { getUserMedia: async () => { const e = new Error('nein'); e.name = 'NotAllowedError'; throw e; } } });
  const s = await g.starten({});
  assert.strictEqual(s.modus, 'nur-text'); assert.strictEqual(s.medienFehler, 'NotAllowedError'); assert.ok(s.hinweis.includes('HTTPS'));
  const g2 = new LiveGespraech({ medien: null });
  const s2 = await g2.starten({}); assert.strictEqual(s2.medienFehler, 'nicht-verfuegbar'); assert.strictEqual(g2.zustand, 'begruessung');
});

T('Steuerleiste: Mikro/Kamera umschalten setzt enabled, Eigenbild umschaltbar, ohne Stream ehrlich ok:false', async () => {
  const stream = fakeStream();
  const g = new LiveGespraech({ medien: { getUserMedia: async () => stream } });
  assert.strictEqual(g.mikroUmschalten().ok, false);
  await g.starten({});
  assert.strictEqual(g.mikroUmschalten().mikroAn, false); assert.strictEqual(stream.getAudioTracks()[0].enabled, false);
  assert.strictEqual(g.kameraUmschalten().kameraAn, false); assert.strictEqual(g.eigenbildUmschalten(), false);
});

T('Intents: langsamer senkt Tempo echt (−6), «War das richtig?» ohne Durchlauf ehrlich, mit Gedächtnis bezieht sich auf Fehler/Akkord/Tempo', async () => {
  const g = new LiveGespraech({ medien: null, lektion: { titel: 'X', bpm: 68 } });
  await g.starten({ video: false, audio: false });
  assert.strictEqual(g.schuelerSagt('War das richtig?').aktion, 'zuhoeren-starten');
  g.schuelerSagt('Bitte langsamer'); assert.strictEqual(g.gedaechtnis.tempo, 62);
  g.spielErgebnis({ akkord: 'Em', fehler: 'D-Saite in Takt 3', tempo: 62 });
  const a = g.schuelerSagt('War das richtig?');
  assert.ok(a.text.includes('D-Saite in Takt 3')); assert.ok(a.text.includes('62 BPM')); assert.ok(a.text.includes('Em'));
});

T('Nicht verstanden: Rückfrage mit zwei Auswahl-Knöpfen, keine erfundene Antwort', async () => {
  const g = new LiveGespraech({ medien: null }); await g.starten({ video: false, audio: false });
  const a = g.schuelerSagt('Blabla irgendwas mit Wetter');
  assert.strictEqual(a.intent, 'nicht-verstanden'); assert.deepStrictEqual(a.optionen, ['Zeig mir das', 'War das richtig?']);
});

T('Bild-Prüfung ehrlich begrenzt: nur Helligkeits-Hinweis, keine Finger-Aussage; Kennzeichnung sagt «sieht deine Finger nicht»', () => {
  const g = new LiveGespraech({});
  assert.ok(g.bildHinweis({ helligkeit: 10 }).includes('dunkel'));
  assert.strictEqual(g.bildHinweis({ helligkeit: 120, bewegung: 100 }), null);
  assert.strictEqual(g.bildHinweis({}), null);
  assert.ok(g.kennzeichnung().includes('sieht deine Finger nicht'));
  assert.strictEqual(g.verlaufLoeschen(), true);
});

T('Varianten: gleiche Situation 10× → kein Einstieg doppelt in Folge, alle 5 Begrüssungs-Einstiege erreichbar', () => {
  const m = new SatzMaschine();
  const saetze = Array.from({ length: 10 }, () => m.baue('begruessung', 'Wir üben «Zwei Wege zum Akkord».'));
  for (let i = 1; i < saetze.length; i++) assert.notStrictEqual(saetze[i], saetze[i - 1], 'Doppel in Folge bei ' + i);
  const einstiege = new Set(saetze.map(s => BAUSTEINE.begruessung.einstieg.find(e => s.startsWith(e))));
  assert.strictEqual(einstiege.size, BAUSTEINE.begruessung.einstieg.length);
});

T('Varianten-Bausteine mit echten Daten (Em, Lektion 06): Korrektur Saite/Bund grammatisch mit Soll/Ist, Rotation ohne Folge-Doppel', () => {
  const m = new SatzMaschine();
  const s1 = m.korrektur('falscheSaite', { gehoert: 3, erwartet: 4 });
  assert.ok(s1.includes('3') && s1.includes('4'));
  const alle = Array.from({ length: 8 }, () => m.korrektur('falscherBund', { gehoert: 0, erwartet: 2 }));
  for (let i = 1; i < alle.length; i++) assert.notStrictEqual(alle[i], alle[i - 1]);
  assert.ok(alle.every(s => s.includes('0') && s.includes('2')));
});

T('Kontext fliesst echt ein: ab 3. gleicher Fehlerart Satz-Zusatz mit Zähler; Timing-Vergleich nur bei echter Verbesserung', () => {
  const m = new SatzMaschine();
  m.korrektur('zuLeise', {}); m.korrektur('zuLeise', {});
  const drittes = m.korrektur('zuLeise', {});
  assert.ok(drittes.includes('3. Mal'));
  const m2 = new SatzMaschine();
  m2.timingFeedback(150); const besser = m2.timingFeedback(60);
  assert.ok(besser.includes('näher am Takt als vorhin'));
  const m3 = new SatzMaschine();
  m3.timingFeedback(60); const schlechter = m3.timingFeedback(150);
  assert.ok(!schlechter.includes('näher am Takt'));
});

T('Varianten-Vorrat: häufige Typen haben 4–6 Einstiege, Korrektur je Fehlerart 4 Formulierungen', () => {
  for (const typ of ['begruessung', 'erklaerung', 'vormachen', 'lob', 'tempoHinweis', 'wiederholung', 'liveAnsage']) {
    assert.ok(BAUSTEINE[typ].einstieg.length >= 4 && BAUSTEINE[typ].einstieg.length <= 6, typ);
  }
  for (const art of Object.keys(KORREKTUR_TEXTE)) assert.strictEqual(KORREKTUR_TEXTE[art]({ takt: 1, ms: 90, gehoert: 1, erwartet: 2 }).length, 4, art);
});

(async () => { for (const [name, fn] of tests) await ok(name, fn); console.log(n + ' Tests OK, 0 Fehler'); })()
  .catch(e => { console.error('FEHLER:', e.message); process.exit(1); });
